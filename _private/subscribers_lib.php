<?php
declare(strict_types=1);

/**
 * English-edition waiting list: double opt-in, no enumeration, rate limited.
 * Table `subscribers` is created by hand in phpMyAdmin (SQL is not kept in the repo).
 * Functions return [httpStatus, payload]; no output, no exit: easy to test.
 */

function sub_site(array $cfg): string
{
    return rtrim((string)($cfg['site_url'] ?? ($cfg['origins'][0] ?? 'https://tajalliyat.com')), '/');
}

function handle_subscribe(array $cfg, array $server, array $post, PDO $pdo, callable $mailer, ?int $now = null): array
{
    $now = $now ?? time();
    if (($server['REQUEST_METHOD'] ?? '') !== 'POST') {
        return [405, ['ok' => false, 'error' => 'method_not_allowed']];
    }
    $origin = $server['HTTP_ORIGIN'] ?? '';
    if ($origin === '' || !in_array($origin, $cfg['origins'], true)) {
        return [403, ['ok' => false, 'error' => 'forbidden']];
    }
    if (trim((string)($post['website'] ?? '')) !== '') {
        return [200, ['ok' => true]];                                  // honeypot: pretend success
    }
    $email = strtolower(trim((string)($post['email'] ?? '')));
    if ($email === '' || strlen($email) > 190 || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
        return [422, ['ok' => false, 'error' => 'invalid_input']];
    }

    $ipHash = hash('sha256', $cfg['ip_salt'] . '|' . ($server['REMOTE_ADDR'] ?? '0.0.0.0'));
    $nowS = date('Y-m-d H:i:s', $now);
    $st = $pdo->prepare('SELECT COUNT(*) FROM subscribers WHERE ip_hash = ? AND attempt_at >= ?');
    $st->execute([$ipHash, date('Y-m-d H:i:s', $now - 3600)]);
    if ((int)$st->fetchColumn() >= (int)($cfg['rate_limit'] ?? 5)) {
        return [429, ['ok' => false, 'error' => 'too_many_requests']];
    }

    $st = $pdo->prepare('SELECT id, status, token, mail_at FROM subscribers WHERE email = ?');
    $st->execute([$email]);
    $row = $st->fetch();
    $send = false;
    if (!$row) {
        $token = bin2hex(random_bytes(20));
        $pdo->prepare('INSERT INTO subscribers (email, token, status, created_at, attempt_at, ip_hash) VALUES (?,?,?,?,?,?)')
            ->execute([$email, $token, 'pending', $nowS, $nowS, $ipHash]);
        $send = true;
    } else {
        $token = $row['token'];
        $pdo->prepare('UPDATE subscribers SET attempt_at = ?, ip_hash = ? WHERE id = ?')->execute([$nowS, $ipHash, $row['id']]);
        if ($row['status'] === 'unsubscribed') {
            $pdo->prepare('UPDATE subscribers SET status = ? WHERE id = ?')->execute(['pending', $row['id']]);
            $send = true;
        } elseif ($row['status'] === 'pending') {
            // resend at most once per 10 minutes
            $send = !$row['mail_at'] || strtotime((string)$row['mail_at'] . ' UTC') === false
                || (strtotime((string)$row['mail_at']) ?: 0) <= $now - 600;
        }                                                              // confirmed: send nothing (no enumeration)
    }
    if ($send) {
        try {
            $link = sub_site($cfg) . '/backend/api/confirm.php?t=' . $token;
            $ok = (bool)$mailer($cfg, $email, 'Please confirm your email — Tajalliyat',
                "Peace be upon you,\n\nYou asked to be told when the English edition of Tajalliyat is ready.\n"
                . "Please confirm your address by opening this link:\n\n$link\n\n"
                . "If this was not you, just ignore this message and nothing will happen.\n\nTajalliyat — a free, non-commercial project\n");
            if ($ok) {
                $pdo->prepare('UPDATE subscribers SET mail_at = ? WHERE email = ?')->execute([$nowS, $email]);
            }
        } catch (Throwable $e) {
            error_log('subscribe mail: ' . $e->getMessage());
        }
    }
    return [200, ['ok' => true]];
}

/** kind = 'confirm' | 'unsubscribe'. Returns [status, message-key]. */
function handle_token_action(PDO $pdo, string $kind, string $token, ?int $now = null): array
{
    $now = $now ?? time();
    if (!preg_match('/^[a-f0-9]{40}$/', $token)) {
        return [400, 'invalid'];
    }
    $st = $pdo->prepare('SELECT id, status FROM subscribers WHERE token = ?');
    $st->execute([$token]);
    $row = $st->fetch();
    if (!$row) {
        return [404, 'invalid'];
    }
    if ($kind === 'confirm') {
        if ($row['status'] !== 'confirmed') {
            $pdo->prepare('UPDATE subscribers SET status = ?, confirmed_at = ? WHERE id = ?')->execute(['confirmed', date('Y-m-d H:i:s', $now), $row['id']]);
        }
        return [200, 'confirmed'];
    }
    $pdo->prepare('UPDATE subscribers SET status = ? WHERE id = ?')->execute(['unsubscribed', $row['id']]);
    return [200, 'unsubscribed'];
}

function sub_page(string $key): string
{
    $m = [
        'confirmed'    => ['Thank you!', 'Your email is confirmed. We will write to you once, when the English edition of Tajalliyat is ready.'],
        'unsubscribed' => ['You are unsubscribed', 'We will not email you again. You are welcome to come back any time.'],
        'invalid'      => ['Link not valid', 'This link is not valid or has expired. Please try again from the website.'],
    ];
    [$h, $p] = $m[$key] ?? $m['invalid'];
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        . '<meta name="robots" content="noindex"><title>Tajalliyat</title><style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0E1324;color:#F8F4EA;font:18px/1.7 system-ui,sans-serif;text-align:center;padding:24px}'
        . 'h1{color:#E3B45C;font:600 36px Georgia,serif;margin:0 0 8px}a{color:#E3B45C}</style></head><body><main><h1>' . $h . '</h1><p>' . $p . '</p><p><a href="/en/">Back to Tajalliyat</a></p></main></body></html>';
}

function send_plain_mail(array $cfg, string $to, string $subject, string $body): bool
{
    $headers = ['From: Tajalliyat <' . $cfg['mail_from'] . '>', 'MIME-Version: 1.0', 'Content-Type: text/plain; charset=UTF-8'];
    return mail($to, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, implode("\r\n", $headers));
}

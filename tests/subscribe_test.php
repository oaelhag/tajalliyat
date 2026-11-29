<?php
// php tests/subscribe_test.php   (SQLite in memory)
declare(strict_types=1);
require __DIR__ . '/../_private/subscribers_lib.php';
$fails = 0;
function ok(bool $c, string $m): void { global $fails; echo ($c ? 'PASS ' : 'FAIL ') . $m . "\n"; if (!$c) $fails++; }
function db(): PDO {
    $p = new PDO('sqlite::memory:', null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
    $p->exec('CREATE TABLE subscribers (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL, token TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT, confirmed_at TEXT, attempt_at TEXT, mail_at TEXT, ip_hash TEXT)');
    return $p;
}
$cfg = ['origins' => ['https://tajalliyat.com'], 'ip_salt' => 's', 'mail_from' => 'info@tajalliyat.com', 'rate_limit' => 5];
$srv = ['REQUEST_METHOD' => 'POST', 'HTTP_ORIGIN' => 'https://tajalliyat.com', 'REMOTE_ADDR' => '203.0.113.7'];
$sent = []; $mailer = function ($c, $to, $s, $b) use (&$sent) { $sent[] = [$to, $b]; return true; };
$t0 = 1795867200;
$pdo = db();

[$s, $p] = handle_subscribe($cfg, $srv, ['email' => 'A@B.co'], $pdo, $mailer, $t0);
ok($s === 200 && $p === ['ok' => true] && count($sent) === 1 && $sent[0][0] === 'a@b.co', 'new email: stored lowercase, confirmation mailed');
preg_match('~confirm\.php\?t=([a-f0-9]{40})~', $sent[0][1], $m); $tok = $m[1] ?? '';
ok($tok !== '' && str_starts_with($sent[0][1], "Peace") && str_contains($sent[0][1], 'https://tajalliyat.com/backend/api/confirm.php'), 'mail carries a 40-hex confirm link');
ok($pdo->query("SELECT status FROM subscribers")->fetchColumn() === 'pending', 'status is pending until confirmed');

handle_subscribe($cfg, $srv, ['email' => 'a@b.co'], $pdo, $mailer, $t0 + 60);
ok(count($sent) === 1, 'resend throttled within 10 minutes');
handle_subscribe($cfg, $srv, ['email' => 'a@b.co'], $pdo, $mailer, $t0 + 700);
ok(count($sent) === 2, 'resend allowed after 10 minutes');

ok(handle_token_action($pdo, 'confirm', 'zz', $t0)[0] === 400 && handle_token_action($pdo, 'confirm', str_repeat('a', 40), $t0)[0] === 404, 'bad / unknown token rejected');
ok(handle_token_action($pdo, 'confirm', $tok, $t0 + 800) === [200, 'confirmed'] && $pdo->query("SELECT status FROM subscribers")->fetchColumn() === 'confirmed', 'confirm link confirms');
$n = count($sent);
[$s, $p] = handle_subscribe($cfg, $srv, ['email' => 'a@b.co'], $pdo, $mailer, $t0 + 5000);
ok($s === 200 && $p === ['ok' => true] && count($sent) === $n, 'already confirmed: same reply, nothing sent (no enumeration)');
ok(handle_token_action($pdo, 'unsubscribe', $tok, $t0 + 6000) === [200, 'unsubscribed'] && $pdo->query("SELECT status FROM subscribers")->fetchColumn() === 'unsubscribed', 'unsubscribe works');
handle_subscribe($cfg, $srv, ['email' => 'a@b.co'], $pdo, $mailer, $t0 + 7000);
ok(count($sent) === $n + 1 && $pdo->query("SELECT status FROM subscribers")->fetchColumn() === 'pending', 'unsubscribed can sign up again (pending, new mail)');

ok(handle_subscribe($cfg, ['REQUEST_METHOD' => 'GET'] + $srv, [], $pdo, $mailer, $t0)[0] === 405, 'GET → 405');
ok(handle_subscribe($cfg, ['HTTP_ORIGIN' => 'https://evil.example'] + $srv, ['email' => 'x@y.co'], $pdo, $mailer, $t0)[0] === 403, 'foreign origin → 403');
ok(handle_subscribe($cfg, $srv, ['email' => 'nope'], $pdo, $mailer, $t0)[0] === 422 && handle_subscribe($cfg, $srv, ['email' => str_repeat('a', 200) . '@b.co'], $pdo, $mailer, $t0)[0] === 422, 'invalid / too long email → 422');
$c = count($sent);
ok(handle_subscribe($cfg, $srv, ['email' => 'bot@x.co', 'website' => 'http://spam'], $pdo, $mailer, $t0)[0] === 200 && count($sent) === $c && (int)$pdo->query("SELECT COUNT(*) FROM subscribers WHERE email='bot@x.co'")->fetchColumn() === 0, 'honeypot: fake success, nothing stored or sent');
$pdo = db(); $codes = [];
for ($i = 0; $i < 7; $i++) $codes[] = handle_subscribe($cfg, $srv, ['email' => "u$i@x.co"], $pdo, $mailer, $t0 + $i)[0];
ok($codes === [200, 200, 200, 200, 200, 429, 429], 'rate limit: 5 per IP per hour, then 429');
ok(handle_subscribe($cfg, ['REMOTE_ADDR' => '198.51.100.9'] + $srv, ['email' => 'o@x.co'], $pdo, $mailer, $t0 + 10)[0] === 200, 'other IP unaffected');
ok(str_contains(sub_page('confirmed'), 'Thank you') && str_contains(sub_page('zzz'), 'not valid'), 'result pages render');
$fail = function () { throw new RuntimeException('smtp down'); };
$pdo = db();
ok(handle_subscribe($cfg, $srv, ['email' => 'm@x.co'], $pdo, $fail, $t0)[0] === 200 && (int)$pdo->query('SELECT COUNT(*) FROM subscribers')->fetchColumn() === 1, 'mailer failure: row kept, user still sees success');
echo $fails ? "\n$fails FAILED\n" : "\nALL PASSED\n"; exit($fails ? 1 : 0);

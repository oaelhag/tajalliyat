<?php
declare(strict_types=1);

header('Content-Type: text/html; charset=utf-8');
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');

$base = dirname(__DIR__) . '/_private';
require_once $base . '/subscribers_lib.php';
try {
    $cfg = require $base . '/config.php';
    $pdo = new PDO($cfg['dsn'], $cfg['db_user'], $cfg['db_pass'], [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
    [$status, $key] = handle_token_action($pdo, 'unsubscribe', (string)($_GET['t'] ?? ''));
} catch (Throwable $e) {
    error_log('unsubscribe.php: ' . $e->getMessage());
    $status = 500; $key = 'invalid';
}
http_response_code($status);
echo sub_page($key);

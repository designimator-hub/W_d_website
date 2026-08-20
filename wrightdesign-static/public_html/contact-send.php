<?php
/**
 * WRIGHT DESIGN llc — contact form handler.
 *
 * OPTIONAL. Delete this file if you would rather publish only the email
 * address; the contact page keeps working (remove the <form> block too).
 *
 * Security model
 * --------------
 *  - POST only; every other method is refused.
 *  - Same-origin enforced via Origin / Referer. A static page cannot carry a
 *    per-session CSRF token, so origin checking plus a bot trap is the
 *    stateless equivalent. The form causes no state change for the visitor,
 *    so the residual CSRF risk is unsolicited mail, which the rate limiter
 *    bounds.
 *  - Honeypot field plus a submission-time floor to stop naive bots.
 *  - Per-IP and global rate limits held in a directory outside the web root.
 *  - Every field length-capped before use; CR/LF rejected in any value that
 *    reaches a mail header (this is what prevents header injection).
 *  - Output is escaped on the way to the browser; the mail body is plain text.
 *  - No user input is ever passed to a shell, a file path, or eval.
 */

declare(strict_types=1);

// ---------------------------------------------------------------------------
// Configuration — edit these four values
// ---------------------------------------------------------------------------
const MAIL_TO        = 'info@wrightdesign.co.jp';   // where enquiries land
const MAIL_FROM      = 'info@wrightdesign.co.jp';   // must be a domain you own
const SITE_NAME      = 'WRIGHT DESIGN llc';
const ALLOWED_HOSTS  = ['wrightdesign.co.jp', 'www.wrightdesign.co.jp'];

// Abuse limits
const MIN_SECONDS    = 3;      // a human cannot fill this form faster
const MAX_PER_IP     = 10;     // requests per IP per window. Validation
                               // failures count too (that is what stops a
                               // bot probing the form), so leave headroom
                               // for a visitor who mistypes a few times.
const MAX_GLOBAL     = 60;     // submissions site-wide per window
const WINDOW_SECONDS = 3600;

// Where counters live. Keep this OUTSIDE the document root if the host allows.
$storeDir = __DIR__ . '/../private/ratelimit';

// ---------------------------------------------------------------------------
// Hard defaults
// ---------------------------------------------------------------------------
ini_set('display_errors', '0');
ini_set('log_errors', '1');
error_reporting(E_ALL);
mb_internal_encoding('UTF-8');
mb_language('uni');

header('Content-Type: text/html; charset=UTF-8');
header('X-Content-Type-Options: nosniff');
header('X-Frame-Options: DENY');
header('Referrer-Policy: strict-origin-when-cross-origin');
header('Cache-Control: no-store');
// This page links the site stylesheet, which pulls fonts from Google, so the
// same two hosts are allowed here. No script runs on this page at all.
header("Content-Security-Policy: default-src 'none'; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");
header_remove('X-Powered-By');

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------
function e(string $s): string {
    return htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

/** Reject anything that could break out of a mail header line. */
function headerSafe(string $s): bool {
    return preg_match('/[\r\n\0]/', $s) !== 1;
}

/** Trim, normalise newlines, strip control characters, then cap the length. */
function clean(string $s, int $max): string {
    $s = str_replace(["\r\n", "\r"], "\n", $s);
    $s = preg_replace('/[^\P{C}\n]/u', '', $s) ?? '';
    $s = trim($s);
    return mb_substr($s, 0, $max, 'UTF-8');
}

function clientIp(): string {
    $ip = $_SERVER['REMOTE_ADDR'] ?? '0.0.0.0';
    return filter_var($ip, FILTER_VALIDATE_IP) ? $ip : '0.0.0.0';
}

/**
 * Fixed-window counter. Returns false once the limit for $key is exceeded.
 * Uses an exclusive lock so concurrent requests cannot both slip through.
 */
function underLimit(string $dir, string $key, int $limit, int $window): bool {
    if (!is_dir($dir) && !@mkdir($dir, 0700, true) && !is_dir($dir)) {
        return true; // storage unavailable: fail open rather than block real mail
    }
    $file = $dir . '/' . hash('sha256', $key) . '.json';
    $fh = @fopen($file, 'c+');
    if ($fh === false) {
        return true;
    }
    $ok = true;
    if (flock($fh, LOCK_EX)) {
        $raw = stream_get_contents($fh);
        $data = json_decode((string)$raw, true);
        $now = time();
        if (!is_array($data) || !isset($data['start'], $data['count'])
            || ($now - (int)$data['start']) > $window) {
            $data = ['start' => $now, 'count' => 0];
        }
        if ((int)$data['count'] >= $limit) {
            $ok = false;
        } else {
            $data['count'] = (int)$data['count'] + 1;
        }
        ftruncate($fh, 0);
        rewind($fh);
        fwrite($fh, json_encode($data));
        fflush($fh);
        flock($fh, LOCK_UN);
    }
    fclose($fh);
    return $ok;
}

/** Same-origin check using Origin, falling back to Referer. */
function sameOrigin(array $allowed): bool {
    $candidate = $_SERVER['HTTP_ORIGIN'] ?? $_SERVER['HTTP_REFERER'] ?? '';
    if ($candidate === '') {
        return false;
    }
    $host = parse_url($candidate, PHP_URL_HOST);
    if (!is_string($host) || $host === '') {
        return false;
    }
    return in_array(strtolower($host), array_map('strtolower', $allowed), true);
}

/** Render a minimal, styled result page and stop. */
function respond(int $status, string $heading, string $message, bool $ok): void {
    http_response_code($status);
    $tone = $ok ? 'alert--ok' : 'alert--err';
    echo '<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>' . e($heading) . '｜' . e(SITE_NAME) . '</title>
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/css/style.css">
</head>
<body>
<main id="main">
  <section class="section">
    <div class="shell shell--narrow">
      <p class="eyebrow">Contact</p>
      <h1 class="h1 u-mb-md">' . e($heading) . '</h1>
      <div class="alert ' . $tone . '">' . e($message) . '</div>
      <p class="u-mt-md">
        <a class="btn btn--ghost" href="/contact.html">お問い合わせページへ戻る</a>
      </p>
      <p class="u-mt-sm"><a class="link" href="/">ホームへ戻る</a></p>
    </div>
  </section>
</main>
</body>
</html>';
    exit;
}

// ---------------------------------------------------------------------------
// Request validation
// ---------------------------------------------------------------------------
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    respond(405, '送信できませんでした', 'このページはフォームの送信専用です。', false);
}

if (!sameOrigin(ALLOWED_HOSTS)) {
    respond(403, '送信できませんでした', 'リクエストの送信元を確認できませんでした。お手数ですが、お問い合わせページからもう一度お試しください。', false);
}

// Bot trap: a hidden field no human ever sees, let alone fills in.
if (trim((string)($_POST['website'] ?? '')) !== '') {
    // Answer as if it succeeded so the bot has nothing to learn from.
    respond(200, '送信しました', 'お問い合わせありがとうございます。', true);
}

// Timing floor. Only enforced when the field is present, so that visitors
// with JavaScript disabled are not locked out.
$ts = (string)($_POST['form_ts'] ?? '');
if ($ts !== '' && ctype_digit($ts)) {
    if ((time() - (int)$ts) < MIN_SECONDS) {
        respond(429, '送信できませんでした', '送信が早すぎます。もう一度お試しください。', false);
    }
}

// Rate limits
$ip = clientIp();
if (!underLimit($storeDir, 'ip:' . $ip, MAX_PER_IP, WINDOW_SECONDS)) {
    respond(429, '送信できませんでした', '短時間に多くの送信が行われました。しばらく時間をおいてからお試しください。', false);
}
if (!underLimit($storeDir, 'global', MAX_GLOBAL, WINDOW_SECONDS)) {
    respond(429, '送信できませんでした', '現在アクセスが集中しています。しばらく時間をおいてからお試しください。', false);
}

// ---------------------------------------------------------------------------
// Field validation
// ---------------------------------------------------------------------------
// The form splits the name in two, matching the live site's fields.
$first   = clean((string)($_POST['first_name'] ?? ''), 80);
$last    = clean((string)($_POST['last_name']  ?? ''), 80);
$name    = trim($first . ' ' . $last);
$company = clean((string)($_POST['company'] ?? ''), 120);
$email   = clean((string)($_POST['email']   ?? ''), 180);
$subject = clean((string)($_POST['subject'] ?? ''), 150);
$message = clean((string)($_POST['message'] ?? ''), 5000);

$errors = [];
if ($first === '' || $last === '') { $errors[] = 'お名前（姓・名）をご入力ください。'; }
if ($message === '') { $errors[] = 'お問い合わせ内容をご入力ください。'; }
if (mb_strlen($message, 'UTF-8') < 10) { $errors[] = 'お問い合わせ内容をもう少し詳しくご記入ください。'; }

if ($email === '') {
    $errors[] = 'メールアドレスをご入力ください。';
} elseif (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    $errors[] = 'メールアドレスの形式をご確認ください。';
}

// Nothing that reaches a header may contain a line break.
foreach ([$name, $company, $email, $subject] as $headerField) {
    if (!headerSafe($headerField)) {
        $errors[] = '使用できない文字が含まれています。';
        break;
    }
}

if ($errors) {
    respond(422, '送信できませんでした', implode(' ', $errors), false);
}

// ---------------------------------------------------------------------------
// Compose and send
// ---------------------------------------------------------------------------
$subjectLine = $subject !== '' ? $subject : 'ウェブサイトからのお問い合わせ';

$body = "ウェブサイトのお問い合わせフォームから送信されました。\n"
      . str_repeat('-', 56) . "\n"
      . "お名前　　： {$name}\n"
      . "会社・団体： " . ($company !== '' ? $company : '(未記入)') . "\n"
      . "メール　　： {$email}\n"
      . "件名　　　： {$subjectLine}\n"
      . str_repeat('-', 56) . "\n\n"
      . $message . "\n\n"
      . str_repeat('-', 56) . "\n"
      . '送信日時： ' . date('Y-m-d H:i:s T') . "\n"
      . 'IP　　　： ' . $ip . "\n"
      . 'UA　　　： ' . clean((string)($_SERVER['HTTP_USER_AGENT'] ?? ''), 200) . "\n";

$headers = [
    'From'                      => sprintf('%s <%s>', mb_encode_mimeheader(SITE_NAME, 'UTF-8'), MAIL_FROM),
    'Reply-To'                  => $email,
    'MIME-Version'              => '1.0',
    'Content-Type'              => 'text/plain; charset=UTF-8',
    'Content-Transfer-Encoding' => '8bit',
    'X-Mailer'                  => 'PHP',
    'Auto-Submitted'            => 'auto-generated',
];

$headerLines = [];
foreach ($headers as $k => $v) {
    if (!headerSafe((string)$v)) {
        respond(400, '送信できませんでした', '入力内容を確認できませんでした。', false);
    }
    $headerLines[] = $k . ': ' . $v;
}

$encodedSubject = mb_encode_mimeheader('[お問い合わせ] ' . $subjectLine, 'UTF-8', 'B', "\r\n");

// The fifth argument is fixed, never built from user input, so mail() cannot
// be used to inject sendmail flags.
$sent = @mail(
    MAIL_TO,
    $encodedSubject,
    $body,
    implode("\r\n", $headerLines),
    '-f' . MAIL_FROM
);

if (!$sent) {
    error_log('[contact] mail() failed for ' . $ip);
    respond(500, '送信できませんでした',
        'システム上の問題で送信できませんでした。お手数ですが ' . MAIL_TO . ' 宛に直接メールをお送りください。', false);
}

respond(200, '送信しました',
    'お問い合わせいただきありがとうございます。通常2〜3営業日以内にご返信いたします。', true);

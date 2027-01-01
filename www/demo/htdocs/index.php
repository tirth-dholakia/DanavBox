<?php
declare(strict_types=1);

function e(string $text): string
{
    return htmlspecialchars($text, ENT_QUOTES, 'UTF-8');
}

/** @return array{ok: bool, message: string} */
function checkDatabase(): array
{
    try {
        $pdo = new PDO(
            sprintf('mysql:host=%s;charset=utf8mb4', getenv('DANAV_DB_HOST') ?: 'mysql'),
            getenv('DANAV_DB_USER') ?: 'root',
            getenv('DANAV_DB_PASSWORD') ?: '',
            [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_TIMEOUT => 3]
        );
        return ['ok' => true, 'message' => (string) $pdo->query('SELECT VERSION()')->fetchColumn()];
    } catch (PDOException $error) {
        return ['ok' => false, 'message' => $error->getMessage()];
    }
}

/** @return string[] */
function findProjects(): array
{
    $names = array_map(
        static fn (string $dir): string => basename(dirname($dir)),
        glob('/var/www/*/htdocs', GLOB_ONLYDIR) ?: []
    );
    // Host names are lower case, so other folder names cannot be reached.
    return array_values(preg_grep('/^[a-z0-9]([a-z0-9.-]*[a-z0-9])?$/', $names) ?: []);
}

/** Same rules as ./danav: 8.2 or 8.2.x if supported, otherwise the default. */
function projectPhp(string $project): string
{
    $file = "/var/www/$project/.php-version";
    $wanted = is_readable($file) ? trim((string) strtok((string) file_get_contents($file), "\n")) : '';
    return preg_match('/^(8\.4|8\.3|8\.2|8\.1|7\.4)(\.\d+)?$/', $wanted, $match)
        ? $match[1]
        : (getenv('DANAV_DEFAULT_PHP_VERSION') ?: '8.4');
}

/**
 * The optional tools, and whether each one is running.
 *
 * @return array<string, array{url: string, start: string, running: bool}>
 */
function findTools(): array
{
    $tools = [
        // name => [container, its port, address, profile]
        'Mailpit (email)' => ['mailpit', 8025, 'http://localhost:' . (getenv('DANAV_MAILPIT_PORT') ?: '8025'), 'mail'],
        'Adminer (databases)' => ['adminer', 8080, 'http://localhost:' . (getenv('DANAV_ADMINER_PORT') ?: '8080'), 'tools'],
        'Dozzle (live logs)' => ['dozzle', 8080, 'http://127.0.0.1:' . (getenv('DANAV_DOZZLE_PORT') ?: '8888'), 'logs'],
        'RustFS (S3 storage)' => ['rustfs', 9001, 'http://127.0.0.1:' . (getenv('DANAV_S3_CONSOLE_PORT') ?: '9001') . '/rustfs/console/', 'storage'],
        'Meilisearch (search)' => ['meilisearch', 7700, 'http://127.0.0.1:' . (getenv('DANAV_MEILI_PORT') ?: '7700'), 'search'],
    ];
    $found = [];
    foreach ($tools as $name => [$service, $port, $url, $profile]) {
        $socket = @fsockopen($service, $port, $code, $message, 0.3);
        if ($socket) {
            fclose($socket);
        }
        $found[$name] = ['url' => $url, 'start' => "./danav up $profile", 'running' => (bool) $socket];
    }
    return $found;
}

// Keep the address style (.loc or .localhost), scheme and port of this visit.
$hostHeader = strtolower($_SERVER['HTTP_HOST'] ?? 'demo.localhost');
$host = (string) preg_replace('/:\d+$/', '', $hostHeader);
$port = preg_match('/:\d+$/', $hostHeader, $match) ? $match[0] : '';
$isHttps = ($_SERVER['HTTPS'] ?? '') === 'on';
$scheme = $isHttps ? 'https' : 'http';
$suffix = substr($host, -10) === '.localhost' ? '.localhost' : (getenv('DANAV_TLD_SUFFIX') ?: '.loc');

$database = checkDatabase();
$projects = findProjects();
$tools = findTools();
$extensions = get_loaded_extensions();
natcasesort($extensions);
?>
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DanavBox</title>
<link rel="icon" type="image/png" href="/logo.png">
<style>
:root {
    color-scheme: light dark;
    --bg: light-dark(#f6f7f9, #14171c);
    --panel: light-dark(#fff, #1c2027);
    --line: light-dark(#dde1e7, #313743);
    --text: light-dark(#1b1f26, #e8ebf0);
    --muted: light-dark(#586171, #a0a9b8);
    --link: light-dark(#0b5cad, #7db8f5);
    --ok: light-dark(#14713a, #6fd396);
    --bad: light-dark(#b3261e, #ff9b92);
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--text); font: 16px/1.5 system-ui, sans-serif; }
main { max-width: 60rem; margin: 0 auto; padding: 2.5rem 1.25rem; }
header { display: flex; align-items: center; gap: 1rem; }
/* The logo has dark parts, so it keeps its white background in dark mode. */
header img { flex: none; border: 1px solid var(--line); border-radius: 12px; }
h1 { margin: 0; font-size: 1.75rem; line-height: 1.2; }
h2 { margin: 2.25rem 0 .75rem; font-size: 1.125rem; }
p { margin: .25rem 0; }
code { font: .9em ui-monospace, monospace; }
.muted { color: var(--muted); }
.panel { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; }
dl { margin: 1.75rem 0 0; }
dl div { display: grid; grid-template-columns: 9rem 1fr; gap: 1rem; padding: .75rem 1rem; }
dl div + div, .links li + li { border-top: 1px solid var(--line); }
dt { color: var(--muted); }
dd { margin: 0; overflow-wrap: anywhere; }
.ok { color: var(--ok); font-weight: 600; }
.bad { color: var(--bad); font-weight: 600; }
ul { margin: 0; padding: 0; list-style: none; }
.links a, .stopped { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0 1rem; padding: .75rem 1rem; text-decoration: none; }
.links a { color: var(--link); }
.links a:hover strong { text-decoration: underline; }
.links a:focus-visible { outline: 2px solid var(--link); outline-offset: -2px; }
.badge { margin-left: .4rem; padding: .1rem .5rem; border: 1px solid var(--line); border-radius: 4px; color: var(--text); font-size: .8rem; white-space: nowrap; }
.extensions { display: flex; flex-wrap: wrap; gap: .4rem; }
.extensions li { padding: .1rem .55rem; border: 1px solid var(--line); border-radius: 4px; background: var(--panel); font: .85rem/1.6 ui-monospace, monospace; }
@media (max-width: 32rem) { dl div { grid-template-columns: 1fr; gap: 0; } }
</style>
</head>
<body>
<main>
    <header>
        <img src="/logo.png" alt="" width="72" height="72">
        <div>
            <h1>DanavBox</h1>
            <p class="muted">Your local development stack</p>
        </div>
    </header>

    <dl class="panel">
        <div><dt>PHP</dt><dd><?= e(PHP_VERSION) ?></dd></div>
        <div><dt>Web server</dt><dd><?= e($_SERVER['SERVER_SOFTWARE'] ?? 'Unknown') ?></dd></div>
        <div>
            <dt>HTTPS</dt>
            <dd>
<?php if ($isHttps): ?>
                <span class="ok">On</span>
<?php else: ?>
                Not used for this page. Set it up with <code>./danav ssl</code>
<?php endif ?>
            </dd>
        </div>
        <div>
            <dt>Database</dt>
            <dd>
<?php if ($database['ok']): ?>
                <span class="ok">Connected</span> <?= e($database['message']) ?>
<?php else: ?>
                <span class="bad">Not connected</span> <?= e($database['message']) ?>
<?php endif ?>
            </dd>
        </div>
    </dl>

    <h2>Projects</h2>
    <ul class="panel links">
<?php foreach ($projects as $project): ?>
<?php $address = $project . $suffix . $port; ?>
        <li><a href="<?= e("$scheme://$address/") ?>"><span><strong><?= e($project) ?></strong> <span class="badge">PHP <?= e(projectPhp($project)) ?></span></span><span class="muted"><?= e($address) ?></span></a></li>
<?php endforeach ?>
    </ul>
    <p class="muted">To add one, create <code>www/&lt;name&gt;/htdocs</code> and use a lower-case name.</p>

    <h2>Tools</h2>
    <ul class="panel links">
<?php foreach ($tools as $name => $tool): ?>
<?php if ($tool['running']): ?>
        <li><a href="<?= e($tool['url']) ?>"><strong><?= e($name) ?></strong><span class="muted"><?= e(substr($tool['url'], 7)) ?></span></a></li>
<?php else: ?>
        <li class="stopped"><span><?= e($name) ?></span><span class="muted">Off. Start it with <code><?= e($tool['start']) ?></code></span></li>
<?php endif ?>
<?php endforeach ?>
    </ul>

    <h2>PHP extensions (<?= count($extensions) ?>)</h2>
    <ul class="extensions">
<?php foreach ($extensions as $extension): ?>
        <li><?= e($extension) ?></li>
<?php endforeach ?>
    </ul>
</main>
</body>
</html>

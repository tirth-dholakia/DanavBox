# DanavBox

<img src="docs/logo.png" alt="DanavBox logo" width="280">

A small, modular local web development stack for WSL2: nginx, PHP and MariaDB,
with optional Mailpit, Redis and Adminer. Every folder in `www/` gets its own address.

## Requirements

- WSL2 with Ubuntu, Docker Engine and the Compose plugin
- This repository on the Linux filesystem (not under `/mnt/c`), which is much faster

## Start

```bash
./danav up
```

Open <http://demo.localhost>. (Use `./danav` rather than `docker compose up`: it creates files nginx needs.) The first start takes a few minutes because it builds
the PHP image. It also creates `.env` from `.env.example`.

## Run `danav` from any folder

```bash
./danav install
```

This links `~/.local/bin/danav` to this folder's script. Open a new terminal, and `danav`
works everywhere: `danav status`, or `danav composer install` inside a project. If the
command is not found, `install` shows the line to add to your shell's settings.
`danav uninstall` removes the link and nothing else.

## Scaffolding New Projects (`./danav new`)

```bash
./danav new shop --type=laravel
./danav new blog --type=wordpress --php=8.3
./danav new tools --db
```

Each command creates the project, sets its PHP version, adds it to the HTTPS certificate and
prints its address.

| Type | What you get |
|---|---|
| `php` (default) | A starter page in `htdocs/index.php`; add `--db` for a database |
| `laravel` | A new Laravel app with its database, `.env` and tables ready; `htdocs` links to `public` |
| `wordpress` | The latest WordPress with its database and `wp-config.php` ready |

- **Database:** named after the project, so `my-app` becomes `my_app`. Use `--db=name` to
  choose one, or `--no-db` to skip it.
- **Email:** Laravel uses Mailpit if it is running (`./danav up mail`) when you create the app.
- **Existing projects** are left alone. `--force` moves the old folder to `data/replaced` and
  starts again; the old database is kept.

## Add a project yourself

1. Create `www/myapp/htdocs`, using a lower-case name.
2. Open <http://myapp.localhost>, which needs no setup.
3. Run `./danav up` again. It adds the project to the HTTPS certificate and to the names
   that containers can use.
4. For `myapp.loc`, set up wildcard DNS once (see below).

Laravel serves from `public`, so link it: `ln -s public www/myapp/htdocs`

## Wildcard DNS (`*.loc`) on Windows + WSL2

Set this up once and every `<project>.loc` works without editing the hosts file. If you
would rather not, use `<project>.localhost`: browsers resolve it with no setup at all.

1. In Ubuntu, start the DNS container. It then starts with `./danav up` every time:

   ```bash
   ./danav dns init
   ```

2. Run the command it prints in PowerShell, and approve the administrator prompt. It adds a
   Windows rule (NRPT) for `*.loc` only, so internet and VPN lookups stay as they are.
3. Check it with `./danav dns test`, or in PowerShell with `Resolve-DnsName anything.loc`.

Good to know:

- **Address:** in WSL's default network mode, Windows cannot reach DNS on `127.0.0.1`, so the
  rule uses WSL's own address. WSL normally keeps it. If `.loc` ever stops resolving, run
  `./danav up`, then `./danav dns windows` and the command it prints.
- **Port 53 in use:** `danav` tells you which address is taken and how to free it. Ubuntu's
  `systemd-resolved` normally uses other addresses, so it does not get in the way.
- **Browser:** if only the browser fails, turn off its custom "secure DNS" provider.
- **Containers:** PHP can reach other projects by their `.loc` name, but does not trust the
  local HTTPS certificate.
- **Remove it:** `./danav dns remove` stops DNS and prints the Windows command, which runs
  `setup-windows-dns.ps1 -Remove`.

## Local HTTPS (WSL2 + Windows)

Your browser runs in Windows and DanavBox runs in Ubuntu, so both need to trust the
same certificate authority. You only do this once.

1. In Ubuntu, create the certificate. This also makes Ubuntu trust it:

   ```bash
   ./danav ssl
   ```

2. In PowerShell, run the `certutil` line that command prints, and choose **Yes**.
   It looks like this:

   ```powershell
   certutil -user -addstore Root "\\wsl.localhost\Ubuntu\home\<you>\.local\share\mkcert\rootCA.pem"
   ```

3. Close every browser window, then open <https://demo.localhost>.

Good to know:

- **New projects:** browsers reject a bare `*.loc` wildcard, so the certificate also lists
  each project by name. `./danav up` adds new projects for you.
- **Redirect:** `http://<project>.loc` goes to `https://`. To turn that off, set
  `DANAV_HTTPS_REDIRECT=false` in `.env` and run `./danav restart`. Browsers remember the
  redirect, so clear the cache if it keeps happening.
- **Private key:** never share `rootCA-key.pem` (its folder: `mkcert -CAROOT`). Anyone who has
  it can impersonate any website to your PC.
- **Undo:** run `mkcert -uninstall` in Ubuntu. In Windows, open `certmgr.msc` and delete the
  mkcert entry under Trusted Root Certification Authorities.

## Removing projects (`./danav rm`)

```bash
./danav rm shop              # the folder and its PHP setting
./danav rm shop --drop-db    # its database too (my-app -> my_app)
```

It lists what will go and asks first. **This cannot be undone**, so export the database and
push your code before you confirm. `--drop-db=<name>` picks another database, and `--force`
skips the question.

## Something wrong? (`./danav doctor`)

```bash
./danav doctor
```

This checks Docker, your settings, the containers, ports, HTTPS, DNS and the database. Each
problem comes with a fix. It changes nothing, and exits with an error if a check fails, so
scripts can use it.

## PHP versions

PHP 8.4 always runs. 8.3, 8.2 and 7.4 can run next to it, and each project uses its own:

```bash
./danav php-use myapp 8.2
```

This writes `www/myapp/.php-version`, starts PHP 8.2 if needed and reloads nginx. Other
projects are not interrupted. The first use of a version builds its image, which can take
10 minutes or more.

- **Edited `.php-version` yourself?** Run `./danav php-sync`.
- **Starting:** `./danav up` also starts every version your projects use. To start others,
  name them: `./danav up php74 php82`. To always start them, set `COMPOSE_PROFILES` in `.env`.
- **Default:** projects without the file use `DANAV_DEFAULT_PHP_VERSION`.
- **Command line:** inside `www/<project>`, `danav php`, `composer` and `shell` use that
  project's version. Name one to override it: `./danav shell 7.4`, `./danav php 8.2 -v`

PHP 7.4 no longer gets security fixes. Use it only for old projects on your own PC.

## Database Management (`./danav db`)

| Command | What it does |
|---|---|
| `./danav db list` | List your databases |
| `./danav db create myapp` | Create one and show the settings for your project's `.env` |
| `./danav db import myapp ./backup.sql.gz` | Import a `.sql` or `.sql.gz` file, creating the database if needed |
| `./danav db export myapp` | Save to `./myapp-<date>-<time>.sql` |
| `./danav db export myapp ./myapp.sql.gz` | Save compressed (or add `--gzip`) |
| `./danav db drop myapp` | Delete it after asking; `--force` skips the question |
| `./danav db shell myapp` | Open the MariaDB prompt; the name is optional |

File paths are relative to the folder you are in. Importing replaces tables that are also in
the file, so export first if you need the old data. Exports never overwrite a file.

## Commands

| Command | What it does |
|---|---|
| `./danav up [profiles]` | Start the core stack, plus any of `mail` `cache` `tools` `dns` `php83` `php82` `php74` |
| `./danav down` | Stop and remove containers; data is kept |
| `./danav restart` | Recreate what is running and apply `.env` changes |
| `./danav status` | Show containers and URLs |
| `./danav ssl` | Create the HTTPS certificate and show how to trust it |
| `./danav dns init`, `windows`, `test`, `remove` | Manage wildcard DNS |
| `./danav db <command>` | Manage databases (see above) |
| `./danav new <project>` | Create a plain PHP, Laravel or WordPress project |
| `./danav rm <project>` | Delete a project, and its database with `--drop-db` |
| `./danav doctor` | Check that everything works |
| `./danav install`, `uninstall` | Make `danav` work from any folder, or undo it |
| `./danav php-use <project> <version>` | Set a project's PHP version |
| `./danav php-sync` | Apply `.php-version` files you edited |
| `./danav logs [service]` | Follow logs |
| `./danav shell` | Open bash in the PHP container |
| `./danav php`, `composer`, `artisan`, `node`, `npm`, `npx` | Run a tool in the PHP container |

Inside `www/<project>`, tools run in that project's folder:

```bash
cd www/myapp && ../../danav composer install
```

## Connect from your apps

| Service | Host | Port | Login |
|---|---|---|---|
| Database | `mysql` | 3306 | `root` / `DANAV_DB_ROOT_PASSWORD` |
| Redis (`cache`) | `redis` | 6379 | none |
| Mailpit SMTP (`mail`) | `mailpit` | 1025 | none |

Web pages: Mailpit <http://localhost:8025>, Adminer (`tools`) <http://localhost:8080>.

## Settings

Edit `.env`, then run `./danav restart`. Things to know:

- `DANAV_DB_ROOT_PASSWORD`: only used when `data/mysql` is first created.
- `DANAV_DB_IMAGE`: do not switch between MariaDB and MySQL with existing data.
- `DANAV_TLD_SUFFIX`: run `./danav ssl` after changing it, and `./danav dns windows` if you use DNS.

After editing `config/php/Dockerfile`, run `docker compose build php84`
(or `php83`, `php82`, `php74`), then `./danav restart`.

# DanavBox

[![CI](https://github.com/tirth-dholakia/DanavBox/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/tirth-dholakia/DanavBox/actions/workflows/ci.yml)

<img src="docs/logo.png" alt="DanavBox logo" width="280">

A small, modular local web development stack for WSL2: nginx, PHP and MariaDB,
with optional Mailpit, Redis, Adminer, Dozzle, Xdebug, S3 storage, Meilisearch and
PostgreSQL, MongoDB and Memcached. Every folder in `www/` gets its own address.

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
`danav uninstall` removes what `install` created and nothing else.

### Tab completion

Press Tab to complete commands, options, and the names of projects, proxies and databases. It
works for `danav`, not `./danav`. `install` sets it up for Bash. For Zsh, or if it does nothing
in Bash, add the line that `install` prints:

```bash
source ~/src/DanavBox/scripts/danav-completion.bash   # in ~/.bashrc
source ~/src/DanavBox/scripts/danav-completion.zsh    # at the end of ~/.zshrc
```

## Updating (`./danav update`)

```bash
./danav update              # newest danav and images
./danav update --rebuild    # rebuild the PHP images on their newest base too
./danav update --no-pull    # keep the images you have
```

It runs `git pull --ff-only`, downloads newer images for the services you use, and ends with
`./danav doctor`. If you have changed DanavBox's own files, it skips the Git step and leaves
them alone. Running containers are not touched: it tells you when to run `./danav restart`.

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

## Windows setup in one step

HTTPS and wildcard DNS each need something done in Windows. After `./danav ssl` and
`./danav dns init`, one command does both:

```bash
./danav doctor --fix-windows
```

Run the line it prints in a normal PowerShell window, and say yes to its prompts. To reverse it
later, run `./danav doctor --undo-windows` and the line that prints. Either works with only one of
the two set up. The separate steps below still work.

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

## Control panel (`./danav panel`)

```bash
./danav panel
```

Open the address it prints in your browser. From there you can start and stop services, create
projects on the Projects page, change a project's PHP version, run `doctor`, restart or stop DanavBox, and read each command's output.
Press Ctrl+C in the terminal to close the panel.

- It only listens on `127.0.0.1`, whatever `DANAV_BIND_IP` says. Change the port with
  `DANAV_PANEL_PORT` in `.env`.
- The address contains a secret that changes each time. Anyone who has it can control DanavBox.
- It runs a fixed list of `danav` commands. Removing projects, dropping databases and sharing stay
  in the terminal.
- It runs in Ubuntu, not in a container, so PHP projects cannot reach Docker through it.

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

This checks Docker, your settings, the containers, ports, HTTPS, DNS and the database, and warns
about [default passwords](#default-passwords). Each problem comes with a fix. It changes nothing, and exits with an error if a check fails, so
scripts can use it.

## PHP versions

PHP 8.4 always runs. 8.3, 8.2, 8.1 and 7.4 can run next to it, and each project uses its own:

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

PHP 8.1 and 7.4 no longer get security fixes. Use them only for old projects on your own PC.

## Step debugging with Xdebug (VS Code + WSL2)

Xdebug is built into every PHP version but stays off, because it slows PHP down. Switching it
takes about a second and restarts nothing:

```bash
./danav xdebug on          # every running PHP version, or name one: on 8.4
./danav xdebug status
./danav xdebug off
```

Set up VS Code once:

1. Open the folder from Ubuntu with `code .`, so VS Code runs inside WSL. Xdebug cannot reach
   a VS Code window that opened the folder from Windows.
2. Install the **PHP Debug** extension (`xdebug.php-debug`) in that window.
3. Copy the settings. If you open a single project instead of the DanavBox folder, change
   `pathMappings` as the comment in the file explains:

   ```bash
   mkdir -p .vscode && cp config/vscode/launch.json.example .vscode/launch.json
   ```

To debug a page:

1. Run `./danav xdebug on`, then press **F5** in VS Code and set a breakpoint.
2. Open the page with `?XDEBUG_TRIGGER=1` at the end of its address. An "Xdebug helper"
   browser extension can do this for you.
3. For a script, run `./danav shell`, then `XDEBUG_TRIGGER=1 php script.php`.

- **Nothing happens?** Check that VS Code is listening (its status bar changes colour) and that
  `./danav xdebug status` says ON for the project's PHP version.
- **Settings** are in `config/php/xdebug.ini`. Run `./danav xdebug on` again after a change.
- The choice is kept through `./danav restart`, so switch it off when you finish.

## Live logs in the browser (Dozzle)

```bash
./danav up logs
```

Open <http://127.0.0.1:8888> to follow and search the logs of every container. To always start
it, add `logs` to `COMPOSE_PROFILES` in `.env`; `DANAV_DOZZLE_PORT` changes the port.

Dozzle reads logs through the Docker socket, which gives full control of Docker, and it has no
login. DanavBox therefore only opens it on this PC and leaves its start/stop and shell features
off. In a terminal, use `./danav logs [service]`.

## Frontend Tooling (`fnm`, `pnpm`, Vite)

The PHP containers include Node.js, npm, pnpm and fnm. Inside `www/<project>`:

```bash
danav pnpm install     # or: danav npm install
danav dev              # development server; Ctrl+C stops it
danav build
danav node-use 22      # this project's Node.js version, saved in .node-version
```

- **Version per project:** `.node-version` or `.nvmrc` chooses the Node.js version, which is
  downloaded once to `data/fnm`. Other projects use `DANAV_NODE_VERSION` from `.env` (`lts`).
- **npm or pnpm:** `dev` and `build` use pnpm if there is a `pnpm-lock.yaml`, and npm if not.
- **Disk space:** pnpm keeps packages once, in `www/.pnpm-store`, and links them into projects.

To open the development server at `https://myapp.loc` with live reload, add a proxy once:

```bash
danav proxy add myapp 5173     # Vite
danav proxy add myapp 4321     # Astro
```

`danav dev` then sets the address, port and allowed host name for you. Nothing is opened on your
network.

**Laravel.** PHP already uses `myapp.loc`, so give Vite a second name with
`danav proxy add myapp-vite 5173`, and add the `hmr` line to `server` in `vite.config.js`:

```js
server: {
    hmr: { protocol: 'wss', host: 'myapp-vite.loc', clientPort: 443 },
},
```

Run `danav dev` and open `https://myapp.loc`. More is in
`docs/src/content/docs/features/frontend-tooling.md`.

## Node.js, Python and other servers (`./danav proxy`)

Give a development server its own HTTPS address, with live reload. It can run in Ubuntu, or in the
PHP container with `danav dev`:

```bash
./danav proxy add shop 5173      # https://shop.loc -> port 5173
./danav proxy list               # addresses, and whether each server answers
./danav proxy remove shop
```

`http://shop.localhost` works as well. A proxy cannot use the name of a project that has an
`htdocs` folder.
To change the port, add it again with `--force`.

**In Ubuntu, the server has to listen on `0.0.0.0`.** Most only listen on `localhost`, which nginx cannot
reach from its container. Vite, Astro and Next.js also refuse unknown host names, so allow
yours:

| Tool | Start it with | Settings |
|---|---|---|
| Vite (5173) | `npm run dev -- --host 0.0.0.0` | `server: { allowedHosts: ['shop.loc'] }` in `vite.config.js` |
| Astro (4321) | `npm run dev -- --host 0.0.0.0` | `server: { allowedHosts: ['shop.loc'] }` in `astro.config.mjs` (Astro 5.4 or later) |
| Next.js (3000) | `npm run dev -- -H 0.0.0.0` | `allowedDevOrigins: ['shop.loc']` in `next.config.js` |
| FastAPI (8000) | `uvicorn main:app --reload --host 0.0.0.0` | none |
| Django (8000) | `python manage.py runserver 0.0.0.0:8000` | `ALLOWED_HOSTS = ['shop.loc']` and `CSRF_TRUSTED_ORIGINS = ['https://shop.loc']` |

- **Who can reach it:** with `0.0.0.0`, the server also listens on WSL's own network address.
  In WSL's default network mode that is normally only your PC. In `mirrored` mode, other
  devices on your network may reach the port too, depending on the Windows firewall.
- **"Nothing answers on port ..."** means the server is stopped or only listens on `localhost`.
  `./danav proxy list` says which.
- Proxies are kept through `./danav restart`. Each one is a file in `config/nginx/proxies`.

## Share a project online (`./danav share`)

```bash
./danav share shop                                 # until you press Ctrl+C
./danav share shop --allow-email asha@example.com  # only these people, with an emailed PIN
./danav share stop shop                            # from another terminal
```

Gives a project or proxy a temporary `https://....trycloudflare.com` address through a
[Cloudflare Quick Tunnel](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/),
for webhooks, phones and previews. No account is needed. Cloudflare can take up to 10 minutes to
publish the address, so wait for "The address works now".

- **Anyone with the address can open the project** unless you use `--allow-email`. PHP errors
  are shown in full, and can reveal code and passwords.
- **Webhooks cannot enter a PIN**, so leave `--allow-email` off for them.
- **The app still sees `shop.loc`.** The public name is in `X-Forwarded-Host`. New WordPress
  projects handle that. Laravel and older WordPress projects need a few lines, or some links go
  to `.loc`: see `docs/src/content/docs/features/sharing.md`.
- **Cloudflare's limits:** for testing only, no uptime guarantee, 200 requests at a time, and no
  Server-Sent Events.

## S3 storage, search and PostgreSQL

These use no memory until you start them. Name the ones you want:

```bash
./danav up storage search postgres
```

| Profile | Service | From Windows | From your apps |
|---|---|---|---|
| `storage` | RustFS, S3-compatible storage | Console <http://127.0.0.1:9001/rustfs/console/>, API `http://127.0.0.1:9000` | `http://rustfs:9000` |
| `search` | Meilisearch | <http://127.0.0.1:7700> | `http://meilisearch:7700` |
| `postgres` | PostgreSQL 16 | `127.0.0.1:5432` | `postgres:5432` |

`./danav status` shows the addresses and logins of the ones that are running. The defaults are
in `.env.example`. Data stays in `data/rustfs`, `data/meilisearch` and `data/postgres`. To
always start one, add its profile to `COMPOSE_PROFILES` in `.env`.

**Laravel with S3.** Run `composer require league/flysystem-aws-s3-v3 "^3.0"`, create the bucket
in the console, then set this in the project's `.env`:

```env
FILESYSTEM_DISK=s3
AWS_ACCESS_KEY_ID=danavadmin
AWS_SECRET_ACCESS_KEY=danavsecret
AWS_DEFAULT_REGION=us-east-1
AWS_BUCKET=myapp
AWS_ENDPOINT=http://rustfs:9000
AWS_URL=http://127.0.0.1:9000/myapp
AWS_USE_PATH_STYLE_ENDPOINT=true
```

`AWS_URL` is for links that your browser opens; the bucket must allow public reads for those.

**Laravel Scout with Meilisearch.** Run `composer require laravel/scout meilisearch/meilisearch-php`:

```env
SCOUT_DRIVER=meilisearch
MEILISEARCH_HOST=http://meilisearch:7700
MEILISEARCH_KEY=danav-meili-master-key
```

**Laravel with PostgreSQL.** Every PHP version includes `pdo_pgsql`:

```env
DB_CONNECTION=pgsql
DB_HOST=postgres
DB_PORT=5432
DB_DATABASE=danav
DB_USERNAME=postgres
DB_PASSWORD=postgres
```

`./danav pg shell [name]` opens the PostgreSQL prompt. `./danav db` is for MariaDB only.

## Database versions (MariaDB 10.11, MySQL 8.0)

The main `mysql` service (MariaDB 11 by default, set with `DANAV_DB_IMAGE`) serves every project. Two
extra servers are available for projects that need another version. They stay off until you start them:

```bash
./danav up mariadb10     # MariaDB 10.11, host name mariadb10
./danav up mysql8        # MySQL 8.0, host name mysql8
```

Each has its own data folder (`data/mariadb10`, `data/mysql8`), and the root password is
`DANAV_DB_ROOT_PASSWORD` from `.env`. To use one in a project, set its `DB_HOST` in the project's `.env`
to the host name above, for example `DB_HOST=mariadb10`.

The `./danav db` commands use the main `mysql` server unless you add `--server`:

```bash
./danav db create shop --server=mariadb10
./danav db import shop ./backup.sql.gz --server=mysql8
```

`./danav db backup-all` saves every database server that is running, and names each file after its
server. It warns if an extra server has data but is stopped.

## MongoDB and Memcached

```bash
./danav up mongo memcached
```

PHP has the `mongodb` and `memcached` extensions. From your apps, use
`mongodb://danav:danav@mongo:27017` (the login is `DANAV_MONGO_USER` and `DANAV_MONGO_PASSWORD`) and
`memcached:11211`. MongoDB is also open to Windows on `127.0.0.1:27017`, and its data stays in
`data/mongo`. `./danav db backup-all` does not include MongoDB.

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
| `./danav db backup-all [folder]` | Save every database, and PostgreSQL's if it is running |
| `./danav db gui` | Open Adminer in the Windows browser |

File paths are relative to the folder you are in. Importing replaces tables that are also in
the file, so export first if you need the old data. Exports never overwrite a file.

`backup-all` writes one `.sql.gz` per database to `data/backups/<date>-<time>`. To restore one,
import it under a new name and check it before you replace anything:

```bash
./danav db import myapp_restored data/backups/20260131-120000/mariadb-myapp-20260131-120000.sql.gz

# PostgreSQL
docker compose exec postgres createdb -U postgres myapp_restored
gunzip -c data/backups/20260131-120000/postgres-myapp-20260131-120000.sql.gz \
  | docker compose exec -T postgres psql -U postgres myapp_restored
```

## Commands

| Command | What it does |
|---|---|
| `./danav up [profiles]` | Start the core stack, plus any of `mail` `cache` `tools` `logs` `dns` `storage` `search` `postgres` `mariadb10` `mysql8` `memcached` `mongo` `php83` `php82` `php81` `php74` |
| `./danav down` | Stop and remove containers; data is kept |
| `./danav stop <profiles>` | Stop only those optional services |
| `./danav panel` | Control DanavBox from a web page |
| `./danav restart` | Recreate what is running and apply `.env` changes |
| `./danav status` | Show containers and URLs |
| `./danav ssl` | Create the HTTPS certificate and show how to trust it |
| `./danav dns init`, `windows`, `test`, `remove` | Manage wildcard DNS |
| `./danav db <command>` | Manage databases (see above) |
| `./danav pg shell [name]` | Open the PostgreSQL prompt |
| `./danav new <project>` | Create a plain PHP, Laravel or WordPress project |
| `./danav rm <project>` | Delete a project, and its database with `--drop-db` |
| `./danav doctor` | Check that everything works |
| `./danav doctor --fix-windows` / `--undo-windows` | Print the command that sets up, or removes, HTTPS and DNS in Windows |
| `./danav install`, `uninstall` | Make `danav` work from any folder, or undo it |
| `./danav update [--no-pull] [--rebuild]` | Get the newest `danav` and images, then run `doctor` |
| `./danav php-use <project> <version>` | Set a project's PHP version |
| `./danav php-sync` | Apply `.php-version` files you edited |
| `./danav proxy add`, `list`, `remove` | Give a development server its own address |
| `./danav share <project>` | Give a project a temporary public address |
| `./danav xdebug on`, `off`, `status` | Switch step debugging for VS Code |
| `./danav logs [service]` | Follow logs |
| `./danav shell` | Open bash in the PHP container |
| `./danav php`, `composer`, `artisan`, `node`, `npm`, `npx`, `pnpm` | Run a tool in the PHP container |
| `./danav node-use 22` | Set the project's Node.js version |
| `./danav dev`, `./danav build` | Run the project's development server, or build it |

Inside `www/<project>`, tools run in that project's folder:

```bash
cd www/myapp && ../../danav composer install
```

## Connect from your apps

| Service | Host | Port | Login |
|---|---|---|---|
| Database | `mysql` | 3306 | `root` / `DANAV_DB_ROOT_PASSWORD` |
| Redis (`cache`) | `redis` | 6379 | none |
| Memcached (`memcached`) | `memcached` | 11211 | none |
| MongoDB (`mongo`) | `mongo` | 27017 | `DANAV_MONGO_USER` / `DANAV_MONGO_PASSWORD` |
| Mailpit SMTP (`mail`) | `mailpit` | 1025 | none |
| PostgreSQL (`postgres`) | `postgres` | 5432 | `DANAV_PG_USER` / `DANAV_PG_PASSWORD` |
| S3 (`storage`) | `rustfs` | 9000 | `DANAV_S3_ACCESS_KEY` / `DANAV_S3_SECRET_KEY` |
| Meilisearch (`search`) | `meilisearch` | 7700 | `DANAV_MEILI_MASTER_KEY` |

Web pages: Mailpit <http://localhost:8025>, Adminer (`tools`) <http://localhost:8080>,
Dozzle (`logs`) <http://127.0.0.1:8888>.

## Settings

Edit `.env`, then run `./danav restart`. Things to know:

- `DANAV_DB_ROOT_PASSWORD`: only used when `data/mysql` is first created.
- `DANAV_DB_IMAGE`: do not switch between MariaDB and MySQL with existing data.
- `DANAV_TLD_SUFFIX`: run `./danav ssl` after changing it, and `./danav dns windows` if you use DNS.

### Default passwords

The passwords in `.env.example` are public. `./danav doctor` warns while a running service still
uses one. To change one, use letters and numbers, edit `.env` and run `./danav restart`.

The database and MongoDB keep their own copy from the first start, so change it there **before**
editing `.env`, and update the projects that use it:

| Server | Open a shell | Then run |
|---|---|---|
| `mysql`, `mariadb10`, `mysql8` | `./danav db shell` (add `--server=...` for the extras) | `ALTER USER 'root'@'localhost' IDENTIFIED BY 'newpass'; ALTER USER 'root'@'%' IDENTIFIED BY 'newpass';` |
| `postgres` | `docker exec -it danav_postgres psql -U postgres` | `ALTER USER postgres PASSWORD 'newpass';` |
| `mongo` | `docker exec -it danav_mongo mongosh -u danav -p danav` | `db.getSiblingDB('admin').changeUserPassword('danav', 'newpass')` |

`DANAV_DB_ROOT_PASSWORD` is shared, so change it on every server you have data in.

After editing `config/php/Dockerfile`, run `docker compose build php84`
(or `php83`, `php82`, `php81`, `php74`), then `./danav restart`.

# DanavBox

A small, modular local web development stack for WSL2: nginx, PHP and MariaDB,
with optional Mailpit, Redis and Adminer. Every folder in `www/` gets its own address.

## Requirements

- WSL2 with Ubuntu, Docker Engine and the Compose plugin
- This repository on the Linux filesystem (not under `/mnt/c`), which is much faster

## Start

```bash
./danav up
```

Open <http://demo.localhost>. The first start takes a few minutes because it builds
the PHP image. It also creates `.env` from `.env.example`.

## Add a project

1. Create `www/myapp/htdocs`, using a lower-case name.
2. Open <http://myapp.localhost>, which needs no setup.
3. To use `myapp.loc`, add it to the Windows hosts file (see below).
4. If you use HTTPS, run `./danav up` again to add the project to the certificate.

Laravel serves from `public`, so link it: `ln -s public www/myapp/htdocs`

### Hosts file

Windows needs one line per `.loc` project. In PowerShell as administrator:

```powershell
Add-Content C:\Windows\System32\drivers\etc\hosts "`r`n127.0.0.1 demo.loc"
```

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

## Commands

| Command | What it does |
|---|---|
| `./danav up [mail] [cache] [tools]` | Start the core stack plus optional profiles |
| `./danav down` | Stop and remove containers; data is kept |
| `./danav restart` | Recreate what is running and apply `.env` changes |
| `./danav status` | Show containers and URLs |
| `./danav ssl` | Create the HTTPS certificate and show how to trust it |
| `./danav logs [service]` | Follow logs |
| `./danav shell` | Open bash in the PHP container |
| `./danav php`, `composer`, `artisan`, `node`, `npm`, `npx` | Run a tool in the PHP container |

Inside `www/<project>`, tools run in that project's folder:

```bash
cd www/myapp && ../../danav composer install
```

To call `danav` from anywhere: `mkdir -p ~/.local/bin && ln -s "$PWD/danav" ~/.local/bin/danav`,
then open a new terminal.

## Connect from your apps

| Service | Host | Port | Login |
|---|---|---|---|
| Database | `mysql` | 3306 | `root` / `DANAV_DB_ROOT_PASSWORD` |
| Redis (`cache`) | `redis` | 6379 | none |
| Mailpit SMTP (`mail`) | `mailpit` | 1025 | none |

Web pages: Mailpit <http://localhost:8025>, Adminer (`tools`) <http://localhost:8080>.

## Settings

Edit `.env`, then run `./danav restart`. Things to know:

- `DANAV_PHP_VERSION`: the new version is built automatically.
- `DANAV_DB_ROOT_PASSWORD`: only used when `data/mysql` is first created.
- `DANAV_DB_IMAGE`: do not switch between MariaDB and MySQL with existing data.
- `DANAV_TLD_SUFFIX`: run `./danav ssl` after changing it.

After editing `config/php/Dockerfile`, run `docker compose build php`, then `./danav restart`.

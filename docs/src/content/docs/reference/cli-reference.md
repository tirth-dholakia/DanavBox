---
title: Command reference
description: Every danav command, option and argument.
---

```text
danav <command> [arguments]
```

Use `./danav` from the DanavBox folder if you have not run [`danav install`](#install-and-uninstall). Run `danav` as your normal user, not with `sudo`.

`danav help` lists the commands, as do `danav --help`, `danav -h` and `danav` on its own. `danav new --help`, `danav db --help`, `danav proxy --help` and `danav share --help` show more about those four.

## Stack

### `up`

```bash
danav up [profiles...]
```

Starts nginx, PHP 8.4 and MariaDB, plus:

- the profiles you name: `mail`, `cache`, `tools`, `logs`, `dns`, `storage`, `search`, `postgres`, `mariadb10`, `mysql8`, `memcached`, `mongo`, `php83`, `php82`, `php81`, `php74`
- those in `COMPOSE_PROFILES` in `.env`
- every PHP version your projects use

It also updates the HTTPS certificate if needed, applies `.php-version` files, writes the proxy files again, and shows your projects' addresses. It is safe to run again while the stack is running.

### `down`

```bash
danav down
```

Stops and removes all containers, and ends every share. Your projects and databases are kept.

### `stop`

```bash
danav stop <profiles...>
```

Stops and removes only the optional services you name, such as `danav stop mail cache`. Data and `.env` are not changed, so a service listed in `COMPOSE_PROFILES` starts again with the next `danav up`.

### `panel`

```bash
danav panel
```

Starts the [control panel](/DanavBox/features/control-panel/).

### `restart`

```bash
danav restart
```

Recreates the running containers and applies `.env` changes. Optional services that are running stay on. Shares end.

### `status`

```bash
danav status
```

Shows the containers, project and proxy addresses, public shares, HTTPS and DNS. For optional services that are running, it shows their addresses, and the logins of RustFS, Meilisearch, MongoDB and PostgreSQL.

### `logs`

```bash
danav logs [service]
```

Shows the last 100 lines and follows new ones. Press Ctrl+C to stop. Without a service, it shows all of them.

Services: `nginx`, `php84`, `php83`, `php82`, `php81`, `php74`, `mysql`, `mailpit`, `redis`, `adminer`, `dozzle`, `dns`, `rustfs`, `meilisearch`, `postgres`, `mariadb10`, `mysql8`, `memcached`, `mongo`.

### `doctor`

```bash
danav doctor
```

Checks Docker, settings, containers, ports, HTTPS, DNS, the database, the Node.js tools and your proxies, and shows a fix for each problem. It warns about [default passwords](/DanavBox/getting-started/configuration/#default-passwords). It changes nothing. It exits with an error if a check fails, but not for warnings, so scripts can use it.

| Option | What it does |
|---|---|
| `--fix-windows` | Prints one PowerShell command that trusts the certificate and adds the DNS rule in Windows. |
| `--undo-windows` | Prints the command that removes both again. |

### `update`

```bash
danav update [--no-pull] [--rebuild]
```

1. Runs `git pull --ff-only` in the DanavBox folder. It skips this, and tells you why, if you have uncommitted changes, your branch and the one on the server both have new commits, or there is no connection. Your work is never changed.
2. Downloads newer images for nginx, the database and the optional services you use.
3. Builds the images that are made on your PC, if they are missing.
4. Runs `danav doctor`. It exits with an error if a check or a build fails.

| Option | What it does |
|---|---|
| `--no-pull` | Do not download images. The Git step still runs. |
| `--rebuild` | Rebuild the images of PHP 8.4 and the other versions you use, on the newest base images. This can take several minutes for each version. With `--no-pull`, it uses the base images you have. |

Running containers keep their old images until you run `danav restart`, and `update` tells you when that is needed. Docker may keep replaced images on disk; `docker image prune` removes them.

## Projects

### `new`

```bash
danav new <project> [options]
```

Creates a project in `www/<project>`. DanavBox must be running.

| Option | What it does |
|---|---|
| `--type=<type>` | `php` (default), `laravel` or `wordpress`. `plain` and `wp` also work. |
| `--php=<version>` | `8.4`, `8.3`, `8.2`, `8.1` or `7.4`. Default: `DANAV_DEFAULT_PHP_VERSION` |
| `--db`, `--db=<name>` | Create a database. Laravel and WordPress always get one, named after the project. |
| `--no-db` | Do not create or configure a database. |
| `--force` | Replace an existing project. The old folder is moved to `data/replaced`. |

### `rm`

```bash
danav rm <project> [--drop-db[=<name>]] [--force]
```

Deletes the project's folder and PHP setting, after asking.

| Option | What it does |
|---|---|
| `--drop-db` | Also drop the database named after the project (`my-app` becomes `my_app`). |
| `--drop-db=<name>` | Drop this database instead. |
| `--force` | Do not ask. |

If the project's folder is a link, only the link is deleted. The `demo` project cannot be removed.

### `php-use`

```bash
danav php-use <project> <version>
```

Sets a project's PHP version: `8.4`, `8.3`, `8.2`, `8.1` or `7.4`. See [PHP versions](/DanavBox/features/multi-php/).

### `php-sync`

```bash
danav php-sync
```

Applies `.php-version` files that you edited yourself, and lists every project's version.

## Proxies

| Command | What it does |
|---|---|
| `danav proxy add <app> <port> [--force]` | Send `https://<app>.loc` to a development server on that port, in Ubuntu or started with `danav dev`. `--force` replaces an existing proxy. |
| `danav proxy list` | Show each address and port, whether the server answers, and where it runs. |
| `danav proxy remove <app>` | Remove a proxy. `rm` also works. |

See [Node.js, Python and other servers](/DanavBox/features/reverse-proxy/).

## Sharing

| Command | What it does |
|---|---|
| `danav share <project> [--allow-email <email>]...` | Give a project or proxy a temporary public address, until you press Ctrl+C. `--allow-email` only lets those people in, with an emailed PIN. |
| `danav share stop <project>` | Stop a share from another terminal. |

See [Share a project online](/DanavBox/features/sharing/).

## Xdebug

| Command | What it does |
|---|---|
| `danav xdebug on [version]` | Switch step debugging on. |
| `danav xdebug off [version]` | Switch it off. |
| `danav xdebug status [version]` | Show `ON` or `OFF` for each running PHP version. |

Without a version, they apply to every running PHP version. See [Xdebug and live logs](/DanavBox/features/xdebug-logging/).

## Tools in the PHP container

| Command | What it runs |
|---|---|
| `danav shell [version]` | Bash |
| `danav php [version] <args>` | PHP |
| `danav composer [version] <args>` | Composer |
| `danav artisan [version] <args>` | Laravel's `artisan` in the current folder |
| `danav node [version] <args>` | Node.js |
| `danav npm [version] <args>` | npm |
| `danav npx [version] <args>` | npx |
| `danav pnpm [version] <args>` | pnpm |

Inside `www/<project>`, they run in that folder with the project's PHP version. `[version]` is a PHP version, also for the Node.js tools, and picks another running PHP container:

```bash
danav shell 7.4
danav php 8.2 -v
```

## Node.js projects

Run these inside `www/<project>`. See [Node.js, pnpm and Vite](/DanavBox/features/frontend-tooling/).

| Command | What it does |
|---|---|
| `danav node-use <version>` | Download a Node.js version and write it to the project's `.node-version`: `22`, `22.11.0`, `lts` or a name such as `lts/jod`. |
| `danav dev [options]` | Run the `dev` script, with pnpm if there is a `pnpm-lock.yaml` and npm otherwise. Vite and Astro get the right address, port and host name for the project's proxy. |
| `danav build [options]` | Run the `build` script in the same way. |

`dev`, `build`, `node`, `npm`, `npx` and `pnpm` use the version in `.node-version` or `.nvmrc`, and download it if needed.

## Databases

```bash
danav db <command>
```

| Command | What it does |
|---|---|
| `list` | List your databases. |
| `create <name> [--charset=<charset>] [--collation=<collation>]` | Create a database. Default: `utf8mb4`, `utf8mb4_unicode_ci` |
| `drop <name> [--force]` | Delete a database. `--force` skips the question. |
| `import <name> <file>` | Import a `.sql` or `.sql.gz` file, creating the database if needed. |
| `export <name> [file] [--gzip]` | Export a database. Default file: `./<name>-<date>-<time>.sql` |
| `shell [name]` | Open the MariaDB prompt. |
| `backup-all [folder]` | Save every database of the MariaDB, MySQL and PostgreSQL servers that are running, as `.sql.gz`. MongoDB is not included. Default folder: `data/backups/<date>-<time>` |

Add `--server=mariadb10` or `--server=mysql8` to use an [extra server](/DanavBox/services/databases/#database-versions). `backup-all` takes no `--server`.
| `gui` | Start Adminer if needed, and open it in the browser. |

See [Databases](/DanavBox/services/databases/) for examples.

`danav pg shell [name]` opens the PostgreSQL prompt, if [PostgreSQL](/DanavBox/services/storage-search-postgresql/#postgresql) is running.

## HTTPS

```bash
danav ssl
```

Creates the certificate and shows how to trust it in Windows. `danav ssl init` does the same. See [Local HTTPS](/DanavBox/features/local-https/).

## DNS

| Command | What it does |
|---|---|
| `danav dns init` | Start wildcard DNS, keep it on, and show the Windows command. |
| `danav dns windows` | Show the command that connects Windows to it. |
| `danav dns test` | Check DNS in the container, Ubuntu and Windows. |
| `danav dns remove` | Stop it, and show how to disconnect Windows. |

See [Wildcard DNS](/DanavBox/features/wildcard-dns/).

## `install` and `uninstall`

```bash
./danav install
danav uninstall
```

`install` links `~/.local/bin/danav` to this folder's script, so that `danav` works from any folder. `uninstall` removes what `install` created and nothing else.

### Tab completion

Press Tab to complete commands, options, and the names of projects, proxies, services and databases.

It works for `danav`, not `./danav`.

- **Bash:** `install` sets it up with a link in `~/.local/share/bash-completion/completions`. It needs Ubuntu's `bash-completion` package, which is normally there, and works in new terminals. Without that package, add this to `~/.bashrc`, with your own DanavBox folder:

  ```bash
  source ~/src/DanavBox/scripts/danav-completion.bash
  ```

- **Zsh:** add this to the end of `~/.zshrc`:

  ```bash
  source ~/src/DanavBox/scripts/danav-completion.zsh
  ```

  The Bash file also loads in Zsh, through `bashcompinit`, but the Zsh one completes file names better.

`install` prints both lines with the right folder.

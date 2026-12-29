---
title: Command reference
description: Every danav command, option and argument.
---

```text
danav <command> [arguments]
```

Use `./danav` from the DanavBox folder if you have not run [`danav install`](#install-and-uninstall). Run `danav` as your normal user, not with `sudo`.

`danav help` lists the commands, as do `danav --help`, `danav -h` and `danav` on its own. `danav new --help` and `danav db --help` show more about those two.

## Stack

### `up`

```bash
danav up [profiles...]
```

Starts nginx, PHP 8.4 and MariaDB, plus:

- the profiles you name: `mail`, `cache`, `tools`, `dns`, `php83`, `php82`, `php74`
- those in `COMPOSE_PROFILES` in `.env`
- every PHP version your projects use

It also updates the HTTPS certificate if needed, applies `.php-version` files, and shows your projects' addresses. It is safe to run again while the stack is running.

### `down`

```bash
danav down
```

Stops and removes all containers. Your projects and databases are kept.

### `restart`

```bash
danav restart
```

Recreates the running containers and applies `.env` changes. Optional services that are running stay on.

### `status`

```bash
danav status
```

Shows the containers, project addresses, HTTPS and DNS.

### `logs`

```bash
danav logs [service]
```

Shows the last 100 lines and follows new ones. Press Ctrl+C to stop. Without a service, it shows all of them.

Services: `nginx`, `php84`, `php83`, `php82`, `php74`, `mysql`, `mailpit`, `redis`, `adminer`, `dns`.

### `doctor`

```bash
danav doctor
```

Checks Docker, settings, containers, ports, HTTPS, DNS and the database, and shows a fix for each problem. It changes nothing. It exits with an error if a check fails, but not for warnings, so scripts can use it.

## Projects

### `new`

```bash
danav new <project> [options]
```

Creates a project in `www/<project>`. DanavBox must be running.

| Option | What it does |
|---|---|
| `--type=<type>` | `php` (default), `laravel` or `wordpress`. `plain` and `wp` also work. |
| `--php=<version>` | `8.4`, `8.3`, `8.2` or `7.4`. Default: `DANAV_DEFAULT_PHP_VERSION` |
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

Sets a project's PHP version: `8.4`, `8.3`, `8.2` or `7.4`. See [PHP versions](/DanavBox/features/multi-php/).

### `php-sync`

```bash
danav php-sync
```

Applies `.php-version` files that you edited yourself, and lists every project's version.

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

Inside `www/<project>`, they run in that folder with the project's PHP version. `[version]` is a PHP version, also for the Node.js tools, and picks another running PHP container:

```bash
danav shell 7.4
danav php 8.2 -v
```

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

See [Databases](/DanavBox/services/databases/) for examples.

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

`install` links `~/.local/bin/danav` to this folder's script, so that `danav` works from any folder. `uninstall` removes the link and nothing else.

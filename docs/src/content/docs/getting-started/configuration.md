---
title: Configuration
description: Every setting in .env, its default, and what to do after changing it.
---

DanavBox reads its settings from `.env` in its main folder. `danav` creates the file from `.env.example` the first time you start the stack. After changing a value, apply it with:

```bash
danav restart
```

A variable set in your shell wins over the same one in `.env`.

## Addresses and ports

| Variable | Default | What it does |
|---|---|---|
| `DANAV_TLD_SUFFIX` | `.loc` | Domain ending for projects. `www/myapp/htdocs` becomes `myapp.loc`. |
| `DANAV_BIND_IP` | `127.0.0.1` | Address the web ports are published on. The default keeps them private to your PC. |
| `DANAV_HTTP_PORT` | `80` | HTTP port. |
| `DANAV_HTTPS_PORT` | `443` | HTTPS port. |
| `DANAV_MAILPIT_PORT` | `8025` | Mailpit's web page. |
| `DANAV_ADMINER_PORT` | `8080` | Adminer's web page. |

After changing `DANAV_TLD_SUFFIX`, also run `danav ssl` if you use HTTPS, and `danav dns windows` if you use wildcard DNS. `<project>.localhost` keeps working whatever you choose.

## DNS

| Variable | Default | What it does |
|---|---|---|
| `DANAV_DNS_BIND_IP` | empty | Address the DNS container listens on. Leave it empty to detect it. |
| `DANAV_DNS_PORT` | `53` | DNS port. Windows can only use port 53. |

See [Wildcard DNS](/DanavBox/features/wildcard-dns/).

## HTTPS

| Variable | Default | What it does |
|---|---|---|
| `DANAV_HTTPS_REDIRECT` | `true` | Sends `http://<project>.loc` to `https://` once a certificate exists. Set it to `false` to serve both. |

See [Local HTTPS](/DanavBox/features/local-https/).

## PHP and Node.js

| Variable | Default | What it does |
|---|---|---|
| `DANAV_UID` | `1000` | User ID that PHP, Composer and Node.js run as. Filled in with yours when `.env` is created. |
| `DANAV_GID` | `1000` | Group ID, filled in the same way. |
| `DANAV_DEFAULT_PHP_VERSION` | `8.4` | Version for projects without a `.php-version` file: `8.4`, `8.3`, `8.2` or `7.4`. |
| `DANAV_NODE_VERSION` | `lts` | Node.js version inside the PHP containers. |

Changing `DANAV_UID`, `DANAV_GID` or `DANAV_NODE_VERSION` builds new PHP images at the next start.

## Database

| Variable | Default | What it does |
|---|---|---|
| `DANAV_DB_IMAGE` | `mariadb:11` | Database image. |
| `DANAV_DB_ROOT_PASSWORD` | `danav` | Password of the `root` user. |

:::caution
- The password is only applied when `data/mysql` is first created. Editing it later does not change the database's own password.
- Do not switch between MariaDB and MySQL images with existing data.
:::

## Services that always start

| Variable | Default | What it does |
|---|---|---|
| `COMPOSE_PROFILES` | empty | [Optional services](/DanavBox/services/optional-profiles/) to start every time, separated by commas: `mail`, `cache`, `tools`, `dns`, `php83`, `php82`, `php74`. |

For example:

```ini
COMPOSE_PROFILES=mail,cache
```

PHP versions that your projects use start by themselves, so you don't need to list them.

## PHP settings

`config/php/custom.ini` applies to every PHP version. Its main values are:

| Setting | Value |
|---|---|
| `memory_limit` | `512M` |
| `max_execution_time` | `120` |
| `upload_max_filesize`, `post_max_size` | `128M` |
| `display_errors` | `On` |
| `date.timezone` | `UTC` |

Run `danav restart` after editing it. nginx has its own upload limit, also 128 MB, set by `client_max_body_size` in `config/nginx/vhost.conf`.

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
| `DANAV_DOZZLE_PORT` | `8888` | Dozzle's web page. Always on `127.0.0.1`. |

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
| `DANAV_DEFAULT_PHP_VERSION` | `8.4` | Version for projects without a `.php-version` file: `8.4`, `8.3`, `8.2`, `8.1` or `7.4`. |
| `DANAV_NODE_VERSION` | `lts` | Default Node.js version in the PHP containers: `lts`, or a number such as `22`. [Projects can choose their own](/DanavBox/features/frontend-tooling/). |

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

The [extra servers](/DanavBox/services/databases/#database-versions) `mariadb10` and `mysql8` use the same password.

## S3, search and PostgreSQL

These ports are always on `127.0.0.1`.

| Variable | Default | What it does |
|---|---|---|
| `DANAV_S3_PORT` | `9000` | S3 port of RustFS. |
| `DANAV_S3_CONSOLE_PORT` | `9001` | RustFS's web console. |
| `DANAV_S3_ACCESS_KEY` | `danavadmin` | S3 access key, and the console's account. |
| `DANAV_S3_SECRET_KEY` | `danavsecret` | S3 secret key, and the console's key. |
| `DANAV_MEILI_PORT` | `7700` | Meilisearch port. |
| `DANAV_MEILI_MASTER_KEY` | `danav-meili-master-key` | Meilisearch key, at least 16 characters. |
| `DANAV_PG_IMAGE` | `postgres:16-alpine` | PostgreSQL image. |
| `DANAV_PG_PORT` | `5432` | PostgreSQL port. |
| `DANAV_PG_USER` | `postgres` | PostgreSQL user. |
| `DANAV_PG_PASSWORD` | `postgres` | Password of that user. |
| `DANAV_PG_DB` | `danav` | Database created at the first start. |

The PostgreSQL user, password and database are only applied when `data/postgres` is first created. See [S3, search and PostgreSQL](/DanavBox/services/storage-search-postgresql/).

## MongoDB

| Variable | Default | What it does |
|---|---|---|
| `DANAV_MONGO_IMAGE` | `mongo:8` | MongoDB image. |
| `DANAV_MONGO_PORT` | `27017` | MongoDB port, on `DANAV_BIND_IP`. |
| `DANAV_MONGO_USER` | `danav` | MongoDB user. |
| `DANAV_MONGO_PASSWORD` | `danav` | Password of that user. |

The user and password are only applied when `data/mongo` is first created. See [MongoDB and Memcached](/DanavBox/services/mongodb-memcached/).

## Default passwords

The passwords in `.env.example` are public. `danav doctor` warns while a running service still uses one. It reads `.env`, so it does not notice a server that still has the old password.

To change one, use letters and numbers, edit `.env` and run `danav restart`. The databases and MongoDB keep their own copy from the first start, so change it there **before** editing `.env`, and update the projects that use it:

| Server | Open a shell | Then run |
|---|---|---|
| `mysql`, `mariadb10`, `mysql8` | `danav db shell` (add `--server=...` for the extras) | `ALTER USER 'root'@'localhost' IDENTIFIED BY 'newpass'; ALTER USER 'root'@'%' IDENTIFIED BY 'newpass';` |
| `postgres` | `docker exec -it danav_postgres psql -U postgres` | `ALTER USER postgres PASSWORD 'newpass';` |
| `mongo` | `docker exec -it danav_mongo mongosh -u danav -p danav` | `db.getSiblingDB('admin').changeUserPassword('danav', 'newpass')` |

`DANAV_DB_ROOT_PASSWORD` is shared, so change it on every server you have data in.

## Services that always start

| Variable | Default | What it does |
|---|---|---|
| `COMPOSE_PROFILES` | empty | [Optional services](/DanavBox/services/optional-profiles/) to start every time, separated by commas: `mail`, `cache`, `tools`, `logs`, `dns`, `storage`, `search`, `postgres`, `mariadb10`, `mysql8`, `memcached`, `mongo`, `php83`, `php82`, `php81`, `php74`. |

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

Xdebug has its own file. See [Xdebug settings](/DanavBox/features/xdebug-logging/#xdebug-settings).

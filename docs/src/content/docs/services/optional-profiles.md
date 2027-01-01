---
title: Optional services
description: Add Mailpit, Redis, Adminer, Dozzle, S3 storage, search, PostgreSQL, MongoDB, Memcached, other database versions or another PHP version with Compose profiles.
---

`danav up` starts nginx, PHP 8.4 and MariaDB. Everything else is a Compose profile, which stays off until you ask for it or a project needs it.

| Profile | Starts | Container |
|---|---|---|
| `mail` | Mailpit, which catches outgoing email | `danav_mailpit` |
| `cache` | Redis | `danav_redis` |
| `tools` | Adminer, a database web page | `danav_adminer` |
| `logs` | [Dozzle](/DanavBox/features/xdebug-logging/#follow-logs-in-the-browser), live logs in the browser | `danav_dozzle` |
| `storage` | [RustFS](/DanavBox/services/storage-search-postgresql/#s3-storage-with-rustfs), S3-compatible storage | `danav_rustfs` |
| `search` | [Meilisearch](/DanavBox/services/storage-search-postgresql/#search-with-meilisearch) | `danav_meilisearch` |
| `postgres` | [PostgreSQL](/DanavBox/services/storage-search-postgresql/#postgresql) | `danav_postgres` |
| `mariadb10` | [MariaDB 10.11](/DanavBox/services/databases/#database-versions) | `danav_mariadb10` |
| `mysql8` | [MySQL 8.0](/DanavBox/services/databases/#database-versions) | `danav_mysql8` |
| `mongo` | [MongoDB](/DanavBox/services/mongodb-memcached/) | `danav_mongo` |
| `memcached` | [Memcached](/DanavBox/services/mongodb-memcached/#memcached) | `danav_memcached` |
| `dns` | dnsmasq for [wildcard DNS](/DanavBox/features/wildcard-dns/) | `danav_dns` |
| `php83` | PHP 8.3 | `danav_php83` |
| `php82` | PHP 8.2 | `danav_php82` |
| `php81` | PHP 8.1 | `danav_php81` |
| `php74` | PHP 7.4 | `danav_php74` |

[PHP versions](/DanavBox/features/multi-php/) that your projects use start by themselves.

## Start a service

Name one or more profiles:

```bash
danav up mail cache
```

To start them every time, list them in `.env`:

```ini
COMPOSE_PROFILES=mail,cache
```

## Stop a service

`danav restart` keeps the services that are running. To stop an optional one, remove it from `COMPOSE_PROFILES` if it is there, then run:

```bash
danav down
danav up
```

## Mailpit

Point your app's email at it, then read the messages at [http://localhost:8025](http://localhost:8025). Nothing is sent to real addresses.

| Setting | Value |
|---|---|
| SMTP host | `mailpit` |
| SMTP port | `1025` |
| Login | none |

For Laravel:

```ini
MAIL_MAILER=smtp
MAIL_HOST=mailpit
MAIL_PORT=1025
```

`danav new <project> --type=laravel` fills this in if Mailpit is already running.

## Redis

| Setting | Value |
|---|---|
| Host | `redis` |
| Port | `6379` |
| Password | none |

Every PHP image includes the `redis` extension. Redis is only reachable from DanavBox's containers. Its data is not kept in the `data` folder, so treat it as a cache.

## Adminer

Open [http://localhost:8080](http://localhost:8080) and log in with server `mysql`, user `root` and `DANAV_DB_ROOT_PASSWORD`. See [Databases](/DanavBox/services/databases/).

## Ports

These are the ports DanavBox opens on your PC. You can [change them in `.env`](/DanavBox/getting-started/configuration/#addresses-and-ports).

| Port | Used by | Setting |
|---|---|---|
| 80 | nginx, HTTP | `DANAV_HTTP_PORT` |
| 443 | nginx, HTTPS | `DANAV_HTTPS_PORT` |
| 8025 | Mailpit's web page | `DANAV_MAILPIT_PORT` |
| 8080 | Adminer | `DANAV_ADMINER_PORT` |
| 8888 | Dozzle | `DANAV_DOZZLE_PORT` |
| 9000 | RustFS, S3 | `DANAV_S3_PORT` |
| 9001 | RustFS's web console | `DANAV_S3_CONSOLE_PORT` |
| 7700 | Meilisearch | `DANAV_MEILI_PORT` |
| 5432 | PostgreSQL | `DANAV_PG_PORT` |
| 27017 | MongoDB | `DANAV_MONGO_PORT` |
| 53 (TCP and UDP) | DNS | `DANAV_DNS_PORT` |

MariaDB, MySQL, Redis, Memcached, PHP and Mailpit's SMTP port are not opened on your PC.

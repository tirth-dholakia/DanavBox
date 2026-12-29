---
title: S3, search and PostgreSQL
description: Add S3-compatible storage with RustFS, search with Meilisearch, or a PostgreSQL database.
---

These services are off until you ask for them, and use no memory until then. Name the ones you want:

```bash
danav up storage search postgres
```

| Profile | Service | In your browser or Windows programs | From your apps | Memory when idle |
|---|---|---|---|---|
| `storage` | RustFS | `http://127.0.0.1:9000` (S3), [console](http://127.0.0.1:9001/rustfs/console/) | `http://rustfs:9000` | About 350 MB |
| `search` | Meilisearch | [http://127.0.0.1:7700](http://127.0.0.1:7700) | `http://meilisearch:7700` | About 40 MB |
| `postgres` | PostgreSQL 16 | `127.0.0.1:5432` | `postgres:5432` | About 85 MB |

`danav status` shows the addresses and logins of the ones that are running. Their ports are only open on your own PC, whatever `DANAV_BIND_IP` says. You can [change the ports and logins in `.env`](/DanavBox/getting-started/configuration/#s3-search-and-postgresql).

The data is in `data/rustfs`, `data/meilisearch` and `data/postgres`, and is kept when you stop the services. To stop one, see [Stop a service](/DanavBox/services/optional-profiles/#stop-a-service).

:::caution
The default logins are public. They are fine on your own PC, but never use them on a server.
:::

## S3 storage with RustFS

RustFS speaks the same language as Amazon S3, so apps can use their normal S3 library. Log in to the [console](http://127.0.0.1:9001/rustfs/console/) with the access key as the account and the secret key as the key:

| Setting | Default |
|---|---|
| Access key | `danavadmin` |
| Secret key | `danavsecret` |

For Laravel, install the S3 driver in your project:

```bash
danav composer require league/flysystem-aws-s3-v3 "^3.0"
```

Create a bucket in the console, then set this in the project's `.env`:

```ini
FILESYSTEM_DISK=s3
AWS_ACCESS_KEY_ID=danavadmin
AWS_SECRET_ACCESS_KEY=danavsecret
AWS_DEFAULT_REGION=us-east-1
AWS_BUCKET=myapp
AWS_ENDPOINT=http://rustfs:9000
AWS_URL=http://127.0.0.1:9000/myapp
AWS_USE_PATH_STYLE_ENDPOINT=true
```

`AWS_ENDPOINT` is for PHP, inside the container. `AWS_URL` is for links that your browser opens, and the bucket must allow public reads for those.

## Search with Meilisearch

The master key is `danav-meili-master-key` by default. A key of your own needs at least 16 characters.

For Laravel Scout, install it in your project:

```bash
danav composer require laravel/scout meilisearch/meilisearch-php
```

Then set this in the project's `.env`:

```ini
SCOUT_DRIVER=meilisearch
MEILISEARCH_HOST=http://meilisearch:7700
MEILISEARCH_KEY=danav-meili-master-key
```

## PostgreSQL

It runs next to MariaDB, and every PHP version includes `pdo_pgsql`. For Laravel, set this in the project's `.env`:

```ini
DB_CONNECTION=pgsql
DB_HOST=postgres
DB_PORT=5432
DB_DATABASE=danav
DB_USERNAME=postgres
DB_PASSWORD=postgres
```

Open its prompt with:

```bash
danav pg shell           # the default database
danav pg shell myapp     # another one
```

At the prompt, `CREATE DATABASE myapp;` makes a new database. `danav db` is for MariaDB only.

:::caution
- The user, password and database name are only applied when `data/postgres` is first created. Editing them later does not change the database.
- Do not change `DANAV_PG_IMAGE` to another major version with existing data.
:::

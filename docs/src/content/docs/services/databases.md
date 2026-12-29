---
title: Databases
description: Connect to MariaDB, and create, import, export and drop databases with danav db.
---

DanavBox runs MariaDB 11 in the `danav_mysql` container. It starts with every `danav up`, and its files are in `data/mysql`. [PostgreSQL](/DanavBox/services/storage-search-postgresql/#postgresql) can run next to it.

## Connect from your app

| Setting | Value |
|---|---|
| Host | `mysql` |
| Port | `3306` |
| User | `root` |
| Password | `DANAV_DB_ROOT_PASSWORD` from DanavBox's `.env` (`danav` by default) |

In a Laravel `.env`, for example:

```ini
DB_CONNECTION=mysql
DB_HOST=mysql
DB_PORT=3306
DB_DATABASE=myapp
DB_USERNAME=root
DB_PASSWORD=danav
```

PHP can also read the host, user and password from the environment variables `DANAV_DB_HOST`, `DANAV_DB_USER` and `DANAV_DB_PASSWORD`.

:::note
The database is only reachable from DanavBox's containers. Port 3306 is not open to Ubuntu or Windows, so desktop database programs cannot connect. Use `danav db shell`, or Adminer in the browser.
:::

## Manage databases

The stack must be running.

| Command | What it does |
|---|---|
| `danav db list` | List your databases |
| `danav db create myapp` | Create one and show the settings for your project's `.env` |
| `danav db import myapp ./backup.sql.gz` | Import a `.sql` or `.sql.gz` file, creating the database if needed |
| `danav db export myapp` | Save to `./myapp-<date>-<time>.sql` |
| `danav db export myapp ./myapp.sql.gz` | Save compressed, or add `--gzip` |
| `danav db drop myapp` | Delete it after asking; `--force` skips the question |
| `danav db shell myapp` | Open the MariaDB prompt; the name is optional |
| `danav db backup-all` | Save every database to its own file |
| `danav db gui` | Open Adminer in the browser |

File paths are relative to the folder you are in.

### Create

New databases use `utf8mb4` with `utf8mb4_unicode_ci`. To choose something else:

```bash
danav db create legacy --charset=latin1 --collation=latin1_swedish_ci
```

Names can use letters, numbers, `_` and `-`, up to 64 characters. If the database already exists, nothing changes.

### Import and export

Importing replaces tables that are also in the file, so export first if you need the old data. If an import fails, the database may have only part of the data.

Exports include routines and triggers, and never overwrite a file.

### Back up everything

```bash
danav db backup-all                 # to data/backups/<date>-<time>
danav db backup-all ~/my-backups    # or a folder you choose
```

Each database gets its own `.sql.gz` file, such as `mariadb-myapp-20260131-120000.sql.gz`, and each file is checked. PostgreSQL databases are included when PostgreSQL is running. If one database fails, the others are still saved, and the command ends with an error.

Restore one database at a time. A new name lets you look at the data before you replace anything:

```bash
danav db import myapp_restored data/backups/20260131-120000/mariadb-myapp-20260131-120000.sql.gz
```

For PostgreSQL, from the DanavBox folder:

```bash
docker compose exec postgres createdb -U postgres myapp_restored
gunzip -c data/backups/20260131-120000/postgres-myapp-20260131-120000.sql.gz \
  | docker compose exec -T postgres psql -U postgres myapp_restored
```

### System databases

`danav` does not create, import into or drop `mysql`, `sys`, `information_schema` or `performance_schema`.

## Adminer

Adminer is an optional web page for browsing your data:

```bash
danav db gui
```

This starts Adminer if needed and opens [http://localhost:8080](http://localhost:8080) in your Windows browser. `danav up tools` only starts it. Log in with server `mysql`, user `root` and your password.

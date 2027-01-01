---
title: PHP versions
description: Run PHP 8.4, 8.3, 8.2, 8.1 and 7.4 side by side, and choose one for each project.
---

PHP 8.4 always runs. PHP 8.3, 8.2, 8.1 and 7.4 can run next to it, and each project uses its own.

## Set a project's version

```bash
danav php-use myapp 8.2
```

This writes `www/myapp/.php-version`, starts PHP 8.2 if DanavBox is running without it, and reloads nginx. Other projects are not interrupted.

The first use of a version builds its image, which can take 10 minutes or more.

You can also choose one when you create a project: `danav new myapp --php=8.2`.

:::caution
PHP 8.1 and 7.4 no longer get security fixes. Use them only for old projects on your own PC.
:::

## The `.php-version` file

The file holds one version, such as `8.2`. A full version such as `8.2.15` works too, but only the first two numbers count.

If you edit it yourself, apply the change with:

```bash
danav php-sync
```

This lists the version of every project, and tells you if one is not running. `danav up` applies the files too, and starts every version your projects need.

Projects without the file use `DANAV_DEFAULT_PHP_VERSION` from `.env`, which is `8.4` unless you change it. An unsupported version gives a warning and also falls back to that default.

## Command line tools

Inside `www/<project>`, `danav php`, `composer`, `artisan`, `node`, `npm`, `npx`, `pnpm` and `shell` use that project's version. Anywhere else, they use the default version.

Put a version first to choose another one:

```bash
danav php 8.2 -v
danav shell 7.4
```

That version has to be running. To start one that no project uses, name its [profile](/DanavBox/services/optional-profiles/):

```bash
danav up php74
```

## What each image includes

- **Extensions:** `bcmath`, `exif`, `gd`, `intl`, `mbstring`, `mysqli`, `opcache`, `pcntl`, `pdo_mysql`, `pdo_pgsql`, `redis` and `zip`, on top of those in the official PHP image. [Xdebug](/DanavBox/features/xdebug-logging/) is included but off.
- **Tools:** Composer 2, [Node.js with npm, pnpm and fnm](/DanavBox/features/frontend-tooling/), Git, `less` and `unzip`

To add something, edit `config/php/Dockerfile`, build each version you use, and restart. Run this from the DanavBox folder:

```bash
docker compose build php84    # or php83, php82, php81, php74
./danav restart
```

PHP's limits and error settings are in [`config/php/custom.ini`](/DanavBox/getting-started/configuration/#php-settings).

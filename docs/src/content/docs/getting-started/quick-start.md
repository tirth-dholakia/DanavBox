---
title: Quick start
description: Start the stack, open the demo site, and create, add and remove projects.
---

## Start and stop

```bash
danav up       # start nginx, PHP 8.4 and MariaDB
danav status   # show containers and addresses
danav down     # stop and remove the containers; your data is kept
```

`danav up` prints the address of every project. The dashboard at [http://demo.localhost](http://demo.localhost) lists them too, with the PHP version each one uses.

## Create a project

DanavBox must be running first.

```bash
danav new tools --db                             # plain PHP with a database
danav new shop --type=laravel
danav new blog --type=wordpress --php=8.3
```

| Type | What you get |
|---|---|
| `php` (default) | A starter page in `htdocs/index.php`. Add `--db` for a database. |
| `laravel` | A new Laravel app with its database, `.env` and tables ready. `htdocs` links to `public`. |
| `wordpress` | The latest WordPress with its database and `wp-config.php` ready. Open the site to finish its setup. |

The command prints the project's address when it is done. Names can use lower-case letters, numbers and hyphens.

- **Database name:** taken from the project, so `my-app` gets `my_app`. Choose another with `--db=<name>`, or skip it with `--no-db`.
- **Laravel email:** if Mailpit is running when you create the app, Laravel is set up to use it. Start it first with `danav up mail`.
- **Laravel address:** `APP_URL` is set to `https://<project>.loc`, so [set up HTTPS](/DanavBox/features/local-https/) or change it in the app's `.env`.
- **WordPress scheduled tasks:** run `danav up` once after creating the site, so that WordPress can reach its own address.

If the folder already exists, `new` stops. With `--force`, it moves the old folder to `data/replaced` and starts again. The old database is kept.

## Which address to use

Each project has two addresses:

| Address | Setup needed |
|---|---|
| `http://<project>.localhost` | None. Browsers resolve it by themselves. |
| `http://<project>.loc` | [Wildcard DNS](/DanavBox/features/wildcard-dns/), set up once, or a hosts entry. |

## Add an existing project

1. Put it in `www/<name>`, using a lower-case name. nginx serves the `htdocs` folder inside it:

   ```text
   www/
   └── myapp/
       └── htdocs/
           └── index.php
   ```

   If your framework serves from another folder, link to it. For Laravel, run this from the DanavBox folder:

   ```bash
   ln -s public www/myapp/htdocs
   ```

2. Open `http://myapp.localhost`.
3. Run `danav up` again. This adds the project to the HTTPS certificate, if you have one, and to the names that containers can use.

## Work inside a project

Inside `www/<project>`, these commands run in the same folder in the PHP container, with that project's PHP version:

```bash
cd www/shop
danav composer install
danav artisan migrate
danav npm install
danav shell
```

For a project with Vite or Astro, run its development server or build it like this:

```bash
danav dev
danav build
```

[Node.js, pnpm and Vite](/DanavBox/features/frontend-tooling/) shows how to open the server at `https://<app>.loc`, and how to choose a Node.js version.

## Remove a project

```bash
danav rm shop              # the folder and its PHP setting
danav rm shop --drop-db    # its database too
```

`rm` lists what it will delete and asks first.

:::danger
This cannot be undone. Export the database and push your code before you confirm.
:::

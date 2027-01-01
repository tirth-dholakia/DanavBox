---
title: Control panel
description: Manage services, projects, databases and logs from a web page.
---

```bash
danav panel
```

Open the address it prints in your browser. Press Ctrl+C in the terminal to close the panel. After updating DanavBox, restart it; the page tells you when that is needed.

From the page you can:

- start and stop optional services
- on the **Projects** page, see each project's type, folder and address, change its PHP version, and create a new PHP, Laravel or WordPress project
- in a project, run `composer install`, `npm install` or `pnpm install`, `artisan migrate`, clear Laravel's caches, and choose the Node.js version. Only the buttons that fit the project's files are shown. These run the project's own code, so use them on projects you trust
- on the **Projects** page, share a project on the internet with a temporary address, optionally only for the email addresses you give, and stop it again. Closing the panel ends the shares it started. See the warnings for `danav share` first: anyone allowed in can see the site, and PHP errors are shown in full
- turn Xdebug on or off for each running PHP version
- on the **Databases** page, list and create databases, export one, or back up all of them into `data/backups`
- on the **Logs** page, watch the last 200 lines of a running service's log
- run `doctor`, restart or stop DanavBox
- read the output of each command

One command runs at a time. Removing projects and dropping databases stay in the terminal.

## Safety

- It only listens on `127.0.0.1`, whatever `DANAV_BIND_IP` says. Change the port with `DANAV_PANEL_PORT` in `.env`.
- The address contains a secret that changes each time you start the panel. Anyone who has it can control DanavBox.
- It runs a fixed list of `danav` commands, never text typed into the page.
- It runs in Ubuntu, not in a container, so PHP projects cannot reach Docker through it.

---
title: Control panel
description: Start services, change PHP versions and run doctor from a web page.
---

```bash
danav panel
```

Open the address it prints in your browser. Press Ctrl+C in the terminal to close the panel. After updating DanavBox, restart it; the page tells you when that is needed.

From the page you can:

- start and stop optional services
- on the **Projects** page, see each project's type, folder and address, change its PHP version, and create a new PHP, Laravel or WordPress project
- run `doctor`, restart or stop DanavBox
- read the output of each command

One command runs at a time. Removing projects, dropping databases and sharing stay in the terminal.

## Safety

- It only listens on `127.0.0.1`, whatever `DANAV_BIND_IP` says. Change the port with `DANAV_PANEL_PORT` in `.env`.
- The address contains a secret that changes each time you start the panel. Anyone who has it can control DanavBox.
- It runs a fixed list of `danav` commands, never text typed into the page.
- It runs in Ubuntu, not in a container, so PHP projects cannot reach Docker through it.

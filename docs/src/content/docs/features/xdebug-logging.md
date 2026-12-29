---
title: Xdebug and live logs
description: Step through PHP code in VS Code with Xdebug, and follow container logs in the browser with Dozzle.
---

## Switch Xdebug on and off

Xdebug is built into every PHP version but stays off, because it slows PHP down. Switching it takes about a second, and no container restarts:

```bash
danav xdebug on        # every running PHP version
danav xdebug status
danav xdebug off
```

Add a version to change only that one, such as `danav xdebug on 8.4`. The version has to be running.

The choice is kept through `danav restart`, so switch it off when you finish.

## Set up VS Code once

1. In Ubuntu, open the DanavBox folder with `code .`, so that VS Code runs inside WSL. Xdebug cannot reach a VS Code window that opened the folder from Windows.
2. Install the **PHP Debug** extension (`xdebug.php-debug`) in that window.
3. Copy the example settings. Run this from the DanavBox folder:

   ```bash
   mkdir -p .vscode && cp config/vscode/launch.json.example .vscode/launch.json
   ```

The important parts of that file are the port and the path mapping:

```json
"port": 9003,
"pathMappings": {
    "/var/www": "${workspaceFolder}/www"
}
```

If you open a single project instead, such as `www/myapp`, put `.vscode/launch.json` in that folder and use this mapping:

```json
"/var/www/myapp": "${workspaceFolder}"
```

## Debug a page

1. Run `danav xdebug on`.
2. In VS Code, press **F5** and set a breakpoint.
3. Open the page with `?XDEBUG_TRIGGER=1` at the end of its address. An "Xdebug helper" browser extension can do this for you.

Requests without the trigger run normally, without stopping.

## Debug a script

```bash
danav shell
XDEBUG_TRIGGER=1 php script.php
```

## Xdebug settings

They are in `config/php/xdebug.ini`, and apply to every version. Run `danav xdebug on` again after a change.

| Setting | Value |
|---|---|
| `xdebug.mode` | `debug` |
| `xdebug.start_with_request` | `trigger` |
| `xdebug.client_host` | `host.docker.internal` (Ubuntu) |
| `xdebug.client_port` | `9003` |
| `xdebug.idekey` | `VSCODE` |

PHP 7.4 uses Xdebug 3.1.6, the last series that supports it. The other versions use the newest Xdebug.

## If VS Code does not stop

- Check that VS Code is listening. Its status bar changes colour after you press **F5**.
- Check that `danav xdebug status` says `ON` for the PHP version of that project.
- Check that VS Code runs inside WSL, and that `pathMappings` fits the folder you opened.
- If `danav` says that the container is from before Xdebug was added, run `danav up`.

## Follow logs in the browser

Dozzle shows the logs of every container on one page, where you can follow and search them. Start it with the `logs` profile:

```bash
danav up logs
```

Open [http://127.0.0.1:8888](http://127.0.0.1:8888). `DANAV_DOZZLE_PORT` in `.env` changes the port. To start it every time, add `logs` to `COMPOSE_PROFILES`.

:::caution
Dozzle reads logs through the Docker socket and has no login. Access to that socket gives full control of Docker, even when it is mounted read-only. DanavBox therefore always binds Dozzle to `127.0.0.1`, whatever `DANAV_BIND_IP` says, and keeps its start, stop and shell features off.
:::

In a terminal, use `danav logs [service]` instead.

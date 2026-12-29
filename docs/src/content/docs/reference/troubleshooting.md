---
title: Troubleshooting
description: Find and fix problems with Docker, ports, addresses, HTTPS, DNS, PHP, Node.js and WSL2.
---

## Start with `doctor`

```bash
danav doctor
```

It checks the whole setup, shows a fix for each problem, and changes nothing. If it doesn't explain the problem, look at the logs:

```bash
danav logs           # everything
danav logs nginx     # one service
```

## Docker

**"Cannot reach Docker"**: start it with `sudo systemctl start docker`. If it is already running, your user may not be allowed to use it. Run `sudo usermod -aG docker $USER`, then `wsl --shutdown` in PowerShell, and open Ubuntu again.

**"Run danav as your normal user, not with sudo"**: run it without `sudo`. If it only works with `sudo`, use the fix above.

## A port is already in use

Find the program that has it, here for port 80:

```bash
sudo ss -lntup 'sport = :80'
```

`ss` lists Linux programs. If it shows nothing, a Windows program may have the port. Check in PowerShell as administrator:

```powershell
Get-NetTCPConnection -LocalPort 80 -State Listen
```

Stop that program, or set another port in `.env` and run `danav restart`:

```ini
DANAV_HTTP_PORT=8000
DANAV_HTTPS_PORT=8443
```

Your addresses then include the port, such as `http://demo.localhost:8000`. For port 53, see [Wildcard DNS](/DanavBox/features/wildcard-dns/#port-53-is-in-use).

## Pages

**"No DanavBox project uses this address"**: the address does not end in `.localhost` or your `DANAV_TLD_SUFFIX`. Check for a typing mistake.

**"404 Not Found"**: check that `www/<project>/htdocs` exists, contains `index.php` or `index.html`, and that the folder name is lower case.

**"The PHP version for … is not responding"**: run `danav up`, which starts every PHP version your projects use.

**"Nothing answers on port …"**: a [proxied](/DanavBox/features/reverse-proxy/) development server is stopped, or only listens on `localhost`. `danav proxy list` tells you which.

**A shared address does not open**: wait until `danav share` says "The address works now", then a minute more if you had already tried it. If pages open but links go to `.loc`, see [Share a project online](/DanavBox/features/sharing/#links-that-go-to-loc).

**`.loc` does not open, but `.localhost` does**: `.loc` needs [wildcard DNS](/DanavBox/features/wildcard-dns/). If you have set it up, run `danav dns test`.

## HTTPS

**The browser does not trust the certificate**: run `danav ssl` again, run the `certutil` line it prints in PowerShell, and close every browser window.

**Only a new project has a warning**: run `danav up`, which adds it to the certificate.

**HTTP keeps going to HTTPS after you turned the redirect off**: the browser remembers it. Clear its cache.

## PHP

**"PHP … is not running"**: start it with the command in the message, such as `danav up php82`.

**Files belong to another user**: `DANAV_UID` and `DANAV_GID` in `.env` should match `id -u` and `id -g`. Correct them, then run `danav restart`.

**A `.php-version` change has no effect**: run `danav php-sync`.

**VS Code does not stop at a breakpoint**: see [Xdebug](/DanavBox/features/xdebug-logging/#if-vs-code-does-not-stop).

**PHP is slow**: check that `danav xdebug status` says `OFF`.

## Node.js and Vite

**The wrong Node.js version**: run `danav node -v` in the project. `danav` uses the nearest `.node-version` or `.nvmrc`, and `DANAV_NODE_VERSION` if there is none. Set it with `danav node-use 22`.

**"Could not install Node.js …"**: check the version in the file that the message names. fnm does not understand `node` or `latest`; use a number or `lts/*`.

**The development server does not open**: run `danav proxy list` to see if it answers, and where. The port in the list has to match the one that `danav dev` shows. To change it, run `danav proxy add <app> <port> --force`.

**"Blocked request. This host … is not allowed"**: Vite does not know the name. `danav dev` allows the name of the project's own proxy: `<project>` or `<project>-vite`. For another name, or a server that you start in Ubuntu, add it to [`server.allowedHosts`](/DanavBox/features/reverse-proxy/#vite).

**Live reload does not connect in Laravel**: check the `hmr` line in `vite.config.js`. Its `host` has to be the proxy's name, such as `myapp-vite.loc`. See [Laravel with Vite](/DanavBox/features/frontend-tooling/#laravel-with-vite).

## Database

**The password in `.env` is not accepted**: the password is only used when `data/mysql` is first created. Put the old value back.

**The app cannot connect**: use `mysql` as the host, not `localhost` or `127.0.0.1`. Inside a container, those mean the container itself.

## WSL2

**Everything is slow**: check that DanavBox is not under `/mnt/c`. `danav doctor` warns about this. Move it to your Linux home folder, such as `~/src/DanavBox`, then run `./danav install` again to update the link.

**Windows runs low on memory**: only start the optional services you need. You can also limit WSL2 in `%UserProfile%\.wslconfig`, then run `wsl --shutdown`:

```ini
[wsl2]
memory=4GB
```

## Still stuck?

[Open an issue on GitHub](https://github.com/tirth-dholakia/DanavBox/issues) with the output of `danav doctor`. Remove anything private first.

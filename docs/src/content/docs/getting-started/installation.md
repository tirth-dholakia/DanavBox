---
title: Installation
description: Prepare WSL2 and Docker, clone DanavBox and make the danav command available everywhere.
---

## Requirements

- Windows with WSL2 and Ubuntu
- Docker Engine and the Docker Compose plugin (version 2 or later), installed inside Ubuntu
- Git

If you don't have WSL2 yet, run this in PowerShell as administrator, then restart Windows:

```powershell
wsl --install -d Ubuntu
```

Install Docker in Ubuntu with [Docker's instructions for Ubuntu](https://docs.docker.com/engine/install/ubuntu/). Then let your user run Docker without `sudo`:

```bash
sudo usermod -aG docker $USER
```

For that to take effect, run `wsl --shutdown` in PowerShell and open Ubuntu again.

## Get DanavBox

Run this in Ubuntu:

```bash
mkdir -p ~/src
cd ~/src
git clone https://github.com/tirth-dholakia/DanavBox.git
cd DanavBox
```

:::caution
Keep DanavBox in your Linux home folder, not under `/mnt/c`. Files on a Windows drive are much slower to read from WSL2.
:::

## Start it

```bash
./danav up
```

The first start takes a few minutes, because it downloads images and builds the PHP one. It also creates `.env` from `.env.example`, with your own user and group IDs filled in.

Open [http://demo.localhost](http://demo.localhost). You should see the DanavBox dashboard.

:::note
Use `./danav up` rather than `docker compose up`. It creates files that nginx needs. Run it as your normal user: `danav` refuses to run with `sudo`.
:::

## Run `danav` from any folder

```bash
./danav install
```

This links `~/.local/bin/danav` to the script in this folder, and sets up [Tab completion](/DanavBox/reference/cli-reference/#tab-completion) for Bash. For Zsh, add the line it prints to the end of `~/.zshrc`. Open a new terminal and try:

```bash
danav status
```

If the command is not found, add the line that `install` printed to your shell's settings. `danav uninstall` removes what `install` created and nothing else.

The rest of this documentation writes `danav`. If you skip this step, use `./danav` from the DanavBox folder instead.

## Check your setup

```bash
danav doctor
```

This checks Docker, your settings, containers, ports, HTTPS, DNS and the database, and shows a fix for each problem. Warnings about HTTPS are normal until you [set it up](/DanavBox/features/local-https/).

## Keep it up to date

```bash
danav update
```

This gets the newest `danav` and images, then runs `danav doctor`. See [`update`](/DanavBox/reference/cli-reference/#update) for its options.

## Next steps

- [Create your first project](/DanavBox/getting-started/quick-start/)
- [Turn on HTTPS](/DanavBox/features/local-https/)
- [Use `.loc` addresses](/DanavBox/features/wildcard-dns/)

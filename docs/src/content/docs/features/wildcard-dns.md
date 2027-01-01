---
title: Wildcard DNS
description: Make every project.loc address work in Windows without editing the hosts file.
---

Set this up once, and every `<project>.loc` address works. It is optional: `<project>.localhost` works in browsers with no setup at all.

A small dnsmasq container (`danav_dns`) answers every `*.loc` name with `127.0.0.1`. One Windows rule sends only `*.loc` lookups to it, so internet and VPN lookups stay as they are.

## Set it up

1. In Ubuntu, start the DNS container:

   ```bash
   danav dns init
   ```

   This also adds `dns` to `COMPOSE_PROFILES` in `.env`, so it starts with `danav up` from now on.

2. Run the command it prints in PowerShell, and approve the administrator prompt. It runs `scripts/setup-windows-dns.ps1`, which adds the rule to Windows' Name Resolution Policy Table (NRPT).

3. Check it in Ubuntu:

   ```bash
   danav dns test
   ```

   Or in PowerShell:

   ```powershell
   Resolve-DnsName anything.loc
   ```

`danav dns test` looks up a random name in the container, Ubuntu and Windows, and checks that internet lookups still work.

## If `.loc` stops resolving

In WSL's default network mode, Windows cannot reach DNS on `127.0.0.1`, so the rule uses WSL's own address. WSL normally keeps that address. If it changes, update the rule:

```bash
danav up
danav dns windows
```

Then run the command it prints in PowerShell.

If only the browser fails, turn off its custom "secure DNS" provider.

## Port 53 is in use

`danav` stops and tells you which address is taken. To see which program it is:

```bash
sudo ss -lntup 'sport = :53'
```

Ubuntu's `systemd-resolved` normally uses other addresses, so it does not get in the way. If it is the cause, `danav` prints the commands that fix it.

You can set another `DANAV_DNS_PORT` in `.env`, but it only works inside Ubuntu. Windows can only use port 53.

## The Windows script

`danav dns windows` prints the right command for you, so you rarely need to run the script by hand. Its options are:

| Option | What it does |
|---|---|
| `-Tld <name>` | Domain ending the rule applies to. Default: `loc` |
| `-Nameserver <address>` | Address of the DNS container. Default: `127.0.0.1` |
| `-Status` | Show the current rule and test it. Does not need administrator rights. |
| `-Remove` | Remove the rule. |

It only replaces or removes DanavBox's own rule. Rules from other programs are left alone.

## Remove it

```bash
danav dns remove
```

This stops the container, removes `dns` from `COMPOSE_PROFILES`, and prints the PowerShell command that removes the Windows rule.

## Windows setup in one step

After `danav ssl` and `danav dns init`, `danav doctor --fix-windows` prints one PowerShell command that does the Windows part of both. Run it in a normal PowerShell window and say yes to its prompts. `danav doctor --undo-windows` prints the command that reverses it.

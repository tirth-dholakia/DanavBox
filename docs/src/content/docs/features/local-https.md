---
title: Local HTTPS
description: Create a trusted certificate for every project with mkcert, and make Windows trust it.
---

Your browser runs in Windows and DanavBox runs in Ubuntu, so both need to trust the same certificate authority. You only set this up once.

## Set it up

1. In Ubuntu, create the certificate:

   ```bash
   danav ssl
   ```

   If `mkcert` is missing, `danav` offers to install it with `apt`. The command also makes Ubuntu trust the authority, which may ask for your password.

2. In PowerShell, run the `certutil` line that the command printed, and choose **Yes**. It looks like this:

   ```powershell
   certutil -user -addstore Root "\\wsl.localhost\Ubuntu\home\<you>\.local\share\mkcert\rootCA.pem"
   ```

3. Close every browser window, then open [https://demo.localhost](https://demo.localhost).

:::danger
Never share `rootCA-key.pem`, which is in the same folder. Anyone who has it can impersonate any website to your PC.
:::

## New projects

Browsers reject a bare `*.loc` wildcard, so the certificate lists each project by name as well. `danav new`, `danav up`, `danav php-use`, `danav php-sync` and `danav proxy add` create a new certificate when a project or [proxy](/DanavBox/features/reverse-proxy/) is missing or when it has less than 30 days left. You don't need to trust it again, because the authority stays the same.

`danav status` shows how long the certificate is valid.

## Redirect to HTTPS

Once there is a certificate, `http://<project>.loc` goes to `https://`. `http://<project>.localhost` is never redirected.

To serve both, set this in `.env` and run `danav restart`:

```ini
DANAV_HTTPS_REDIRECT=false
```

Browsers remember the redirect, so clear the cache if it keeps happening.

## HTTPS between projects

PHP can reach other projects by their `.loc` name from inside its container, but it does not trust the local certificate there.

## Undo it

1. In Ubuntu, run `mkcert -uninstall`.
2. In Windows, open `certmgr.msc` and delete the mkcert entry under **Trusted Root Certification Authorities**.

## Windows setup in one step

After `danav ssl` and `danav dns init`, `danav doctor --fix-windows` prints one PowerShell command that does the Windows part of both. Run it in a normal PowerShell window and say yes to its prompts. `danav doctor --undo-windows` prints the command that reverses it.

---
title: Node.js, pnpm and Vite
description: Run Node.js, npm and pnpm in DanavBox, choose a Node.js version per project, and give Vite and Astro an HTTPS address with live reload.
---

The PHP containers include Node.js, npm, pnpm and [fnm](https://github.com/Schniz/fnm), so you don't need to install any of them in Ubuntu. Inside `www/<project>`, commands run in that folder, and the files they create belong to you.

```bash
cd www/myapp
danav pnpm install
danav dev
danav build
```

## Node.js version per project

```bash
danav node-use 22        # also: 22.11.0, or lts
danav node -v
```

`node-use` downloads that version if needed, and writes `.node-version` in the project's folder. You can also write `.node-version` or `.nvmrc` yourself: the version is then downloaded the first time you run a command.

- `danav` looks in the current folder first, then upwards to the project's folder. If a folder has both files, `.node-version` is used.
- It applies to `danav node`, `npm`, `npx`, `pnpm`, `dev`, `build` and `shell`. A shell keeps the version it started with. `danav composer` uses the default version, so if a Composer script needs the project's version, run it from `danav shell`.
- fnm understands numbers, `lts/*` and names such as `lts/jod`. It does not understand `node` or `latest`.
- Projects without a file use `DANAV_NODE_VERSION` from [`.env`](/DanavBox/getting-started/configuration/), which is `lts` by default. After changing it, run `danav restart`.

Downloaded versions are kept in `data/fnm`, which all PHP versions share. To see or remove them:

```bash
danav shell -c 'fnm list'
danav shell -c 'fnm uninstall 20'
```

## npm and pnpm

`danav dev` and `danav build` use pnpm if they find a `pnpm-lock.yaml`, and npm otherwise. Options are passed on, for example `danav build --mode staging`.

pnpm keeps one copy of each package in `www/.pnpm-store` and links it into your projects, so a package that ten projects use takes up space once. The store has to be inside `www/`: links don't work between two Docker mounts, and pnpm would copy every file instead. DanavBox does not treat it as a project. To remove packages that no project uses any more:

```bash
danav pnpm store prune
```

If `package.json` has a `packageManager` field, pnpm downloads and uses that version of itself.

## Development servers

`danav dev` runs the `dev` script from `package.json` in the PHP container. Press Ctrl+C to stop it. To open it in the browser, add a [proxy](/DanavBox/features/reverse-proxy/) once:

| Tool | Command |
|---|---|
| Vite | `danav proxy add myapp 5173` |
| Astro | `danav proxy add myapp 4321` |

Then open `https://myapp.loc`. The page updates when you save a file.

For Vite and Astro, `danav dev` adds the options for you: it listens on `0.0.0.0`, uses the proxy's port, and allows the proxy's name. For other tools, set these yourself:

- **Next.js:** `danav dev -H 0.0.0.0`, and `allowedDevOrigins: ['myapp.loc']` in `next.config.js`
- **Anything else:** make it listen on `0.0.0.0`, on the proxy's port

The port is not opened on your PC or your network. Only nginx can reach it.

### Example: Vite with Tailwind CSS

A new project has no `htdocs` folder, so it can use its own name for the proxy. Run this from the DanavBox folder:

```bash
cd www
danav npm create vite@latest myapp -- --template vanilla --no-interactive
cd myapp
danav pnpm install
danav pnpm add -D tailwindcss @tailwindcss/vite
```

Create `vite.config.js`:

```js
import { defineConfig } from 'vite';
import tailwindcss from '@tailwindcss/vite';

export default defineConfig({
    plugins: [tailwindcss()],
});
```

Add this as the first line of `src/style.css`:

```css
@import "tailwindcss";
```

Then start it, and open `https://myapp.loc`:

```bash
danav proxy add myapp 5173
danav dev
```

### Example: Astro

```bash
cd www
danav npm create astro@latest blog -- --template minimal --no-install --no-git --yes
cd blog
danav pnpm install
danav proxy add blog 4321
danav dev
```

## Laravel with Vite

nginx and PHP already answer on `https://myapp.loc`, so Vite gets a second name that ends in `-vite`:

```bash
danav proxy add myapp-vite 5173
```

Tell Vite about it in `vite.config.js`. New Laravel apps already have a `server` part, so only add the `hmr` line there:

```js
export default defineConfig({
    // ...
    server: {
        hmr: { protocol: 'wss', host: 'myapp-vite.loc', clientPort: 443 },
        watch: {
            ignored: ['**/storage/framework/views/**'],
        },
    },
});
```

Then run `danav dev` and open `https://myapp.loc`. Laravel's `@vite` loads the files from `https://myapp-vite.loc`, with live reload.

- `APP_URL` in the project's `.env` has to be `https://myapp.loc`, because Vite only lets that address load its files. `danav new --type=laravel` sets it.
- Without [HTTPS](/DanavBox/features/local-https/), use `protocol: 'ws'` and `clientPort: 80`.
- After `danav build`, or when the server is stopped, Laravel uses the built files in `public/build`.

## Something is not working

- **"Nothing answers on port …"**: run `danav proxy list`. It shows whether the server answers, and where it runs.
- **"Port … is also in use in Ubuntu"**: a proxy tries Ubuntu before the PHP container. Stop the other program, or choose another port with `danav proxy add myapp 5174 --force`.
- **Laravel's page has no styles after a crash**: delete `public/hot`, which Vite leaves behind if it could not stop properly.
- **The wrong Node.js version**: run `danav node -v` in the same folder. A `.node-version` or `.nvmrc` in a subfolder goes before the one in the project's folder.
- **"This PHP container is from before fnm and pnpm were added"**: run `danav up`.

---
title: Node.js, Python and other servers
description: Give Vite, Astro, Next.js, Python and other development servers their own HTTPS address with danav proxy.
---

PHP projects get an address by themselves. For a development server that runs on its own port, add a proxy:

```bash
danav proxy add shop 5173
```

`https://shop.loc` then goes to port 5173. `http://shop.localhost` works too, with no DNS setup. WebSockets pass through, so live reload works.

DanavBox must be running. The server itself can be started before or after. It can run in Ubuntu, or in the PHP container with [`danav dev`](/DanavBox/features/frontend-tooling/). If both answer on that port, Ubuntu's is used.

## Let nginx reach the server

`danav dev` does this for Vite and Astro, so you can skip this part if you use it. For a server that you start in Ubuntu:

nginx runs in a container, so it cannot reach a server that only listens on `localhost`. **Make the server listen on `0.0.0.0`.** Vite, Astro and Next.js also refuse host names they don't know, so allow yours.

| Tool | Port | Start it with |
|---|---|---|
| Vite | 5173 | `npm run dev -- --host 0.0.0.0` |
| Astro | 4321 | `npm run dev -- --host 0.0.0.0` |
| Next.js | 3000 | `npm run dev -- -H 0.0.0.0` |
| FastAPI | 8000 | `uvicorn main:app --reload --host 0.0.0.0` |
| Django | 8000 | `python manage.py runserver 0.0.0.0:8000` |

:::caution
With `0.0.0.0`, the server also listens on WSL's own network address. In WSL's default network mode, that is normally only reachable from your PC. In `mirrored` mode, other devices on your network may reach the port too, depending on the Windows firewall.
:::

### Vite

In `vite.config.js`:

```js
export default defineConfig({
  server: { allowedHosts: ['shop.loc'] },
});
```

Without this, Vite answers with "Blocked request". Addresses ending in `.localhost` are always allowed.

### Astro

In `astro.config.mjs`, with Astro 5.4 or later:

```js
export default defineConfig({
  server: { allowedHosts: ['shop.loc'] },
});
```

### Next.js

In `next.config.js`:

```js
module.exports = {
  allowedDevOrigins: ['shop.loc'],
};
```

### Django

In `settings.py`:

```python
ALLOWED_HOSTS = ['shop.loc']
CSRF_TRUSTED_ORIGINS = ['https://shop.loc']
```

## List, change and remove

```bash
danav proxy list                    # addresses, and whether each server answers
danav proxy add shop 3000 --force   # use another port
danav proxy remove shop
```

`danav status` shows your proxies too, and `danav doctor` warns when a server does not answer.

- **Names** can use lower-case letters, numbers and hyphens. A proxy cannot use `demo`, or the name of a project with an `htdocs` folder, because PHP answers there. Use a second name for its Vite server, such as `shop-vite`.
- **Proxies are kept** through `danav restart`. Each one is a file in `config/nginx/proxies`, which `danav up` writes again, so don't edit it.
- **Your own nginx files** can go in the same folder, with names ending in `.conf`. `danav` does not change or remove them.

## HTTPS

`danav proxy add` adds the name to the certificate if you have [set up HTTPS](/DanavBox/features/local-https/). `http://shop.loc` then goes to `https://`, the same as for PHP projects. The server itself keeps using plain HTTP.

`.loc` addresses need [wildcard DNS](/DanavBox/features/wildcard-dns/) or a hosts entry.

## "Nothing answers on port …"

This page, with status 502, comes from nginx. The server is stopped, or it only listens on `localhost`. `danav proxy list` tells you which:

- **"nothing answers on port 5173"**: start the server, and check its port.
- **"the server on port 5173 only accepts connections from Ubuntu itself"**, or from `danav_php84` itself: make it listen on `0.0.0.0`.

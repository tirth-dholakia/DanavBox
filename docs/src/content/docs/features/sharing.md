---
title: Share a project online
description: Give a local project a temporary public HTTPS address with danav share, for webhooks and previews.
---

```bash
danav share shop
```

This gives `shop` a temporary public address such as `https://some-random-words.trycloudflare.com`, through a [Cloudflare Quick Tunnel](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/). Use it to receive webhooks, test on a phone or show your work to someone. You don't need a Cloudflare account, and nothing is installed in Ubuntu.

It works for projects in `www/` and for [proxied](/DanavBox/features/reverse-proxy/) development servers. DanavBox must be running.

Cloudflare needs anything from a few seconds to about 10 minutes to publish the address. **Wait for "The address works now" before you open it.** If you open it too early, your PC may remember for a minute or so that it doesn't exist.

:::caution
Anyone who has the address can open the project while it is shared. DanavBox shows PHP errors in full, which can reveal code and passwords, so don't share a project with real customer data. Switch [Xdebug](/DanavBox/features/xdebug-logging/) off first.
:::

## Stop sharing

Press Ctrl+C, or close the terminal. From another terminal:

```bash
danav status             # shows what is shared, and where
danav share stop shop
```

`danav down` and `danav restart` stop every share too. The next share gets a different address.

## Only let some people in

```bash
danav share shop --allow-email asha@example.com --allow-email '*@example.org'
```

Visitors enter their email address, and Cloudflare sends a PIN to those you allowed. Repeat the option for more people. `*@example.org` allows a whole domain; keep the quotes.

**Leave this off for webhooks.** Services such as Stripe or GitHub cannot enter a PIN.

## Webhooks

Give the service the public address followed by your route, such as `https://some-random-words.trycloudflare.com/webhooks/stripe`. The address changes each time, so update it there after you share again. In Laravel, exclude the route from CSRF protection.

## Links that go to `.loc`

Your app still sees its local host name, `shop.loc`. The public name is in the `X-Forwarded-Host` header. Apps that build full addresses from the host name may therefore send visitors to `https://shop.loc`, which only opens on your PC. Relative links, such as `/cart`, always work.

| App | What to do |
|---|---|
| WordPress, made by this version of `danav new` | Nothing. `wp-config.php` uses the public address while you share. Addresses saved inside posts still point to `.loc`. |
| Older WordPress projects | Add the lines below to `wp-config.php`. |
| Laravel | Trust the proxy, as shown below. Links made outside a web request, such as in queued emails, still use `APP_URL`. |
| Vite, Astro and Next.js | Usually nothing, because they see the `.loc` name you already allowed. |

### WordPress

In `wp-config.php`, put this just above the line `define( 'WP_HOME', …`:

```php
if ( preg_match( '/^[a-z0-9-]+\.trycloudflare\.com$/D', $_SERVER['HTTP_X_FORWARDED_HOST'] ?? '' ) ) {
	$danav_host = $_SERVER['HTTP_X_FORWARDED_HOST'];
	$danav_scheme = 'https';
	$_SERVER['HTTPS'] = 'on';
}
```

### Laravel

In `app/Providers/AppServiceProvider.php`, with Laravel 11 or later:

```php
public function boot(): void
{
    if ($this->app->environment('local')) {
        \Illuminate\Http\Middleware\TrustProxies::at('*');
    }
}
```

## Limits

From [Cloudflare's documentation](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/):

- Quick Tunnels are for testing and development, with no uptime guarantee.
- At most 200 requests at the same time. More get a `429` error.
- Server-Sent Events do not work. WebSockets do.

The `demo` dashboard cannot be shared, because it shows details of your PC.

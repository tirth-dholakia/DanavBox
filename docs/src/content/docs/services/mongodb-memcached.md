---
title: MongoDB and Memcached
description: Add a MongoDB database or a Memcached cache next to MariaDB and Redis.
---

Both are off until you ask for them:

```bash
danav up mongo memcached
```

| Profile | Service | From Windows programs | From your apps | Login |
|---|---|---|---|---|
| `mongo` | MongoDB 8 | `127.0.0.1:27017` | `mongo:27017` | `danav` / `danav` |
| `memcached` | Memcached | not opened | `memcached:11211` | none |

Every PHP image includes the `mongodb` and `memcached` extensions. To stop one of these services, see [Stop a service](/DanavBox/services/optional-profiles/#stop-a-service).

## MongoDB

Connect from your app with:

```text
mongodb://danav:danav@mongo:27017
```

`danav status` shows the address and login while it is running. The data is in `data/mongo`, and is kept when you stop the service.

You can change the image, port and login in `.env`. See [MongoDB settings](/DanavBox/getting-started/configuration/#mongodb).

Unlike the services that stay on `127.0.0.1`, MongoDB's port follows `DANAV_BIND_IP`. If you share ports with your network, [change the password](/DanavBox/getting-started/configuration/#default-passwords) first.

:::caution
- The user and password are only applied when `data/mongo` is first created. Editing them later does not change the database.
- Do not change the major version of `DANAV_MONGO_IMAGE` with existing data.
- `danav db backup-all` does not include MongoDB. Back it up yourself with `mongodump`.
:::

## Memcached

Use `memcached` as the host and `11211` as the port. It has no password, is only reachable from DanavBox's containers, and keeps nothing when it stops.

# DanavBox backlog

Ideas from comparing DanavBox with Devilbox. Not yet scheduled.

1. **Database version per project.** (In progress on branch `feat/db-versions`: extra `mariadb10` and `mysql8` servers. `./danav db` takes `--server`. Still to do: `new` and `rm --drop-db` use only the main server, and `doctor` does not check the extras' passwords.) Let each project choose its MySQL, MariaDB or PostgreSQL version, as PHP already does, instead of one `DANAV_DB_IMAGE` for everything. Today switching versions with existing data is unsafe (see README, Settings).
2. **Optional MongoDB and Memcached profiles.** Add them next to Redis, using the same profile pattern as `storage` and `search`.
3. **Stronger default logins.** Warn in `./danav doctor` when the example passwords (`danavadmin`/`danavsecret`, `postgres`/`postgres`) are still in use, especially if ports are shared.
4. **PHP 8.1 (and older only if needed).** 7.4 is end-of-life. Add 8.1 before any versions older than that.
5. **Windows setup in one step.** Replace the separate DNS and certificate PowerShell steps with one `danav doctor --fix-windows` command that prints the command and has a matching undo.
6. **Scheduled backups.** Run `./danav db backup-all` on a timer, keep the last few copies, and report failures in `./danav doctor`.

Sources: https://devilbox.readthedocs.io/en/latest/features.html and https://github.com/cytopia/devilbox

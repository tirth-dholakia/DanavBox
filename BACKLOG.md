# DanavBox backlog

Ideas from comparing DanavBox with Devilbox. Not yet scheduled.

1. **Database version per project.** Partly done: optional `mariadb10` and `mysql8` servers, and `./danav db --server`. Still to do: let `new` and `rm --drop-db` use those servers, have `doctor` check their passwords, and offer other PostgreSQL versions.
2. **Optional MongoDB and Memcached profiles.** Done: `./danav up mongo memcached`. Still to do: include MongoDB in `db backup-all`.
3. **Stronger default logins.** Done: `./danav doctor` warns about running services with an example password. It reads `.env`, so it does not notice a server that still has the old one.
4. **PHP 8.1 (and older only if needed).** Done: 8.1 added. Add versions older than 7.4 only if a project needs one.
5. **Windows setup in one step.** Replace the separate DNS and certificate PowerShell steps with one `danav doctor --fix-windows` command that prints the command and has a matching undo.
6. **Scheduled backups.** Run `./danav db backup-all` on a timer, keep the last few copies, and report failures in `./danav doctor`.

Sources: https://devilbox.readthedocs.io/en/latest/features.html and https://github.com/cytopia/devilbox

# Frappe HR on Olares

A self-hosted [Frappe HR 16](https://github.com/frappe/hrms) chart for
[Olares](https://olares.com), built on the official multi-arch ERPNext 16
image with Frappe HR baked in, a bundled MariaDB 11.8 database and a bundled
Redis 7.4 cache/queue.

This is an independent chart, not the ERPNext build shipped in the Olares
Market. It is designed to be installed on any Olares instance (amd64 or arm64)
and published from your own GitHub repository.

## What you get

- Frappe HR 16.60.2, including the Frappe framework and ERPNext 16
- MariaDB 11.8 for the site database
- Redis 7.4 for cache, background jobs and realtime websocket messages
- Persistent site files, attachments, MariaDB data and Redis queue in the app
  data volume
- Daily site backup (database + files) with 14-day retention
- Public entrance protected by Frappe HR's own login; public self-signup is
  disabled so only registered or invited users can sign in
- Runs as uid/gid 1000, non-root, all Linux capabilities dropped
- Multi-arch image: `amd64` and `arm64`

## Requirements

- Olares `>= 1.12.6`
- A node with `amd64` or `arm64`
- `olares-cli` logged in (`olares-cli profile list`)
- Roughly 4 GiB of RAM free and 5 GiB of disk for a small team

No separate database or Redis app is required. MariaDB and Redis are included
in this chart and their data is kept in the app's own data volume.

## Install

### From a GitHub release

```bash
curl -LO https://github.com/abidals/Frappe-HR-Olares/releases/download/v1.0.5/frappehr-1.0.5.tgz
olares-cli market upload frappehr-1.0.5.tgz
```

Then open **Market → Local Sources → Upload → Frappe HR → Install** and enter
the Administrator email and password on the install screen. Using the UI keeps
the password out of your shell history.

If you prefer the CLI, the required environment variables must be supplied at
install time. Note that `--env` exposes the password to your process list and
shell history:

```bash
olares-cli market install frappehr -s upload --version 1.0.5 --watch \
  --env ADMIN_EMAIL=you@example.com \
  --env ADMIN_PASSWORD='choose-a-strong-password'
```

### From source

```bash
git clone https://github.com/abidals/Frappe-HR-Olares.git
cd Frappe-HR-Olares
olares-cli chart lint ./frappehr
olares-cli chart package ./frappehr -o dist
olares-cli market upload dist/frappehr-1.0.5.tgz
```

Then install `frappehr` from the Local Sources upload bucket as above.

### Image

The chart uses the multi-arch image `ghcr.io/abidals/frappehr:v16.60.2-r4`.
It is built from the official `frappe/erpnext:v16.62.0` image with the
upstream Frappe HR `v16.60.2` release baked in.

The image must be publicly pullable. If the GHCR package is private, make it
public in **GitHub → your profile → Packages → frappehr → Package settings →
Danger Zone → Change visibility → Public**.

To rebuild it, see [PLAN-frappehr.md](PLAN-frappehr.md) and the
`image/Dockerfile`. The GitHub Actions workflow template lives at
`image/github-actions-build-image.yml`; copy it to
`.github/workflows/build-image.yml` in a repository where your token has
workflow scope if you want automated rebuilds.

## First start

The first start creates the MariaDB database, installs ERPNext and Frappe HR
and creates the site with the Administrator email and password you entered.
This can take several minutes. Find the app URL under **Settings →
Applications** (or `olares-cli settings apps list`).

After logging in:

1. Complete the setup wizard (company name, currency, chart of accounts and
   HR settings).
2. Change the Administrator password if needed (`Settings → Users`).
3. Add employees and users. Public signup is disabled; invite people from the
   User list or use employee onboarding. Link each employee to their User in
   the Employee record (`user_id`); the `/hrms` PWA only signs in users that
   have an active Employee. The Administrator account has no Employee by
   default, so use the Desk for setup and administration.
4. Configure outgoing email (Settings → Email Account / Outgoing Mail Server)
   if you want Frappe HR to send notifications. SMTP ports 465 and 587 are
   allowed out of the sandbox.
5. Set up leave policies, shifts, payroll structures and tax slabs as needed.

## Data, storage and backups

| What | Where | Survives upgrade | Survives uninstall |
| --- | --- | --- | --- |
| Site files, attachments, site config, encryption key | `Data/frappehr/sites` | Yes | Yes (unless `--delete-data`) |
| MariaDB data directory | `Data/frappehr/mariadb` | Yes | Yes (unless `--delete-data`) |
| Redis queue (AOF) | `Data/frappehr/redis` | Yes | Yes (unless `--delete-data`) |
| Daily backups | `Data/frappehr/sites/frappehr.local/private/backups` | Yes | Yes (unless `--delete-data`) |
| MariaDB root password | `Data/frappehr/secrets/db-root-password` | Yes | Yes (unless `--delete-data`) |

A backup is written daily at 03:00 by the `frappehr-site-backup` CronJob using
`bench --site frappehr.local backup --with-files`, and files older than 14
days are removed. The Job is labeled to keep Olares mesh/Linkerd sidecars out,
so it reaches `Completed` instead of hanging and blocking future runs; it also
has a 30-minute deadline and one-hour TTL cleanup. To take an immediate
backup, run the command inside the app container.

The MariaDB root password is generated once and kept with the data. The
Administrator password is stored in a Kubernetes Secret and is only applied
when the site is first created; changing it in the install dialog does not
reset an existing site.

## Upgrade

```bash
# edit the chart, then bump both versions together
# frappehr/Chart.yaml:          version
# frappehr/OlaresManifest.yaml: metadata.version
olares-cli chart lint ./frappehr
olares-cli chart package ./frappehr -o dist
olares-cli market upload dist/frappehr-<new>.tgz
olares-cli market upgrade frappehr -s upload --version <new> --watch
```

The site directory and the MariaDB data directory are not touched by a chart
upgrade. Frappe runs schema migrations on startup; watch the `init-frappehr`,
`backend` and `scheduler` logs until the site responds.

For a Frappe HR or ERPNext version change, read the upstream release notes,
take a backup, update the Dockerfile arguments and `image.tag`, rebuild the
image, then bump the chart version. See the upgrade runbook in
[PLAN-frappehr.md](PLAN-frappehr.md).

To reinstall while keeping data, uninstall without `--delete-data` and install
again with the same `ADMIN_EMAIL` and `ADMIN_PASSWORD`. The existing site keeps
its Administrator password; the install dialog value only sets a password when
the site is created. If the password was changed inside Frappe HR, keep using
that password after reinstall, or reset it with `bench set-admin-password`.

## Access and users

The entrance is public so the login page is reachable. Frappe HR's own login
is the access control. Public self-signup is disabled in the site config and
in Website Settings, so only registered or invited users can sign in.

Frappe HR roles (Employee, HR User, HR Manager, Payroll Manager, etc.) are
managed inside the app under **Users and Permissions**. Use the least
privilege role that lets each person do their job.

## AI note

Frappe HR 16 core does not ship a configurable OpenAI-compatible AI endpoint
or an LLM feature. The chart therefore does not wire the Olares Router or the
local AI API. If you later add an AI app that supports a custom base URL, point
it at the Olares Router; do not expect this core chart to call a model.

## Security

- The public entrance only reaches the nginx frontend. MariaDB and Redis have
  no entrance and no NodePort.
- The database root password is not in a ConfigMap, values file or environment
  literal; it lives in a 0600 file on the private app data volume and is read
  by the MariaDB entrypoint via `MARIADB_ROOT_PASSWORD_FILE`.
- The Administrator password is stored in a Kubernetes Secret, not in the
  chart or app data.
- The only root container is the trusted `beclab/aboveos-busybox` permissions
  init container. It performs non-recursive `chown` only.
- No `chown -R` at runtime. No privileged or host-network containers. No
  cluster RBAC objects.
- Outbound ports are limited to SMTP 465/587.
- Uploads are size-limited and the entrance proxy timeout is disabled only to
  allow legitimate long requests; nginx still enforces a 2 GiB body limit.

## Troubleshooting

```bash
olares-cli market status frappehr -s upload
olares-cli cluster pod list -n frappehr-<owner>
olares-cli cluster container logs frappehr-<owner>/<pod>/init-frappehr
olares-cli cluster container logs frappehr-<owner>/<pod>/backend
olares-cli cluster container logs frappehr-<owner>/<pod>/mariadb
olares-cli settings apps list
```

If the image cannot be pulled, confirm the GHCR package is public and that
`image.repository` / `image.tag` in `frappehr/values.yaml` match the published
tags.

If the first start takes longer than the init container's readiness window,
watch `init-frappehr`; Frappe HR installs ERPNext first and then Frappe HR,
which is the slowest part. Do not delete the app while the site is being
created.

## License

The chart is MIT licensed. Frappe HR, ERPNext and the Frappe framework are
GPL-3.0; see the upstream repositories for their licenses.

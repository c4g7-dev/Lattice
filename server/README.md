# Lattice Server

One machine, one domain, one installer: a Matrix server on which every part of Lattice works:
sign-in through Matrix Authentication Service (QR sign-in on Android included), voice channels,
calls and 1440p screen share over LiveKit, TURN for strict networks, and push notifications
for Lattice for Android without Google services.

```sh
git clone https://github.com/c4g7-dev/Lattice.git && cd Lattice/server
sudo ./lattice-server install
```

Lattice Server is configuration, not a fork: every component is the **official upstream image**,
pinned to a released version, and one command moves the pins to the newest releases
([Staying current](#staying-current)).

- [What you get](#what-you-get)
- [Requirements](#requirements)
- [Quick start (10 minutes)](#quick-start-10-minutes)
- [What the installer does](#what-the-installer-does)
- [Everyday commands](#everyday-commands)
- [Checking a server: the doctor](#checking-a-server-the-doctor)
- [Staying current](#staying-current)
- [Backups](#backups)
- [Invite links](#invite-links)
- [Your own settings](#your-own-settings)
- [Two ways to run it: Compose or the playbook](#two-ways-to-run-it-compose-or-the-playbook)
- [Playbook preset](#playbook-preset)
- [How it fits together](#how-it-fits-together)
- [Limits and open points](#limits-and-open-points)
- [Licences](#licences)

## What you get

| Part | Component | Why Lattice needs it |
| --- | --- | --- |
| Homeserver | [Synapse](https://github.com/element-hq/synapse) with [PostgreSQL](https://www.postgresql.org/) | Chat, rooms, spaces, voice channels (rooms of type `org.matrix.msc3417.call`) |
| Accounts | [Matrix Authentication Service](https://github.com/element-hq/matrix-authentication-service) (MAS) | OAuth 2.0 sign-in of the desktop and Android apps, QR sign-in, registration tokens, the account page |
| Calls | [LiveKit](https://github.com/livekit/livekit) SFU | Calls, voice channels, screen share; VP9 and AV1 enabled for sharp shared text |
| Call access | [MatrixRTC Authorization Service](https://github.com/element-hq/lk-jwt-service) (lk-jwt-service) | Turns a Matrix sign-in into a LiveKit token; advertised as a `livekit` transport with `livekit_service_url`, which Lattice for Android needs |
| TURN | LiveKit's built-in TURN (UDP and TLS) | Calls through NAT and firewalls that allow only HTTPS |
| Push | [ntfy](https://ntfy.sh/) | The push server and Matrix push gateway of Lattice for Android: its own push connection finds it by itself (`io.lattice.push` in `.well-known`), and the ntfy app can use it as its UnifiedPush distributor ([Push](#push-iolatticepush-in-well-known)) |
| Front door | [Traefik](https://traefik.io/) | TLS from Let's Encrypt, routing, TURN over TLS on its own port |
| Discovery | nginx | `/.well-known/matrix/{server,client,support}` |
| Invite links | Lattice's invite service: one Python file of [`invites/`](invites), run on the official [Python](https://www.python.org/) image | Discord-style invite links for spaces (`https://matrix.example.org/invite/…`), private spaces included, with a helper account that only invites; on by default ([Invite links](#invite-links)) |
| Optional | [Element Web](https://github.com/element-hq/element-web) (upstream for now: a Lattice web image follows after the next upstream sync), [Ketesa](https://github.com/etkecc/ketesa) (admin UI), [Draupnir](https://github.com/the-draupnir-project/Draupnir) (moderation), [coturn](https://github.com/coturn/coturn) (legacy one-to-one calls of other apps) | Asked during install, off by default |

Tuned for Lattice out of the box: MatrixRTC transports and `rtc_foci` discovery, delayed events
and sticky events (call memberships), the rate limits calls need, 512 MB uploads (Traefik's
read timeout raised to match), LiveKit codecs opus, RED, VP8, H.264, VP9 and AV1, the Docker
network's MTU matched to the uplink, and no hairpin NAT: services reach each other's public
names inside the server.

## Requirements

- **A Linux machine** with a public IPv4 address: a VPS, or a home server with ports forwarded.
  x86-64 or arm64.
- **2 CPU cores and 2 GB RAM** for a few dozen people; 4 GB with Element Web, Draupnir or more
  users. 20 GB disk plus your media.
- **Uplink**: the SFU forwards every stream to every viewer. A 1440p screen share is about
  10–15 Mbit/s; with five people watching, plan for 50–75 Mbit/s upstream.
- **Software**: Docker Engine 24 or newer with the Compose plugin (2.20 or newer), Python 3.8+,
  OpenSSL, curl, iproute2 (`ip`, `ss`). On Debian and Ubuntu:
  `apt install docker.io docker-compose-v2 python3 openssl curl iproute2`, or Docker's own
  packages.
- **A domain**, e.g. `example.org`. User IDs look like `@name:example.org`; the server itself
  runs at `matrix.example.org`.

### DNS

| Name | Type | Points at |
| --- | --- | --- |
| `matrix.example.org` | A (and AAAA) | the server |
| `ntfy.example.org` | A (and AAAA) | the server (if ntfy is on) |
| `element.example.org` | A (and AAAA) | the server (if Element Web is on) |
| `example.org` | A (and AAAA) | the server, **or** keep your website there and serve two small files |

If `example.org` stays on another web server, that server must answer
`https://example.org/.well-known/matrix/server` and `.../client` (the installer prints both
files, with the header `Access-Control-Allow-Origin: *`), or redirect `/.well-known/matrix/` to
`https://matrix.example.org/.well-known/matrix/`.

### Ports

Open these in the firewall, and forward them on a home router:

| Port | Protocol | What |
| --- | --- | --- |
| 80 | TCP | Let's Encrypt, redirect to HTTPS |
| 443 | TCP | HTTPS: Matrix, sign-in, federation, LiveKit signalling, push |
| 5349 | TCP | TURN over TLS (LiveKit) |
| 3478 | UDP | TURN and STUN (LiveKit) |
| 7881 | TCP | LiveKit media over TCP |
| 7882 | UDP | LiveKit media (all calls share this one port) |
| 30000–30199 | UDP | TURN relay (LiveKit); the range is asked during install |
| 443 | UDP | only with HTTP/3 on (`HTTP3_ENABLED=yes`) |
| 3479, 49160–49200 | UDP/TCP | only with coturn on |

All port numbers can be changed in `settings.env`. Behind another reverse proxy that owns 443
(it forwards to `HTTPS_PORT`), Traefik also listens on 443 inside its Docker network, not
published, so that services which look up `https://<domain>/.well-known` the standard way,
such as lk-jwt-service checking a caller over federation, still reach it.

## Quick start (10 minutes)

1. Point the DNS records above at the server and open the ports.
2. On the server:

   ```sh
   git clone https://github.com/c4g7-dev/Lattice.git
   cd Lattice/server
   sudo ./lattice-server install
   ```

   (Only `server/` is needed: the app's code lives in submodules that are not checked out.)

3. Answer the questions: your domain, the admin's name, whether `example.org` points here,
   sign-up mode, ntfy, invite links, the optional parts, the public IP, the server's upload bandwidth and
   the TURN relay ports. Every question has a default.
4. The installer starts everything and prints the admin's initial password, a registration
   token, the URLs and the result of each step.
5. In Lattice (desktop or Android), sign in with homeserver `example.org`. Change the admin's
   password on the account page (`https://matrix.example.org/auth/account/`).
6. Check from outside, e.g. on your laptop: `server/doctor example.org`.

Without questions (scripts, cloud-init):

```sh
sudo ./lattice-server install --non-interactive \
  --set DOMAIN=example.org --set SERVE_APEX=yes --set PUBLIC_IPV4=203.0.113.10 \
  --set ACME_EMAIL=admin@example.org
```

`--dry-run` writes the whole configuration into the instance directory and validates it with
`docker compose config`, without pulling or starting anything.

## What the installer does

1. Checks the tools, Docker access and the ports in use (`ss`), and finds a private subnet no
   other network on the machine uses, the uplink's MTU and the public address.
2. Writes your answers to `/opt/lattice-server/settings.env`.
3. Generates every secret **locally with OpenSSL's random generator**, once: database
   passwords, Synapse's signing key, MAS's encryption secret and RSA and EC signing keys, the
   LiveKit API secret, application service tokens, the client secret of lattice-server's own
   MAS admin client, the admin's initial password. They go to
   `secrets.env` (mode 600) and nowhere else; the files Docker mounts are rendered from it.
   Running the installer again keeps them.
4. Copies the pinned versions (`versions.env`) and renders the configuration from
   [`templates/`](templates).
5. Pulls the images, starts the stack, waits until Synapse and MAS answer.
6. Creates the admin account and a registration token for 10 sign-ups through MAS's
   [admin API](https://element-hq.github.io/matrix-authentication-service/topics/admin-api.html),
   with a client of its own (client credentials, `urn:mas:admin`). The request travels over
   standard input into a helper inside the Synapse container, so no password or token ever
   appears on a command line where `ps` could show it. The admin API listens only on MAS's
   internal port; Traefik does not route to it.
7. Prints the DNS records, the ports, the URLs and how to check the server.

Running `install` again is safe: it asks again with your previous answers as defaults, keeps
secrets and accounts, and restarts only what changed.

The instance directory (`/opt/lattice-server`, or `--dir`, or `LATTICE_DIR`), mode 700:

```
settings.env            your answers (edit, then: lattice-server apply)
secrets.env             every secret (mode 600; back it up, never share it)
versions.env            the pinned images of this server
versions.history/       pins before each update (for rollback)
compose.yaml            generated
compose.override.yaml   yours, optional (Compose merges it)
config/                 generated configuration; config/secrets/ rendered from secrets.env
config/synapse/homeserver.d/   your own Synapse settings (never overwritten)
config/mas/config.local.yaml   your own MAS settings (never overwritten)
data/                   databases, media, certificates, invite links, ntfy and Draupnir state
backups/                lattice-server backup and the dumps taken before updates
```

## Everyday commands

```
lattice-server status                 containers, and updates if the weekly check found any
lattice-server logs synapse           follow one service's log
lattice-server user add alice         create an account (prints a password once)
lattice-server user add bob --admin
lattice-server token --uses 5 --days 7   a registration token
lattice-server apply                  after editing settings.env or a git pull
lattice-server down | up | restart [SERVICE]
lattice-server compose ...            any docker compose command on this instance
lattice-server help
```

`install` links the script to `/usr/local/bin/lattice-server`.

## Checking a server: the doctor

`server/doctor` checks a Matrix server from outside, the way Lattice uses it, with nothing but
Python's standard library. It works for any server, not only this one:

```sh
server/doctor example.org --ntfy ntfy.example.org
lattice-server doctor              # on the server, with all settings filled in
lattice-server doctor --local      # ignore DNS, ask this machine (before DNS exists)
lattice-server doctor --deep       # also the full call path with a short-lived admin session
```

It checks `.well-known` (server, client, CORS, `rtc_foci`), the TLS certificate, client API
versions, MAS discovery and dynamic client registration, MAS's `/login` compatibility layer,
federation and signing keys, `/_matrix/client/v1/rtc/transports` (a `livekit` transport with
`livekit_service_url`), lk-jwt-service (`/healthz`, `/sfu/get`), the LiveKit WebSocket,
the media TCP port, TURN over UDP and TLS (with a real STUN request), ntfy (its Matrix gateway,
the `io.lattice.push` key and whether a phone may subscribe without an account), and the
invite service: the `io.lattice.invites` key, `/_lattice/invites/v1/info` and CORS, the
helper account's registration (Synapse accepts its token and reaches the service) and the
invite page. With a token (`--token`, or `--deep`) it also creates a private room, gets a
LiveKit token from `/sfu/get` like Lattice for Android, opens the LiveKit WebSocket with it,
asks the invite service about the room with the access token, checks that the service refuses
the OpenID token for that and verifies it for a redeem, then leaves and forgets the room. Every line is PASS, WARN or FAIL, and a FAIL says how to fix it.

## Staying current

Lattice Server stays close to upstream so that new releases and security fixes arrive without
effort:

- **No forks, no patches.** Synapse, MAS, LiveKit, lk-jwt-service, ntfy, PostgreSQL, Traefik,
  nginx, Python and the optional parts are the projects' own images, unchanged. Lattice adds
  configuration (the [templates](templates), the [playbook preset](ansible/lattice.yml)) and one
  small program, the [invite service](invites/lattice_invites.py), which runs on the official
  Python image from a read-only mount: there is no image of Lattice's own to build or update.
- **Pinned, never `:latest`.** [`versions.env`](versions.env) names one released version of
  each image; what runs is exactly what you can look up.
- **Updating is one command.**

  ```sh
  lattice-server check-updates     # newest stable releases, with release-note links; changes nothing
  lattice-server update --dry-run  # what update would change; changes nothing
  lattice-server update            # dump the databases, bump the pins, pull, restart, run the doctor
  lattice-server rollback          # back to the pins of before the last update
  ```

  `update` looks up each project's newest stable release (GitHub releases, or the registry for
  PostgreSQL and nginx: no drafts, no pre-releases), checks that the image exists, shows what
  changes with links to the release notes, asks, keeps the previous pins in
  `versions.history/` and dumps both databases to `backups/pre-update-<time>/` before it touches
  anything. Major versions (and 0.x minors) are held back until you pass `--allow-major` after
  reading their notes; `--only SYNAPSE_IMAGE,MAS_IMAGE` limits it to some parts.
- **A weekly check**, report only: `sudo lattice-server timer enable` installs a systemd timer
  (or a cron job) that runs `check-updates`; `lattice-server status` then shows what is new.
- **Automatic patch updates, opt-in**: `sudo lattice-server timer enable --auto-patch` makes
  the weekly run `lattice-server auto-patch` instead. It installs only patch-level releases:
  the same major.minor (for PostgreSQL, whose x.y releases are its bug-fix releases, the same
  major). Each run:
  1. runs the doctor and keeps its results,
  2. keeps the current pins and dumps both databases (`backups/pre-update-<time>/`; nothing
     changes if the dump fails),
  3. bumps only the patch-level pins whose images exist, pulls and restarts,
  4. runs the doctor again: if the server does not come up, or the doctor reports a failure
     that was not there before, it rolls back to the previous pins on its own (and restores the
     databases too if the previous versions no longer start), then runs the doctor once more
     and logs whether the server is as it was,
  5. logs every step to `auto-patch.log` in the instance directory (and the journal), keeps
     the five newest dumps, and records the remaining minor and major updates for
     `lattice-server status`.

  New minor and major versions always wait for `lattice-server update`. A run that rolled back
  exits with an error, so `systemctl --failed` shows it.
- **Lattice's own changes** arrive with `git pull` in the clone, then `lattice-server apply`.
  Pins of a newer clone can be taken over with `lattice-server update --repo-pins`.
- **In this repository**, `server/tools/bump-pins` reports newer releases, `--write` bumps
  `versions.env` and prints the diff, and `--verify` checks that every pin exists. The workflow
  [`.github/workflows/server.yml`](../.github/workflows/server.yml) runs the checks on every
  change and the look-up weekly, writing the proposed diff into the run's summary (it never
  pushes).

Rolling back images is safe within a release series; Synapse and MAS migrate their databases
forward on start, and if an older version refuses the newer schema, restore the dump taken
before the update: `lattice-server restore-db /opt/lattice-server/backups/pre-update-<time>`.

A new PostgreSQL major version (held back by default) needs a dump and restore:
`lattice-server backup`, change `POSTGRES_IMAGE`, move `data/postgres` aside,
`lattice-server restore <backup>`.

Where Lattice's settings live, if you want to compare with upstream's documentation:

| Setting | File |
| --- | --- |
| MatrixRTC transports, experimental features, rate limits, uploads | [templates/synapse/homeserver.yaml.tmpl](templates/synapse/homeserver.yaml.tmpl) |
| Codecs, ports, TURN, webhook | [templates/livekit/livekit.yaml.tmpl](templates/livekit/livekit.yaml.tmpl) |
| lk-jwt-service as an application service | [templates/compose.yaml.tmpl](templates/compose.yaml.tmpl), [templates/synapse/lk-jwt-service.yaml.tmpl](templates/synapse/lk-jwt-service.yaml.tmpl) |
| Sign-in, registration | [templates/mas/config.yaml.tmpl](templates/mas/config.yaml.tmpl) |
| Routes, timeouts, TURN over TLS | [templates/traefik/](templates/traefik) |
| Discovery (`rtc_foci`, MAS issuer) | [templates/wellknown/](templates/wellknown) |
| Push | [templates/ntfy/server.yml.tmpl](templates/ntfy/server.yml.tmpl) |
| Invite links | [invites/lattice_invites.py](invites/lattice_invites.py), [templates/synapse/lattice-invites.yaml.tmpl](templates/synapse/lattice-invites.yaml.tmpl), the `invites` service in [templates/compose.yaml.tmpl](templates/compose.yaml.tmpl) |

## Backups

```sh
lattice-server backup               # backups/lattice-backup-<time>.tar
lattice-server backup --no-media    # without uploaded media (smaller)
lattice-server restore FILE.tar     # on this machine or a fresh one (install Lattice Server's
                                    # clone first; no install run needed)
```

A backup holds both databases (`pg_dump`), `settings.env`, `secrets.env`, `versions.env`,
your own settings, media, certificates, the invite links (a consistent copy of the invite
service's SQLite database, taken while it runs) and the state of ntfy and Draupnir. **It contains every
secret**: keep it as private as the server and copy it off the machine. Without
`secrets.env` (Synapse's signing key above all) a restored server cannot federate as before.

Run as root, or as a member of the `docker` group: files that belong to the containers'
users (Synapse's are uid 991) are then packed and unpacked in a short-lived container, with
their owners kept.

`restore` puts the files back, starts PostgreSQL with fresh databases (UTF-8, C collation, as
Synapse requires), restores both dumps and empties `e2e_one_time_keys_json`, so that clients
upload new one-time keys instead of reusing ones that were handed out after the dump.

## Invite links

Lattice's **Invite people** dialog shows a link like `https://matrix.example.org/invite/Ab3dE9xY`;
whoever opens it lands in the space, private spaces included, whichever homeserver their
account is on. Lattice Server's invite service makes these links work. It is on by default.

- **The helper account** `@lattice-invites:example.org` is a Synapse application service
  (registration `config/synapse/lattice-invites.yaml`, its two tokens generated into
  `secrets.env`). It has no password and cannot sign in, and its namespace is that one user,
  exclusively. It joins a space when someone who may invite there invites it (Lattice's **Turn
  on invite links** does that), invites the people who redeem a link, and never sends messages.
  Kicked or banned, it forgets the space and the space's links stop working (Lattice's **Turn
  off invite links** kicks it).
- **The page** at `https://matrix.example.org/invite/<code>` shows the space's name, topic and
  number of members, **Open in Lattice** (`lattice://invite?url=…`), how to join from inside the
  app, and a link to the latest release for people without Lattice. It loads nothing from
  anywhere else.
- **Discovery**: `.well-known/matrix/client` carries
  `"io.lattice.invites": {"base_url": "https://matrix.example.org/_lattice/invites"}`. Where the
  key is missing, Lattice offers address links (`matrix.to`) for public spaces only.
- **Rules**: a link expires after 30 minutes, 1, 6 or 12 hours, 1 or 7 days, or never, and
  allows 1, 5, 10, 25, 50 or 100 uses, or any number. People already in the space are not
  counted; bans and the space's rules win. About 10 redeems a minute per address and per user,
  and 20 new links an hour per user.
- **Who may do what**: creating, listing and revoking links take the caller's Matrix access
  token, which the service checks with Synapse inside the Docker network (`/account/whoami`), so
  only this server's users manage links. Redeeming takes an OpenID token instead, which the
  service checks with the caller's homeserver (`.well-known/matrix/server`, otherwise port 8448;
  this server's own users with Synapse directly), so people of any server can join; it only ever
  invites the token's own user. An OpenID token never manages links: the apps give one to the
  invite service of whichever server a link comes from, which could otherwise replay it here.
  With federation off, only this server's users can redeem. Other servers must have public
  addresses.
- **Storage**: SQLite in `data/invites/`, included in `lattice-server backup`. Links that expired,
  were revoked or were used up are deleted 30 days later.
- **The program** is one file, [`invites/lattice_invites.py`](invites/lattice_invites.py), Python's
  standard library only, run on the official `python` image (`PYTHON_IMAGE` in `versions.env`,
  updated like every other pin) as an unprivileged user with a read-only root file system.
  Logs: `lattice-server logs invites`. Its tests: `python3 -m unittest discover -s server/tests`.
- **Turning it off**: answer no during install, or set `INVITES_ENABLED=no` in `settings.env`
  and run `lattice-server apply`. The service, its routes, the `.well-known` key and the
  registration go away and existing links stop working; the helper account stays a member of
  its spaces until their admins remove it.

### The API in brief

Base URL `https://matrix.example.org/_lattice/invites`, JSON in and out, CORS open. Two kinds of
token:

- *access*: the session's Matrix access token, `Authorization: Bearer <access token>`, for an
  account on this server. The apps send it only to the invite service their own homeserver
  names in its well-known, on the homeserver's own origin. A good token is remembered for up to
  5 minutes, a refused one for 1 minute, both by the token's SHA-256 only.
- *OpenID*: a token from `POST /_matrix/client/v3/user/{userId}/openid/request_token`, sent as
  `Authorization: Bearer <access_token>` and `X-Matrix-Server-Name: <matrix_server_name>`. The
  apps ask for one after **Join** is pressed and give it to that link's service only.

| Method and path | Token | Does |
| --- | --- | --- |
| `GET /v1/info` | | `{"version": 1, "bot_user_id", "link_base"}` |
| `POST /v1/spaces/{roomId}/links` | access | creates a link: `{"expires_in_s": 604800 \| null, "max_uses": 10 \| null}`, 201 with the link object `{"code", "url", "space_id", "created_by", "created_at", "expires_at", "max_uses", "uses"}` (times in ms, null for no limit) |
| `GET /v1/spaces/{roomId}/links` | access | `{"links": [...]}`: the space's active links, newest first |
| `DELETE /v1/links/{code}` | access | revokes a link: its creator, or anyone with `state_default` power in the space |
| `GET /v1/links/{code}` | | preview: `{"code", "space_id", "name", "topic", "member_count", "expires_at"}` |
| `POST /v1/links/{code}/redeem` | OpenID | the helper account invites the caller: `{"space_id", "via"}` to join with |
| `GET /v1/health` | | for the doctor: whether Synapse accepts the helper account's token and reaches the service |

Creating and listing need the helper account in the space with the space's `invite` power,
and the caller joined with the same. Errors are `{"errcode", "error"}`: `M_MISSING_TOKEN` and
`M_UNKNOWN_TOKEN` (401, no or a refused access token: an OpenID token is refused there too),
`M_UNAUTHORIZED` (401, no or a refused OpenID token), `M_FORBIDDEN` (403), `M_NOT_FOUND`
(404), `M_LIMIT_EXCEEDED` (429, with `retry_after_ms`), `M_BAD_JSON` (400),
`LATTICE_BOT_NOT_IN_SPACE` (409), `LATTICE_INVITE_INVALID` (410, with `reason`: `expired`,
`used_up`, `revoked` or `unknown`), and `M_UNKNOWN` (502) when the homeserver cannot be reached.
This is version 1 of the contract that Lattice for the desktop (1.12.36-lattice.21) and Lattice
for Android (26.11.1-lattice.21) are built against.

## Your own settings

Generated files are rewritten by `install`, `apply` and `update`. Your own changes go where
nothing overwrites them:

- **Synapse**: any `*.yaml` in `config/synapse/homeserver.d/` (loaded after the generated file;
  your keys win). Example, SMTP or a different retention.
- **MAS**: `config/mas/config.local.yaml` (merged over the generated file). Example, SMTP for
  password recovery; the file has a commented example.
- **Compose**: `compose.override.yaml` (resource limits, extra services, other volumes).
- **Traefik**: another `*.yml` in `config/traefik/dynamic/`.
- **Everything the installer asked**: `settings.env`, then `lattice-server apply`. `apply`
  restarts exactly the services whose configuration changed (each carries a hash of its files
  in a label), and nothing when nothing changed. A few more
  switches live there: `NTFY_PRIVATE=yes` (ntfy for accounts only, except the topics push
  uses, see [Push](#push-iolatticepush-in-well-known)), `INVITES_ENABLED`
  ([invite links](#invite-links)), `HTTP3_ENABLED`,
  `RTC_ADVERTISE_STABLE=yes` (also advertise the stable `m.livekit` transport;
  off because Lattice for Android picks the first transport), `MAX_UPLOAD_MB`, ports,
  `BIND_IP`, `LATTICE_MTU`, `UPLINK_MBPS` and `EGRESS_BUDGET_MBPS` (see below).

### Call budget: `io.lattice.media` in `.well-known`

How much a screen share may cost the server is a question of its upload bandwidth, which only
the server's owner knows. The installer asks for it (`UPLINK_MBPS`, default 100) and publishes
80 % of it in `https://<domain>/.well-known/matrix/client`:

```json
"io.lattice.media": {
  "server_egress_budget_mbps": 80
}
```

`server_egress_budget_mbps` is the total the SFU may send for one screen share, to all
viewers together; Lattice uses it to choose the share's bitrate and resolution for the number
of people watching (today the apps carry their own default). Set `EGRESS_BUDGET_MBPS` in
`settings.env` to publish a different value, then `lattice-server apply`. Lattice's apps read
the key from a coming release on; other clients ignore it.

### Push: `io.lattice.push` in `.well-known`

With ntfy on (the default), `https://<domain>/.well-known/matrix/client` names it:

```json
"io.lattice.push": {
  "ntfy_url": "https://ntfy.example.org"
}
```

Lattice for Android's own push connection, which it keeps where no distributor app such as
ntfy is installed, reads the key when it registers (when the app starts) and subscribes there
instead of at ntfy.sh, so notifications pass through no one else's server. A server picked by
hand under *Push server* still comes first; a server without the key, or one whose ntfy cannot
be used (unreachable, or refusing the subscription), means ntfy.sh, and the app tries this
server's ntfy again at most once a day, when it starts. The app only takes an
`https` address of a host and an optional port. Turning ntfy off (`NTFY_ENABLED=no`, then
`lattice-server apply`) removes the key, and phones move to ntfy.sh the next time the app
starts. Where another web server serves the domain's `.well-known`, copy the key from
`config/wellknown/matrix/client`.

**Private ntfy** (`NTFY_PRIVATE=yes`): everything needs an account except UnifiedPush topics,
`up` followed by 12 random characters, which anybody may publish to (the homeserver) and
subscribe to (the phones, which have no account):

```yaml
auth-default-access: deny-all
auth-access:
  - "*:up*:read-write"
```

The topic's long random name is its secret, as with UnifiedPush everywhere: nobody can list
topics, and reading one means knowing its name. The rate limits stay as they are; pushes count
against the phone that subscribed, and the homeserver's requests are exempt. Other topics need
an account (`lattice-server compose exec ntfy ntfy user add NAME`, then
`ntfy access NAME 'mytopic' read-write`). `lattice-server doctor` checks the key and tries a
subscription without an account.

Test mode: `--self-signed` (`TLS_MODE=selfsigned`) makes a self-signed certificate and lets the
services accept each other's. Apps do not trust it; use it on a test machine only. A complete
test server on a machine that runs other things, with a made-up domain, on loopback, and on
ports that are free:

```sh
lattice-server --dir ~/lattice-test install --non-interactive --self-signed \
  --set DOMAIN=lattice.test --set SERVE_APEX=yes --set COMPOSE_PROJECT=lattice-test \
  --set BIND_IP=127.0.0.1 --set PUBLIC_IPV4=127.0.0.1 \
  --set HTTP_PORT=28080 --set HTTPS_PORT=28443 --set TURN_TLS_PORT=25349 \
  --set TURN_UDP_PORT=23478 --set LIVEKIT_TCP_PORT=27881 --set LIVEKIT_UDP_PORT=27882 \
  --set TURN_RELAY_START=31000 --set TURN_RELAY_END=31019
lattice-server --dir ~/lattice-test doctor --local --deep   # no DNS needed
lattice-server --dir ~/lattice-test down                    # stop it
sudo rm -rf ~/lattice-test     # its data belongs to the containers' users (Synapse: uid 991)
```

`doctor --local` resolves the server's names to `BIND_IP` itself; for curl use
`--resolve matrix.lattice.test:28443:127.0.0.1`.

## Two ways to run it: Compose or the playbook

Lattice Server comes in two forms, and both follow upstream the same way:

- **`lattice-server` (Docker Compose), recommended for a new server.** One machine, one
  directory, one script; the whole stack is one readable `compose.yaml` and a dozen config
  files. Nothing is needed on your own computer, there is no SSH or Ansible to learn, and
  `docker compose` remains usable directly. This is what the quick start uses.
- **`lattice-playbook` with
  [matrix-docker-ansible-deploy](https://github.com/spantaleev/matrix-docker-ansible-deploy)**,
  for people who already run that playbook, manage several servers, or want its 100-odd extra
  services (bridges, bots, other clients). The playbook is included unchanged as the git
  submodule `server/playbook`; Lattice adds only [`ansible/lattice.yml`](ansible/lattice.yml).

The Compose stack was written from the same lessons as a production playbook setup (the
transports Lattice for Android needs, codecs, MTU, upload limits, backups), so neither form is
a second-class one.

## Playbook preset

```sh
cd InterCom/server
./lattice-playbook init matrix.example.org example.org     # inventory in server/ansible/inventory/
$EDITOR ansible/inventory/host_vars/matrix.example.org/vars.yml
./lattice-playbook install                                 # roles + ansible-playbook setup.yml
./lattice-playbook user admin --admin
./lattice-playbook doctor
```

Needs Ansible on your computer and SSH to the server, as the playbook's
[prerequisites](https://github.com/spantaleev/matrix-docker-ansible-deploy/blob/master/docs/prerequisites.md)
describe. `init` links the preset into the inventory (so it follows `git pull`) and writes a
`vars.yml` with fresh secrets; your `vars.yml` is read after the preset and wins.

What the preset sets: MAS with registration tokens, MatrixRTC without hosting Element Call, the
transports list reduced to the `livekit` entry Lattice for Android needs, LiveKit's codecs, ntfy,
512 MB uploads, Traefik's read timeout, and Element Web off. If the uplink's MTU is below
1500, create the playbook's Docker networks with that MTU first (see the comment in the preset).

Staying current with the playbook means moving the submodule:
`./lattice-playbook check-updates` shows upstream's new commits and their CHANGELOG headings
(and says when `matrix_playbook_migration_validated_version` has to be raised after reading
them), `./lattice-playbook update` moves to upstream's head, installs the roles and runs the
playbook and the doctor, `./lattice-playbook rollback` goes back. The images are pinned by the
playbook's roles and move with it.

## How it fits together

```
             :443 HTTPS                              :5349 TURN/TLS
Internet ──► Traefik ─┬─ matrix.example.org/_matrix ─────────► Synapse ──► PostgreSQL
                      ├─ matrix.example.org/auth, /login ────► MAS ──────► PostgreSQL
                      ├─ /livekit-jwt-service ───────────────► lk-jwt-service ──► LiveKit API
                      ├─ /livekit-server (WebSocket) ────────► LiveKit
                      ├─ /.well-known/matrix ────────────────► nginx
                      ├─ /invite, /_lattice/invites ─────────► invite service ──► Synapse
                      └─ ntfy.example.org ───────────────────► ntfy
Media:  clients ──► :7882/udp, :7881/tcp, :3478/udp (TURN), :30000-30199/udp ──► LiveKit
```

- The services share one private Docker network with a fixed subnet. Traefik has a fixed
  address there and answers to the public names (network aliases), so Synapse pushing to
  `ntfy.example.org`, and lk-jwt-service checking an OpenID token at `matrix.example.org`, stay
  inside the machine (no hairpin NAT on the router). Synapse may reach exactly that one address
  despite its private-range blocklist.
- lk-jwt-service runs as a Synapse application service (MSC4502, MSC4512), the only mode from
  its 0.11 on, and still serves the `/sfu/get` endpoint Lattice for Android uses today. LiveKit
  tells it through a webhook when someone drops off, so nobody lingers in a voice channel.
- Synapse delegates authentication to MAS; Traefik sends `/_matrix/client/*/login`, `logout`
  and `refresh` to MAS's compatibility layer, so older clients and bots sign in too.
- The invite service is an application service of Synapse: Synapse sends it the helper
  account's invites, kicks and bans (with `hs_token`), and it acts as the helper account on
  Synapse's internal address (with `as_token`). Neither token leaves the machine.
- Traefik reads its routes from files, so it needs no access to the Docker socket.

## Limits and open points

- **Call budget**: the server publishes it (`io.lattice.media`, see
  [above](#call-budget-iolatticemedia-in-well-known)); Lattice's apps read it from a coming
  release on.
- **Voice channels** are created by the apps (a room with the call type). Lattice Server does
  not create a starter space.
- **IPv4 for media**: LiveKit announces the IPv4 address you give (or discovers it); IPv6-only
  clients use TURN.
- **TURN relay range**: 200 UDP ports by default (30000–30199), asked during install. Docker
  publishes every port of the range separately; with its default userland proxy that is one
  small `docker-proxy` process per port, which costs some memory and start-up time. On a very
  small machine choose a narrower range, or set `"userland-proxy": false` in
  `/etc/docker/daemon.json`.
- **Element Web**, not a Lattice web build, is what the optional web client runs. A Lattice
  web image follows after the next upstream sync of the web fork; the switch will be one pin.
- **Playbook variant, invite links**: the preset does not run the invite service yet; with
  the playbook, Lattice offers address links for public spaces only.
- **Playbook variant, push**: the preset runs ntfy but does not advertise it in `.well-known`
  (`io.lattice.push`) yet, so Lattice for Android's own push connection uses ntfy.sh there
  unless the user sets the push server by hand.
- **Playbook variant, account creation**: `lattice-playbook user` hands the password to Ansible
  in a mode-600 file, but upstream's `register-user` task then passes it to `mas-cli` on the
  server's command line. The Compose variant never does.

## Licences

Lattice Server's own files (scripts, templates, preset) are under this repository's licence,
the [AGPL-3.0](../LICENSE). The components run unchanged from their projects' official images, under their own
licences:

| Component | Licence |
| --- | --- |
| Synapse, Matrix Authentication Service, lk-jwt-service, Element Web | AGPL-3.0 (Element offers commercial licences too) |
| LiveKit | Apache-2.0 |
| ntfy | Apache-2.0 or GPL-2.0 (dual) |
| Traefik | MIT |
| PostgreSQL | PostgreSQL License |
| nginx | BSD-2-Clause |
| Python | Python Software Foundation License 2.0 |
| coturn | BSD-3-Clause |
| Ketesa | Apache-2.0 |
| Draupnir | AFL-3.0 (with parts under other free licences, see its LICENSES folder) |
| matrix-docker-ansible-deploy (the submodule) | AGPL-3.0 |

Running these images, unmodified, on your own server is what their licences allow; offering a
modified AGPL component to others over a network would oblige you to publish your changes.

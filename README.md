# HA MQTT Store

![Release](https://img.shields.io/github/v/release/jasakuva/JASA_HAMQTT_STORAGE?display_name=tag&sort=semver)
![Tests](https://img.shields.io/badge/tests-62%20passing-2ea44f)
![Python](https://img.shields.io/badge/python-3.12%2B-3776ab)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-336791)
![Podman](https://img.shields.io/badge/containers-Podman-892ca0)

HA MQTT Store is a Python/Flask application for collecting Home Assistant and MQTT data into PostgreSQL with pgvector support. It preserves raw source messages while also parsing useful scalar and nested JSON values into historical observations.

> **Documentation:** More detailed deployment, architecture, database schema, table relationships, field definitions, and practical SQL examples are available in the [project Wiki](https://github.com/jasakuva/JASA_HAMQTT_STORAGE/wiki). Start with the [Database Schema and SQL guide](https://github.com/jasakuva/JASA_HAMQTT_STORAGE/wiki/Database-Schema-and-SQL) for database usage.

> **Current status:** Active development. The local dashboard, live MQTT/HA tiles, historical graphs, CSV export, authentication, and core ingestion workflows are implemented. Production hardening, advanced MQTT decoders, retention jobs, and several HA/linking workflows remain planned.

> **Current release:** **0.3.5-rc4** is the current prerelease from the `feature-autoupdate` branch. It includes adaptive MCP history aggregation for `15m`, `1h`, and `1d` levels, automatic sensor-aware method selection, and power-to-energy integration. It is not the stable release; production installations should remain on `0.3.4` until a stable `0.3.5` is published. See [`docs/RELEASE_NOTES.md`](docs/RELEASE_NOTES.md) and the [0.3.5-rc4 GitHub prerelease](https://github.com/jasakuva/JASA_HAMQTT_STORAGE/releases/tag/v0.3.5-rc4).

Repository: [github.com/jasakuva/JASA_HAMQTT_STORAGE](https://github.com/jasakuva/JASA_HAMQTT_STORAGE)

## December 2026 roadmap: reliable operations and better exports

The next planned release is **0.3.6**, focused on making Linux/Docker deployments
safe and predictable for operators while continuing to improve the data-export
workflow.

Planned release goals:

- One reliable operator workflow for starting, stopping, restarting, updating,
  checking status, viewing logs, and diagnosing the HAMQTT stack.
- Dependency-aware startup that waits for PostgreSQL and Redis, runs migrations,
  verifies the web health endpoint, and reports clear failures.
- Safe immutable-image updates that preserve database, application, and backup
  data and do not affect unrelated containers on the host.
- Recovery from partially recreated or stale containers, including backup-service
  restart failures.
- Host-side diagnostics for HAMQTT services without giving the web application
  direct access to the Docker socket.
- A documented and tested Ubuntu recovery procedure for common startup, update,
  migration, and health-check failures.
- Continued CSV export improvements, including time-aligned wide-format output,
  selectable timestamp precision, chronological ordering, and clear handling of
  missing values.

This roadmap is work in progress. The release will be published only after the
start, restart, update, migration, backup, and recovery workflows have been
validated without removing persistent data.

## Features currently available

- PostgreSQL 17 with pgvector 0.8.7.
- Flask dashboard and browser UI.
- MQTT worker with scalar and nested JSON payload parsing.
- Home Assistant WebSocket state synchronization worker.
- Raw MQTT message storage and normalized observation history.
- MQTT topic overview with topic IDs, topic names, message counts, and recent messages.
- MQTT topic history with parsed fields, current values, observations, and raw message history.
- Field-specific value history linked to each observation's originating raw MQTT message.
- Main dashboard with PostgreSQL counts, live MQTT feed, and sampled Home Assistant state snapshot.
- Redis-backed dashboard cache that keeps the live UI responsive without replacing PostgreSQL history.
- Interactive Plotly graphs for up to four historical HA entities or MQTT fields, with stable `1h`, `6h`, `1d`, and `all` range controls.
- CSV export for up to ten historical HA entities or MQTT fields.
- Wide-format CSV export aligns selected datasets by timestamp and can aggregate
  timestamps to one-second buckets while retaining the last duplicate value.
- Shared Graph/Export catalog filtering that hides Zigbee2MQTT `bridge` system topics while retaining their stored MQTT data.
- Local web authentication with first-run account setup, hashed passwords, authenticated sessions, logout, and CSRF protection.
- Settings subpages for Authentication, Data sources, Logs, and Backups.
- PostgreSQL 17-compatible pgBackRest full and differential backup service with schedule/retention profiles, portable custom-format dumps, backup history, and error reporting.
- Authenticated portable-dump upload, validation, recovery, rollback, and maintenance mode through a dedicated recovery service.
- Published GHCR images and a self-contained first-install script for Linux Docker hosts.
- Operator-controlled version deployment through the documented deployment scripts.
- SQLAlchemy models and Alembic migrations.
- Basic JSON API and `/health` endpoint.

Detailed worker heartbeats, ingestion freshness monitoring, and a full system-health dashboard are planned; see the [self-diagnostics and monitoring roadmap](docs/IMPLEMENTATION_PLAN.md#phase-9---self-diagnostics-and-monitoring).

For the full implementation status, see [`docs/IMPLEMENTATION_PLAN.md`](docs/IMPLEMENTATION_PLAN.md). For restarting or resuming work later, see [`docs/RESTART_GUIDE.md`](docs/RESTART_GUIDE.md).

## Architecture

The local stack contains these services:

| Service | Container | Purpose |
|---|---|---|
| PostgreSQL | `hamqtt-postgres` | Durable database and pgvector |
| Migration | `hamqtt-migrate` | Runs `alembic upgrade head` |
| Web | `hamqtt-web` | Flask/Gunicorn UI on port 8000 |
| MQTT worker | `hamqtt-mqtt-ingestor` | Connects to configured MQTT brokers |
| HA worker | `hamqtt-ha-ingestor` | Connects to configured Home Assistant instances |
| MCP | `hamqtt-mcp` | Read-only AI access to stored HA/MQTT data |
| Backup | `hamqtt-backup` | pgBackRest PostgreSQL backup worker |

The PostgreSQL data is stored in the named Podman volume `hamqtt-postgres-data`.

## Simple Linux installation with published images

For a new Linux host with Docker Engine and Docker Compose v2, download the
self-contained installer directly from `master`. With `wget`:

```bash
wget -O install-hamqtt.sh \
  https://raw.githubusercontent.com/jasakuva/JASA_HAMQTT_STORAGE/master/deploy/install.sh
chmod +x install-hamqtt.sh
./install-hamqtt.sh
```

Or with `curl`:

```bash
curl -fsSLo install-hamqtt.sh \
  https://raw.githubusercontent.com/jasakuva/JASA_HAMQTT_STORAGE/master/deploy/install.sh
chmod +x install-hamqtt.sh
./install-hamqtt.sh
```

The installer defaults to the `latest` published image tag and creates
`./jasa_hamqtt_storage`. To install a fixed release instead, run:

```bash
./install-hamqtt.sh --version 0.3.4
```

Only the installer file is required. It generates the Compose configuration,
secrets, pgBackRest configuration, and PostgreSQL initialization SQL; creates
the persistent resources; pulls the images; runs migrations; and starts the
complete stack. See [`deploy/README.md`](deploy/README.md) for requirements,
installed files, management commands, and data-safety guidance.

## Installation with Podman

The documented local setup uses Podman and `podman-compose`. It works on Windows through the Podman machine and is also suitable for Linux.

### Prerequisites

Install either:

- Git
- Python 3.12 or newer for local development commands
- Podman and `podman-compose` (preferred), or Docker Engine with Docker Compose

On Windows, make sure the Podman machine is initialized and running. The commands below use PowerShell syntax where applicable.

### 1. Clone the repository

```powershell
git clone https://github.com/jasakuva/JASA_HAMQTT_STORAGE.git
cd JASA_HAMQTT_STORAGE
```

### 2. Create local environment configuration

Copy the example file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set a local PostgreSQL password. At minimum:

```dotenv
POSTGRES_PASSWORD=change-this-development-password
```

`.env` contains local configuration and must not be committed. The repository `.gitignore` is configured to exclude it.

For a production or HTTPS deployment, set a unique `SECRET_KEY` and change `SESSION_COOKIE_SECURE=true`. The default session duration is 365 days and can be changed with `SESSION_DAYS`.

### 3. Start the container engine

Podman is the preferred and tested engine. On Windows, or on Linux/macOS setups
that use a Podman machine, start it when required:

```powershell
podman machine start
```

If the machine is already running, Podman will report that and no action is needed.

Docker Engine with the Docker Compose plugin is supported by the Unix launcher
as a fallback. Do not mix Podman and Docker for one installation.

### 4. Validate and start the services

Windows with Podman:

```powershell
podman-compose config
update-hamqtt.cmd
```

Linux or macOS with automatic engine selection:

```bash
chmod +x hamqtt.sh
./hamqtt.sh update
```

The Unix launcher prefers Podman with `podman-compose`, then falls back to
Docker with `docker compose`. Select explicitly when both are installed:

```bash
./hamqtt.sh --engine podman update
./hamqtt.sh --engine docker update
```

The first-install commands build the application images, start PostgreSQL and
Redis, wait for health checks, apply database migrations, and only then start
the web, MQTT, Home Assistant, MCP, cleanup, backup, and recovery services.

Open the application at:

```text
http://localhost:8000
```

On the first visit, create the administrator username and password. The login session is remembered for 365 days by default. You can change the credentials later from **Settings → Authentication**.

If the credentials are forgotten, run this from the project directory and restart the web service:

```powershell
podman-compose run --rm --no-deps web python -m hamqtt_store.cli reset-auth
podman-compose up -d --no-deps web
```

The next visit opens the account setup page again. The reset marker is stored in the persistent `hamqtt-app-data` volume.

The migration service normally exits successfully after applying the migrations. The database, web, MQTT, HA, and backup services should remain running. If migration fails, inspect it with `podman-compose logs migrate`; application services intentionally remain stopped.

## Verify the installation

Check service status:

```powershell
podman-compose ps -a
```

Check the application and database:

```powershell
curl -sS http://localhost:8000/health
podman-compose exec postgres pg_isready -U hamqtt -d hamqtt_store
```

Expected application response:

```json
{"database":"ok","status":"ok"}
```

Expected services:

- `hamqtt-postgres` — healthy
- `hamqtt-web` — running
- `hamqtt-mqtt-ingestor` — running
- `hamqtt-ha-ingestor` — running
- `hamqtt-migrate` — exited with status 0 after migration

The `hamqtt-mcp` container is also available. Configure it under **Settings → Data sources → AI / MCP service**; MCP is disabled by default and currently supports only read-only access.

## Configure Home Assistant and MQTT

The workers intentionally remain idle until enabled connections and subscriptions have been configured in the application database.

Use the web UI's **Settings → Data sources** page to configure:

- Home Assistant URL and access token.
- MQTT broker host, port, credentials, and TLS settings.
- MQTT topic subscription filters.

After configuration, inspect the worker logs if data does not appear:

```powershell
podman-compose logs mqtt-ingestor
podman-compose logs ha-ingestor
podman-compose logs web
```

## MQTT history workflow

1. Open **MQTT data**.
2. The upper topic list shows topic ID, topic name, message count, and last-seen time.
3. The lower recent-message list shows topic ID, topic name, payload type, payload, and received time.
4. Select **View history** for a topic.
5. The topic page shows current parsed fields, observation history, and raw message history.
6. Select **View values** for a field.
7. The field page shows newest-first values and an expandable raw MQTT message for each observation.

Each observation is linked to its source message through `mqtt_observations.source_message_id`.

## Dashboard, graphs, and export

The main dashboard combines durable database counters with a small live-data path. MQTT and Home Assistant workers write compact updates to Redis after their PostgreSQL writes. The browser polls the MQTT endpoint every two seconds and a sampled Home Assistant endpoint every ten seconds, updating only the feed tiles. Redis is best-effort and bounded; PostgreSQL remains the source of truth for history, graphs, and exports.

The **Graphs** page reads historical HA state and MQTT observation rows, supports one to four selected series, and uses Plotly zooming, a range slider, and stable HTML buttons for `1h`, `6h`, `1d`, and `all`. The **Export CSV** page reads the same historical sources, supports one to ten selected series, and returns a wide time-aligned CSV with one timestamp column and one column per selected series. Timestamp aggregation to one-second buckets is enabled by default; duplicate values for one dataset in the same second use the last observation, while users can clear the checkbox to retain exact timestamp precision. Rows are chronological, and missing values are empty rather than forward-filled or interpolated. Both selectors hide `zigbee2mqtt/bridge` and descendant system topics; this filtering does not delete previously stored MQTT messages or observations.

See [`docs/DASHBOARD_DATA_FLOW.md`](docs/DASHBOARD_DATA_FLOW.md) for the complete live-data flow, Redis keys, polling behavior, graph downsampling, export format, and troubleshooting steps.

## Authentication

On a new installation, open the web UI and complete the one-time setup at `/setup` with a username and password of at least six characters. The application stores a password hash, not the plaintext password. After setup, application pages require login at `/login`; use **Sign out** in the top bar to end the session.

State-changing form submissions use CSRF tokens, and changing the account credentials invalidates existing sessions. The unauthenticated `/health` endpoint remains available for container health checks. Review [`docs/SECURITY_TODO.md`](docs/SECURITY_TODO.md) before exposing the service beyond a trusted network; HTTPS, throttling, audit logging, and other production hardening are not supplied by the local Flask deployment alone.

## MCP service

The optional MCP service exposes read-only tools and resources for Home Assistant entities, state history, MQTT topics, messages, parsed fields, current values, and the object catalog. Use `get_home_assistant_history` only for newest-first raw history with `entity_id` and `limit`. Use the `get_home_assistant_history_aggregated` tool for time-bounded aggregation with `aggregation_level` `15m`, `1h`, or `1d`; the old `interval` name remains accepted as a compatibility alias. With `aggregation_method=auto`, the server selects `counter_delta` for cumulative energy, `power_integral` for W/kW power sensors, and `avg` for temperature or other numeric sensors. Responses include the selected method, detection reason, value type/unit, bucket boundaries, counts, coverage, and missing-data markers. Long ranges are cursor-paginated with `next_cursor`. It never publishes MQTT messages, calls Home Assistant services, or writes to the database.

After enabling it in Settings, restart the service. The local Streamable HTTP endpoint is `http://localhost:8001/mcp`.

To connect this private endpoint to ChatGPT without publishing it on the
Internet, see [`docs/OPENAI_SECURE_MCP_TUNNEL.md`](docs/OPENAI_SECURE_MCP_TUNNEL.md).
The guide covers the OpenAI `tunnel-client` systemd service, installation and
reinstallation, protected configuration, SSH access to its loopback-only UI,
health checks, ChatGPT connector setup, and troubleshooting. The older
[`docs/CHATGPT_MCP_NGROK_SETUP.md`](docs/CHATGPT_MCP_NGROK_SETUP.md) remains an
alternative temporary public-URL workflow and is not the Secure MCP Tunnel.

## Updating an existing installation

Use the supplied launcher. It builds the images, creates missing infrastructure,
waits for PostgreSQL and Redis, applies pending migrations, recreates containers,
and verifies web health:

```bash
git fetch origin
git checkout v0.3.4
./hamqtt.sh update
```

`bash scripts/update.sh` remains available as a backward-compatible alias for
`./hamqtt.sh update`. The launcher refuses to replace an existing container that
is not recognized as belonging to HAMQTT.

The database volume is preserved during updates. Do not remove `hamqtt-postgres-data` or `hamqtt-app-data` unless you intentionally want to delete application data.

For Windows Podman users:

- `start-hamqtt.cmd` starts the stack from existing images without building.
- `stop-hamqtt.cmd` stops containers without removing them or their volumes.
- `update-hamqtt.cmd` builds and updates the stack while preserving named volumes.
- `rebuild-hamqtt.cmd` performs a no-cache rebuild and controlled recreation while preserving named volumes.

For Linux and macOS users:

```bash
./hamqtt.sh start
./hamqtt.sh stop
./hamqtt.sh update
./hamqtt.sh rebuild
./hamqtt.sh status
./hamqtt.sh logs web
```

For a Linux Docker host that should pull already-built release images from
GitHub Container Registry instead of building locally, use:

```bash
chmod +x update-from-github.sh
./update-from-github.sh 0.3.2
```

The version can be supplied as the first argument or changed in
`DEFAULT_VERSION` near the top of
[`update-from-github.sh`](update-from-github.sh). The script uses
[`compose.github.yml`](compose.github.yml), preserves named data volumes,
pulls all version-matched images before downtime, removes only recognized
HAMQTT containers, waits for PostgreSQL and Redis, runs database migrations,
and starts all application services only after migration succeeds. If the GitHub
packages are private, authenticate first with `docker login ghcr.io`.

To update or restore an earlier application version, run the deployment script
directly with an immutable tag. Database backup/recovery remains separate.

### Recovering a forgotten web password

Set both variables in `.env` before starting the web service:

```dotenv
HAMQTT_ADMIN_USERNAME=admin
HAMQTT_ADMIN_PASSWORD=replace-with-at-least-six-characters
```

Startup creates or replaces the single application user, hashes the password,
and invalidates existing sessions. Remove both variables after logging in, or
the credentials will be replaced again on every web restart.

For a first installation, build the required images with `update`:

```bash
git clone <repository-url> hamqtt-store
cd hamqtt-store
cp .env.example .env
# Edit .env and set POSTGRES_PASSWORD and deployment-specific values.
chmod +x hamqtt.sh
./hamqtt.sh update
```

After installation, `./hamqtt.sh start` starts existing images without building
or explicitly tearing down the stack. Use `update` when source or dependencies
have changed, and `rebuild` when a full no-cache build is required.

## Container-engine support

| Platform | Podman | Docker |
|---|---|---|
| Windows | Preferred and tested through the `.cmd` scripts | Manual/best effort |
| Linux | Preferred through `hamqtt.sh` | Supported fallback through `hamqtt.sh` |
| macOS | Supported through `hamqtt.sh` | Supported fallback through `hamqtt.sh` |

Podman with `podman-compose` remains the canonical project workflow. The Unix
launcher keeps one selected engine for the complete command and never switches
engines midway. Normal start, stop, update, and rebuild operations never delete
named volumes.

## Local development

Install the project and development dependencies:

```powershell
python -m pip install -e ".[dev]"
```

Run the test suite:

```powershell
python -m pytest -q
```

Run migrations against the configured database:

```powershell
python -m alembic -c config/alembic.ini upgrade head
```

Other useful checks:

```powershell
python -m compileall -q src
python tools/validate_docs.py
git diff --check
```

## Data and reset safety

The database uses the named volume `hamqtt-postgres-data`. Removing containers does not remove database data.

To intentionally reset all local database data:

```powershell
podman-compose down
podman volume rm hamqtt-postgres-data
```

Only run the volume removal command when a complete development reset is intended.

## Documentation

- [`docs/IMPLEMENTATION_PLAN.md`](docs/IMPLEMENTATION_PLAN.md) — current implementation status and remaining roadmap.
- [`docs/RELEASE_NOTES.md`](docs/RELEASE_NOTES.md) — release history.
- [`docs/RESTART_GUIDE.md`](docs/RESTART_GUIDE.md) — how to resume the project after a break.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — architecture and data model.
- [`docs/DASHBOARD_DATA_FLOW.md`](docs/DASHBOARD_DATA_FLOW.md) — dashboard live-data pipeline, graphs, CSV export, and troubleshooting.
- [`docs/POSTGRESQL_SETUP.md`](docs/POSTGRESQL_SETUP.md) — PostgreSQL/pgvector details.
- [`docs/BACKUPS.md`](docs/BACKUPS.md) — pgBackRest backup configuration, verification, and restore safety.
- [`docs/OPENAI_SECURE_MCP_TUNNEL.md`](docs/OPENAI_SECURE_MCP_TUNNEL.md) — connect the private MCP service to ChatGPT through the OpenAI Secure MCP Tunnel.
- [`docs/CHATGPT_MCP_NGROK_SETUP.md`](docs/CHATGPT_MCP_NGROK_SETUP.md) — alternative temporary ngrok connection for ChatGPT.
- [`docs/SECURITY_REVIEW.md`](docs/SECURITY_REVIEW.md) — current security review and release limitations.
- [`deploy/README.md`](deploy/README.md) — operator-controlled deployment and version restoration.

## License

No license has been selected for this repository yet. Treat the repository as private unless the owner explicitly publishes licensing terms.
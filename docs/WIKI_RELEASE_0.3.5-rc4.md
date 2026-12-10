# Release 0.3.5-rc4

Release date: 2026-12-10

HA MQTT Store `0.3.5-rc4` is a prerelease from the `feature-autoupdate` branch.
It is not a stable release.

## Highlights

- Adds one adaptive MCP aggregation tool with `15m`, `1h`, and `1d` levels.
- Adds automatic sensor-aware selection between cumulative-energy deltas,
  power integration, and ordinary numeric averaging.
- Returns power-sensor history as bucketed kWh consumption through
  `power_integral`.
- Reports the selected aggregation method and the reason for the selection to
  AI clients.
- Supports long history with cursor pagination and a 100,000-bucket safety cap.
- Publishes immutable `0.3.5-rc4` GHCR image tags without moving `latest`.

## Image packages

The release workflow publishes these packages:

- `ghcr.io/jasakuva/hamqtt-store:0.3.5-rc4`
- `ghcr.io/jasakuva/hamqtt-postgres-pgbackrest:0.3.5-rc4`
- `ghcr.io/jasakuva/hamqtt-backup-pgbackrest:0.3.5-rc4`

## Validation

- 55 Python tests passed.
- MCP tests are skipped locally because the installed MCP dependency does not
  expose the expected `MCPServer` API.
- Python compilation, documentation validation, and `git diff --check` passed.
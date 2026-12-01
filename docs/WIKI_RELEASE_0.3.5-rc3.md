# Release 0.3.5-rc3

Release date: 2026-12-01

HA MQTT Store `0.3.5-rc3` is a prerelease from the `feature-autoupdate` branch.
It is not a stable release.

## Highlights

- Fixes the MCP PostgreSQL aggregation regression by using `make_interval` for
  `15m` and `1h` bucket intervals.
- Keeps the dedicated aggregated-history schema and backwards-compatible
  raw-history tool.
- The publishing workflow creates immutable `0.3.5-rc3` tags for all three GHCR
  images and does not move `latest` for this prerelease.

## Testing the prerelease

Use the GitHub prerelease page to review the release notes, then install the
immutable image tag only in a test environment. Do not use `latest` to select
prereleases.

Application deployment uses the documented immutable-tag deployment script.

## Validation

- 55 Python tests passed.
- 10 MCP tests were skipped because the local MCP dependency does not expose the
  expected `MCPServer` API.
- Python compilation, repository validation, Compose validation, and
  `git diff --check` passed.
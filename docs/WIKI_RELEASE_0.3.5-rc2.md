# Release 0.3.5-rc2

Release date: 2026-11-11

HA MQTT Store `0.3.5-rc2` is a prerelease from the `feature-autoupdate`
branch. It is not a stable release.

## Highlights

- The publishing workflow creates the immutable `0.3.5-rc2` image tag and does
  not move `latest` for this prerelease.

## Testing the prerelease

Use the GitHub prerelease page to review the release notes, then install the
immutable image tag only in a test environment. Do not use `latest` as a way to
select prereleases.

Application deployment uses the documented immutable-tag deployment script.

## Validation

- 70 Python tests passed.
- Python compilation passed.
- Documentation validation passed.
- Root Compose configuration rendered successfully.
- `git diff --check` passed.
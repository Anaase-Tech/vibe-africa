# Technology baseline and update policy

**Reviewed:** 29 December 2026

| Area | Baseline | Policy |
|---|---|---|
| API runtime | Python 3.13 | Keep within a supported minor line; upgrade through a tested PR |
| API framework | FastAPI 0.128.x | Range constrained in `services/api/pyproject.toml`; dependency lock is required before production |
| Database access | SQLAlchemy 2.0.x + psycopg 3.x | PostgreSQL is the production system of record; never silently fall back to SQLite |
| Database CI target | PostgreSQL 18.7 | A supported, mature major line; re-evaluate before production deployment |
| Mobile target | Expo / React Native / TypeScript | Select a supported Expo SDK and matching React Native version when the mobile app workstream begins; don't guess or pin a version without checking the official compatibility matrix |
| Web | TypeScript web client | Select the framework and lockfile in a dedicated ADR before implementation |
| CI actions | checkout v7, setup-python v7, CodeQL v4 | Keep updated through Dependabot; review major changes and workflow permissions |

## Version evidence reviewed

- GitHub `actions/checkout` lists v7.0.1 as the latest release in the current release view: https://github.com/actions/checkout/releases
- GitHub `actions/setup-python` lists v7.1.0 as the latest release: https://github.com/actions/setup-python/releases
- GitHub CodeQL guidance recommends using the v4 major tag for current GitHub environments: https://github.com/github/codeql-action
- PostgreSQL's official versioning page lists PostgreSQL 18.7 as supported through 14 November 2030 and PostgreSQL 19.0 as supported through 19 November 2031: https://www.postgresql.org/support/versioning/

PostgreSQL 18 is selected for the first integration-test target rather than adopting PostgreSQL 19 immediately after its first release. This is a conservative starting baseline, not a permanent limitation; a major-version upgrade requires migration and compatibility evidence.

## Dependency locking requirement

The current `pyproject.toml` contains bounded compatibility ranges. Before production builds, generate and commit a complete lockfile with hashes using the selected package manager, then make CI install from that lockfile. Do not treat a floating dependency range as a reproducible production build.

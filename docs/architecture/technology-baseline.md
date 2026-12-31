# Technology baseline and update policy

**Reviewed:** 31 December 2026

| Area | Baseline | Policy |
|---|---|---|
| API runtime | Python 3.13 | Keep within a supported minor line; upgrade through a tested PR |
| API framework | FastAPI 0.170.x + Starlette 1.11.2 (CI resolved FastAPI 0.170.9) | Both ranges are bounded in `services/api/pyproject.toml`; update together only after API and security checks pass |
| Database access | SQLAlchemy 2.0.x + psycopg 3.x | PostgreSQL is the production system of record; never silently fall back to SQLite |
| Database CI target | PostgreSQL 18.7 | A supported, mature major line; re-evaluate before production deployment |
| Mobile target | Expo / React Native / TypeScript | Select a supported Expo SDK and matching React Native version when the mobile app workstream begins; don't guess or pin a version without checking the official compatibility matrix |
| Web | TypeScript web client | Select the framework and lockfile in a dedicated ADR before implementation |
| CI actions | checkout v7, setup-python v7, CodeQL v4 | Keep updated through Dependabot; review major changes and workflow permissions |

## Security-driven framework update

The hardened CI dependency audit resolved FastAPI 0.128.8 with Starlette 0.52.1 and reported 10 vulnerability records affecting that Starlette distribution. The findings include URL/Host reconstruction and request-form resource-limit issues, along with additional affected Starlette advisories. They must not be ignored.

The fix raises FastAPI to 0.170.8 and explicitly constrains Starlette to the reviewed 1.11.2 line. FastAPI 0.170.8 declares a minimum Starlette version of 1.6.0; Starlette 1.11.2 satisfies that compatibility floor and is newer than the minimum fixed versions in the advisories observed by the audit. The actual API compatibility remains gated by PostgreSQL tests, linting, dependency audit and the production image scan.

References:
- FastAPI 0.170.8 release: https://github.com/fastapi/fastapi/releases/tag/0.170.8
- FastAPI 0.170.8 dependency metadata: https://raw.githubusercontent.com/fastapi/fastapi/0.170.8/pyproject.toml
- Starlette 1.11.2 release: https://github.com/Kludex/starlette/releases/tag/1.11.2
- Starlette request-form resource exhaustion advisory: https://osv.dev/vulnerability/PYSEC-2026-249
- Starlette HTTP endpoint method dispatch advisory: https://vulnerability.circl.lu/vuln/pysec-2026-2280

## Container vulnerability remediation

The first production-image scan found five high-severity Python-package vulnerability records in three packages:

| Package | Resolved image version | Minimum fixed version |
|---|---:|---:|
| msgpack | 1.1.2 | 1.2.3 (also resolves GHSA-6v7p-g79w-8964 requiring at least 1.2.1) |
| setuptools | 70.3.0 | 78.1.1 |
| urllib3 | 2.7.0 | 2.8.0 |

The project sets minimum dependency constraints for msgpack and urllib3 and raises the build-system setuptools minimum. The Docker build upgrades pip to 26.3.1 and setuptools to 84.2.1 for build/install, then removes pip, its metadata, pip entrypoints and ensurepip from the final runtime image because the API does not need a package manager. The production Docker base uses the explicit Python 3.13.18 slim Trixie tag. On PR #14 head `be9a85b772ee83c8d51fdbe82d801399e3b86d76`, CI verified the application package versions, asserted pip and ensurepip absent, and Trivy passed with no high or critical findings.

## Production image pip vendor remediation

The Trivy image findings were traced to the pip package bundled with the official Python 3.13.18 image. Its pip 26.2.2 vendor manifest lists msgpack 1.1.2, urllib3 2.7.0 and setuptools 70.3.0, matching the PURLs reported by Trivy. These are pip's private vendored components, not the separately installed application distributions. The application packages themselves resolved to msgpack 1.2.4, urllib3 2.8.1 and setuptools 84.2.1.

The Docker build now upgrades pip to 26.3.1 and setuptools to a fixed release for the build/install phase, installs the API, runs `pip check`, then removes pip, its distribution metadata and ensurepip from the final runtime image. The deployed API does not need a package manager. CI asserts pip and ensurepip are absent and scans the final image; this remediation is not considered verified until Trivy passes.

Upstream vendor manifests reviewed:
- pip 26.2.2: https://raw.githubusercontent.com/pypa/pip/26.2.2/src/pip/_vendor/vendor.txt
- pip 26.3.1: https://raw.githubusercontent.com/pypa/pip/26.3.1/src/pip/_vendor/vendor.txt

## CI action version evidence reviewed

- GitHub `actions/checkout` release history: https://github.com/actions/checkout/releases
- GitHub `actions/setup-python` release history: https://github.com/actions/setup-python/releases
- GitHub CodeQL action: https://github.com/github/codeql-action
- PostgreSQL official versioning: https://www.postgresql.org/support/versioning/

PostgreSQL 18 is selected for the first integration-test target rather than adopting PostgreSQL 19 immediately after its first release. This is a conservative starting baseline, not a permanent limitation; a major-version upgrade requires migration and compatibility evidence.

## Dependency locking requirement

The current `pyproject.toml` contains bounded compatibility ranges. Before production builds, generate and commit a complete lockfile with hashes using the selected package manager, then make CI install from that lockfile. Do not treat a floating dependency range as a reproducible production build.

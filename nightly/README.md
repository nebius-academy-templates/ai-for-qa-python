# Incident package: nightly 2026-09-23

Everything the on-call engineer had at 08:30. Nothing outside this folder
counts as evidence. Tests are not re-run during the war room.

| Path | What it is |
|---|---|
| `oncall-thread.md` | the #qa-nightly chat from 03:22 to 08:29: bot alerts, on-call notes, the release manager's question |
| `run-1/ci.log` | the nightly run, 03:14, GitHub Actions log: pytest and behave console output with full tracebacks, deliberately oversized |
| `run-1/allure-summary.md` | every test of the run in execution order: feature, scenario or test name, status, duration, first error line; passed tests included |
| `run-1/digests/` | one compact digest per failed mobile scenario: failing step, exception, project stack frames, visible UI resource IDs, logcat slice |
| `run-1/failures/` | screenshot and UI tree per failed mobile scenario; full device logcat for four of them |
| `run-1/junit/` | JUnit XML: one file per feature file (`TESTS-<feature>.xml`, behave) and `api.xml` (pytest) |
| `run-1/services/fake-api.log` | the backend log of the run: one line per request with its duration |
| `run-1/services/appium.log` | the Appium server log of the run |
| `run-2/` | the same set for the 06:00 re-run |
| `history/` | the five previous nights, one summary each |
| `release-1.4/commits.md` | the commits deployed to staging on 2026-09-22 (`v1.3..v1.4`) with file stats |
| `release-1.4/NN-*.diff` | the full diff of each of those commits |
| `release-1.4/pr-73.md` | the pull request behind commit 05, with its review thread |
| `TAXI-1187.md` | the one ticket referenced by the commit range |

Reading order that pays off: `oncall-thread.md`, then `allure-summary.md`
of both runs side by side, then the digests, then the diffs. The raw
`ci.log` is for verifying a line, not for reading top to bottom.

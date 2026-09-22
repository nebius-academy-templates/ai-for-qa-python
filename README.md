# AI QA Training Sandbox

Training ground for the AI-assisted QA course. The Android app in `app/` is the system under test: a ride-hailing demo (Kotlin, Jetpack Compose) backed by the local deterministic Ktor API in `fake-api/`. It can break on command via 6 switchable sandbox states. You practice driving an AI agent against it and checking its output against real runs.

The app UI is in English, like everything else in the repo. The tests still use Compose `testTag` locators instead of text locators: text locators break on copy changes, redesigns, and localization, and the UI strings are asserted content that can change.

## Repo layout

| Folder | What is inside |
|---|---|
| `app/` | Android demo app with sandbox states. Test-repair agents never edit it to make tests pass; intentional product work may change it. |
| `appium-tests/` | Behave + Appium-Python UI suite (`sandbox_ui/rule/` -> `pages/` -> `actions/` -> `features/steps/` -> `features/*.feature`) |
| `api-tests/` | PyTest + httpx API suite against `fake-api/` |
| `fake-api/` | local deterministic Ktor backend of the app |
| `fixtures/` | Fixture dirs, content distributed via the LMS |
| `scripts/` | Environment checks and the sequential Appium runner |

## Prerequisites

Weeks 1-2 use the core Android/Appium toolchain:

- JDK 17 (APK build and `fake-api`)
- Python 3.12 and [uv](https://docs.astral.sh/uv/): both test suites run from `.venv`
- Android SDK: platform 36 + build-tools 36 (the build target), plus an emulator system image (API 36 / Android 16 is the course baseline)
- Node.js 20+
- Appium 2, the uiautomator2 driver and Allure CLI, pinned as project dependencies in `package.json`: install them with `npm ci` and invoke Appium from the repository root with `npx --no-install`

Appium 2.16.2 is an intentional course constraint. Do not run `npm audit fix --force` or upgrade to Appium 3: both change the test platform. The server is a local development tool; always pass `--address 127.0.0.1` so it binds only to loopback.

Gradle is not needed separately: the wrapper downloads the right version on first run. Windows has native PowerShell setup scripts; macOS and Linux use bash.

Create the Python environment once from the repository root:

```bash
uv venv --python 3.12
uv pip install -r pyproject.toml
```

Keep at least 10 GB free for the first SDK, AVD, npm and Gradle downloads.

## Quick start

Pick the system image for your CPU: `arm64-v8a` only on Apple Silicon Macs, `x86_64` everywhere else (an ARM image will not boot on an Intel/AMD host).

Windows (PowerShell), from the repository root:

```powershell
npm.cmd ci
.\scripts\setup-emulator.ps1
.\scripts\bootstrap.ps1
```

The setup script installs the API 36 image that matches the host CPU, creates or reuses the `Pixel_6` course AVD with 2 GB RAM, boots it in a visible window and disables animations. Then start the product API and Appium in two PowerShell windows:

```powershell
.\gradlew.bat :fake-api:run
.\scripts\start-appium.ps1
```

Run the full UI and API suites from a third PowerShell window:

```powershell
.\scripts\run-suite.ps1
.\.venv\Scripts\pytest.exe
```

Swagger UI is available at `http://localhost:8080/swagger` while `fake-api` is running.

macOS / Linux, from the repository root:

```bash
npm ci
./scripts/setup-emulator.sh
./scripts/bootstrap.sh
./gradlew :fake-api:run     # terminal 1
./scripts/start-appium.sh    # terminal 2
./scripts/run-suite.sh
.venv/bin/pytest
```

App flow:

1. phone login, OTP `1234`, onboarding;
2. resolved and editable pickup, then a destination;
3. tariffs load automatically, pull down to refresh;
4. select and order a tariff, then car search;
5. driver found, or a controlled no-driver result;
6. complete or cancel.

Completed rides appear in Order history. `Book another` repeats the search with
the same route and tariff; Back to home and Cancel return to the tariff list.
Driver-found, completed and cancelled events populate the notification inbox.

## Sandbox states

The app breaks on command: via the in-app Settings screen or an adb broadcast. Each state represents a realistic ride-hailing failure or edge case.

| State | Observable effect |
|---|---|
| `slow_backend_response` | network calls take 8000 ms instead of the normal 600 ms |
| `backend_error` | ride search fails with HTTP 500 |
| `car_unavailable` | the Minivan tariff stays visible but is disabled |
| `driver_not_found` | ordering searches, then returns to the same tariffs with `No cars found for this route` |
| `intermittent_backend_delay` | ~50% of calls spike to 18000 ms (a real flake) |
| `region_unavailable` | a "region unavailable" banner appears on the map |

```bash
adb shell am broadcast -n com.sandbox.qa/.condition.ConditionReceiver --es condition slow_backend_response --ez enabled true
adb shell am broadcast -n com.sandbox.qa/.condition.ConditionReceiver --ez reset true
```

- The broadcast returns `result=0` even when nothing was applied. `result=0` is not proof; always verify the observable effect.
- Enable sandbox states after the test session has started: session start relaunches the app process, which resets the in-memory condition config (the APK itself installs once per run, on the first session).

## What CI checks

The always-on CI builds both flavors, runs Android lint and ktlint, tests `fake-api`, runs the API suite with PyTest and checks with `behave --dry-run` that every Appium step is defined. It does not run Appium scenarios, so proof is the output of the local OS-specific suite runner (`run-suite.ps1` or `run-suite.sh`) on the emulator, attached to your PR.

## Where to go next

- `AGENTS.md` - shared rules for AI agents; Claude Code loads them through `CLAUDE.md`
- `appium-tests/README.md` - UI suite details and troubleshooting
- `api-tests/README.md` - API suite details

## Release 1.4 runbook

Staging deploy is manual from `main`; the nightly workflow (`.github/workflows/nightly.yml`) runs the full Appium and API suites against the deployed build at 03:14 and posts the summary to the QA channel.

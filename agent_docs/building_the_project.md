# Building the project

Drafted by an AI agent and verified against repository sources and local command output on already-configured machines. Run every command from the repository root. This verifies the build-and-run process; it does not prove the prerequisite list is complete for a clean machine.

## Prerequisites

| Requirement | Notes |
|---|---|
| JDK 17 | builds the APK and runs `fake-api`; checked by `scripts/bootstrap.ps1` and `scripts/bootstrap.sh`. Gradle comes from `gradlew.bat` or `gradlew`, so no separate Gradle install |
| Node.js 20+ | `npm ci` installs the versions pinned in `package.json`: Appium 2.16.2, UiAutomator2 3.9.8, Allure CLI 2.43.0 |
| Android SDK | platform 36, build-tools 36.0.0, platform-tools, emulator |
| Python 3.12 and uv | both suites run from `.venv`; bootstrap does not check them, the suite runners stop with a hint when `.venv` is missing |

- Start Appium only through `scripts/start-appium.ps1` or
  `scripts/start-appium.sh` so it uses the npm-pinned driver. Do not substitute
  a global Appium install and do not upgrade to Appium 3.
- The setup script creates or reuses the API 36 `Pixel_6` AVD with the system
  image matching the host CPU, boots it, and disables animations.

Windows PowerShell:

```powershell
npm.cmd ci
uv venv --python 3.12
uv pip install -r pyproject.toml
.\scripts\setup-emulator.ps1
.\scripts\bootstrap.ps1
```

macOS/Linux:

```bash
npm ci
uv venv --python 3.12
uv pip install -r pyproject.toml
./scripts/setup-emulator.sh
./scripts/bootstrap.sh
```

`bootstrap` checks the JDK, Node.js, Android SDK, AVD, booted emulator and
pinned npm toolchain. A successful bootstrap proves this machine satisfies the
declared checks; it is not a clean-clone test.

## Build commands

| Target | Command | APK |
|---|---|---|
| stable, the default | `./gradlew :app:assembleStableDebug` | `app/build/outputs/apk/stable/debug/app-stable-debug.apk` |
| both flavors, as in CI | `./gradlew :app:assembleDebug` | one APK per flavor under `app/build/outputs/apk/` |

Use `.\gradlew.bat` on Windows. The flavor declarations and the stable default
live in `app/build.gradle.kts`. The Appium suite carries the stable locator set
only.

## Run the suites

Two supporting processes must stay open next to a booted emulator.

| Terminal | Windows | macOS/Linux |
|---|---|---|
| backend | `.\gradlew.bat :fake-api:run` | `./gradlew :fake-api:run` |
| Appium, loopback-bound | `.\scripts\start-appium.ps1` | `./scripts/start-appium.sh` |

With both processes and exactly one emulator ready, run the Appium suite through
the repository runner rather than a bare `behave` call.

| Target | Windows | macOS/Linux |
|---|---|---|
| Appium suite | `.\scripts\run-suite.ps1` | `./scripts/run-suite.sh` |
| one feature file | `.\scripts\run-suite.ps1 -TestFilter onboarding_smoke` | `./scripts/run-suite.sh -i onboarding_smoke` |
| one device of several | `.\scripts\run-suite.ps1 -Device emulator-5554` | `DEVICE=emulator-5554 ./scripts/run-suite.sh` |
| API suite (needs `fake-api` only) | `.\.venv\Scripts\pytest.exe` | `.venv/bin/pytest` |

`run-suite.ps1` passes `TestFilter` to Behave as `--include`; `run-suite.sh`
passes its arguments to Behave unchanged. `--include` takes a regular
expression on the feature file path, so `onboarding_smoke` selects
`appium-tests/features/onboarding_smoke.feature`. Both runners check
`fake-api`, Appium 2.16.2 and the device, build the stable APK, disable
animations, reset sandbox state, pass the APK and device to Behave, clear the
previous Allure results and generate the report.

A bare Behave call is not an equivalent suite run:

```bash
.venv/bin/behave
```

It skips the runner's checks, uses whatever APK is already built, and does not
reset animations or sandbox state.

PyTest reads its settings from `pyproject.toml` (`api-tests/tests`, Allure
results). Point it at another server with `--api-url http://host:port`.

## Verify it worked

Both runners write the full console output to `suite-run.log`. Behave ends with
its summary:

```text
<n> scenarios passed, <failed> failed, <skipped> skipped
```

`run-suite.ps1` also prints, from the JUnit XML:

```text
Appium result: <passed> passed, <failed> failed, <errors> errors, <skipped> skipped (<total> total) on <device>
```

and exits with an error when zero scenarios ran. `run-suite.sh` exits with the
Behave return code. PyTest ends with `<n> passed` or `<n> passed, <m> failed`.

A green run has a scenario or test count above zero and no failures.

| Artifact | Path |
|---|---|
| Behave JUnit XML, one file per feature | `appium-tests/build/junit/TESTS-*.xml` |
| raw Allure results, Appium | `appium-tests/build/allure-results` |
| static Allure report, Appium | `appium-tests/build/reports/allure-report/index.html` |
| failure screenshots, logcat, page source | `appium-tests/build/reports/failures` |
| failure digests | `appium-tests/build/reports/digests` |
| raw Allure results, API | `api-tests/build/allure-results` |

To inspect raw Allure results interactively:

```powershell
npx.cmd --no-install allure serve appium-tests/build/allure-results
```

```bash
npx --no-install allure serve appium-tests/build/allure-results
```

`BUILD SUCCESSFUL` of the APK build, `behave --dry-run`, an old
`suite-run.log`, or a summary with zero scenarios is not proof that the
requested scenarios ran. The evidence is the non-zero scenario count in the
summary of a fresh run.

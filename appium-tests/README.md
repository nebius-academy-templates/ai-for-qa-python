# Appium tests

Behave + Appium-Python (UiAutomator2) test suite for the sandbox app.

## Prerequisites

- Python 3.12 and uv: `uv venv --python 3.12` and `uv pip install -r pyproject.toml` in the repo root create `.venv`
- JDK 17 for the APK build and `fake-api`
- Android SDK with an emulator (x86_64 system image on Intel/AMD hosts, arm64-v8a on Apple Silicon), `adb` available
- Node.js 20+. The toolchain is pinned in the root `package.json`: Appium 2.16.2, UiAutomator2 driver 3.9.8. Do not install Appium globally and do not upgrade to Appium 3.

`npm ci` installs the pinned CLI and driver. The launcher selects that toolchain and keeps the server bound to loopback:

```bash
npm ci
./scripts/start-appium.sh
```

## Running the suite

Create/start the course emulator with the OS-specific setup script, start `fake-api` and Appium, then use the matching suite runner from the repo root.

Windows PowerShell:

```powershell
.\scripts\setup-emulator.ps1
npm.cmd ci
.\gradlew.bat :fake-api:run          # separate window
.\scripts\start-appium.ps1           # separate window
.\scripts\run-suite.ps1
.\scripts\run-suite.ps1 -TestFilter onboarding_smoke
```

macOS/Linux:

```bash
./scripts/setup-emulator.sh
npm ci
./gradlew :fake-api:run              # separate terminal
./scripts/start-appium.sh            # separate terminal
./scripts/run-suite.sh               # all feature files
./scripts/run-suite.sh -i onboarding_smoke   # one feature file
```

The script checks `fake-api`, Appium and the device, builds the stable APK, disables emulator animations, resets sandbox states, and runs Behave with the APK and device passed as `-D apk=...` and `-D device=...`. Arguments of `run-suite.sh` go to Behave unchanged; `-TestFilter` of `run-suite.ps1` becomes `--include`.

Do NOT run bare `.venv/bin/behave` and trust the result. It skips every runner check, tests whatever APK is already built, and keeps animations and sandbox states as they are. `behave --dry-run` only matches steps to code and runs nothing. Proof is the Behave summary of a fresh runner call: `<n> scenarios passed, 0 failed` with `<n>` above zero.

## Architecture

Layers, from infrastructure up to scenarios:

```
sandbox_ui/
  rule/       driver_factory (session), condition_control (sandbox states),
              artifacts and failure_digest (failure evidence)
  pages/      element catalogs: module-level Element values, no logic, no asserts
  actions/    all interactions, flows, checks and asserts live here
  testdata.py shared test data: expected copy, prices, tariff names
features/
  environment.py  Behave hooks: session per scenario, reset, failure evidence
  steps/          step definitions: one regex phrase, one action call
  *.feature       scenarios, one feature file per feature area
```

Rules of the layering:

- Pages are modules with module-level `Element` values: `pull_to_refresh = Element("rides_pull_to_refresh")` in `pages/map_page.py`. Dynamic test tags are small factories in the same module, e.g. `map_page.ride_price(ride_id)` builds `ride_price_<id>`. There is no `BasePage` and pages have no functions beyond such factories.
- One universal `Element` class (`pages/element.py`) gives every element its whole API: `wait_for`, `wait_for_gone`, `click`, `retry_click`, `send_keys`, `clear`, `text`, and `is_present`. Every operation resolves the element fresh through the current session and waits for visibility first (`is_present` is the deliberate no-wait probe), so element references never go stale across screen transitions.
- Screen readiness is a wait on a concrete element of that screen, e.g. `map_page.destination_field.wait_for(20)`. Disappearance checks use `wait_for_gone`.
- Pages are assert-free and interaction-free. ALL interactions, flows, and asserts live in `actions/`. If a page asserted, the check would be invisible to the scenario and could not be reused with a different expectation.
- Steps are thin: `@step(r'I search for the destination "(?P<destination>[^"]+)"\Z')` calls `map_actions.search_destination(destination)` and nothing else.
- Scenarios read as product behavior: the action in `When`, the result in `Then`. Typed input is literal in the scenario; expected app copy lives in `sandbox_ui/testdata.py`. Sandbox states read `I enable the sandbox state "<state>"`.
- Sessions start authorized by default: the hooks pass the launch extra `--ez authenticated true` (via `appium:optionalIntentArguments`), the app's NavHost starts directly on the map, and a post-auth scenario opens with `Given the map is ready`. Tag a feature or scenario `@unauthorized` only when onboarding itself is under test; do not re-run onboarding as a generic opener.
- The APK installs once per run: `driver_factory.py` sets `appium:enforceAppInstall=true` on the first session only, and later sessions of the same run reuse that build. Every session still restarts the app process, so in-memory app state (including `ConditionConfig`) resets per scenario.
- No `time.sleep`. Use the `Element` waits: `wait_for` / `wait_for_gone`, and `retry_click` for a tap that can land mid-transition. `retry_click` retries only transient click failures (missing, stale, intercepted), not a flaky check until it goes green.
- Only the stable locator set exists; the redesign flavor is not supported by this suite.

## Sandbox states

The app under test exposes exactly 6 runtime sandbox states (`ConditionConfig.ALL`); each state represents a realistic ride-hailing failure or edge case:

| State | Observable effect |
| --- | --- |
| `slow_backend_response` | Every network call takes 8000 ms instead of the normal 600 ms (deterministic) |
| `backend_error` | Repository calls throw `HTTP 500: Internal Server Error` |
| `car_unavailable` | The Minivan tariff (`ride_option_3`) stays visible but is disabled |
| `driver_not_found` | Ordering searches, then returns to the same tariff list without an active ride |
| `intermittent_backend_delay` | About 50% of calls spike to 18000 ms - a real intermittent flake |
| `region_unavailable` | A region-unavailable banner appears on the map |

Toggle them on the in-app Settings screen (titled "Sandbox states"), from a scenario with `When I enable the sandbox state "<state>"`, or from adb with a component-targeted broadcast:

```bash
adb shell am broadcast -n com.sandbox.qa/.condition.ConditionReceiver --es condition slow_backend_response --ez enabled true
adb shell am broadcast -n com.sandbox.qa/.condition.ConditionReceiver --ez reset true
```

Two caveats:

- The broadcast returns `result=0` even when nothing was applied (typo in the state name, app not installed). Always verify the observable effect, not the exit code.
- Enable sandbox states AFTER the Appium session starts. Session creation relaunches the app process, which resets the in-memory `ConditionConfig` (the APK itself installs only once per run, on the first session, but the per-session restart still wipes the states).

## Reports and failure artifacts

- Allure results land in `appium-tests/build/allure-results`; the runners generate the static report at `appium-tests/build/reports/allure-report/index.html`. View the raw results with `npx --no-install allure serve appium-tests/build/allure-results`. Each scenario shows its preconditions, and every passed step carries a `Screen after step` attachment.
- The course includes the local open-source Allure Report, not an Allure TestOps workspace. Exercise keys such as `TC-103` are not automatically valid `@allure.id` values. A team with TestOps can separately link automation to an existing case through its actual Allure ID, but that integration is outside the course.
- JUnit XML lands in `appium-tests/build/junit/`, one `TESTS-<feature>.xml` per feature file; the `Scenario:` title is the case name.
- On a failed step, `rule/artifacts.py` saves a screenshot, logcat, and the page source to `appium-tests/build/reports/failures/` and attaches the same evidence to that scenario in the Allure report.
- `rule/failure_digest.py` writes a first-pass summary to `appium-tests/build/reports/digests/test_log_<Scenario_name>_<try>.txt`: the failing step, the exception, project stack frames, raw-artifact paths, visible resource IDs from the captured page source, and a focused logcat slice. Read it first; open the raw artifacts when it is not decisive.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `The Python environment is missing` | `.venv` was not created | `uv venv --python 3.12` and `uv pip install -r pyproject.toml` |
| `Neither ANDROID_HOME nor ANDROID_SDK_ROOT...` | the Appium server started without the SDK path | set `ANDROID_HOME`, rerun the `scripts/start-appium` launcher |
| connection refused on `127.0.0.1:4723` | the Appium server is not running | start it with the `scripts/start-appium` launcher |
| `UiAutomation not connected` on session creation | another automation client holds the device connection: a second Appium, atx-agent, an IDE inspector | stop it, or `adb reboot` the emulator |
| `NoSuchElementError` for a visible element | emulator animations are on; UiAutomator2 cannot locate elements under a live animation, the nav drawer first | use the suite runners, which disable animations, or set `window_animation_scale`, `transition_animation_scale` and `animator_duration_scale` to 0 |
| green suite behaving like an old build | both flavors share `applicationId` and `versionCode`, so without a forced install Appium keeps the installed APK | keep `appium:enforceAppInstall=true` on the first session in `rule/driver_factory.py`; never remove it |
| `0 scenarios passed` | the include pattern matched no feature file | check the pattern against the file names in `appium-tests/features/` |

## Conventions

- App flow: see the root `README.md`. Start `:fake-api:run` before the app or the suite; Swagger is at `http://localhost:8080/swagger`.
- Locators: Compose `testTag` exposed as a resource id, addressed as `(AppiumBy.ID, "phone_input")`. No xpath-by-text: text locators break on every copy change and on localization, testTags do not.
- Locator exception: the classic View driver-signup screen surfaces package-prefixed `android:id` values, so `pages/driver_signup_page.py` builds full ids such as `com.sandbox.qa:id/driver_name_input` through `_view_id`. `disableIdLocatorAutocompletion=true` turns the automatic prefixing off.
- Scenario style: `Scenario:` title (the JUnit XML case name) + tag `@allure.id:<n>`; the `Feature:` title is the Allure feature.
- Do not edit `app/` to make a test pass - that masks the regression the test just caught.

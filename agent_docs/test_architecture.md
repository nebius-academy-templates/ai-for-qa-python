# Test architecture

Drafted by an AI agent, verified against the code under `appium-tests/`.

## Layers

| # | Path | Owns |
|---|---|---|
| 1 | `appium-tests/sandbox_ui/rule` | session lifecycle, device and sandbox control, failure evidence. `driver_factory` builds and closes each session; `condition_control` switches sandbox states; `artifacts` and `failure_digest` record failures |
| 2 | `appium-tests/sandbox_ui/pages` | stateless module-level element catalogs. `Element` supplies lookup, visibility waits, clicks, text entry, presence checks; `device` holds device-level gestures and key actions |
| 3 | `appium-tests/sandbox_ui/actions` | all interactions, reusable flows, screen-transition waits, assertions (`checks`) |
| 4 | `appium-tests/features/steps` | Behave step definitions: one regex phrase per step, each calls actions |
| 5 | `appium-tests/features/*.feature` | Gherkin scenarios built from those steps |

`appium-tests/features/environment.py` holds the Behave hooks: one Appium
session per scenario, sandbox reset before and after, failure evidence after a
failed step. Test values live in `appium-tests/sandbox_ui/testdata.py`.

## Where things live

| Looking for | Location |
|---|---|
| a scenario | one feature file per feature area under `appium-tests/features`, named after that area |
| the current test inventory | the sources themselves: `rg -n '@allure\.id' appium-tests/features` |
| a step phrase | the matching steps module, for example `appium-tests/features/steps/map_steps.py` |
| a locator | the page catalog of that screen, for example `appium-tests/sandbox_ui/pages/map_page.py` |
| an interaction or assertion | the matching actions module, for example `appium-tests/sandbox_ui/actions/map_actions.py` |
| expected strings and prices | `appium-tests/sandbox_ui/testdata.py` |
| session, device or sandbox setup | `appium-tests/sandbox_ui/rule` and `appium-tests/features/environment.py` |

This document deliberately carries no scenario list or suite total: the
sources own that inventory and a copy here goes stale on the next commit.

## Waits and retries

`time.sleep` is forbidden. Synchronization lives in
`appium-tests/sandbox_ui/pages/element.py`.

| API | Behavior |
|---|---|
| `wait_for` | visibility wait, returns the concrete element |
| `wait_for_gone` | separate invisibility wait until the element is absent or invisible |
| `click`, `send_keys`, `clear`, `text` | fresh lookup behind a visibility wait |
| `retry_click` | narrow retry loop for a transient missing, stale or covered element during a transition |
| `is_present` | the deliberate no-wait exception: an immediate `find_elements` probe |

- Screen-transition waits are invoked from the actions layer.
- `retry_click` must not hide a real timing problem, assertion failure, dead
  session or product defect.
- The Behave hooks own lifecycle and reporting only, never generic wait
  helpers.

## Failure artifacts

| Component | Output |
|---|---|
| `sandbox_ui/rule/artifacts.py` | screenshot, device logcat and UI page source captured before the session closes, written to `appium-tests/build/reports/failures` and attached to Allure |
| `sandbox_ui/rule/failure_digest.py` | failing step, compact exception, project stack frames, raw-artifact paths, visible resource IDs from the page source and a focused logcat slice, written to `appium-tests/build/reports/digests` |

Read the digest first and open the raw artifacts when it is not decisive.

# Page object model

Drafted by an AI agent, verified against real page and action modules in this repository.

## Role of pages

Page objects in `appium-tests/sandbox_ui/pages` are modules that act as
catalogs: module-level `Element` values plus small factories for dynamic test
tags. There is no `BasePage` and no page class.

`appium-tests/sandbox_ui/pages/element.py` addresses Compose `testTag` values
exposed as Android resource ids.

| Property | Behavior |
|---|---|
| locator | `(AppiumBy.ID, test_tag)` |
| API | `wait_for`, `wait_for_gone`, `click`, `retry_click`, `send_keys`, `clear`, `text`, `is_present` |
| lookup | every normal operation resolves the element afresh through the current session behind a visibility wait, so catalogs never cache a stale `WebElement` |
| forbidden | text-based XPath locators: copy changes, localization and redesigns break them |

## No asserts rule

- Pages never assert and never own navigation or flow logic.
- All interactions, flows, checks and assertions belong in
  `appium-tests/sandbox_ui/actions`.
- An assertion-free catalog keeps the same element reusable across positive,
  negative and end-to-end scenarios instead of coupling it to one expected
  outcome.

## Example from this repo

`appium-tests/sandbox_ui/pages/map_page.py` declares concrete elements:

```python
destination_field = Element("map_to_field")
pull_to_refresh = Element("rides_pull_to_refresh")
rides_list = Element("rides_list")
```

Dynamic tags are factories in the same module:

```python
def ride_price(ride_id: int) -> Element:
    return Element(f"ride_price_{ride_id}", default_timeout=15)
```

Readiness is expressed through real elements, never a generic page state:
`map_actions.await_ready()` waits for the pickup and destination fields, then
the pull-to-refresh surface.

## How actions use pages

`appium-tests/sandbox_ui/actions/map_actions.py` chains page operations and
keeps the assertion in the action layer:

```python
def await_ready() -> None:
    map_page.pickup_field.wait_for(20)
    map_page.destination_field.wait_for(20)
    map_page.pull_to_refresh.wait_for()


def assert_ride_price(ride_id: int, expected: str) -> None:
    assert_equals(expected, map_page.ride_price(ride_id).text, f"ride {ride_id} price")
```

A step definition only names the phrase and calls the action, for example in
`appium-tests/features/steps/map_steps.py`:

```python
@step(r'I search for the destination "(?P<destination>[^"]+)"\Z')
def _search_destination(context, destination):
    map_actions.search_destination(destination)
```

The result is a split of responsibilities:

| Layer | Holds |
|---|---|
| `features/*.feature` | domain-level scenarios |
| `features/steps/` | phrase to action mapping |
| `sandbox_ui/actions/` | flows and assertions |
| `sandbox_ui/pages/` | locator mechanics |

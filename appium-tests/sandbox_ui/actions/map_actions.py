"""Map interactions, transition waits and checks.

Completing, cancelling and ordering without a driver are each an action plus a
separate check of the result, so a scenario reads When/Then.
"""

from sandbox_ui import testdata
from sandbox_ui.actions.checks import assert_equals, assert_false, assert_true
from sandbox_ui.pages import device, map_page


def await_ready() -> None:
    """Waits for the destination form and the pull-to-refresh surface."""
    map_page.pickup_field.wait_for(20)
    map_page.destination_field.wait_for(20)
    map_page.pull_to_refresh.wait_for()


def assert_pickup(expected: str) -> None:
    assert_equals(expected, map_page.pickup_field.text, "pickup location")


def assert_destination(expected: str) -> None:
    assert_equals(expected, map_page.destination_field.text, "destination")


def replace_pickup(text: str) -> None:
    map_page.pickup_field.clear()
    map_page.pickup_field.send_keys(text)
    device.hide_keyboard()


def search_destination(destination: str) -> None:
    """Types a destination; tariffs load automatically after the input debounce."""
    await_ready()
    map_page.destination_field.send_keys(destination)
    device.hide_keyboard()
    map_page.rides_list.wait_for()


def assert_ride_price(ride_id: int, expected: str) -> None:
    """Map prices use the tilde form ("~29.70 €"): assert as a string."""
    assert_equals(expected, map_page.ride_price(ride_id).text, f"ride {ride_id} price")


def type_destination(text: str) -> None:
    """Types into the destination field (no search) and hides the keyboard."""
    map_page.destination_field.send_keys(text)
    device.hide_keyboard()


def replace_destination(text: str) -> None:
    """Clears the destination field and types the text instead."""
    map_page.destination_field.clear()
    type_destination(text)


def start_search(destination: str) -> None:
    """Types a destination without waiting for the automatic load to finish."""
    await_ready()
    type_destination(destination)


def assert_destination_hint(expected: str) -> None:
    assert_equals(expected, map_page.pull_hint.text, "tariff refresh hint")


def assert_find_offers_removed() -> None:
    assert_false(map_page.removed_search_button.is_present(), "Find offers button should not exist")


def assert_tariffs_not_loaded() -> None:
    assert_false(map_page.rides_list.is_present(), "tariffs should wait for a real destination")


def assert_loading_then_rides() -> None:
    """The slow search keeps its spinner visible first; the list must still arrive."""
    map_page.rides_loading.wait_for()
    map_page.rides_list.wait_for(15)


def assert_search_error_with_retry(expected_error: str) -> None:
    """Asserts the failed search's inline error and that its Retry control is offered."""
    assert_equals(expected_error, map_page.rides_error.text, "rides error message")
    map_page.rides_retry_button.wait_for()


def tap_retry() -> None:
    map_page.rides_retry_button.click()


def await_tariff_list() -> None:
    """The re-run search renders the rides list."""
    map_page.rides_list.wait_for()


def pull_to_refresh() -> None:
    device.pull_down_to_refresh()
    # A normal refresh may finish before Appium observes its transient spinner.
    # Callers assert the stable refreshed state; spinner coverage uses slow_backend_response.
    map_page.rides_list.wait_for(20)


def start_pull_to_refresh() -> None:
    """Pulls down without waiting for the list, for a refresh that is expected to fail."""
    device.pull_down_to_refresh()


def assert_tariffs(names: dict[int, str], prices: dict[int, str]) -> None:
    """Asserts each offered tariff: name plus map price (tilde form) per ride id."""
    for ride_id, name in names.items():
        assert_equals(name, map_page.ride_name(ride_id).text, f"ride {ride_id} name")
        assert_equals(prices[ride_id], map_page.ride_price(ride_id).text, f"ride {ride_id} price")


def assert_ride_option_shown(ride_id: int) -> None:
    """Asserts one whole ride card is on the rendered list."""
    map_page.ride_option(ride_id).wait_for()


def assert_tariff_unavailable(ride_id: int, remaining_names: dict[int, str]) -> None:
    """The unavailable tariff stays on the list but is disabled (grayed); the others stay enabled."""
    assert_false(
        map_page.ride_option(ride_id).wait_for().is_enabled(),
        f"ride {ride_id} should be disabled while unavailable",
    )
    for other_id, name in remaining_names.items():
        assert_equals(name, map_page.ride_name(other_id).text, f"ride {other_id} name")
        assert_true(map_page.ride_option(other_id).wait_for().is_enabled(), f"ride {other_id} should stay enabled")


def assert_tariff_available(ride_id: int) -> None:
    """The tariff is offered and selectable again (e.g. after the state resets)."""
    assert_true(map_page.ride_option(ride_id).wait_for().is_enabled(), f"ride {ride_id} should be enabled")


def select_tariff(ride_id: int) -> None:
    map_page.ride_option(ride_id).click()
    map_page.ride_selected(ride_id).wait_for()


def assert_only_tariff_selected(selected_ride_id: int, all_ride_ids: set[int]) -> None:
    map_page.ride_selected(selected_ride_id).wait_for()
    for ride_id in sorted(all_ride_ids - {selected_ride_id}):
        assert_false(map_page.ride_selected(ride_id).is_present(), f"ride {ride_id} should not be selected")


def assert_no_selected_tariff(ride_ids: set[int]) -> None:
    for ride_id in sorted(ride_ids):
        assert_false(map_page.ride_selected(ride_id).is_present(), f"ride {ride_id} should not be selected")


def select_and_order_ride(ride_id: int) -> None:
    map_page.ride_option(ride_id).click()
    map_page.order_ride_button.click()
    map_page.driver_searching_title.wait_for()
    map_page.driver_found_title.wait_for(20)


def order_ride_expecting_no_driver(ride_id: int) -> None:
    map_page.ride_option(ride_id).click()
    map_page.order_ride_button.click()
    map_page.driver_searching_title.wait_for()


def assert_no_driver_found(expected_status: str) -> None:
    """The driver search ends with the status message and the tariff list comes back."""
    assert_equals(expected_status, map_page.status_message.text, "driver search result")
    map_page.rides_list.wait_for()


def assert_driver_found() -> None:
    assert_equals(testdata.DRIVER_FOUND_TITLE, map_page.driver_found_title.text, "ride lifecycle title")
    map_page.driver_card.wait_for()
    map_page.complete_ride_button.wait_for()


def assert_driver_route(expected: str) -> None:
    assert_equals(expected, map_page.driver_route.text, "driver route")


def complete_ride() -> None:
    map_page.complete_ride_button.click()


def assert_ride_completed(expected_price: str) -> None:
    assert_equals(testdata.RIDE_COMPLETED_TITLE, map_page.completed_title.text, "completed ride title")
    assert_equals(expected_price, map_page.completed_price.text, "completed ride price")


def cancel_ride() -> None:
    map_page.cancel_ride_button.click()


def assert_ride_cancelled() -> None:
    """The cancelled ride reports its status and the tariff list comes back."""
    assert_equals(testdata.RIDE_CANCELLED_STATUS, map_page.status_message.text, "cancelled ride status")
    map_page.rides_list.wait_for()


def book_another_ride_and_find_driver() -> None:
    map_page.book_another_button.click()
    map_page.driver_searching_title.wait_for()
    map_page.driver_found_title.wait_for(20)


def return_home_after_completion() -> None:
    map_page.back_home_button.click()
    map_page.rides_list.wait_for()

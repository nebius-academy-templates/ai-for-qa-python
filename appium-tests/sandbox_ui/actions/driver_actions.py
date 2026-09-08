"""Steps and checks for the classic View "Become a driver" signup screen.

Each submit is an action and its result a separate check, so a scenario reads
When/Then.
"""

from sandbox_ui import testdata
from sandbox_ui.actions.checks import assert_equals, assert_true
from sandbox_ui.pages import device, driver_signup_page, map_page


def open_driver_signup() -> None:
    """Opens the side drawer and taps Become a driver; lands on the signup screen.

    retry_click guards the tap against transient drawer-transition misses.
    """
    map_page.menu_button.click()
    map_page.drawer_become_driver_button.retry_click(message="could not open Become a driver from the drawer")
    driver_signup_page.title.wait_for()


def submit_empty_form() -> None:
    driver_signup_page.submit_button.click()


def assert_empty_form_error() -> None:
    assert_equals(
        testdata.DRIVER_SIGNUP_EMPTY_ERROR,
        driver_signup_page.error_text.wait_for().text,
        "Empty driver signup form should show the validation error",
    )


def submit_form(name: str, car: str) -> None:
    """Fills both fields and submits."""
    driver_signup_page.name_input.send_keys(name)
    driver_signup_page.car_input.send_keys(car)
    device.hide_keyboard()
    driver_signup_page.submit_button.click()


def assert_submit_success() -> None:
    assert_equals(
        testdata.DRIVER_SIGNUP_SUCCESS,
        driver_signup_page.success_text.wait_for().text,
        "Filled driver signup form should show the success message",
    )


def assert_rejected_input_error() -> None:
    """The submit trims whitespace, so whitespace-only input counts as empty."""
    assert_equals(
        testdata.DRIVER_SIGNUP_EMPTY_ERROR,
        driver_signup_page.error_text.wait_for().text,
        "Rejected driver signup input should show the validation error",
    )


def assert_error_cleared() -> None:
    """The success message and the validation error toggle exclusively."""
    assert_true(
        driver_signup_page.error_text.wait_for_gone(),
        "Validation error should disappear after a successful submit",
    )


def tap_back() -> None:
    driver_signup_page.back_button.click()


def assert_returned_to_map() -> None:
    """The signup screen is gone and the plain ride form is visible."""
    driver_signup_page.title.wait_for_gone()
    map_page.destination_field.wait_for(20)

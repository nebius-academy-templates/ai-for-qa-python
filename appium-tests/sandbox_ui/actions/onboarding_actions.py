"""Auth and onboarding steps.

An action and the check of its result are separate functions (e.g. a wrong
OTP submit and the error check), so a scenario reads When/Then.
"""

from sandbox_ui import testdata
from sandbox_ui.actions.checks import assert_equals, assert_false
from sandbox_ui.pages import device, geo_page, map_page, otp_page, passkey_page, phone_login_page


def await_phone_login() -> None:
    """Waits for the phone-login screen, where an unauthorized session starts."""
    phone_login_page.title.wait_for()


def complete_until_map() -> None:
    """Valid phone and OTP, skip passkey, enable geo: lands on the map screen."""
    reach_otp()
    submit_valid_otp_to_passkey()
    skip_passkey_to_geo()
    enable_location_to_map()


def submit_valid_phone_and_wrong_otp() -> None:
    """Enters a valid phone and a wrong OTP without going through reach_otp."""
    phone_login_page.title.wait_for()
    phone_login_page.phone_input.send_keys(testdata.PHONE)
    device.hide_keyboard()
    phone_login_page.continue_button.click()

    otp_page.title.wait_for()
    otp_page.code_input.send_keys(testdata.WRONG_OTP)
    device.hide_keyboard()
    otp_page.confirm_button.click()


def assert_wrong_otp_error() -> None:
    assert_equals(testdata.WRONG_OTP_ERROR, otp_page.error_label.text)


def reach_otp(phone: str = testdata.PHONE) -> None:
    """Enters a valid phone (>= 8 digits) and taps Next; lands on the OTP screen."""
    phone_login_page.title.wait_for()
    phone_login_page.phone_input.send_keys(phone)
    device.hide_keyboard()
    phone_login_page.continue_button.retry_click(message="could not submit the phone form")
    otp_page.title.wait_for()
    assert_equals("Enter the SMS code", otp_page.title.text, "OTP screen title")


def await_otp_screen() -> None:
    otp_page.title.wait_for()


def reach_passkey() -> None:
    """Valid phone and OTP; lands on the passkey promo."""
    reach_otp()
    submit_valid_otp_to_passkey()


def submit_valid_otp_to_passkey() -> None:
    """Enters the valid OTP and confirms; lands on the passkey promo."""
    otp_page.code_input.send_keys(testdata.VALID_OTP)
    device.hide_keyboard()
    otp_page.confirm_button.click()
    passkey_page.title.wait_for()


def reach_geo() -> None:
    """Valid phone and OTP, skip passkey; lands on location onboarding."""
    reach_passkey()
    passkey_page.skip_button.click()
    geo_page.title.wait_for()


def submit_phone(phone: str) -> None:
    """Submits a phone without waiting for the OTP screen (for invalid input)."""
    phone_login_page.title.wait_for()
    phone_login_page.phone_input.send_keys(phone)
    device.hide_keyboard()
    phone_login_page.continue_button.click()


def assert_phone_validation_error() -> None:
    assert_equals(testdata.PHONE_VALIDATION_ERROR, phone_login_page.error_label.text)


def type_phone(raw: str) -> None:
    """Types into the phone field without submitting."""
    phone_login_page.title.wait_for()
    phone_login_page.phone_input.send_keys(raw)


def assert_phone_keeps_digits(expected_digits: str) -> None:
    assert_equals(expected_digits, phone_login_page.phone_input.text, "phone field after typing mixed input")


def back_to_phone_login() -> None:
    """System-backs from the OTP screen to the phone form."""
    device.press_back()
    phone_login_page.title.wait_for()


def assert_phone_form_empty() -> None:
    assert_equals("", phone_login_page.phone_input.text, "phone field should reset on re-entry")


def confirm_otp(code: str) -> None:
    """Types a code and confirms. The field caps at four digits, so extra digits are dropped."""
    otp_page.code_input.send_keys(code)
    device.hide_keyboard()
    otp_page.confirm_button.click()


def clear_and_confirm_valid_otp() -> None:
    """Clears the wrong code, enters the valid one, and confirms."""
    otp_page.code_input.clear()
    otp_page.code_input.send_keys(testdata.VALID_OTP)
    device.hide_keyboard()
    otp_page.confirm_button.click()


def await_passkey_promo() -> None:
    passkey_page.title.wait_for()


def assert_otp_resend_locked() -> None:
    """Asserts the resend button is disabled while the cooldown ticks.

    The disabled state is the observable lock; the label text lives in a child
    node of the TextButton container, so the container's own text is empty and
    is deliberately not asserted.
    """
    resend = otp_page.resend_button.wait_for()
    assert_false(resend.is_enabled(), "resend should be disabled while the cooldown ticks")


def skip_passkey_to_geo() -> None:
    """Taps Skip on the passkey promo; lands on location onboarding."""
    passkey_page.skip_button.click()
    geo_page.title.wait_for()


def assert_passkey_promo_title() -> None:
    """Asserts the passkey promo headline copy."""
    assert_equals(testdata.PASSKEY_PROMO_TITLE, passkey_page.title.text, "passkey promo title")


def tap_passkey_skip() -> None:
    passkey_page.skip_button.click()


def tap_create_passkey() -> None:
    """Taps Create a passkey; in the sandbox it continues to location onboarding too."""
    passkey_page.create_button.click()


def await_location_onboarding() -> None:
    geo_page.title.wait_for()


def start_location_request() -> None:
    geo_page.enable_button.click()


def request_location_shows_processing() -> None:
    """Starts the location request and waits for its processing overlay.

    The overlay lives about 600 ms, so the tap and the wait stay in one call: a
    step boundary in between (with its after-step screenshot) misses it.
    """
    geo_page.enable_button.click()
    geo_page.processing_overlay.wait_for(5)


def assert_location_error() -> None:
    """The inline backend error on location onboarding (the user stays on geo)."""
    assert_equals(testdata.BACKEND_ERROR_MESSAGE, geo_page.error_label.text, "geo error message")


def enable_location_to_map() -> None:
    """Enables location; lands on the map ride form."""
    start_location_request()
    await_ride_form()


def await_ride_form() -> None:
    map_page.destination_field.wait_for(20)

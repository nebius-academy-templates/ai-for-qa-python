"""Onboarding steps: phone, OTP, passkey promo, location."""

from behave import step, use_step_matcher

from sandbox_ui.actions import onboarding_actions

use_step_matcher("re")


@step(r"the app starts on phone login\Z")
def _phone_login(context):
    onboarding_actions.await_phone_login()


# The shared login step: every flow that reaches OTP goes through reach_otp.
@step(r'I submit the phone "(?P<phone>\d+)" and land on the OTP screen\Z')
def _reach_otp(context, phone):
    onboarding_actions.reach_otp(phone)


@step(r"the OTP screen is shown\Z")
def _otp_screen(context):
    onboarding_actions.await_otp_screen()


@step(r"I confirm the valid OTP and land on the passkey promo\Z")
def _submit_valid_otp(context):
    onboarding_actions.submit_valid_otp_to_passkey()


@step(r"I skip the passkey promo and land on location onboarding\Z")
def _skip_passkey(context):
    onboarding_actions.skip_passkey_to_geo()


@step(r"I enable location and land on the ride form\Z")
def _enable_location(context):
    onboarding_actions.enable_location_to_map()


@step(r"I complete onboarding to the map\Z")
def _complete_until_map(context):
    onboarding_actions.complete_until_map()


@step(r"I reach location onboarding\Z")
def _reach_geo(context):
    onboarding_actions.reach_geo()


@step(r"I submit a valid phone and a wrong OTP\Z")
def _wrong_otp(context):
    onboarding_actions.submit_valid_phone_and_wrong_otp()


@step(r"the wrong OTP error is shown\Z")
def _wrong_otp_error(context):
    onboarding_actions.assert_wrong_otp_error()


@step(r'I submit the phone "(?P<phone>\d+)"\Z')
def _submit_phone(context, phone):
    onboarding_actions.submit_phone(phone)


@step(r"the phone validation error is shown\Z")
def _phone_validation_error(context):
    onboarding_actions.assert_phone_validation_error()


@step(r'I type "(?P<raw>[^"]+)" into the phone field\Z')
def _type_phone(context, raw):
    onboarding_actions.type_phone(raw)


@step(r'the phone field shows only the digits "(?P<digits>\d+)"\Z')
def _phone_digits(context, digits):
    onboarding_actions.assert_phone_keeps_digits(digits)


@step(r"I press system back\Z")
def _press_back(context):
    onboarding_actions.back_to_phone_login()


@step(r"the phone form is empty\Z")
def _phone_form_empty(context):
    onboarding_actions.assert_phone_form_empty()


@step(r'I confirm the code "(?P<code>\d+)"\Z')
def _confirm_code(context, code):
    onboarding_actions.confirm_otp(code)


@step(r"I clear the code and confirm the valid OTP\Z")
def _clear_and_confirm(context):
    onboarding_actions.clear_and_confirm_valid_otp()


@step(r"the passkey promo opens\Z")
def _passkey_promo(context):
    onboarding_actions.await_passkey_promo()


@step(r"the OTP resend is locked by a cooldown\Z")
def _resend_locked(context):
    onboarding_actions.assert_otp_resend_locked()


@step(r"I start the location request\Z")
def _start_location(context):
    onboarding_actions.start_location_request()


@step(r"I start the location request and the processing overlay appears\Z")
def _location_processing(context):
    onboarding_actions.request_location_shows_processing()


@step(r"the location error is shown and I stay on location onboarding\Z")
def _location_error(context):
    onboarding_actions.assert_location_error()


@step(r"the ride form opens\Z")
def _ride_form(context):
    onboarding_actions.await_ride_form()


@step(r"I reach the passkey promo\Z")
def _reach_passkey(context):
    onboarding_actions.reach_passkey()


@step(r"the passkey promo shows its title\Z")
def _passkey_title(context):
    onboarding_actions.assert_passkey_promo_title()


@step(r"I skip the passkey promo\Z")
def _tap_passkey_skip(context):
    onboarding_actions.tap_passkey_skip()


@step(r"I create a passkey\Z")
def _tap_create_passkey(context):
    onboarding_actions.tap_create_passkey()


@step(r"location onboarding opens\Z")
def _location_onboarding(context):
    onboarding_actions.await_location_onboarding()

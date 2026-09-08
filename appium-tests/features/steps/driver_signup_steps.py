"""Driver signup steps: the classic View screen behind the drawer's Become a driver entry."""

from behave import step, use_step_matcher

from sandbox_ui import testdata
from sandbox_ui.actions import driver_actions

use_step_matcher("re")


@step(r"I open Become a driver from the drawer\Z")
def _open_driver_signup(context):
    driver_actions.open_driver_signup()


@step(r"I submit the empty driver signup form\Z")
def _submit_empty(context):
    driver_actions.submit_empty_form()


@step(r"the driver signup validation error is shown\Z")
def _empty_error(context):
    driver_actions.assert_empty_form_error()


@step(r'I submit the driver signup form with name "(?P<name>[^"]+)" and car "(?P<car>[^"]+)"\Z')
def _submit_form(context, name, car):
    driver_actions.submit_form(name, car)


@step(r'I submit the driver signup form with a whitespace-only name and car "(?P<car>[^"]+)"\Z')
def _submit_whitespace_name(context, car):
    driver_actions.submit_form(testdata.WHITESPACE_ONLY, car)


@step(r"the driver signup success message is shown\Z")
def _success(context):
    driver_actions.assert_submit_success()


@step(r"the rejected input shows the driver signup validation error\Z")
def _rejected_error(context):
    driver_actions.assert_rejected_input_error()


@step(r"the driver signup validation error is gone\Z")
def _error_cleared(context):
    driver_actions.assert_error_cleared()


@step(r"I tap Back on driver signup\Z")
def _tap_back(context):
    driver_actions.tap_back()


@step(r"driver signup closes and the ride form is shown\Z")
def _returned_to_map(context):
    driver_actions.assert_returned_to_map()

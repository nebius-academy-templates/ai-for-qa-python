"""Sandbox state steps. Enabling a state proves delivery only: a later step asserts the effect."""

from behave import step, use_step_matcher

from sandbox_ui.rule import condition_control

use_step_matcher("re")


@step(r'I enable the sandbox state "(?P<condition>[a-z_]+)"\Z')
def _enable_state(context, condition):
    condition_control.enable(condition)


@step(r'I disable the sandbox state "(?P<condition>[a-z_]+)"\Z')
def _disable_state(context, condition):
    condition_control.disable(condition)

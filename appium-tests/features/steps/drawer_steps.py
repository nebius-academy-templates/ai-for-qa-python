"""Side drawer steps: the drawer entries to Order history, Support and Notifications."""

from behave import step, use_step_matcher

from sandbox_ui.actions import drawer_actions

use_step_matcher("re")


@step(r"I open Order history from the drawer\Z")
def _open_orders(context):
    drawer_actions.open_orders()


@step(r"I open Support from the drawer\Z")
def _open_support(context):
    drawer_actions.open_support()


@step(r"I open the side drawer\Z")
def _open_drawer(context):
    drawer_actions.open_drawer()


@step(r"the drawer shows (?P<count>\d+) unread notifications\Z")
def _unread_count(context, count):
    drawer_actions.assert_unread_count(int(count))


@step(r"I open Notifications from the drawer\Z")
def _open_notifications(context):
    drawer_actions.open_notifications_from_drawer()

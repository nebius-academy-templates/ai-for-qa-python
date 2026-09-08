"""Notification inbox steps."""

from behave import step, use_step_matcher

from sandbox_ui import testdata
from sandbox_ui.actions import notification_actions

use_step_matcher("re")


@step(r'notification (?P<notification_id>\d+) is an unread "(?P<title>[^"]+)" update\Z')
def _unread_notification(context, notification_id, title):
    notification_actions.assert_notification(int(notification_id), title, testdata.NOTIFICATION_MESSAGES[title])


@step(r"I mark notification (?P<notification_id>\d+) as read\Z")
def _mark_read(context, notification_id):
    notification_actions.tap_notification(int(notification_id))


@step(r"notification (?P<notification_id>\d+) is read\Z")
def _notification_read(context, notification_id):
    notification_actions.assert_notification_read(int(notification_id))


@step(r"I mark all notifications as read\Z")
def _mark_all_read(context):
    notification_actions.tap_mark_all_read()


@step(r"notification (?P<notification_id>\d+) is read and Mark all read is hidden\Z")
def _all_read(context, notification_id):
    notification_actions.assert_all_read(int(notification_id))


@step(r"I go back to the ride form from Notifications\Z")
def _notifications_back(context):
    notification_actions.return_to_ride_form()

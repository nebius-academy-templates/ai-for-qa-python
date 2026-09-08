"""Notification inbox checks.

Marking read is an action; the wait for the "new" label to leave is a separate
check.
"""

from sandbox_ui.actions.checks import assert_equals
from sandbox_ui.pages import map_page, notifications_page


def assert_notification(notification_id: int, expected_title: str, expected_message: str) -> None:
    """Asserts one unread notification: title, message and its "new" label."""
    notifications_page.item(notification_id).wait_for()
    assert_equals(expected_title, notifications_page.item_title(notification_id).text,
                  f"notification {notification_id} title")
    assert_equals(expected_message, notifications_page.message(notification_id).text,
                  f"notification {notification_id} message")
    notifications_page.new_label(notification_id).wait_for()


def tap_notification(notification_id: int) -> None:
    notifications_page.item(notification_id).click()


def assert_notification_read(notification_id: int) -> None:
    notifications_page.new_label(notification_id).wait_for_gone()


def return_to_ride_form() -> None:
    notifications_page.back_button.click()
    map_page.pickup_field.wait_for()


def tap_mark_all_read() -> None:
    notifications_page.mark_all_read.click()


def assert_all_read(*notification_ids: int) -> None:
    """The listed "new" labels leave, then the Mark all read control itself."""
    for notification_id in notification_ids:
        notifications_page.new_label(notification_id).wait_for_gone()
    notifications_page.mark_all_read.wait_for_gone()

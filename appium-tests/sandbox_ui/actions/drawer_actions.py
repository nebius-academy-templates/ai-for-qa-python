"""Side drawer navigation. Every drawer_* locator is reached from here or the driver signup entry.

Opening Notifications is three functions so a scenario reads When/Then: open
the drawer, check the unread badge, tap Notifications.
"""

from sandbox_ui.actions.checks import assert_equals
from sandbox_ui.pages import map_page, notifications_page


def open_orders() -> None:
    """Opens the side drawer and taps Order history.

    retry_click guards the drawer's open animation so the tap settles even if it
    lands mid-transition. Animations should be OFF in run-suite/CI anyway.
    """
    map_page.menu_button.click()
    map_page.drawer_orders_item.retry_click(message="could not open Order history from the drawer")


def open_support() -> None:
    """Opens the drawer and follows Help to the Support screen."""
    map_page.menu_button.click()
    map_page.drawer_help_item.retry_click(message="could not open Support from the drawer")


def open_drawer() -> None:
    map_page.menu_button.click()


def assert_unread_count(expected_unread_count: int) -> None:
    assert_equals(
        str(expected_unread_count),
        map_page.drawer_notifications_badge.text,
        "unread notification count",
    )


def open_notifications_from_drawer() -> None:
    """Taps Notifications in the open drawer; lands on the notification inbox."""
    map_page.drawer_notifications_item.retry_click(message="could not open Notifications from the drawer")
    notifications_page.title.wait_for()

"""Element catalog for the notification inbox."""

from sandbox_ui.pages.element import Element

title = Element("notifications_title")
back_button = Element("notifications_back_button")
notifications_list = Element("notifications_list")
mark_all_read = Element("notifications_mark_all_read")


def item(notification_id: int) -> Element:
    return Element(f"notification_item_{notification_id}")


def item_title(notification_id: int) -> Element:
    return Element(f"notification_title_{notification_id}")


def message(notification_id: int) -> Element:
    return Element(f"notification_message_{notification_id}")


def new_label(notification_id: int) -> Element:
    return Element(f"notification_new_{notification_id}")

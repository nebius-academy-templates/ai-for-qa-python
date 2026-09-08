"""Element catalog for the map screen (plus the side-drawer entry it hosts)."""

from sandbox_ui.pages.element import Element

menu_button = Element("map_menu_button")
pickup_field = Element("map_from_field")
destination_field = Element("map_to_field")
pull_to_refresh = Element("rides_pull_to_refresh")
pull_hint = Element("rides_pull_hint")
removed_search_button = Element("map_search_button")
rides_list = Element("rides_list")

rides_loading = Element("rides_loading")
rides_error = Element("rides_error")
rides_retry_button = Element("rides_retry_button")

order_ride_button = Element("ride_order_button")
driver_searching_title = Element("ride_driver_searching_title")
driver_found_title = Element("ride_driver_found_title", default_timeout=20)
driver_route = Element("ride_driver_route")
driver_card = Element("ride_driver_card")
complete_ride_button = Element("ride_complete_button")
cancel_ride_button = Element("ride_cancel_button")
completed_title = Element("ride_completed_title", default_timeout=20)
completed_price = Element("ride_completed_price")
book_another_button = Element("ride_book_another_button")
back_home_button = Element("ride_back_home_button")
status_message = Element("ride_status_message", default_timeout=20)

# The tag is on a container, so tests assert presence rather than text.
region_banner = Element("region_banner")

drawer_orders_item = Element("drawer_orders_item")
drawer_notifications_item = Element("drawer_notifications_item")
drawer_notifications_badge = Element("drawer_notifications_badge")
drawer_help_item = Element("drawer_help_item")
drawer_become_driver_button = Element("drawer_become_driver_button")


def ride_price(ride_id: int) -> Element:
    return Element(f"ride_price_{ride_id}", default_timeout=15)


def ride_name(ride_id: int) -> Element:
    return Element(f"ride_name_{ride_id}", default_timeout=15)


def ride_option(ride_id: int) -> Element:
    return Element(f"ride_option_{ride_id}", default_timeout=15)


def ride_selected(ride_id: int) -> Element:
    return Element(f"ride_selected_{ride_id}", default_timeout=15)

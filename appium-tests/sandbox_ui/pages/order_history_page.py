"""Element catalog for the order-history screen."""

from sandbox_ui.pages.element import Element

title = Element("orders_title")
orders_list = Element("orders_list", default_timeout=15)
back_button = Element("orders_back_button")
error_label = Element("orders_error", default_timeout=15)


def order_price(order_id: int) -> Element:
    return Element(f"order_price_{order_id}", default_timeout=15)


def order_route(order_id: int) -> Element:
    return Element(f"order_route_{order_id}", default_timeout=15)

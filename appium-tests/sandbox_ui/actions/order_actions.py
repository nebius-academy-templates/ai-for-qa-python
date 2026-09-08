"""Order history checks and navigation. History prices carry no tilde ("29.70 €")."""

from sandbox_ui.actions.checks import assert_equals, assert_false
from sandbox_ui.pages import map_page, order_history_page


def assert_history_prices(expected: dict[int, str]) -> None:
    """Asserts each expected order price on the history screen."""
    order_history_page.title.wait_for(15)
    for order_id, price in expected.items():
        assert_equals(price, order_history_page.order_price(order_id).text, f"price of order {order_id}")


def assert_history_routes(expected: dict[int, str]) -> None:
    order_history_page.title.wait_for(15)
    for order_id, route in expected.items():
        assert_equals(route, order_history_page.order_route(order_id).text, f"route of order {order_id}")


def assert_history_error(expected: str) -> None:
    """Asserts the inline history load error (shown instead of the list; no retry control here)."""
    order_history_page.title.wait_for(15)
    assert_equals(expected, order_history_page.error_label.text, "order history error")


def assert_order_price(order_id: int, expected: str) -> None:
    order_history_page.title.wait_for(15)
    assert_equals(expected, order_history_page.order_price(order_id).text, f"price of order {order_id}")


def assert_order_absent(order_id: int) -> None:
    order_history_page.title.wait_for(15)
    assert_false(order_history_page.order_price(order_id).is_present(), f"order {order_id} should be absent")


def tap_back() -> None:
    order_history_page.back_button.click()


def assert_ride_form_with_drawer_closed() -> None:
    map_page.destination_field.wait_for()
    map_page.pull_to_refresh.wait_for()
    assert_false(map_page.drawer_orders_item.is_present(), "side drawer should be closed")

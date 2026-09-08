"""Order history steps."""

from behave import step, use_step_matcher

from sandbox_ui import testdata
from sandbox_ui.actions import order_actions

use_step_matcher("re")


@step(r"order history shows the past order routes\Z")
def _history_routes(context):
    order_actions.assert_history_routes(testdata.PAST_ORDER_ROUTES)


@step(r"order history shows the past order prices\Z")
def _history_prices(context):
    order_actions.assert_history_prices(testdata.PAST_ORDERS)


@step(r"order history shows the backend error\Z")
def _history_error(context):
    order_actions.assert_history_error(testdata.BACKEND_ERROR_MESSAGE)


@step(r"I tap Back on Order history\Z")
def _tap_back(context):
    order_actions.tap_back()


@step(r"the ride form is shown with the side drawer closed\Z")
def _ride_form_drawer_closed(context):
    order_actions.assert_ride_form_with_drawer_closed()


@step(r"order (?P<order_id>\d+) is the Yellow ride at its history price\Z")
def _order_price(context, order_id):
    order_actions.assert_order_price(int(order_id), testdata.YELLOW_PRICE_IN_HISTORY)


@step(r"order (?P<order_id>\d+) is not in order history\Z")
def _order_absent(context, order_id):
    order_actions.assert_order_absent(int(order_id))

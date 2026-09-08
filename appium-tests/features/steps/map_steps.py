"""Map steps: ride form, destination search, tariff list, region banner."""

from behave import step, use_step_matcher

from sandbox_ui import testdata
from sandbox_ui.actions import map_actions, region_actions

use_step_matcher("re")


@step(r"the map is ready\Z")
def _map_is_ready(context):
    map_actions.await_ready()


@step(r'I search for the destination "(?P<destination>[^"]+)"\Z')
def _search_destination(context, destination):
    map_actions.search_destination(destination)


@step(r"every tariff shows its catalog name and price\Z")
def _tariffs_show_catalog(context):
    map_actions.assert_tariffs(testdata.RIDE_NAMES, testdata.TARIFF_PRICES_ON_MAP)


@step(r"the pickup shows the resolved location\Z")
def _pickup_resolved(context):
    map_actions.assert_pickup(testdata.PICKUP)


@step(r'the "(?P<tariff>[^"]+)" tariff shows its map price\Z')
def _tariff_price(context, tariff):
    ride_id = testdata.ride_id(tariff)
    map_actions.assert_ride_price(ride_id, testdata.TARIFF_PRICES_ON_MAP[ride_id])


@step(r'I change the pickup to "(?P<pickup>[^"]+)"\Z')
def _replace_pickup(context, pickup):
    map_actions.replace_pickup(pickup)


@step(r'I order the "(?P<tariff>[^"]+)" tariff and a driver is found\Z')
def _order_ride(context, tariff):
    map_actions.select_and_order_ride(testdata.ride_id(tariff))


@step(r'the driver route is "(?P<route>[^"]+)"\Z')
def _driver_route(context, route):
    map_actions.assert_driver_route(route)


@step(r"the destination hint explains how tariffs load\Z")
def _empty_destination_hint(context):
    map_actions.assert_destination_hint(testdata.EMPTY_DESTINATION_HINT)


@step(r"the destination hint explains the pull to refresh gesture\Z")
def _pull_to_refresh_hint(context):
    map_actions.assert_destination_hint(testdata.PULL_TO_REFRESH_HINT)


@step(r"there is no Find offers button\Z")
def _no_find_offers(context):
    map_actions.assert_find_offers_removed()


@step(r"no tariffs are loaded\Z")
def _tariffs_not_loaded(context):
    map_actions.assert_tariffs_not_loaded()


@step(r"I type a whitespace-only destination\Z")
def _type_whitespace(context):
    map_actions.type_destination(testdata.WHITESPACE_ONLY)


@step(r'I replace the destination with "(?P<destination>[^"]+)"\Z')
def _replace_destination(context, destination):
    map_actions.replace_destination(destination)


@step(r'I start a search for "(?P<destination>[^"]+)" without waiting for tariffs\Z')
def _start_search(context, destination):
    map_actions.start_search(destination)


@step(r"the loading indicator shows and the tariffs still arrive\Z")
def _loading_then_rides(context):
    map_actions.assert_loading_then_rides()


@step(r"the tariff search shows the backend error with a retry\Z")
def _search_error(context):
    map_actions.assert_search_error_with_retry(testdata.BACKEND_ERROR_MESSAGE)


@step(r"I tap Retry\Z")
def _tap_retry(context):
    map_actions.tap_retry()


@step(r"the tariff list is shown\Z")
def _tariff_list(context):
    map_actions.await_tariff_list()


@step(r"I pull down to refresh the tariffs\Z")
def _pull_to_refresh(context):
    map_actions.pull_to_refresh()


@step(r"I pull down to refresh without waiting for tariffs\Z")
def _start_pull_to_refresh(context):
    map_actions.start_pull_to_refresh()


@step(r'the "(?P<tariff>[^"]+)" tariff is offered\Z')
def _tariff_offered(context, tariff):
    map_actions.assert_ride_option_shown(testdata.ride_id(tariff))


@step(r'the "(?P<tariff>[^"]+)" tariff is disabled and the others stay enabled\Z')
def _tariff_unavailable(context, tariff):
    ride_id = testdata.ride_id(tariff)
    others = {other: name for other, name in testdata.RIDE_NAMES.items() if other != ride_id}
    map_actions.assert_tariff_unavailable(ride_id, others)


@step(r'the "(?P<tariff>[^"]+)" tariff is selectable again\Z')
def _tariff_available(context, tariff):
    map_actions.assert_tariff_available(testdata.ride_id(tariff))


@step(r'I select the "(?P<tariff>[^"]+)" tariff\Z')
def _select_tariff(context, tariff):
    map_actions.select_tariff(testdata.ride_id(tariff))


@step(r'only the "(?P<tariff>[^"]+)" tariff is selected\Z')
def _only_selected(context, tariff):
    map_actions.assert_only_tariff_selected(testdata.ride_id(tariff), set(testdata.RIDE_NAMES))


@step(r"no tariff is selected\Z")
def _none_selected(context):
    map_actions.assert_no_selected_tariff(set(testdata.RIDE_NAMES))


@step(r'the destination shows "(?P<destination>[^"]+)"\Z')
def _destination_shows(context, destination):
    map_actions.assert_destination(destination)


@step(r"the region banner is shown\Z")
def _region_banner_shown(context):
    region_actions.assert_banner_shown()


@step(r"the region banner is gone\Z")
def _region_banner_gone(context):
    region_actions.assert_banner_gone()


@step(r"I complete the ride\Z")
def _complete_ride(context):
    map_actions.complete_ride()


@step(r"the Yellow ride is completed at its history price\Z")
def _ride_completed(context):
    map_actions.assert_ride_completed(testdata.YELLOW_PRICE_IN_HISTORY)


@step(r"I return home after the ride\Z")
def _return_home(context):
    map_actions.return_home_after_completion()


@step(r"the driver is found and the ride can be completed\Z")
def _driver_found(context):
    map_actions.assert_driver_found()


@step(r"I cancel the ride\Z")
def _cancel_ride(context):
    map_actions.cancel_ride()


@step(r"the ride is cancelled and the tariff list is back\Z")
def _ride_cancelled(context):
    map_actions.assert_ride_cancelled()


@step(r"I book another ride and a driver is found\Z")
def _book_another(context):
    map_actions.book_another_ride_and_find_driver()


@step(r'I order the "(?P<tariff>[^"]+)" tariff while no driver is available\Z')
def _order_without_driver(context, tariff):
    map_actions.order_ride_expecting_no_driver(testdata.ride_id(tariff))


@step(r"the driver search reports no cars and the tariff list is back\Z")
def _no_driver_found(context):
    map_actions.assert_no_driver_found(testdata.NO_CARS_FOUND_MESSAGE)

"""API: Order history pricing."""

import allure

import testdata

pytestmark = allure.feature("API: Order history pricing")


def _total(orders: list[dict]) -> int:
    return sum(order["price"] for order in orders)


@allure.id("233")
@allure.title("Seeded order history totals 5400 cents")
async def test_seeded_history_totals_fifty_four_euros(new_client):
    alice = await new_client()

    with allure.step("Order history holds the three seeded rides"):
        actual = await alice.orders.list()
        assert actual.status_code == 200
        assert [order["id"] for order in actual.body["orders"]] == [1, 2, 3]

    with allure.step("Their prices add up to the seeded total"):
        actual = await alice.orders.list()
        assert _total(actual.body["orders"]) == testdata.SEEDED_HISTORY_TOTAL_CENTS


@allure.id("234")
@allure.title("History total grows by the Turquoise fare after a completed ride")
async def test_history_total_grows_by_turquoise_fare(new_client):
    alice = await new_client()

    with allure.step("Order and complete a Turquoise ride"):
        created = await alice.rides.create(testdata.FROM, testdata.TO, testdata.TURQUOISE.id)
        assert created.status_code == 201
        ride_id = created.body["id"]
        completed = await alice.rides.complete(ride_id)
        assert completed.status_code == 200

    with allure.step("The newest order carries the Turquoise fare and the total grows by it"):
        actual = await alice.orders.list()
        assert actual.status_code == 200
        orders = actual.body["orders"]
        assert len(orders) == len(testdata.SEEDED_ORDERS) + 1
        assert orders[0]["price"] == testdata.TURQUOISE.price_cents
        assert _total(orders) == testdata.SEEDED_HISTORY_TOTAL_CENTS + testdata.TURQUOISE.price_cents


@allure.id("235")
@allure.title("A cancelled Turquoise ride leaves the history total unchanged")
async def test_cancelled_turquoise_ride_leaves_history_total_unchanged(new_client):
    alice = await new_client()

    with allure.step("Order the Turquoise tariff"):
        actual = await alice.rides.create(testdata.FROM, testdata.TO, testdata.TURQUOISE.id)
        assert actual.status_code == 201
        ride_id = actual.body["id"]

    with allure.step("Cancel the active ride"):
        actual = await alice.rides.cancel(ride_id)
        assert actual.status_code == 200
        assert actual.body["status"] == testdata.CANCELLED_STATUS

    with allure.step("Order history still holds three rides with the seeded total"):
        actual = await alice.orders.list()
        assert actual.status_code == 200
        assert len(actual.body["orders"]) == len(testdata.SEEDED_ORDERS)
        assert _total(actual.body["orders"]) == testdata.SEEDED_HISTORY_TOTAL_CENTS

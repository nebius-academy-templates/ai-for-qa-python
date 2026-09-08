"""API: Ride lifecycle."""

import allure

import testdata

pytestmark = allure.feature("API: Ride lifecycle")

SEEDED_ORDERS_WIRE = [order.wire() for order in testdata.SEEDED_ORDERS]


@allure.id("2001")
@allure.title("A completed ride becomes the newest order")
async def test_completed_ride_appears_in_history(new_client):
    alice = await new_client()

    with allure.step("Order the Yellow tariff: a driver is found"):
        actual = await alice.rides.create(testdata.FROM, testdata.TO, testdata.YELLOW.id)
        assert actual.status_code == 201
        assert actual.body["status"] == testdata.DRIVER_FOUND_STATUS
        assert actual.body["driver"] == testdata.DRIVER
        ride_id = actual.body["id"]

    with allure.step("Complete the active ride"):
        actual = await alice.rides.complete(ride_id)
        assert actual.status_code == 200
        assert actual.body["ride"]["status"] == testdata.COMPLETED_STATUS
        assert actual.body["order"]["price"] == testdata.YELLOW.price_cents

    with allure.step("Order history contains the completed ride first"):
        actual = await alice.orders.list()
        assert actual.status_code == 200
        assert len(actual.body["orders"]) == len(testdata.SEEDED_ORDERS) + 1
        completed_order = actual.body["orders"][0]
        assert completed_order["to"] == testdata.TO
        assert completed_order["price"] == testdata.YELLOW.price_cents


@allure.id("2002")
@allure.title("A cancelled ride is not added to order history")
async def test_cancelled_ride_does_not_appear_in_history(new_client):
    alice = await new_client()

    with allure.step("Order the Yellow tariff"):
        actual = await alice.rides.create(testdata.FROM, testdata.TO, testdata.YELLOW.id)
        assert actual.status_code == 201
        ride_id = actual.body["id"]

    with allure.step("Cancel the active ride"):
        actual = await alice.rides.cancel(ride_id)
        assert actual.status_code == 200
        assert actual.body["status"] == testdata.CANCELLED_STATUS

    with allure.step("Order history still contains only the three seeded rides"):
        actual = await alice.orders.list()
        assert actual.status_code == 200
        assert actual.body["orders"] == SEEDED_ORDERS_WIRE


@allure.id("2003")
@allure.title("driver_not_found rejects an order without changing history")
async def test_driver_not_found_rejects_order(new_client):
    alice = await new_client()

    with allure.step("Enable driver_not_found"):
        actual = await alice.sandbox.set_state(testdata.DRIVER_NOT_FOUND, True)
        assert actual.status_code == 200
        assert actual.body == {"condition": testdata.DRIVER_NOT_FOUND, "enabled": True}

    with allure.step("Order the Yellow tariff: no car can be assigned"):
        actual = await alice.rides.create(testdata.FROM, testdata.TO, testdata.YELLOW.id)
        assert actual.status_code == 409
        assert actual.error == {"error": testdata.DRIVER_NOT_FOUND_ERROR}

    with allure.step("Order history still contains only the three seeded rides"):
        actual = await alice.orders.list()
        assert actual.status_code == 200
        assert actual.body["orders"] == SEEDED_ORDERS_WIRE

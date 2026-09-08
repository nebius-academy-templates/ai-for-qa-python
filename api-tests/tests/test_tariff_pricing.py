"""API: Tariff pricing."""

import allure

import testdata

pytestmark = allure.feature("API: Tariff pricing")


@allure.id("229")
@allure.title("Yellow tariff is priced at 2970 cents")
async def test_yellow_tariff_price_matches_catalog(new_client):
    alice = await new_client()

    with allure.step("Ride options list the Yellow tariff at the catalog price"):
        actual = await alice.rides.options(testdata.FROM, testdata.TO)
        assert actual.status_code == 200
        [yellow] = [option for option in actual.body["options"] if option["id"] == testdata.YELLOW.id]
        assert yellow["price"] == testdata.YELLOW.price_cents


@allure.id("230")
@allure.title("Turquoise tariff is priced at 3454 cents")
async def test_turquoise_tariff_price_matches_catalog(new_client):
    alice = await new_client()

    with allure.step("Ride options list the Turquoise tariff at the catalog price"):
        actual = await alice.rides.options(testdata.FROM, testdata.TO)
        assert actual.status_code == 200
        [turquoise] = [option for option in actual.body["options"] if option["id"] == testdata.TURQUOISE.id]
        assert turquoise["price"] == testdata.TURQUOISE.price_cents


@allure.id("231")
@allure.title("An ordered Turquoise ride carries the catalog price")
async def test_ordered_turquoise_ride_carries_catalog_price(new_client):
    alice = await new_client()

    with allure.step("Order the Turquoise tariff: a driver is found"):
        actual = await alice.rides.create(testdata.FROM, testdata.TO, testdata.TURQUOISE.id)
        assert actual.status_code == 201
        assert actual.body["status"] == testdata.DRIVER_FOUND_STATUS
        assert actual.body["option"] == testdata.TURQUOISE.wire()


@allure.id("232")
@allure.title("A completed Turquoise ride is billed at the catalog price")
async def test_completed_turquoise_ride_is_billed_at_catalog_price(new_client):
    alice = await new_client()

    with allure.step("Order the Turquoise tariff"):
        actual = await alice.rides.create(testdata.FROM, testdata.TO, testdata.TURQUOISE.id)
        assert actual.status_code == 201
        ride_id = actual.body["id"]

    with allure.step("Complete the ride: the order is billed at the Turquoise price"):
        actual = await alice.rides.complete(ride_id)
        assert actual.status_code == 200
        assert actual.body["ride"]["status"] == testdata.COMPLETED_STATUS
        assert actual.body["order"]["price"] == testdata.TURQUOISE.price_cents

"""API: Region availability."""

import allure

import testdata

pytestmark = allure.feature("API: Region availability")


@allure.id("238")
@allure.title("Region status flips with region_unavailable and back")
async def test_region_flips_with_the_sandbox_state(new_client):
    alice = await new_client(logged_in=False)

    with allure.step("Baseline: the region is available"):
        actual = await alice.region.status()
        assert actual.status_code == 200
        assert actual.body["available"] is True

    with allure.step("Enable region_unavailable: the region reports unavailable"):
        state = await alice.sandbox.set_state(testdata.REGION_UNAVAILABLE, True)
        assert state.status_code == 200
        assert state.body == {"condition": testdata.REGION_UNAVAILABLE, "enabled": True}

        actual = await alice.region.status()
        assert actual.status_code == 200
        assert actual.body["available"] is False

    with allure.step("Disable it: the region is available again"):
        state = await alice.sandbox.set_state(testdata.REGION_UNAVAILABLE, False)
        assert state.status_code == 200

        actual = await alice.region.status()
        assert actual.status_code == 200
        assert actual.body["available"] is True

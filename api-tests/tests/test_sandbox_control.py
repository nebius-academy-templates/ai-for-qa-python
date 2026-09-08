"""API: Sandbox control."""

import allure

import testdata

pytestmark = allure.feature("API: Sandbox control")


@allure.id("236")
@allure.title("Reset clears an enabled state in this session")
async def test_reset_clears_an_enabled_state_in_this_session(new_client):
    alice = await new_client(logged_in=False)

    with allure.step("Enable slow_backend_response: the snapshot shows it on"):
        state = await alice.sandbox.set_state(testdata.SLOW_BACKEND_RESPONSE, True)
        assert state.status_code == 200
        assert state.body == {"condition": testdata.SLOW_BACKEND_RESPONSE, "enabled": True}

        snapshot = await alice.sandbox.snapshot()
        assert snapshot.status_code == 200
        assert snapshot.body == testdata.SLOW_BACKEND_ENABLED.wire()

    with allure.step("Reset: every state is off again"):
        reset = await alice.sandbox.reset()
        assert reset.status_code == 200
        assert reset.body["status"] == testdata.RESET_STATUS

        snapshot = await alice.sandbox.snapshot()
        assert snapshot.status_code == 200
        assert snapshot.body == testdata.ALL_STATES_DISABLED.wire()


@allure.id("237")
@allure.title("slow_backend_response delays ride options without changing the catalog")
async def test_slow_backend_changes_latency_not_the_catalog(new_client):
    alice = await new_client()

    with allure.step("Enable slow_backend_response"):
        actual = await alice.sandbox.set_state(testdata.SLOW_BACKEND_RESPONSE, True)
        assert actual.status_code == 200
        assert actual.body == {"condition": testdata.SLOW_BACKEND_RESPONSE, "enabled": True}

    with allure.step("Ride options take the slow path but still list the same tariffs"):
        actual = await alice.rides.options(testdata.FROM, testdata.TO)
        assert actual.status_code == 200
        assert actual.elapsed_ms >= testdata.SLOW_BACKEND_MIN_MS
        assert [option["name"] for option in actual.body["options"]] == testdata.TARIFF_NAMES
        assert all(option["available"] for option in actual.body["options"])

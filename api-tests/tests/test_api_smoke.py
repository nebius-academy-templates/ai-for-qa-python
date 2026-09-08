"""API: Smoke.

The authentication smoke shipped in the Week 1 student template.
Broader endpoint coverage is intentionally left for student exercises.
"""

import allure

import testdata

pytestmark = allure.feature("API: Smoke")


@allure.id("2000")
@allure.title("Valid phone and OTP issue a token that opens the data endpoints")
async def test_valid_login_issues_working_token(new_client):
    alice = await new_client(logged_in=False)

    with allure.step("Request an OTP for a valid phone"):
        actual = await alice.auth.request_otp(testdata.PHONE)
        assert actual.status_code == 200
        assert actual.body["status"] == testdata.OTP_SENT_STATUS

    with allure.step("Exchange the OTP for a bearer token"):
        actual = await alice.auth.verify_otp(testdata.PHONE, testdata.VALID_OTP)
        assert actual.status_code == 200
        assert actual.body["token"].strip()
        alice.token = actual.body["token"]

    with allure.step("The token opens the order history"):
        actual = await alice.orders.list()
        assert actual.status_code == 200
        assert actual.body["orders"]

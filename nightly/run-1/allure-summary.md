# Nightly 2026-09-23 03:14

## API suite: 14 executed, 4 failed, 10 passed

| # | Feature | Test | Status | Duration s | Message |
|---|---|---|---|---|---|
| 1 | API: Smoke | Valid phone and OTP issue a token that opens the data endpoints | passed | 0.7 |  |
| 2 | API: Order history pricing | Seeded order history totals 5400 cents | passed | 1.3 |  |
| 3 | API: Order history pricing | History total grows by the Turquoise fare after a completed ride | failed | 1.9 | AssertionError: assert 3699 == 3454 |
| 4 | API: Order history pricing | A cancelled Turquoise ride leaves the history total unchanged | passed | 1.8 |  |
| 5 | API: Region availability | Region status flips with region_unavailable and back | passed | 0.0 |  |
| 6 | API: Ride lifecycle | A completed ride becomes the newest order | passed | 1.8 |  |
| 7 | API: Ride lifecycle | A cancelled ride is not added to order history | passed | 1.9 |  |
| 8 | API: Ride lifecycle | driver_not_found rejects an order without changing history | passed | 1.3 |  |
| 9 | API: Sandbox control | Reset clears an enabled state in this session | passed | 0.0 |  |
| 10 | API: Sandbox control | slow_backend_response delays ride options without changing the catalog | passed | 8.0 |  |
| 11 | API: Tariff pricing | Yellow tariff is priced at 2970 cents | passed | 0.6 |  |
| 12 | API: Tariff pricing | Turquoise tariff is priced at 3454 cents | failed | 0.6 | AssertionError: assert 3699 == 3454 |
| 13 | API: Tariff pricing | An ordered Turquoise ride carries the catalog price | failed | 0.6 | AssertionError: assert {'available':...rquoise', ...} == {'available':...rquoise', ...} |
| 14 | API: Tariff pricing | A completed Turquoise ride is billed at the catalog price | failed | 1.3 | AssertionError: assert 3699 == 3454 |

## Appium suite (stable): 37 executed, 31 failed, 6 passed

| # | Feature | Test | Status | Duration s | Message |
|---|---|---|---|---|---|
| 1 | Driver signup | Driver signup form validates and submits | broken | 16.9 | selenium.common.exceptions.TimeoutException: Message: could not open Become a driver from the drawer (tried for 10 second(s) with 300 milliseconds interval) |
| 2 | Driver signup | Whitespace only driver signup input is rejected | broken | 16.5 | selenium.common.exceptions.TimeoutException: Message: could not open Become a driver from the drawer (tried for 10 second(s) with 300 milliseconds interval) |
| 3 | Driver signup | Success message replaces the earlier validation error | broken | 7.8 | selenium.common.exceptions.WebDriverException: Message: An unknown server-side error occurred while processing the command. Original error: 'POST /element' cann |
| 4 | Onboarding | Location request shows a processing overlay | failed | 6.2 | AssertionError: OTP screen title ==> expected: <Enter the SMS code> but was: <Enter the code from SMS> |
| 5 | Onboarding | Backend error keeps the user on location onboarding | failed | 6.1 | AssertionError: OTP screen title ==> expected: <Enter the SMS code> but was: <Enter the code from SMS> |
| 6 | Map | Pickup is prefilled and can be changed | broken | 8.2 | selenium.common.exceptions.WebDriverException: Message: An unknown server-side error occurred while processing the command. Original error: 'POST /element' cann |
| 7 | Map | Tariffs load automatically without a Find offers button | broken | 22.3 | selenium.common.exceptions.TimeoutException: Message: waiting for visibility of element located by AppiumBy.id: ride_name_1 (tried for 15 second(s) with 500 mil |
| 8 | Map | Ride search lists three tariffs with prices | failed | 7.4 | AssertionError: ride 2 price ==> expected: <~34.54 €> but was: <~36.99 €> |
| 9 | Map | Slow backend keeps the loading indicator visible | passed | 14.9 |  |
| 10 | Map | Backend error on search offers a retry | broken | 18.6 | selenium.common.exceptions.TimeoutException: Message: waiting for visibility of element located by AppiumBy.id: rides_list (tried for 10 second(s) with 500 mill |
| 11 | Map | Minivan tariff grays out while unavailable | broken | 17.2 | selenium.common.exceptions.TimeoutException: Message: waiting for visibility of element located by AppiumBy.id: rides_list (tried for 10 second(s) with 500 mill |
| 12 | Map | Pull to refresh reloads tariffs without Find offers | broken | 16.1 | selenium.common.exceptions.TimeoutException: Message: waiting for visibility of element located by AppiumBy.id: rides_list (tried for 10 second(s) with 500 mill |
| 13 | Notifications | Ride updates appear and can be marked as read | broken | 16.4 | selenium.common.exceptions.TimeoutException: Message: waiting for visibility of element located by AppiumBy.id: rides_list (tried for 10 second(s) with 500 mill |
| 14 | Onboarding | Full onboarding opens the map | failed | 7.1 | AssertionError: OTP screen title ==> expected: <Enter the SMS code> but was: <Enter the code from SMS> |
| 15 | Onboarding | Wrong OTP shows an error | passed | 6.6 |  |
| 16 | Onboarding | Ride options show prices after search | failed | 6.3 | AssertionError: OTP screen title ==> expected: <Enter the SMS code> but was: <Enter the code from SMS> |
| 17 | Order history | Order history shows past orders with prices | broken | 16.2 | selenium.common.exceptions.TimeoutException: Message: could not open Order history from the drawer (tried for 10 second(s) with 300 milliseconds interval) |
| 18 | Order history | Back from order history returns to the ride form | broken | 16.5 | selenium.common.exceptions.TimeoutException: Message: could not open Order history from the drawer (tried for 10 second(s) with 300 milliseconds interval) |
| 19 | Order history | Backend error shows the order history error | broken | 16.5 | selenium.common.exceptions.TimeoutException: Message: could not open Order history from the drawer (tried for 10 second(s) with 300 milliseconds interval) |
| 20 | Onboarding | Extra OTP digits beyond four are ignored | failed | 6.6 | AssertionError: OTP screen title ==> expected: <Enter the SMS code> but was: <Enter the code from SMS> |
| 21 | Onboarding | Correct OTP after a wrong attempt signs in | passed | 7.4 |  |
| 22 | Onboarding | OTP resend is locked by a cooldown | failed | 6.6 | AssertionError: OTP screen title ==> expected: <Enter the SMS code> but was: <Enter the code from SMS> |
| 23 | Onboarding | Skip on the passkey promo continues to location onboarding | failed | 6.4 | AssertionError: OTP screen title ==> expected: <Enter the SMS code> but was: <Enter the code from SMS> |
| 24 | Onboarding | Create a passkey continues to location onboarding | failed | 6.5 | AssertionError: OTP screen title ==> expected: <Enter the SMS code> but was: <Enter the code from SMS> |
| 25 | Onboarding | Short phone shows a validation error | passed | 6.3 |  |
| 26 | Onboarding | Phone input keeps digits only | passed | 5.6 |  |
| 27 | Onboarding | Eight digit phone opens the OTP screen | failed | 6.7 | AssertionError: OTP screen title ==> expected: <Enter the SMS code> but was: <Enter the code from SMS> |
| 28 | Onboarding | Phone form is empty after returning from OTP | failed | 6.4 | AssertionError: OTP screen title ==> expected: <Enter the SMS code> but was: <Enter the code from SMS> |
| 29 | Map | Region banner shows and hides with the sandbox state | passed | 5.8 |  |
| 30 | Map | Region banner does not block ride search | broken | 7.3 | selenium.common.exceptions.WebDriverException: Message: An unknown server-side error occurred while processing the command. Original error: Could not proxy comm |
| 31 | E2E | Search a ride then check order history | broken | 16.0 | selenium.common.exceptions.TimeoutException: Message: waiting for visibility of element located by AppiumBy.id: rides_list (tried for 10 second(s) with 500 mill |
| 32 | E2E | Complete a ride and see it in order history | failed | 29.8 | AssertionError: ride 2 price ==> expected: <~34.54 €> but was: <~36.99 €> |
| 33 | E2E | Cancel a ride without adding it to order history | broken | 15.9 | selenium.common.exceptions.TimeoutException: Message: waiting for visibility of element located by AppiumBy.id: rides_list (tried for 10 second(s) with 500 mill |
| 34 | E2E | No driver found returns to the tariff list | failed | 9.6 | AssertionError: ride 2 price ==> expected: <~34.54 €> but was: <~36.99 €> |
| 35 | Support | Support FAQ expands and contact actions respond | broken | 16.7 | selenium.common.exceptions.TimeoutException: Message: could not open Support from the drawer (tried for 10 second(s) with 300 milliseconds interval) |
| 36 | Ride form | Choosing a tariff changes the single selected option | failed | 8.5 | AssertionError: ride 2 price ==> expected: <~34.54 €> but was: <~36.99 €> |
| 37 | Ride form | Pull to refresh clears the selected tariff | failed | 8.2 | AssertionError: ride 2 price ==> expected: <~34.54 €> but was: <~36.99 €> |

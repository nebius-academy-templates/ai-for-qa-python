@unauthorized
Feature: Onboarding

  @allure.id:101
  Scenario: Full onboarding opens the map
    Given the app starts on phone login
    When I submit the phone "999999999" and land on the OTP screen
    And I confirm the valid OTP and land on the passkey promo
    And I skip the passkey promo and land on location onboarding
    And I enable location and land on the ride form
    Then the map is ready
    And the pickup shows the resolved location

  @allure.id:102
  Scenario: Wrong OTP shows an error
    Given the app starts on phone login
    When I submit a valid phone and a wrong OTP
    Then the wrong OTP error is shown

  @allure.id:103
  Scenario: Ride options show prices after search
    Given I complete onboarding to the map
    When I search for the destination "Market Street"
    Then the "Yellow" tariff shows its map price

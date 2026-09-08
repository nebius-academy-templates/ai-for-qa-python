@unauthorized
Feature: Onboarding

  @allure.id:138
  Scenario: Skip on the passkey promo continues to location onboarding
    Given I reach the passkey promo
    Then the passkey promo shows its title
    When I skip the passkey promo
    Then location onboarding opens

  @allure.id:139
  Scenario: Create a passkey continues to location onboarding
    Given I reach the passkey promo
    When I create a passkey
    Then location onboarding opens

@unauthorized
Feature: Onboarding

  @allure.id:117
  Scenario: Location request shows a processing overlay
    Given I reach location onboarding
    When I start the location request and the processing overlay appears
    Then the map is ready

  @allure.id:118
  Scenario: Backend error keeps the user on location onboarding
    Given I reach location onboarding
    When I enable the sandbox state "backend_error"
    And I start the location request
    Then the location error is shown and I stay on location onboarding
    When I disable the sandbox state "backend_error"
    And I start the location request
    Then the ride form opens

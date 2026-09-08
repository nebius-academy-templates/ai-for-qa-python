Feature: Driver signup

  @allure.id:126
  Scenario: Whitespace only driver signup input is rejected
    Given the map is ready
    When I open Become a driver from the drawer
    And I submit the driver signup form with a whitespace-only name and car "BG 123 AB"
    Then the rejected input shows the driver signup validation error

  @allure.id:127
  Scenario: Success message replaces the earlier validation error
    Given the map is ready
    When I open Become a driver from the drawer
    And I submit the empty driver signup form
    Then the driver signup validation error is shown
    When I submit the driver signup form with name "Test Driver" and car "BG 123 AB"
    Then the driver signup success message is shown
    And the driver signup validation error is gone

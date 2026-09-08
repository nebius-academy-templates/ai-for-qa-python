Feature: Driver signup

  @allure.id:107
  Scenario: Driver signup form validates and submits
    Given the map is ready
    When I open Become a driver from the drawer
    And I submit the empty driver signup form
    Then the driver signup validation error is shown
    When I submit the driver signup form with name "Test Driver" and car "BG 123 AB"
    Then the driver signup success message is shown
    When I tap Back on driver signup
    Then driver signup closes and the ride form is shown

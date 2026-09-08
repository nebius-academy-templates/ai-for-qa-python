Feature: E2E

  @allure.id:128
  Scenario: Complete a ride and see it in order history
    Given I search for the destination "Market Street"
    When I order the "Yellow" tariff and a driver is found
    Then the driver is found and the ride can be completed
    When I complete the ride
    Then the Yellow ride is completed at its history price
    When I return home after the ride
    Then every tariff shows its catalog name and price
    When I open Order history from the drawer
    Then order 4 is the Yellow ride at its history price
    When I tap Back on Order history
    Then the ride form is shown with the side drawer closed
    When I order the "Yellow" tariff and a driver is found
    And I complete the ride
    Then the Yellow ride is completed at its history price
    When I book another ride and a driver is found
    Then the driver is found and the ride can be completed

  @allure.id:129
  Scenario: Cancel a ride without adding it to order history
    Given I search for the destination "Market Street"
    When I order the "Yellow" tariff and a driver is found
    And I cancel the ride
    Then the ride is cancelled and the tariff list is back
    When I open the side drawer
    Then the drawer shows 2 unread notifications
    When I open Notifications from the drawer
    Then notification 2 is an unread "Ride cancelled" update
    When I go back to the ride form from Notifications
    And I open Order history from the drawer
    Then order history shows the past order prices
    And order 4 is not in order history

  @allure.id:132
  Scenario: No driver found returns to the tariff list
    Given I search for the destination "Market Street"
    When I enable the sandbox state "driver_not_found"
    And I order the "Yellow" tariff while no driver is available
    Then the driver search reports no cars and the tariff list is back
    And every tariff shows its catalog name and price

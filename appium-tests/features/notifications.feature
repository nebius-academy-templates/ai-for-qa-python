Feature: Notifications

  @allure.id:134
  Scenario: Ride updates appear and can be marked as read
    Given I search for the destination "Market Street"
    And I order the "Yellow" tariff and a driver is found
    When I complete the ride
    Then the Yellow ride is completed at its history price
    When I return home after the ride
    And I open the side drawer
    Then the drawer shows 2 unread notifications
    When I open Notifications from the drawer
    Then notification 2 is an unread "Ride completed" update
    And notification 1 is an unread "Driver found" update
    When I mark notification 2 as read
    Then notification 2 is read
    When I mark all notifications as read
    Then notification 1 is read and Mark all read is hidden

Feature: Support

  @allure.id:130
  Scenario: Support FAQ expands and contact actions respond
    Given the map is ready
    When I open Support from the drawer
    Then Support shows exactly four FAQ rows
    When I expand the first FAQ
    Then the first FAQ answer explains how to order a ride
    When I open the Contact support dialog
    And I start the sandbox chat
    Then the chat acknowledgement is shown
    When I prepare an email to support
    Then the email acknowledgement is shown
    When I close the contact dialog
    Then the contact dialog is closed

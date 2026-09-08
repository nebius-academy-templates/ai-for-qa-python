Feature: Order history

  @allure.id:135
  Scenario: Back from order history returns to the ride form
    Given I open Order history from the drawer
    When I tap Back on Order history
    Then the ride form is shown with the side drawer closed

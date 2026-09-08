Feature: Order history

  @allure.id:105
  Scenario: Order history shows past orders with prices
    Given the map is ready
    When I open Order history from the drawer
    Then order history shows the past order routes
    And order history shows the past order prices

Feature: E2E

  @allure.id:106
  Scenario: Search a ride then check order history
    Given the map is ready
    When I search for the destination "Market Street"
    Then the "Yellow" tariff shows its map price
    When I open Order history from the drawer
    Then order history shows the past order prices

Feature: Order history

  @allure.id:124
  Scenario: Backend error shows the order history error
    Given the map is ready
    When I enable the sandbox state "backend_error"
    And I open Order history from the drawer
    Then order history shows the backend error

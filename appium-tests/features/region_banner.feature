Feature: Map

  @allure.id:104
  Scenario: Region banner shows and hides with the sandbox state
    Given the map is ready
    When I enable the sandbox state "region_unavailable"
    Then the region banner is shown
    When I disable the sandbox state "region_unavailable"
    Then the region banner is gone

  @allure.id:125
  Scenario: Region banner does not block ride search
    Given the map is ready
    When I enable the sandbox state "region_unavailable"
    Then the region banner is shown
    When I search for the destination "Market Street"
    Then the "Yellow" tariff shows its map price

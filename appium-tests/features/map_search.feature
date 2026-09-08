Feature: Map

  @allure.id:133
  Scenario: Pickup is prefilled and can be changed
    Given the map is ready
    And the pickup shows the resolved location
    When I change the pickup to "Pine Street"
    And I search for the destination "Market Street"
    And I order the "Yellow" tariff and a driver is found
    Then the driver route is "Pine Street → Market Street"

  @allure.id:119
  Scenario: Tariffs load automatically without a Find offers button
    Given the map is ready
    Then the destination hint explains how tariffs load
    And there is no Find offers button
    And no tariffs are loaded
    When I type a whitespace-only destination
    Then no tariffs are loaded
    When I replace the destination with "Market Street"
    Then the destination hint explains the pull to refresh gesture
    And every tariff shows its catalog name and price

  @allure.id:120
  Scenario: Ride search lists three tariffs with prices
    Given the map is ready
    When I search for the destination "Market Street"
    Then every tariff shows its catalog name and price

  @allure.id:121
  Scenario: Slow backend keeps the loading indicator visible
    Given the map is ready
    When I enable the sandbox state "slow_backend_response"
    And I start a search for "Market Street" without waiting for tariffs
    Then the loading indicator shows and the tariffs still arrive

  @allure.id:122
  Scenario: Backend error on search offers a retry
    Given the map is ready
    When I enable the sandbox state "backend_error"
    And I start a search for "Market Street" without waiting for tariffs
    Then the tariff search shows the backend error with a retry
    When I disable the sandbox state "backend_error"
    And I tap Retry
    Then the tariff list is shown

  @allure.id:123
  Scenario: Minivan tariff grays out while unavailable
    Given the map is ready
    When I search for the destination "Market Street"
    Then the "Minivan" tariff is offered
    When I enable the sandbox state "car_unavailable"
    Then the "Minivan" tariff is disabled and the others stay enabled
    When I disable the sandbox state "car_unavailable"
    Then the "Minivan" tariff is selectable again

  @allure.id:131
  Scenario: Pull to refresh reloads tariffs without Find offers
    Given I search for the destination "Market Street"
    When I enable the sandbox state "backend_error"
    And I pull down to refresh without waiting for tariffs
    Then the tariff search shows the backend error with a retry
    When I disable the sandbox state "backend_error"
    And I pull down to refresh the tariffs
    Then every tariff shows its catalog name and price

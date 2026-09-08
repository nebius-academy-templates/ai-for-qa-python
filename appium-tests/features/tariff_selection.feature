Feature: Ride form

  @allure.id:115
  Scenario: Choosing a tariff changes the single selected option
    Given I search for the destination "Market Street"
    When I select the "Yellow" tariff
    Then only the "Yellow" tariff is selected
    And the destination shows "Market Street"
    And every tariff shows its catalog name and price
    When I select the "Turquoise" tariff
    Then only the "Turquoise" tariff is selected

  @allure.id:116
  Scenario: Pull to refresh clears the selected tariff
    Given I search for the destination "Market Street"
    When I select the "Yellow" tariff
    Then only the "Yellow" tariff is selected
    When I pull down to refresh the tariffs
    Then no tariff is selected
    And every tariff shows its catalog name and price
    And there is no Find offers button

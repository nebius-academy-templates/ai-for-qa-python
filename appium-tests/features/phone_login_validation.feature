@unauthorized
Feature: Onboarding

  @allure.id:108
  Scenario: Short phone shows a validation error
    Given the app starts on phone login
    When I submit the phone "1234567"
    Then the phone validation error is shown

  @allure.id:109
  Scenario: Phone input keeps digits only
    Given the app starts on phone login
    When I type "abc123-45.678" into the phone field
    Then the phone field shows only the digits "12345678"

  @allure.id:110
  Scenario: Eight digit phone opens the OTP screen
    Given the app starts on phone login
    When I submit the phone "12345678" and land on the OTP screen
    Then the OTP screen is shown

  @allure.id:111
  Scenario: Phone form is empty after returning from OTP
    Given the app starts on phone login
    And I submit the phone "999999999" and land on the OTP screen
    When I press system back
    Then the phone form is empty

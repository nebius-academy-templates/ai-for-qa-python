@unauthorized
Feature: Onboarding

  @allure.id:112
  Scenario: Extra OTP digits beyond four are ignored
    Given the app starts on phone login
    And I submit the phone "999999999" and land on the OTP screen
    When I confirm the code "123499"
    Then the passkey promo opens

  @allure.id:113
  Scenario: Correct OTP after a wrong attempt signs in
    Given the app starts on phone login
    When I submit a valid phone and a wrong OTP
    Then the wrong OTP error is shown
    When I clear the code and confirm the valid OTP
    Then the passkey promo opens

  @allure.id:114
  Scenario: OTP resend is locked by a cooldown
    Given the app starts on phone login
    When I submit the phone "999999999" and land on the OTP screen
    Then the OTP resend is locked by a cooldown

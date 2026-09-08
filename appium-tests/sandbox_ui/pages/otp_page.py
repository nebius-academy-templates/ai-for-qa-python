"""Element catalog for the OTP screen."""

from sandbox_ui.pages.element import Element

title = Element("otp_title")
code_input = Element("otp_input")
confirm_button = Element("otp_continue_button")
error_label = Element("otp_error")

# Disabled while the 30 s cooldown ticks; its label shows the countdown.
resend_button = Element("otp_resend_button")

"""Interactions and checks for the compact Support FAQ and contact dialog.

Each tap is an action and its result a separate check, so a scenario reads
When/Then.
"""

from sandbox_ui.actions.checks import assert_equals, assert_false
from sandbox_ui.pages import support_page


def await_ready() -> None:
    support_page.title.wait_for()
    support_page.fourth_faq.wait_for()
    assert_false(support_page.fifth_faq.is_present(), "Support should contain exactly four FAQ rows")


def tap_first_faq() -> None:
    support_page.first_faq.click()


def assert_first_faq_answer(expected_answer: str) -> None:
    assert_equals(expected_answer, support_page.first_faq_answer.text, "expanded FAQ answer")


def open_contact_dialog() -> None:
    support_page.contact_item.click()
    support_page.contact_dialog.wait_for()


def tap_chat() -> None:
    support_page.chat_button.click()


def assert_chat_acknowledgement(expected_status: str) -> None:
    assert_equals(expected_status, support_page.contact_status.text, "chat acknowledgement")


def tap_email() -> None:
    support_page.email_button.click()


def assert_email_acknowledgement(expected_status: str) -> None:
    assert_equals(expected_status, support_page.contact_status.text, "email acknowledgement")


def tap_close_contact_dialog() -> None:
    support_page.close_button.click()


def assert_contact_dialog_closed() -> None:
    support_page.contact_dialog.wait_for_gone()

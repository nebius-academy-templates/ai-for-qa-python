"""Support steps: FAQ and the contact dialog."""

from behave import step, use_step_matcher

from sandbox_ui import testdata
from sandbox_ui.actions import support_actions

use_step_matcher("re")


@step(r"Support shows exactly four FAQ rows\Z")
def _support_ready(context):
    support_actions.await_ready()


@step(r"I expand the first FAQ\Z")
def _expand_first_faq(context):
    support_actions.tap_first_faq()


@step(r"the first FAQ answer explains how to order a ride\Z")
def _first_faq_answer(context):
    support_actions.assert_first_faq_answer(testdata.SUPPORT_FIRST_FAQ_ANSWER)


@step(r"I open the Contact support dialog\Z")
def _open_contact(context):
    support_actions.open_contact_dialog()


@step(r"I start the sandbox chat\Z")
def _start_chat(context):
    support_actions.tap_chat()


@step(r"the chat acknowledgement is shown\Z")
def _chat_ack(context):
    support_actions.assert_chat_acknowledgement(testdata.SUPPORT_CHAT_STATUS)


@step(r"I prepare an email to support\Z")
def _prepare_email(context):
    support_actions.tap_email()


@step(r"the email acknowledgement is shown\Z")
def _email_ack(context):
    support_actions.assert_email_acknowledgement(testdata.SUPPORT_EMAIL_STATUS)


@step(r"I close the contact dialog\Z")
def _close_contact(context):
    support_actions.tap_close_contact_dialog()


@step(r"the contact dialog is closed\Z")
def _contact_closed(context):
    support_actions.assert_contact_dialog_closed()

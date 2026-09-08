"""Element catalog for the classic View screen; its resource ids need the package prefix."""

from sandbox_ui.pages.element import Element


def _view_id(view_id: str) -> Element:
    return Element(f"com.sandbox.qa:id/{view_id}")


back_button = _view_id("driver_back_button")
title = _view_id("driver_title")
name_input = _view_id("driver_name_input")
car_input = _view_id("driver_car_input")
submit_button = _view_id("driver_submit_button")
error_text = _view_id("driver_error_text")
success_text = _view_id("driver_success_text")

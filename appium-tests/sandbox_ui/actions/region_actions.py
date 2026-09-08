"""Observable effect of the region_unavailable sandbox state: the region banner."""

from sandbox_ui.actions.checks import assert_true
from sandbox_ui.pages import map_page


def assert_banner_shown() -> None:
    assert_true(
        map_page.region_banner.wait_for().is_displayed(),
        "Region banner should appear when region_unavailable is enabled",
    )


def assert_banner_gone() -> None:
    assert_true(
        map_page.region_banner.wait_for_gone(),
        "Region banner should disappear after disabling the state",
    )

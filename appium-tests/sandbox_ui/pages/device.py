"""Device-level primitives that are not tied to one element."""

from sandbox_ui.rule import driver_factory

ANDROID_KEY_BACK = 4


def hide_keyboard() -> None:
    """Hides the soft keyboard if shown; the call throws when no keyboard is present, which is fine."""
    driver = driver_factory.require()
    try:
        driver.hide_keyboard()
    except Exception:
        pass


def press_back() -> None:
    """Presses the system Back key: a device navigation event, not an in-app back button."""
    driver_factory.require().press_keycode(ANDROID_KEY_BACK)


def pull_down_to_refresh() -> None:
    """Pulls the current scrollable screen downward to trigger pull-to-refresh."""
    driver = driver_factory.require()
    size = driver.get_window_size()
    driver.execute_script("mobile: swipeGesture", {
        "left": size["width"] // 10,
        "top": size["height"] // 6,
        "width": size["width"] * 8 // 10,
        "height": size["height"] * 2 // 3,
        "direction": "down",
        "percent": 0.85,
    })

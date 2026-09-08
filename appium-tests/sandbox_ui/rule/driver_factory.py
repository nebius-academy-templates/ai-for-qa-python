"""Appium session lifecycle. Owns the wrong-APK and session-safety settings."""

from __future__ import annotations

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.webdriver import WebDriver

_current: WebDriver | None = None

# The FIRST session of a run keeps enforceAppInstall=true: both flavors share
# applicationId and versionCode, so without a forced install Appium silently
# keeps whatever build is already on the device (the wrong-build trap). Later
# sessions of the same run skip the reinstall.
_installed = False


def current() -> WebDriver | None:
    """The live session of the running scenario, or None."""
    return _current


def current_device_udid() -> str | None:
    """The device serial of the live session (e.g. emulator-5554), or None."""
    if _current is None:
        return None
    capabilities = _current.capabilities
    return capabilities.get("udid") or capabilities.get("deviceUDID") or capabilities.get("appium:udid")


def require() -> WebDriver:
    if _current is None:
        raise RuntimeError("No active Appium session")
    return _current


def create_driver(appium_url: str, apk_path: str, start_authorized: bool, udid: str | None = None) -> WebDriver:
    """Creates a session; start_authorized passes the launch extra that opens the map directly.

    udid pins the session to one device serial; without it Appium takes the only connected device.
    """
    global _current, _installed
    options = UiAutomator2Options()
    options.app = apk_path
    options.new_command_timeout = 120
    options.full_reset = False
    if udid:
        options.udid = udid
    # A cold emulator can need more than Appium's 30-second default to start UiAutomator2.
    options.set_capability("appium:uiautomator2ServerLaunchTimeout", 60_000)
    # Compose testTags are plain resource-ids ("phone_title"); without this flag the
    # driver rewrites them to "com.sandbox.qa:id/phone_title".
    options.set_capability("appium:disableIdLocatorAutocompletion", True)
    options.set_capability("appium:enforceAppInstall", not _installed)
    if start_authorized:
        options.set_capability("appium:optionalIntentArguments", "--ez authenticated true")

    _current = webdriver.Remote(appium_url, options=options)
    _installed = True
    return _current


def quit_driver() -> None:
    global _current
    driver, _current = _current, None
    if driver is not None:
        driver.quit()

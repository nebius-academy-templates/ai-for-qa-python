"""Failure evidence: screenshot, logcat and page source, saved to disk and attached to Allure."""

import re
import time
from pathlib import Path

import allure

from sandbox_ui.rule import driver_factory

FAILURES_DIR = Path(__file__).resolve().parents[2] / "build" / "reports" / "failures"


def capture_failure(scenario_name: str) -> str:
    """Saves the trio as FAILURES_DIR/<base>.{png,logcat,xml}; returns <base> (files that failed are absent)."""
    base = re.sub(r"[^A-Za-z0-9._-]", "_", scenario_name) + f"-{int(time.time() * 1000)}"
    driver = driver_factory.current()
    if driver is None:
        print("ArtifactsOnFailure: no live Appium session; failure artifacts were not captured")
        return base
    FAILURES_DIR.mkdir(parents=True, exist_ok=True)
    captures = {
        ".png": ("Failure screenshot", allure.attachment_type.PNG, lambda: driver.get_screenshot_as_png()),
        ".logcat": ("Device logcat", allure.attachment_type.TEXT,
                    lambda: "\n".join(e["message"] for e in driver.get_log("logcat")).encode()),
        ".xml": ("UI page source", allure.attachment_type.XML, lambda: driver.page_source.encode()),
    }
    for extension, (name, kind, read) in captures.items():
        try:
            data = read()
        except Exception as error:  # evidence is best effort; never replace the real failure
            print(f"ArtifactsOnFailure: {name} capture failed: {error}")
            continue
        (FAILURES_DIR / f"{base}{extension}").write_bytes(data)
        allure.attach(data, name=name, attachment_type=kind)
    return base


def attach_screen(step_name: str) -> None:
    driver = driver_factory.current()
    if driver is None:
        return
    try:
        allure.attach(driver.get_screenshot_as_png(), name="Screen after step",
                      attachment_type=allure.attachment_type.PNG)
    except Exception as error:
        allure.attach(str(error), name="Screen capture failed", attachment_type=allure.attachment_type.TEXT)

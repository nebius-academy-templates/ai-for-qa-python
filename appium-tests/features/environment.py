"""Behave hooks: one Appium session per scenario, sandbox reset before and after, evidence on failure.

Scenarios start authorized on the ride form. Tag a feature or scenario with
@unauthorized when onboarding itself is the subject.
"""

import os
import sys
from pathlib import Path

import allure

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sandbox_ui.rule import artifacts, condition_control, driver_factory, failure_digest  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_APK = REPO_ROOT / "app/build/outputs/apk/stable/debug/app-stable-debug.apk"


def before_all(context):
    userdata = context.config.userdata
    context.appium_url = userdata.get("appium_url", os.environ.get("APPIUM_URL", "http://127.0.0.1:4723"))
    context.apk_path = str(Path(userdata.get("apk", os.environ.get("APP_APK", DEFAULT_APK))).resolve())
    context.device = userdata.get("device", os.environ.get("DEVICE")) or None


def before_scenario(context, scenario):
    context.failed_step = None
    context.failure_artifacts = None
    start_authorized = "unauthorized" not in scenario.effective_tags
    context.driver = driver_factory.create_driver(
        context.appium_url, context.apk_path, start_authorized, context.device
    )
    # Reset after the app is installed and the session exists: a runner-only reset
    # can miss a clean device, a teardown-only reset cannot recover an aborted run.
    condition_control.reset()
    allure.dynamic.description(_preconditions(start_authorized))


def _preconditions(start_authorized: bool) -> str:
    app_start = (
        "The app starts authorized on the ride form."
        if start_authorized
        else "The app starts unauthenticated on Phone login."
    )
    return (
        "## Preconditions\n\n"
        "- The local fake-api and Appium server are running.\n"
        "- The app and backend sandbox session are reset; all controlled failure states are disabled.\n"
        f"- {app_start}"
    )


def after_step(context, step):
    if step.status == "failed":
        context.failed_step = step
        context.failure_artifacts = artifacts.capture_failure(context.scenario.name)
    else:
        artifacts.attach_screen(step.name)


def after_scenario(context, scenario):
    # A failure before the first step (session creation) has no failed step to describe: no digest.
    if scenario.status == "failed" and context.failed_step is not None:
        failure_digest.write(scenario, context.failed_step, context.failure_artifacts)
    try:
        try:
            condition_control.reset()
        except Exception as error:
            print(f"Teardown reset failed: {error}")
    finally:
        driver_factory.quit_driver()

"""Bridge to the app's sandbox state registry through a component-targeted broadcast.

Two transports, tried in order:

1. Local adb, pinned to the session's device serial:
     adb -s <serial> shell am broadcast -n com.sandbox.qa/.condition.ConditionReceiver \\
         --es condition <name> --ez enabled true
2. The live Appium session via `mobile: shell`, for runners without adb access
   to the device. Requires the server to run with
   --allow-insecure=uiautomator2:adb_shell.

`am broadcast` reports success even when the state was NOT applied (wrong name,
app not started). Delivery proves only that the command reached a device: the
test must assert the observable effect.
"""

import os
import shutil
import subprocess

from sandbox_ui.rule import driver_factory

COMPONENT = "com.sandbox.qa/.condition.ConditionReceiver"


def enable(condition: str) -> None:
    _broadcast("--es", "condition", condition, "--ez", "enabled", "true")


def disable(condition: str) -> None:
    _broadcast("--es", "condition", condition, "--ez", "enabled", "false")


def reset() -> None:
    _broadcast("--ez", "reset", "true")


def _broadcast(*extras: str) -> None:
    am_args = ["broadcast", "-n", COMPONENT, *extras]
    adb_error = _via_local_adb(am_args)
    if adb_error is None:
        return
    session_error = _via_session(am_args)
    if session_error is None:
        return
    raise RuntimeError(
        "Cannot reach ConditionReceiver by either transport.\n"
        f"  local adb: {adb_error}\n"
        f"  appium session mobile: shell: {session_error}"
    )


def _via_local_adb(am_args: list[str]) -> str | None:
    """Returns None on success, otherwise why this transport failed."""
    udid = driver_factory.current_device_udid()
    command = [_adb(), *(["-s", udid] if udid else []), "shell", "am", *am_args]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=15)
    except subprocess.TimeoutExpired:
        return f"timed out: {' '.join(command)}"
    except OSError as error:
        return f"cannot start adb: {error}"
    if result.returncode != 0:
        return f"exit {result.returncode}: {' '.join(command)}\n    {(result.stdout + result.stderr).strip()}"
    return None


def _via_session(am_args: list[str]) -> str | None:
    """Returns None on success, otherwise why this transport failed."""
    driver = driver_factory.current()
    if driver is None:
        return "no live Appium session"
    try:
        driver.execute_script("mobile: shell", {"command": "am", "args": am_args})
    except Exception as error:  # most often: server runs without --allow-insecure=uiautomator2:adb_shell
        return str(error).splitlines()[0] if str(error) else type(error).__name__
    return None


def _adb() -> str:
    for root in (os.environ.get("ANDROID_HOME"), os.environ.get("ANDROID_SDK_ROOT"),
                 os.environ.get("LOCALAPPDATA") and os.path.join(os.environ["LOCALAPPDATA"], "Android", "Sdk"),
                 os.path.expanduser("~/Library/Android/sdk"), os.path.expanduser("~/Android/Sdk")):
        if root:
            for name in ("adb", "adb.exe"):
                path = os.path.join(root, "platform-tools", name)
                if os.access(path, os.X_OK):
                    return path
    return shutil.which("adb") or "adb"

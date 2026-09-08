"""Writes build/reports/digests/test_log_{scenario}_{try}.txt after a failed scenario.

The increasing try suffix preserves evidence across repair attempts. The digest
reuses the files that artifacts.capture_failure saved: Appium drains the device
log buffer on read, so logcat is never fetched twice.
"""

import re
import traceback
from pathlib import Path

from sandbox_ui.rule.artifacts import FAILURES_DIR

SUITE_DIR = Path(__file__).resolve().parents[2]
DIGESTS_DIR = SUITE_DIR / "build" / "reports" / "digests"
REPO_ROOT = SUITE_DIR.parent
MAX_LOGCAT_LINES = 120
TAIL_LOGCAT_LINES = 40
MAX_LINE_CHARS = 240


def write(scenario, step, artifact_base: str | None) -> None:
    """scenario and step are the failed Behave scenario and its failed step; step may be None."""
    DIGESTS_DIR.mkdir(parents=True, exist_ok=True)
    name = _safe(scenario.name)
    try_number = _next_try_number(name)
    exception = getattr(step, "exception", None)
    stem = FAILURES_DIR / artifact_base if artifact_base else None
    screenshot, logcat, page_source = (
        _existing(stem, extension) for extension in (".png", ".logcat", ".xml")
    )

    lines = [
        f"test_log {name} try {try_number}",
        f"scenario: {scenario.name}",
        f"feature : {scenario.feature.name} ({_relative(scenario.feature.filename)}:{scenario.line})",
        f"step    : {step.keyword} {step.name} (line {step.line})" if step else "step    : (none)",
        "",
        f"FAILURE : {_failure(exception, step)}",
        "",
        "--- project stack frames ---",
        _project_frames(getattr(step, "exc_traceback", None)),
        "",
        "--- failure artifacts ---",
        f"screenshot  : {_path(screenshot)}",
        f"logcat      : {_path(logcat)}",
        f"page source : {_path(page_source)}",
        "",
        "--- visible UI resource IDs ---",
        _visible_resource_ids(page_source),
        "",
        "--- logcat slice ---",
        _logcat_slice(logcat),
    ]
    file = DIGESTS_DIR / f"test_log_{name}_{try_number}.txt"
    try:
        file.write_text("\n".join(lines) + "\n")
        print(f"FailureDigest: wrote {file}")
    except OSError as error:
        print(f"FailureDigest: write failed: {error}")


def _safe(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", text)


def _next_try_number(name: str) -> int:
    """try N = max suffix of the existing test_log_{name}_*.txt files, plus one."""
    pattern = re.compile(rf"test_log_{re.escape(name)}_(\d+)\.txt")
    tries = [int(m.group(1)) for f in DIGESTS_DIR.iterdir() if (m := pattern.fullmatch(f.name))]
    return max(tries, default=0) + 1


def _existing(stem: Path | None, extension: str) -> Path | None:
    if stem is None:
        return None
    file = stem.with_name(stem.name + extension)
    return file if file.is_file() else None


def _path(file: Path | None) -> str:
    return str(file) if file else "(missing)"


def _relative(filename: str) -> str:
    path = Path(filename).resolve()
    return str(path.relative_to(REPO_ROOT)) if path.is_relative_to(REPO_ROOT) else filename


def _failure(exception: BaseException | None, step) -> str:
    if exception is None:
        return getattr(step, "error_message", None) or "(no exception recorded)"
    return "".join(traceback.format_exception_only(type(exception), exception)).rstrip()


def _project_frames(tb) -> str:
    """Only the frames from this suite's own files (steps, actions, pages, rule).

    The framework frames below them never explain a failure, they just bury it.
    Falls back to the top of the raw stack when nothing matches (e.g. a failure
    inside the Appium client before any project code).
    """
    if tb is None:
        return "(no traceback)"
    frames = traceback.extract_tb(tb)
    own = [f for f in frames if Path(f.filename).resolve().is_relative_to(SUITE_DIR)]
    shown = own or frames[:8]
    return "\n".join(f'  File "{_relative(f.filename)}", line {f.lineno}, in {f.name}' for f in shown)


def _visible_resource_ids(page_source: Path | None) -> str:
    if page_source is None:
        return "(no page source: ArtifactsOnFailure left no XML for this test)"
    ids = sorted({i for i in re.findall(r'resource-id="([^"]+)"', page_source.read_text(errors="replace")) if i})
    return "\n".join(ids) if ids else "(no resource IDs in page source)"


def _logcat_slice(logcat: Path | None) -> str:
    if logcat is None:
        return "(no logcat: ArtifactsOnFailure left no file for this test)"
    lines = logcat.read_text(errors="replace").splitlines()
    # Anchor only on a crash of the app under test: the uiautomator2 server also
    # dies with a FATAL EXCEPTION on session teardown, and that line is exactly
    # the loud-but-irrelevant kind. The crashing process is named on the next line.
    fatal_at = next(
        (i for i in range(len(lines) - 1, -1, -1)
         if "FATAL EXCEPTION" in lines[i] and i + 1 < len(lines) and "Process: com.sandbox.qa" in lines[i + 1]),
        -1,
    )
    chunk = lines[fatal_at:fatal_at + MAX_LOGCAT_LINES] if fatal_at >= 0 else lines[-TAIL_LOGCAT_LINES:]
    # Cap the line length: Appium echoes response payloads (base64 screenshots)
    # into logcat, and those characters explain nothing.
    return "\n".join(l[:MAX_LINE_CHARS] + " …[truncated]" if len(l) > MAX_LINE_CHARS else l for l in chunk)

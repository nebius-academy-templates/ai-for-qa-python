# api-tests

PyTest + httpx tests for the fake ride-hailing REST API (`fake-api/`). This is the API testing track of the course; the contract under test is [fake-api/openapi.yaml](../fake-api/openapi.yaml).

## Run

The API under test is a separate process; the tests do not start it for you:

```
./gradlew :fake-api:run          # terminal 1: the API under test (gradlew.bat on Windows)
.venv/bin/pytest                 # terminal 2: the suite (.venv\Scripts\pytest.exe on Windows)
```

Create `.venv` once with `uv venv --python 3.12` and `uv pip install -r pyproject.toml`. PyTest reads its settings from the root `pyproject.toml`: test path `api-tests/tests`, async mode, and `--alluredir=api-tests/build/allure-results`. Target another server with `--api-url http://host:port`. Write JUnit XML with `--junitxml=api-tests/build/junit/api.xml`. Reports are Allure: `npx --no-install allure serve api-tests/build/allure-results`. Every request and response pair is attached to the report by the client.

Proof is the PyTest summary of a fresh run, `<n> passed` with `<n>` above zero. Allure results accumulate across runs; clear `api-tests/build/allure-results` before a run whose report you want to show.

## Architecture

Mirrors the layering of `appium-tests/`, adapted to HTTP:

- `conftest.py` - the `new_client` fixture factory: each call opens one `Client` with its own sandbox session (`X-Sandbox-Session` header), resets the sandbox before and after the test (the API twin of the app process restart) and logs in by default (the "authorized start" of the API track: data-endpoint tests do not re-test the auth chain). `new_client(logged_in=False)` skips the login.
- `client/` - one async `Client` with a section per endpoint group (`auth`, `orders`, `region`, `rides`, `sandbox`). Sections build requests, execute HTTP calls through httpx and return `ApiResponse` (status, JSON, elapsed time); they contain no asserts.
- `tests/` - PyTest functions with `allure.step` blocks and plain `assert` against status, success bodies (`.body`), error bodies (`.error`) and response time. There is no actions layer because HTTP responses need no waits or screen state.
- `testdata.py` - wire-level values: integer euro-cent prices, state ids, expected bodies as dataclasses. The API is a black box: nothing is imported from the `fake-api` module.

httpx stays inside the client, where request construction belongs. Tests read as product scenarios and contain no URL building or JSON path strings.

Test style: one module per feature area, `pytestmark = allure.feature("API: <area>")`; `test_<snake_case>` functions with `@allure.id("<n>")` and `@allure.title("<readable name>")`.

## Coverage notes

`intermittent_backend_delay` has no test on purpose: it flips a coin per call, which makes it material for the flaky test lesson, not for a deterministic suite. Data calls carry the simulated 600 ms latency and one slow-state test waits out an 8 s call.

Do not add skipped placeholder tests to reserve Allure IDs: the local Allure Report represents executed tests only.

# Commits deployed to staging on 2026-09-22 (v1.3..v1.4)

```
commit 609baa3
Author: Mira Voss
Date:   2026-09-22 16:10:00 +0200

docs: README run instructions for 1.4


 README.md | 4 ++++
 1 file changed, 4 insertions(+)
commit 7614cc0
Author: Tomas Rehak
Date:   2026-09-22 17:05:00 +0200

feat(sandbox): device-level condition profile for CI fleets

The emulator boxes need a way to pin a sandbox condition that survives
app reinstall and process restart. The registry now starts from the
device profile and returns to it.


 .../main/java/com/sandbox/qa/SandboxApplication.kt    |  2 +-
 .../java/com/sandbox/qa/condition/ConditionConfig.kt  | 19 +++++++++++++++++--
 app/src/main/java/com/sandbox/qa/ui/SettingsScreen.kt |  3 ++-
 3 files changed, 20 insertions(+), 4 deletions(-)
commit e5dc141
Author: Mira Voss
Date:   2026-09-22 18:40:00 +0200

feat(pricing): update Turquoise fare per TAXI-1187


 fake-api/src/main/kotlin/com/sandbox/qa/fakeapi/Domain.kt            | 2 +-
 fake-api/src/test/kotlin/com/sandbox/qa/fakeapi/FakeApiRoutesTest.kt | 2 +-
 2 files changed, 2 insertions(+), 2 deletions(-)
commit 27eb463
Author: Mira Voss
Date:   2026-09-22 20:15:00 +0200

feat(map): navigation drawer redesign

Drawer items follow the new navigation spacing and icon set; profile
header and close affordance restyled to match.


 app/src/main/java/com/sandbox/qa/ui/MapScreen.kt | 20 ++++++++++----------
 1 file changed, 10 insertions(+), 10 deletions(-)
commit 6ccd937
Author: agent-flow[bot]
Date:   2026-09-22 22:30:00 +0200

test: harden OTP transition after staging smoke flake (agent-flow PR #73)

Summary
-------
The staging smoke run on 2026-09-22 failed once in reach_otp with a stale
Next button. Submit the phone form with retry_click, and assert the OTP
screen title explicitly so a wrong screen fails fast instead of timing
out on the code input.

Verification
------------
Verified locally: onboarding_smoke.feature green (2/2).

Review
------
ai-reviewer: LGTM. Adds an explicit screen assertion; retry_click is the
sanctioned transition retry per agent_docs/test_architecture.md.
Reviewers: (none)


 appium-tests/sandbox_ui/actions/onboarding_actions.py | 3 ++-
 1 file changed, 2 insertions(+), 1 deletion(-)
commit 3c9a7ea
Author: Tomas Rehak
Date:   2026-09-22 23:38:00 +0200

ci(nightly): run the API suite before the mobile suite; archive digests

The API suite finishes in under a minute, so a broken backend fails the
job before the 40-minute emulator run. Failure digests are now part of
the nightly artifact.


 .github/workflows/nightly.yml | 5 +++--
 1 file changed, 3 insertions(+), 2 deletions(-)
```

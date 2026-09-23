# #qa-nightly · 2026-09-23

**nightly-bot** · 03:22
> ❌ nightly #412 failed on `v1.4` (3c9a7ea). Appium suite: 31/37 failed. API suite: 4/14 failed.
> Artifacts: nightly-412. Compare: v1.3..v1.4.

**Tomas Rehak (on-call)** · 05:31
> Looking. The API failures are all Turquoise price asserts, that's the pricing change from yesterday, tests need updating. Mobile is a mess though, lots of timeouts on the map.

**Tomas Rehak (on-call)** · 05:46
> Emulator looked wedged at some point, three tests died with "instrumentation process is not running". Restarted Appium.

**Tomas Rehak (on-call)** · 05:50
> Also noticed the map calls are slow. Maybe someone left the intermittent delay on. Turned it off just in case:
> ```
> $ adb shell am broadcast -n com.sandbox.qa/.condition.ConditionReceiver --es condition intermittent_backend_delay --ez enabled false
> Broadcasting: Intent { flg=0x400000 cmp=com.sandbox.qa/.condition.ConditionReceiver (has extras) }
> Broadcast completed: result=0
> ```

**Tomas Rehak (on-call)** · 05:52
> Backend agrees, everything is off:
> ```
> $ curl -s localhost:8080/sandbox/state
> {"slow_backend_response":false,"backend_error":false,"car_unavailable":false,"driver_not_found":false,"intermittent_backend_delay":false,"region_unavailable":false}
> ```
> And logcat says `ConditionReceiver: All conditions reset` after every test anyway. So not that.

**Tomas Rehak (on-call)** · 05:55
> My bet is the workflow change from last night: running the API suite first leaves the sandbox dirty for the mobile run. Re-running the whole thing now with Appium restarted.

**nightly-bot** · 06:09
> ❌ nightly #413 (re-run) failed on `v1.4` (3c9a7ea). Appium suite: 29/37 failed. API suite: 4/14 failed.
> Artifacts: nightly-413.

**Tomas Rehak (on-call)** · 06:14
> Red again but not the same set. Two of the map tests went green this time, so at least part of this is flaky. Handing over to the day shift.

**Lena Ortiz (release manager)** · 08:29
> Standup at 10:00. I need to know by then: do we ship 1.4 to prod today or not, and what exactly is broken. Please don't send me 33 failures, send me causes.

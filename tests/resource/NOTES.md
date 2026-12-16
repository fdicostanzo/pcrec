# tests/resource — notes (history and rationale; not auto-injected)

## The deleted [SIZECAP-CPU] budget (moved verbatim from run_resource_tests.sh at [DFA-MIN-FAST] B2, lane minbuild, 2026-12-01)

SIZECAP_CPU/SIZECAP_SECS existed because Section 1b row 1's refusal path did two Moore minimizations. B2 made minimization n log n (the slowest of the loop's four cells measures 0.11 s), so the loop uses K7_CPU/K7_SECS again. The comment as it stood:

```
# [SIZECAP-CPU] 2026-09-18 (lane btriage2, triage of battery_20260918_051433's
# `test`-stage red on ubuntubudu). ROW 1's REFUSAL PATH NEEDS ITS OWN,
# LARGER CPU BUDGET THAN K7_CPU, AND HERE IS THE MEASUREMENT THAT SAYS SO.
# K7_CPU's own comment above calibrates 45s as "~3x" a MEASURED 15.4s
# (`a{0,25000}`, Mac). Row 1's refusal path measures 25.17s user CPU on the
# SAME dev box (`/usr/bin/time -l build/pcrec -p rx -o /tmp/o.c
# '(?:[a-z][0-9]){1,13000}'`) -- nearly DOUBLE the case that set K7_CPU's
# headroom, because a refusal here does K59RUNG's own documented work: the
# artifact hits the cap once premultiplied, retries once with
# the premultiplied-table denial under [K59-PREMUL]'s drop ladder, and hits the cap
# again -- two minimizations, not one (confirmed: the SAME pattern under
# `--max-emit-bytes=9000000`, which never trips the cap and so never
# retries, measures only 12.58s). 45s therefore leaves this row under 1.8x
# margin on the box that set the budget, not K7_CPU's own ~3x convention.
#
# MANAGER AMENDMENT 2026-09-18 (at the btriage2 landing): the lane's first
# number was 90s, calibrated as ~3.6x the MAC measurement — which is the wrong
# box to calibrate against, since the Mac is not where this failed. The lane's
# own Ryzen estimate (25.17s x ~2.3-2.6 = ~58-65s) leaves 90s at only
# ~1.4-1.55x on the box that actually reds, below even the 1.8x margin the
# lane called insufficient. Raised to 180s (~3x the LINUX estimate, K7_CPU's
# own convention applied to the binding box). SIZECAP_SECS (wall) is raised
# with it because a CPU budget above K7_SECS=120 is INERT on a single-threaded
# compile — the wall bound would have fired first and 90s-CPU-with-120s-wall
# was really a 120s wall bound wearing a CPU label. The watchdog here exists
# to stop a RUNAWAY (which blows past any of these numbers) and not to enforce
# a performance budget, so the asymmetry favours headroom: being too low costs
# a false red and a ~6.5h battery cycle, being too high costs a runaway three
# minutes instead of ninety seconds to be caught.
#
# ubuntubudu (the Linux reference box, an AMD Ryzen 5 1600) is a materially
# slower single core than this dev box's Apple M1 Max, which is what turned
# a comfortable Mac margin into a real CPU-budget miss there: the battery's
# `test.log` shows exit 123 ("CPU limit exceeded (limit 45s of CPU time)")
# on exactly this row, at a near-idle box (trailer's own load line: "load
# average: 0.52, 0.15, 0.05" at the battery's start) -- not contention, a
# genuine budget-margin gap. Row 2 is unaffected (measured 11.27s here,
# comfortably inside K7_CPU on either box) and keeps the shared default.
#
# The fix is scoped to this loop rather than raising K7_CPU itself: Section
# 1's CPU bound is the FEATURE under test there (K7's own resource ceiling),
# so loosening it for everyone would weaken what that section asserts. This
# loop asserts the SIZE cap, not a CPU ceiling, so its watchdog budget only
# needs enough margin to let a legitimately expensive (not runaway) compile
# finish on the slowest box this suite runs on.
SIZECAP_CPU="${SIZECAP_CPU:-180}"
SIZECAP_SECS="${SIZECAP_SECS:-300}"
```

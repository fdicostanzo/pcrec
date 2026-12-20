# lcg2: the R-55 landmark-context oracle (D27 blinded)

## Summary
Delivered `g2_pctx_oracle.h/.c` (the fixed interface, unchanged), `selftest.c`
and `run_selftest.sh`. The self-test passes under gcc-16 `-Wall -Wextra -Werror
-fsanitize=address,undefined`. Counts: 17 hand cases (all expectations derived
in comments), then 400000 brute-force cases against a second formulation:
119087 found, 280913 NOMATCH, 180201 partial-extent runs, 102235 cases with
context-rejected hits, 74327 where the context changes the answer. Minimum
witness length reached: 1 byte (for both the rejected-hit count and the
answer-changing case). PREMISE TEST: landctx_design.md is in the cell and
readable; memfn.h defines `MF_MAX_BACK` as 8 (line 322). The interface could
express every input of THE RULE; nothing was missing, so the STOP RULE did not
fire. No kit code or tests were read.

## The rule as read
From "The ASSIGN semantics and the read bound" and THE ORACLE paragraph: the
answer is the least c with `cfloor <= c < n` where E's verified own positions
hold, c >= w (tested first), and s[c-d] is in S_-d for d = 1..w, PROVIDED every
verified member other than the landmark occurs in `[lo, n)`; otherwise, and
where no c exists, NOMATCH (= n). Context reads below `lo` and `cfloor` are
legal; only c >= w bounds them. Member landmark: own position is s[c] ==
lm_byte. Run landmark: for each j in `[ver_lo, ver_lo+ver_len)`, c+j < n and
s[c+j] in run_set[j].

## Interface
Exactly the manager's: `g2_pctx_in`, `g2_pctx_oracle`, and
`g2_pctx_oracle_count`. Includes only `<stddef.h>` and `<stdint.h>`. With
w = 0 the context loop is empty and the answer is today's (checked in the
brute run, with the `ctx` pointer NULL).

## Self-test
Run with `sh memfn/tests/g2/pctx_oracle/run_selftest.sh` (TMPDIR under the lane
scratch). Hand cases: the worked example (c = 7 with context, 1 without, count
1), c < w at the subject start (found and NOMATCH forms), a full-256 context
position, rest-member absent / present / present only below lo, a context read
below lo, a run landmark with full and partial verified extent (and an extent
overrunning n), cfloor > lo, and n = 0. The cross-check is a second
formulation: one signed-offset constraint list over expanded boolean tables,
scanning c downward, with the rest gate from a histogram of `[lo, n)`. Space:
alphabet 2..3 letters, w 0..3, L 2..4, random ver_lo/ver_len, 0..2 rest bytes,
n 0..12, cfloor sometimes above lo and above n.

## Open readings
1. Run own positions beyond n. Design: "E's own positions hold as today". I
   read a verified position c+j >= n as NOT holding (a run cannot run past
   the subject).
2. Verified extent of length 0. I read it as no own-position constraint:
   every c in `[cfloor, n)` is a hit. Source: "the verified positions hold".
3. Count mode. Design (LC-2 row): "the rejected hits come from G2's reference
   loop run in count mode over the cell's subject". I read: the number of c in
   `[cfloor, n)` whose verified own positions hold and whose context fails
   (c < w or a context set miss). It counts ALL such hits in the range, not
   only those before the ASSIGN answer, and ignores the rest-member gate (the
   gate is PC2 by role and never the context's rejection).
4. The rest gate window is `[lo, n)` (from "tests every VERIFIED member ...
   for presence in `[lo, n)`"), not `[cfloor, n)`; cfloor > lo does not narrow
   it.
5. NOMATCH is returned as n, per the manager's interface; c = n is never a
   hit, since c < n.

## STATE AT HANDOFF
Complete. Files are in `memfn/tests/g2/pctx_oracle/`. No commit (cell, not git).
OWED: none

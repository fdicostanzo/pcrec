# general

## Findings


(working, 18:42) GENERAL-1 CONFIRMED shape: the second probe (`probe_one_pass`) can leave by `one_pass_over` ("one-attempt", compile.c:4618): the refusal's text is lost
(`pcrec:  (pattern offset 0)`) and `run.end` becomes RUN_ONE_PASS_OVER. Details below.
(working, 18:46) and it REFUSES what base accepts (ruling 3): base-low/subject-low, `(?:^|x\bx)` + `(foo|bar|bazz|quux){2}(\w+\s){3}` x 4 + `(x)$`, --max-emit-code-bytes=62414:
base rc=0 "built at --tune=min-size instead", subject rc=1 `pcrec:  (pattern offset 0)`: the run after the probe never gets to the dial (`dial = run.end == RUN_OVER_BYTES`).

### GENERAL-1. NEWLY REFUSED, with an EMPTY message: the second probe can end as a run. CONFIRMED. Severity: refusal (accepted by base at DEFAULT options and SHIPPED limits). Violates ruling 3.
Input (general/t/d51_0): `(?:^|x\bx)`, then `(foo|bar|bazz|quux){2}(\w+\s){3}` 51 times, then `(x)$`, `--features all`, no other option.
- bin/base: rc=0, "the artifact is over a size limit at --tune=balanced; built at --tune=min-size instead, which fits."
- bin/subject: rc=1, `pcrec:  (pattern offset 0)`: refused, no text at all. (Also d50_12, d50_15, d51_3: 4 of 4 tried in the window.)
- Where base refuses too, the refusal's whole text is lost: base-low/subject-low, the same with 4 units (t/h2), and sweep inputs 1171 and 1439 (an empty language:
  `(?:^|x)(foo|bar|bazz|quux){2}\b(\w+\s){3}..`). rc=1 with `err->msg` empty is also what a library caller gets.
Cause: src/core/compile.c:4618. The second probe runs with `cx.one_pass_denied` false (:3585), so its attempt is a one-pass run again. Where the machine then says that one
attempt answers the pattern (`pcrec_dfa_starts_only_at_0`), it leaves through `one_pass_over(.. "one-attempt")`, an exit that does not ask for ST_PROBE. That exit (a) returns with the message
the probe's start cleared, never restoring `late_err`, and (b) writes `run.end` = RUN_ONE_PASS_OVER over the refusal's RUN_OVER_BYTES, so `compile_fitted`'s
`dial = run.end == RUN_OVER_BYTES` is false and the `--tune` return never runs. "The probe never ships" holds; "the probe never changes the answer" does not.
The trace build shows it: last records `fallback size refuse`, then `one-pass ended one-attempt`.
Fix, BUILT (general/fix/compile.c, 8 lines; bin general/fix/pcrec-fix): at that exit, a probe answers "does not fit" as the failing probe does (late_err back, `size_refusal_final`, free, return -1),
leaving `run.end` alone. d51_0, d50_12: rc=0 at min-size again; d51_6 (refused by both): the full text. The answer "no factor" is right there: `--unroll=1`'s own one-pass run ends
at the same place. Effort: small. Blast radius: the probe only. Needs a test: d51_0's shape in section (i), and one on the empty text.
Artifacts of the fixed build for d50_12, d50_15, d51_0, d51_3: byte-identical to base's. Sweep inputs 1171, 1439 and edge 24, 76, 357: the full refusal text is back.

### GENERAL-2. The class behind GENERAL-1: a PROBE is an attempt that borrows the run's exits, and each exit must remember it. CONFIRMED by census. Severity: maintenance. Effort: medium.
Of the exits an attempt has after the setjmp, four are guarded for ST_PROBE by position (the failing landing, the fitting end, and `one_pass_over` at :3890 and :3928, which stand below the landing's
probe block) and one is not (:4618). A new `return` or `one_pass_over` above the caps gets no warning. Cheapest guard now: in `one_pass_over`, a trace-build invariant that the phase is not ST_PROBE;
it would have been red on t/h2. General form: a probe is a RUN of its own that `compile_fitted` asks for (in: factor, one-pass allowed or not; out: "fits" or not), so it has its own `end`,
`RowState`, message and memo, and no driver exit can overwrite the refusal. That removes ST_PROBE, `probe_one_pass`, `first_rows`, the three copies of the late_* writes and `PROBE_ATTEMPTS`.
It unlocks: a probe WITH the fallback rows (GENERAL-3) for free, and a probe at another factor than 1. Trigger: the next change that adds a probe or an exit; not needed to land this one.

### GENERAL-3. Requirement GENERAL-5 (r435) is still open: the probe has no fallback rows. CONFIRMED. Severity: advice (lowest tier; r435 NOTED it). 2 of 1,161 inputs.
subject-low, `(?m)^[^a]{4,20}((a)|ab){4}[^a]{4,20}((a)|ab){4}[^a]{4,20}((a)|ab){4}$` with `-fno-size-term -fprefilter`: refused, no factor named; with `--unroll=1` it compiles (hybrid,
count-collapsed, frame capacity 13, no ceiling). Also edge 76. Base says the same. limits.md 8.4 paragraph 4 stays true ("only where this compile saw that it helps"). NOTE only.

### GENERAL-4. What K286's and K288's text must not claim: two kinds stay by ruling. CONFIRMED. Severity: doc.
(a) Refused though a factor of equal capacity compiles, default ladder: subject-low, `(?:^|x)(?:x+)?((a)|ab){0,12}(?:x+)?(?:x+)?((a)|ab){0,12}(?:x+)?$` with `-fprefilter`: refused, now naming `--unroll=1` (true: it
compiles, as does 2, both with frame capacity 58 and no ceiling). It is ruling 1's price (seen by the first run, named, not taken), not a fault. 1 of 1,161.
(b) Without its prefilter though a smaller factor keeps it: 22 of the first 888 low-limit inputs, base and subject alike, e.g. `(?:^|x)(?:a(b)c){2,9}(?:[a-f]+(z)){8}\Z` (K = 1, 2, 4 all hybrids, capacity 13). There no
ladder ran before the row `drop-prefilter`: no live counter loop, or code under the size term's threshold (120,000; the lowered limits stand below it, so the count overstates
shipped limits). limits.md 8.4 paragraph 1d says so ("a pattern another rung can fit keeps the default factor"). K286's record should say "a program whose ladder ran", not "a pattern".

### GENERAL-5. The one transition that does not start the term over: the compound lever. SUSPECTED, test-only. Severity: maintenance.
"EVERY row starts the size term over" is true of rows. The `LEVER_COMPOUND_OFF` retry (compile.c, `rs->comp_state = COMP_FORCED; .. continue;`) is no row and keeps `st_*[0]` of the
compound's attempt. The deleted block ("a stopped attempt has no sizes, and what stands in `st_*[0]` is an earlier attempt's") was what covered it: now a plain attempt that is STOPPED there
would enter the ladder with `st_ok[0]` true and the compound's figures. Harness entry only, and needs a compound under the limits whose plain text is over three times one. To confirm: such a pattern under the lever.
Fix: one function `size_term_restart()` called by the row path and by the lever. Effort: small.

## PROBED-AND-HELD

**Census (D203).** Transitions: (1) a retrying row, (2) decline-split at the landing, (3) decline-split by the size term, (4) ladder step and ladder to FINAL, (5) late ladder, (6) late probe, (7) second probe after a failed first,
(8) second probe from a FINAL or default refusal, (9) the compound lever; runs: (10) one-pass run ended or held, (11) `--tune` return, (12) its second round (`dial_spent`).
| cell | verdict |
|---|---|
| st_phase, st_idx, st_final_k, st_rescue, st_capexcl, st_past_nodes, st_k/ok/code/total/nodes/whylen, defo.unroll_k | right after 1 to 8 (2 and 3 come before the record is written); 9 = GENERAL-5; locals, so fresh after 10 to 12 |
| st_fc, st_sc | NOT cleared by a row, harmless: each entry is written before the read, or `ok` is false |
| late.* | set once, before any late restore, restored whole; right |
| late_ref, late_err, late_own | right on 5 to 8; LOST at the unguarded exit (GENERAL-1) |
| raise_any | kept on purpose over all attempts of a run (any attempt that could ship); probes return before it is written |
| RowState | 5 whole; 7, 8 from first_rows; cleared at 10 to 12 |
| split_denied | sticky within the run on purpose |
| size_term_bar, threshold | const, of the run's own dial position |
| unroll_seen | never cleared; not written at a returned position; only read by advice. 23 advices named a factor: the 19 whose factor was run all compile, 4 were not run |
| probe_one_pass | only ever set just before the last attempt; right |
| this_run->end | WRONG after 7 and 8 through the exit of GENERAL-1; else right |
| row_waits, notes_said, says | the probes return before they are written; right |
| DFA memo | shared by one-pass and other attempts of ONE run since K288; sound: its key holds the NFA's `present` |
Sibling count: 12 transitions, 1 bug (7 and 8, one exit), 1 suspected (9).

**setjmp (coding.md 1.4).** `probe_one_pass` is volatile; `first_rows` is const and written before the setjmp; `unroll_seen` and `after_one_pass` live in the caller's object. New writes to `late_ref`/`late_err` after the setjmp are the
form that was there (aggregates whose address is taken, no volatile), which r435 noted. By reading only.

**Runs.** Lowered limits (40000/90000), base-low against subject-low-trace: 888 generated inputs (1 to 3 parts x 1 to 8, all option families of the brief) and 273 set within -300..+1800 bytes of
the code limit of their `--unroll=1` form. Internal errors 0, `fit-restart` trips 0. Accepted by base and refused: 0 in these 1,161; all the newly refused inputs come from the aimed search of GENERAL-1.
Message movers 24: the 5 empty texts of GENERAL-1, the others "drop -fprefilter" or a factor newly named. Artifact movers 0.
**Shipped limits**, 72 inputs of 2,000 to 2,900 bytes of pattern: 14 artifacts move, ALL from no prefilter to a hybrid; frame capacity and subject ceiling equal base's in each printed pair (ruling 2 holds); 18 refused by both
(the DFA state limit under `-fprefilter`; `--unroll=1` is refused too). K286's own pattern (72 units) ships as a hybrid at K = 2.
**Answers.** Movers 8, 32, 12, 36, 48, 1, 17, both artifacts built by gcc -O1, 16 subjects each, spans and all groups against libpcre2 (limits raised): no difference where all three answer. On the rest libpcre2 stopped at its
own match limit and base gave up; the subject answers there, and those answers are UNCHECKED.
**Not covered:** a compound pattern, lookaround-DFA declines after a ladder, `row_waits` under both probes, compile time, other movers' answers.
Largest pattern: about 2,900 bytes (shipped). Compiles: about 3,800.

## End
CRITIC COMPLETE

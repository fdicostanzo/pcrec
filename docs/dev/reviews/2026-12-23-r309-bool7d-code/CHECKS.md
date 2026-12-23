# CRITIC CHECKS: bool7d (r309)

## Findings

Own plants: `CHECKS/P<n>/tree`, edits in `CHECKS/mk.py`, logs `CHECKS/P<n>/boolops.log`. "Survives" means `run_bool_ops_tests.sh` of that copy ended rc 0, 59 passed, 0 failed. The core, cli and registry suites were not run on these copies; I grepped every other test file that names `bool-ops` for the three programs' shapes.

### CHECKS-1 CONFIRMED: no check in the bool-ops suite holds a chain nested three deep, so flattening may lose its recursion (severity: answer, a valid program would be refused; effort: one line; blast radius: tests only; src/parse/mod_boolops.c:136)
This unit rewrote `flatten` from inner-first (one pass) to outermost-first with `flat_add` calling itself. That recursion is now the only thing that flattens a chain inside a chain inside a chain.
- Plant P8: `flat_add`'s last line appends the operand (`pcrec_bool_add(cx, &to->ops, t->f[i].body, ...)`) and does not call `flat_add`. It survives, 59/59.
- Input: `--features all,bool-ops --pattern '[a-z]+&(?:.*a.*&(?:.*b.*&~.*c.*))'`
- Observed under P8: `'&' inside a filter of another '&' is not supported yet (pattern offset 24)`. The subject compiles it and finds `match 3 5` on `xx ab abc ba` (correct by hand: `ab` has an a and a b and no c).
- Why: `resolver_check.c`'s chains (lines 57 to 68), `runs.tsv` and the `chain` family of `span_answers.py` all stop at depth two. S4953 removes flattening altogether, so it does not test this.
- Fix: one tree case in resolver_check.c, `a&(?:b&(?:c&~d))` -> `{a&b&c&~d}` (the pinned case count moves), and a row planting P8. Sibling sites of the recursion: 1.

### CHECKS-2 CONFIRMED: nothing tests that the state limit's advice changes when the table entries bind on the attempt machine (severity: doc, a wrong message; effort: one limits.tsv line; blast radius: tests only; src/ir/dfa.c, `d->raisable = false` in `build_dfa_body`)
- Plant P1: that line deleted. It survives, 59/59.
- Input: `--features all,bool-ops --max-dfa-states-goto=20000 --pattern '^(?:(?:a|b)*a(?:a|b){14}&.*&~C)|x'`, C being `\x01` to `\x7e` written in a row.
- Subject: `this '&' needs more than 15748 DFA states; shorten a counted repeat or use fewer filters`. P1: `pattern too complex for the DFA engine (>15748 states; raise with --max-dfa-states-goto)`, which is advice the user has just followed and which cannot help.
- Why: limits.tsv's `table entries` line is a table machine, where `raisable` is already false. S5095 forces the choice at the reader, so its header ("where entries bind") names a site that it does not plant.
- Fix: that program as a limits.tsv line (the pin 17 becomes 18), and a row on the reset. Sibling sites: 1.

### CHECKS-3 CONFIRMED: row 13's place inside a definition is untested (severity: doc, a wrong message; effort: one `def_one` line; blast radius: tests only; src/opt/select_engine.c `sr_island`)
- Plant P2: `*at = (SpanPlaceOf){ NULL, n->reg_at };` in `sr_island`. It survives, 59/59.
- Input: a `.rxt` with caller `(?:a&a)(?&two)` and definition two `xx\bz`, `--features all,bool-ops --ucp -e utf8`.
- Subject: `definition 'two' (...:6): '&' beside a word boundary ... (pattern offset 2)`. P2: the same text without the definition, so offset 2 is read as a place in the caller, inside `(?:a&a)`. This is r298 F6 again.
- Why: the `def_one` cases reach `sr_atomic` and `sr_vm_only` only, and S5097 plants the shared walk. `def_one` also passes no options, so it needs an option argument, or a `(*UCP)` form if one reaches the row.
- Sibling sites: the 3 other `place_of` readers. `sr_atomic` and `sr_vm_only` are tested. `sr_option`'s definition half looks unreachable, since a call to a definition holding an `&` is refused by row 4 first.

### CHECKS-4 CONFIRMED: two row headers give a reason the log does not show, and the driver's new invariant has no plant (severity: maintenance; effort: header text; blast radius: S5086, S5088, compile.c)
- S5086's header says "the driver's invariant answers with an internal error". All nine BAD lines of its log read `internal error: no engine can compile this pattern`, which is select_engine.c:1769, reached before the driver's check.
- So the changed invariant in compile.c (`cx.nbools && chosen != ENGM_DFA`, "passed engine selection without the DFA engine") is shown to fire by no row. S4951 was the row written for its predecessor, and it is deleted. I know no program that reaches it: selection already takes the VM out of the mask when `cx->span` is set. It is a second guard, not a hole.
- S5088's header says "the retry has no engine". Its log reads `limit 'lookaround-cells' has no text for the span route`. The row is red at the right program, by the empty advice cell and not by a retry.
- S5093's header names the `loop` and `route` families. Its log is red in `core`, `loop` and `alts`, and `route` stays green.
- S4926's header was changed from six to seven `island` cases. The file has six, the log has six red, and SAB_REACH_POP asks for six.
- Fix: correct the four headers, and say at the invariant that select_engine.c:1769 answers first.

### CHECKS-5 SUSPECTED: one test that U7d's row asks for is neither present nor listed as left out (severity: design; effort: a sentence, or one blinded author; blast radius: docs/design/checkers/span_row.md:455)
The row's tests include "a D27 author's cases from core.md's printed lines, in package syntax". `grep -rn 'D27\|core.md' tests/bool_ops` finds nothing, and "As built [U7d]" does not mention it. The `census` family does hold the printed answers, but it comes from the design's own `census_programs.tsv` and is parsed by the design model. What would confirm it: the lane saying that no such author ran. Fix: run one, or record the omission.

## PROBED-AND-HELD

**The rows.** I read the header, edit, REACH line and log of all 27. Every one is red in at least one log of a suite it declares, except S3861: its declared suite, `anchoredmatch`, is not among the coordinator's logs. I ran its witness instead: the planted compiler refuses `a{1,4200}` with `internal error: an optional machine met a mandatory-only cap (states)`, and the subject builds it as `search-filter`, so it keeps its defect. The other nine re-aimed rows keep theirs (S3996 still turns `(?<=é)c utf8-search@from` red, 453 of 2005). S4987 and S4992 plant the same line with different defects and give different counts (2 and 1 texts). I found no two rows with the same evidence. A REACH line counts the witness's text in a test file, so it shows that the witness is present, not that it reaches the site; the logs show the second.

**Own plants that were caught:** P4 (`|| cx->span` dropped in `co_culprit`: 1 text), P6 (`rejects_empty` ignoring `&~`: check `retry`, 2 cells), P7 (`is_vm_only` without the start anchor: row 10's `(?<=xy)^(?:a&a)`). P3 (description.c's `&` called exact) survives but is inert: the C differed only in the output file's own name on 33 programs, and the field's readers outside facts are a trace. Seven plants run in all; an eighth (P9) was copied and never built.

**What went away.** `facts.c` no longer asks `nullable => reports_empty` of a program with an `&`; S5093 shows that the error it would have caught is seen by wrong find-all answers and by `retry`. The `states-goto` row has no island text: five patterns joining a start anchor and a Unicode `\b` were all refused before a machine is built, on base and subject alike, so that empty cell was not reached.

**Options.** The suite's emitted run asks default options only. I ran its `route`, `census` and first `outer` part (50 programs) under 20 flag bits and the four other `--tune` positions, with a copy of emit_check.c that sets them: 0 wrong answers. The one difference is the refusal of `(?<=ab{120})(?:b*&~bb)` under `-fno-long-lookaround-dfa`, which denies the machine it needs. Expected answers: the suite's own answer files (libpcre2 and the Python definition, agreeing). Longest pattern: the eight-word `route` program. Longest subject: 126 bytes at most.

**Routes.** In a kept `emit-slice` run (695 artifacts) the start forms `attempt-start`, `reverse-pass`, `pinned`, `end-minus-width`, `landing`, ten prefilter stamps and all table forms occur, though only ten stamps are counted by the check.

**Can a driver pass with nothing compared?** Read, not planted: a dead part, a missing COUNT line, a short answer list, a refused program and a missing family are each red through the pins. Two soft spots, neither with a program that breaks: the `retry` check does not read the compile's exit code, so a refused program passes the five cells that want 0 (`route` compiles three of those five programs); and without libpcre2 both slices SKIP, leaving `runs.tsv`'s 30 programs as the only emitted answers.

**Never asked by the emitted run:** `_search` from a start above 0 except through `_next`, `_match` after the first match, `_match_caps`, `_next_n`, and the `_in` entries.

**Conditions on U7d.** Routes, the size warning, the dead retry, memory, UTF-8 and `pcrec_checker_bearing` each have a check that a plant turns red (S5101, S5100, S5092, S5094, S5089, S5091). Row 14's removal is checked by every program having to compile. The pages have no check that can fail; CONTRACT reads them.

## End

CRITIC COMPLETE

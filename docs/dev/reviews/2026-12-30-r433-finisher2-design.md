# r433: finisher2-design re-check (readiness + fix-induced), one critic (opus)

Subject: docs/design/dfa_engine/finisher_design.md at 2cf727f88. Trees (scratch/crit-finisher2, all returned):
base = af1d06e55; trial = base + trial2.diff; T3 = trial + t3row.diff; k283 = base + `git diff 71a5ba30e lane/k283` (f374f8eaf, src and tests; the generated
cloud_mech_shards.tsv left out, it does not apply on capu4d4); units A and B alone, written by me from section 8's text on k283; three lowered-limit builds of base, trial and T3.

## Verdict

| unit | verdict | reason |
|---|---|---|
| A | READY | built alone from the text on k283: 3,976 pattern and option pairs against the base, 0 differ. Its text leaves out one copy (F4) |
| B | READY | built alone from the text on k283: the same 3,976 pairs, 0 differ; all four refusal texts of the boundary list were reached |
| C | READY WITH TEXT FIXES | the trial moves nothing (below); F1 stops the landing, F2 and F3 make two sentences of the design true |

No finding asks for another design. With today's ten rows nothing differs.

## Findings

**F1. Unit C's three new sabotage rows turn `make test` red: the cloud shard table is not named.** Severity: landing stop. CONFIRMED.
Section 8 lists unit C's files and "Needed: 3 sabotage ids"; it does not list `tests/ci/cloud_mech_shards.tsv`, which must hold exactly the ids on disk.
Run on trial + rows.diff: `bash tests/ci/cloud_mech_check.sh tests/ci/cloud_mech_shards.tsv` prints `DROPPED (in no shard): S99901`, `S99902`, `S99903`; `make test-cloud-population`
ends `*** [Makefile:619: test-cloud-population] Error 1`. The same check on the base passes. lane/k283 regenerates that file too, so the build must start from the merged one.
Proposed: FIX-NOW (text): name the file and its generator in unit C's row.

**F2. "The gate" is only sweeps, and the sweeps never strike a split for the size term.** Severity: medium. CONFIRMED.
Section 8 says each unit "runs the whole gate"; the block under "The gate" holds emit_sweep and and_reach.py, no `make strict`, no `make test`, no sabotage rows. F1 is what that misses.
Counted with a trace build of the trial over the 9,633 corpus patterns: default limits, 526 `split`, 0 strikes; lowered limits (the `lowboth` values), 32 strikes by a refusal, 0 by the size
term (`fb-split-term`), with `auto`; with `--engine=dfa` none, as it must be. So the size term's half of the change is held by `vmfree` alone (S5607, cases of run_split.sh).
Proposed: FIX-NOW (text): the gate is the sweeps AND `make strict`, the full suite and the listed sabotage rows; one line says which half only `vmfree` sees.

**F3. T3's row alone writes an unused function where the machines admit no match and `-fprefilter` is given; so "no other edit" (G3, section 5) is not yet true.** Severity: medium for the promise, none today. CONFIRMED.
Row 4 steps aside under `-fprefilter`, and section 3 says the attach "no longer tests for 'no match' itself" (today mark_finish.c:166 to 167 does). The walk is then built and written, and no success path calls it.
T3 tree, `-p a --features all -fprefilter`, patterns `(a+)\b(b+)`, `(a+)$(b+)`, `x(a*)\b(b+)c`, `(?:(a+)|(b))\b(c+)`: `gcc -O1 -Wall`: "'a__groups' defined but not used". Answers stay right.
With today's rows it cannot be reached: the walk needs `--engine=dfa`, which refuses `-fprefilter`.
Tried fix, built: the attach keeps its test (`|| pcrec_fact_never_matches(cx) == PF_NEVER_MACHINE`). The four compile clean and agree with the VM and libpcre2; the 92-pattern set with `-fprefilter` is unchanged (75 searched by the DFA, 0 differ).
Row 4 can then lose its "or a standing row fills by the walk" half, as today: built too, 2,456 pairs in four arms where T3's row is off (`--engine=dfa`, `-fno-vm-free-search`, `--engine=vm`, `--engine=dfa -e utf8 --ucp`), 0 differ from the base.
Proposed: FIX-NOW (text), in that form: row 4 asks "the VM has a prefilter", the attach keeps its test. It touches section 2 (row 4 and the `fills` paragraph), section 3's last sentence, the attach's lines in section 6, 
sabotage S5933 (it then keeps the attach as its site; its plant and anchor are written again and its suite run once), and the claim "Added alone" gets `-fprefilter` beside it.

**F4. Unit A's text stops one line short.** Severity: low. CONFIRMED by building it. "steps 4 and 5" copy the fit to the job BEFORE the language is asked; the driver reads `fit.pflw` from the job, so A also needs the second copy that step 6
lists with the search's ask (C's). Without it the driver reads a NULL row. Proposed: DOC, half a sentence.

**F5. Cites that move when lane/k283 lands: only mark_finish.c.** Severity: low. CONFIRMED. `pd_*` 44 to 48 -> 49 to 53; the attach 166 -> 171 (its function 169). compile.c, select_engine.c, internal.h, emit_vm.c, emit_dfa.c, emit_iter.c,
compound.c, axes_dump.c, run_core_tests.sh and run_axes.sh are byte-identical between the two trees, so every other cite holds. Proposed: DOC, or cite by function name.

**F6. Comments that become untrue in unit C and are in no list.** Severity: low. CONFIRMED by reading. internal.h: `CAPV_FIXED`, `CAPV_MOVING` ("the row still answers VM") and `CAPV_LIVE` ("the row excludes the DFA"), 4372 to 4382;
the `search` field ("the driver writes ENGM_DFA over a VM artifact's", 4207 to 4213); the readers of `caps_verdict` ("the full move", 4343 to 4350); `Ctx.product.dfa` ("the driver sets it", 5630 to 5641).
Proposed: DOC, same edit: "comments of the fields it changes" in unit C's file list.

**F7. The check of `fills` lets one verdict through.** Severity: low. CONFIRMED by reading, no input. Section 2 says what a DFA row must fill for fixed, moving, none and dead; `live` (only the VM can track it) is not said, and the trial's
test treats it as "none", so a later DFA row that takes a live pattern would pass it. A plant (row 5 also for `live`) and nine patterns with live groups moved nothing: another row always excludes the DFA there today. The writer's own
check (`group_fill_rows[]`) stands behind it. Proposed: DOC: "live: no row of the DFA".

**F8. "One retry a compile is enough" is one per dial position.** Severity: low. CONFIRMED. Section 5, "What T3 finds". Each run starts with nothing struck, so with lowered limits T3's row was struck up to 6 times in one compile
(`n6`, low1), and in 3 patterns a later run kept the split (`\A(a+)(b*)|([ab]+)c([cd]*)`; answers agree). No bound is broken. Proposed: DOC: "a run", and it belongs with T3's bound on compile cost.

**F9. "Only a row for the search alone may be strikable" is held by nothing.** Severity: none today. By reading: `pcrec_finisher_strike` reads the search's row only; no check looks at the column against `entries`. Proposed: NOTED.

## (b) Each fix of r427, and what I tried to break

- **`fills`** (F1 of r427). Wrong fill is an internal error at the choice: plant evidence re-read; the hole is F7. No input reached it.
- **`strikable`, one strike function, the drop's internal error.** Plant: `split` not strikable and both callers asking `pcrec_fit_split` again, lowered limits, `([ab]*a[ab]{12})` and `(ab){2,60}c(d)`: "internal error: a finisher that cannot be struck was
  dropped", exit 1 at once, from inside the recovery point too (it lands again as a broken invariant; no loop). In the trial both callers ask the strike first, so no input reaches it.
- **The settle.** T3's empties found F3. Otherwise base = trial on every never-matching pattern tried.
- **The split writer's one line.** Built into 63 + 35 + 24 + 181 moved artifacts, compiled with `-Wall -Werror=unused-function`: only F3. The artifact that exports the search alone (split_entries.c, 8 patterns): clean under `-Wall -Wextra -Werror`.
- **Reaching the internal errors** ("cannot be struck", "leaves the groups unwritten", "no engine can compile"): none reached. Base against trial (exit, C text, messages): random patterns with `&`, boundaries, calls, callouts, `\K`,
  definitions, over 16 option arms at default and three lowered limits, and 140 split-shaped patterns over all 16 arms at three limit sets: 16,320 pairs, 0 differ, 0 internal errors in base, trial or T3.
  NOT tried: a part compile driven through the library with a caller's own entry request, and `.rxt` composition beyond the gate's own stream.

## (c) T3's row alone

Search from every start, match-here with groups, and the iterator, every group, against `--engine=vm` of the base; the search also against libpcre2. Patterns are mine: nullable loops, lazy and possessive, `(?m)` anchors, `\G`, look-behind,
classes that overlap, empty groups, counted repeats, utf8 with two- and three-byte letters.

| set | patterns | searched by the DFA because of T3's row | differ |
|---|---|---|---|
| hand-written, default | 92 (1 refused by every compiler: branch reset) | 63 | 0 |
| the same: `-fprefilter-collapse`, `--tune=2`, `--tune=-2`, `-fprefilter` | 92 each | 57, 63, 63, 75 | 0 |
| hand-written, `-e utf8`, and with `-futf-check` | 47 each | 35, 35 | 0 |
| split-shaped | 90 | 24 | 0 |
| random | 330 (1 not finished in 200 s, so not compared: `.{2}b*\|c?(([^a]\|a\|\w{0,5}\w+)+(?:ab)+c{1,3}){1,3}`; the slow side not found) | 181 | 0 |

Late refusals, lowered limits, 483 patterns at two limit sets: 416 pattern-and-limit pairs struck a row; 413 give the base's bytes (or the base's refusal), 3 are F8's. The listing (`--harness=finish-listing`) does not move T3's artifact.

## (a) lane/k283

trial2.diff and t3row.diff apply on it unchanged. `dfa_forget_released` clears the declined machine's own pointers (states, origins, facts, segments, contexts); the table, the settle and the attach read none of them: the "no match" proof reads the
search's own forward and reverse machines (kset.c:774), not the finish's. The reset at the start of the build is what lets listing and attach both run. finish_check.py (named, declined, empties, anchored) prints the same lines on k283 and on k283 + trial + T3; its two reds are
my small sample sizes and stand on the base too.

## (d) The gate's commands

Run as written (jobs 6 for 8) in a private clone, BASE = k283 on af1d06e55, TIP = that + trial2.diff + the evidence: 13 sweeps, all `DONE rc=0`, 0 movers, 0 asymmetric. The reach count gives the lane's own five numbers (52, 52, 248, 59, 249) and exit 0; I ran it
with a trace build beside the tree, not through the `borrowtree` line. The anchor check and its `--compile` mode on k283 + trial + rows.diff: no stale anchor, 2,652 rows, 2,621 compile, 0 red.
Arms and populations the table reads that no sweep has: a split struck for the size term (F2). `--no-captures`, `-fprefilter` on the C text and `-e utf8` alone are absent too; r427 swept them with 0 movers, and my pairs cover them: NOTED, no arm asked for.
Suites on trial + rows.diff that the lane did not run: cand-oracle, registry, prefilter-collapse, compound, bool-ops, ucp, tune-dial, prefilter, parse, cli: green; cloud-population, codegen: red (F1).

## Planted errors

Not planted again: the lane's plants.txt shows each row red in its suite. S5933 has to be done again after F3. The two new checks and the three new rows are as r427 asked.

## Not checked

Unit C's plants one by one; the full `make test` and the sanitizers; speed; composition through `.rxt` beyond the gate's stream; A and B through the whole gate (pairs only).

REVIEW COMPLETE

## Dispositions (main, 2026-12-30)

F1, F2, F3 FIX-NOW in the text; F4 to F8 DOC, the same edit; F9 NOTED: only the search's row can be struck, by the one function that strikes. No new design. The build has its go (D253): A and B after lane/capu4d4 and lane/k283 are on main, C also after lane jitsteps has answered whether steps combine.

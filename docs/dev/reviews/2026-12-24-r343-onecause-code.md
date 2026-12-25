# r343 onecause-code: one-critic code round

Subject 90a2ca666 (lane/onecause), base f5fd29092. One critic, all lenses. Trees: `git archive` exports under this directory (`base`, `new`, `fix` = new + the F1 fix below, `low*` = the same with limits lowered in limits.def, `pl/*` = plants).

**VERDICT: NOT LANDABLE as it is. F1 is a blocker: ordinary patterns that compile at BASE are refused as an internal error. A one-line fix was built and tested; with it, and F2 to F4, it may land.**

## Findings

**F1 (BLOCKER, confirmed). A part whose lookaround machine is over any limit is REFUSED, not declined, so a good pattern is refused.**
Repro, default limits, no other option than the module:
`pcrec -p rx --features all --pattern '^#|(?!https?:)[\w:/.]{1,200}$'`
BASE: rc 0, plain DFA artifact. NEW: rc 1, "internal error: compound part 'q' was refused where its whole pattern was not: (?!...) requires the VM engine, which --engine=dfa excludes".
Also `^#|(?=\d{4})\w{1,60}\s{0,40}$`; `^abc|(?=ab|cd)(?:a|b)*a(?:a|b){9}$` (BASE dfa) and `{10}` (BASE vm); `-e utf8 --no-captures`: `^#|a+(?=(?s).{4})$`; the same through an .rxt target whose definition holds the lookahead; the same under `--engine=dfa`.
Cause: a part is compiled with engine DFA. The part crosses a limit and declines (site is right), but the arrival meets the `decline-product` row of `fit_rungs[]` first, which retries with the lookaround DFA denied "whatever its engine request" (src/core/compile.c, `fit_decline_product_applies`). Under engine DFA that retry can only end in select_engine.c's plain refusal "requires the VM engine", so the run's LAST cause is REFUSED and `part_failed` calls it a compiler fault. At BASE every plain refusal was a decline. compound.md §A.1 says it in words: "a part that cannot compile on the DFA refuses, and a refusing part declines the row".
Reach: fuzz at default limits, 16 of 4,500 patterns, all this root. Corpus patterns wrapped as `^#|(?:P)$` (6,463): 3 with `-e utf8 --no-captures --tune=min-size`, 0 with `--no-captures`; with low limits 3 and 8. The unwrapped corpus: 0, which is why a corpus census does not show it.
Fix tried: `fit_decline_product_applies` returns false for a part whose engine is DFA (`pcrec_is_part(s->cx) && s->cx->opt->engine == PCREC_ENGINE_DFA`), so the part ends on the limit it crossed, DECLINED. The skipped retry could never succeed. It moved every witness back; text equal to BASE on all runs listed under HELD; test-alloc green. **PROPOSED: FIX-NOW**, with the first repro as a corpus or walk-faults row and a sabotage row that removes the new test.
Not the way: turning select_engine's refusal into a decline. It would hide a real selection fault in a part.

**F2 (checks, confirmed). Four of the DFA build's decline sites can be made loud with every check I ran green.** Plants `pcrec_ctx_decline` -> `pcrec_ctx_fail`, all four in one tree: `refuse_k7`, `refuse_list`, `refuse_table_states`' `&` text, `refuse_look_cells`. `walk-faults`, all of test-compound and tests/bool_ops see nothing. Two of them are proven reachable in a part (low-limit build: `&` text 3 patterns of 2,500, `refuse_k7` 1 of 6,000), so each is a newly refused pattern in waiting. `refuse_list` was not reached; `refuse_look_cells` is reached in a part once F1 is fixed (its witness crosses the cells budget: "16386 cells > budget 16384" at another pattern).
General form: the rule "every `decline_kinds[]` row ends in a decline" belongs in one place, for example one raise after the row's text is made, or a source check that no `refuse_*` of that table calls `pcrec_ctx_fail`. **PROPOSED: FIX-NOW** (the source check or the one raise; an `&` row and a lookaround row in `fault_causes`).

**F3 (docs, confirmed). Text that still tells the old story.** **PROPOSED: FIX-NOW (DOC).**
- src/core/compile.c, the comment above `pcrec_compound_walk`'s call: "a part compile that fails is the named decline A1b".
- src/opt/derive.c file header: "A DECLINE is a refusal of the part (`pcrec_ctx_fail`)".
- src/gen/emit_dfa.c and emit_vm.c, the one-attempt comments: "the compile REFUSES, which declines a part's row".
- docs/design/compound.md §A.1 (quoted in F1), §A.3 item 3 ("A part's own failure declines the row (refusal, cap overflow, ...)"), §A.5 ("refuses (so the row declines)").
- docs/spec/match_api.md §8.1 ¶1 names memory and an internal error only; §3.7 says "any other reason". Say it once: also an unreadable file and a refused part.
- docs/dev/known_issues.md K235 "no pattern is newly refused": false, by F1.

**F4 (contract, minor, confirmed). Only a REFUSED part is named.** For no memory, internal and unread, `part_failed` passes the part's text without its role, so the launch's "names the part" does not hold for them; §3.7 promises only "that part's own diagnostic", which does. **PROPOSED: NOTED** (main rules which is meant; the text also shares 256 bytes with the prefix, so a long one is cut).

**F5 (style, minor). `pcrec_ctx_raise`, `pcrec_ctx_decline` and the second `va_start` of `pcrec_ctx_fail` leave by a jump with no `va_end`.** BASE had none open at the jump. Formally undefined, harmless with gcc here. **PROPOSED: NOTED**, or `va_end` after the text is made.

## Classification (question 1)
- Decline sites (11 calls, 10 kinds): emitted size, nodes, product, copies, slots (one call, `refuse_size`), the 7 DFA-build calls, the one-attempt bound twice, the derivation. None should be loud. `refuse_auto` cannot fire in a part (engine DFA).
- Plain refusals in a part: the parser's, encoding, options, analysis, measures, memfn string and callout checks see the same text and options as the parent, which passed them. `refuse_long_text`: a part has no info entry. Startpos-guard pair: the part clears one side. `-fprefilter`: the parent is refused first. Character-stepped route: no walk. Captures and VM-only constructs: A1 fails first. Left: select_engine's "requires the VM engine" after `decline-product` (F1).
- Early returns of `compile_driver` before the first attempt leave the cause NONE, which `part_failed` reports as an internal error; all check options the parent passed.

## Probed and held
- Cause as state (question 2): read after a raise only, and every raise writes it; no path reads an old one. The reset in `pf_force_one` is therefore dead but harmless (plant: no test sees it, none can). Label sets equal BASE for every cause; only a memory failure followed by a second raise in one attempt could differ, and nothing resumes there. The late probe keeps the first refusal's cause. No memory for the Job, and exhausted attempts, are said. A part has no second `--tune` run.
- `fix` against BASE, code, text and stderr equal: fuzz 1,500 patterns with random flags; low limits 5,000; the corpus plain (default, `--engine=dfa`, utf8 without captures) and wrapped (two option sets each at default and low limits), and plain at low limits. `new` with `&` patterns at default limits: 2,000, equal.
- Plants red: a new enum value (warning at 3 readers in a normal build, `make strict` fails; the trace reader is seen only in a trace build); "requires the VM engine" as a decline; the cause not said at the refusal; no memory for the Job as a decline (test-alloc). Plants not red and not reachable in a part: `refuse_auto` loud, the captures refusal as a decline. Not judged: UNREAD without its label passes walk-faults; its own row is S5279, not run.
- The new test takes 0.4 s in one process: no need to run it in parallel.
- Cost (instructions, 4 compounds): equal to BASE within 0.02 %.

## Limits of this round
- test-compound has two reds in my exports (`B0` and `E0`: compound_drive exits 2), the same at BASE, cause not looked for. All its other sections pass on `new` and `fix`.
- Not run: make test, the sabotage matrix, `make strict` on the subject, callouts in a compound (by reading: a callout takes the VM, so A1 fails), the `--harness` levers.

## Rulings (main, 2026-12-24)

F1 FIXED as tried: `fit_decline_product_applies` is false for a part bound to the DFA. `walk-faults` takes a third pattern (the first repro); sabotage S5359. Every corpus pattern wrapped as `^#|(?:P)$` (12,920 compiles, two option sets) gives BASE's exit code, text and messages.
F2 FIXED at the class: the rows of `decline_kinds[]` write their words (`say_*`) and `decline_raise` is the table's one raise, so no single limit can be made loud. S5344 plants that raise; S3861 and S5089 re-anchored.
F3 FIXED, all six places, and the entry K235 tells what the corpus did not show.
F4 NOTED: match_api.md 3.7 promises the part's own diagnostic, which every cause gives; the role is named where the text alone would mislead (a refusal).
F5 NOTED.
Not run here: the sabotage rows (the box was held); they go to the cloud with the landing.
Lesson: a census of the corpus's own patterns says little about compounds, because few of them make one; wrap each pattern as a branch of one.

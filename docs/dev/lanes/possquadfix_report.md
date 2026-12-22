# possquadfix — review r299's findings on the possessive-loop pass (K206, K210)

Branch lane/possquadfix, cut from lane/possquad 7de1957d7. BASE is 62eb9066f, SUBJECT is 7de1957d7. Review: `docs/dev/reviews/2026-12-22-r299-possquad-code.md`.

## Summary

F1 to F11, F13 and F14 are done. No possessify verdict, emitted byte, status or message moved on the corpus or on 6,500 generated patterns, and no answer disagreed with libpcre2. No family compiles slower than BASE (worst x1.001).

F1, F2 and F3 are one defect: work paid once per loop around a node. The lane went past the review's candidate in two places, because the same question had two more answers: two gate lists that meet at every level (candidate 58 G instructions at 2,000 gates, now 0.19 G), and same-named groups under a nest (12.4 G, now 0.76 G).

**For whoever lands this beside lane/bool7bfix: one line must be added by hand.** git merges the two without a conflict and the result is wrong. See "Overlaps".

## Findings

- **F1.** `gk_link` returns when there is no predecessor, before it reads a successor.
- **F2.** A node's gate summary is kept on the node (`NodeRec`, `ps_node`; the fold itself is `ps_fold`). Equal gates are one cell (`pg_intern`), and a join marks the longer list and adds the shorter one to it, so each list is read once (`ps_or`).
- **F3.** FIRST of a container and of a completely resolved reference is kept on the node. This includes the caseless fold, which was the expensive part.
- **F4, F10.** The limit stays 4,096. The limits.def row, the comment at the gate list, tuning.md §2.44 and the K206 entry now say that it is reached at the default size limits (gates in a `{0}` or DEFINE body count) and what a caller then sees: more backtracking code, which a size limit can refuse; an atomic group that stays, so the VM instead of the DFA and a refusal under `--engine=dfa`. Answers are the same.
- **F5.** New mech arm `possessify`, which runs run_possessify_tests.sh. S4972 and S4974 moved to it with reach lines. S1156 now names it first; its corpus arm is dropped (0 failures of 71,245 when it was measured).
- **F6.** All 13 plants are red, each through a witness in k206.rxt, k210.rxt or section 11's list. The two past-the-limit plants are red through the stamp in section 1h: 4,096 gates possessive, 4,097 not, with and without an item between. Rows for the four edges: S5036 (overlap), S5037 (ENCL edge), S5038 (atomic restore), S5039 (wide).
- **F7.** The last k210 block is repaired. The seven mark-only plants are red in section 12, which now compares the exact mark count and arm stamp of 9 patterns; `atom_hard0` moves no mark, only the discharge, so it has its own check on the engine.
- **F8.** The counter counts FIRST's frames and members, `cc_solve`'s edges, links, summaries and gates read. Its comment has measured figures. Section 1h has an atomic nest cell. `cls_polarity` stops when the gate's set is used up.
- **F9.** K165 closed with figures. K161's own repro (`run_growth.py --doubling-only matrix/group.poss.last.lit`, depth 250): **0.037 s here, 0.035 s on SUBJECT, 38.7 s on BASE**; the five sibling axes I ran (atomic star, and possessive non-capturing, named, inline, atomic) are 0.028 to 0.037 s with no superlinear step. K161 is left open for main. The review read it as fixed on BASE already; that was its own spelling of the nest. Its own repro is still slow on BASE, so K206's fix is what fixed it.
- **F11.** The stale "fixpoint" texts are corrected in atomic.c, internal.h, run_atomic_diff.sh, poss_arms.md (three places) and run_possessify_tests.sh, and `pss_verdict`'s comment lists what it writes.
- **F13.** One sentence at `cont_fold` and at `co_seal_same`.
- **F14.** `pss_is_gate`, used by the summary and by the count. **Register row 5:** possessify.c still has its hand-written kind switches; this lane adds none and removes the second spelling of "is this a gate". Row 5 stays open.

### The question of F1 to F3, asked of everything the walk visits

"Is this paid once per node, or once per loop around the node?"

| item | paid |
|---|---|
| the walk's visit; a lookaround's body | once |
| FIRST of a group, loop, alternation; a reference and its fold | once (was: per loop) |
| FIRST of a group read as text (arm B) | once per enclosing capture group |
| a node's gate summary; a chain link | once (was: per loop) |
| joining two gate lists | each list read once per link and node, at most 4,096 (was: a product) |
| an item with no position | nothing when nothing precedes it (was: per loop) |
| a position automaton whose body is ambiguous | settled once, from the inside |
| a position automaton whose body stays unambiguous | **per loop**: at most 256 positions, but its zero-width items are read again at each of up to 250 levels |
| arm A1's gate reads | once per quantifier: gates (at most 4,096) x the classes that end its body |
| call-context edges | once |
| `cont_fold` | once per quantifier, only under `--emit-ir` (F13) |

The bold row is what remains of nodes times depth. It was in BASE too, and is 0.29 of BASE's cost on F1's family.

## Measurements

Whole compile, user instructions in G (`perf stat -e instructions:u`), three sizes each. `-` is not measured.

| family | sizes | BASE | SUBJECT | candidate | now |
|---|---|---|---|---|---|
| F1: `\b` x n under 240 levels | 4k/8k/16k | 4.15/7.96/15.57 | 31.0/61.9/123.6 | 1.48/2.83/5.51 | 1.23/2.34/4.56 |
| F1, emitted | 500/1,000/1,400 | 0.77/1.22/3.12 | 3.41/6.66/18.5 | - | 0.31/0.48/1.19 |
| F1, utf8 | 1k/2k/4k | 1.29/2.24/4.14 | 7.85/15.6/31.0 | - | 0.39/0.67/1.21 |
| F2: gates under 240 levels | 1k/2k/4k | 7.63/19.25/64.66 | 5.46/20.32/78.70 | 0.39/0.74/1.68 | 0.12/0.15/0.21 |
| F2, two lists meeting | 500/1k/2k | 119/over 4.5 GB/- | 5.18/19.8/77.8 | 3.79/14.7/58.1 | 0.08/0.12/0.19 |
| F2, utf8 | 500/1k/2k | 0.58/1.05/2.10 | 0.48/0.87/1.77 | - | 0.38/0.70/1.44 |
| F3: caseless references | 1k/2k/4k | 54/108/216 | 27/54/108 | 0.16/0.30/0.59 | 0.14/0.27/0.52 |
| F3, in 200 capture groups | 250/500/1k | 17/33.8/67.4 | - | - | 0.09/0.13/0.21 |
| F3, same-named groups | 125/250/500 | 1.62/6.17/24.3 | - | 0.82/3.12/12.4 | 0.07/0.18/0.76 |
| K206 nest | 30/60/120 | 0.20/2.52/38.3 | - | - | 0.04/0.07/0.13 |
| K210 chain | 500/1k/2k | 1.18/4.39/16.9 | - | - | 0.16/0.31/0.62 |
| K165 ring | 1k/2k/4k | 4.65/17.98/70.68 | 0.32/0.63/1.26 | - | 0.32/0.63/1.26 |
| F8: 500/1,000 loops x gates, ucp | 2 sizes | 127.6/271.8 | 126.0/258.2 | - | 123.0/246.0 |

Flat families against BASE: chain of references x1.000 to x1.001, flat loops x0.996, nested calls x0.97, three everyday patterns x0.995 to x0.999. Atomic nests, literal nests, class nests, gate chains, single and many loops before gates, and gates past the limit are all faster than BASE. Peak memory is within 2 MB of BASE where BASE finishes (4 MB on the K165 ring at 4,000).

Equality with BASE:

- Corpus, old pass beside new in one build (byte VM, byte default, utf8 VM, utf8 with ucp): 6,660 to 6,661 cells each, 0 movers.
- Corpus, C text, status and messages (default, VM, utf8 default, utf8 VM, `--emit-ir`): 6,660 to 6,661 cells each, 0 movers.
- Generated patterns with calls, atomic groups, gates and references: 6,500 (byte; utf8; utf8 caseless ucp), 0 differences.
- Answers against libpcre2: 817 patterns, 180,208 answers, 0 wrong. With the gate limit compiled down to 2: 763 patterns, 168,573 answers, 0 wrong. The new witnesses' expectations are libpcre2's.
- The boundary of the limit is SUBJECT's: 4,096 possessive, 4,097 not.

Suites, exit code read from the direct run: `make strict` 0, test-core 0 (38), test-possessify 0 (46 in the script), tests/resource 0 (81), run_codegen_tests.sh, run_ir_listing.sh and run_comments_axis.sh 0, rxtsource 0 (301). The dfa and vm axes over the two .rxt files: 0 mismatches and 0 undocumented refusals (the axis script itself ends red there, because two files are under its corpus-wide floors). Anchors: all 1,886 rows resolve; AFTER-text lint 0; reach lint green; cloud population green.

### Mech rows (R-1)

Each new, moved or re-aimed row run once through the matrix, one at a time.

| row | suite | result | verdict |
|---|---|---|---|
| S5033-poss_link_reads_for_no_position | resource | resource:1fail/80pass | DETECTED |
| S5034-poss_summary_not_kept | resource | resource:2fail/79pass | DETECTED |
| S5035-poss_first_not_kept | resource | resource:7fail/74pass | DETECTED |
| S5036-poss_link_union_unseen | harness | corpus:4fail/63pass | DETECTED |
| S5037-poss_encl_edge_dropped | harness | corpus:6fail/113pass | DETECTED |
| S5038-poss_atomic_dep_not_restored | harness | corpus:6fail/113pass | DETECTED |
| S5039-poss_wide_list_reads_empty | resource | resource:2fail/79pass | DETECTED |
| S5040-poss_gate_list_marked_per_join | resource | resource:3fail/78pass | DETECTED |
| S4971-poss_nest_built_per_level | resource | resource:5fail/76pass | DETECTED |
| S4972-poss_ambiguity_leaks_to_sibling | possessify | possessify:2fail/45pass | DETECTED |
| S4974-poss_literal_does_not_cut_dep | possessify | possessify:2fail/45pass | DETECTED |
| S4977-poss_context_walk_per_group | resource | resource:1fail/80pass | DETECTED |
| S4978-poss_gate_list_unbounded | resource | resource:3fail/78pass | DETECTED |
| S1156-poss-absent-row-narrows | possessify possdiff | possessify:2fail/44pass, possdiff:2fail/293pass | DETECTED |

Plants of the review, adapted to this code and compiled in: all 13 answer plants, both past-the-limit plants and all 7 mark-only plants are red. One more of my own (the gate mark is not renewed between two joins, a lost match) was green, and is now red through a block in k206.rxt.

## Overlaps

- **lane/bool7bfix (0a1ce4af2): merges without a conflict and is then WRONG.** Its `test_end` marker fills the summary's `u`; since lane/possquad a summary also has `a0`, and the merged build answers `\d++&\d` and `(?>\d+)&^\d$` with "internal error: possessify: A1 continuation disagrees with FOLLOW". Fix, in `pss_run` after `bs_all(P->test_end->sum->u);`: **`bs_all(P->test_end->sum->a0);`**. Tried on a merged copy: both patterns get lane/bool7bfix's own message again. Its other arms sit in functions this lane also edits (`first_eval`, `ps_node`, now named `ps_fold`, `pss_walk`); they merge as intended, and the kept values cover the new kind, which is read through like a group. Its rows need their anchors checked on the merged tree.
- **lane/smallfix (eddecf0cd):** both edit `cls_polarity`: it changes where the search starts, this lane adds an early stop. It merges without a conflict, builds clean, and sections 11 and 12 are green on the merged copy.
- Conflicts with main 966ce77b2: known_issues.md, the shard table, tests/resource (script and CLAUDE.md) and the pin files. No source file.

## STATE AT HANDOFF

- Last ruling applied: R-1.
- Files: src/opt/possessify.c; comments in atomic.c, callout.c, internal.h; limits.def's row text; docs (tuning.md §2.44, known_issues.md, poss_arms.md, src/opt/NOTES.md); tests (possessify, recursion, resource, mech arm and rows S5033 to S5040, pins, shard table).
- No abi event: no emitted byte moved.
- Owed by main: the one line for lane/bool7bfix above; K161's closing; the cloud verdicts of the runs dispatched for this branch; the pins and the shard table are regenerated at the merge.

# r302: possquadfix, the fix-up of the possessify pass's work bounds (code round, lane possquadfix)

**Subject.** Branch lane/possquadfix at 7b6e8b385; previously reviewed tree 7de1957d7; BASE 62eb9066f (parent of lane possquad's first commit). Code: src/opt/possessify.c, callers atomic.c and callout.c.
**Verdict.** The branch by itself keeps its promise: no answer, artifact or status moved, and no family measured costs more than before. **It must not be merged into main as git merges it**: possessify.c merges without a conflict and the result fails with an internal error on patterns with `&` (F1; one-line fix, tested). Beside F1, three answer-level guards (F2) and two small cost items (F3, F4) are proposed before landing.

## Lenses as run

| lens | model | question | why chosen |
|---|---|---|---|
| SOUND | opus | does any pattern get a possessive mark PCRE2 disagrees with, or other bytes than reviewed / BASE? | the promise; kept values are new; carries the two standing questions |
| CPLX | opus | is work and memory bounded on every family a user can write, and is anything dearer? | the subject is a complexity fix |
| CHECK | opus | which defect of the new code would no standing check see? | 8 new rows, 4 moved, a new mech arm |

Coordinator's own: corpus byte sweeps, the trial merge with main (F1), a survey-only plant (F4), verification.
Found by: coordinator F1; CHECK F2, F5, F6; CPLX F3, F4, F7, F8, F9; SOUND F10.

## Findings

| id | from | finding | proposed | reason |
|---|---|---|---|---|
| F1 | coordinator | **Merge defect, main dead3f88b + subject.** main's U7b adds the `&` operand's END marker and presets its summary with `bs_all(P->test_end->sum->u)` (`pss_run`). The lane gave `PSum` a third set, `a0`, that `ps_eval` returns as FOLLOW. Git merges both cleanly, `a0` stays empty, and `cont_check` stops: "internal error: possessify: A1 continuation disagrees with FOLLOW". | FIX-NOW, at the merge | 117 of 600 generated `&` patterns; tests/bool_ops goes red (110 of 114 texts). With `bs_all(P->test_end->sum->a0)` added: 0 of 600 differ from main on auto, vm and dfa, bool_ops 16 of 16 |
| F2 | CHECK-1, 2, 3 | Three one-line errors in the fix's own code each give a WRONG ANSWER with the checks run on them green: (a) `P->marked` not reset on `ps_or`'s wide exit; (b) `gk_link`'s early return also taken when the only end is position 255; (c) `cls_polarity`'s early return taken one interval early. The subject answers all three right. | FIX-NOW | (a) a posslimit case of the m07 shape, wanting 0x0; (b) a k206.rxt block with a 256-position body; (c) k206.rxt `(z)[,a]+(?<=a),` on `za,`; a sabotage row each. (c) is seen today only by `make test-axes` |
| F3 | CPLX-1 | `gk_link`'s comment says an item with no position "pays nothing"; it pays a scan of about 345 instructions, 69 % of the pass on F1-of-r299's own family. | FIX-NOW | one line (`memcmp` with zeros, the same predicate): pass 4,544 to 1,700 M on ZP_12500, compile 5,737 to 2,894 M; 0 of 6,631 corpus patterns move |
| F4 | CPLX-2 | The survey walk (free discharge, callouts) prints no work record, so section 1h counts only the marking walk, and the survey is the dearer one (3,025 against 1,519 M with possessive nests). | FIX-NOW | confirmed by a plant: the summary re-folded in the survey only costs 2.5, 3.4 and 4.7 times the whole compile at depth 60, 120 and 240, and 4.1 times the memory at 240, with every step count unchanged and 1h green. Print a second record and add one possessive-nest case |
| F5 | CHECK-4, 7, 8, 9 | Four more one-line errors go unseen: the wide-list exemption of the `--emit-ir` self-check (internal error), a joined gate not marked, a widened reference kept (both lose a verdict only), and the second compare in `ps_gate` (internal error under `--emit-ir`). | FIX-NOW with F2 (the first two), PLAN (the rest) | each is one line in an existing list; witnesses in CHECK/wit |
| F6 | CHECK-5, 6 | The step counter has blind spots: hash probes are not charged (a constant hash is x4 per doubling with equal steps), and a removed charge leaves 1h green and blinds the row it serves (S5033, S5040). | PLAN | not a defect of the pass; `make mech` would report the blinded rows. At least name the hash in the "Not counted" comment |
| F7 | CPLX-3 | The gate read per quantifier is gates x end positions: 26 M instructions per quantifier at 4,096 gates and 119 ends; limits.def names only the first factor. | DOC now, PLAN the code | both factors are capped and it is linear in quantifiers; cheaper than reviewed and BASE. Valuing against the union of the end classes removes the factor |
| F8 | CPLX-4 | `ds_has` (atomic.c) searches the discharge list once per atomic group: quadratic. | K entry | in BASE too. `dis_walk` 2.7 / 10.4 / 40.8 M at 1,000 / 2,000 / 4,000 groups, 1,929 M (5.9 % of the compile) at 16,000 |
| F9 | CPLX-5 | n references to a name held by n groups: the pass reads n x n members (x3.9 per doubling), and `pcrec_bref_resolve` (parse/mod_backrefs.c) is far worse. | K entry for `pcrec_bref_resolve`; NOTED for the pass | in BASE too: `pcrec_bref_resolve` 519 to 4,079 M from 500 to 1,000, x7.9; it is 65 % of BASE's compile at 1,000. The critic measured 526 G for a 68 KB pattern |
| F10 | SOUND-1 | The "no gate in it" shortcut (`PCont.flat`, `first`, `Pss.gates`) is a special case of the summary now kept on the node. | PLAN | a simplification: without it 0 of 6,631 patterns move, cost +0.2 to 0.3 % on two nests |

## Verification (coordinator, inline)

- F1: trial merge with `git merge-tree`, exported and built (0 warnings); 600 seeded patterns on three engines; the fix on a private copy. Non-`&` patterns: 2,500 of the round's pool, merged against main, 0 moved.
- F2, F5: every witness re-run on subject and plant; the libpcre2 answer read for (b), (c) and the reference case. (a)'s full pattern is refused by libpcre2 (error 135), so its expected answer rests on the subject, the critic's reduced pattern and reading. That no suite sees them rests on the critic's runs (listed in its text); I re-ran section 1h on (a). No whole `make test` was run on any plant.
- F3, F4, F7, F8, F9: callgrind re-run. F3's edit and F10's plant: emitted C of 6,631 corpus patterns, vm engine, 0 differ.
- F6: the constant-hash cells and 1h on plants M05, M19, M25 re-run.
- Corrections: F8's critic text gives 13 / 52 / 204 M; those are the recursive entry's figures, five times the real ones.

## PROBED-AND-HELD

- Corpus: emit_sweep subject against reviewed and against BASE, 8,163 patterns and 493 composition files, all streams: the only mover is `--list-limits` (the PCREC_MAX_POSS_GATES row and its text), which the subject declares.
- 11,804 generated patterns on three trees: 0 moved; 4,811 with a possessive verdict against libpcre2: 0 wrong. The answer arm saw one of four unsound plants, the byte arm all four, so the byte identity is the strong evidence.
- 30 patterns at 4,094 to 4,098 gates, vm and auto: subject equals reviewed.
- Everyday patterns: -0.08 to +0.09 % instructions against reviewed. The two-list nest that cost 82 G at depth 240 costs 0.23 G.
- The 12 rows go red in the suite they name, by the credited assertion; each is in one cloud shard; anchors resolve in the subject and in the trial merge. run_possessify_tests.sh on the subject: 46 of 46.

## Not covered

The K206 table's cells one by one; deliberate hash collisions; branch reset (not implemented), verbs and variables; `run_possdiff.sh` on S1156; the whole `make test`, mech or sanitizers. run_possessify_tests.sh on the trial merge was cut by its 400 s limit, no verdict.

## Freeze drift and landing notes

main moved from 9975e90a7 to dead3f88b (journal only). The branch conflicts with main in 8 files, none under src/: known_issues.md, cloud_mech_shards.tsv, d3_census.tsv, d3_floor.tsv, tests/resource/CLAUDE.md, run_resource_tests.sh, run_rxtsource_tests.sh, manifest_s2_vm_forced.tsv. The generated ones want regenerating on the merged tree.

## Lessons for the guide

- A fix-up branch behind main gets a trial merge, built and driven through whatever main added to the same files. A clean text merge says nothing about a struct that gained a field on one side and an initialiser on the other.
- A preset summary should be written by the one function that knows all its fields (`ps_bytes` here), not by hand.

## Rulings (main, 2026-12-22)

As proposed, with these notes. The fixes go on lane/landstack3, the branch this change lands with, not on lane/possquadfix.

- F1: FIXED in the merge e94a7cc0b before this review came in (found from the lane's own note and by the same shape). Two refusal rows in tests/bool_ops pin it; without the line both are an internal error. The guide lesson "a preset summary is written by the one function that knows all its fields" goes with F2's fix: the two presets of `pss_run` call one helper.
- F2, F3, F4 and the first two of F5: FIX-NOW, one fix lane on the landing branch, together with r303's and r304's.
- F5 (the other two), F6, F10, and F7's code half: PLAN, one row for the possessify pass. F6's hash is named in the "Not counted" comment now, F7's second factor in limits.def's text now.
- F8: K215. F9: K216.
- Process: ACCEPTED, a trial merge at setup when main has changed a file the subject changes, and main's new suites run on it. The breach of the process cap is noted; the test script takes its job count from the machine, so a brief names `PROCS`/`JOBS` for each suite it allows.

# Lane tagt2fix: review r418's fixes to step T2 of the moving groups on the DFA
2026-12-29, opus. Cut from 42df2df1c (lane/tagt2 68f24c2ee with main merged). Rulings: r418's, D247; the lane's rulings file stayed empty.

| commit | item |
|---|---|
| dec9f30bf | 1: F1, a run of bytes that decide nothing is one step |
| 93306469f | 2, 3: F2 refused at once; F9 the limit's name and option; F12 one writer for match-here; F16's two REACH lines |
| 2bae860e0 | 4: F5, F6, F7, F8, F14, M1, M2 |
| 9cbc6f62a | 5: F3's mark, F10, F11, F13, F17 |
| 6ab43a935, and the last one | `by_vm` repaired, four stale comments (M2); report, evidence |

**Movers without the flag: none**, after each of the two source commits: `scripts/emit_sweep.py` against a86c1daa7's `src/`, 9,549 patterns, 11 streams, 0 movers, 0 asymmetric.
## Findings
- **F1 done.** Rule: from a state on, as long as every byte does the same (one step, one list of writes, the match's end read alike, no loop) the bytes are taken together: `if (match_end - at < N) goto ..; at += N;`. The run ends behind a step that writes, so a walk that enters it half way writes nothing twice. gcc below.
- **F2 done, but not for every pattern.** The walk's text is measured while it is written; alone over the limit, the pattern is refused in the FIRST attempt: `((a)|ab){0,2047}c` 2,292 M instructions, reason `the code that finds them is over a limit (500000 bytes, --max-emit-code-bytes)`. NOT at once: a walk just UNDER the limit with an artifact over it. r418's own 56 groups `(a*)(b*)..` (522,606 bytes) is such a one and still tries every rung, 6,210 M (10,131 M in r418); `^(.+)\W..` with 20 fields 2,847 M. A rung can drop hundreds of KB there, so refusing would refuse patterns that fit. Their message now adds `, or pass --no-captures`.
- **F5 to F8 done**; the table below. **F9 done**: `(4096 states)`, which no option raises, and `(48000000 state-set elements, --max-subset-elems)`. **F12 done.** **F14 done**: FULL=1 passes `--vm`. **F16 done**: S5916 and S5919 name their exact line.
- **F3, F13 done** in the design (the mark is passed; T2 built; counts have pointers). **F17 done**: `(?m)^` in match_api.md 9.5p3 and K74; witness bytes `0a c3` from 1: pcrec (1,1), libpcre2 nothing (`k74.py`).
- **F10, F11 done.** Runs in `spec_runs.sh` / `spec_runs.txt`, by the sentence each stands for: cli.md 1.13p1, p1a, p1b; tuning.md 2.11p3; pattern_language.md 2.4p1, 7.13p3a; limits.md 3.3.3p2b (listing of `(?:a(x)|b(x))c`: 5 states), 8.4p1g; facts_listing.md 4.1.2p5b; match_api.md's `search-filter` row and 5p3a (r418's count of calls, not re-run).
## gcc on a kind of run (`growth.py`; million instructions at n, 2n, 4n)
| kind | rule | before | after | KB of the walk at 4n |
|---|---|---|---|---|
| literal between two loops |  | 2,204 / 5,213 / 15,464 | 815 / 993 / 1,344 | 96.2 to 0.7 |
| n any bytes |  | 970 / 1,804 / 4,061 | 791 / 1,368 / 2,892 | 21.7 to 0.7 |
| two-byte characters |  | 2,219 / 4,596 / 12,710 | 1,052 / 1,121 / 1,259 | 85.4 to 0.7 |
| literal in a loop, a group at its start |  | 3,523 / 11,266 / 40,436 | 450 / 548 / 744 | 96.4 to 0.8 |
| a group in the middle, set on one branch |  | 3,076 / 9,166 / 31,818 | 641 / 795 / 1,101 | 96.7 to 1.0 |
| literal entered half way |  | 2,397 / 6,470 / 20,984 | 607 / 751 / 1,034 | 96.3 to 0.8 |
| a literal of n groups between loops |  | 991 / 1,994 / 5,196 | 873 / 1,640 / 4,062 | 17.6 to 7.3 |
| n loops with a literal of 9 between | stops at each loop | 831 / 1,276 / 2,339 | 707 / 979 / 1,610 | 27.5 to 9.4 |
| a class of the same bytes as the loop | stops at the loop | 459 / 460 / 464 | 459 / 460 / 464 | 0.4 to 0.4 |
| the match may end after each byte | left: readings differ | 622 / 771 / 1,090 | 622 / 771 / 1,090 | 21.3 to 21.3 |
| every second byte has a choice | left: joins | 659 / 846 / 1,232 | 663 / 853 / 1,235 | 21.9 to 21.3 |
| (a\|b)*a(?:a\|b){n}, r418 F3 | left: choices | 6,335 / 20,227 / 72,778 | 6,336 / 20,227 / 72,777 | 214.6 to 214.6 |
**The 28**: 7 change (log-class, ls-long, syslog, nginx-error, py-trace, iso8601-moment, userpass), none worse: instructions a match 0.974 to 0.998 of before, bytes 0.986 to 0.999, gcc 0.963 to 0.990 (`28before.txt`, `28after.txt`).
## Mistakes: the delivered suite, and now (`then.log`, `now.log`)
| row | mistake | delivered | now |
|---|---|---|---|
| S5921 S5922 S5923 | F5: last newline at the end; the retry's text length; starts that differ in writes | green | wrong groups |
| S5924 | F5: match-here inside a character | green | -1 for -7 |
| S5925 S5927 S5929 | F7: last byte for the newline; its step by writes only; a register the retry reads | red by a shape; green; green | wrong groups; trap; wrong groups |
| S5926 S5928 | the reading and the register at the end of the text (green in r418's run) | red | trap; wrong groups |
| S5930 S5931 | F7: no early end; a register for every set | green; red by a counter | text; ceiling (285 registers, 560 copies a 1,000 matches; today 271, 522) |
| S5932 S5933 S5934 | F8: `--emit-ir`; never matches; a part | green | the pinned message or reason |
| S5938 S5939 S5940 | F6: no whole text; a silent VM; a spent budget counted | green; no such code | the judge's own check |
| S5941 S5942 S5943 | F1: a run past a write; past another reading; no run | no such code | wrong groups; wrong groups; text |
| S5935 S5936 S5937 | F2, F9: every rung tried; no `--no-captures`; limit unnamed | no such code | pinned message |

M1: S5904 and S5913 now declare each register with a value, so they build under -Werror; both red by wrong groups. (S5924 and S5934 were planted in the delivered code by hand, its text being another.)
**Found on the way: 12 named patterns had a group that no subject of moving_check.py set** (`x(a+)(b+)(c)`, `^(.+)\W(.+)\W(.+)\W(.+)$`, ..), so their green said little; the listing's check did reach them. They are asked about 500 subjects more each now, and a named group that no subject sets is red (three that no match can set are listed). All right.
## Censuses
**M2, tests that count on a moving group being refused**: `run_vm_identity.sh` (D44.6) was stale and red; its witness is `(?:(?<=fo)(a+)|(a+))`, refused still. Stale in words only, corrected: comments in `run_trie_identity.sh`, `run_resource_tests.sh`, `run_assertions_tests.sh` (each passes `--no-captures`, so the check holds) and `tests/revend/CLAUDE.md` (under `--engine=dfa` 1,255 cells agree, 37 are refused for `\K` or a lookbehind). Still true: `tests/bool_ops/refusals.tsv` rows 81 to 86 and S5443 (`&`), `run_axes.sh`'s refusal texts, `run_kreset_diff.sh` (`\K`), `registry_check.c` and `run_recursion_diff.sh` (constructs), `prefilter_d27` and `run_core_tests.sh` (lookarounds).
**F2, other parts no rung can shrink, all rungs tried** (by reading `fit_rungs[]` and a probe each; no code): the DFA's writer of fixed groups (`(a)` 4,000 times: 6,259 M); the VM's program where no repeat can be unrolled less (`(a)?` 4,000 times: 2,642 M; 1,296 groups with backreferences: 2,683 M; 4,000 callouts: 3,309 M); a DFA's own table without groups under `--engine=dfa` (`x[ab]*a[ab]{12}c`, 300 M). The pattern's own text in the C file is refused at once already (`compile.c`).
## The whole run (FULL=1, the forced VM beside libpcre2)
| | patterns | matches | wrong | not judged |
|---|---|---|---|---|
| the listing replayed | 38,604 (9,087 without a walk, by reason) | 219,714,075 | 0 | 16,925 texts libpcre2 gave up on |
| the compiled artifacts, five ways of asking | 6,667 | 19,012,860 | 0 | 2 patterns (anchored: no judge finished) |

The forced VM was the second witness for 6,666 patterns and the only one for 7 of them; 517 generated or corpus patterns are refused for their groups. The FIRST run ended red six times (corpus, anchored, utf8): the whole-text column compared where one of the two artifacts is over a limit and has none, a mistake of the new `by_vm`; repaired (6ab43a935), its own check extended, those three populations run again whole. No wrong group in either run (`full1.txt`, `full2.txt`).
## Owed runs (cloud, on the tip)
Dispatched as the last act on the commit before this report's last one: kinds test, recidentity, asan, ubsan, axes, name `tagt2fix`; mechrows twice (a run takes 30 rows): `tagt2fix-a` S5904 to S5920, `tagt2fix-b` S5921 to S5943. `git ls-remote origin`:
```
ec1b7d2067f2fb7c316a62625e8c442a9ff4e54f refs/heads/cloud/main/asan/tagt2fix
ec1b7d2067f2fb7c316a62625e8c442a9ff4e54f refs/heads/cloud/main/axes/tagt2fix
ec1b7d2067f2fb7c316a62625e8c442a9ff4e54f refs/heads/cloud/main/mechrows/tagt2fix-a.rows...
ec1b7d2067f2fb7c316a62625e8c442a9ff4e54f refs/heads/cloud/main/mechrows/tagt2fix-b.rows...
ec1b7d2067f2fb7c316a62625e8c442a9ff4e54f refs/heads/cloud/main/recidentity/tagt2fix
ec1b7d2067f2fb7c316a62625e8c442a9ff4e54f refs/heads/cloud/main/test/tagt2fix
ec1b7d2067f2fb7c316a62625e8c442a9ff4e54f refs/heads/cloud/main/ubsan/tagt2fix
```
**M3**: `--engine=dfa` over the whole corpus rides in the axes run's shard 1 of 24 (unit `--engine`, `tests/ci/cloud_axes_shards.tsv`).
Green here (`sections.txt`): strict; core, vm, registry, codegen, anchored-match (it holds the `tests/captures/` scripts: there is no target test-captures), rxtsource, memfn-manifest, memfn-arch, cloud-population; also `m6read_check_sab_anchors.py`, `check_sab_reach_arms.py`.
STATE AT HANDOFF: every item of the brief done, F2 for a walk that is over the limit by itself only. No ruling was given (the rulings file is empty). Nothing changed without the flag. No timing was taken. Borrowed trees returned. Not touched: plan, decisions, journal, owner's page, the filed review.
OWED: none

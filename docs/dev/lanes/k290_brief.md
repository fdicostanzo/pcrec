LANE k290 (sonnet): a \G search from beyond the end reads past the buffer

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec; scratch only under $PCREC_TMPDIR/scratch/k290/. Worktree: /home/pcrec/projects/pcrec/worktrees/k290
(branch lane/k290, from lane/land3, which lands on main tonight: the kit's U3, abi 122).

TASK: fix K290. docs/spec/match_api.md 3.1 par. 6: `startpos > n` returns 0. The attempt walker (`emit_attempt`, src/gen/emit_dfa.c) breaks it on
the candidate row whose bound is `start_max = search_from` (every branch needs `\G`): no test against `subject_length` stands before the one attempt.
REPRODUCED on main by docs/dev/lanes/k290_repro.py (`python3 -I k290_repro.py build/pcrec FRESH_DIR`; 25 patterns, 6 settings, n 0 and 5, starts
n+1..n+3, AddressSanitizer on an exact-size buffer): 27 of 150 wrong. `\G`, `\Ga*`, `(?:\G|^)a*`, `\G(a)*` with --no-captures return an empty match
beyond the end; `\G(?!b)` and `(?<=b)\G` READ PAST THE BUFFER. `--engine=vm` and every other row answer right. TIER: sonnet.
DO:
1. SIBLING CENSUS first: every place that starts a walk from a caller's position (search, _in, match-here, findall's retry, count, the hybrid's
   prefilter, compounds, the group step, test drivers excluded): which test holds `start <= n`, file:line. Say what the OTHER rows use and use
   the same mechanism, not a new one. Extend the repro: a start of SIZE_MAX too (`start++` wraps; `start <= start_max` must not loop), the `_in`
   form, find-all from beyond the end, match-here, patterns of tests/mixed with \G, `A&B` under \G (`--features all,bool-ops`).
2. The fix, at the class: one test on that row, no other text moves. Show the movers with scripts/emit_sweep.py: only artifacts whose bound is `search_from`.
3. The text moves, so abi 123 (122 on this base), every reader by grep (root CLAUDE.md row), identity pins as the house rule says.
4. TESTS: what .rxt can say about a start beyond the end, in the corpus; the rest in the suite that owns "beyond the end" (grep S1321, S439, startbnd,
   match_here_drv) under ASan or a guard page. WHY did none of them see it: name the population each one holds and add \G to it.
5. Sabotage rows from S6120-S6124: the test removed; the test off by one (`<`), which loses the match at n.
6. docs/dev/known_issues.md K290, FIXED, in the D203 shape (class, rule broken, sibling count with its grep). C edits: docs/dev/guide/README.md + coding.md first.
RULINGS ALREADY MADE: D203 (bugs at the class); D216 (never rm on a variable, glob or $(...)); D207 (abi: a byte move of the scaffolding is an event).
RULINGS FILE: docs/dev/lanes/k290_rulings.md here (gitignored: `ls`); read it NOW: the box is quiet until it says LIFTED. Re-read before every run.
IDS YOU MAY USE: K290, abi 123, S6120-S6124; nothing else. Lane walkerc rewrites the same walker and carries the same test in its own text: do not read or wait for it.
ARCHITECTURE NOTE: none: a fix. BUILD GO: a bug fix, standing (D203).
STOP RULE: a wrong answer outside this class, or a second unguarded row, is reported before more is built.
PREMISE TEST: the repro gives 27 BAD on the base once the box is free.
POPULATION: as in DO 1; count per kind, 0 named with its reason.
OWED RUNS: local: codegen, the touched suites, strict (at most -j6). Cloud from the final commit, owner k290, explicit sha: test, recidentity, asan,
mechrows (your rows). Prove each by its `git ls-remote` line; do not wait for verdicts.
DELIVER: docs/dev/lanes/k290_deliver.txt (written): docs/dev/lanes/k290_report.md; sections Summary; Cause; Sibling sites; Fix; Movers; Tests and planted
bugs; For the landing; STATE AT HANDOFF; commit yes; owed none. End only on `scripts/lanecheck` printing `lanecheck: DONE rc=0`.
REPLY: under 1.5k chars, a SendMessage to the manager, complete on its own, then END.

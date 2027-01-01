LANE k290fix (sonnet): the range test goes to the front of both default search bodies (review r452)

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec; scratch only under $PCREC_TMPDIR/scratch/k290fix/. Worktree: /home/pcrec/projects/pcrec/worktrees/k290,
branch lane/k290 at 345d07208 (the earlier lane has ended; its report is docs/dev/lanes/k290_report.md). Base main b7e963b89.

TASK: the findings of r452, /var/tmp/pcrec-pcrec/scratch/crit-gstart-range/review.md (read it whole; kit and trial patch in review/ beside it).
RULED by main: F1, F2, F3, F4, F5 and F7 on this branch; F6 is a PLAN row ([ENTRY-STEP], BOONIES shape, trigger as the review writes it); F8, F9 noted.
DO:
1. F1: `dfa_dir_forward.range_guard` at the front of `emit_unanchored` and `attempt_entry`, in the caller-facing branch, before the clamp, the width test
   and the pre-check (review/front.diff is the trial). It REPLACES the gstart branch in `emit_attempt`. On the scan body MOVE the line: no artifact holds it twice
   in one body, and the hybrid's prefilter, whose caller has tested, keeps today's text. Count both facts over the corpus.
2. Movers with scripts/emit_sweep.py against a base with abi 123 patched in: every mover differs only by that line, added or moved; counts per kind; VM artifacts 0.
   Anything else that moves: STOP and report.
3. F2: the comments say what is true now, emit_dfa.c near line 1079 included. F5: the changelog sentence. F7: one clause in match_api.md 3.1.1.
4. F3: .rxt rows with a start of 18446744073709551615 for `(?m)^foobar`, `foo\d+`, `\w+foo\w*`, `\Gfoo|bar`, `ab|a\Gb`, `A&B` with a necessary text, one utf8
   block; rows at n and n+1 beside them. Show they are RED on 345d07208. F4: add `(?<!b)\G`, correct the comment on `\G(a)*`.
5. Sabotage: S6122 puts the test back after the pre-check; S6120 and S6121 re-anchored. All DETECTED, each for the reason its header gives.
6. K290's ledger entry and the lane report say the wider class (the first READER of the position, not the loop). Population pins and the shard file regenerated.
7. File the review: docs/dev/reviews/2027-01-01-r452-gstart-range.md, a sibling directory with the critic texts and process.md, the disposition of every finding,
   and one INDEX.md line. The plan row for F6. `make -s test-plan-lint` and `make -s test-spec-history` green.
RULINGS ALREADY MADE: D203, D207, D216 (never rm on a variable, glob or $(...)). RULINGS FILE: docs/dev/lanes/k290_rulings.md; re-read before every run.
IDS YOU MAY USE: K290, abi 123 (no second bump), S6122-S6124, r452. ARCHITECTURE NOTE: none. BUILD GO: standing (D203). Lane walkerc is not yours to read.
STOP RULE: a third unguarded site, or an answer moved at a start of 0 to n.
PREMISE TEST: `(?m)^foobar` on "foobar" from SIZE_MAX returns 1 on 345d07208.
POPULATION: the corpus; tests/mixed (`A&B`); patterns with a necessary text, with and without `\G`; utf8; no-captures; captures split; count per kind.
OWED RUNS: local, at most -j6: codegen, rxtsource, strict, startpos.rxt, your sabotage rows, the beyond.py kit over its corpus sample. Cloud from the final
commit, owner k290, explicit sha: test, recidentity, asan, mechrows (S6120, S6121, S6122, S693). Prove each by its `git ls-remote` line; do not wait.
DELIVER: docs/dev/lanes/k290fix_deliver.txt (written): docs/dev/lanes/k290fix_report.md; commit yes; owed none. End only on `lanecheck: DONE rc=0`.
REPLY: under 1.5k chars, a SendMessage to the manager, complete on its own, then END.

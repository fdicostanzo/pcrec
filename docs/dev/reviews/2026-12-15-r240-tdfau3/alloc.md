# alloc critic findings (tdfau3, r240)

## Findings

### Accounting (the answer to the question; not a finding)
W6 `^abc|x+$`, byte, default options, same injector header both sides. Method: a non-forking driver
(alloc/d.c, the four `pcrec_inject_*_at` defined as pass-through counters) linked against each side's
injected libpcrec.a, run under gdb with a backtrace on every injector call; plus a W6-only copy of
alloc_check.c (alloc/w6.c: `--sites` printing EVERY trial, not only non-passing ones), linked the same way.
- BASE: K = 1166, absorbed 1100 single / 0 sustained -> BASE's real count EQUALS its old pin 1100 (no slack).
- SUBJECT: K = 1260, absorbed 1160 single / 0 sustained -> equals the new pin 1160 (no slack).
- Delta +94 = +60 absorbed + 34 diagnosed. The ordered site sequences differ ONLY by 94 insertions
  (diff seq_base.txt seq_subject.txt: 94 `>` lines, 0 `<`), all at arena.c:119 (rec_take's calloc of a
  scope record) and arena.c:197 (pcrec_scope_malloc's block). Every one of the 94 has `pcrec_group_offsets`
  on its stack; 0 new points anywhere else (non-group_offsets call stacks: identical multisets).
- Split: 47 under E1 (pf_ask -> pf_derive -> pcrec_group_offsets) and 47 under E2 (pcrec_facts_seal_e2 ->
  pf_check_e1 -> pcrec_group_offsets). Outer compile (compile_driver depth 2): 17 + 17 = 34, ALL DIAGNOSED
  (rc -1) — insertion block N=3..36. The two part compiles (depth 3, via pcrec_compile_driver): 15 per part
  per derivation, 30 + 30 = 60, ALL ABSORBED by the compound fallback — blocks N=79..104 and N=1157..1190.
  Per derivation: 1 scope-open record, 4 scope_callocs (memo, occ, read, deliv) x 2 heap calls, and
  2 scope_mallocs (el, eoff) x 2 heap calls per A_CAT spine visited.
- So the +60 is exactly "group_offsets E1 seal + E2 re-derivation inside each of the two part compiles",
  as the pin comment says; nothing else hides behind it. Sustained stays 0 of 1260, no stranded heap,
  no new signal (subject.log + the W6-only rerun).

ALLOC-1 — CONFIRMED — severity: speed (compile-time heap traffic) / maintenance — effort: small — blast:
every compile (E1 and E2 run on every compile; the W4 ladder re-runs both per attempt) — src/facts/groups.c:289-308 (`go_cat`).
The OTHER rows moved without a re-pin or a record. All are D110 floors (`min_total`) with absorbed pinned 0,
and absorbed stayed 0 on every row, so no hidden ABSORPTION; but the populations moved, and one moved a lot:
W1 `[a-z]+` 2605 -> 2623 (+18), W2 `[a-z]{2,10}` VM 31 -> 49 (+18, +58%), W3 `\p{L}` utf8 2729 -> 4063
(+1334, +49%), W4 ladder 457 -> 639 (+182: 7 attempts x (E1 + E2) x 13), W5's in-loop call index 397 -> 415
(+18, pre-loop), W7/W3 trials 528 -> 529. Attribution (gdb, every call): W3's +1334 = 18 for the two
derivations' setup plus 1316 from `go_cat` in the E2 re-derivation alone (329 A_CAT spines on the LOWERED
utf8 `\p{L}` tree x 2 scope_mallocs x 2 heap calls each). Repro: `U=1 alloc/d2_base '\p{L}'` -> n=2729,
`U=1 alloc/d2_subject '\p{L}'` -> n=4063 (driver counts malloc/calloc/realloc/strdup in one pcrec_compile).
The fact is "dark" (no consumer yet) and the claimed cost is O(nodes) (groups.c:34), which holds, but each
sequence spine costs two HEAP blocks plus two scope records (4 malloc-family calls), so a dark fact nearly
halves again the allocator traffic of a utf8 property compile. Not a correctness defect; within the floors
by ruling (D110). Fix shape: the spine scratch needs no heap — either bump-allocate it from the scope's
arena (`pcrec_scope_arena`) or drop the arrays (the suffix sum `eo_i` is the spine total minus the prefix
through i when every width is known, and `go_var` after the last variable element; one counting pass gives
both). Siblings: 17 other `pcrec_scope_malloc` users under src/ (grep), not audited here. Also worth one
line in the pin comment or the journal that W1-W5 moved (the subject's comment records only W6).

ALLOC-2 — CONFIRMED — severity: doc — effort: trivial — tests/core/alloc_check.c:1465-1471 (the new pin comment).
The comment says the walk allocates "one element array per sequence spine": it is TWO (`el` and `eoff`,
groups.c:294-295), each a scope record + a block. It also states only the absorbed half: the same change adds
34 DIAGNOSED outer-compile points (K 1166 -> 1260), which the previous re-pin comments on this row state
(e.g. "+1 hold record (an outer-point failure, diagnosed)"). Observed vs expected: the comment should read
"+94 points: 60 absorbed (two part compiles x E1+E2 x 15), 34 diagnosed (outer E1+E2 x 17)".

## PROBED-AND-HELD

- Pin slack: BASE real 1100 vs old pin 1100; SUBJECT real 1160 vs new pin 1160 — both exact (2 full W6 sweeps,
  1166 + 1260 single-shot trials, via the W6-only rerun; agrees with alloc_logs/{base,subject}.log).
- No new non-group_offsets point in W6 (every call stack compared as a multiset, 1166 vs 1260 calls).
- (b) every one of the 60 newly absorbed points is a forced NULL inside the part compile's own group_offsets
  scope (rec_take/scope_malloc -> arena_nomem -> pcrec_ctx_nomem on the PART's channel); none is an
  internal-error refusal (go_group/go_deliver/go_cp_bytes `pcrec_ctx_fail`) — those are not allocation points
  and the injector cannot reach them. All 34 outer points are diagnosed (rc -1, non-empty message).
- Half-built fact: the record `out` is the walk's only arena allocation and is taken AFTER go_visit, filled
  fully before return; a nomem mid-walk longjmps out with nothing published, the scope's records unwound
  (no LIVE block on any of the 2520 W6 trials across both sides; sustained 0 stranded per subject.log).
- An internal-error refusal swallowed by the compound fallback inside a part: held — the outer compile
  derives E1/E2 on the whole tree BEFORE the parts (outer block N=3..36 precedes the part blocks), so a
  refusal the walk owes would fire at the outer, diagnosed. Only two encodings exist (byte, utf8), so
  go_cp_bytes' "no byte-width rule" arm is unreachable today.
- Absorbed counts on W1-W4, W7/W3: 0 single and 0 sustained on both sides (no hidden absorption).
- W5: still exactly 1 in-loop failure point with one `decline:force-failed` row; the shift 397 -> 415 is the
  18 pre-loop group_offsets points (9 E1 + 9 E2).
- Minimum witness: the W6 pattern itself (8 chars); per-row counts reproduced exactly by the counting driver
  for W1-W4 on both sides. Compiles used: ~12 driver runs + 2 gdb-traced W6 runs + 2 traced W3/W4 runs
  (cap 600).

## End
CRITIC COMPLETE

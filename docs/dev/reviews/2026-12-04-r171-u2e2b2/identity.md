# identity findings — round u2e2b2 (r171)

## Findings

- started 2026-12-04: identity lens (default identity, sweep rule, cost).

### IDENTITY-1 (CONFIRMED; maintenance; effort trivial; blast radius: the identity gate's dumps stream, any future change declaring TWO KEY@ORDER new rows of one key) — scripts/emit_sweep.py:1665 (`for g in sorted(...)`), mirrored pre-existing at :1631/:1638 (gone)
The new renumbering applies each declared KEY@ORDER insertion's "down by one" in ASCENDING order of ORDER, with each pass reading the
already-decremented values. For two insertions of one key the later pass under-counts: a CORRECT change reads red (a false red; it never
hides a mover in my probes, see below). The function's own docstring/comment does not restrict it to one row per key.
Repro (python3 -I, importing scripts/emit_sweep.py from the review tree; script $R/identity/two_test.py):
REF `seed 1 seeded / seed 2 constant`, HEAD `seed 1 p1 / seed 2 p2 / seed 3 seeded / seed 4 constant`, new={seed@1, seed@2}
-> ["undeclared row moved: 'seed\t1\tseeded'"] (expected: no problems). Same with new={seed@1, seed@3} (HEAD p1,seeded,p3,constant).
The gone rule it mirrors has the same defect (gone={seed@1,seed@2} on the reverse pair -> red), pre-existing since r165 R-4.
Fix shape: iterate the renumbering in DESCENDING ORDER (`sorted(..., key=lambda g: int(order), reverse=True)`) in both rules, or compute
each row's decrement as the count of declared orders below its HEAD value in one pass; plus one two-row case in the function's self-test
if it has one. Today's single-row use (`--list-axes:seed@1`) is judged correctly (real base/subject dumps: PASS).

### IDENTITY-2 (CONFIRMED; doc (design cost line), dark: lever-only; effort small; blast radius: the (a) PRIME Cost paragraph and anyone sizing U3's default flip from it) — docs/design/checkers.md "(a) PRIME" **Cost** (~line 886 at SUBJECT)
The Cost line prices the k=3 n=16 family at "about 104 KB" (binary cells x width) and says the bytes are charged "to the emitted-size
caps". The caps (PCREC_MAX_EMIT_BYTES 1,000,000, comment-excluded SOURCE bytes) charge the emitted C TEXT, which is ~3.4x the binary
figure. Measured, `(?<=[^a]{16})a|(?<=[^b]{16})b|(?<=[^c]{16})c|d --features all --engine=dfa` under the levers: basepe 254,278 B ->
subjectpe 603,448 B (+349 KB of source: rx_prime_fwd_next[18020] 107,113 B, rx_forward_primed_seed_state[22525] 157,903 B,
rx_anchored_primed_seed_state[22525] 82,754 B, class map 889 B; 4,505 rows, matching the design's row count). Consequence the design does
not state: the family hits the cap far earlier than 104 KB suggests — n=20 subjectpe already fires the size ladder (drops the anchored
machine AND the premultiplied table; basepe keeps both at 479 KB), and n=24 REFUSES on subjectpe ("pattern too large: 1452052 bytes ...
limit 1000000") where basepe succeeds (573,125 B). That is the charge working as designed (same message shape as any cap refusal), so not
an answer defect; the finding is that the paragraph's number is in the wrong unit for the cap it cites. Also a UTF-8 amplification
worth a line: `(?<=a\w)é -e utf8 --engine=dfa` basepe 294,764 B -> subjectpe 805,474 B (2.7x; 352 priming rows x 97 classes, two
34,144-cell columns + a 34,144-cell next table) for a two-character lookbehind.
Fix shape: restate the Cost in emitted source bytes (or both units), and add the n where the family first trips the ladder/refusal.

## PROBED-AND-HELD

- (a) DEFAULT SWEEPS (coordinator, $R/sweeps, DONE): unique_c 6,120 SAME + 434 ERR-BOTH (identical diagnostics), look_c 1,593 SAME + 57
  ERR-BOTH, look_facts 1,593 SAME + 57 ERR-BOTH. ZERO DIFF / ERR-A / ERR-B on any default sweep: nothing to classify. (sweep.sh compares
  rx.c and failing stderr only; rx.h + success stderr covered by my own probes below.)
- (a) OWN DEFAULT PROBES, rx.c + rx.h + stderr + rc compared (scratch pairx.sh), 518 pairs, all SAME: 42 seeded/boundary/lookaround
  patterns x 9 flag sets (default, -e utf8, --engine=dfa, -fno-premul-table, -fno-landmark-walk, -fno-req-handoff, -fno-start-set,
  -fno-rev-end-onewalk, -fno-start-pinned) = 378; 15 UTF-8/UCP/island patterns x 4 (-e utf8 alone, +--engine=dfa,
  +-fno-premul-table, +-fno-alt-island) = 60 (6 island artifacts with 13-23 pooled isl tables: identical, tables in the same place);
  10 landmark/lmverify patterns x 4 = 40 (forms reached: landmark-walk with rx_lmverify/reverse/anchored/forward seed tables,
  unanchored reverse-only and forward+anchored seeded, attempt). seed_init_line is byte-for-byte the old printf by construction
  (table "P_M_seed_state", row ""), and `emit_table != NULL` iff old `table == true` (seeded yes, constant NULL).
  --emit-facts on 57 patterns x {byte, utf8} = 114/114 identical.
- (a) THE POOL: by grep the only pcrec_tbl_ref askers are isl_pool (isl_tables, reached from isl_helpers / emit_island / the island
  retry, all AFTER prime_pool_emit) and the new prime_pool_names; on a default artifact the pool is empty at prime_pool_emit, so its
  pcrec_tbl_emit writes nothing and moves tbl_out 0->0; island artifacts still emit their tables in isl_helpers (identical bytes above).
  Each fit-ladder attempt callocs a fresh Job (compile.c ~2523), so a size-cap retry starts an empty pool (no stale tbl_out, no
  undefined-table artifact). Under the levers no UCP island artifact carries a primed machine (product + Unicode \b refuses; 5 UTF-8
  lever probes took the byte path), so the island/prime pool interaction is not reachable today.
- (a) DUMPS: --list-syntax/-definitions/-verbs/-families/-limits/-schema/-cpu-targets byte-identical; --list-axes differs only by the
  declared seed rows (primed 1 new, seeded 1->2, constant 2->3).
- (a) LEVER ARM look_lever_c: 233 DIFF / 1,360 SAME / 57 ERR-BOTH, ZERO ERR-B. Every changed line of all 233 diffs is prime-shaped
  (rx_prime_fwd/rev_class+next pool tables, *_primed_seed_state columns, the *_prime_row window walk, the column read); 29 carry the
  reverse walk. No other text moved.
- (b) SWEEP RULE, crafted dumps through dumps_declared_delta (scratch sweeprule_test.py / two_test.py / syn_test.py), 16 cases: real
  base/subject --list-axes with seed@1 PASS; caught (red, as wanted): new row + undeclared reorder of later rows, later row's text
  changed, another key renumbered, declared at the wrong ORDER (@2, @3), insertion without shifting the later rows (dup order),
  a far non-contiguous same-key row not shifted; correctly PASS: gone+new replace on one key, declared-changed row beside a new row,
  non-contiguous shifted row, a new row on a non-ORDER surface. The only defect is IDENTITY-1 (false red, never a hidden mover).
  On --list-syntax a KEY@SECOND-FIELD name is not unique (group 1 = (?1), (?1x)...), so the scheme cannot name such a row at all
  (refused loudly, pre-existing naming limit, not the subject's).
- (c) DEFAULT COST, taskset -c 7 perf stat instructions:u -r 5, base vs subject: a{1,4200} 146,543,026 vs 146,545,078 (1.0000);
  (?<=ab)c\s*$ 26,306,859 vs 26,306,387; (?:[a-z]{2,8}\d){12}x\b 197,909,680 vs 197,908,218; 2,000-word alternation
  10,246,994,598 vs 10,246,994,010. All within 0.01%.
- (c) LEVER COST (basepe vs subjectpe, --engine=dfa, -r 3). Bounds from the code: seed_table_primed loops rows x ncls_M
  (src/gen/emit_dfa.c:6826), one pcrec_dfa_seed_of per cell; prime_pool_names copies 256 + asks two tables of 256 and
  nrows x pcls ints (emit_dfa.c:6770-6780), each ask a linear pool scan with one memcmp per same-size entry (tblpool.c:46); called
  once per primed machine in prime_pool_emit plus once per primed emit_init. k=3 family n=4/8/16: priming rows 95/621/4,505;
  subject instructions 16.4M / 61.9M / 548.2M (x3.77, x8.86 per doubling; base 13.3M/44.1M/417.8M, x3.31, x9.47; subject/base
  1.23/1.40/1.31); bytes 27,665 / 91,304 / 603,448 (x3.30, x6.61; base 20,054/46,146/254,278); n=32 both refuse at the 32,000-state
  cap with the same rc/message; n=20 subject fires the size ladder (drop anchored + drop premul), n=24 subject refuses at
  PCREC_MAX_EMIT_BYTES while base passes (IDENTITY-2). (?<=a{n})c and (?<=[ab]{n})c at n=16/32/64/128: rows n+2 (next 34/66/130/258),
  delta bytes +2.2K/+2.8K/+4.0K/+6.4K, delta instructions +0.8M/+1.1M/+1.6M/+2.6M: linear per doubling. Every cell is charged: rows at
  the build (state caps), bytes at the emitted-size ladder/cap (observed firing).
- Runs used: ~1,300 cheap CLI compiles/oracle-free pairs, ~60 perf-stat measurements (each -r 3/5), 0 harness/product_check runs.
  Witness lengths n/a (no answer probes in this lens; identity and cost only).

## End

CRITIC COMPLETE

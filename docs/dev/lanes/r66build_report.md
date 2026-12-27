# r66build report — R-66: a repeated prefilter memchr looks at its own byte first

## Summary
Branch lane/memfn-r66, cut from origin/main 6a337a2e9. Owner ruling D243 ("caret-slow-texts: yes").

What changed:
- `pf_memchr_use` (memfn/src/pffind.c) now writes `const void *q = S[lo] == B ? S + lo : memchr(S + lo, B, n - lo);`. The back row (AT_N range, where lo == n can happen) adds a `lo < n && ` guard in front.
- One general rule, with no special case by pattern or route: **every** use of a prefilter memchr row is reachable again. The reason is the emitter's structure (Census below). So the test goes on every use, and no use is left out as a "first call".
- The deny is the kit row `--memfn=no-pf-own-byte` (memfn/src/options.def; a test lever, not a public flag). Under it, every artifact is byte-identical to BASE at all four levels.
- Program text only: a (B) re-pin at abi 121 (D207, no abi step). No stamp moves, except one engine-why byte count that is derived from the text (Movers).

Numbers:
- My census at BASE finds 1005 byte / 1098 utf8 pf memchr sites on c-default, all inside a loop, and 0 on c-vm.
- Movers (BASE vs TIP, identical at none/x86-64/x86-64-v3/armv8-a):

  | stream | patterns | sites | with `^` | without `^` |
  |---|---|---|---|---|
  | byte c-default | 979 | 1005 | 59 | 920 |
  | utf8 c-default | 1099 | 1098 | 64 | 1035 |
  | composition | 18 files | 19 | 0 | 18 |
  | c-vm | 0 | 0 | 0 | 0 |

- Every changed line is a pf_memchr_use line with exactly the new text, plus the one derived engine-why line. Nothing else moved.
- The cross-check with caretwhy agrees. caretua4's report is not on origin/main, so there was nothing from it to compare.
- The sabotage rows S5800-S5802 were each run once: all three DETECTED.

## Census
**How it was found.** By the emitter's structure first, then checked against real artifacts.

From the code:
- `pf_memchr_use` renders three rows: pf_memchr, pf_memchr_bounded and pf_memchr_back.
- It is reached only through the window family's E-stmt renderer rows (memfn/src/window_ren.c: RB_ST_MEMCHR, RB_ST_MEMCHR_B, RB_ST_BACK).
- The E-stmt stream is RS_CALLER: "the caller's NEXT loop restarts at c + 1". So the statement always sits in a loop its caller owns.

The callers, and the loop each one owns:

| site (pcrec caller) | loop around the statement | row |
|---|---|---|
| PF via pf_emit_skip (DFA_SCAN / DFA_HAT / HYB_PF kinds) | the DFA scan's `for (;;)` | pf_memchr, pf_memchr_bounded |
| LMHIT, emit_landmark_walk | the landmark walk's `for (;;)` | pf_memchr |
| MLINE, pcrec_emit_find in emit_attempt | the attempt loop `for (start = ...; start <= start_max; start++)` | pf_memchr_back |
| VM hat, pf_vm_emit_first_class | entry seek once + retry in the loop | never a memchr: finder row D1 excludes SF_SEEK_ROLE, so row D1w (the walk) serves it |
| COVER (REPORT) | — | rendered by E-find, never by pf_memchr_use |

The only use of a prefilter search outside a loop is the VM hat's entry seek, and that is never a memchr. So every pf_memchr_use use can be reached again, and the rule needs no exception.

**Checked against artifacts.** `r66build_evidence/census.py` compiled every distinct corpus pattern (6879) with the BASE binary, found each `const void *q = memchr(...)` line, and walked back to its enclosing blocks.

| cell | pf sites (lo = scan_position / landmark_position / start) | outside a lexical loop |
|---|---|---|
| byte c-default | 729 + 138 bounded / 90 / 48 = 1005 | 0 |
| utf8 c-default | 834 + 153 bounded / 63 / 48 = 1098 | 0 |
| byte c-vm, utf8 c-vm | 0 | — |

The census also counts memchr lines that are NOT pf_memchr_use. These did not move, and they are out of R-66's scope:
- `rx_reqrun__body`'s `ha`/`hb` twin searches (54/50/58/51 per cell);
- the `while (pos + k < n)` function bodies (205/26/298/39).

The TIP movers per lo variable equal these counts exactly (Movers).

**Sibling memchr sites deliberately left as they are** (D203: named, not fixed). They are not pf_memchr_use, and the brief scopes R-66 to it:
- window_find.c's B-memchr (E-find's loop head);
- ofsskip.c's fn-memchr bodies (the `pos` loops above);
- precheck.c's gate statement expressions (for example `gate_N_position`, searched again inside a loop);
- the required-run body's twin searches.

Grep count of the `memchr(` emitting sites under memfn/src outside pffind.c: window_find.c, ofsskip.c, precheck.c, plus the reqrun body's renderer.

**Cross-check with caretua4 (after my census).**
- docs/dev/lanes/caretwhy_report.md, cause B, names the landmark walk's `memchr(subject + landmark_position, 113, ...)` and the prefilter's memchr for `=`. Both are in my census: the LMHIT row, and PF in the DFA scan.
- Its "Is the repair general" section says the same shape occurs "with or without `^`", in "every candidate loop around a one-byte memchr". My census agrees for the pf rows: most movers have no caret.
- caretua4's later report is not on origin/main (`git ls-tree origin/main docs/dev/lanes/`). There is nothing further to compare.

Disagreements, each explained:
1. caretwhy's "every candidate loop around a one-byte memchr" is wider than R-66. It takes in the sibling sites above, and those are out of this brief's scope.
2. caretwhy's caret one-pass search sites (`(?:^|x)...` under the one-pass build) do not exist at this base. caretua4 lands that build later, and here those patterns emit no pf memchr at all. When it lands, its prefilter rows go through the same pf_memchr_use, so the rule covers them with no change.

No disagreement is unexplained.

## Movers
`r66build_evidence/ident.py`: BASE (a `git archive 6a337a2e9` export, built clean) against TIP.
- Streams: c-default, c-vm and composition, over every distinct corpus pattern and every .rxt/.rxtin file.
- Levels: none (default), x86-64-v3, x86-64 and armv8-a (`-fmemfn-simd=LEVEL`).
- Every changed line is classified.
- Log: `r66build_evidence/ident.log`; one row per moved site: `r66build_evidence/movers_none.tsv`.

| cell (each identical at all four levels) | patterns | moved | asymmetric | sites unbounded / bounded / back | site outside a loop |
|---|---|---|---|---|---|
| byte c-default | 6879 | 979 | 0 | 819 / 138 / 48 | 0 |
| utf8 c-default | 6879 | 1099 | 0 | 897 / 153 / 48 | 0 |
| byte c-vm, utf8 c-vm | 6879 | 0 | 0 | — | — |
| composition | 523 files | 18 | 0 | 19 / 0 / 0 | 0 |

The innermost loop of each moved site (byte; utf8 is the same set of loops):

| row | loop | byte sites |
|---|---|---|
| pf_memchr, lo = scan_position | the DFA scan's `for (;;)` | 729 |
| pf_memchr_bounded, lo = scan_position | the DFA scan's `for (;;)` | 138 |
| pf_memchr, lo = landmark_position | the landmark walk's `for (;;)` | 90 |
| pf_memchr_back, lo = start | `for (start = search_from; ...; start++)` | 35 |
| pf_memchr_back, lo = start | `for (start = handoff_position; ...; start++)` | 13 |

**Classification.** Every changed line but one is a pf_memchr_use line, and its new text is exactly the old line with `S[lo] == B ? S + lo : ` (the back row: `lo < n && S[lo] == B ? S + lo : `) put after `const void *q = `.

The one exception is the over-cap pattern `[ab]*a[ab]{13}c?d?e?f?` (byte and utf8). It falls back to the VM because the DFA's text is over the 1,000,000-byte cap, and its `RX_ENGINE_WHY` stamp and `.engine_why` string quote that size:
- byte: 1071232 -> 1071289
- utf8: 1072469 -> 1072526

That is +57 bytes, exactly `subject[scan_position] == 97 ? subject + scan_position : `. It is a value derived from the new text, not a separate change, and the deny gives it back. No pattern changed engine or fit (asymmetric 0, and no other stamp moved). Because the size moves, a pattern sitting within a few dozen bytes of the cap could cross it in a later corpus; none does in this one.

## Movers without a caret
Movers with no `^` in the pattern: 920 byte, 1035 utf8, 18 composition files. They are listed one by one in `r66build_evidence/movers_none.tsv` (column caret = 0). By row (byte / utf8):

| row | no-caret sites (byte / utf8) | why its site repeats |
|---|---|---|
| pf_memchr in the DFA scan, lo = scan_position | 718 / 820 | The statement is the scan loop's skip (pf_emit_skip). After a candidate fails, or after a state with a self-loop, the `for (;;)` comes back to the same statement with a new scan_position. On a text that is all the sought byte, every call answers at distance 0. |
| pf_memchr_bounded in the DFA scan | 131 / 146 | the same loop; the bounded form (end_back 1) |
| pf_memchr in the landmark walk, lo = landmark_position | 87 / 59 | The walk's `for (;;)` re-seeks after every landmark that fails its test (caretwhy cause B's own example). |
| pf_memchr_back in the attempt loop, lo = start | 9 / 9 | Patterns whose start fact is one byte BEFORE the start: a one-byte lookbehind such as `(?<=a)(c\G)?+b` or `(?<=a)(?:c\A)*+b` (7), and a line start written by hand, `(?:\A\|(?<=\n)(?!\z))x` and its `ERROR$` sibling (2). The `for (start ...; start++)` loop runs the back search again for each start it tries. |
| composition (all DFA scan, unbounded) | 18 files, 19 sites | the scan loop, as in the first row |

The reason is the same for all of them: the statement is RS_CALLER, and its caller's loop owns it. None depends on a `^`. A `^` only makes the case common on caret-heavy texts: the start state equals the in-loop state, so the prefilter fires every byte.

## Deny
`--memfn=no-pf-own-byte` (memfn/src/options.def, `MF_OPT_DENY`, `MF_B_ANY`, `MF_L_SCALAR`). own_byte_test returns before writing anything when the deny is set.

TIP+deny against BASE, same instrument (`ident.py --tip-extra=--memfn=no-pf-own-byte`; log `r66build_evidence/ident.log`, the "== DENY" half):

| cells | movers |
|---|---|
| byte and utf8 × c-default and c-vm × none, x86-64-v3, x86-64, armv8-a (16 cells) | 0 in every cell |
| composition at the four levels | 0 |

Unexplained: 0. The deny gives back today's bytes exactly, including the over-cap engine-why number.

The one-binary DIFFER measure (`emit_sweep.py --ref-bin TIP --bin TIP --extra=--memfn=no-pf-own-byte`, byte and `-e utf8` bases):

| base | c-default differ | c-vm differ | stamp |
|---|---|---|---|
| byte | 979 | 0 | 0 |
| utf8 | 1099 | 0 | 0 |

`memfn_arm.py --measure`, both layers: corpus 979 / 1099 on c-default, 0 on c-vm. Both instruments equal the BASE-vs-TIP mover counts.

## Pins
All in one landing commit with the byte move.

- **memfn/src/pffind.c:** own_byte_test and its call in pf_memchr_use; the header states the reach-again rule and the bounds rule.
  - Bounds: under EXCLUDED/MISS/NOP the empty range is proven away before the search, so `S[lo]` is in range.
  - Under AT_N (the back row) lo == n is possible, hence `lo < n && `.
- **memfn/src/options.def:** the `pf-own-byte` deny row.
- **docs/spec/registry.md:** §6¶8a's token list gains `pf-own-byte`; §6¶8b's floor goes 20 -> 21; a new table row.
- **(B) re-pins, readers found by grep of the old line's text:**
  - tests/memfn/pins/arms.tsv: pf-memchr, pf-memchr-ret-pred, pf-memchr-bounded and pf-memchr-back; run_arm_pins.sh 407/0, check 9 incl. lo == n;
  - tests/memfn/finder_check.py: B2_ROUTES for byte1t/hat1/mline, plus a deny check that these routes read the bare memchr under `no-pf-own-byte`; 1229/0;
  - tests/codegen/run_dfa_stamps.sh and run_codegen_tests.sh (M2.12 `pre_line`);
  - tests/startset/dfahat_checks.py (FIND_MEMCHR);
  - the S617 sabotage row's reach expect.
- **Identity gate:**
  - scripts/emit_sweep.py: IDENT_MEMFN gains `pf-own-byte`; DIFFER_PINS gets four rows (979 / 1099 on c-default, witness `a+`); ASSERT_ZERO gets both c-vm cells.
  - tests/axes/memfn_arm.py: MEMFN_CLASS DIFFER at both layers, the same floors.
- **G2:**
  - memfn/tests/g2/g2_driver.c: run_own_byte checks the new text against the scalar byte loop. It covers every PF/MLINE one-byte site, RUN subjects (hit AT lo: the test's arm) and FAR subjects (hit at the end: the memchr arm), n = 1..20 and 64, and every lo in [0, n] (lo == n reaches the AT_N guard).
  - memfn/tests/run_g2.sh: parses the line and floors it. Measured on the Mac quick tier: sites 633, checks 763566, at-lo 360107, past-lo 233630, failed 0. Floors ~10% under: 570 / 687000 / 324000 / 210000.
- **Sabotage rows (R1 ids):** S5800 (AT_N guard dropped), S5801 (test inverted), S5802 (deny ignored). The cloud shard tables were regenerated at the committed shapes (mech 120 shards, `--slots 30 --waves 4`; axes 20) to hold them and the pf-own-byte axes arm.
- **Stamps:** none move (start-stamp differ 0). The abi stays 121.
- **Not edited, reported:** the form hash "libc" moves (d7672e87c1dd6d97 -> 2c23a672cf32bb1a). Five rows of measure_store/zen4-grid3/1/set.tsv go STALE: kit.find_byte.libc and four kit.find_hit.libc.* rows.
  - The deps are provenance only: finder_check prints STALE, never red, and neither the loader nor the digest reads them.
  - A re-measure is a timing run, which the brief forbids. It is owed to whoever next measures the set.

## Base vs tip
Mac, gcc-16. BASE = the `git archive 6a337a2e9` export built clean; TIP = this lane. Each side's FAIL/make-error lines, deduplicated: `r66build_evidence/suites/*.fails`.

| check | base | tip | difference |
|---|---|---|---|
| make strict | — | rc 0 ("whole tree compiles clean with -Werror -Wshadow") | — |
| test-codegen | red, 38 lines | red, 38 lines | **none** (identical lists: SABCOMPILE S-U11/S3912/S3602, empty `.text` on Mach-O, K100, twins: Mac host lines) |
| test-memfn-g2 (quick) | red | red | **none** but the own-byte lines. Those were placeholder floors in the measuring run (`< floor TBD`), and are now floored at 570/687000/324000/210000 under the measured 633/763566/360107/233630. Shared host lines: loops-report floors 5 < 7, population kernels/sites, mfind-w16/w32 never chosen. G2 answers: 52637234 passed, 0 failed, 0 sites failed. |
| test-registry | rc 0 | rc 0 | none (the §6¶8b floor 21 holds) |
| test-rxtsource | red, 18 lines | red, 16 lines | tip is a SUBSET: C3 and K255 on both; base alone also has C1 leg A/B and leg B/C (the export has no git checkout); tip adds nothing |
| tests/memfn/simd_floor_check.py (`make test-memfn-simdfloor`) | crash | crash | none: both stop in compile_class_selftest at `setrlimit(RLIMIT_CORE)`, "not allowed to raise maximum limit", on this Mac. Not judged here; the cloud test run covers it |
| run_arm_pins.sh | — | 407 passed / 0 failed | — |
| run_finder.sh | — | 1229 passed / 0 failed (5 STALE lines, Pins) | — |
| cloud_population.sh | — | 0 FAIL | — |
| m6read_check_sab_anchors.py, check_sab_reach_arms.py --selftest, check_sab_after_idents.py | — | green | — |
| mech S5800, S5802 | — | DETECTED (memfnarms 1 fail; memfnfinder 3 fails) | — |
| mech S5801 | — | DETECTED by memfnarms (5 fails); g2win's clean tree is red on this Mac (loops-report floors), so g2win's catch is not counted here | — |

Every plant was compiled by the mech compile pass (SABCOMPILE lists none of S5800-S5802).

## Cloud runs
Started as the lane's last act, on the pushed tip (ids below, added in a report-only commit after the start; no code differs from the run's commit).

| kind | branch (proved by `git ls-remote origin 'refs/heads/cloud/kit/*'`) | run id |
|---|---|---|
| test | cloud/kit/test/7409fe93d7b52d4c1e447e07db5f6b8a915c69e8-7409fe9 | 52151200318 |
| mechrows S5800, S5801, S5802, S617 (the three new rows and the re-aimed one) | cloud/kit/mechrows/7409fe93d7b52d4c1e447e07db5f6b8a915c69e8-7409fe9.rows.S5800_S5801_S5802_S617 | 52151205406 |

Both were queued at handoff; not waited for (their verdicts reach the kit as CLOUD-DONE).

## Charter vs committed
| brief item | committed |
|---|---|
| test the byte first where the call can repeat; the single first call may stay | Every use carries the test, because the census finds no use outside a loop (the VM hat's entry seek is never a memchr). No first call exists to keep. |
| no change for calls reached once; no public flag | none reached once; the deny is a `--memfn=` kit row |
| own census first, caretua4 as a cross-check, list disagreements | Census; two scope disagreements, both explained; caretua4's later report not on origin/main |
| deny gives back today's bytes, 0 movers at every level | 0 in all 20 cells |
| no-caret movers listed with why | Movers without a caret, plus movers_none.tsv |
| one general rule, no per-pattern case | own_byte_test is unconditional except for the deny and the AT_N guard (a fact of the range, not of a pattern) |
| same-commit pins: (B) re-pin by grep, stamps, spec, deny row, G2 | one landing commit (Pins) |
| identity sweep at four levels; classify every line | Movers: one derived engine-why line besides the sites |
| base vs tip: codegen, g2, registry, rxtsource, simd_floor | Base vs tip |
| cloud test + mechrows as the last act | Cloud runs |

## STATE AT HANDOFF
Rulings file read at each checkpoint; last entry applied: R1 (ids S5800-S5809, abi 121, critic r401).
- The memfn journal entry and the plan/ledger close are the kit manager's.
- The measure_store STALE rows are reported above, not owed by this lane, because timing was forbidden.

OWED: none

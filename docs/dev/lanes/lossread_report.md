# lossread: pcrec's worst losses to competitor engines (capability@0.4, 2026-12-13 window)

Lane lossread (opus), 2026-12-13, branch lane/lossread off main a472d228c. Analysis
only: nothing under src/, cli/, lib/, memfn/ or tests/ changed; no timing run.

**Evidence key** (every figure below carries one of these; files under
`docs/dev/lanes/lossread_evidence/`):

- **[R]**: the five same-window capability@0.4 records on pcrec-bench master, read by this lane's own
  reduction `myratio.py` (independent of the bench's `comp.py`; per trial the sum over common
  subjects (same id and sha256) of elapsed/iterations, median of 5, ratio = pcrec / engine).
  Records: `store/records/capability@0.4/` `pcrec_8ebbb8813_auto-caps-simdna/...20261213T102225Z`,
  `libpcre2_10.46_jit-caps-simdna/...20261213T112515Z`, `re2_11.0.0_default-caps-simdna/...20261213T123751Z`,
  `vectorscan_5.4.11_block-som-nocaps-simd/...20261213T131013Z`, `rust_1.13.1_default-caps-simdna/...20261213T134804Z`.
- **[T]**: the bench's own cell table `pcrec-bench/docs/dev/measurements/2026-12-13-b156read/comp_cells.tsv`
  (status LOSS = the whole min/max interval above 1).
- **[P]**: per-subject medians, `persub.py` -> `persub.out`, `persub_iso8601.out`.
- **[S]**: the artifact stamps from the pcrec record's compile rows (`stamps_record.out`) and
  `build/pcrec -p rx --features all --emit-facts --pattern ...` at main.
- **[CG]**: `valgrind --tool=cachegrind` instruction counts (`cg.sh`, `drv.c`, `batch.sh` ->
  `cachegrind_batch.out`). The driver runs the bench's find-all loop (pcrec-bench `testees/pcrec/timed.c`'s
  advance rule), one pass over the bench's own subject file. The artifacts were built by main's `build/pcrec`.
  They are byte-identical to the benched pin 8ebbb8813's except for the abi number: for all 16 diagnosed
  patterns the only diff is the abi stamp in three places, plus the generated include name. Instructions only;
  no cycles and no wall time.
- **[C]**: `census.py` -> `census.out` (route census over all 70 patterns; per-class totals).
- **[H]**: R-1 support: `stability.py` -> `stability.out` (pcrec's own medians in the 11-24, 12-09 and 12-13 records).

**PREMISE TEST: PASSED.** [R] reproduces O-127's quoted ratios to the stated digits: re2
`wild-datetime-moment-iso8601` large x35.692, jit `wild-waf-crs-942270-union-select` x9.502, vectorscan
`wild-codegrammar-json-constant` x25.118, rust same x20.907. All 62 LOSS engine-cells in [T] reproduce to
within 5e-4.

**Regime fact that shapes every diagnosis.** The large regime is FIND-ALL (all non-overlapping matches, the
match_api §3.1 advance). For example, `wild-datetime-datefinder-alternation` has 250,840 matches on `t-1m`
(bench `expectations.tsv`). Since [B92], vectorscan `block-som` also counts non-overlapping leftmost spans.
That differs from the boolean-grain `nosom` arm the 12-09 tailcomp report set aside. Today's vectorscan
ratios are therefore real find-all speed contrasts, with two caveats: no captures, and leftmost-longest
semantics.

## Loss table

31 of 140 pattern x regime cells lose to at least one engine: 62 engine-cells ([T]; O-127 PART B's
24 + 7 + 15 + 16). Four more engine-cells exceed 1 in [R] but are excluded because the engine gave up or
answered WRONG: trim-nested-star large (re2 wrong, jit gave up), evil-alt-nested large (jit gave up), and
datefinder large (vectorscan wrong). Ratio = pcrec / engine; vs = vectorscan block-som. The last column is
pcrec's set-grain median in ns per set ([R], `losstab.out`).
**Bold** = one of the 13 diagnosed patterns.

| # | pattern | regime | losing engines (ratio) | class | pcrec ns/set |
|---|---|---|---|---|---|
| 1 | **wild-datetime-moment-iso8601** | large | re2 x35.692, jit x3.725 | C3 | 41,022 |
| 2 | **wild-codegrammar-json-constant** | large | vs x25.118, rust x20.907, jit x1.061, re2 x1.016 | C2 | 6,265,914 |
| 3 | **logparse-atomic-removed** | large | vs x18.701, jit x1.937 | C4 | 12,919 |
| 4 | **wild-validator-email-owasp** | large | vs x16.104, jit x6.626 | C3 | 31,117 |
| 5 | **wild-waf-crs-942140-dbnames** | large | vs x16.046, re2 x1.485, rust x1.340 | C2 | 9,179,304 |
| 6 | **high-byte-run** | large | vs x11.118, jit x1.010 | C1 | 1,175,832 |
| 7 | **wild-datetime-datefinder-alternation** | large | rust x9.960, jit x2.222 | C5 | 698,260,606 |
| 8 | **wild-waf-crs-942270-union-select** | large | jit x9.502, rust x4.899, vs x2.273, re2 x1.186 | C2 | 1,450,567 |
| 9 | **wild-semdiv-altorder-foo-foobar-rustregex** | large | rust x6.436, jit x3.100, re2 x1.091 | C2 | 506,441 |
| 10 | **wild-waf-crs-942360-concat-sqli** | large | vs x5.657, re2 x3.016, rust x2.707 | C6 | 18,661,832 |
| 11 | **quoted-delim-match** | large | jit x4.043 | C1 | 1,423,532 |
| 12 | wild-datetime-datefinder-alternation | short | vs x3.730, jit x2.430, rust x1.599 | C5 | 57,372 |
| 13 | **file-ext-order** | large | rust x3.456, jit x2.155, re2 x1.094 | C2 | 322,483 |
| 14 | **pwd-strength-chain** | large | jit x3.336 | C4 | 450,038 |
| 15 | **wild-waf-crs-942160-sleep-benchmark** | large | vs x3.236, rust x1.496 | C2 | 761,052 |
| 16 | **keyword-prefix-order** | large | rust x3.218, jit x1.666, vs x1.122 | C2 | 1,160,013 |
| 17 | **wild-secrets-github-pat** | large | rust x2.978, vs x2.817, jit x2.116 | C2 | 351,281 |
| 18 | router-prefix-order | large | rust x2.082, jit x1.256 | C2 | 197,248 |
| 19 | utf8-lead-no-cont | large | jit x1.991 | C7 | 2,326,498 |
| 20 | logparse-atomic | large | jit x1.968 | C4 | 12,959 |
| 21 | pwd-strength-chain | short | jit x1.932 | C4 | 5,925 |
| 22 | phone-list-nested-plus | large | vs x1.836, jit x1.784 | C7 | 3,701 |
| 23 | wild-secrets-slack-webhook-url | large | vs x1.810, jit x1.662 | C2 | 251,246 |
| 24 | balanced-parens-rec | large | jit x1.523 | C7 | 611,353 |
| 25 | base10num-near-miss | large | jit x1.361, vs x1.354 | C7 | 2,701 |
| 26 | wild-waf-crs-942360-concat-sqli | short | rust x1.304 | C6 | 2,813 |
| 27 | wild-validator-us-zip-owasp | large | rust x1.294 | C7 | 95 |
| 28 | wild-validator-ipv4-owasp | large | rust x1.275 | C7 | 94 |
| 29 | numeric-id-nested-plus | large | vs x1.227, jit x1.196 | C7 | 2,448 |
| 30 | phone-palindrome-6 | large | jit x1.196 | C7 | 7,282,675 |
| 31 | wild-secrets-slack-webhook-url | short | vs x1.092 | C2 | 525 |

**Stability (R-1, [H]).** pcrec's own median on each of the 31 cells moved by at most ±3% between the 11-24
(d6c5e71a5), 12-09 (6a59f8296) and 12-13 (8ebbb8813) records, on identical pattern text. The two exceptions
are base10num-near-miss (x1.122 vs 11-24) and phone-list-nested-plus (x1.134), both small near-noise cells.
The competitor testees use the same engine versions as their 10-19/20 records. These losses are standing
ones, not tonight's noise. No pcrec WRONG answer was found: the record's 10 `did-not-match-as-expected` rows
are all `email-nested-plus` with "no expectation exists" (an oracle gap). The 15 give-ups are the known
`PCREC_ERR_FRAMES` cells (`dup-param-detect`, `date-nested-plus`).

## Loss classes

Loss mass = Σ over the class's cells of log2(the cell's worst ratio): one number that weighs breadth and
severity together ([C]).

| class | cause (shared mechanism) | cells | engine-cells | worst | loss mass |
|---|---|---|---|---|---|
| **C2** | Literal and literal-set search with no multi-byte filter. pcrec finds candidates with one byte (a libc `memchr` on one landmark byte, or a scalar table over the set of first bytes) and restarts at every hit. The chosen bytes (`t f n`, `s b`, `c C`, `f`, `.`, `i`, `_`) are frequent in prose and query strings. The winners plausibly filter on several bytes at once (rust and vectorscan: multi-literal SIMD, Teddy/FDR-like; jit: a two-character pair search). | 11 | 30 | x25.118 | **23.37** |
| **C3** | Start-anchored, one-attempt artifact whose pattern begins with an unbounded loop. The required-byte pre-check is declined (`RX_REQ_WHY "one-attempt"`), so the single attempt reads the whole subject. Already **K181**. | 2 | 4 | **x35.692** | 9.17 |
| **C4** | A class run (`.*`, a lookahead's `.*`) walked one byte at a time by the VM's bitmap span loop. On logparse the hybrid prefilter DFA has already walked the same line once. | 4 | 5 | x18.701 | 7.89 |
| **C1** | A pure scalar class-table start scan, `while (!table[s[p]]) p++`, at about 6-7 instructions per byte, against a SIMD class search in the winner. Not used only here: the same loop is the start scan of **22 of the 70** capability patterns ([C]). | 2 | 3 | x11.118 | 5.49 |
| **C5** | Wide alternation (about 990 branches) over the emitted-size cap. The hybrid prefilter is dropped (`RX_VM_PREFILTER_WHY "size cap retry, hybrid 1094976 > 1000000"`), and the plain VM tries the branches serially at every position (`RX_VM_ALT_ISLANDS 0`). | 2 | 5 | x9.960 | 5.22 |
| **C6** | One `^` arm in an unanchored alternation forces the attempt route: a 522-state DFA started at every position. | 2 | 4 | x5.657 | 2.88 |
| **C7** | Residual constant factors, x1.2-x2.0, not diagnosed in this lane (one-pass rule): utf8-lead-no-cont, phone-list-nested-plus, balanced-parens-rec, base10num-near-miss, us-zip/ipv4-owasp (about 95 ns cells), numeric-id-nested-plus, phone-palindrome-6. | 8 | 11 | x1.991 | 4.20 |
| | **total** | **31** | **62** | | |

## Per-loss diagnosis

The losing subjects come from [P], the stamps from [S], and the instruction locations from [CG]. "Plausibly"
marks a competitor mechanism inferred from its timing shape. No competitor source was read.

### 1. wild-datetime-moment-iso8601 (C3): re2 x35.7, jit x3.7

- **Pattern:** `^\s*((?:[+-]\d{6}|\d{4})-(?:\d\d-\d\d|W\d\d-\d|W\d\d|\d\d\d|\d\d))(?:(T| )(\d\d(?::\d\d(?::\d\d(?:[.,]\d+)?)?)?)([+-]\d\d(?::?\d\d)?|\s*Z)?)?$`
- **Where the loss is:** all of it sits in two of 19 subjects, `t-trim-match-60k` (60 KiB of mixed whitespace)
  and `t-trim-nearmiss-16k`.
  - pcrec: 34,716 and 6,241 ns.
  - re2: 56 and 57 ns.
  - jit: 1,502 and 416 ns.
  - On the other 17 subjects pcrec is fastest (6-8 ns).
- **pcrec today:**
  - VM (`RX_ENGINE_WHY "capture group at pattern offset 4"`), `RX_VM_START "anchored"`, hybrid prefilter `exact`.
  - `req_byte 45` (`-`) is derived but declined: `RX_REQ_WHY "one-attempt"`.
  - `end_pin eol` is derived; `end_window` is declined (`decline:unbounded`).
- **[CG]:** 698,390 instructions on t-trim-match-60k (11.4 per byte). 79% is in `rx_prefilter`, the hybrid DFA
  stepping `goto *rx_targets_0[rx_byte_class[subject[scan_position++]]]` through the `\s*` self-loop.
- **Winners (plausibly):**
  - re2 rejects from the subject END: the byte before `$` must be a digit or `Z`, and these subjects end in
    whitespace. It costs O(1).
  - jit runs a required-byte `memchr` for `-` at about 40 B/ns.
- **Already K181** (tailcomp's hand twins: an unconditional pre-check gives x0.028 here, but x160 slower on
  subjects that die at byte 0).

### 2. wild-codegrammar-json-constant (C2): vs x25.1, rust x20.9, jit x1.06, re2 x1.02

- **Pattern:** `\b(?:true|false|null)\b`.
- **Where the loss is:** every large subject has no match, and the loss is uniform.
  - On `t-1m`: pcrec 916 µs, rust 51 µs, vs 42 µs (about 25 B/ns).
  - pcrec on `t-tail-txt-1m`: 1.14 ms.
- **pcrec today:**
  - DFA `unanchored` with prefilter `first-class-bounded` (the start bytes `f n t`), `dfa_start reverse-pass`.
  - `RX_REQ_WHY "untestable"`.
- **[CG] (`t-1m`):** 11.1M instructions (10.6 per byte).
  - 53% is the scalar start loop `while (... !rx_start_bytes[subject[scan_position]]) scan_position++`.
  - Most of the rest is DFA stepping from candidates. `t`, `f` and `n` are among the commonest letters
    (tailcomp counted `t` 45,280 per MiB).
- **Winners (plausibly):** a multi-literal SIMD filter over the first 2-4 bytes of `true`, `false` and `null`.
  Almost no candidate survives it.
- **Already a row:** [OPT-A] records this exact cell: "{f,n,t} lands ~30x more than a prefix window"; owner: "a
  SUPERSET class window ([fnt][rau]...)".

### 3. logparse-atomic-removed (C4): vs x18.7, jit x1.94

- **Pattern:** `^(?:(?:kern|user|mail|daemon|auth|syslog|cron)\.(?:emerg|alert|crit|err|warning|notice|info|debug)): (.*)$`
- **Where the loss is:** entirely on `t-hyb-logline-16k`, one 16 KiB line that is a WHOLE-subject match.
  - pcrec: 12,805 ns.
  - jit: 6,280 ns.
  - vs: 286 ns (about 57 B/ns).
  - re2: 340 µs; rust: 47 µs.
  - On the other 18 subjects pcrec is fastest (7 ns).
- **pcrec today:** VM, anchored, hybrid. `RX_REQ_WHY "one-attempt"`. K181 does not apply, because the subject
  matches.
- **[CG]:** 583,353 instructions (35.6 per byte).
  - `rx_prefilter` (the hybrid DFA): 229k, 14 per byte, walking the whole line.
  - Then `rx_match_anchored`'s span loop over `(.*)`: 196k, 12 per byte, a bitmap test per byte:
    `while (... (rx_class_bitmap3[(subject[c]) >> 3] >> ((subject[c]) & 7)) & 1)`.
  - So the line is walked twice, byte by byte.
- **Winners (plausibly):** the `.*$` tail is a search for `\n` or the end, at memchr speed. vs's 286 ns is a
  single SIMD pass.
- **Sibling:** logparse-atomic (jit x1.97) has the same route stamps and the same subject. Not counted
  separately.

### 4. wild-validator-email-owasp (C3): vs x16.1, jit x6.6

- **Pattern:** `^[a-zA-Z0-9_+&*-]+(?:\.[a-zA-Z0-9_+&*-]+)*@(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}$`
- **Where the loss is:**
  - `t-evil-match-60k` (60 KiB of `[a-z]`, no `@`): pcrec 23,234 ns, jit 1,475, vs 1,087.
  - `t-evil-nearmiss-16k`: pcrec 6,270 ns.
  - `t-hyb-digits-4k`: pcrec 1,571 ns, vs 98.
- **pcrec today:** DFA `attempt`, `search-filter`. `req_byte 64` (`@`) is declined: `one-attempt`.
- **[CG]:** 632,723 instructions on t-evil-match-60k (10.3 per byte), the DFA label dispatch per byte.
- **Winners (plausibly):** a `memchr('@')` that proves no match. A reverse reject would not help here: the
  `[a-zA-Z]{2,}$` tail absorbs the letters backward too, and re2 (61 µs) shows exactly that.
- **Already K181.**

### 5. wild-waf-crs-942140-dbnames (C2): vs x16.0, re2 x1.49, rust x1.34

- **Pattern:** a `(?i)` alternation of about 25 database names (`information_schema`, `pg_catalog`, ...).
- **Where the loss is:** uniform over the 1 MiB no-match subjects.
  - `t-1m`: pcrec 1.52 ms, re2 1.06 ms, vs 100 µs (about 10 B/ns).
- **pcrec today:** DFA `unanchored`, prefilter `first-class-bounded`, `reverse-pass`.
- **[CG] (`t-1m`):** 16.3M instructions (15.5 per byte).
  - The scalar start loop: 26%.
  - Most of the rest is DFA steps after a start byte. The case-folded first bytes `d i m n p s t` are dense.
- **Winners (plausibly):** a case-folded multi-literal SIMD filter (vs). re2 and rust run their DFAs at about
  1 ns/B, close to pcrec, so only vs shows a big gap.

### 6. high-byte-run (C1): vs x11.1, jit x1.01

- **Pattern:** `[\x80-\xff]{2,4}`.
- **Where the loss is:** no subject contains a byte of 0x80 or above.
  - `t-1m`: pcrec 202 µs, jit 200 µs, vs 18 µs (about 58 B/ns).
- **pcrec today:** DFA `unanchored`, prefilter `byte-class`.
- **[CG] (`t-1m`):** 7.48M instructions (7.1 per byte). 98% is
  `while (... !rx_can_begin_match[subject[scan_position]]) scan_position++`.
- **Winners (plausibly):** a SIMD class test (for this class just the sign bit, one `movemask` per vector).
- **Note:** tailcomp set this cell aside as "vectorscan boolean grain". Against today's span-reporting
  block-som it is a real scan-speed loss. pcrec ties jit.

### 7. wild-datetime-datefinder-alternation (C5): large rust x9.96, jit x2.2; short vs x3.7, jit x2.4, rust x1.6

- **Pattern:** 6,348 bytes, about 990 `|`, 35 capture groups. Its later arms (`[/:\-,.\s_+@]+`, words) match
  almost everywhere.
- **Where the loss is:** a dense find-all, 250,840 matches on `t-1m`.
  - `t-1m`: pcrec 115 ms, jit 55 ms, rust 10.4 ms.
- **pcrec today:**
  - VM, `RX_ENGINE_SEL "size-cap-retry"`.
  - `RX_VM_PREFILTER_WHY "size cap retry, hybrid 1094976 > 1000000"`; the compile prints its note: "dropped the
    VM hybrid's prefilter".
  - `RX_VM_START_SCAN "first-class"`, `RX_VM_ALT_ISLANDS 0`. `--emit-ir` lists 895 `backtrack` rows.
- **[CG] (`t-1m`):** 2.28G instructions, **9,086 per match**. 94% is in `rx_match_anchored`, and 15.7% of that
  is the capture-trail unwind `while (run->trail_depth > ...trail_mark)`. That is serial branch tries, each
  failure unwinding captures.
- **Winners (plausibly):** rust runs a lazy DFA, then captures only on the match span. tailcomp measured
  pcrec's own nocaps DFA arm at x0.36 of rust on this cell, so the size cap, not the engine, decides the loss.

### 8. wild-waf-crs-942270-union-select (C2): jit x9.5, rust x4.9, vs x2.3, re2 x1.19 (loses to all four)

- **Pattern:** `(?i)union.*?select.*?from`.
- **Where the loss is:** the no-match 1 MiB subjects.
  - `t-tail-txt-1m`: pcrec 277 µs, jit 25.7 µs (about 40 B/ns), rust 51 µs.
- **pcrec today:** DFA `unanchored`, prefilter `byte-class`, `REQ_RUN 53454c454354@4` (`SELECT`, caseless, at
  offset 4).
- **[CG] (`t-tail-txt-1m`):** 2.78M instructions (2.66 per byte).
  - The cost is the restart loop `rx_reqrun__body`: two interleaved libc `memchr` calls on `C` and `c`, then a
    masked 4-byte compare.
  - `c` is common, so memchr restarts every few dozen bytes. In wall time this costs far more than its
    instruction count (tailcomp: 20.5k branch misses per call).
- **Winners (plausibly):** jit's two-character pair search on a caseless literal; rust's packed-pair memmem.
- **`-fmemfn-simd`:** the only diagnosed pattern that takes a SIMD form (`RX_MEMFN_FORMS "vrun@w16"`;
  tailcomp: 280 -> 120 µs). The flag is off by default.

### 9. wild-semdiv-altorder-foo-foobar-rustregex (C2): rust x6.4, jit x3.1, re2 x1.09

- **Pattern:** `foo|foobar`.
- **Subjects:** no match except one on `t-qs-nearmiss-256k`.
  - `t-tail-txt-1m`: pcrec 86 µs, jit 25 µs, rust 13 µs (about 80 B/ns).
- **pcrec today:** DFA `cover`, `REQ_WHY dominated`, kit form `rx_mf1`: `memchr('f')`, then a 2+2-byte verify.
- **[CG]:** 1.23M instructions (1.17 per byte). 62% is inside libc memchr (already SIMD). The loss is the
  restart rate on `f`.
- **Winners (plausibly):** a two-byte packed-pair filter (`f` with `o` at +1).

### 10. wild-waf-crs-942360-concat-sqli (C6): vs x5.7, re2 x3.0, rust x2.7 (short: rust x1.3)

- **Pattern:** a large caseless SQL alternation. One arm starts with `^(?:json\.)?`.
- **pcrec today:** DFA `attempt`, a 522-state goto DFA started at every position (`search-filter`).
- **[CG] (`t-1m`):** 41.2M instructions (39.3 per byte), spread over the label dispatch and the seeding
  `goto *((start == 0) ? &&rx_s0 : rx_seed_state[...])`.
- **Winners (plausibly):** one unanchored pass, with the `^` arm handled at position 0 only.
- **Already rows:** [ENG-ABS-CARET] and [MATCH-SPLIT] (tailcomp names this cell as their witness).

### 11. quoted-delim-match (C1): jit x4.0

- **Pattern:** `(["'])(?:(?!\1)[^\\]|\\.)*\1`.
- **Where the loss is:**
  - `t-tail-txt-1m` (no quote): pcrec 204 µs, jit 25 µs (about 40 B/ns).
  - `t-1m` (2,975 matches): pcrec 368 µs, jit 167 µs.
- **pcrec today:** VM (backreference), `RX_VM_START_SCAN "first-class"` over `"` and `'`.
- **[CG]:**
  - `t-tail-txt-1m`: 6.43M instructions (6.1 per byte). 98% is
    `while (... !rx_start_set[subject[attempt_position]]) attempt_position++`.
  - `t-1m`: 61% scan, 34% VM.
- **Winners (plausibly):** a two-byte memchr2-style SIMD search.

### 12. file-ext-order (C2): rust x3.5, jit x2.2, re2 x1.09, and keyword-prefix-order (C2): rust x3.2, jit x1.7, vs x1.12

- **file-ext-order** `\.tar|\.tar\.gz`: `memchr('.')`, then verify.
  - [CG] `t-tail-txt-1m`: 1.06M instructions (1.02 per byte).
  - pcrec 69 µs, rust 16.6 µs.
- **keyword-prefix-order** `in|instanceof`: `memchr('i')`, 7,243 matches on `t-1m`.
  - [CG]: 1.95M instructions (1.86 per byte).
  - pcrec 248 µs, rust 92 µs.
- **Shared cause:** the same one-byte landmark restart as #9. Both use DFA `cover` with `REQ_WHY dominated`.
- **router-prefix-order** (rust x2.1) is the same shape (`memchr('/')`).

### 13. wild-secrets-github-pat (C2): rust x3.0, vs x2.8, jit x2.1

- **Pattern:** `\b(github_pat_[0-9a-zA-Z_]{82})\b`.
- **Where the loss is:** concentrated in the query-string subjects.
  - `t-qs-1m`: pcrec 220 µs, rust 16.7 µs.
  - `t-qs-nearmiss-256k`: pcrec 53 µs, rust 4.1 µs.
  - On `t-tail-*` pcrec is fastest (7.6 µs).
- **pcrec today:** VM, prefilter `offset-set-bounded`, `dfa_start end-minus-width`.
- **[CG] (`t-qs-1m`):** 2.52M instructions. The landmark is `memchr(subject + pos + 10, 95, ...)`, that is `_`
  at offset 10, a byte the query-string grammar is full of (`id_2`, `id_k3f`).
- **Cause:** the rarity prior (`rate:builtin-prior`) picks a byte that is rare in prose but dense here.
- **Winners (plausibly):** a multi-byte filter on `github_pat_` that does not depend on one byte's rarity.

### 14. pwd-strength-chain (C4): large jit x3.3, short jit x1.9

- **Pattern:** `^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s]).{8,}$`.
- **[CG] `t-evil-match-60k`:** 5.24M instructions (85 per byte).
  - 81% is `rx_match_anchored`; two bitmap span loops make up 29%.
  - `(?=.*[A-Z])` runs `.*` to the end, then backtracks all 60k positions testing `[A-Z]`.
- **Winners (plausibly):** jit does the same O(n) backtrack in native code, about 3.3x cheaper per byte.

### 15. wild-waf-crs-942160-sleep-benchmark (C2): vs x3.2, rust x1.5

- **Pattern:** `(?i:sleep\s*?\(.*?\)|benchmark\s*?\(.*?\,.*?\))`.
- **[CG] `t-1m`:** 8.35M instructions (8.0 per byte). 71% is the scalar `rx_can_begin_match` loop over the
  caseless start bytes `s S b B`.
- **Where the loss is:** the dense first byte `s`.
  - pcrec on `t-tail-txt-1m`: 7.8 µs, the fastest.
  - pcrec on `t-1m`: 557 µs.
- **Shared cause:** C2's literal-set cause, through C1's loop.

## Suggestions

Proposals for the owner and the manager; nothing was built. Rank = loss mass reached / size (S = 1, M = 2,
L = 3), highest first. "Reach" counts the losing cells from the Loss table.

1. **One multi-position byte-set filter in the kit (C2, with C1 as its k = 1 case).**
   - **What:** pcrec hands the kit, as FACTS (D157), the byte set at each of the first k offsets of the
     candidate. These exist today:
     - json-constant's `REQ_RUN [616e74][6c7275][6c7375][656c]`;
     - union-select's caseless `SELECT@4`;
     - `github_pat_`.

     The kit renders one SIMD filter family for them: nibble-shuffle per position, AND across positions,
     then verify. A single position with a 1-3 byte set is plain memchr/memchr2/memchr3. A high-half class
     like `[\x80-\xff]` is the sign bit. The filter also replaces the scalar `while (!table[s[p]]) p++`
     start loop, which 22 of 70 capability patterns use ([C]).
   - **Reach:**
     - all 11 C2 cells (json x25.1, dbnames x16.0, union x9.5 against all four engines, foo|foobar x6.4,
       file-ext x3.5, keyword x3.2, sleep x3.2, github-pat x3.0, router x2.1, slack x1.8 / x1.09);
     - both C1 cells (high-byte-run x11.1, quoted x4.0);
     - and C4's span runs, if the same kernel does negated classes (see 3).

     That is a loss mass of 28.9 of the 58.2 total. It is a general mechanism: one fact shape and one kernel
     family for every candidate search, not a pattern special case.
   - **Size:** L (the kernel family, the fact, the kit request, measurement cards per
     `pcrec-new-method-needs-measurement-card`). It could be staged as the k = 1 class kernel first (size M:
     C1 plus the scan share of json, dbnames and sleep), then the pair (k = 2), then k = 3-4.
   - **Risk:**
     - Answers: low. A filter only drops positions no match can start at, and the engine still verifies.
     - Speed: the SIMD layer must beat glibc memchr where today's pick is already rare (the kit's own gate,
       [OPT-SIMD]).
     - Policy: **`-fmemfn-simd` is off by default** (D144 add. 4). Without a default-on decision for the
       filter, none of this reaches the default artifact the bench measures. That decision is the owner's
       and should be asked up front.
   - **Already rows:** [OPT-A] (rare-byte pick, memchr2/3, multi-byte literal search; it names
     json-constant), [MEMFN-PAIRSTOP] + [MEMFN-PAIRSIMD] (any two-byte set at any position; the SIMD pair
     kernel), [CAND-SPAN] (the per-offset byte-set fact), [OPT-SIMD] (ongoing; tailcomp's class E), and
     memfn ideas 2026-10-10 (the filed `vrun` over `fn-memchr` row, trigger cell `/user|/users`). **No new
     row is needed.** The suggestion is to read these rows as ONE mechanism with this population as its
     measured trigger.

2. **Fix K181: a lazy required-byte check, plus an end reject for `^...$` (C3).**
   - **Reach:** 2 cells, the two worst single ratios: iso8601 re2 x35.7 / jit x3.7 and email-owasp vs x16.1 /
     jit x6.6. Loss mass 9.17. Its unmeasured siblings are trim-nested-star and email-nested-plus, which
     have no ratio today because the engines erred or gave up.
   - **General:** yes. One decline row (`one-attempt`, tuning §2.29) corrected for a pattern-level fact (a
     leading unbounded loop). 10 of 70 artifacts stamp `one-attempt`; 3 start with an unbounded repeat ([C],
     and tailcomp).
   - **Size:** S-M. K181 already carries the fix shape and the hand twins.
   - **Risk:**
     - The lazy check's cut-over K is a tuning constant (memory `pcrec-suspect-tuning-constants`: derive it
       or measure it).
     - The end-reject half needs a reverse machine on the attempt route (rev-end R2 declines it today).
   - **Already a row:** K181, OPEN, owner "tail-fixes: yes", after U3. **Score 6.1, highest per unit of size.**

3. **Class-run spans in the VM and the hybrid prefilter (C4).**
   - **What:** run a negated class such as `.` (`[^\n]`) by `memchr('\n')`, and any class run by the kernel
     from suggestion 1. When the hybrid prefilter DFA reaches a state that is a pure run to the end of the
     line, it should stop walking: the VM walks that line again anyway.
   - **Reach:** 4 cells: logparse-atomic-removed vs x18.7 (the third-worst cell), logparse-atomic jit x1.97,
     and pwd-strength-chain x3.3 / x1.9, for its span share only. Loss mass 7.89.
   - **General:** yes. Every `.*` and negated-class run.
   - **Size:** M.
   - **Risk:**
     - Low for answers.
     - The second half (stopping the hybrid's walk early) touches the hybrid/VM seam.
     - **The nearest rows are owner-UNSCHEDULED:** [PRIME-SPAN] and [SPAN-ISEL] (memory
       `pcrec-memfn-span-unscheduled`). [OPT-NEG] (`not-equal` scan bodies) and [OPT-SIMD-REVWALK] are the
       scheduled-able siblings.
   - logparse-atomic-removed is a new witness that none of those rows names: a third-worst cell, x18.7 at
     vs, from a double walk of one line. It is worth the owner seeing before he decides whether the span work
     stays unscheduled.

4. **The datefinder size cliff (C5).**
   - **Problem:** the hybrid is 1,094,976 bytes against a 1,000,000 cap, 9.5% over. Dropping it leaves a VM
     that tries about 990 branches serially, at 9,086 instructions per match.
   - **Options:**
     - (a) Make the hybrid fit, or reorder the size ladder so the prefilter is the last thing dropped
       ([FIT-RUNG-ORDER] is the ladder-order row). Size S-M.
     - (b) First-byte dispatch over the alternation in the VM. [ENG-ISL-S2]'s trigger is "a real cell losing
       to serial alternation-try cost", and this is that cell (rust x9.96, `RX_VM_ALT_ISLANDS 0`). Size M.
   - **Reach:** 2 cells, loss mass 5.22.
   - **Risk:** (a) changes a documented limit (limits §8.5¶4), so it needs a spec hunk (D80). (b) is VM
     engine work.
   - **Recommendation:** (a) first, since tailcomp measured the nocaps DFA at x0.36 of rust. But only if the
     owner treats a 1 MB default as movable.

5. **`^` arm on the attempt route (C6).**
   - **Reach:** 2 cells: concat-sqli vs x5.7 / re2 x3.0 / rust x2.7, and short rust x1.3. Loss mass 2.88.
   - **Size:** L.
   - **Rows:** [ENG-ABS-CARET] (not started) and [MATCH-SPLIT] (deferred, trigger "a bench cell ... at
     rank"). This cell satisfies [MATCH-SPLIT]'s trigger as written; it is the owner's call whether x5.7
     on one pattern justifies a large build. **Lowest rank.**

6. **The C7 residue (x1.2-x2.0, 8 cells).** One line, per the one-pass rule: leave it on today's path. If
   suggestion 1's k = 1 kernel lands, re-read utf8-lead-no-cont (jit x1.99, a `cover` DFA scan with no
   prefilter, 9 instructions per byte per tailcomp) first.

**Ranking by score:**

| rank | suggestion | loss mass | size | score |
|---|---|---|---|---|
| 1 | Multi-position filter (C2 + C1) | 28.9 | L | 9.6 |
| 2 | K181 (C3) | 9.17 | S-M | 6.1 |
| 3 | Spans (C4) | 7.89 | M | 3.9 |
| 4 | Datefinder cap/dispatch (C5) | 5.22 | S-M / M | 3.5 / 2.6 |
| 5 | Caret (C6) | 2.88 | L | 1.0 |

The staged k = 1 kernel alone (C1 plus part of C2) is M and about 5.5+ mass, so a score of about 3, but it
unlocks 1 and 3.

## Existing plan rows

Found with `scripts/entry -g WORD -in 1` (words: teddy, multi-literal, shufti, class scan, packed pair, byte
pair, one-attempt, req_byte, rare byte, alt islands, lazy DFA, SPAN-ISEL, memchr2, SIMD, anchored, reverse,
rev-end, size cap, alternation, trie, caseless) and `scripts/entry TAG -l 1`; and in
`docs/dev/known_issues.md` and `memfn/docs/ideas.md`.

| class | row | state | how it relates |
|---|---|---|---|
| C2 | [OPT-A] | not-started | Rare-byte pick, memchr2/3, multi-byte literal search. Its status already names json-constant and the owner's superset-class-window idea. |
| C2 | [MEMFN-PAIRSTOP] | not-started | The two-stream find row widened to any two-byte set at any offset. |
| C2 | [MEMFN-PAIRSIMD] | not-started | The arbitrary-pair SIMD kernel. |
| C2/C1 | [OPT-SIMD] | ongoing | SIMD candidate scanning, opt-in. It already cites tailcomp's class E list. |
| C2 | [CAND-SPAN] | not-started | The per-offset byte-set fact at a found byte. |
| C2 | memfn ideas 2026-10-10 | filed | `vrun` over `fn-memchr` (plain-case literals take no vrun form; trigger cells include `/user\|/users`). |
| C3 | K181 | OPEN | The one-attempt decline. Fix after U3 (owner, 2026-12-09). |
| C3 | [OPT-REVEND] | blocked | rev-end. "Where it does not help: start-anchored" (R2); the end-reject half of K181 lifts that. |
| C4 | [PRIME-SPAN] | not-started, UNSCHEDULED (owner) | DFA walks over a class run answered by a span scan. |
| C4 | [SPAN-ISEL] | not-started, unscheduled | Span ideas, information-gathering only. |
| C4 | [OPT-NEG] | not-started | Negated-class scan bodies (`not-equal`, `not-in-small-set`). |
| C4 | [OPT-SIMD-REVWALK] | not-started | The SIMD class-run walk for the reverse tail. |
| C5 | [ENG-ISL-S2] | not-started | VM alternation islands step 2. Its trigger is met by this cell. |
| C5 | [FIT-RUNG-ORDER] | not-started | Size-ladder drop order. |
| C5 | [OPT-ALTHASH] | not-started | k-byte block hash for wide alternations (owner idea). |
| C6 | [ENG-ABS-CARET] | not-started | `^` absorbed by the unanchored engine. |
| C6 | [MATCH-SPLIT] | deferred | General split match; its trigger reads as met. |
| — | docs/dev/lanes/tailcomp_report.md | merged report | The 12-09 read of the same population against the 10-19/20 competitor records. This report agrees on every shared class. New here: today's same-window numbers; block-som turning high-byte-run (and the other boolean-grain set-asides) into real losses; logparse-atomic-removed's double walk (C4); dbnames at vs x16.0, up from "x1.5, below the bar"; instruction locations per cell. |

## Not read

- **Other competitors:**
  - capability x pcre2-interp: deadline-skipped in the 12-13 window. Its only record is from 10-19, older
    than R-1's window, so it was not ranked.
  - Oniguruma and TRE: 10-19 records only; not ranked, per R-1.
- **Competitor internals:** every winner mechanism is "plausibly", inferred from its timing shape. No
  competitor source was read, and no pcre2-reader was used.
- **Measurements not taken:**
  - Cycles and branch misses: [CG] counts instructions only. Where the cost is branch misses or call
    restarts (union-select, foo|foobar, keyword), instructions understate wall time. tailcomp's `perf stat`
    counters cover those cells.
  - Valgrind does not execute AVX-512, so libc memchr ran its AVX2 variant in [CG]. Its instruction share
    is indicative only.
- **Not diagnosed:** the C7 cells (one-pass rule); logparse-atomic and router-prefix-order (classed by
  identical route stamps, no cachegrind run); datefinder's short regime per subject.
- **Nothing built:** no hand twins (tailcomp's K181 twins stand); no `-fmemfn-simd` timing (stamps only:
  only union-select takes a form, `vrun@w16`).

## STATE AT HANDOFF

- **STATE:** done.
- **Rulings:** applied through **R-1** (12-13 primary, 11-24 and 12-09 as support; [H] adds the three-window
  stability check, and the pcre2-interp, Oniguruma and TRE records are excluded from ranking as older than
  R-1's window).
- **Branch:** lane/lossread. Commits: this report and `docs/dev/lanes/lossread_evidence/` (scripts and their
  outputs, about 140 KB).
- **Scratch (not committed):** `$PCREC_TMPDIR/scratch/lossread/`, which holds the pinned 8ebbb8813 build
  under `pin/`, the cachegrind artifacts and `.out` files under `cg/`, and the build logs.
- **Box:** one cachegrind batch of 17 runs under `scripts/boxlock run`, finished at about 14:28. No timing
  runs; nothing queued.
- **Owed:** none. No suspected bug. One question for the owner is folded into suggestion 1: is a SIMD filter
  allowed into the default artifact?

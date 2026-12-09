# tailcomp — why pcrec loses large-subject capability cells to competitors

Lane tailcomp (opus), 2026-12-09, branch lane/tailcomp off main 5b79f759c. Analysis
only: nothing under src/, cli/, lib/ or memfn/src/ changed. Every number is marked
**RUN** (a command in this lane, or a record read by a script in
`docs/dev/lanes/tailcomp_evidence/`) or **HAND-WORKED**. Counter runs are
`perf stat` on one pinned core at nice 19 under `scripts/watchdog`
(`tailcomp_evidence/ctr.sh`), driven by `tailcomp_evidence/drv.c`, which runs the
bench's own throughput protocol (find-all with the match_api §3.1 advance,
`testees/pcrec/timed.c`'s loop). Counters are what this report relies on. Wall
ns/call is informational only: the box was shared.

## Summary

The owner's question was why pcrec is slower than competitors on these cells. The
headline is that **most of the large gaps are against Vectorscan, and Vectorscan
answers a weaker question.** The bench's large-subject regime is FIND-ALL for every
engine except Vectorscan. Vectorscan runs at "boolean grain" (Frank's ruling,
capability_set_v1 §5.6 option B; testees/vectorscan/CLAUDE.md). It reports only
whether there is a match, stops at the first match end, and never computes where a
match starts. Against the engines that return the same answer pcrec returns (pcre2,
RE2, Rust regex, Oniguruma, TRE), the picture is much smaller.

One line per cell or class:

- **`tail-word-eoz` (`\w+\z`) and `tail-space-eol` (`\s+$`), x71 / x30: the comparison is unfair, and pcrec is already the fastest real competitor.** Vectorscan's answer is "does the subject end in a word character", which takes one byte. To return the start, pcrec has to check all 61,440 bytes of a body that matches from byte 0. pcrec does that at 1.04 cycles/byte, which is 5x faster than RE2 and 1.8x faster than PCRE2-JIT on the same body. Speedup still available: a SIMD version of the backward run measured **x12** (12.0 us down to 1.0 us). That is the scan-edge SIMD loop form, which the [OPT-SIMD] row names but has not built.
- **`letters-bounded-tail-z` (`[a-z]{0,1024}\z`), x3.7: same cause and same fix.** It is a 1,024-byte backward check. pcrec is 11x faster than Rust, the best real competitor.
- **`wild-datetime-moment-iso8601` (`^\s*...$`), x64 caps / x136 nocaps against RE2: a real gap, fixable in pcrec, and no plan row covers it.** On an all-whitespace 60 KB subject, pcrec's single attempt at position 0 reads every whitespace byte (9 instructions per byte) before it fails. RE2 rejects from the end of the subject in about 50 ns. PCRE2-JIT rejects in 1.5 us with a scan for the required byte `-`. pcrec has that required byte but deliberately skips the check, on the stated premise that a single attempt is already cheaper. That premise is wrong when the pattern starts with an unbounded repeat. Doing the check every time measured x36 faster here (16.2 us down to 0.45 us), but x160 slower on subjects where the attempt dies at byte 0. So the fix has to be a lazy check (only after the attempt has run a while) or a reject from the end, not the check done every time.
- **`wild-validator-email-owasp` (`^[...]+...@...$`), x16 against PCRE2-JIT: same class as moment-iso8601.** The required byte here is `@`. Its sibling `email-nested-plus` has the same shape.
- **`trim-nested-star` (`^(\s+)*$`), x8.8 / x44 against PCRE2-JIT / RE2: the same start-anchored, end-pinned class.** RE2 rejects the near-miss from the end in 489 ns. The caps arm also pays a VM premium: 22 instructions per byte against 10 for the DFA.
- **`wild-datetime-datefinder-alternation`, caps arm, x13 against Rust: a size-limit cliff.** The hybrid prefilter is 9.5% over the default 1 MB emitted-code cap, so it is dropped and the plain VM runs at about 130 ns per byte. The nocaps DFA is 2.8x faster than Rust. This is documented behaviour (limits §8.5¶4); a caller can raise the cap.
- **Literal-alternation and keyword scans, x3 to x22 against Rust or PCRE2-JIT: covered by the plan's SIMD and literal-search rows.** The cells are `keyword-prefix-order`, `foo|foobar`, `file-ext-order`, `router-prefix-order`, `json-constant`, `union-select`, `sleep-benchmark` and `slack-webhook`. pcrec searches for one frequent first byte and restarts constantly on English-like text. Rust uses multi-byte SIMD literal search. The existing work is [OPT-SIMD] (opt-in, off by default) and the kit's filed "vrun over fn-memchr" form. Its trigger cell `/user|/users` is one of these cells.
- **`wild-waf-crs-942360-concat-sqli`, x3.2 against RE2: already planned.** One `^` alternative forces the try-every-position route, at 40 instructions per byte. Rows [ENG-ABS-CARET] and [MATCH-SPLIT] name this exact cell as their witness.
- **Smaller one-offs, x2 to x8: listed, not traced to a fix.** These are `quoted-delim-match`, `pwd-strength-chain`, `utf8-lead-no-cont` and `wild-waf-crs-942140-dbnames`. The first three are VM or start-scan constant factors with no SIMD start search. `dbnames` is a big-DFA constant factor of x1.5.
- **Behind only Vectorscan's boolean answer:** `wild-semdiv-empty-alt-repeat-pcre2`, `codegrammar-flat`, `codegrammar-xflag`, `wild-codegrammar-json-array-begin`, `hex8-bounded` and `high-byte-run`. pcrec is within x1.2 of, or better than, every engine that does the same find-all.
- **The rest of the tail family** (`tail-digits-eol`, `tail-ext-lower-txt`, `tail-dotstar-txt`) **is not behind.** pcrec is at x0.14 to x0.23 of the best competitor.

## Population

**Sources, RUN** (`tailcomp_evidence/population.py`, `population2.py`, `subject_gap.py`; output `population_large.tsv`):
- pcrec: `capability@0.4` records of the [B154] window at **6a59f8296**, 2026-12-09, ryzen7700x: `pcrec_6a59f8296_auto-caps-simdna` (…T070737Z) and `…auto-nocaps-simdna` (…T111209Z).
- Competitors: the most recent window that measured them is **capability@0.2, 2026-10-19/20, ryzen7700x**: libpcre2 10.46 jit and interp, re2 11.0.0 default, rust 1.13.1, oniguruma 6.9.10, tre 0.9.0, and vectorscan 5.4.11 block-nosom.
- Vectorscan WITH start-of-match exists only on budu-ryzen1600, 2026-10-09, capability@0.2.
- This is therefore a **cross-window** comparison on the same machine, seven weeks apart. Only subjects common to both records by (subject_id, sha256) are counted: 11 large subjects.

**Reduction:** the bench's own. Per trial, sum `elapsed_ns/iterations` over the cell's subjects, then take the median over trials. "Disjoint" means pcrec's minimum trial sum is above the best competitor's maximum. A competitor with any wrong or give-up row in a cell is excluded from that cell. That happened for RE2 on `tail-space-eol`: wrong span on `t-trim-match-60k`, observed [61325,61440) against expected [0,61440). This is a semantic difference: RE2's `\s` excludes `\v`.

**Regime semantics (RUN read of the bench code):** throughput means find-all (`adapter.py` passes `--find-all`; the harness checks the non-overlapping match count). Vectorscan is `grain: boolean` in its record header. It reports `start = end = None` and stops at the first match. "Best-SOM" below means the best engine that returns spans: everything except Vectorscan no-SOM.

Every pcrec cell with x_best > 2 (caps arm; the nocaps arm differs only where noted). All of them are disjoint.

| cell | x best | best | x best-SOM | best-SOM | dominant subject (share of pcrec sum) |
|---|---|---|---|---|---|
| wild-datetime-datefinder-alternation | x146,866 (nocaps x3,950) | vectorscan | **x10.9** (nocaps x0.3) | rust | t-tail-digits-1m (24%) |
| wild-semdiv-empty-alt-repeat-pcre2 | x2,913 | vectorscan | x0.6 | pcre2-jit | t-1m (27%) |
| wild-datetime-moment-iso8601 | x64.4 (nocaps x136.6) | re2 | **x64.4 / x136.6** | re2 | t-trim-match-60k (85%) |
| keyword-prefix-order | x111.2 | vectorscan | **x3.2** | rust | t-tail-digits-1m (24%) |
| tail-word-eoz | x71.3 | vectorscan | x0.2 | re2 | t-evil-match-60k (99%) |
| tail-space-eol | x30.4 | vectorscan | x0.1 | rust | t-trim-match-60k (100%) |
| wild-codegrammar-json-constant | x24.2 | vectorscan | **x20.3** | rust | t-tail-txt-1m (24%) |
| wild-validator-email-owasp | x18.7 | vectorscan | **x7.6** | pcre2-jit | t-evil-match-60k (79%) |
| wild-waf-crs-942140-dbnames | x15.4 | vectorscan | x1.5 | re2 | t-tail-digits-1m (23%) |
| high-byte-run | x11.0 | vectorscan | x1.0 | pcre2-jit | t-tail-txt-1m (22%) |
| wild-waf-crs-942360-concat-sqli | x10.7 | vectorscan | **x3.1** | re2 | t-tail-digits-1m (23%) |
| wild-waf-crs-942270-union-select | x9.4 | pcre2-jit | **x9.4** | pcre2-jit | t-tail-digits-1m (26%) |
| wild-semdiv-altorder-foo-foobar-rustregex | x6.2 | rust | **x6.2** | rust | t-tail-digits-1m (23%) |
| trim-nested-star | x4.2 (nocaps x1.01) | vectorscan | x0.2 on the set (per subject x8.8 / x44, below) | rust | t-trim-match-60k (83%) |
| codegrammar-flat, codegrammar-xflag | x4.2 / x4.1 | vectorscan | x0.6 | pcre2-jit | t-1m (71%) |
| quoted-delim-match | x4.1 | pcre2-jit | **x4.1** | pcre2-jit | t-1m (33%) |
| wild-waf-crs-942160-sleep-benchmark | x4.1 | vectorscan | x1.9 | rust | t-1m (76%) |
| file-ext-order | x4.0 | rust | **x4.0** | rust | t-tail-space-1m (24%) |
| letters-bounded-tail-z | x3.7 | vectorscan | x0.1 | rust | t-evil-match-60k (82%) |
| pwd-strength-chain | x3.4 | pcre2-jit | **x3.4** | pcre2-jit | t-evil-match-60k (75%) |
| hex8-bounded | x2.7 | vectorscan | x0.6 | re2 | t-tail-txt-1m (24%) |
| wild-codegrammar-json-array-begin | x2.4 | vectorscan | x0.6 | rust | t-1m (51%) |
| router-prefix-order | x2.4 | rust | **x2.4** | rust | t-1m (66%) |
| wild-secrets-slack-webhook-url | x2.1 (nocaps x1.85) | vectorscan | x1.8 | pcre2-jit | t-1m (71%) |
| utf8-lead-no-cont | x2.04 | pcre2-jit | **x2.04** | pcre2-jit | t-tail-space-1m (22%) |

The tail family's other three cells are not behind (RUN): `tail-digits-eol` x0.137 (best is vectorscan), `tail-dotstar-txt` x0.202 (rust), `tail-ext-lower-txt` x0.226 (rust).

**Per-subject view for the cells whose set ratio hides the gap (RUN, `subject_gap.py`; medians in ns/call; the pcrec caps arm unless stated):**
- `tail-word-eoz` × t-evil-match-60k: pcrec 11,990 / RE2 66,253 / Vectorscan no-SOM 16.
- `tail-space-eol` × t-trim-match-60k: pcrec 12,015 / pcre2-jit 22,089 / rust 188,916 / onig 234,214 / Vectorscan SOM (budu) 133,332 / Vectorscan no-SOM 49.
- `letters-bounded-tail-z` × t-evil-match-60k: pcrec 332 / Vectorscan no-SOM 10. Rust is 69 on most subjects; Rust is x0.09 against pcrec over the set.
- `trim-nested-star`:
  - t-trim-match-60k: pcrec caps 104,296 / nocaps 23,703 / pcre2-jit 11,881.
  - t-trim-nearmiss-16k: pcrec caps 21,497 / nocaps 6,264 / RE2 489.
- `wild-datetime-moment-iso8601`:
  - t-trim-match-60k: pcrec caps 34,670 / nocaps 68,363 / RE2 56 / pcre2-jit 1,462.
  - t-trim-nearmiss-16k: caps 6,255 / RE2 56 / jit 406.
  - Every other subject: pcrec 3-9 ns, the fastest engine.

**Answering O-97 (e):** with start-of-match on (budu), Vectorscan is slower than pcrec on these cells: x6.1 on the matching 60k bodies, x821-x1,016 on the set (O-97, re-read here). Vectorscan without start-of-match is fast only because it does not compute the start. On top of that, at boolean grain it does not enumerate the matches either.

## Per-cell mechanism

Stamps are RUN: the pinned binary `pcrec-bench/build/pcrec-6a59f8296/build/pcrec`, bench argv `-p rx -fcomments --warn-emit-bytes=1 --features all [--no-captures]` (`build_cell.sh`). The full table for all 71 patterns × 2 arms is `stamp_sweep.sh` (run under `scripts/boxlock run`). Counters are RUN (`ctr.sh` on the dominant subject; the full output is below each cell).

### tail-word-eoz, tail-space-eol, letters-bounded-tail-z

- **Selection (RUN):** `RX_ENGINE "dfa"`, `RX_DFA_SCAN "rev-end"`, `RX_DFA_START "reverse-pass"`, `RX_DFA_SCAN_EDGE "bitmap"` (`range` for letters-bounded). Both arms are identical.
- **Hot loop (RUN, read):** the reverse walk's [OPT-5] scan edge, `while (rewind_position > search_from && rx_reverse_scan2[subject[rewind_position - 1]]) rewind_position--;`. That is one 256-byte table load per byte, scalar.
- **Counters (RUN):**
  - `\w+\z` × t-evil-match-60k: 368,795 instr/call = **6.00 instr/B, 1.04 cyc/B**, 1.2 branch-miss/call; find-all nmatch=1, [0,61440).
  - `\s+$` × t-trim-match-60k: the same figures.
  - `[a-z]{0,1024}\z` × t-evil-match-60k: 11,424 instr/call, i.e. about 11 instr per walked byte over the 1,024-byte window.
  - Every other subject: 93-187 instr/call (the walk dies within a few bytes).
- **What a competitor must do at minimum (HAND-WORKED):** a span-returning answer for `\w+\z` on a 61,440-byte all-`\w` body must classify every one of those bytes. The leftmost start is byte 0, and only reaching byte 0 proves it. Vectorscan no-SOM (boolean) only needs to know that the last byte is `\w`: O(1). This is the O-96 (b) answer.
  - Yes, the per-byte cost is expected: the walk is the scan edge's scalar loop at about 1 cyc/B, which is the [OPT-5] loop at its design point (`src/opt/scanedge.c` header, "address-independence, not SIMD").
  - The cheaper start recovery is a vector run-extension. The emitter says so at `src/gen/emit_dfa.c` axis I: "THE SIMD SLOT IS NAMED AND NOT BUILT".
- **Hand twin (RUN):** `tailcomp_evidence/twin_tail_word_eoz_avx2.diff` replaces that loop with an AVX2 32-byte `\w` classify plus count-leading-zeros, with the scalar loop for the remainder.
  - t-evil-match-60k: 12,004 → **1,003 ns/call (x0.084)**; 6.00 → 0.54 instr/B, 1.03 → 0.081 cyc/B.
  - Answers are identical on 5 subjects (evil-match, mixed-runs-4k, tail-txt-1m, trim-match, evil-nearmiss).
  - `-fmemfn-simd` changes nothing on these artifacts today (RUN: no SIMD text emitted). The kit's vrun rows serve candidate searches, not scan edges.

### wild-datetime-moment-iso8601 (`^\s*((?:[+-]\d{6}|\d{4})-(...))(...)?$`)

- **Selection (RUN):**
  - caps: `RX_ENGINE "vm"` (`RX_ENGINE_WHY "capture group at pattern offset 4"`), `RX_VM_START "anchored"`, `RX_VM_PREFILTER "hybrid"` (exact).
  - nocaps: `RX_ENGINE "dfa"`, `RX_DFA_SCAN "attempt"`, `RX_DFA_SCAN_EDGE "none"`.
  - Both arms: `RX_REQ_BYTE "45"` (`-`), `RX_REQ_RUN "[30-39]{4}2d"`, **`RX_REQ_WHY "one-attempt"`** (the pre-check was declined).
- **Why it is on these routes:** captures put caps on the VM. The `^` anchor puts both arms on the one-attempt route. rev-end declines the attempt route by design (revend.md §2.3 R2), and the [OPT-REVEND] row says "WHERE IT DOES NOT HELP: start-anchored `^...$` (class S)". The `.rxt`-style idea that "the attempt is cheap" fails here because `^\s*` absorbs the whole all-whitespace subject.
- **Hot loop (RUN, read):** in the nocaps artifact, the computed-goto state for the `\s*` self-loop, `goto *rx_targets_N[rx_byte_class[subject[scan_position++]]]`, runs once per byte with no scan edge. `--list-axes` row `scan-body none` says: "the engine is ENG_ATTEMPT (label dispatch, no table walk to shorten)".
- **Counters (RUN):**
  - t-trim-match-60k: caps (the hybrid DFA in front of the VM) 553,078 instr/call = **9.00 instr/B, 1.40 cyc/B**; nocaps 9.00 instr/B, 1.37 cyc/B.
  - t-trim-nearmiss-16k: 9.0 instr/B.
  - Every other subject: 108-238 instr/call (dead at byte 0).
  - The bench's caps < nocaps wall ordering (34.7 vs 68.4 us) did not reproduce on counters, where the two are equal instruction for instruction. The bench's split is a wall-time effect not traced here.
- **Competitors (RUN from records, mechanism HAND-WORKED):**
  - RE2 is 35-56 ns on every 60k/1M subject. That is O(1) bytes on subjects that defeat a forward scan, consistent with a reject from the subject end: the last byte before `$` must be a digit or `Z`, and these subjects end in whitespace.
  - pcre2-jit is 1,462 ns on both 60k subjects and about 406 ns on both 16k subjects, which is linear at about 42 B/ns. That matches a required-byte memchr for `-`. It pays that cost even on `t-evil-match-60k`, where pcrec's attempt dies at byte 0 in 5.6 ns.
- **Hand twin (RUN):** `twin_wild-datetime-moment-iso8601_reqbyte.diff` emits the declined pre-check, `if (!memchr(subject+from, '-', ...)) return 0;`, in front of the nocaps artifact. Results:
  - t-trim-match-60k: 16,161 → **452 ns (x0.028)**
  - t-trim-nearmiss-16k: 6,124 → 76
  - t-evil-match-60k: 2.2 → **356** (x160 slower)
  - t-mixed-runs-4k: 3.2 → 6.7
  - t-1m: 2.7 → 5.2 (a `-` occurs early)

  The unconditional check is therefore not the fix.

### wild-validator-email-owasp (`^[a-zA-Z0-9_+&*-]+(?:\.…)*@(?:…\.)+[a-zA-Z]{2,}$`)

- **Selection (RUN):** both arms `dfa`, `attempt`, scan edge `none`, `RX_REQ_WHY "one-attempt"`.
- **Counters (RUN):** t-evil-match-60k (60k letters, no `@`): **8.00 instr/B, 1.24 cyc/B**, nmatch=0. pcre2-jit is 1,462 ns, the `@` memchr, read from the record.
- **Hand twin (RUN, `twin_wild-validator-email-owasp_reqbyte.diff`):**
  - t-evil-match-60k: 14,787 → **375 ns**
  - t-trim-match-60k: 1.9 → 360
  - t-1m: 5.5 → **7,573** (no `@` in 1 MiB of prose; the attempt dies at byte 0)
- **A reverse reject would not help here (HAND-WORKED):** the pattern ends in `[a-zA-Z]{2,}$`, so a backward walk also crosses the whole 60k letter body before it dies.

### trim-nested-star (`^(\s+)*$`)

- **Selection (RUN):**
  - caps: `vm`, anchored, hybrid exact.
  - nocaps: `dfa`, `attempt`.
  - `REQ_WHY "none"`: there is no required byte.
- **Counters (RUN):** t-trim-match-60k (a match over the whole subject) costs **22.0 instr/B, 5.08 cyc/B** caps against 10.0 instr/B, 2.01 cyc/B nocaps.
- **Competitors (from records):** pcre2-jit 11,881 ns (0.19 ns/B) must walk the match too. RE2 rejects `t-trim-nearmiss-16k` (whitespace then a final `x`) in 489 ns, from the end (HAND-WORKED, as for moment-iso8601).

### wild-datetime-datefinder-alternation (caps arm)

- **Selection (RUN):** `RX_ENGINE "vm"`, `RX_VM_PREFILTER "none"`, **`RX_VM_PREFILTER_WHY "size cap retry, hybrid 1095107 > 1000000"`**, `RX_VM_LIT_RUNS 85`, `RX_VM_PROGRAM_BYTES 265008`.
- The bench record puts the plain VM at 136 ms per 1 MiB (130 ns/B), against the nocaps DFA's 4.29 ms per call (RUN: 44.8 instr/B, 21.7 cyc/B, nmatch 204,289, 277k branch-miss/call). The nocaps arm beats Rust (10.2 ms). Rust also returns captures, so the caps arm is the like-for-like one: x13.
- The size-cap ladder is the documented rung (limits §8.5¶4; tuning §2.5¶7). The bench's `pcrec-auto-bigcap` testee (8 MiB caps) is the arm that would show the hybrid. No 7700x record of it exists for capability (gap below).

### Literal and keyword scans

Counters are RUN on the dominant subject; competitor figures are bench records in ns/call.

| cell | route / pre-check | instr/B | cyc/B | branch-miss/call | pcrec ns/call | best ns/call |
|---|---|---|---|---|---|---|
| keyword-prefix-order `in\|instanceof` | DFA `cover`, `REQ_WHY dominated`, libc memchr+memcmp | 1.75 | 1.21 | 15.5k | 248k | rust 67k |
| altorder `foo\|foobar` | `cover`, memchr(`f`) + 2-byte verify | 0.99 | 0.44 | — | 86k | rust 12.7k |
| file-ext-order `\.tar\|\.tar\.gz` | `cover`, memchr(`.`)+memcmp | 0.84 | 0.35 | — | 69k | rust 16.3k |
| router-prefix-order `/user\|/users` | `cover`, memchr(`/`) | 1.24 | 0.57 | — | 112k | rust 19.1k |
| json-constant `\b(?:true\|false\|null)\b` | `unanchored`, prefilter `first-class-bounded` on {t,f,n}, `REQ_WHY untestable` | 10.96 | 5.58 | 124k | 1.11 ms | rust 50.7k |
| union-select `(?i)union.*?select.*?from` | `unanchored`, byte-class prefilter, `REQ_WHY emitted` | 2.44 | 1.39 | 20.5k | 280k | pcre2-jit 25.3k |
| sleep-benchmark | `unanchored`, byte-class prefilter | 7.72 | 2.80 | 54k | 554k | rust 86k |
| slack-webhook | VM hybrid, memchr | 1.81 | 0.79 | 8.1k | 144k | pcre2-jit 25.1k |

Notes:
- keyword-prefix-order finds 4,984 matches in t-tail-digits-1m.
- Subject statistics (RUN on t-tail-digits-1m): `u` 45,182, `n` 39,224, `f` 22,820, `t` 45,280, `s` 62,040 in 1 MiB of English-like prose. None of `union`, `foo`, `true`, `sleep`, `.tar` or `/user` occurs.
- With `-fmemfn-simd` (RUN), only union-select takes a SIMD form (`RX_MEMFN_FORMS "vrun@w16"`): 280 → 120 us on t-tail-digits-1m, and 171 → 38 us on t-1m. Every other cell above stays `none`.

### wild-waf-crs-942360-concat-sqli

- **Selection (RUN):** `RX_DFA_SCAN "attempt"` (522-state goto DFA) on an UNANCHORED pattern. One alternative starts `^(?:json…`.
- **Counters (RUN):** **39.7 instr/B, 25.5 cyc/B**, 250k branch-miss/call. RE2 is 1.04 ms.

### Unclassified constant factors (traced only to the route)

- **quoted-delim-match:**
  - Selection: VM (backreference), `RX_VM_START_SCAN "first-class"` over {`"`,`'`}.
  - Counters, t-tail-space-1m (no quote): 6.00 instr/B, 1.02 cyc/B, a scalar seek. pcre2-jit is 24.9 us = 0.024 ns/B.
  - Gap: x8 on the quote-free subjects and x2.45 on t-1m.
- **pwd-strength-chain:**
  - Selection: VM (lookaheads), anchored, hybrid.
  - Counters: 81 instr/B, 20.2 cyc/B on t-evil-match-60k. pcre2-jit is x3.4 faster at the same O(n) shape.
- **utf8-lead-no-cont `[\xc2-\xdf](?![\x80-\xbf])`:**
  - Selection: DFA `cover`, `RX_DFA_PREFILTER "none"`, `REQ_WHY "none"`.
  - Counters: 9.0 instr/B, 2.03 cyc/B on a subject with no high byte. pcre2-jit is 0.19 ns/B.
- **dbnames:** DFA unanchored with prefilter `first-class-bounded`, 14.8 instr/B, 8.2 cyc/B, 183k branch-miss/call. That is x1.5 against RE2, below the x2 bar this lane was asked to analyse.

## Classes

| class | cells | type |
|---|---|---|
| **A. Weaker competitor question (Vectorscan boolean grain)** | tail-word-eoz, tail-space-eol, letters-bounded-tail-z, wild-semdiv-empty-alt-repeat-pcre2, codegrammar-flat, codegrammar-xflag, wild-codegrammar-json-array-begin, hex8-bounded, high-byte-run (and most of the x_best figure of every other cell where vectorscan is best) | **I** |
| **B. Scalar class-run walk (scan edge, about 1 cyc/B)** | tail-word-eoz, tail-space-eol, letters-bounded-tail-z (headroom only; pcrec already leads every SOM engine) | **P**: [OPT-SIMD], scan-edge SIMD loop form |
| **C. Start-anchored one-attempt with an unbounded leading loop** | wild-datetime-moment-iso8601 (both arms), wild-validator-email-owasp, trim-nested-star; sibling email-nested-plus (its throughput cell had give-ups, so it was excluded) | **F** |
| **D. Size-cap ladder drops the hybrid** | wild-datetime-datefinder-alternation caps | **I** at the default cap (documented); a cliff worth knowing |
| **E. Frequent-leading-byte literal search** | keyword-prefix-order, altorder foo/foobar, file-ext-order, router-prefix-order, json-constant, union-select, sleep-benchmark, slack-webhook (dbnames x1.5) | **P**: [OPT-SIMD]; kit's filed vrun-over-fn-memchr form |
| **F. `^` on some arms forces the attempt route** | wild-waf-crs-942360-concat-sqli | **P**: [ENG-ABS-CARET], [MATCH-SPLIT] |
| **G. VM / start-seek constant factors** | quoted-delim-match, pwd-strength-chain, utf8-lead-no-cont | not traced to a fix (listed) |

## Fixable

### Class C: start-anchored, one attempt, unbounded leading loop (F)

**Defect class.** The decline rules assume that a single attempt at position 0 is cheap. Three rules rest on that premise, and it is false when the pattern starts with an unbounded repeat that the subject can feed:
- `docs/spec/tuning.md` §2.29¶2, req-admit row `one-attempt`: "not in front of an exit that is already cheaper".
- `docs/design/revend.md` §2.3 R2 and the [OPT-REVEND] row's "WHERE IT DOES NOT HELP: start-anchored `^...$` (class S)".
- The scan-edge axis's `none` row: "ENG_ATTEMPT (label dispatch, no table walk to shorten)".

When the premise fails, the attempt is linear in the subject:
- RUN: 9.0 instr/B on moment-iso8601, 8.0 on email-owasp, 10-22 on trim-nested-star.
- The pre-check costs about 0.1 instr/B (RUN, the hand twins).
- A reject from the end costs O(1) on these subjects (HAND-WORKED from RE2's records).

**Sibling count (RUN, `stamp_sweep.sh`).**
- 20 of 142 capability artifacts stamp `REQ_WHY "one-attempt"`. That is 10 patterns: email-nested-plus, ipv4-near-miss, logparse-atomic, logparse-atomic-removed, uuid-near-miss, moment-iso8601, email-owasp, ipv4-owasp, us-zip-owasp, winpath-near-miss.
- 3 of those 10 start with an unbounded repeat (HAND-WORKED from the pattern text): moment-iso8601 `^\s*`, email-owasp `^[…]+`, email-nested-plus `^([…]+)+`.
- The other 7 start with a bounded prefix: a literal, a `{n}` count, or `[A-Za-z]:`.
- trim-nested-star has no required byte. It belongs to the class only through the end-reject half.

**Fix shapes, each checked against the mechanism it relies on (HAND-WORKED; NO BUILD GO, so none was built):**

1. **Lazy presence check.** Keep the attempt. Once the attempt has consumed K bytes and its state is still live, run the declined required-byte or run check over `[scan_position, n)`. A miss returns NOMATCH.
   - Why it works: §2.29¶9's answer-identity argument already covers an emitted check ("the check could only return no-match where the engine below it then returns no-match within the same budget"). Starting it later narrows its window to bytes the attempt has not read. That is sound because the required byte must occur at or after the attempt's current position, since the attempt has consumed only the bytes before it.
   - Cost: at most attempt(K) + memchr(rest). It never loses more than K bytes of attempt to the twin's unconditional form, and it never costs the 356 ns / 7.6 us the unconditional form costs on subjects that die at byte 0.
   - K is a cut-over constant. By the house rule on suspect tuning constants, it must be derived or measured, not picked.
2. **End reject for end-pinned class S.** For a pattern that is both `^`-anchored and end-pinned (the `end_pin` fact already exists and is read by rev-end's R1), the reverse machine walked from `n` (and from `n-1` before a final newline) proves NOMATCH the moment it dies before reaching position 0.
   - Why it works: it is rev-end's own exactness argument (revend.md §3.1), with the admissible start set narrowed to {0}.
   - Missing today: the attempt route builds no reverse machine (R2).
   - Cost: it only helps where the subject's tail dies quickly. On email-owasp both directions are O(n) (HAND-WORKED above), so shape 1 is needed there. The two shapes are complementary: shape 2 covers trim-nested-star, which has no required byte.
3. **Scan edge on attempt-route self-loops.** The axis declines on the premise that label dispatch is free. Measured on the same box: the goto self-loop costs 9.0 instr/B, 1.37-1.40 cyc/B, against the table scan edge's 6.0 instr/B, 1.04 cyc/B. This is a modest constant factor and secondary to shapes 1 and 2.

**What it would take:** a design round on the `one-attempt` row (§2.29) and on R2 of rev-end, with these three bench cells and email-nested-plus as the witnesses. The hand-twin diffs under `tailcomp_evidence/` show the end state.

### Class B: headroom on the tail family (P)

The SIMD loop form of the scan edge is named and not built (emit_dfa.c axis I; [OPT-SIMD]). RUN: the AVX2 hand twin gives x12 on the 60k matching body with identical answers. [OPT-SIMD] is gated off by default, and Frank's 2026-09-03 sequencing ruling puts SIMD last. No new row is needed. These cells are a measured witness for it.

## Inherent or not comparable

- **Class A, Vectorscan at boolean grain.** The bench's throughput regime is find-all with spans. Vectorscan no-SOM answers only whether a match exists and stops at its first match end (testees/vectorscan/CLAUDE.md; record header `grain: boolean`). To match it, pcrec would have to give up:
  - the match START (O(1) for `\w+\z` against 61,440 bytes);
  - leftmost-first semantics;
  - enumerating matches: `keyword-prefix-order` has 4,984 of them in one subject and Vectorscan reads up to the first.

  With start-of-match on, Vectorscan is x6.1 slower than pcrec on the matching 60k bodies (O-97 (e), budu). Every ratio in the x_best column against Vectorscan should be read as a capability contrast, not a speed loss.
- **Class D, the size cap.** A hybrid that is 9.5% over the default 1 MB emitted cap is dropped by the documented ladder. The cost is that the caps arm runs the plain VM. Matching Rust needs either a raised cap (the caller's `--max-emit-bytes`, the bench's `bigcap` arm) or a smaller hybrid for this alternation. Neither was measured here.
- **Not comparable:** RE2 on `tail-space-eol` × t-trim-match-60k answers [61325,61440) because its `\s` excludes `\v`. The bench marked it wrong, so RE2 is excluded from that cell.

**Gaps (bench inbox asks for the manager, per the STOP RULE; nothing was run against competitors here):**
1. The competitor numbers are from 2026-10-19/20, against pcrec 6a59f8296 on 2026-12-09. There is no same-window competitor run on the current pin.
2. There is no Vectorscan WITH start-of-match on ryzen7700x (only budu, 2026-10-09).
3. There is no `pcrec-auto-bigcap` capability record on ryzen7700x, which would settle class D's cell.
4. There is no pcre2-dfa record on ryzen7700x.
5. email-nested-plus's throughput cell is dropped for give-ups (11-24 report's `dropped_triples`), so class C's fourth sibling has no number.

## STATE AT HANDOFF

OWED: none

- Branch lane/tailcomp, committed. The report is this file. The evidence in `docs/dev/lanes/tailcomp_evidence/`:
  - scripts: `population.py`, `population2.py`, `subject_gap.py`, `persub.py`, `drv.c`, `ctr.sh`, `build_cell.sh`, `build_many.sh`, `build_simd.sh`, `stamp_sweep.sh`;
  - population output: `population_large.tsv`;
  - hand-twin diffs: `twin_tail_word_eoz_avx2.diff`, `twin_wild-datetime-moment-iso8601_reqbyte.diff`, `twin_wild-validator-email-owasp_reqbyte.diff`;
  - counter output: `counters.txt`.
- Box work: done by about 11:00 EST. Two `scripts/boxlock run` sweeps (stamps, artifact builds) and counter runs on core 15 at nice 19. Nothing is queued and no runs are owed.
- Rulings file: empty at every read; no R-n was applied (last applied: none).
- Not done:
  - class G cells are traced only to their route;
  - the lazy pre-check (fix shape 1) and the end reject (shape 2) are HAND-WORKED and not twinned;
  - the moment-iso8601 caps-versus-nocaps wall split in the bench (34.7 vs 68.4 us) is not explained, since counters show the two equal.

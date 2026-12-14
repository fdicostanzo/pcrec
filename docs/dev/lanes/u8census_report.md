# u8census: [UTF8-RATE] fail-fast census (lane u8census, 2026-12-14, sonnet)

## Question

Under `-e utf8` the default analysis serves no byte-rate (`RX_FINDINGS "byte-rate=none"`; K189). How many `-e utf8` compiles would CHANGE the byte(s) they scan for (pcrec's own choices: required byte, REQ_RUN position, prefilter kind and byte; AND the kit's `kit_byte_rate` choices) if utf8 had a byte-rate table? Census only: no design, no build.

## Method

SCRATCH PROTOTYPE, built in this worktree, reverted before the commit (a ~20-line patch to `find_derive_byte_rate_status`, src/core/findings.c). When no block answers `byte-rate` for `utf8` and env `U8CENSUS_COUNTS` names a file of 256 counts, it normalizes them through the shipped `pcrec_find_normalize` and serves them as the rate, with a stub provenance block. Nothing else changes, so pcrec's readers (`pcrec_find_byte_rate`, 7 call sites) AND the kit (its analysis offer, `pcrec_find_offer`, memfn_sites.c:356 -> `kit_byte_rate`, memfn/src/presence.c:47) read the table through the one accessor. The kit therefore moves with no kit edit (D157 holds: it is a fact).

Fidelity check: with the env var unset the patched build's emitted C is byte-identical to a `git archive HEAD` build on 20 patterns x {default, `--harness=product`} = 40/40 (the selection rule is not re-implemented; the real compiler runs).

Premise test: passes. `(?<=é)x -e utf8` shows `byte-rate=none`; under the product lever (`pcrec-harness --harness=product`, the U3-flip route) the restart loop is `memchr(..., 195)` (0xC3) after a 'x' (120) entry handoff, exactly K189. Under the DEFAULT route today it scans 'x' (VM hybrid).

Population: scripts/cls_identity.py `build_population` (the corpus as written, the corpus widened over features, pcrec-bench's 428 patterns read-only, `\p{X}` shapes, witnesses), filtered to `utf8`: 14,821 triples, 13,157 compile; each compiled under 5 tables x 2 routes (default `build/pcrec`; product lever) = about 148k compiles, run under `boxlock run --label u8census-sweep`. A "mover" is a compile whose emitted C differs from the reference in a choice-bearing stamp (`RX_REQ_BYTE`, `RX_REQ_RUN`/`REQ_WHY`, `REQ_HANDOFF`, `DFA_PREFILTER`, `VM_PREFILTER`, `VM_START_SCAN`, `DFA_PREFILTER_OFFSETS`, `MEMFN_FORMS`) or in a `memchr(...)` literal byte (own = outside `rx_mf*`; kit = on a line from the kit). Text-only differences (the findings stamp/digest itself) are not movers. Scripts: docs/dev/lanes/u8census_evidence/{mktables,sweep,analyze}.py; the summary output is analysis.txt there. Counts of compiles that succeed differ by 19 between two sweeps (a load-time timeout); order of magnitude unaffected.

Population that a rate would decide: every utf8 compile consults the rate and gets none (13,157/13,157 carry `byte-rate=none`), so "consulted" does not discriminate; the movers below are the measure.

Two comparisons, because the fallback today is cardinality (uniform), not the ASCII prior: (a) vs BASE (today), and (b) vs T0, a control that serves only the shipped byte prior (ASCII half; non-ASCII bytes at the floor). (b) isolates what the UTF-8 lead-byte mass adds beyond merely serving any rate.

## Candidate tables

All: ASCII bytes keep the shipped `default` freq prior (`pcrec_find_tbl_counts_0`), scaled to 90%; non-ASCII mass 10% of code points, each assigned non-ASCII code point (UnicodeData.txt 16.0.0, surrogates and private use excluded; 154,935 cps, 331 blocks) credits every byte of its UTF-8 form (the shipped `encode-utf8` derivation's arithmetic: lead byte and each continuation byte get the cp's count). Official UCD only (third_party/ucd-16.0.0); no harvested text.
- T0 (control): no non-ASCII mass. Assumes nothing about non-ASCII; 0xC3 and 'x' sit at floor and 0.10%.
- T1: every assigned code point weighs the same. Assumes text is uniform over the repertoire; so CJK and supplementary planes dominate (0xF0 = 5.1%) and 0xC3 = 0.003%, rarer than 'x' (0.071%).
- T2: every BLOCK weighs the same, spread over its assigned cps (331 blocks). 0xC3 = 0.012%, still rarer than 'x'.
- T3: block-uniform over a fixed list of 18 common-text blocks with weights (Latin-1 Supplement, Latin Ext-A, General Punctuation 5; Cyrillic, CJK Unified, Latin Ext-B... 1-3; see mktables.py COMMON); all other blocks at the floor. The weights are my invention to encode "Latin/common blocks frequent"; they are a tuning constant, not data. 0xC3 = 0.54%, 'x' 0.078%.

## Movers

Compiles ok: default route 13,157 (as-written corpus 1,052; widened corpus 9,199; bench 616; `\p` shapes 2,258; witnesses 32). Choice-bearing movers (analysis.txt has both routes and every kind; default route shown):

| table | vs BASE (today) | lead-byte-involved | kit-side | vs T0 (UTF-8 mass alone) | lead-involved | kit-side |
|---|---|---|---|---|---|---|
| T0 | 2,034 (15.5%) | 323 | 621 | - | - | - |
| T1 | 2,093 (15.9%) | 456 | 671 | 536 (4.1%) | 457 | 241 |
| T2 | 2,040 (15.5%) | 410 | 627 | 490 (3.7%) | 422 | 197 |
| T3 | 1,999 (15.2%) | 366 | 627 | 534 (4.1%) | 432 | 196 |

The product route is within 5% of these (T3 vs BASE 2,091; vs T0 542; kit-side 791/207). By kind under T3 vs BASE: req_byte 1,433, req_run 1,481, own memchr byte 1,247, prefilter kind 661, kit memchr byte 627. By population, T3 vs T0: as-written corpus 87 of 1,052 (8.3%), bench 38 of 616 (6.2%), `\p` shapes 272 of 2,258, widened corpus 127, witnesses 10 of 32. Read the numbers in two bands: about 2,000 movers come from serving ANY rate where today's fallback is cardinality (T0 alone moves 2,034: ASCII-only patterns change their rarest-byte pick); about 500 more (T0 -> T1/T2/T3) are the UTF-8 mass itself, and 430-460 of them involve a byte >= 0x80 changing.

K189 witness `(?<=é)x`, scan bytes (own memchr; handoff 'x' = H):

| table | default route | product lever |
|---|---|---|
| BASE (today) | 120 | H(120) then 195 (K189) |
| T0, T1, T2 | 120 | 195 only: the entry handoff DROPPED (T0, an ASCII-only prior, makes it worse) |
| T3 | 120 | H(120), then 120: FIXED |

So T1/T2, the "mass by code point or by block" tables, do not fix K189; only a table that rates the Latin-1 lead byte above 'x' does, and that is T3's invented weights (a tuning-constant risk, memory pcrec-suspect-tuning-constants).

Representative movers (default route unless noted; T3 vs T0, old -> new; full list by `analyze.py --list T3 default N T0`):

| pattern (-e utf8) | what moves |
|---|---|
| `(?:😀\|😁)` | REQ_BYTE 152 -> 240; REQ_RUN `f09f9880@2` -> `@0`; kit memchr 152 -> 240 |
| `[\x{1f600}]` | REQ_BYTE 128 -> 240 (a continuation byte -> the lead); kit memchr 128 -> 240 |
| `\x{10FFFF}` | REQ_BYTE 191 -> 244; kit memchr 191 -> 244 |
| `ﬃ` | REQ_BYTE 131 -> 172; kit memchr 131 -> 172 |
| `😀+` | REQ_BYTE 128 -> 240; REQ_WHY emitted -> dominated; prefilter kind moves |
| `(日本)(?<=\1)x` (backrefs) | REQ_BYTE 172 -> 120 ('x'), REQ_RUN `@5` -> `@6`; own memchr 172 -> 120 |
| `(\x{e9})x++\1` | REQ_BYTE 169 -> 120; own memchr 169 -> 120 |
| `x[\x{e0}-\x{ff}]y` | REQ_BYTE 195 -> 120; own memchr 195 -> 120 |
| `a+\b\x{e9}` | REQ_RUN position `@1` -> `@2`; own memchr 195 -> 137,169 |
| `(?x)a　b` | REQ_BYTE 128 -> 98 ('b'); kit memchr 128 -> 98 |
| `\p{Block=Emoticons}` | REQ_BYTE 159 -> 240; prefilter kind moves |
| `\p{Join_Control}` | REQ_RUN `@1` -> `@2`; own memchr none -> 140,141; kit memchr moves |
| `[₠-€]+` | DFA_PREFILTER handoff -> run-pinned (offsets `0,1*`) |
| `(?<=é)x` product lever | own memchr 195 -> 120 (T3 only), see above |

Several of these are real improvements today (a continuation byte 0x80/0x98 chosen over a lead byte) and several are lateral. The census did not time anything, so it says WHICH choices move, not that each move is faster.

Does the kit's choice move? Yes, with no kit change: `kit_byte_rate` reads the analysis offer built from the same accessor, so 196-251 compiles (default route; 207-251 product) change a kit `memchr` byte, e.g. `ﬃ`, `\x{10FFFF}`, `(?x)a　b`.

## Verdict

MOVERS. About 500 compiles of 13,157 (3.7-4.1%; 8% of the as-written corpus, 6% of the bench patterns) change a scan byte or prefilter kind because of UTF-8 mass alone, over 2,000 (15%) if a rate of any kind is served; the kit's choices move in 200-250 of them. That justifies a design, with one caveat the census itself shows: a table of the obvious natural shapes (T1 uniform by code point, T2 uniform by block) leaves K189 UNFIXED and the ASCII-only prior (T0) makes the product-lever `(?<=é)x` worse, so the design cannot rest on "official Unicode counts" alone.

What a design would have to decide:
1. The weighting between code points: official data gives the REPERTOIRE (assigned counts, blocks, scripts), not USAGE; T1/T2 are repertoire-shaped and rate common Latin bytes rarer than 'x'. Either a usage-shaped assumption (T3-like weights, an invented constant) with a stated source, or a measured-usage block under the existing provenance rules (owner: official Unicode data only; mined corpora are counts only).
2. Where the fact lives: the shipped store already has a `cpfreq`/`encode-utf8` derivation (findings_table.inc `log`, `weblog`), so the natural form is a `default` cpfreq block serving `utf8`; ASCII half from the `default` freq block. The ASCII share (10% non-ASCII mass here) is a second constant.
3. The default's key: encoding utf8 only; `latin1` is not in scope; `--ucp` and `-i` fold effects on which bytes are tested are not modelled.
4. D157: pcrec hands the kit the table via the offer; no kit change was needed in the census, but a new default table changes the `byte-rate=` stamp digest of every utf8 artifact (an identity-gate re-pin, abi question per D207).
5. The ASCII-only half moves ~2,000 compiles, i.e. serving a utf8 rate is also a behaviour change for pure-ASCII patterns under `-e utf8` (their rarest-byte pick changes from cardinality to the byte prior); the minibench the owner expects has to cover both bands, and the `default` route (VM hybrid) was not the one K189 slows.
6. Timing was not measured.

## Checks run

Fidelity (40/40 byte-identical, table off, vs a HEAD build); premise test; the sweep (14,821 triples x 5 tables x 2 routes, exit 0, 29,6xx rows); both T-variants of the K189 witness read directly. The sweep script is the evidence; analysis.txt is its output. No `make test` (no src/ change is committed; `git status` clean of src/, cli/, lib/, memfn/src/).

## Owed runs

None.

## STATE AT HANDOFF

OWED: none

Last ruling applied: none (u8census_rulings.md empty at start, re-read before this report; no R-n). The prototype patch is reverted; scratch (tables, sweep.jsonl, sweep2.jsonl, a HEAD build) is under `$PCREC_TMPDIR/scratch/u8census/`. Plan row [UTF8-RATE] is untouched (manager to update with this verdict). Next, if designed: decide item 1 above first; it determines everything else.

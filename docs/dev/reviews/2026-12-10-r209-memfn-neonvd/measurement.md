# CRITIC measurement: r209 memfn-neonvd

## Findings


Method note: probes in measurement/ (p/b2.c, p/b3.c per-call; hex_neon.c, dig_neon.c = build/pcrec artifacts of the review tree
with section 3.3's text spliced by hand; drv.c = whole-search find-first over 1 MiB, 7 x >=30 ms, median). gcc-16 -O2 -march=armv8-a.
All timings on the Mac, load average 3.7-5.8 (uptime quoted below). K (witness length) = 31, the real sites' k. pcrec compiles used: 5.

### MEAS-1 (CONFIRMED, speed/design, G-3): the real site `\d{32}` LOSES 12-13 % whole-search in fail-at-first-byte regimes, and 6.3's rule cannot see it
Subject sentences: 6.3 "0 repeated LOSS ... verdict NO LOSS"; 10 item 1a "the near-miss regime (many calls that fail early) is where the
+0.56 ns/call fail0 cost could add up to a LOSS: C6-N's near-miss cells decide it"; c6_rule.md (adapted by name per 6.3): FLOOR_MIN 0.15,
POWER "admits a per-cell regression below FLOOR_MIN (15 %)".
Repro: `build/pcrec -p rx --emit-main --features all -fmemfn-simd=armv8-a --pattern '\d{32}'` (scan site, LO=1, K=31, header
"Pattern: \d{32}"); splice 3.3's block (digit bitmap) into rx_mf1_vs0 -> dig_neon.c; drv.c `rand` (cards.py's `random` regime: uniform
random bytes) and `eng` (plain text with a few digits). Build as -Dmain=genmain, link drv.c.
Observed (ns/B, median of 7, load 3.7-4.0): rand  H64/V-body 0.640, 0.641, 0.640 | NEON 0.721, 0.747, 0.722 (+12.7 %); eng 0.733, 0.779 |
NEON 0.822, 0.862 (+12 %). shrn reduction is the same (0.723): the cost is not the reduction. ~41k digit-first positions per MiB in
`rand` -> about +2.1 ns per span call, 4x the +0.56 of 13 item 2. Where the scalar chain fails on byte 1 every time it is a predicted
early exit; the NEON block pays its full ~32-instruction path. Where failing depth varies (dlog, nmi_short at `\d{32}`) NEON WINS 4-12 %.
Expected by the design: "near-miss regime decides it". Got: the cell that loses is `random` (and any fail0-dominated text) at the scan
site, a regime the 6.3 text does not name, and its 12-13 % sits under the 15 % floor, so the rule reads TIE and the card says NO LOSS
while a real site is 12 % slower. Window site hex32 in the same regimes: rand 0.116 vs 0.115, eng 0.385 vs 0.297 (NEON wins), so the loss is
scan-site-shaped (first span byte is c+1 after a one-byte scan test).
Fix shape: (a) state the card's power honestly in 6.3 (it cannot decide a < 15 % regression; 10 item 1a says it "decides"); (b) either a
tighter FLOOR for the scan-site random cell (NEON's launch spread here is < 1 %) or a named report line "per-cell ratio, always printed";
(c) the contingent scalar first-byte pre-test (6.3) is the arm that would fix it - say its TRIGGER is a ratio > 1.05 at a real site, not a
standing LOSS. Class: acceptance rule power vs the named risk (D155 item 2: "a loss anywhere blocks"). Sibling sites: the same rule
text gates x86 C6 (accepted there); not a defect of the x86 verdict, but NEON's risk is a first-byte exit the rule can only see at > 15 %.
Blast radius: G-3 verdict; the level ships CANDIDATE behind OFF either way.

### MEAS-2 (CONFIRMED, design/measurement): the per-call probe numbers behind 3.1/3.2/3.4/13 are harness-bound; the "+0.56 ns fail0" does not reproduce
13 item 2 / 6.3: "1.30 vs 0.74 ns at K 31" (neon vs scalar fail0). Repro from 3.3's text, K 31, hex, gcc-16 -O2 -march=armv8-a, independent
calls at successive positions, empty asm on c, 7 x 20 ms median, load 5.1-5.8: pass 1.29 vs 12.28; fail0 0.703 vs 0.643 (+0.06, not +0.56);
eng 0.703 vs 3.45; with both functions noinline: fail0 1.287 vs 1.288 (equal) and pass 1.50 vs 12.9. The subject's 1.30 neon is the
no-inline floor (my 1.287) beside a scalar at the inlined floor (0.74 vs my 0.64): SUSPECTED cause is mixed inlining of the two arms in the
probe (confirm: probe source is denied; whoever owns it checks `objdump` of the fail0 loop). Whole-search (MEAS-1) shows the true
effect is neither number: hex32 window site ~0 or a win, \d{32} scan site +2 ns/call. Effect: every probe-decided choice (3.1's 14-20 %,
3.2 MEASURED-EQUAL, 3.4 B=16, 4.4 "no reason to narrow") rests on a regime the probe's own independent-call harness cannot fix, and
6.3 names the wrong number as the risk. 13 item 2 says "directional" - but 3.2's and 9's labels (MEASURED-EQUAL, MEASURED) read as
decided. Effort small (re-run in whole-search form). Severity: design.

### MEAS-3 (CONFIRMED, doc/design): 6.3's "risk cell is NEAR-MISS" names cells that do not exist at the real sites
6.3 inherits C6's cuts: "near-miss at window k <= 32 N/A by construction" (c6_rule.md N/A clause: "the probe lands on each record's miss
byte"), near-miss-in is built at window sites only (cards.py regimes_of), and not-warm / short-subject are VOID BY METHOD. So at the real
sites the fail0-dominated cells are `random` (and `miss-heavy` where the set bytes occur), not near-miss; at the scan site c6_dig32 the
plain near-miss ends in a late failure (NEON wins). The regime closest to real logs (short-subject) is untimed. 10 item 1a and 6.3 should
name `random`/`miss-heavy` per real site and say which cells are N/A (the instrumented-build N/A count prints it; ask `cards.py dry`
for a per-cell call count and failing-depth histogram: today it prints calls only). Fix: wording + a failing-depth histogram in the
RECORD so 'near-miss' is read by depth, not by name.

### MEAS-4 (CONFIRMED, design): 6.2's arms - axes per arm, and "CURRENT best scalar layer"
| arm | vs V-N it changes | readable alone? |
|---|---|---|
| V-body (--memfn=<deny>) | text only: no block fns, no `<arm_neon.h>`, selector calls __body (5 deny row) | yes: V-N vs V-body is the clean one-axis reading |
| H64 (no-span-vector) | text + the wrapper (un-wrap) + TU: two axes | only with V-body beside it (V-body vs H64 isolates the wrapper); that comparison is NOT one of the rule's two comparisons |
| H64.b | H64 + layout pool | A/A of H64 only; V-body has no A/A |
| V-off / H64-off | layer: but V-N does not exist at -fno-memfn-simd | "reported" only; 6.3 says "per (card, layer): 0 repeated LOSS of V-N" - at layer off there is no V-N, the reading is wrapper-vs-H64 |
| V-N-clang | compiler (+ the pool's odd alignment variant) | reference arm unstated: vs H64 under clang? vs V-N gcc? as written it moves two axes |
D147 "current best scalar layer" = the SIMD-off layer (D147 item 1-2: "The SIMD-off profile/axis runs the CURRENT scalar layer"). 6.2 defines it
as, per cell, "the faster of V-body and H64" (on layer): a post-hoc minimum of two noisy medians, unreplicated, not a rule comparison (the rule
re-times only non-TIE readings of V vs H64 and H64.b vs H64), biasing the reference low (LOSS likelier, the safe side, but unspecified: which
arm do the RE-TIME and the A/A attach to?). Because armv8-a's SIMD-on and SIMD-off compiles differ only in text, V-body(on) == V-off and
H64(on) == H64-off by construction (G-5): in my whole-search runs `on`(V-body) and h64 artifacts timed identical (0.3882/0.3855, 0.1160/0.1161,
4.847/4.855), so four of the six arms time two texts. Fix: rule the reference as ONE named arm (H64, with V-body as a checked A/A),
drop the off arms or label them identity checks; state V-N-clang's reference. Effort small. Severity: design.

### MEAS-5 (CONFIRMED by reading, design): F2-N shares a source with what it controls
6.4: "On the Mac the shipped text IS what C6-N times (one binary, one pcrec), so F2-N checks the card's build path". cards.py `artifact()`
(base 363235e87:memfn/tests/span_forms/cards.py:738) compiles with `--features all` plus a per-pattern `--window-search-width` and
layer flags; the "shipped -fmemfn-simd=armv8-a artifact" is a different command line. F2 on x86 compared against job 710's foreign
harness; here both sides come from the same pcrec and the same function, so F2-N can only catch compile-flag drift between two
cards.py calls and cannot catch a text defect (check that shares its source with what it controls, guide learnings 3). Fix: define the
shipped side by an independent command (the CLI with only `-fmemfn-simd=armv8-a` and the bench's flags) and say F2-N's population is
"cards.py vs the bench's own command line".

### MEAS-6 (CONFIRMED, doc): constants labels (D149)
- 3.4 labels B = 16 "DERIVED: B = vw". 13 item 2 measured 2- and 4-register blocks 15-25 % faster at K >= 64 pass (K 256 13.3/11.5 vs 15.6;
  K 1000 52.9/46.4 vs 61.6), and fail0 / pass only: the `uniform` columns for bm32/bm64 are absent from the 13 table, so "the trade flips
  with the regime" rests on two of the three regimes. The decision (B=16 only, filed with a trigger) is sound for K=31 sites; the LABEL
  should be CHOSEN (a measured alternative was declined for the real sites), not DERIVED, per D149.
- 3.1's 14-20 % (nib vs bm) is the pass regime only (nib has no uniform/fail0 column); its whole-search effect at a real site is bounded by the
  pass fraction (hit-dense only). Fine as a form choice, but it is "MEASURED directional" and 9 says "MEASURED".
- 3.2 MEASURED-EQUAL: I re-measured whole-search at both real shapes: HELD (see PROBED-AND-HELD).

### MEAS-7 (SUSPECTED, speed/doc): P/E cores - the DARWIN clause treats E-core as noise; a whole run on E-cores is not caught by A/A
Measured with `taskpolicy -b` (background QoS, lands on Icestorm): neon eng 0.56-0.65 ns/B vs P 0.297; H64 0.76-0.97 vs P 0.385: 2.1-3.3x slower,
within-launch spread 20-40 % (P: < 1 %). NEON still wins on E (3 of 3 pairs at hex32; nmi 3.4 vs 14). So the lottery is a launch-level outlier the
median-of-5 and the middle-three spread absorb up to 2 of 5. What it does NOT catch: a run whose launches ALL inherit one QoS (launched from a
background-QoS lane / a throttled shell): every arm lands on E-cores together, A/A ties, the verdict silently reads Icestorm. Confirm: run
cards.py's launcher under `taskpolicy -b` and compare. Fix: record `taskpolicy`/QoS class and the per-launch core class (or ns/B vs the warm-up
spin's rate) in the RECORD header; refuse a run whose spin rate is < 0.7x the box's P-core reference.

### MEAS-8 (CONFIRMED by reading, design): 8 independence - G1/G2/G2-N held; one residual
G2-V (python `re` on a class string the file WRITES, line 21-23; k from span_ksource, an independent reader of the loop text) is independent of
the kit's set; but its unit check reads "the kit's own numbers ... the kit's __w32 text" (g2_vspan.py:301), hard-wired to x86 text: N3 must
re-key it to the arm64 stamp or the arm64 case reads nothing (the "no V text" bad() at :285 fires, so it fails loudly: acceptable).
G1 population from pcrec's diff and G2-N D27: independent. No finding beyond MEAS-5.

## PROBED-AND-HELD
- 3.2 MEASURED-EQUAL (minv vs shrn): whole-search, hex32 window site: eng 0.2971/0.2969 and 0.2971/0.2980, nmi 1.489/1.484 and 1.493/1.483,
  nmi_short 0.522/0.522, rand 0.1151/0.1153 (K=31, 2 rounds each); \d{32} scan site rand 0.722/0.723, eng 0.822/0.823: equal within 1 %. HELD (12 pairs).
- 3.3 text compiles with gcc-16 -O2 -march=armv8-a and agrees with the scalar chain at all 4096 positions in 5 regimes (b2.c verifies, 0 mismatch; K=31).
- Whole-search WINS at the window site hex32 (K 31): eng -23 %, nmi -69 %, nmi_short -44 %, rand/hexonly tie; scan site dlog -13 %, nmi_short -8 %.
- The 4-launch outlier / middle-three spread: read c6_rule.md UNIT; 'on' vs h64 artifacts time identical (0.3882/0.3855 etc.), so A/A noise on this box was < 1 % at P-cores, load 3.7-5.8.
- Box note: `\b[0-9a-f]{32}\b` needs `--features all` (cards.py passes it); without it pcrec says "\b requires module 'assertions'".
- Not reached: Apple clang whole-search; F2-N on the real card; the 16-bit/uniform columns for bm32/bm64.

CRITIC COMPLETE

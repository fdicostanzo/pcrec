# structure critic, r313 pairprice (code)

Verdict: the shape is right and the cost is bounded. No new loop, no new asymptotic order; compile CPU FALLS (x0.56 to x0.94), all of it from the two rewritten helpers. No answer finding. Paths are relative to R/subject.

## Findings

### STRUCTURE-1. CONFIRMED. A moved reader that should not have moved: the AVX2 filter's second position (`vrun_kb`)
- Severity: speed (opt-in SIMD only, rates needed). Effort: small. Blast radius: `vrun-w32` artifacts under `-fmemfn-simd=x86-64-v3` whose run holds a pair.
- Where: memfn/src/vrun.c:245 `vrun_kb` takes the first `rank_pos[]` entry other than KA; memfn/src/window_legacy.c:99 `run_rank` now orders that list by `kit_find_cost`.
- Why it is wrong there: "a pair is two searches" is true of the scalar two-stream find. In this row a position is ONE masked compare ANDed into the block's mask; a pair costs one extra vector AND, not a second search. What decides there is how often the filter passes, which is the RATE. vrun.c:43 still says "ordered by pcrec's prior rate, rarest first", which is now false.
- Input: `R/pk diff base subject -fmemfn-simd=x86-64-v3 -- '(?i:z)(?i:k)b'` (also with `--engine=vm`; also `(?i:q)b(?i:k)`).
- Observed: the second filter byte goes from `k|K` (0x4b under 0xdf, 5,665 ppm) to `b` (9,886 ppm), the commoner one. KA (`z|Z`) is unchanged.
- Cost, instructions a byte, base / subject / deny (`pk cost`, same flag):

| pattern | english | csource | apache | synthlog |
|---|---|---|---|---|
| `(?i:z)(?i:k)b` | 0.376 / 0.376 / 0.376 | 0.375 / 0.375 / 0.375 | - | - |
| `(?i:q)b(?i:k)` | 0.408 / 0.345 / 0.408 | 0.406 / 0.344 / 0.406 | - | - |
| `(?i:y)(?i:r)e` | 0.376 / 0.385 / 0.376 | 0.375 / 0.386 / 0.375 | 0.375 / 0.378 / 0.375 | 0.375 / 0.375 / 0.375 |

  So on real text it is a wash: -15% to +3%. Built texts swing either way: `the zoo zxb Zab and ` repeated 0.375 -> 1.275, `the zoo zkx Zka and ` 1.275 -> 0.375.
- The sweep's `byte-simd` arm cannot see this: it passes a bare `-fmemfn-simd`, whose host default is `x86-64` (w16), and w16 reads one position only. Its 16 movers equal the plain `byte` arm's 16.
- Fix: either pick KB by least `rank_ppm` (already in the reply and read by no row; ties as listed), or keep it and say so. In both cases correct vrun.c:43 and record it, since the design's PAIR section lists what moves and does not name this reader. SIMD is off by default and the last lever (D210), so this need not hold the landing; the false comment should be fixed with it.

### STRUCTURE-2. CONFIRMED (by reading). The window's candidate trace no longer determines the stop it traces, and the mass it prints is computed for the trace alone
- Severity: maintenance / doc. Effort: small. Blast radius: kit, MF_TRACE builds and one loop.
- memfn/src/window_stop.c:174 prices each candidate anew. `wf_pos.mass` (computed for every present position in every build, memfn/src/window_cands.c:155) lost its last deciding reader: the only one left is the trace, window_decide.c:35.
- memfn/docs/trace_format.md:133 promises "two decisions with equal records pick the same stop". `[0-9]e` with and without `--memfn=no-pair-price` has the same members and mass in every record and a different stop (`R/pk stamps`: 15e44e8020 against 80925e6568, `memchr` for 101 only in the first). The same file still says A-mass breaks a MASS tie.
- memfn/src/window.h:90 calls the field "PICK's position mass", now false.
- Fix: replace `wf_pos.mass` by `cost`, filled once in `cands` at the site's price, read by A-mass and printed beside `members` (or print `price`). That removes the second computation, restores the promise and makes `a_mass_choose` smaller than it is now.

### STRUCTURE-3. CONFIRMED (by reading). The price itself is stated twice, though the comments say the kit is asked for it
- Severity: design. Effort: small. Blast radius: one kit function and one caller.
- memfn/src/kit_pos.c:146 has `denied ? 1 : 2`; src/gen/memfn_sites.c:501 has it again. The kit answers only "denied or not"; pcrec presumes the 2. src/core/internal.h:4927 says "the kit's own answer" and :9262 "Asks the kit what it counts a pair of bytes at". It does not.
- Consequence: the kit alone moving to 3 (the design priced 3 and 4) leaves pcrec's estimate at 2, silently, which is the parting the design says one price prevents.
- The product is also written twice (kit_pos.c:141, src/core/findings.c:663). That copy is the ruled ESTIMATE (design, "Who owns it") and is not reopened here. The constant need not be a copy.
- Fix: export the answer, not the switch: `int mf_pair_price(const char *opts)` returning 1 or 2, called by `kit_find_price` and by `pcrec_memfn_price_derive`. It also drops the "-1, no such row" path and its internal error. This changes R-60's wording (`mf_opt_denied`), so it is main's to rule; the design's reason for the function ("the kit answers and pcrec copies nothing") argues for it.

### STRUCTURE-4. CONFIRMED (by reading). Texts that still state the old rule
- Severity: doc; the first two reach a user. Effort: small.

| file:line | says | now |
|---|---|---|
| memfn/src/options.def:98, docs/spec/registry.md:177 (`pres-set-lead`) | a member "strictly rarer than the run's scan member" leads | cheaper to search for: `b` (9,886) can lead a scan of `k` or `K` (5,665 together) |
| src/gen/emit_dfa.c:12151 (`set-leads` row's `.desc`) | "strictly rarer" | the same |
| memfn/include/memfn.h:1827, :2058 | "least-mass position of all of it"; "STRICTLY rarer" | least cost |
| memfn/src/finder.c:101, :367; memfn/src/presence.c:17 | "strictly rarer" | the same |
| memfn/src/window_legacy.c:196-199 | "least mass first", "least-mass position" (the comment of `run_rank`, 100 lines up, was updated) | least cost |
| memfn/src/vrun.c:43 | "rarest first" | STRUCTURE-1 |
| src/gen/emit_dfa.c:1711 | an argument resting on "strictly rarer ... so it is none of the run's bytes" | still holds, for another reason: an exact run position holding that byte would cost the same as the byte, so it could not cost more than the scan. State that reason |
| src/facts/req.c:539 | "a position of the LEAST mass" | least cost |

  docs/spec/tuning.md §2.40 was corrected in the body but keeps "the set's pick is strictly rarer than the run's scan member" just before the corrected sentence.

### STRUCTURE-5. CONFIRMED (by reading). pcrec's names say mass where the value is now a cost
- Severity: maintenance. Effort: small, mechanical.
- `pcrec_find_pos_mass`, `rn_scan_mass`, `RnPosRow.mass`, `rn_rarer` return or compare rate times members. The kit side renamed in this commit (`kit_member.mass` to `cost`, `scan_mass` to `scan_cost`), so the two halves of one rule now use the same word for different things. `pcrec_find_set_mass`, next to it in findings.h, IS a mass.
- Fix: `pcrec_find_pos_cost`, `rn_scan_cost`, `.cost`. S4892's description names `rn_scan_mass`; check its anchor.

### STRUCTURE-6. Design remark: `int price` as the carrier
- Severity: maintenance. Effort: medium. Not a landing condition.
- It is a yes/no written as 1 or 2, threaded through four pcrec signatures (`pcrec_find_pos_mass`, `pcrec_find_pos_pick`, `pcrec_find_run_scan_index`, `pcrec_run_scan_index`), two structs (`ReqWalkParams`, `RbWalk`) and two kit signatures plus `kit_run_opts`. In pcrec it always travels beside `rate`, from the same `cx`.
- Two neighbouring ints of one type at a call (`..., 0, price`: `rightmost`, then `price`) compile if swapped.
- SPAN is the next unit over the same estimate and adds readers. The natural moment to make `rate` + `price` one value (`FindPrior`) is there, not here.
- `1 + (k-1)*(price-1)` equals `price == 1 ? m : m * k` at both legal values. The longer form earns its place only if 3 is ever wanted (plants X9 and X10 use it); as shipped, `m * k` says the rule in the words of the design.

### STRUCTURE-7. The two helper rewrites are equivalent, not needed by the price, and the best thing in the commit
- Severity: none (maintenance: unnamed scope). Effort: one sentence.
- Without them the price costs +0.06% to +2.5% compile CPU; with them it costs +0.01% to +0.45% and the whole compile drops 20% to 45% (table below). So the comment "every pick asks this of every position" is not the reason: BASE already paid it.
- Ask: name the change in the commit message or CHANGELOG as its own speed-up, so a bisect finds it. Splitting the commit is not worth it.

## GENERAL FORM PLUS UNLOCKS
- Form: `cost(set) = scan(form) + rate(set) x hit(form)`, where `form` is what the finder will emit: one byte, two streams, table walk. A walk's `scan` is paid per subject byte whatever the rate, and that is the term today's product lacks.
- The table exists in part: memfn/src/plan_cost.def has C_MEMCHR 6 and C_BITMAP 116 (1/100 cycle a byte). `a_parked_choose` (window_stop.c:53) already uses them, and prices a pair there as a WALK, so the kit holds two prices for a pair today.
- What it would unlock, measured (`pk cost`, english / csource, instructions a byte; base = subject = deny):

| pattern | searches for | cost | the same shape on the byte |
|---|---|---|---|
| `[\|&;]n` | the class, by table walk | 13.02 / 13.02 | `[0-9]n`: 1.91 / 1.61 |
| `[qxz]e` | the class | 11.04 / 11.02 | `[0-9]e`: 3.34 / 2.67 |
| `[\x01-\x08]y` | the class | 8.00 / 8.00 | under 0.7 (design) |

  So a rare class of three or more beside a common byte pays about 3 to 8 times what the byte would. Not a regression, and ruled out of this unit (D77, R-60).
- A cheaper half-step: rank sets of three or more after every one- and two-byte position, unless that position is above a density bound. It needs one constant, which HORS_MIN's card could supply.
- Trigger: R-60 says "a real pattern whose window stops on a class beside a single byte". `[|&;]n` has a shell-operator shape but I wrote it, so it does NOT fire the trigger. Suggested: count it once, over the corpus and bench patterns, from the WCAND records (`key=1 members>=3` beside a `stop_ok=1 members=1`). It needs no new code and turns the trigger into a number.

## PROBED-AND-HELD

**Bounds, from the code.** n = positions of one run, at most 32 (PCREC_WSTMT_POS, src/gen/memfn_sites.h:200).

| loop or caller | bound | against BASE |
|---|---|---|
| `kit_find_cost` (kit_pos.c:137) | one count + one mass of 32 bytes | new count only |
| `kit_run_member` (kit_pos.c:86) | n costs | same calls |
| `run_rank` (window_legacy.c:99) | n asks of n costs, at most 1,024 | same order |
| `a_mass_choose` in-run loop (window_stop.c:159) | at most n asks, stops at the first stop candidate | same; the option string is now read twice an ask, was once |
| `a_mass_choose` candidates (window_stop.c:167) | one cost a position | was a stored mass (STRUCTURE-2) |
| `pcrec_find_pos_mass` in the walk (req.c:408) | once per distinct set, by the position table | same |
| `pcrec_memfn_price_derive` (compile.c:3579) | one table lookup + one string read an attempt | new, constant |

**Compile CPU**, `perf stat -e instructions:u`, 26 patterns x 3 arms (byte, utf8, vm), 156 compiles, longest pattern 1,535 bytes. SUBJECT/BASE:

| family (sizes) | byte | utf8 | vm |
|---|---|---|---|
| everyday `\b[a-z]+@[a-z]+\.(?:com\|org)\b` | 0.809 | 0.796 | 0.941 |
| caseless word, 8 to 256 letters | 0.80 to 0.56 | 0.72 to 0.58 | 0.84 to 0.70 |
| `[aA]b` x 8 to 128 | 0.70 to 0.60 | 0.71 to 0.61 | 0.76 to 0.70 |
| `[0-9]e` chain x 8 to 64 | 0.71 to 0.61 | 0.71 to 0.62 | 0.80 to 0.75 |
| alternation of 16 to 128 caseless runs | 0.72 to 0.74 | 0.72 to 0.73 | 0.86 to 0.93 |
| lookbehind, 8 to 32 letters | 0.92 to 0.93 | 0.92 to 0.93 | 0.81 to 0.69 |
| 4 to 16 runs apart by `.*` | 0.66 to 0.83 | 0.73 to 0.81 | 0.76 to 0.92 |

No family's ratio passes 0.94 and none grows faster than BASE. Two of the 78 pairs differ in C (4 runs apart by `.*`, byte and vm); the other 76 are identical, so those ratios are compiler work alone.

**Which part is the helpers** (instructions, millions; compilers linked from the subject's or base's own libpcrec.a with only kit_pos.c swapped; same C from all five):

| pattern | BASE | BASE + new helpers | SUBJECT + old helpers | SUBJECT + old count only | SUBJECT |
|---|---|---|---|---|---|
| everyday | 49.51 | 39.65 | 49.54 | 42.90 | 39.65 |
| 41 caseless letters | 175.71 | 95.77 | 179.06 | 121.15 | 96.20 |
| 15 caseless letters | 29.34 | 20.51 | 30.08 | 23.53 | 20.60 |

**Equivalence of the rewrites.** Old and new `kit_pos_count` and `kit_mass` copied into R/structure/eq.c: every value of every one of the 32 bytes alone (8,192 sets; both functions are sums over the bytes, so this is the whole case), plus 300,000 random multisets of 1 to 8 positions, with rates (up to 2^31) and without, both caps. 308,192 inputs, 0 differences.

**Long option string.** 1, 200 and 2,000 repeated tokens on 41 caseless letters: BASE 175.7 / 186.0 / 279.1 M, SUBJECT 96.2 / 107.5 / 209.8 M. Linear in the string; the extra reads cost about 10% more a token.

**The dropped NULL test in `kit_run_opts_of`.** Safe. All six callers (finder.c:950, presence.c:367, window_verify.c:82, window_stop.c:161, window_legacy.c:208, window_parts.c:198) hold a site they have already read or were built from (`d->s`, set in `decide`); no test passes NULL. The header's "NULL: none" was removed with it.

**Overflow.** A cost is at most 256 x 1,000,000 while the rates sum to 1,000,000 (findings.md §3.1's normalization), so it fits 32 bits on both sides. `kit_find_cost` itself trusts that sum.

**Every `kit_mass` reader, moved or not.**

| reader | asks | verdict |
|---|---|---|
| run member, its `after`, set-leads, A-mass | where to search | moved, right |
| P3 set pick (presence.c:351) | which member byte | stays; `kit_presence_check` refuses a member of more than one byte, so both orders agree |
| P3 window (presence.c:222), landmark hit (:408-414), HORS_MIN (finder.c:698), F0 and walked masses (window_cands.c:163, :170) | how dense | stay, right; A-model's stop must be one byte (`scan_ok`) |
| `run_rank`'s `rank_ppm` (window_legacy.c:111) | the raw rate | stays, right |
| the ORDER of `rank_pos`, read by vrun.c:251 | which filter position | moved, wrong model (STRUCTURE-1) |

pcrec's side: `pcrec_find_pick`'s callers (findings.c:723, kset.c:406) hand it single bytes, so they need no price; `pcrec_find_set_mass`'s (lmwalk.c, emit_dfa.c:10573-10649) are densities.

**Deny rows as a family.** `pair-price` is read in one place in the kit (`kit_find_price`) and once in pcrec; `kit_opt_denied` and `mf_opt_denied` share the table and the parser. No second parse in pcrec.

Budget: about 270 compiles of 400 (82 by `pk`, 156 growth, 15 isolation, the rest option strings and probes). No denied file was opened. The session's injected memory index and CLAUDE.md were present at launch; neither carries this lane's report.

## End
CRITIC COMPLETE

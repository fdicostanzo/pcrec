# u3untri: triage of bench O-127's five unpredicted SLOWER cells (I-185)

STATE: done (diagnosis only; no fix, no src/ edit, no timing run).

What this lane did. It built pcrec at the pin 8ebbb8813, and at the 12-09 pin 6a59f8296 for one attribution question. Both builds were `git archive` exports under `$PCREC_TMPDIR/scratch/u3untri/`, run with `nice make -j2 build/pcrec build/pcrec-harness`. It compiled every bench pattern with both arms, read the emitted C and the stamps, and read the per-subject medians from the committed bench records (read-only). Where a deterministic count could settle a question, it counted with valgrind cachegrind. That tool counts instructions and simulates branch mispredicts; it measures no time. Nothing was timed.

The arms are spelled as the bench spells them (testees/pcrec/configs.toml):
- TWIN: `pcrec --features all [-e utf8]`.
- LEVER: `pcrec-harness --features all [-e utf8] --harness=product`.
- NOREVEND: the LEVER plus `-fno-rev-end`.
- The `match` regime compiles the whole form `(?:P)\z` (pcrecbench/record.py `whole_subject_text`) and calls `rx_match_caps` at 0.
- `throughput` is the find-all loop of testees/pcrec/timed.c.

The scratch drivers mirror these. The find-all driver advances to the match end, or to start+1 on an empty match. The search and match drivers loop N calls so that a per-call count can be read as (count at N=11000 minus count at N=1000) / 10000. A null artifact (`rx_search` returns 0) gives the driver's own floor, which is subtracted. Valgrind cannot run AVX-512, so its builds use `-march=x86-64-v3`, and glibc there picks `__memchr_avx2`. Counts that involve memchr are therefore AVX2 counts, while the bench's `simdna` arms run with native AVX-512.

PREMISE TEST: passes. `asr-lb-fixed` under `-e utf8` at 8ebbb8813: TWIN `RX_ENGINE "vm"` (`--emit-ir` lists the VM program, "forced by: (?<=...) at pattern offset 0"); LEVER `RX_ENGINE "dfa"` (`--emit-ir` refuses: "this pattern compiles to the DFA engine"). The emitted bodies differ (TWIN 28,976 B .c, LEVER 21,347 B .c). The stamps match the ledger's route column: vm/unanchored -> dfa/unanchored, LEVER `end-minus-width` / `memchr` / handoff 0. STOP RULE: not triggered. For every cell, the lever and twin route as the ledger says (sweep table below).

## Cells

| # | cell | ledger reading | classification |
|---|---|---|---|
| 1 | lookflip `end-alt-z-lb` large, `-fno-rev-end` | x1.079 (50.2 -> 54.2 ns/set, 9 subjects; short x1.029) | REAL CODE CHANGE AT THE ENTRY, TIMING CAUSE NOT PROVEN AGAINST DRIFT. 3d-A's SYNC-PRIME walk entered this artifact's per-call entry between pins. The twin is unchanged. The re-run below settles it. |
| 2 | syntax `lka-verb` throughput | x1.164 | REAL, CAUSE KNOWN: the same program as NAMED `lka-pos` (outcome (i), x1.177; 3d-D DEFERRED). It is a spelling duplicate, not a new mover. |
| 3a | syntax `lkb-pos` throughput | x1.151 | REAL, 3d-CAUSED, CAUSE KNOWN for the match-dense subject (63 % of the delta): 3d-B moved its NEXT from `memchr` 'i' to the primed `handoff`, and every landing then pays a mispredicting priming walk. The `t-1m` share (35 %) is not explained by counts. |
| 3b | syntax `lkb-pos` match | x1.280 | REAL, CAUSE KNOWN: a fixed +22 instructions per call (17 -> 39) at the primed DFA's anchored entry. It is the same shape as NAMED `lka-nonatomic` match (a fixed cost on a ~3 ns call), through a different mechanism. |
| 4 | utf8 `asr-lb-fixed` throughput | x4.116 (`t-1m` x4.03, `t-64k-lat` x18.28) | REAL, CAUSE KNOWN, NOT 3d-CAUSED: the LEVER's restart loop scans 0xC3 (the lookbehind's CONTEXT byte) where the TWIN scans 'x' (the consumed byte). This has been present since 6a59f8296 and went unmeasured on 12-09 because the cell is outside the acceptance population. |

Per-cell evidence. Every number below was RUN; its command is given or named.

**Cell 4, `asr-lb-fixed` `(?<=é)x`, `-e utf8`.**

The emitted loops at 8ebbb8813 differ as follows:
- LEVER `rx__find`: the entry `memchr(subject + search_from, 120, ...)`, which is the handoff on 'x' (`RX_REQ_HANDOFF "0"`), followed by a restart loop whose skip is `memchr(subject + scan_position, 195, ...)`, which is 0xC3 (`RX_DFA_PREFILTER "memchr"`).
- TWIN: the VM hybrid's erased prefilter loop skips on `memchr(subject + scan_position, 120, ...)`.

Every subject is a no-match (bench/utf8/expectations.tsv, `throughput nomatch` on all 7). So a call scans the whole subject, and the LEVER restarts its DFA at every 0xC3.

Byte counts, from `python3` counting `b'x'` and `b'\xc3'` in bench/utf8/throughput/*.bin, set against the record's per-subject ratio and the net instruction ratio from cachegrind `I refs`:

| subject | 'x' | 0xC3 | net Ir twin -> lever | Ir ratio | time ratio |
|---|---|---|---|---|---|
| t-1m | 1,191 | 16,522 | 318,900 -> 1,384,766 | x4.34 | x4.03 |
| t-256k | 278 | 4,101 | 83,167 -> 343,229 | x4.13 | x4.17 |
| t-64k | 66 | 944 | 21,122 -> 81,079 | x3.84 | x4.01 |
| t-64k-lat | 59 | 4,652 | 20,330 -> 347,870 | x17.1 | x18.28 |
| t-64k-cyr | 0 | 0 | 7,453 -> 7,401 | x0.99 | x0.99 |

The instruction ratio reproduces the timing ratio subject by subject. The subject with neither byte is the control (`t-64k-cyr`): both counts are equal there, x0.99. About 65-70 instructions are added per 0xC3 stop.

WHY the loop scans 0xC3: the NEXT row `handoff-reentry` (`pf_handoff_applies` -> `req_landmark_admits`, src/gen/emit_dfa.c at the pin) admits iff `pcrec_landmark_margin(h, m, K) > 0`, that is `1/h - K > 1/m`. Under `-e utf8`, the default analysis bundle serves `byte-rate` for encoding `byte` only (src/core/findings_table.inc: block `default`/`freq` serves `{ "byte-rate", "byte", "unigram" }`; only `log` and `weblog` carry an `encode-utf8` block). So `find_derive_byte_rate_status` answers NONE, and `pcrec_find_set_mass` falls back to cardinality. Then h = m = floor(1e6/256) for one byte against one byte, with K = 0, so the margin is exactly 0 and the row declines. The tie goes to the start-byte row, and the product's start set is the lookbehind's first byte, 0xC3.

Three RUN counter-checks:
- `(?<=a|é)x` (`asr-lb-varwidth`, start set {a, 0xC3}, m = 2/256) gets `RX_DFA_PREFILTER "handoff"`.
- `(?<=ab)x` and `(?<=foo)bar` (byte) get `handoff`.
- Under `--analysis=log` or `--analysis=weblog` (a real utf8 prior), `asr-lb-fixed` STILL scans 195 with `RX_REQ_WHY "dominated"`. Byte mode with the default byte prior also scans 195 (dominated). An ASCII-trained prior rates 0xC3 rare, so supplying a utf8 prior does not cure it.

NOT 3d-CAUSED: the 6a59f8296 LEVER already emits `memchr(..., 120, ...)` at the entry and `memchr(..., 195, ...)` in the loop (RUN at the scratch 6a59f8296 build). The 12-09 window simply never timed this cell.

**Cell 2, `lka-verb` `item(*pla: done)`.**

`diff` of the LEVER artifacts of `lka-pos` and `lka-verb` at 8ebbb8813: three hunks, all pattern text (the header comment, the `#include` name, `.pattern`/`.pattern_len`). The code is byte-identical. The TWIN artifacts differ only in the pattern text and `RX_ENGINE_WHY`.

Per subject, the record medians (TWIN `T081747Z`, LEVER `T073351Z`): `lka-verb` `t-lka-dense-256k` x1.312 against `lka-pos` x1.332, with every other subject x0.99-x1.01 for both. Net instruction ratios are identical: `t-lka-dense-256k` x1.387 for both (twin 3,277,255 vs lever 4,544,912 for `lka-verb`, and 3,277,269 vs 4,544,926 for `lka-pos`); `t-1m` x1.003 for both.

The cause is `lka-pos`'s, as checkers.md records it under 3d-D (DEFERRED): the `run-pinned-bounded` row re-tests `item` at every verified landing. It is the same at 6a59f8296: the LEVER is `run-pinned-bounded` there too (RUN).

**Cell 3a, `lkb-pos` `(?<=item )done`, throughput.**

The NEXT row differs by arm:

| arm | NEXT | scan | `RX_DFA_PREFILTER_OFFSETS` |
|---|---|---|---|
| TWIN | `offset-set` | 'n' at +2, verify 'd' at 0 | `0,2*` |
| LEVER at 8ebbb8813 | `handoff` | `memchr` 'd' + `memcmp "done"`, then the primed reseed | - |
| LEVER at 6a59f8296 | `memchr` | 'i', the lookbehind's first byte | - |

`-fno-req-handoff` on the 8ebbb8813 LEVER also falls to `memchr` 'i' (RUN). The offset rows are unavailable on the LEVER because `PCREC_DSITE_WINDOW_RESEED` declines every primed machine (src/ir/dfa.c, its comment: "a PRICE, not a hazard ... only NEXT stamps (`handoff` -> `offset-set`)").

Per-subject times from the records: `t-lka-dense-256k` x1.241 (+46.7 us of a +74.6 us set delta, 63 %), `t-1m` x1.118 (+25.7 us, 35 %), the others x1.01-x1.04.

Cachegrind with branch simulation, net of the null artifact, over 10,564 matches on `t-lka-dense-256k` (counted by `re.findall(rb'(?<=item )done')`):

| artifact | mispredicts on `t-lka-dense-256k` |
|---|---|
| TWIN | 19,030 |
| 6a59f8296 LEVER | 18,850 |
| 8ebbb8813 LEVER | 35,304 |

That is +16,454, about 1.56 per match, and the increase is attributed to 3d-B's move.

`cg_annotate` at line level, 8ebbb8813 LEVER, `t-lka-dense-256k`:
- 10,574 mispredicts on the SYNC-PRIME back-walk `while (position > low && !rx_prime_fwd_sync[...]) position--;`
- 10,564 on the post-accept dead-state break.
- 4,282 + 6,283 in `rx_reqrun`'s memchr/memcmp branches.

On `t-1m` the counts do not explain the x1.118. The 8ebbb8813 LEVER executes +2.8 % instructions and has FEWER simulated mispredicts than the TWIN (25,712 vs 31,376). The candidate is the stop count: 40,836 'd' memchr stops against 33,021 'n' stops (python3 byte counts). Each native AVX-512 memchr call costs more than the AVX2 one valgrind counts. That candidate is unproven.

**Cell 3b, `lkb-pos` match** (whole form `(?:(?<=item )done)\z`, both arms `rev-end`).

The records show a uniform +0.9 ns per subject (2.9 -> 3.8 ns, every subject). The per-call instruction count, using the N-loop driver on `rx_match_caps` at 0, is TWIN 17 against LEVER 39 on `f-cat`, `f-item-done`, `f-num` and `f-done` alike. Every call is a no-match: a 5-byte lookbehind cannot hold at position 0.

The LEVER's anchored entry is `rx_anchored_primed_seed_state[rx_prime_fwd(subject, n, search_from) * 9 + ...]`, guarded by `search_from ? ... : -1`. The walk is called before the dead seed is tested. The TWIN's VM fails at its first instruction. The 22-instruction split across the walk call and the `rx__match_caps` wrapper was not attributed further.

For comparison, the named `lka-nonatomic` match measures 22 -> 102 instructions per call on `f-item-done` (RUN, same driver). `lkb-neg` match measures 120 -> 65, which is faster, consistent with its ledger x0.779.

**Cell 1, `end-alt-z-lb` `c$|\Z\w(?<=\nb)$`, NOREVEND vs TWIN.**

The routes are TWIN vm/rev-end and NOREVEND dfa/unanchored/`byte-class-bounded`/`end-minus-width`. The cell is O(1) per call: the end-window clamp starts the search in the last few bytes, at about 5.6 ns per subject.

Per-subject records:
- 12-13 (TWIN `T072030Z`, NOREVEND `T101112Z`): TWIN 5.4-5.7 ns, NOREVEND 5.9-6.2 ns, ratios x1.053-x1.143 on all 9 subjects.
- 12-09 (TWIN `T062852Z`, NOREVEND `T061802Z`): TWIN 5.4-5.7 ns, NOREVEND 5.2-5.3 ns, ratios x0.923-x0.976.

So the TWIN reads the same on both nights. The NOREVEND moved +0.8 ns per call, uniformly across every subject.

The NOREVEND program changed between the pins. The record's `program_sha256_v3` changed (e094616b... -> a2bba0e2...). The 6a59f8296 -> 8ebbb8813 `diff` shows the entry's fixed-trip forward priming loop replaced by 3d-A's `rx_prime_fwd` with its `rx_prime_fwd_sync[256]` back-search. That is SYNC-PRIME, the only code change in the per-call path.

The TWIN's instruction count is unchanged: 1,064 per 9-subject set at both pins (per-call, N-loop driver on `rx_search` at 0). The NOREVEND's FELL from 1,244 to 1,191, while its time ratio ROSE from x0.943 to x1.079. Instruction count does not explain the move, and the simulated mispredicts are 0 per call on 8 of 9 subjects at both pins.

So the sole code change sits exactly where the uniform per-call shift appears, but the NOREVEND arm ran 3 h after its twin, in a different load epoch (ledger section 1: 02:18 against 05:09). The count tools here cannot separate a latency cost of the data-dependent back-walk from drift.

### The population boundary (K35): is it a hole?

Yes, by construction. The acceptance population is a hand list of 21 patterns, and the movers are whatever the LEVER changes. Measured over every pattern of every bench set at 8ebbb8813: 382 patterns from bench/*/export/*.rxt plus bench/capability and bench/utf8 patterns.rxt (bench/unusual and bench/subst hold no `pattern` lines). The plain form and the whole form `(?:P)\z` were each compiled by both arms, with `-e utf8` on the utf8 set and the NOREVEND arm on lookflip. Emitted .c+.h were compared byte for byte, written under one basename.

Command: `$PCREC_TMPDIR/scratch/u3untri/sweep/sweep.sh` and `sweepw.sh` (extractor `extract.py`). The tally is `awk -F'\t' 'NR>1{print $1,$3,$6}' sweep.tsv | sort | uniq -c`.

| set | patterns | LEVER differs (plain) | whole form differs | compile fails both arms |
|---|---|---|---|---|
| lookflip | 15 | 14 (all but `floor`) | 14 | 0 |
| syntax | 95 | 6 | 6 (same six) | 11 plain / 12 whole |
| utf8 | 76 | 4 | 4 (same four) | 1 plain / 6 whole |
| capability, altwide, bounded, email, litrun, loglines, sentinel | 196 | 0 | 0 | 3 plain / 4 whole |

There are 24 moved patterns in all. The acceptance population holds 20 of them plus the `floor` control. **Four moved patterns have no acceptance reading: `lka-verb`, `lkb-pos`, `asr-lb-class`, `asr-lb-fixed`.** They yield 10 moved cell-regimes. This window read them only because the chain happened to run the whole syntax and utf8 sets, and 4 of the 10 were SLOWER, including the x4 cell.

Two further populations nobody counts, both named and neither counted here:
1. **The `-e utf8` axis of 3d-B's movers census C-1.** C-1 passes no `-e` (checkers.md 3d-B, "MOVERS"), and `asr-lb-fixed`'s choice exists only under the uniform prior that `-e utf8` brings.
2. **Every product pattern outside the bench.** The bench is a sample: C-1 counts 205 primed LEVER artifacts and 148 NEXT movers.

## Cause per cell

1. `end-alt-z-lb` NOREVEND large: the only program change on the per-call path is 3d-A's SYNC-PRIME entry walk, which replaced a fixed-trip forward priming loop. The TWIN is unchanged and reads identically on both nights. The +0.8 ns per call is uniform over all 9 subjects. Instruction counts fell, so there is no count-level cause, and drift (a 3 h, different-epoch gap) is not excluded. **Classification: cause unknown between 3d-A's entry latency and drift. The interleaved re-run below settles it.**
2. `lka-verb` throughput: an identical program to `lka-pos`. The cause is `lka-pos`'s (3d-D DEFERRED, the `run-pinned-bounded` re-test on `t-lka-dense-256k`). **Classification: real regression with a known cause, a duplicate of a NAMED outcome-(i) cell.**
3. `lkb-pos` throughput: 3d-B admitted its primed `handoff` (6a59f8296 NEXT `memchr` 'i' -> 8ebbb8813 `handoff` on `done`). The `offset-set` row the TWIN uses is closed to every primed machine by the WINDOW_RESEED `cost` decline. On the match-dense subject each landing pays the SYNC-PRIME back-walk plus a post-accept step, about 1.56 simulated mispredicts per match more than both the TWIN and the 6a59f8296 LEVER. **Classification: real regression with a cause (3d-caused) for 63 % of the delta. The `t-1m` 35 % has cause unknown (candidate: 'd' vs 'n' memchr stops, 40,836 vs 33,021).**
   `lkb-pos` match: a fixed +22 instructions per call at the primed DFA's anchored entry against the VM's immediate failure. **Classification: real regression with a cause (a fixed entry cost).** Whether it is 3d-caused is not established: the 6a59f8296 whole form was not counted.
4. `asr-lb-fixed` throughput: the LEVER's restart loop scans the lookbehind's context byte 0xC3, which is 14x as frequent as 'x' on `t-1m` and 79x on `t-64k-lat`. The TWIN's erased prefilter can only scan 'x'. The handoff admission that would keep 'x' ties at margin 0 under the uniform prior that `-e utf8` gets from the default analysis. **Classification: real regression with a cause, NOT 3d-caused** (identical NEXT at 6a59f8296). It is a LEVER-vs-TWIN regression that predates the 3d tip and that the 12-09 acceptance could not see.

## Class and siblings

D203 form: the class, the house rule or mechanism broken, a sibling count with its grep, per class.

**A. Cell 4: a scan target chosen between the product's lookbehind-CONTEXT byte and the consumed necessary byte by a prior that cannot see the subject. Under `-e utf8` that prior is uniform, so one byte against one byte ties, and the tie falls to the context byte.**

House rules and mechanisms:
- The owning code's own statement: `req_landmark_admits`'s comment in src/gen/emit_dfa.c says the mean-gap comparison is "UNMEASURED (the bench's per-cell timings are its test)". This cell is that test, and it failed.
- The NONE answers are stated per question kind (src/core/findings.c, the D126 Q4 comment: PICK ties to `rightmost`), but the landmark MARGIN's NONE tie is not stated anywhere. It is resolved silently by `> 0` (memory `pcrec-no-silent-defaults`).
- The owning directory's CLAUDE.md carries no rule for it: none.
- This is K105's family ("the hand-off re-entry's admission reads the byte-rate PRIOR only"; its trigger: "a bench cell with a landmark denser than its prior"). Here it is the START byte that is denser than its prior, and the cell fires the trigger.

Sibling sites, by `git grep -n -E 'pcrec_find_byte_rate(_at)?\(' 8ebbb8813 -- src memfn/src`: 13 call sites outside the definitions and declarations. Of those, the ones that decide between two scan targets on a comparison whose uniform answer can tie are:
- `req_landmark_admits` (emit_dfa.c, margin `> 0`);
- the landmark walk's margin (src/gen/lmwalk.c, `pcrec_landmark_margin(h, m, w + LMWALK_K_HIT_UNMEASURED)`);
- G1 `pcrec_find_no_commoner` (emit_dfa.c, "a byte no commoner than": a tie counts as dominated);
- PICK (`pcrec_find_set_pick`, `pcrec_find_pos_pick`), which has its tie stated.

`git grep -n -F 'pcrec_landmark_margin(' 8ebbb8813 -- src` finds 2 callers.

In the bench population, only `asr-lb-fixed` shows the shape "the entry hands off on the necessary byte while the loop scans a start byte". That is 1 of the 24 movers, read from the sweep's stamps: `RX_REQ_HANDOFF` numeric with NEXT `memchr`/`byte-class*`. `end-lb-c-z` NOREVEND has a handoff loop and is not this shape. The corpus count under `-e utf8` was NOT run, because it would be a compile sweep of about 1,300 lookbehind patterns, which is a box-queue job. It is the census to file.

**B. Cells 1, 3a and 3b: the primed product's per-entry and per-landing priming cost, where the work per call or per landing is small.** This is 3d-A's SYNC-PRIME walk and 3d-B's primed reseed. There is ONE emitted walk per direction: `prime_walk_emit`, src/gen/emit_dfa.c at the pin, read by the entry `seed_emit_primed` and by the reseed `pf_emit_ofs_reseed`, from `git grep -n -E 'pf_emit_ofs_reseed\(' 8ebbb8813 -- src`, 4 lines: the definition plus 3 calls.

House rules and mechanisms:
- The design names this cost class: 3d-B's run-time bound "O(landings x min(before, distance back to the last synchronizing byte))" with its instruction card, and the "SYNC-PRIME cost caveat" on the predicted `grow-lb-alnum36` short.
- It predicted the class on that one cell only. Cells 1, 3a and 3b are unlisted siblings of a predicted mechanism. A prediction keyed on a cell rather than on the mechanism is the K35 shape again.
- For 3a, a second mechanism contributes: `PCREC_DSITE_WINDOW_RESEED`'s decline is a declared "cost" row with no measurement behind it (src/ir/dfa.c comment). It closes `offset-set`, the row the TWIN uses, on every primed machine.

The sibling population is every primed LEVER artifact. C-1 counts 205 (byte encoding only), 146 of them moved to `handoff` by 3d-B. The bench's cells on it: the lookflip growers and rev-end NOREVEND rows, `lkb-pos`, `lkb-neg`, `asr-lb-neg`, `asr-lb-varwidth` and `asr-lb-fixed` (all `rx_prime_fwd`-bearing per the sweep's emitted C: `grep -l 'rx_prime_fwd(subject' $PCREC_TMPDIR/scratch/u3untri/sweep/out/lever/*.c`).

**C. Cell 2: none.** It is a duplicate of a named cell. The population lesson is under "The population boundary" above: a hand-listed population is not the identity diff.

**Proposed K entry (the manager files; no id used here):**

"PERFORMANCE (U3 lever, pre-3d, ships with the flip): on an exact lookbehind product, the start-byte NEXT row scans the lookbehind's CONTEXT byte instead of the consumed necessary byte that the default (erased) arm scans. The witness is utf8 `(?<=é)x` under `-e utf8`: bench O-127 x4.116 throughput, `t-64k-lat` x18.28; cachegrind net instructions x4.34 / x17.1 on the same subjects. Under `-e utf8` the default analysis has no utf8 byte-rate, so the handoff admission ties at margin 0 and declines. In byte mode the ASCII prior prefers 0xC3 outright. K105's family; [PRIOR-COST-UNIFY]."

Classes B and C are cost observations on named mechanisms. They are not proposed as K rows.

## Fix shape

Class level, checked against the mechanism each relies on. NOT BUILT, and not this lane's to decide.

- **A, structural (recommended):** on a primed product machine, a start-byte NEXT row whose scan set lies wholly in lookbehind context must not displace the handoff re-entry on a consumed landmark when the prior gives no strict preference. Equivalently, the twin's consumed-byte scan becomes the floor whenever the prior ties.
  - It relies on 3d-B's admitted K = 0 primed handoff re-entry, which exists and is RUN on `asr-lb-varwidth`, where the bench read x0.649 (faster).
  - It needs one fact: "this start set holds only lookbehind context bytes". The product knows which of its start-state transitions are checker (context) steps. This lane did not locate the accessor.
- **A, data-only (rejected on RUN evidence):** shipping a utf8 byte-rate in the default bundle does not cure the cell. `--analysis=log` and `--analysis=weblog` both still scan 195, because ASCII-trained priors rate 0xC3 rare.
- **A, tie rule only (`>= 0`):** flips every exact tie in both encodings. It is a mover event that needs its own census, and it helps the byte-mode case only where a tie occurs, which it does not here.
- **A, runtime-adaptive (K105's "adaptive-dense arm"):** this sits under the owner's standing ruling that adaptive methods are unproven (Boonies). It is mentioned for completeness and not recommended.
- **B:**
  - (1) Test the dead or constant seed before calling the walk: at `search_from < before` the LENGTH FOLD already gives a constant row. This fixes 3b's fixed entry cost and is checkable by the per-call instruction count (17 vs 39).
  - (2) Price the WINDOW_RESEED `cost` decline by measurement instead of declaration, letting `offset-set` serve a primed machine where its stop is rarer. Relevant to 3a; it needs the kit's view of the priming cost (D157: facts, not methods).
  - (3) Cell 1 has no fix until the re-run shows the cost is real.

## Re-run wanted

The manager files these with the bench. Each needs an INTERLEAVED arm order, the cell as the unit, in one window.

1. **Cell 1, needed:** lookflip `end-alt-z-lb`, regimes `short-subject-search` and `large-subject-throughput`. Three arms interleaved per trial:
   - `pcrec-auto` @8ebbb8813 (the TWIN);
   - `pcrec-auto-lookprod-norevend` @8ebbb8813;
   - `pcrec-auto-lookprod-norevend` @6a59f8296 (the pre-3d-A control, whose artifact lacks SYNC-PRIME).

   If the two NOREVEND pins read alike, the x1.079 is drift. If 8ebbb8813 reads about +0.8 ns per call over 6a59f8296 in the same window, it is 3d-A's entry walk and joins class B.
2. **Cell 2, not needed:** same program as `lka-pos`, with identical per-subject profiles in the record and identical instruction counts.
3. **Cell 3a, wanted for attribution only (it is real: disjoint, and the dense share is explained by counts):** syntax `lkb-pos` `large-subject-throughput`, arms `pcrec-auto` @8ebbb8813, `pcrec-auto-lookprod` @8ebbb8813 and `pcrec-auto-lookprod` @6a59f8296, interleaved. This would settle how much 3d-B moved the cell, and whether the `t-1m` share is the memchr stop count.

   **Cell 3b, not needed:** a deterministic +22 instructions per call.
4. **Cell 4, not needed:** instruction counts reproduce the per-subject ratios, including the x0.99 control subject, and the 6a59f8296 stamps show it predates 3d. Optional only if the owner wants the 12-09 number: utf8 `asr-lb-fixed` `large-subject-throughput`, `pcrec-auto-utf8` vs `pcrec-auto-lookprod-utf8` @6a59f8296.

## STATE AT HANDOFF

OWED: none

- Last ruling applied: none. The rulings file `docs/dev/lanes/u3untri_rulings.md` was empty at every read.
- Owed runs: none from this lane. The re-runs above are requests for the bench, filed by the manager.
- Evidence lives in scratch only (lost at cleanup): `$PCREC_TMPDIR/scratch/u3untri/`.
  - `pin/` and `pin0/` are the two builds.
  - `sweep/` holds `extract.py`, `sweep.sh`, `sweepw.sh`, `sweep.tsv`, `sweepw.tsv` and the emitted C under `out*/`.
  - `ir/` holds the drivers `drv.c`, `sdrv.c` and `mdrv.c`, the scripts `ir.sh`, `irn.sh`, `percall.sh` and `pair.sh`, and the cachegrind outputs.
  - `persub.py` is the read-only per-subject record reader.
- No src/, cli/, lib/ or memfn/src/ edit. No timing. No make test. Box use was two nice'd `-j2` builds and single-core compile and valgrind loops.
- Not done:
  - the class-A corpus census under `-e utf8` (a compile sweep of about 1,300 patterns, which belongs in the queue);
  - per-instruction attribution of 3b's 22 instructions;
  - the 6a59f8296 whole-form count for 3b.

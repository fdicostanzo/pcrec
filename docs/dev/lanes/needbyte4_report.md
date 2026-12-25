# needbyte4: the character walk starts at the word its pre-check found (D232; 2026-12-24, opus)

Branch `lane/needbyte`, from `3c4997a91`. Evidence: `docs/dev/lanes/needbyte4_evidence/`. "Main" is main's code with the abi digits set to 119, "before" is `3c4997a91`.
Prices are instructions of a find-all, no timing. Last ruling applied: R-3.

## Summary

- Built with the hand-off that exists: the `char-step` row's front now asks FIRST, so the `handoff` row applies where the word's distance K from a match's start is finite. No new mechanism, no pattern list. Where K is not finite (`\b\w+@`) the walk starts where it did and `RX_REQ_HANDOFF` says `"none"`.
- No wrong answer: 875 patterns, 4,874,355 calls at every character start against main and libpcre2, plus find-all, well-formed and ill-formed text, sanitizers on; and 5,854,427 calls at every byte start under `-fno-startpos-guard` against main.
- **For the owner**, 6,432 cells (171 patterns, 13 kinds of text, 3 sizes), after against main; a gain or loss is more than 1%:

| text | cells | gain | same | lose | median | worst |
|---|---:|---:|---:|---:|---:|---:|
| all | 6432 | 4586 | 327 | 1519 | 0.14 | 3.72 |
| **one letter repeated** | 1422 | 562 | 90 | 770 | 1.07 | **3.72** (K finite: 2.93) |
| prose, word absent | 501 | 501 | 0 | 0 | 0.02 | 0.82 |
| prose, word late | 1002 | 953 | 21 | 28 | 0.11 | 1.20 |
| prose, word every 500 bytes | 501 | 454 | 8 | 39 | 0.16 | 1.20 |
| prose as it is | 501 | 486 | 10 | 5 | 0.11 | 1.07 |
| matches back to back | 501 | 250 | 19 | 232 | 0.99 | 1.59 |
| the word inside longer words, repeated | 1002 | 541 | 128 | 333 | 0.95 | 1.57 |
| short words around the word, repeated | 501 | 386 | 23 | 92 | 0.61 | 1.25 |
| accented text | 501 | 453 | 28 | 20 | 0.01 | 1.15 |

- **Worst on a text that is not one letter or word repeated: 1.20**, `(*UCP)(?m)\bx*fo{2,3}(?:é|x)?\b` (K not finite). The two worst of all are on one letter repeated: 2.93 `(*UCP)\Ba[é€]o\b(?:,| x)` and 3.72 (K not finite). The owner took both (D232 addendum 1).
- **Worse than before this change** by more than 1%: 153 cells, 27 patterns, all at most 1.133 but one: **`(*UCP)(?<=x)foo\b\z`** on `o` repeated with ` foo` every 500 bytes, 1,133,342 main / 1,218,508 before / 2,455,079 now (2.17 of main). Cause, read in the C: with a hand-off the kit's search also tests the `x` before the word, so it passes every bare `foo`, finds none and reads the whole text; before, the first bare `foo` ended it.

## Decisions

- **Character boundary when K is not 0.** The start is hit less K bytes, rounded UP to a character start (`emit_req_handoff_rest`, src/gen/emit_dfa.c:1212, 1243). K is the longest distance in bytes, so the true start is at or after it and is itself a character start: rounding up never passes it.
- **What the walk's own rules cover.** Ill-formed text: the walk takes a continuation byte only behind its lead byte or alone, so any other byte begins a unit whatever stands before it (`isl_forward`, :16772). Start not 0 and inside a character: only the seed needed a rule, K245's floor, now shared by both walks (`isl_back_floor`, :16757). A found word whose edges fail: the walk goes on by itself; there is no second search (`req_scan_reentered` asks `cand_body_next`, :10823). Find-all: each call moves afresh. A one-character lookbehind in front is in the machine; the reverse pass keeps the caller's start as its bound.
- **Refused by pcrec beside a Unicode `\b`, so not reachable**: `\G`, `^`, `\K`, captures, `(?<=ab)`.
- **A fault of mine, found by the d3 floor and fixed**: the traced compiler stopped at an internal error on every moved walk, because its pick comparison asked a byte machine the walk does not have. Trace builds only. New witness in `pres_pick_witnesses.tsv`, plant S5395.
- **The d3 floor** (needbyte3's R-1). On `3c4997a91` it was RED in both default cells: census 102 (pin 122) and 149 (169), with the same 20 patterns missing in each. The cause is the pins, taken on this branch's first form (`ccae0a1c4`), which tested the run. `d3_lost.txt` lists all 20: 17 walks test one byte now; `(?i)[a-z]+@X`, `[0-9]+-[0-9]+`, `[ab]{2,}(?:\B|)-` test nothing, their landmark being the only necessary byte, and their C is main's byte for byte. Against main no cell loses a member; one is gained, `(*UCP)(?i)\bstra\w+e\b`. Re-pinned by R-3; green. needbyte3's 836 failed compiles are gone (580 and 506, as pinned).
- **Measured, not built: test the two edges at each found word** (`edge_at_hit.py`; 52 patterns `EDGE word EDGE`, 2,028 cells, match counts equal). Against main at 64 KiB, medians, edge test / this change: matches back to back 0.45 / 1.06, short words 0.28 / 0.63, word inside words 0.43 / 1.00, every 500 bytes 0.05 / 0.15, prose 0.04 / 0.11. Its worst is higher, since every failed word is paid in full: one letter repeated 4.13 / 2.31, word inside words 2.75 / 1.20.
- **What stops `cover` from taking the edge** (read, not built). pcrec: `cc_anchored` (src/gen/known.c:333) declines any pattern with a character-stepped machine first; behind it the checks take one byte set a position and a byte class after the match. Kit: a window is consecutive positions, one set of bytes each, all required. An edge of 1 to 4 bytes is a set of byte strings of different lengths, which that form cannot say. This is the fact [WORD-EDGE-AT-HIT] needs: a new kind of window term, or the test done by pcrec at the kit's hit.
- **The word's last letter**: confirmed. `\bfoo\b` looks for `f` under byte and `o` under utf8 (`byte-rate=none`; a tie goes to the last byte). [LOOK-LOCATE]'s TABLE step cures it: its section "TABLE: rates for `-e utf8`" ships "a second `freq` block of `src/findings/default.rxt`, `serves byte-rate when utf8 via unigram`". Tried with a table made by `pcrec-analyze`: the pick is `f` again, `666f6f@0`. A common word's worst text moves to another letter; it does not go away.
- Two corrections to my earlier message: there are 13 kinds of text, not 15, and no WIP commit existed then.

## Checks run

All on this branch, at most 3 processes. Green: strict, test-core, test-codegen, test-startset, test-cand-oracle, test-ucp, test-prechecks, test-registry, test-findall, test-findings, test-rxtsource, test-compound, test-partlayout, startbnd, the landwalk corpus, 12 test-memfn suites, run_d3floor.sh (60 plants of 60), cloud population, doc, plan, spec-history and CLAUDE.md lints, summary drift.
- Traced against product compiler: 33,247 compiles, same C, no undeclared read (`trace_rc.py`).
- Plants DETECTED by my run, 9 of 9: S5393 to S5396, and S471, S5295, S5296, S5307, S5309, whose text or suites moved.
- Reach-only pass over all 2,235 rows: one unreached, **S4950, not this branch's**: it wants 3 lines with `--count-groups` in `tests/bool_ops/refusals.tsv`, main's file has 1.
- emit_sweep against `3c4997a91` over 8,352 patterns (run by main after the power loss of 2026-12-24, which cut this lane's own run): byte, no C, IR or stderr moves. utf8 default engine: 19 records move, all `(*UCP)` character walks whose hand-off goes from `"none"` to 0 or 1; forced VM: 0. The facts listing moves for 97 patterns: only its `used` column (which facts were asked) and, for those 19, the hand-off stamp. `--list-axes` moves by its one sentence. No refusal appears or goes.

## State at handoff

- Spec: tuning.md 2.41 paragraph 4, match_api.md 6.3.7 paragraph 11. K249's text, the 119 item of the abi changelog, the identity pin and the mech shard table follow. abi stays 119.
- The full suite is main's, in the cloud. No timing was run.
- Read, not checked in the assembly: the rises up to 1.133 come with an unchanged loop, so I take them for the compiler's register choice.
- Last ruling applied: R-3.

# spansdes report: R-53 k = 1 / R-54 [CLASS-RUN-SKIP] design (kit)

Lane spansdes (opus, Mac), 2026-12-20, branch lane/spansdes cut from lane/memfn-spans at 6ea70daa5. Deliverable:
docs/design/memfn/spans_design.md rev 0 (PROPOSED, unreviewed; review number rNNN from main). Evidence:
docs/dev/lanes/spansdes_evidence/. DESIGN ONLY: no edit under memfn/src/, src/, cli/ or lib/.

## Summary

- The design answers the architecture note's H1-H10 (spans_arch.md rev 3) under main's D211 rulings and the owner's
  `exit-set-form`, `prime-span-in-unit`, `flip-deny-public` and `kit-design-under-hold` rulings. It lists, row by row,
  where each ruling changes the note (the design's "The rulings re-read" table). The one change the brief did not
  name: D212 add. 3 overturns the note's H9 line "no kit deny bit either". A kit `--memfn=` options row is not a
  public flag bit, so each CHOICE form gets a deny row at its landing.
- The seam: a per-state PURE `mf_ask` verdict (`mf_class.exists`). The walker kind is a new `mf_site.walker` field on
  every ADVANCE site, landing at RM-1 as the scoping fact. The complement of a stated set is taken in one place,
  `kit_pos_exit`. A new slot STAY in `fd_rows[]` holds the rows `S192` (RM-1, byte-identical; its condition is the
  stay set's mass under the uniform rate, i.e. its count), `S-seed` (E), `S-prime`/`S-prime-swar` (the priming walk)
  and `S-step` (`FF_NONE`, which is never defined).
- The forms, scalar first: SWAR-then-memchr (one exit byte, or a 2-3 byte composite that calls only ISO `memchr`)
  and a SWAR run (the sign range, or a small STAY). The negative class is adopted as the FACT that selects these forms
  and refuted as a loop body. Plain memchr, the table SWAR, the run-length peel and the resumable memchr are each
  weighed and refuted on the spike's numbers.
- The binding constraint: the closed walk-vs-V1 record (§6) and the D169 addendum. The spike shows the same shape
  with opposite verdicts (qd wins at x0.56 on Linux, js loses at x1.13). So a 2-3 member or range form fires only on
  a STATED regime. Owner Q-1: does the shipped, AUTHORED byte-rate prior count as one? The lean is no.
- Units: U1 RM-1 (byte-identical) -> U2 E's admission -> U3 the VM span exit form (C4) -> U4 the R-53 k = 1 set
  forms (conditional on Q-1) -> U5 the STAY exit form (deferred, DIS-6's trigger) -> U6 the priming walk -> U7 SIMD
  (optional).
- New evidence:
  - Corpus stay census: 165 `stay<K>` tables in 82 patterns. 130 of them have |EXIT| between 1 and 3, and 5 sit at
    exactly 192.
  - Prior masses: js's exit set {f,n,t} gives an expected run of 8.4, qd's {",'} 219, and qs's {",\n} 75 (but qs's
    real runs are 9 bytes long).
  - Priming-walk probe (Mac): the kit's reverse sync skip alone gives x0.911, pcrec's row-walk jump alone x0.516, and
    both together x0.429. Most of `(?<!x{300})c+`'s loss is pcrec's.

## Premise test

All three premises HOLD (commands in the design's "Premise test and today numbers"):
1. `grep -n 'MF_SITE_ABI' memfn/src/*.h` shows 31 in kit.h's comments, and the define is memfn/include/memfn.h
   `#define MF_SITE_ABI 31`. `grep -rn 'ctx_exact' memfn/src | head` finds R-55's seam (kit.h, window_check.c,
   presence.c, compose.c).
2. `grep -n 'dfa_edge_stays' src/ir/*.c src/gen/*.c | head` finds 5 hits in src/gen/emit_dfa.c (RM-5, unit 2a).
3. `grep -rn 'pcrec_memfn_term_set' src`: `pcrec_memfn_advance_site` writes one term per stride position, and
   `stay_advance` states `stride 1` with `stay_set`. So the STAY site sends ONE 256-entry set per chosen state.

One nuance, not a failure: RM-5's home is emit_dfa.c (src/gen), not src/ir.

## Design answers H1-H10

- H1: per-state `mf_ask`, verdict `exists`; eligible states only; no order key; no budget. The scoping fact is
  `mf_site.walker`. No row in U1 or U2 conditions on the layer or the kit's opts, so RM-1 needs no SIMD or opts arm.
- H2: widen ADVANCE (the first branch). Each builder states `end` and `subject` at its first block form (U3 VMSPAN,
  U5 STAY, U6 PRIMESYNC), and the hooks are kept (DIS-4 (c)). A second ADVANCE renderer, `adv_search`, is chosen by
  pick. Reverse searches stay ADVANCE sites with `reverse`. The walker kind has its own field and one kit name table.
- H3: not at these units; it wakes at SP-1 or at DIS-3's trigger.
- H4: not designed. The shape: R-55's per-offset conjunction at 1..k-1, checked the way `kit_ctx_chain` checks, with
  the facts from [CAND-SPAN].
- H5: at U4, the `byte-class` stamp is kept as the caller-facing identity (a noted deviation). The spec value text
  and the two PF method comments are re-worded.
- H6: flipcand's frozen VERDICT RULE table, verbatim, over the LONG/SHORT/MID cells, flipcand's five regimes and
  the bench cells. A card per form (D176). Scalar is the bar.
- H7: no reverse DFA block form here. PRIMESYNC's window is bounded. No `memrchr`.
- H8: hb's loss is closable by scalar (sign SWAR); quoted-delim only partly. Both need a stated regime (Q-1). The
  remainder is reported, not handed to SIMD.
- H9: no public bit. Kit deny rows: `stay-seed`, `span-exit`, `fd-set`, `stay-exit`, `prime-swar`. No stamp. A
  removed `stay<K>` table at U5 is a program-bytes (B) re-pin; its spec hunk says so in match_api.md §6¶18.
- H10: an `MFSTAY` trace record per offered or declined state, plus a per-machine `accepted` count (DIS-3's
  trigger, K35).

## Measurement plan

The full plan is in the design's "Measurement plan":
- RM-1: byte identity only (emit_sweep at both bases, plus the `-fno-scan-edge` arm with its `DIFFER_PINS` floor
  written as 0).
- Each CHOICE unit: one binary, arm A with the unit's deny row and arm B without it, judged by flipcand's verdict
  rule. The Linux legs are a command list per unit; each job file is the unit build lane's, derived from spanspike's
  `150-kit-spanspike-timing`. U2's verdict is flipcand's unit-6 job (no second job).
- Today numbers this lane produced:
  - Corpus census: `python3 -I docs/dev/lanes/spansdes_evidence/stay_census.py build/pcrec . stay_census.tsv 8` gives
    6,229 distinct patterns, 578 refused under `--features all` alone, and 165 tables. The summary is in
    stay_census_summary.txt.
  - Prior masses: `python3 -I docs/dev/lanes/spansdes_evidence/prior_mass.py .` writes prior_mass.txt.
  - Priming probe: prime/README.md (xform_prime.py, spanspike's drv.c, gcc-16 -O2). Mac only, directional.

## Questions for main and the owner

- Q-1 (OWNER, via main): does the shipped, authored byte-rate prior count as the "stated regime" a 2-3 member or
  range form needs? Lean: NO; YES for a caller-named `--analysis`. RUN: qd vs js vs qs (the design gives the numbers).
- Q-2 (MAIN): the hybrid's `[^\n]` label state `rx_s53` has no stay site today. Lean: main's unit, after U3's verdict.
- Q-3 (MAIN): the priming row-walk jump (pcrec's half of U6; x0.516 alone on the Mac probe). Lean: build it with U6.
- Q-4 (MAIN): spanspike's Tb (the VM bitmap test as a byte table; lar x0.491 on Linux) is pcrec's T4 text. Lean:
  main files its own row.
- Q-5 (MAIN, FYI): the `MF_SITE_ABI` steps are U1 (the field), U2 (DFA_SEED) and U6 (PRIME). KR-2's "confirm the
  event class": yes, adding a value is a step.
- FYI for main: [MEMFN-PAIRSTOP] folds into PAIR + U4 `F-set`. [MEMFN-PAIRSIMD] is superseded by vany.c (U7). Both
  plan rows are main's to close.

## Charter-vs-committed checklist

| brief item | where |
|---|---|
| premise test, re-derived with commands | design "Premise test and today numbers"; this report |
| H1-H10 inside the site map, remodels first | design "Design answers H1-H10"; "Units" (U0 RM-5 landed, U1 RM-1 first) |
| each DIS-dependent passage re-read against D211 | design "The rulings re-read" table |
| scalar first, a card per form, H6's regimes | design "The forms", "Measurement plan" |
| SIMD optional, against pcrec's own scalar | U7 |
| unit split: byte-identical remodel, seam event, CHOICE admissions with evidence | U1 (RM-1 + seam event), U2-U6 |
| gates, deny/plant needs (ids later), Linux legs as commands | each unit; "Measurement plan" (S-TBD, NNN placeholders) |
| reuse of R-55's seam stated, and where not | design "The R-55 seam" |
| negated class weighed as a candidate | "Candidate arms weighed" |
| ideas.md 2026-12-15 resumable memchr weighed | same (refuted scalar; U-2 trigger kept) |
| fold/supersede PAIRSTOP/PAIRSIMD | design "FOLD / SUPERSEDE" |
| priming walk as a walker kind | U6, walker `MF_WK_PRIME`, N4 probe |
| Q-n with a leaning, the other answer's consequence, a RUN example | design "Questions" (Q-1 in full) |
| no code under memfn/src, src, cli, lib | none touched (`git diff --stat 6ea70daa5 -- memfn/src src cli lib` is empty) |
| CLAUDE.md updates | docs/design/memfn/CLAUDE.md; docs/dev/lanes/CLAUDE.md; history index line |

## STATE AT HANDOFF

- STATE: done (design rev 0 delivered, unreviewed).
- OWED: none. No queue key, and no run is pending.
- Rulings file: docs/dev/lanes/spansdes_rulings.md was empty at every read (launch, before the census, before each
  commit, before this report). No entry was applied.
- Branch: lane/spansdes. The tip is the commit that adds this report.
- Box note: I took the Mac suite lock (`owner spansdes`) for the build and the census. When I went to release it
  after the census, the file was already gone; I did not find out who removed it. The priming probe (4 arms + VM,
  each under 1 minute) ran without the lock.
- Disposable scratch: /var/tmp/pcrec-claude/scratch/spansdes/ and the worktree's build/.

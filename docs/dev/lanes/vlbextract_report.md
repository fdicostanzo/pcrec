# vlbextract report: re-cut of docs/design/vlb_d27_extract.md from rev 5.4

## STATE AT HANDOFF

OWED: none

Complete. The rulings file `vlbextract_rulings.md` was empty (no R-n applied). Docs only; nothing
under src/, cli/, lib/ or tests/ touched. No owed runs.

Open items listed, not decided (stop rule): none in rev 5.4's text. Two points for the manager:
1. `D(2001)` matching `x` at [0-1) is hand-derived (libpcre2 refuses it, so no oracle answer); the
   extract says so.
2. RUN marks are compile-verdict only, taken on `/home/pcrec/projects/pcrec/build/pcrec`
   (binary dated Nov 24, not rebuilt at 98144b86b; stage 2 has not landed, so the answers do not depend on it).

## WHAT CHANGED

- Header: states it is re-cut from rev 5.4, on 2026-12-01, at main 98144b86b; marks legend (RUN with its command, PROMISED).
- Every table row in §2 and §3 gains a mark column. RUN only where all of the row's patterns give the promised
  verdict on today's build (6 rows, all compile-accept); everything else PROMISED. New §7 lists the cell-level RUN verdicts and those that differ today.
- r124 TESTS-4: §2 gains the DEFINE-not-met sentence and `(?<=a(?(DEFINE)(?<=b+))c+)x` @0 (outer); Kelvin cell fixed to carry both orders
  (K + `kx` as well as `k` + K + `x`).
- r127: the `(?|` row gains the three module-day cells (@0, @13, 187 @0); §2 gains the two reference-cycle cells
  `(?<=(x(?<=\2)))(b\1)y` @6 and `(?<=(x\2(?<=c+)))(b\1)y` @0.
- lb-budget side A: §0 sentence, §5 class 6 (D(k) and S(k) chains, libpcre2's 2000/2001 boundary, pcrec accepts, no cell may expect
  "too complicated"), §0's divergence clause names classes 1, 2, 5, 6, and §3 gains the accept cells.
- Removed the internal stamp macro mention, the old ruling id and the sibling extract file names; reworded "rule-0".
- §6.2.8 hunk text (carried in §0) is unchanged by 5.3/5.4 apart from the above; checked each rev 5.3/5.4 caller-visible item
  (CLEAN mark, saturation shortcut, cost items are internal and omitted).

## SELF-CHECK

- grep of the extract for `_VALID_LB|DD-14|sr_d27|la_d27|REQ-OPEN|SCC|CLEAN|budget`: no hits (the one "budget" hit was reworded).
- Each RUN cell was executed: `build/pcrec --features all -o OUT.c --pattern 'P'` over 197 pattern spans
  (38 compile, 151 refuse, 8 need `${v}`); results in the lane scratch dir (not committed).
- libpcre2 boundary facts re-run: `python3 -I docs/dev/lanes/vlbrev53_evidence/lbbudget.py <worktree>` gave D(2000) ok, D(2001) @21788, S(2000) ok, S(2001) @12896.
- Not checked: UTF cells and subject matches (no stage-2 build), the 1500x1000 refusal (taken from the review).

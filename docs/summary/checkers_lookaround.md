# Checkers and lookaround on the DFA
verified: e8d5105b6448e5c604fba9da927b6a7caeddb772 2026-12-18

**State.** [CHECKERS] (the checker mechanism shared with the predicate language) has landed U1-U3 step 4 (U4 onward unbuilt, next toward U7 AHEAD of further optimization: D212 add. 1; step 5, the pinned re-measure, still to do). U3 step 4, the lookaround DEFAULT FLIP, landed 2026-12-14
(merge 0ee804f35): a capture-free lookaround whose body is also assertion-free, cut-free and reference-free with
every repeat bounded (docs/spec/tuning.md §2.32 row 2) now gets a DFA-hosted product artifact by default instead
of the VM program. Atomic, nested, context-node and unbounded-lookahead bodies are not moved (checkers.md "In one page"; U6 or the VM). Design of record:
docs/design/checkers/checkers.md ("U3: the default flip"); architecture docs/design/checkers/checkers_arch.md.
Family umbrella [COND-FAMILY]; first client [ENG-LOOK]'s form.

**Mechanism** (checkers.md "In one page"): a checker reads text already consumed (a global component of the DFA
state, primed from the bytes before the scan: lookbehind forward) or text about to be consumed (a per-thread
obligation: lookahead forward); a thread at ACCEPT with an obligation pending holds a tentative accept. A_CTX
(`\b`, one-character context) is the width-1 instance and stays.

**The owner's rulings** (D206): size policy = a lower bound plus ONE cells budget (16,384), every overflow
DECLINING to the old artifact; a PUBLIC deny `-fno-long-lookaround-dfa` (docs/spec/tuning.md §2.57; stays public though [FLAG-DEMOTE], landed
5a55e750e, D195 add. 1, demoted 20 others: ctx-node §2.32 is now internal key x18) that
restores the pre-flip bytes exactly; a raise-only size dial; add. 4 freezes the bench verdict rule (SLOWER needs
ratio > same-program noise p95 ~1.04); add. 5 accepted the flip with five named slow cells.

**r232** (code round on the flip): identity both ways over 6,227 corpus patterns; 542|579 byte|utf8 movers
vm->dfa; 184,015 answer cells 0 wrong. Speed classes (b159win reproduced the nine slow cells, I-190): F19 long
counted-run lookarounds (`(?<=a{300})c+` x3.1 instr); F20 assertion-only dense find-all (`(?<=foo)` x1.85); F21
`(?<=ab)c+`; F22 superlinear compile before a long lookbehind declines (capped). K190 (`--engine=dfa` names the wrong cause): plan has status.

**Open around it.** [U3-REBENCH] (window b159win: 48 faster / 13 slower of 64 moved, bench O-128 / I-190; open for the
end-alt-z-lb arm decision and the step-5 re-read); [UTF8-RATE] (K189 `(?<=é)x` -e utf8 x4.1; owner ruled a FIXED table at 30%, validated over all 331 Unicode blocks (u8rules/u8ana);
u8bench's table variety goes to the bench, design/ship ahead); [UCP-LOOKBUDGET] (D206 add. 3).

**[FLIP-LOSSES]** (opt lane, started 2026-12-15; bench O-128): two losses vs the VM program; BUILD GO D212 add. 1 (a STOP is revisited
with predicate patterns first); design flipcand_design.md rev 2.3 (D168 add. 5; re-check before unit 4); seam D211; `flip-recovery-bar`: a losing
regime is discussed with the owner before any narrowing.
(1) single-byte skip lost: a two-byte begin set runs a table loop where the VM used memchr (x1.5-x3.1);
(2) early reject lost (x1.09). Census docs/dev/lanes/fliploss1_report.md; spike
docs/dev/lanes/flipspike_report.md: VALIDATED (b) seed-derived pre-verify (needs the k+1-byte window; the
one-byte form was WRONG on `(?<=ab)c?d`) and new (E) skip from every seed state (100% recovery on the four
walk-stuck representatives, same answers on 113 patterns; dense cost: 8 of 87 dense wins shrink, 3
with the peek); (b) recovers ~half the K3 dense loss. REFUTED as tried (a)
one entry per run; REFUTED in scalar form (d) resumable byte search (SIMD form not measured, D210); (c)
memchr2/3 WEAK, to [OPT-A]. Owner: D186, discuss any narrowing first.
(E) = first consumer of [CLASS-RUN-SKIP]. (b) is built as a reject-only FILTER (proof half parked
in [MATCH-KNOWN]). Arch note ACCEPTED (docs/design/dfa_engine/flipcand_arch.md; its addenda: the design
governs). The deny restores both losses today.

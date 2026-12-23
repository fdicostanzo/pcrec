# Checkers and lookaround on the DFA
verified: ea8017a03848c73577ac93ed5ff4996698a84a74 2026-12-23

**State.** [CHECKERS] (the checker mechanism shared with the predicate language) has landed U1-U3 step 4; step 5, the pinned re-measure, is owed. Next is U7, AHEAD of further optimization (D212 add. 1).

U3 step 4, the lookaround DEFAULT FLIP, landed 2026-12-14
(merge 0ee804f35): a capture-free lookaround whose body is also assertion-free, cut-free and reference-free with
every repeat bounded (docs/spec/tuning.md §2.32 row 2) now gets a DFA-hosted product artifact by default instead
of the VM program. Atomic, nested, context-node and unbounded-lookahead bodies are not moved (checkers.md "In one page"; U6 or the VM). Design: docs/design/checkers/checkers.md ("U3: the default flip"), checkers_arch.md.
Umbrella [COND-FAMILY]; first client [ENG-LOOK].

**U7 (`A & B`, `A & ~B`): BUILD GO for U7a-U7e** (D222; design docs/design/checkers/span_row.md rev 3), each with a code round: U7a byte-identical refactors, U7b the optional package (D214, off; `&` off means today's C exactly) and refusals, U7c span rows, U7d emission, U7e public. U7a-U7c landed 2026-12-22; U7d is built (`&` runs as C). No VM. First build: `A&B` and `A&~B` only (D218), an inline flag around `&` refused (D217), no size limit of its own (D219; study [DFA-WIDE-STATES]). Census: 23 of 38 example programs work; over the general limits are 3 of 20 three-filter programs, 8 of 13 larger (span_row.md, "The fail-fast census").

**Mechanism** (checkers.md "In one page"): a checker reads text already consumed (a global component of the DFA
state, primed from the bytes before the scan: lookbehind forward) or text about to be consumed (a per-thread
obligation: lookahead forward); a thread at ACCEPT with an obligation pending holds a tentative accept. A_CTX
(`\b`, one-character context) is the width-1 instance and stays.

**The owner's rulings** (D206): size policy = a lower bound plus ONE cells budget (16,384), every overflow
DECLINING to the old artifact; a PUBLIC deny `-fno-long-lookaround-dfa` (docs/spec/tuning.md §2.57; D195 add. 1) that
restores the pre-flip bytes exactly; a raise-only size dial; add. 4 freezes the bench verdict rule (SLOWER needs
ratio > same-program noise p95 ~1.04); add. 5 accepted the flip with five named slow cells.

**r232** (code round on the flip): identity both ways over 6,227 corpus patterns; 542|579 byte|utf8 movers
vm->dfa; 184,015 answer cells 0 wrong. Speed classes (I-190): F19 long
counted-run lookarounds (`(?<=a{300})c+` x3.1 instr); F20 assertion-only dense find-all (`(?<=foo)` x1.85); F21
`(?<=ab)c+`; F22 superlinear compile before a long lookbehind declines (capped). K190: see plan.

**Open around it.** [U3-REBENCH] (window b159win: 48 faster / 13 slower of 64 moved, bench O-128 / I-190; open for the
end-alt-z-lb arm decision and the step-5 re-read); [UCP-LOOKBUDGET] (D206 add. 3).

**[FLIP-LOSSES]** (opt lane, bench O-128): two losses vs the VM program: (1) single-byte skip (a two-byte begin set runs a
table loop where the VM used memchr, x1.5-x3.1); (2) early reject (x1.09). BUILD GO D212 add. 1 (census C-b1 PROCEED; a STOP is
revisited with predicate patterns first); design flipcand_design.md rev 2.4 (D168 add. 5, item-home b; placement per copy);
`flip-recovery-bar`: a losing regime is discussed with the owner before any narrowing (D186). (b) = reject-only seed-derived
FILTER (proof half parked in [MATCH-KNOWN]); (E) = skip from every seed state, first consumer of [CLASS-RUN-SKIP]. Units: 2a-2d
(byte-identical refactors) LANDED; 3 = kit R-55 (landmark context on PRE entries; landctx_design.md rev 3.1);
LC-0/1a/1b LANDED (kit side; S24 edits per flipcand_arch.md addendum 2026-12-19); 4 = main's lookbehind filter LC, LANDED (abi 117; lever §2.58; its `(?<=é)x` utf8 loss permanent, D212 add. 6).
Unit 4's public off switch is `--memfn=no-pres-ctx`, outside the flag-bit budget (D212 add. 3); the flip deny `-fno-long-lookaround-dfa` avoids both losses.

**Lookbehind search choice** ([LOOK-LOCATE], [UTF8-RATE]; K189): search_kit.md.

# Checkers and lookaround on the DFA
verified: 3ba0b24321b1a02677a74d970f00e9a1686950c0 2026-12-29

**State.** [CHECKERS] (the checker mechanism shared with the predicate language) landed U1-U3 step 4; step 5, the pinned re-measure, is owed. U7 is public (below).

U3 step 4, the lookaround DEFAULT FLIP, landed 2026-12-14: a capture-free lookaround whose body is also assertion-free, cut-free and reference-free with
every repeat bounded (docs/spec/tuning.md §2.32 row 2) now gets a DFA-hosted product artifact by default instead
of the VM program. Atomic, nested, context-node and unbounded-lookahead bodies are not moved (checkers.md "In one page"; U6 or the VM). Design: checkers.md ("U3: the default flip"), checkers_arch.md.
Umbrella [COND-FAMILY]; first client [ENG-LOOK].

**U7 (`A & B`, `A & ~B`): BUILD GO for U7a-U7e** (D222; design docs/design/checkers/span_row.md rev 3): U7a byte-identical refactors, U7b the optional package (D214; `&` and `~` are the FINAL spelling, add. 1; `&` off means today's C exactly) and refusals, U7c span rows, U7d emission, U7e public. U7a-U7e landed (public, pattern_language.md §7.13; off by default). No VM. First build: `A&B` and `A&~B` only (D218), an inline flag around `&` refused (D217), no size limit of its own (D219; study [DFA-WIDE-STATES]). Census: span_row.md, "The fail-fast census".

**Mechanism** (checkers.md "In one page"): a checker reads text already consumed (a global component of the DFA
state, primed from the bytes before the scan: lookbehind forward) or text about to be consumed (a per-thread
obligation: lookahead forward); a thread at ACCEPT with an obligation pending holds a tentative accept. A_CTX
(`\b`, one-character context) is the width-1 instance and stays.

**Rulings** (D206): size policy = a lower bound plus ONE cells budget (16,384), every overflow
DECLINING to the old artifact; a PUBLIC deny `-fno-long-lookaround-dfa` (docs/spec/tuning.md §2.57; D195 add. 1) that
restores the pre-flip bytes exactly; a raise-only size dial; add. 4 freezes the bench verdict rule (SLOWER needs
ratio > same-program noise p95 ~1.04); add. 5 accepted the flip with five named slow cells.

**r232** (code round on the flip): 184,015 answer cells 0 wrong. Slow classes (I-190): F19 long
counted-run lookarounds (`(?<=a{300})c+` x3.1 instr); F20 assertion-only dense find-all (`(?<=foo)` x1.85); F21
`(?<=ab)c+`; F22 superlinear compile before a long lookbehind declines (capped). K190: see plan.

**Open around it.** Step T1 of the moving groups (U5, tag edges, plus an analysis:
docs/design/dfa_engine/tag_design.md §7) landed dark, marks in the finish walk only. U6 must also cover groups inside a lookahead
that overlap or sit on one branch only (plan [CHECKERS]). [U3-REBENCH] (window b159win: 48 faster / 13 slower of 64 moved, bench O-128 / I-190; open for the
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

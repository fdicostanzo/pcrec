# Checkers and lookaround on the DFA
verified: 45aa532bea999bf6743ae8f431f2f8d9453e81d3 2026-12-15

**State.** [CHECKERS] (the checker mechanism shared with the predicate language) has landed U1-U3 step 4 (the later units, U4 onward, are not built; U3's own step 5, the pinned
re-measure, is still to do, plan [CHECKERS] next). U3 step 4, the lookaround DEFAULT FLIP, landed 2026-12-14
(merge 0ee804f35): a capture-free lookaround whose body is also assertion-free, cut-free and reference-free with
every repeat bounded (docs/spec/tuning.md §2.32 row 2) now gets a DFA-hosted product artifact by default instead
of the VM program. Bodies with atomic groups, nested lookarounds or context nodes, and unbounded lookahead
bodies, are not moved (checkers.md "In one page"; U6 or the VM). Design of record:
docs/design/checkers/checkers.md ("U3: the default flip"); architecture docs/design/checkers/checkers_arch.md.
Family umbrella [COND-FAMILY]; first client [ENG-LOOK]'s form (a lookaround is a constraint on the SUBJECT).

**Mechanism** (checkers.md "In one page"): a checker reads text already consumed (a global component of the DFA
state, primed from the bytes before the scan: lookbehind forward) or text about to be consumed (a per-thread
obligation: lookahead forward); a thread at ACCEPT with an obligation pending holds a tentative accept. A_CTX
(`\b`, one-character context) is the width-1 instance and stays.

**The owner's rulings** (D206): size policy = a lower bound plus ONE cells budget (16,384), every overflow
DECLINING to the old artifact; a PUBLIC deny `-fno-long-lookaround-dfa` (docs/spec/tuning.md §2.57) that
restores the pre-flip bytes exactly; a raise-only size dial; add. 4 freezes the bench verdict rule (SLOWER needs
ratio > same-program noise p95 ~1.04); add. 5 accepted the flip with five named slow cells.

**r232** (the code round on the flip): identity proven both ways over 6,227 corpus patterns (default = the old
lever's program; deny = the old default); 542|579 byte|utf8 movers vm->dfa; 184,015 answer cells 0 wrong.
Speed classes it named (the coordinator re-ran F19 x3.10 instructions, F20 x1.85, F21(a) x1.48, and the bench window
b159win later reproduced the nine named slow cells, I-190; F21(b) and F22 were critic-measured only): F19 long counted-run
lookarounds on subjects carrying the run (`(?<=a{300})c+` x3.1 instr); F20 assertion-only patterns dense
find-all (`(?<=foo)` x1.85); F21 `(?<=ab)c+`, `(?<!ab)c+\d{4}`; F22 superlinear compile before a long
lookbehind declines (capped). Contract fix: K190 (`--engine=dfa` named the hosted lookaround, not the real
VM-only cause), which r232 ruled to FIX at the class level (planned; check the plan for its status). r232.

**Open around it.** [U3-REBENCH] (the first post-flip window b159win RAN 2026-12-14/15, 48 faster / 13 slower of 64
moved, answered in bench O-128 / our I-190; the row stays open for the end-alt-z-lb arm decision and the step-5
re-read); [UTF8-RATE] (K189 `(?<=é)x` -e utf8 x4.1: the
priors pick lead byte 0xC3; owner question utf8-weighting open); [UCP-LOOKBUDGET] (D206 add. 3).
[NEVER-MATCH] holds the owner's `^(?=ab)a(?<=ab)` witness.

**[FLIP-LOSSES]** (opt lane, started 2026-12-15; bench O-128): two losses vs the VM program.
(1) single-byte skip lost: a two-byte begin set runs a table loop where the VM used memchr (x1.5-x3.1);
(2) early reject lost (x1.09). Census docs/dev/lanes/fliploss1_report.md; spike
docs/dev/lanes/flipspike_report.md: VALIDATED (b) seed-derived pre-verify (needs the k+1-byte window; the
one-byte form was WRONG on `(?<=ab)c?d`) and new (E) skip from every seed state (100% recovery on the four
walk-stuck representatives, no answer difference on 113 patterns, but a dense cost: 8 of 87 dense wins shrink, 3
with the peek, "to settle in design"); (b) recovers about half of the K3 dense loss in cycles. REFUTED as tried (a)
one entry per run; REFUTED in scalar form (d) resumable byte search (SIMD form not measured, D210); (c)
memchr2/3 WEAK, moved to [OPT-A]. Next: the architecture note for (b)+(E) was drafted (lane flipcand) and review
r235 on main says NOT ACCEPTED, revise: rev 2 is the next step. Scalar first (D210). The deny restores both
losses today.

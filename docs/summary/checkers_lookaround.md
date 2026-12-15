# Checkers and lookaround on the DFA
verified: 45aa532bea999bf6743ae8f431f2f8d9453e81d3 2026-12-15

**State.** [CHECKERS] (the checker mechanism shared with the predicate language) has landed U1-U3; U3 step 4,
the lookaround DEFAULT FLIP, landed 2026-12-14 (merge 0ee804f35): capture-free regular lookarounds with bounded
bodies now get a DFA-hosted product artifact by default instead of the VM program. Design of record:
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
Speed classes it named (SUSPECTED, routed to the re-bench [U3-REBENCH] / bench I-188): F19 long counted-run
lookarounds on subjects carrying the run (`(?<=a{300})c+` x3.1 instr); F20 assertion-only patterns dense
find-all (`(?<=foo)` x1.85); F21 `(?<=ab)c+`, `(?<!ab)c+\d{4}`; F22 superlinear compile before a long
lookbehind declines (capped). Contract fix: K190 (`--engine=dfa` named the hosted lookaround, not the real
VM-only cause). r232.

**Open around it.** [U3-REBENCH] (blocked on the bench); [UTF8-RATE] (K189 `(?<=é)x` -e utf8 x4.1: the
priors pick lead byte 0xC3; owner question utf8-weighting open); [UCP-LOOKBUDGET] (D206 add. 3).
[NEVER-MATCH] holds the owner's `^(?=ab)a(?<=ab)` witness.

**[FLIP-LOSSES]** (opt lane, started 2026-12-15; bench O-128): two losses vs the VM program.
(1) single-byte skip lost: a two-byte begin set runs a table loop where the VM used memchr (x1.5-x3.1);
(2) early reject lost (x1.09). Census docs/dev/lanes/fliploss1_report.md; spike
docs/dev/lanes/flipspike_report.md: VALIDATED (b) seed-derived pre-verify (needs the k+1-byte window; the
one-byte form was WRONG on `(?<=ab)c?d`) and new (E) skip from every seed state (recovers 100% of the x10-x25
K1 movers); REFUTED (a) one entry per run and (d) resumable memchr; (c) memchr2/3 WEAK, moved to [OPT-A]. Next:
an architecture note for (b)+(E). Scalar first (D210). The deny restores both losses today.

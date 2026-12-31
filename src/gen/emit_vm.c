/* The backtracking VM as EMITTED SPECIALIZED C (docs/design/backtracking_vm/engine_m4.md §2).
 *
 * THERE IS NO INTERPRETER. APPROACH's opening sentence is that the generated
 * matcher "has no runtime interpreter, no dispatch tables to walk
 * generically", and a backtracking VM is the construct most likely to smuggle
 * one back in — the textbook shape is a bytecode array plus a `switch` in a
 * loop. So the pattern's program IS the emitted control flow: one label per
 * pattern position, every continuation resolved at compile time into a
 * fallthrough or a direct `goto`, and exactly ONE indirect jump in the whole
 * function — the `goto *` at the fail label, which fires once per backtrack
 * and never per byte (§2.7: the VM has no per-byte dispatch, so D13's
 * table-vs-computed-goto arbitration simply does not arise here).
 *
 * [CC-CLANG] THE ONE EXCEPTION, AND IT IS ZERO RATHER THAN A SECOND ONE. A
 * FRAMELESS program — no `RX_PUSH` and no `RX_CALL` site anywhere in the
 * tree (`has_push` in `pcrec_emit_vm`, e.g. a straight-line `(a)b` or a
 * bounded repeat entirely on the counter rung) — never lets
 * `run->resume_depth` leave 0, so the fail label's pop-and-resume dispatch
 * is unreachable and is OMITTED rather than emitted dead: that artifact has
 * ZERO indirect jumps, not a second one. clang refuses an indirect goto in a
 * function with no address-of-label expression at all ("indirect goto in
 * function with no address-of-label expressions"), which is exactly the
 * shape a frameless program's dispatch would otherwise be; gcc accepts it.
 * The relation `tests/codegen/run_codegen_tests.sh`'s `[DD-14-RECURSION rule
 * 1]` asserts is therefore `(has_push ? 1 : 0) + shared-callee-bodies`, not
 * an unconditional `1 + ...`.
 *
 * The five decisions the emitted shape encodes (§2.2):
 *   1. One function per pattern. Label addresses are function-local, which is
 *      fine WITHIN a call — APPROACH §6's A-4/A-5 "&&label does not survive a
 *      return" is a STREAMING constraint, not a within-call one.
 *   2. The fail label is the only backtracker and the only indirect jump.
 *   3. Greedy vs lazy is WHICH SIDE IS THE FALLTHROUGH. Greedy pushes the
 *      exit and falls into the body; lazy pushes the body and falls into the
 *      exit. No flag is consulted at run time (D18: options compile away,
 *      applied to quantifier preference).
 *   4. Alternation is the same shape, as a CHAIN — one live frame per
 *      alternation at any instant, not one frame per untried branch.
 *   5. Position is a plain local, restored from the resume frame, never
 *      trailed. So is the §2.5 cursor (D44/R21 E-4: a resume frame IS its
 *      save point, the same relationship `pos` has to every frame).
 *
 * BACKTRACKING IS AN EXPLICIT ARRAY, NEVER C RECURSION (§2.3), for three
 * independent reasons any one of which suffices: this project has already
 * paid for unbounded recursion on pattern structure twice (DD-10, D10); D19's
 * 128 KB thread-stack budget is a real number and a recursive matcher's depth
 * is data-dependent; and you cannot portably check C stack depth, while DD-2
 * requires that you check something.
 *
 * WHAT THIS FILE DOES NOT DO, deliberately (§6.4, and the [M4.5] scope line):
 * no DFA islands, no accept-list islands, no auto-possessification, no
 * RX_HYBRID_MIN threshold, no trie-factored first-byte switch. Those are
 * M4.6's, and several of them are gated on measurements nobody has taken.
 * The §2.5 cursor ladder lands at its two lowest rungs (see vm_det_seq).
 */

#include <limits.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
/* [M6.5.2] the encoding seam's ENTRY IDS. This emitter names two of them (the
 * backreference compare and its caseless twin) as it emits their calls; the
 * TEXT of every entry stays in src/enc/, which is DD-12 (7)'s whole
 * point — nothing here knows what an encoding does, only which entries this
 * artifact needs. */
#include "enc/enc.h"
#include "gen/callsite_rows.h"
/* [CLS-TREE] S4 the class-matcher kit: a wide class's VM test is one
 * decode plus one of its matchers (docs/design/cls_tree_design.md §2.2). */
#include "gen/clskit.h"
/* [MEMFN] M1b the VM's literal-run compares are a kit site (VMRUN,
 * docs/design/memfn/integration.md §15.6, §R4.8). */
#include "gen/memfn_sites.h"
/* [VMREC] (a) the matcher body as typed records: every statement of the
 * body is built through vm_stmt.h and printed by its kind's one renderer. */
#include "gen/vm_stmt.h"

/* ---- capacities ------------------------------------------------------------
 *
 * BRING-UP PLACEHOLDERS, and stated as such (§4.6, D12: budgets come from
 * measured medians, and there is no measurement yet — [M4.6] takes it by
 * running the corpus and the bench matrix with the counter instrumented and
 * setting the default from the maximum any legitimate pattern needs, with a
 * stated margin). What is NOT a placeholder is the MECHANISM and the honest
 * stamping: whatever these numbers are, rx_info says what the artifact
 * actually enforces.
 *
 * PCRE2's own match_limit default (10,000,000) is explicitly NOT adopted: its
 * unit is internal match() calls, which it also spends on non-backtracking
 * recursion, where ours is resumptions. Copying the number would be false
 * precision dressed as compatibility, which D26 tier 3 exists to prevent.
 *
 * The two array caps are bounded by D19's 128 KB thread stack rather than
 * chosen for generosity: rx_run_state is a LOCAL of the search entry, a resume
 * frame is 24 B and a trail entry 16 B (D44.1's measured per-entry constants),
 * so 2048 + 3072 is ~96 KB — a large but survivable share of that budget
 * (~32 KB remains for the entry's scalars and callees), and the reason the
 * residual unbounded class carries a stamped subject_ceiling instead of
 * pretending the limit is not there. RECALIBRATED [M4.6a] 2026-08-17 (was
 * 1024/1536 ≈ 49 KB, a bring-up value): the corpus-and-scale sweep
 * (docs/design/backtracking_vm/m46a_impl/) measured the shipped default's real reach on the
 * exposed shape class (same-trailing-byte capturing alternations, which miss
 * the revdet rung and fall to frames-unbounded) at a 256-byte
 * subject_ceiling — small for legitimate multi-token text; 2x doubles reach
 * to ~512 bytes and is the maximum headroom-preserving step under D19
 * (~2.6x is the absolute fit). Multi-KB reach needs an ENGINE change
 * (cursor/revdet eligibility for same-trailing-byte alternations), not this
 * knob. */
/* [LIM-1] (D90, 2026-08-30) VM_DEFAULT_RESUME_FRAMES/_TRAIL_FRAMES and
 * VM_MAX_AUTO_RESUME_FRAMES/_TRAIL_FRAMES are now GENERATED from
 * src/core/limits.def — the single derivation `pcrec --list-limits` dumps
 * and docs/spec/limits.md §3.2 is checked against. This comment's own
 * PROVENANCE PROSE is unchanged; only the mechanical `= value,` lines moved,
 * and the numbers are unchanged (2048/3072 both pairs). Exact sizing (§2.5:
 * "where the pattern's dynamic depth is statically bounded the emitter
 * computes the exact requirement") is clamped by the AUTO pair. Past the
 * clamp the requirement is bounded but does not fit the stack budget, so the
 * artifact enforces the clamp and says so. RECALIBRATED [M4.6a] 2026-08-17
 * with the DEFAULT pair (was 1024/1536): the two pairs are distinct knobs —
 * the AUTO pair caps the large-BOUNDED class's exact sizing, the DEFAULT
 * pair serves the UNBOUNDED class — but both emit the same two arrays under
 * the same D19 arithmetic, so they move together or the calibration is
 * half-landed (measured: changing only the AUTO pair left
 * `((a)|ab){0,4000}c` at 1024 frames / ceiling 307, which is how the
 * two-knobs fact was discovered). */
#define PCREC_LIMIT_EMIT_VM(name, value, unit, kind, override, anchor, desc, default_name) \
    enum { name = (value) };
#include "core/limits.def"
#undef PCREC_LIMIT_EMIT_VM

enum {
    /* [OPT-1] THE FAST TIER'S BYTE BUDGET (docs/design/two_tier_entry.md §3).
     * A THIRD knob, and it caps neither of the two above: it is how much of
     * the un-suffixed entry's own STACK FRAME the run state and its two arrays
     * may occupy, which is a different question from how much capacity the
     * artifact enforces.
     *
     * WHY A BYTE COUNT AND NOT A FRAME COUNT. The cost being avoided is gcc's
     * stack-clash probe, and gcc probes per PAGE of the frame, so the budget
     * is denominated in the unit the compiler charges in. A frame count would
     * mean something different on every artifact (24 B/frame call-free, 40
     * call-bearing, 32/48 under --trace) and would have to be re-derived every
     * time the frame layout moved.
     *
     * WHY 3072 AND NOT 4096. gcc's default guard size is one 4 KB page
     * (`--param stack-clash-protection-guard-size=12`), and the two arrays are
     * not the whole frame: `slot_values[NSLOTS]` (charged against this budget,
     * since it is on the same frame), the run state's scalars, the `rx_ctx`,
     * and whatever `<prefix>_run` and `<prefix>_match_anchored` spill when gcc
     * inlines them into the entry — both are `static`, so it may. 1 KB of
     * headroom for those. The number is a CLAIM about the frame gcc will
     * build, and it is ASSERTED against `gcc -fstack-usage` rather than
     * trusted: tests/codegen/run_tiered_entry.sh check (c) and
     * tests/thread/run_stackdepth_tests.sh's fast-frame arm both read the real
     * frame, so a layout change that busts the page goes red here rather than
     * silently retiring the optimization. */
    VM_FAST_TIER_BYTES = 3072,
    /* Below this the fast tier escalates on nearly every subject and two runs
     * cost more than one, so the artifact is emitted single-tier instead
     * (two_tier_entry.md §3.1, case 3). */
    VM_FAST_TIER_MIN = 16
};

/* §4.6's budget, named rather than spelled inline. RULED 500,000,000 (D51
 * ruling 3, 2026-08-17) — was 1,000,000, a bring-up placeholder.
 *
 * WHY IT MOVED, and it is D49's own failure-direction asymmetry applied
 * consistently rather than a new argument. [M4.6a]'s calibration measured an
 * ORDINARY capturing repeated-alternation shape — `(a|b)+c`-shaped, the stuff
 * of log and token parsing — costing steps LINEARLY in subject length even on
 * its optimized rung, about 0.5 steps per byte, so 4,000,002 steps at 8 MB.
 * At 10^6 the shipped default refused a legitimate 2 MB match. At 500M both
 * bounds tolerate roughly 1 GB of ordinary subject, which is parity with the
 * work bound's own ruled ~10^9. Too LOW is a wrong answer on the shipped
 * path; too high costs diagnostic-path time on a pathological one, and only
 * the first is an error a caller cannot see.
 *
 * WHAT IT COSTS, accepted with eyes open: at the measured ~50M steps/s the
 * worst-case delay before an honest refusal is about ten seconds. DD-2 is
 * ROBUSTNESS, not a latency guarantee, and D22 says so.
 *
 * WHY IT LANDS WITH MRL AND NOT BEFORE. Post-MRL the K23 resident costs one
 * step, so the ratchet's known_fail entry flips because the DEFECT is fixed.
 * Raising the budget first would have flipped the same test by outspending
 * the explosion — 10.6M steps against a 500M budget — and left the class
 * itself untouched one size up (`(a{11,22}){11,50}` needs 111M, and the law
 * climbs ~11x per unit of m). The two changes are ordered so the test that
 * moves says what it means.
 *
 * The 20M measured-conservative option is the road not taken; it is recorded
 * in docs/design/backtracking_vm/m46a_impl/'s proposal table. A bring-up-calibrated value the
 * project can move again with evidence, in [M4.6a]'s own posture.
 *
 * [LIM-1] (D90) generated above, with VM_DEFAULT_WORK_BUDGET below, from the
 * same src/core/limits.def include this file's own DEFAULT_RESUME_FRAMES
 * block already uses — value unchanged (500,000,000LL). */

/* [ENG-BREP counter-K] The THIRD bound's default (D47 SECOND ADDENDUM
 * settlement 4; the VALUE ruled at D49). Its unit is a WORK UNIT — one frame
 * discarded at a cut, one iteration of a frameless scan — and it is a
 * SEPARATE counter from the step budget, which keeps its exact meaning of one
 * backtrack resumption. Nothing is scaled into anything.
 *
 * WHY 10^9 AND WHAT IT COSTS, because the number is a judgement and not a
 * measurement. A frameless scan charges one unit per subject byte, so an
 * ordinary single-pass linear match reaches this bound at roughly 1 GB of
 * subject, and the possessify quadratic (n^2/2 units) trips at n ~= 45,000,
 * about a second of work. The measured alternative was ~1.6x10^7 — the value
 * commensurate with a backtrack resumption at the MEASURED 16:1 work ratio
 * (a resumption costs about 16 scan iterations; counterk_design.md 7.4) —
 * which would trip the quadratic at n ~= 5,700 but refuse ordinary linear
 * matching above ~16 MB. D49 took 10^9 on the failure-direction asymmetry:
 * too high costs diagnostic-path time, too low is a WRONG ANSWER on the
 * shipped path.
 *
 * A BRING-UP VALUE in exactly the sense VM_DEFAULT_STEP_BUDGET is one — D12
 * rules budgets come from measured medians, and [M4.6] takes the measurement
 * for both. This is NOT in src/core/limits.h, and deliberately: that file's
 * own inclusion rule is "a number belongs here if changing it changes what
 * pcrec ACCEPTS, REJECTS or PROMISES", and a runtime give-up budget changes
 * none of the three at compile time. It lives beside its two siblings — the
 * home is EMIT_VM in limits.def, catalogued but not relocated ([LIM-1]). */

/* The §2.5 cursor rung only fires for bodies whose emitted inline test stays
 * small; past this the body goes to the frames rung, which is correct and
 * merely costs frames. Keeps `(?:abcdef){3}*`-shaped bodies from emitting a
 * wide conjunction for no gain. */
enum { VM_MAX_STRIDE = 32 };
/* [MEMFN] M6 (C14, Q-R10-3): every admitted stride is ONE kit site, VMSPAN at
 * 1 and VMSTRIDE above, one SET term per position, so the kit's term bound
 * must hold the widest body this rung admits. */
_Static_assert(MF_MAX_TERM >= VM_MAX_STRIDE,
               "a cursor-rung body's positions (VM_MAX_STRIDE) must fit one "
               "memfn predicate (C14)");

/* Capture groups a cursor-rung body may contain. A body of stride <= 32 can
 * still nest arbitrarily many groups (`((((a))))` is four groups in one byte),
 * so this is NOT implied by VM_MAX_STRIDE and needs its own bound.
 *
 * [LIM-1] (D90, 2026-08-30): this is a BARE ALIAS of PCREC_MAX_REVDET_BODY_
 * GROUPS (limits.h), not a second independently-chosen 64 — the survey that
 * built src/core/limits.def found the two were the SAME NUMBER FOR THE SAME
 * REASON at two sites (limits.h's own comment on PCREC_MAX_REVDET_BODY_GROUPS
 * already said so: "Same number and same reason as the cursor rung's own
 * VM_MAX_BODY_CAPS"), which is exactly the two-homes shape a sabotage row
 * now guards (tests/mech/sabotages/S209_vm_max_body_caps_delinked.sh). */
#define VM_MAX_BODY_CAPS PCREC_MAX_REVDET_BODY_GROUPS

/* ---- the emitter's state -------------------------------------------------*/

/* ---- [M4.5c] the emitted-program LISTING (DD-8, engine_m4.md S10) --------
 *
 * S10's ONE constraint is load-bearing and it is the reason this is an EVENT
 * STREAM rather than a second walk over the AST: "the dump must be derived
 * from the same structure the emitter walks, never a parallel description — a
 * second source of truth for what the VM does is worse than no dump."
 *
 * So every event below is appended by the SAME call that writes the
 * corresponding C. `vm_lbl` writes a label and records one; `vm_push` writes an
 * RX_PUSH and records one; `vm_set` writes an RX_SET and records one. There is
 * no code path that can emit a label without recording it, because there is no
 * second way to emit a label.
 *
 * Every SECTION of the listing is then a VIEW over that one stream — the
 * program listing, the choice-point summary with its preference order, the
 * slot map, the island list and the callout list are all filters, so they
 * cannot disagree with each other either. Two sections drifting apart is the
 * same failure as the dump drifting from the emitter, one level down.
 *
 * The `role` strings are the only content that is not mechanically derived,
 * and they are decoration: they say WHY a choice point exists, never that one
 * does. The structural check (tests/codegen/run_ir_listing.sh) pins the
 * derivable half — label set, push count, slot set — against the emitted C. */
typedef enum {
    VE_LABEL,    /* a: label id                                    */
    VE_CLASS,    /* a: class pool id, b: next label                */
    VE_PUSH,     /* a: resume label id                             */
    VE_SET,      /* a: slot_values slot                            */
    VE_GOTO,     /* a: target label id                             */
    VE_FAIL,
    VE_ACCEPT,
    VE_ASSERT,   /* text: the assertion's name                     */
    VE_NOTE,     /* text: an inline note on the current label      */
    VE_ISLAND,   /* reserved: no producer (engine_m4.md S6.3)      */
    VE_CALLOUT,  /* reserved: no producer (module 'callouts')      */
    VE_RUNG,     /* [D46] a: the A_REP's own entry label id,
                  *       b: VmRungKind ordinal                     */
    VE_STRAT,    /* [ENG-BREP] a: the A_REP's own entry label id,
                  *       b: VmStratKind ordinal                    */
    VE_CUT,      /* [ENG-BREP] a: the cut-mark slot_values slot    */
    VE_PRUNE,    /* [M4.6d] a: the A_REP's own entry label id,
                  *       b: VmPruneKind ordinal                    */
    /* [DD-14 wave B+C] the SUBROUTINE CALL's two events. Both write C, so
     * unlike VE_RUNG/VE_STRAT/VE_PRUNE they belong in the PROGRAM trace:
     * a call and a return are things that EXECUTE. */
    VE_CALL,     /* a: the callee region's entry label id,
                  *    b: the return label id                       */
    VE_RETURN,   /* a: the callee region's entry label id           */
    /* [OPT-LITSCAN] S2a one run compare consuming a literal run: a: its
     * length, b: next label, text: the run's bytes as the listing shows them */
    VE_LIT,
    /* [CLS-TREE] S4 one decode + kit test consuming ONE CHARACTER of a wide
     * class: a: its wide pool id, b: next label */
    VE_WCLASS
} VEKind;

/* [D46] the S2.5 rung ladder's own small named value set, ONE PER
 * QUANTIFIER BODY (never per artifact — vm_cursor_fits is consulted once
 * per A_REP node, at this file's own three call sites, so two quantifiers
 * in one pattern can and do land on different rungs). Bit values, not
 * sequential ordinals, because the compile-time macro is a SUMMARY BITMASK
 * over however many distinct rungs one program's quantifiers actually use. */
typedef enum {
    VM_RUNG_CURSOR           = 0,  /* index into vm_rung_bit[], not a bit */
    VM_RUNG_FRAMES_BOUNDED   = 1,
    VM_RUNG_FRAMES_UNBOUNDED = 2,
    /* [ENG-BREP] engine_m4.md §2.5's REVERSE-DETERMINISTIC rung, between the
     * cursor and the frames: ONE body copy, a deterministic forward scan, one
     * resume frame for the whole loop, and a backward walk over the reversed
     * body for the retreat and for §3.4's last-iteration captures. */
    VM_RUNG_REVDET           = 3,
    /* [ENG-BREP] the COUNTER rung, the ladder's last step before replication:
     * ONE body copy per K iterations plus a TRAILED iteration counter, so the
     * emitted size of a bounded repeat stops being a function of its COUNT.
     * It sits BELOW revdet — a body that admits the backward walk should take
     * that rung, which owes no per-iteration frames at all; the counter rung
     * is what catches the bodies both earlier rungs decline. */
    VM_RUNG_COUNTER          = 4
} VmRungKind;
enum { VM_NRUNG = 5 };
static const unsigned vm_rung_bit[VM_NRUNG] = { 0x1u, 0x2u, 0x4u, 0x8u, 0x10u };
static const char    *const vm_rung_kindname[VM_NRUNG] =
    { "cursor", "frames-bounded", "frames-unbounded", "revdet", "counter" };

/* [ENG-BREP/D46] the LADDER's first rung as its own small named value set,
 * sitting BESIDE the rung rather than inside it: a possessified quantifier
 * still takes a rung (it is the rung's machinery that shrinks), so folding
 * possessification into VmRungKind would make the two facts compete for one
 * value. Same bitmask shape and same reason — the strategy is chosen PER
 * A_REP, so an artifact whose quantifiers differ needs a mask, not a scalar.
 *
 * The do-or-die half D47.3 moves to observability rides on this: under
 * `--harness=no-possessify` the POSSESSIVE bit must not appear in any artifact, and
 * tests/possessify/run_possessify_tests.sh asserts exactly that rather than
 * trusting the flag. */
typedef enum {
    VM_STRAT_POSSESSIVE   = 0,   /* index into vm_strat_bit[], not a bit */
    VM_STRAT_BACKTRACKING = 1
} VmStratKind;
static const unsigned vm_strat_bit[2] = { 0x1u, 0x2u };
static const char    *const vm_strat_kindname[2] =
    { "possessive", "backtracking" };

/* [M4.6d] MINIMUM-REMAINING-LENGTH PRUNING, the ladder's THIRD observable
 * axis, in the same shape and the same place as the two above and for the
 * same reason: whether a quantifier carries an MRL bound is decided PER
 * A_REP — it depends on that quantifier's own FOLLOW-MIN, so `(a{2,4}){3,9}b`
 * clamps at every replica and `(a{2,4}){3,9}` clamps at none — and a scalar
 * "is this artifact pruned" would lie on the mixed case.
 *
 * The distinction the two values draw is between "a bound exists here and is
 * emitted" and "the analysis ran and produced ZERO", which are very different
 * facts about an artifact and would otherwise be indistinguishable from the
 * outside. A quantifier whose follow needs no bytes (the trailing `{10,50}`
 * of `(a{10,20}){10,50}` past its tenth replica) has `minrest == 0` and gets
 * no clamp: correct, and nothing to see. An artifact where EVERY quantifier
 * reads UNCLAMPED is either a pattern with no length constraint at all or a
 * threading bug, and only the stamp can tell a test which.
 *
 * D47.3's do-or-die half rides on this exactly as it does on the strategy
 * mask: under `--harness=no-length-prune` the CLAMPED bit must not appear in any
 * artifact, and tests/mrl/run_mrl_tests.sh asserts that rather than trusting
 * the flag. */
typedef enum {
    VM_PRUNE_CLAMPED   = 0,   /* index into vm_prune_bit[], not a bit */
    VM_PRUNE_UNCLAMPED = 1
} VmPruneKind;
static const unsigned vm_prune_bit[2] = { 0x1u, 0x2u };
static const char    *const vm_prune_kindname[2] =
    { "clamped", "unclamped" };

typedef struct {
    VEKind      k;
    int         a, b;
    const char *role;   /* arena-owned; NULL when there is nothing to say */
} VEvent;

/* [CLS-TREE] S4 one entry of the wide class pool: a distinct code-point set
 * (the node's own `u.wcls`, never copied) and the matcher form the `--tune`
 * class table chose for it. The matcher is `<prefix>_wcls<index>`. */
typedef struct {
    const PcrecCpRange *iv;
    int                 n;
    ClsChoice           ch;
} VmWcls;

/* [OPT-CLSPACK] one distinct TABLE READ the program wrote: class `ci`
 * tested on byte expression `byte` (arena-owned). The finished program's
 * reads are re-spelled from this list if the table selection picks the atom
 * table (`vm_cls_tables`). */
typedef struct {
    int         ci;
    const char *byte;
} VmTabRead;

/* [DD-14 wave B+C] `Cost` gains a TAG and is forward-declared here, because
 * `Vm` now carries the per-region cost memo and `Vm` is defined first. The
 * struct's own definition and every comment on it are unmoved. */
typedef struct Cost Cost;

/* Groups `lo`..`hi`, a run of consecutive numbers in one region's body. */
typedef struct { int lo, hi; } VmRun;

typedef struct {
    Ctx      *cx;
    VmBody   *sb;         /* the body's ONE writer (vm_stmt.h): every statement
                           * is a record printed by its kind's renderer */
    const char *p;        /* --prefix */
    const char *up;       /* uppercased prefix — GenNames.upper, shared */
    int       nlabel;
    int       ngroups;    /* capturing groups (0 when --no-captures) */
    bool      emitted_prefilter; /* a `<prefix>_prefilter` DFA pair was written
                                  * — what the listing reports; NOT the same
                                  * question as `job->fit.prefilter` */
    bool      has_push;   /* [CC-CLANG fix] this artifact pushes a resume
                            * frame somewhere — `emitted_push || has_linked_calls`,
                            * derived once in `vm_plan_entry` and read by the
                            * FRAMELESS stamp, the entry-rung ladder and the
                            * fail label's pop-and-resume dispatch */
    int       ncaps;      /* the REPORTED capture count, which `--no-captures`
                            * pins at 1 whatever the slot layout holds (§6.3,
                            * and §10's measured row: `--no-captures '(a)\1'`
                            * must still MATCH "aa" and deliver no group
                            * offsets). NOT `ngroups + 1` in general. */
    long long root_minw;  /* [DD-14.EMPTY] `pcrec_minw(root)`, read in vm_init
                            * where the call-graph fixpoint is final. The
                            * search entry guards on it; the listing stamps
                            * it. See vm_init for why here and not in
                            * `select_engine.c`. */
    int       nguard;     /* empty-iteration guard slots assigned so far */
    int       nguard_total; /* the count vm_count_slots found: the low-water
                             * slots sit ABOVE all of them, so their base can
                             * only be computed from the TOTAL, never from
                             * the running assignment counter */
    int       nlow;       /* cursor low-water slots assigned so far */
    int       nlow_total; /* the count vm_count_slots found — vm_slot_mark's
                           * base, for vm_slot_low's own reason. The WHOLE
                           * `low` family: span lows plus lookbehind lows */
    int       nlblow;     /* [VLOOKBEHIND] lookbehind lows (one per varying
                           * branch) assigned so far: the family's top
                           * sub-block, vm_slot_lblow */
    int       nlblow_total;
    int       nmark;      /* [ENG-BREP] possessive cut-mark slots so far */
    int       nmark_total;
    int       nrev;       /* [ENG-BREP] revdet LOOPS so far (3 slots each) */
    int       nrev_total;
    int       nctr;       /* [ENG-BREP counter-K] counter LOOPS so far, one
                           * TRAILED iteration-counter slot each. Trailed and
                           * not a local: RULED (R25 ASK 3), and the saving the
                           * design note proposed for the possessive arm was a
                           * MANDATORY-PHASE MISCOMPILE — the mandatory copies
                           * have no cut between them, so a body-internal frame
                           * from iteration 1 resumes reading a stale local and
                           * `(?:a|bc){3}+` runs one iteration where it must run
                           * three. */
    int       nctr_total;
    /* [M6.6.2] THE LOOKAROUND's TWO SLOT FAMILIES (design §3.3's per-shape
     * table, §3.7's budget). They sit at the TOP of the layout, ABOVE the
     * pending block, so every base below them is unmoved and a
     * lookaround-FREE artifact's slot numbering is byte-identical to what it
     * always was — which is the property tests/codegen/run_lookaround_
     * identity.sh's FREE bucket asserts.
     *
     * TWO FAMILIES AND NOT ONE, and it is not bookkeeping: which of them a
     * given lookaround allocates is READ OFF ITS FLAGS (`vm_look_needs_mark`
     * / `vm_look_needs_pos` below), so "no mark slot was allocated" is how a
     * reader tells a NON-ATOMIC form from an atomic one in the emitted C and
     * in `--emit-ir` (§3.6). It is at most two per lookaround and sometimes
     * one — never a flat two. */
    int       nlookmark;        /* SLOT_LOOK_MARK<n> assigned so far */
    int       nlookmark_total;  /* SLOT_LOOK_MARK<n> slots overall, this
                                  * artifact's seventh slot family */
    int       nlookpos;         /* SLOT_LOOK_POS<n> assigned so far */
    int       nlookpos_total;
    /* [M6.5.2] PUBLISH-AT-CLOSE's bookkeeping, and it is a PRE-COMPUTED MAP
     * rather than a running counter, unlike every slot family above it.
     *
     * `pend_of[g]` is group g's PENDING slot index (0-based within the pending
     * block) or -1 for a group no backreference names. The marked set is a
     * property of the whole tree — the union of every `A_BREF`'s `refs` —, so
     * it is known before the walk begins and there is nothing to assign as the
     * walk proceeds. That is also what makes the cost claim checkable: an
     * unmarked group's emitted code is byte-identical to what it always was,
     * because `pend_of[g] < 0` selects the pre-[M6.5] arm.
     *
     * `npend_total` sizes the block; both are zero for every pattern with no
     * backreference, so the layout below the pending block never moves. */
    const int *pend_of;
    int        npend_total;
    /* [M6.5.2] the residual entries this artifact turns out to need, OR'd as
     * the A_BREF arm emits each call. Copied to `Job.enc_mask` before the
     * prologue, which is what makes "the artifact declares exactly the entries
     * it calls" true by construction rather than by a second analysis. */
    unsigned   enc_mask;
    int       unroll_k;   /* [ENG-BREP counter-K] K, resolved ONCE from the
                           * options (PCREC_DEFAULT_UNROLL_K when unset). One
                           * per artifact, never per quantifier — D47 ADDENDUM
                           * holds eng_brep_design.md §4.5 strictly. Read here
                           * rather than at each site so the emitter and the
                           * two pre-passes cannot disagree about it. */
    int       nrevcaps;   /* the largest capture-group count any one revdet
                           * body has — sizes the SHARED recovery locals. One
                           * array serves every revdet loop because a walk's
                           * results are PUBLISHED into slot_values before control
                           * leaves the loop, so nothing outlives its own
                           * commit. */
    int       nocap;      /* [ENG-BREP] >0 while emitting (or costing) a revdet
                           * loop's FORWARD body, where capture writes are
                           * SUPPRESSED: they are what would otherwise make the
                           * trail grow per iteration, and they are redundant,
                           * because §3.4's backward walk recovers every one of
                           * them from the committed span. A counter rather
                           * than a bool so a nested construct cannot clear a
                           * suppression it did not set. */
    long long npush;      /* [M4.5c fix] emitted RX_PUSH sites, counted in the
                           * pre-pass. Reported in the listing so a check can
                           * hold it against the artifact; not itself a cap. */
    bool emitted_push;    /* [CC-CLANG fix, 2026-09-01] set by vm_push_at, the
                           * ONE primitive that writes a push (either tracing
                           * spelling), in the same call that writes the bytes
                           * — vm_rung_mark's pattern, so the fail label's
                           * dispatch gate cannot drift from the program text.
                           * NOT the pre-pass's npush, whose counter-rung
                           * unbounded arm once went negative and omitted the
                           * dispatch from a program with ten live pushes. */
    long long nlitrun;    /* [OPT-LITSCAN] S2a literal-run compares written,
                           * counted by the two sites that write one (`vm_lit`,
                           * the island's run arm) in the same call, so
                           * `<PREFIX>_VM_LIT_RUNS` and the prologue's
                           * `<string.h>` cannot drift from the program text
                           * (emitted_push's discipline). */
    bool emitted_set;     /* [CC-DIFF] STEP 2 — set by vm_set, the ONE
                           * primitive that writes an `<PREFIX>_SET`, in the
                           * same call that writes the bytes (emitted_push's
                           * discipline exactly, and for the same reason).
                           *
                           * WHY A SECOND BOOL AND NOT `has_push`. `<PREFIX>_SET`
                           * expands to `<PREFIX>_TRAIL`, which WRITES
                           * `run->trail[]` — real working storage — and a
                           * FRAMELESS artifact can do that: `(abc)(def)`
                           * pushes nothing and saves two capture slots. So
                           * `has_push` false does NOT mean the storage is
                           * untouched, and the entry shapes that bind a NULL
                           * descriptor (`vm_entry_shape` rungs SHARED and
                           * FORWARD) need this term as well or they would
                           * turn a match into a FRAMES give-up. */
    long long nset;       /* [K134] `<PREFIX>_SET` sites written so far, counted
                           * by vm_set in the same call. The program-order
                           * clock `vm_goto` reads to tell a jump that closes
                           * a trail-writing cycle (vm_trail_check_count), and
                           * at the end the trail margin (`margin` in
                           * `<prefix>_trail_gc_floor`, vm_emit_trail_compact). */
    long long *lbl_nset;  /* [K134] per label id: 1 + `nset` when vm_lbl
                           * wrote it, 0 while it is not written yet */
    int       lbl_cap;    /* entries `lbl_nset` holds */
    long long ncheck;     /* [K134] `<PREFIX>_TRAIL_CHECK` sites written, by
                           * vm_trail_check_count alone: nonzero is what emits
                           * the compaction, the run state's floor and the
                           * matcher's trigger local */
    long long maxcopies;  /* the largest REPLICATION FACTOR any one bounded
                           * repeat over a choice-bearing body demands. This is
                           * what PCREC_MAX_VM_REPEAT_COPIES bounds, and it is
                           * known before emission — which is the point. */
    long long repl_over;  /* K207: the first replication product past its limit, or 0 */
    bool      unroll_helps;   /* K207: see `Job.vm_unroll_helps` */
    long long nodes;      /* emitted-node budget, against PCREC_MAX_VM_NODES */
    /* [ENG-ISL] how many flat alternations this program lowered as an
     * ALTERNATION ISLAND (a trie dispatch) rather than as `vm_alt`'s serial
     * frame chain — the source of `<PREFIX>_VM_ALT_ISLANDS`, §6.3 family (b).
     * An ACTIVITY COUNT for `RX_ALTCLS_FACTORED`'s reason: the island is
     * selected PER ALTERNATION, so a pattern with two of them can and does
     * mix, and a boolean "did it" would lose which. Written by `vm_alt`
     * itself, in the same call that emits the island, so the stamp cannot
     * drift from the program text. */
    long long nislands;
    /* [ENG-ISL] THE PER-ARTIFACT ISLAND BUDGET, and it exists because the
     * PER-SUBTREE size rule does not bound ACCEPTANCE on its own. Measured:
     * on a 1,200-word alternation the top-level island declines on size, and
     * the prefix factoring (then `src/opt/altcls.c`'s, now the owner's rule P,
     * `src/opt/altnf.c`) then left FIFTEEN nested sub-alternations
     * that each pass their own (small) size test — together 514,258 bytes of
     * emitted code against the chain's 430,442 and a 500,000 cap, so the
     * artifact is REFUSED where the chain compiles. Each island was individually
     * reasonable; the artifact was not.
     *
     * `isl_est_sum`/`isl_chain_sum` are accumulated ONCE, in the
     * `vm_count_slots` PRE-PASS, which runs before both `vm_cost` and the real
     * emission — so `isl_over_cap` is a fact all three readers see the same
     * way, rather than a running total whose answer would depend on which
     * reader asked first. That is the same "one analysis, three readers"
     * discipline the rest of this island keeps; a per-call accumulation would
     * have broken it. */
    long long isl_est_sum, isl_chain_sum;
    /* The nodes emission will charge (`vm_charge`), as `vm_count_slots` finds
     * them: `prog_isl` those of the islands, `prog_chain` the fewest the same
     * alternations charge should `isl_over_cap` turn them into chains,
     * `prog_nodes` all others. Read by `vm_prog_floor`. */
    long long prog_nodes, prog_isl, prog_chain;
    bool      isl_over_cap;
    unsigned  rungs;       /* [D46] BITMASK of VmRungKind values PRESENT in
                            * this program — the rung decision is PER
                            * QUANTIFIER BODY (vm_cursor_fits is consulted
                            * once per A_REP, emit_vm.c's own emission and
                            * slot-counting call sites), so a pattern with
                            * two quantified bodies can and does mix rungs;
                            * a SCALAR "the rung" would lie on that case.
                            * Set bit-by-bit, once per A_REP, by
                            * vm_rung_mark() — called from the same real
                            * emission sites that already label that A_REP's
                            * own entry (vm_cursor_rep / vm_rep's frames
                            * fallthrough), never re-derived from the AST.
                            * See vm_rung_mark() and the VE_RUNG listing
                            * section for the per-quantifier detail this
                            * mask summarizes. */
    unsigned  strats;      /* [ENG-BREP] the same shape one rung down the
                            * ladder: BITMASK of VmStratKind values present,
                            * set by the same vm_rung_mark() call that sets
                            * `rungs`, from the same `vm_cuts()` answer the
                            * emitter is about to act on ([M6.4.2]: the LIFT
                            * routes a semantic possessive onto these rungs
                            * with no `Ast.u.rep.possessive` behind it, and a stamp
                            * that said BACKTRACKING on a loop that cuts would
                            * be the K29 class of lie). One call, one
                            * truth — the macro, the listing section and the
                            * emitted machinery cannot disagree about whether
                            * a quantifier was possessified, because there is
                            * one place that says so. */
    unsigned  prunes;      /* [M4.6d] the same shape one axis over: BITMASK of
                            * VmPruneKind values present, set by the same
                            * vm_prune_mark() the emission site calls at the
                            * point it has the quantifier's own minrest in
                            * hand. One call, one truth — the macro, the
                            * listing section and the emitted bound cannot
                            * disagree about whether a quantifier was
                            * clamped. */
    /* [M4.6d] MRL's FOLLOW-MIN ACCUMULATOR (k23_design.md §4.3): the minimum
     * number of subject bytes any accepting continuation must consume AFTER
     * the node currently being emitted. Threaded DOWN the walk rather than
     * computed per program point, which is the design's own rule and is what
     * makes the per-replica constant fall out of the walk instead of needing
     * an index into the replicas.
     *
     * It is a member rather than a vm_emit parameter for one reason: vm_emit
     * has a dozen call sites and a parameter would have made every one of
     * them a place to get it wrong silently. As a member with ONE mutator
     * (vm_emit_f, which saves and restores), a site that says nothing
     * inherits its caller's value — which is the correct answer at every site
     * that does not change the follow (A_CAP, A_ALT's branches, an optional
     * copy). */
    long long fmin;
    /* [M4.6d] the follow-min's RUNTIME half, as a C expression, or NULL.
     *
     * Almost every follow-min is a compile-time constant, because almost
     * every loop the emitter walks is replicated or unrolled and the emitter
     * therefore knows which copy it is writing. ONE rung breaks that: the
     * counter rung's MANDATORY phase emits K body copies that serve every
     * trip, so "how many mandatory iterations are still to come" is
     * `count - slot_values[ctr] - j` and lives in a trailed slot rather than in the
     * emitter. k23_design.md §4.5 designed exactly this expression; the
     * blinded test author MEASURED that leaving it out leaves K23 alive on
     * `(a{1,3}){65}`, where the compile-time view sees at most K iterations
     * of follow and the real one is 65.
     *
     * Combined with `fmin` at each emission site as `fmin + (fdyn)`, so an
     * inner site inside a counter trip inherits the outer trip's term
     * automatically -- the same inherit-by-default rule `fmin` itself has. */
    const char *fdyn;
    bool      mrl;        /* [M4.6d] MRL pruning is ON for this artifact
                           * (i.e. `--harness=no-length-prune` was not passed). Read
                           * at every emission site through vm_mrl_test /
                           * vm_mrl_gate, never re-derived from the flags. */
    bool      mrl_win;    /* [M4.6d] the CEILING is the prefilter's match-end
                           * window (D51 ruling 2) rather than the subject
                           * end. Set ONCE before the walk, from
                           * job->fit.prefilter AND the two suppressing
                           * predicates ([M6.4.2]'s atomic, [M6.6.2] wave E's
                           * lookaround); the walk itself never reads it,
                           * because the ceiling is hidden behind the emitted
                           * macro. FOUR READERS, and the four-ness is R31 E3:
                           * the --emit-ir description, the RX_VM_PRUNE_CEILING
                           * stamp, and the TWO lines that BUILD the ceiling
                           * (the search entry and the retry recompute). A
                           * reader that re-derived from job->fit.prefilter
                           * instead would let the stamp disagree with the code
                           * it describes — that was the defect, and codegen
                           * rule 1 asserts on both sources because of it. */
    long long ndynskip;   /* [M4.6d] times vm_dyn_add took its LENGTH RETREAT,
                           * dropping an outer runtime follow-min term because
                           * the composed expression grew past
                           * VM_MRL_DYN_MAX. The retreat is sound (it
                           * under-estimates) and is unreachable on anything
                           * pcrec compiles today — which is exactly why it is
                           * counted rather than trusted: an unstamped
                           * fallback that starts firing is a silent loss of
                           * pruning nobody would attribute. Reported in the
                           * listing beside the bound-site count. */
    long long nclamp;     /* [M4.6d] emitted MRL bound sites, counted as they
                           * are written. Reported in the listing so a check
                           * can assert the bounds EXIST rather than trusting
                           * that the analysis ran — vm_work's own discipline,
                           * applied to a bound instead of to a charge. */
    long long ngst;       /* [M6.2 wave D] emitted `\G` test sites, counted as
                           * they are written. It is the gate on the
                           * `<prefix>_startpos` PARAMETER, and it is counted
                           * during the walk for `nclamp`'s exact reason: the
                           * function header is printed after the body, so the
                           * emitter can read what the body actually needed
                           * instead of a second analysis predicting it. A
                           * `\G`-free program keeps the signature it had
                           * before this wave and stays byte-identical. */
    long long nkreset;    /* [M6.2 wave E] emitted `\K` write sites, counted as
                           * they are written — `ngst`'s shape and `nclamp`'s
                           * reason. It is the gate on ONE decision in a
                           * DEFAULT artifact: whether `<prefix>_caps_out`
                           * derives `caps[0][0]` from slot 0 or from its
                           * `start` argument. A `\K`-free program takes the
                           * pre-wave arm and is byte-identical, and because
                           * that is the only default-artifact site reading
                           * this counter, "a `\K`-free pattern pays nothing"
                           * is a one-predicate claim rather than the
                           * multi-site construction waves B-D each had to
                           * argue.
                           *
                           * TWO NON-DEFAULT SURFACES read it as well, and
                           * neither weakens that: `--emit-ir`'s SLOTS row
                           * (slot 0 stops being entry-only the moment a `\K`
                           * exists, and a listing saying otherwise would
                           * describe a different program from the one beside
                           * it — S10's drift), and `--trace`'s ACCEPT line
                           * (which reports the consumed span AND the reported
                           * one, because on a `\K` artifact they differ and
                           * either alone misleads). A listing writes no
                           * artifact at all, and `--trace` is a generation
                           * axis whose artifact is different by
                           * construction. */
    bool      tracing;    /* --trace: emit an instrumented artifact */
    bool      has_budget; /* [ENG-BREP counter-K] the counters exist in this
                           * artifact (ONE gate for both, D49). Read by the
                           * WORK charge sites, which are emitted DURING the
                           * walk — unlike the fail label's step charge, which
                           * is emitted afterwards and can read the local.
                           * Set before vm_emit for exactly that reason. */
    long long nwork;      /* [ENG-BREP counter-K] emitted WORK charge sites,
                           * counted as they are written. Reported in the
                           * listing so a check can assert the sites exist
                           * rather than trusting that the flag was passed —
                           * D47.3's do-or-die discipline, applied to a
                           * charge instead of to a rung. */
    /* [DD-14 wave B+C] THE CALL GRAPH AND THE PER-REGION TABLES.
     *
     * `cg` is `cx->callgraph` (NULL for a call-free pattern), and every field
     * below is indexed by TARGET INDEX — `pcrec_callgraph_target(cg, i)` is
     * the group number, `0` meaning the ROOT.
     *
     * `has_calls` GATES EVERY BYTE THIS MODULE ADDS TO AN ARTIFACT, and it is
     * one flag rather than a condition re-derived at each of the six emission
     * sites for the reason §9.1's identity gate needs: the resume frame gains
     * two fields, `RX_PUSH` gains a line, the fail label gains a line, the two
     * reset functions gain a line each, and the `RX_CALL` macro appears — so a
     * call-FREE artifact is byte-identical to a pre-module one BY
     * CONSTRUCTION, never by a filtered comparison.
     *
     * `rgn_w`/`rgn_nw` are `W` (§5.3a), computed HERE and not in
     * `src/opt/callgraph.c` because they are SLOT INDICES and slot indices are
     * this file's own layout — see that file's header for the full argument. */
    const struct CallGraph *cg;   /* the pattern's subroutine call graph, or
                                    * NULL for a call-free pattern */
    bool      has_calls;  /* true iff the pattern contains any A_CALL (a
                            * subroutine reference) */
    int       nregion;    /* emitted callee regions == pcrec_callgraph_ntargets */
    long long ncall;      /* emitted RX_CALL SITES, counted as they are written
                           * — `nclamp`'s discipline applied to a call: a check
                           * can assert the sites EXIST rather than trusting
                           * that the graph ran. NOT the gate (`has_calls` is),
                           * because a call parked under `X{0}` emits no site
                           * while its region is still emitted. */
    /* [DD-14 wave G] THE SPLICE. `rgn_emit[i]` is "target i needs a shared
     * emitted region", which is exactly `!splice`: a target every one of whose
     * sites is inlined has no region, no entry label, no exit label and no
     * second `goto *` — which is what keeps `[DD-14.G]`'s specimen bar
     * reachable and what S-SR13's `goto *` relation counts.
     *
     * `nsplice`/`nsplice_total` is an EIGHTH SLOT FAMILY,
     * `SLOT_SPLICE_SAVE<n>`, |W| slots per EMITTED splice site, holding the
     * caller's parked values across the inlined body. It sits at the TOP of
     * the layout so every base below it is unmoved. `vm_splice`'s header has
     * the whole argument for why a splice needs a slot family where the
     * linkage needs only the trail. */
    bool     *rgn_emit;
    bool      has_linked_calls;
    /* [DD-14 wave G] HOW MANY SPLICES DEEP THIS WALK IS, in the counter and in
     * the emitter alike. §6.3 condition 1 makes an unbounded chain impossible
     * — a spliced callee is not in a cycle, so the inlining is a DAG descent
     * bounded by the number of targets — and this counter is what turns "must
     * not happen" into a DIAGNOSTIC instead of a hang. An eligibility rule that
     * ever answered SPLICE for a recursive callee would otherwise recurse for
     * ever in `vm_count_slots` (which charges nothing and so never reaches
     * PCREC_MAX_VM_NODES) and take the C stack with it, and a hang is the one
     * failure a sabotage matrix cannot report. S-SR20 is the row. */
    int       splice_depth;
    /* THE CLOSURE WALK's inputs and scratch (`vm_reach`): each target's own
     * groups as runs `rgn_run[rgn_runoff[i] .. rgn_runoff[i+1])` of
     * consecutive numbers, and the last walk: its targets and groups, a mark
     * on each, and its slots summed. What a region reaches is walked when
     * asked and never tabled (targets times slots is what K151 was), but a
     * walk goes on from the longest part of the last one that is an answer
     * itself, `reach_end` (K219). */
    VmRun    *rgn_run;
    int      *rgn_runoff;
    int      *reach_q;    /* the last walk's targets */
    int       reach_n;
    int      *reach_grp;  /* its distinct groups */
    int       reach_ng;
    bool     *in_rgn, *in_grp;    /* is target i in `reach_q`, group g in `reach_grp` */
    /* target i in `reach_q` with `n` > 0: the first `n` targets there and the
     * first `ng` groups are exactly what i reaches */
    struct { int n, ng; } *reach_end;
    int      *rgn_own;    /* target i's per-copy slots; 0 until they are counted */
    int       reach_cap;  /* the last walk's capture slots */
    int       reach_own;  /* its targets' `rgn_own`, summed */
    long long reach_steps;    /* targets, groups and calls looked at (PCREC_WALK_TRACE) */
    /* |W| for a SPLICED call to target i — the CAPTURE half only (see
     * `vm_splice`), 0 for a linked one. Known BEFORE
     * `vm_count_slots` runs, which is why it is a count and not a slot list:
     * the indices need the family totals the counting pass produces, but the
     * SIZE needs only the group set. */
    int      *spl_nw;
    int       nspliced;      /* SPLICE sites the count pass found */
    int       nsplice;       /* SLOT_SPLICE_SAVE<n> slots assigned so far */
    int       nsplice_total; /* SLOT_SPLICE_SAVE<n> slots overall, this
                               * artifact's eighth slot family */
    long long nsplicesite;   /* emitted SPLICE sites, counted as written */
    int      *rgn_lbl;    /* region i's ENTRY label id */
    int      *rgn_exit;   /* region i's EXIT label id (where RX_RETURN sits) */
    int     **rgn_w;      /* W(i), ascending slot indices; a spliced
                           * target's is NULL until a site is emitted */
    int      *rgn_nw;     /* |W(i)| */
    Cost     *rgn_cost;   /* region i's own cost, memoised (§5.7) */
    /* How `vm_cost`'s hold fields are being priced (`vm_held`): for a subject
     * of `hold_len` bytes (0: they are not read yet), a bounded repeat's
     * iterations counted whole or per byte; `hold_reads_len` is set where the length was read. */
    long long hold_len;
    bool      hold_whole;
    bool      hold_reads_len;
    /* class bitmap pool, deduplicated; `clsch[ci]` is class ci's `--tune`
     * class-form choice (clskit.c `ROWS`), taken when it is interned */
    uint8_t (*cls)[32];
    ClsChoice *clsch;
    int       ncls, clscap;
    /* [CLS-TREE] S4 the WIDE class pool, deduplicated by set: one kit
     * matcher per distinct set, emitted ahead of the program (vm_wcls) */
    VmWcls   *wcls;
    int       nwcls, wclscap;
    /* [OPT-CLSPACK] the table reads the program wrote (VmTabRead), and the
     * TABLE SELECTION taken once the pool is final: `clstab` says how the
     * table-read classes read their table, `clsatom[ci]` is class ci's set
     * index in `clstab.atoms` (-1 for a class no table is read for). */
    VmTabRead *tabrd;
    int       ntabrd, tabrdcap;
    /* Indexes of the three lists above (`cls` by its 32 bytes, `wcls` by its
     * ranges, `tabrd` by class and subject byte), each asked for once per
     * node (K223). */
    PcrecNames cls_at, wcls_at, tabrd_at;
    size_t     cls_probes, wcls_probes, tabrd_probes;  /* the walk records:
                                 * each index's slots looked at */
    ClsTabChoice clstab;
    int      *clsatom;
    /* [CLS-TREE] S2 how each pool class's table-or-kit test is finally
     * spelled (VmClsRead), once the table selection has run */
    unsigned char *clsrd;
    /* [M4.5c] the listing's event stream — see VEvent above */
    VEvent   *ev;      /* the listing's event log, arena-backed and grown by
                         * doubling */
    int       nev, evcap;  /* events logged so far, and the log's current
                             * capacity */
} Vm;


/* Appends one event to the VM's listing stream — a label, goto, fail, push,
 * set, cut or note, with its two integer operands and the same `role` text
 * the emitted `// ...` line comment carries. One call per emitted primitive
 * writes both artifacts, which is what keeps the C and `--emit-ir` from
 * drifting. The array is arena-backed and grown by DOUBLING, so no event is
 * dropped and no caller sizes the log. */
static void vm_ev(Vm *v, VEKind k, int a, int b, const char *role)
{
    if (v->nev == v->evcap) {
        int ncap = v->evcap ? v->evcap * 2 : 256;
        VEvent *nv = pcrec_arena_alloc(&v->cx->arena, (size_t)ncap * sizeof(VEvent));
        if (v->nev) memcpy(nv, v->ev, (size_t)v->nev * sizeof(VEvent));
        v->ev = nv;
        v->evcap = ncap;
    }
    v->ev[v->nev].k = k;
    v->ev[v->nev].a = a;
    v->ev[v->nev].b = b;
    v->ev[v->nev].role = role;
    v->nev++;
}

/* Arena-owned formatted text for a role string — the compile's arena taken
 * from `v`, which is the only thing this adapter adds over `pcrec_sb_fragfv`.
 *
 * [REVW.2] WAVE 2 STAGE 3: this used to format into a `char buf[160]` and
 * TRUNCATE (`if (sz > sizeof buf) sz = sizeof buf;`), which
 * `lens10_emission_kit_charter.md` names as the one fragment builder in the
 * file that was already the primitive and already truncating anyway. It is
 * now `pcrec_sb_fragfv`, so truncation is impossible by construction.
 *
 * THAT REMOVAL COULD HAVE MOVED A BYTE AND IS MEASURED NOT TO. Before the
 * edit, a probe printed `n` at every call over the whole corpus compiled at
 * BOTH prefixes (`-p rx` and a legal 60-byte one), `--features all`, default
 * engine and forced VM: 7,876 compiles per prefix, **0 truncating calls, the
 * longest role 135 bytes against the 160 bound at both** — so the old buffer
 * had 25 bytes of margin and no artifact in this tree was ever short. A role
 * long enough to truncate would now come out LONGER than before, which is a
 * byte move and a deliberate one; there is no such role today.
 *
 * ALSO GONE: the `n < 0` NULL return. `pcrec_sb_fragfv` aborts there, matching
 * `pcrec_sb_printf`'s own policy — a negative `vsnprintf` return is an encoding
 * fault in a format string this file wrote itself, not something a pattern
 * can provoke, and the one caller that tests a role for emptiness
 * (`:2981`'s `if (role && *role)`) is testing for a deliberately empty role,
 * never for this. */
static const char *vm_rolef(Vm *v, const char *fmt, ...)
    __attribute__((format(printf, 2, 3)));
static const char *vm_rolef(Vm *v, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    const char *q = pcrec_sb_fragfv(&v->cx->arena, fmt, ap);
    va_end(ap);
    return q;
}

/* A record's condition as one formatted text piece: a VALUE fragment, which
 * carries no control (vm_stmt.h). */
static VmFrag vm_condf(Vm *v, const char *fmt, ...)
    __attribute__((format(printf, 2, 3)));
static VmFrag vm_condf(Vm *v, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    const char *q = pcrec_sb_fragfv(&v->cx->arena, fmt, ap);
    va_end(ap);
    return pcrec_vm_frag_of(v->sb, q);
}

/* Renders the quantifier's bound, `{m,}` or `{m,n}`, once [EP2-E3].
 * Four rung emitters named this text and three of them spelled it into a
 * private `char bounds[32]`, two with the unbounded arm first and one with
 * the bounded arm first. Arena-owned, so no caller sizes a buffer.
 *
 * ROLE/LISTING TEXT ONLY: it reaches the .c artifact through `vm_lbl`'s
 * `// %s` line comment and the `irsb` listing through `vm_render_listing`,
 * which is why a change here has to be compared on BOTH byte streams. */
static const char *vm_bounds_text(Vm *v, const Ast *a)
{
    if (a->u.rep.rmax < 0) return vm_rolef(v, "{%d,}", a->u.rep.rmin);
    return vm_rolef(v, "{%d,%d}", a->u.rep.rmin, a->u.rep.rmax);
}

/* Hands out the next emitted label id. Label numbers are shared vocabulary
 * with the `--emit-ir` listing and tests/codegen/run_ir_listing.sh, so they
 * are allocated in one place and never reused within a program. */
static int vm_label(Vm *v) { return v->nlabel++; }

/* Charges one emitted node against `PCREC_MAX_VM_NODES`, failing the compile
 * with a size refusal when the program outgrows it. The bound is on the program actually WRITTEN, counted as the emitter walks,
 * never estimated from the AST beforehand. */
static void vm_charge(Vm *v)
{
    if (++v->nodes > PCREC_MAX_VM_NODES) pcrec_size_stop_nodes(v->cx, v->nodes);
}

/* Slot layout in `slot_values` (§2.4: ONE flat array, so the restore loop is written
 * once, the overflow bound is one number, and a future slot class costs a
 * layout row rather than a new save/restore path).
 *
 *   [0 .. 2*ngroups+1]  capture pairs; slots 0,1 are $0 (written by the ENTRY,
 *                       not by the VM — §3.4)
 *   next nguard         empty-iteration guards (§3.3), one per rmax==-1
 *                       nullable quantifier on the frames rung
 *   next nlow           loop bound positions: a span loop's entry or a
 *                       varying lookbehind branch's nearest candidate start
 *                       (§2.5's RULED re-push discipline). NOT the cursor
 *                       itself, which is a plain untrailed local (or, for a
 *                       lookbehind, the retry frame's own position): what a
 *                       loop cannot recover from its own resume frame is its
 *                       BOUND, and that is what lives here. It is written
 *                       once per loop ENTRY (not per iteration, and not per
 *                       retreat), so it costs O(1) trail per entry, which is
 *                       the whole point. [VLOOKBEHIND] Two sub-blocks read
 *                       off the index, no owner list: span lows first, then
 *                       `nlblow_total` lookbehind lows (vm_slot_lblow).
 */
static int vm_slot_guard(Vm *v, int i) { return 2 * (v->ngroups + 1) + i; }
/* The cursor low-water slot for span loop `i` — the layout's third block
 * above, `SLOT_SPAN_LOW<i>` in the artifact. */
static int vm_slot_low(Vm *v, int i)   { return 2 * (v->ngroups + 1) + v->nguard_total + i; }
/* [VLOOKBEHIND] The nearest-start slot of varying lookbehind branch `j` (in
 * emission order): the `low` family's top sub-block, `SLOT_LB_LO<j>` in the
 * artifact (vlookbehind.md §5.1b). */
static int vm_slot_lblow(Vm *v, int j)
{
    return vm_slot_low(v, v->nlow_total - v->nlblow_total + j);
}
/* [VLOOKBEHIND] Takes the next varying branch's nearest-start slot, in
 * emission order, and refuses the compile when it falls outside the
 * sub-block the count pass sized. K27's class, as `vm_splice`'s overflow
 * guard is: the count pass (`vm_count_slots_look`) and this walk disagreeing
 * about how many varying branches there are, or the slot formula drifting,
 * would otherwise write another family's slot in EMITTED code and the
 * artifact would hang or crash (review r4 F15). The bounds come from
 * `vm_slot_low`, not `vm_slot_lblow`, so a drift in the formula is seen. Its
 * sibling is the equality check after the body's emission. */
static int vm_take_lblow(Vm *v)
{
    const int j = v->nlblow++;
    const int slot = vm_slot_lblow(v, j);
    if (j >= v->nlblow_total
        || slot < vm_slot_low(v, v->nlow_total - v->nlblow_total)
        || slot >= vm_slot_low(v, v->nlow_total))
        pcrec_ctx_fail(v->cx, 0, "internal error: the lookbehind low sub-block "
                           "overflowed (branch %d of %d, slot %d)", j + 1,
                           v->nlblow_total, slot);
    return slot;
}
/* Returns the slot index for slot class four: a possessified frames-rung
 * loop's CUT MARK, the resume-stack depth to truncate back to [ENG-BREP].
 * It sits above the low-water marks, so like them its base is computed
 * from the TOTALS the pre-pass found and never from a running counter. */
static int vm_slot_mark(Vm *v, int i)
{
    return 2 * (v->ngroups + 1) + v->nguard_total + v->nlow_total + i;
}
/* Returns the slot index for one of slot class five's three per-loop slots:
 * always three, whatever the preference or the verdict [ENG-BREP].
 *
 *   +0  `entry` — the loop's start position. The capture walk's FLOOR.
 *   +1  `low`   — the boundary after `rmin` iterations. The retreat's FLOOR.
 *   +2  `hi`    — the maximal boundary the forward scan reached. The lazy
 *                 extension's CEILING, which is what lets a lazy loop enforce
 *                 its `{m,n}` cap POSITIONALLY instead of with a per-extension
 *                 trailed counter.
 *
 * A uniform three even where a given shape reads only two: the count has to
 * agree across vm_count_slots, vm_cost_rep and the emitter, and a
 * per-preference rule would put that agreement in three places instead of one.
 * All three are written ONCE per loop ENTRY, never per iteration, which is the
 * property this whole rung exists for. */
static int vm_slot_rev(Vm *v, int loop, int which)
{
    return 2 * (v->ngroups + 1) + v->nguard_total + v->nlow_total
         + v->nmark_total + 3 * loop + which;
}

/* [ENG-BREP counter-K] the ITERATION COUNTER, one slot per counter loop, the
 * fifth and last slot class. Sits above the revdet block for the same reason
 * every class above sits above the one before it: the base is computed from
 * the TOTALS the pre-pass found, never from the running assignment counters,
 * so an emitter that assigns its Nth counter cannot land on a slot the
 * pre-pass had earmarked for something else.
 *
 * ONE slot, not the revdet rung's three: this loop's bounds are compile-time
 * constants (m, NOPT and K are all known when the C is written), so nothing
 * needs a low-water mark or a ceiling recorded at run time. The counter is the
 * only run-time quantity the shape has. */
/* [M6-READ] THE SLOT LEGEND. Requirement (5) applied to the one place in a VM
 * artifact where a bare number is an IDENTITY rather than an index: the slot
 * array. `RX_SET(2, ...)` says nothing; `RX_SET(RX_SLOT_GROUP1_START, ...)`
 * says everything, and the macro resolves to the same 2 -- engineering note
 * (i)'s "state names via macros/enums resolving to the same values", so the
 * object code cannot move.
 *
 * The classification is the SAME arithmetic vm_slot_guard/low/mark/rev/ctr use
 * above, read backwards. It is deliberately not a second table: a slot's
 * meaning is decided by the layout, and a parallel list would be a second
 * source of truth about it -- which is how a slot two live loops share gets
 * emitted (this file's own warning, at vm_counter_rung).
 *
 * Writes the SUFFIX only; the caller prefixes. Returns false for a slot the
 * layout does not account for, which is a bug rather than a naming gap, so the
 * caller falls back to the bare number rather than inventing a name. */
/* Names the emitted slot legend macro for `slot`, or returns NULL when the
 * layout does not account for it (what the old `bool` return said)
 * [REVW.2 wave 2 stage 3]. ARENA-OWNED text: the name used to be written
 * into a caller-sized `char buf[48]`, replicated at all three call sites;
 * `vm_slot_expr`'s own header already called that "three spellings of one
 * convention" one level up, and the buffer was the same defect one level
 * down. */
static const char *vm_slot_name(Vm *v, int slot)
{
    int ngroup_slots = 2 * (v->ngroups + 1);
    int base_guard   = ngroup_slots;
    int base_low     = base_guard + v->nguard_total;
    int base_mark    = base_low   + v->nlow_total;
    int base_rev     = base_mark  + v->nmark_total;
    int base_ctr     = base_rev   + 3 * v->nrev_total;

    if (slot < 0) return NULL;
    if (slot < ngroup_slots) {
        int g = slot / 2;
        const char *half = (slot % 2) ? "END" : "START";
        if (g == 0) return vm_rolef(v, "SLOT_WHOLE_%s", half);
        else        return vm_rolef(v, "SLOT_GROUP%d_%s", g, half);
    }
    if (slot < base_low) {
        return vm_rolef(v, "SLOT_EMPTY_GUARD%d", slot - base_guard);
    }
    if (slot < base_mark - v->nlblow_total) {
        return vm_rolef(v, "SLOT_SPAN_LOW%d", slot - base_low);
    }
    if (slot < base_mark) {
        return vm_rolef(v, "SLOT_LB_LO%d", slot - (base_mark - v->nlblow_total));
    }
    if (slot < base_rev) {
        return vm_rolef(v, "SLOT_CUT_MARK%d", slot - base_mark);
    }
    if (slot < base_ctr) {
        static const char *which[3] = { "ENTRY", "LOW", "HI" };
        int off = slot - base_rev;
        return vm_rolef(v, "SLOT_REVDET%d_%s", off / 3, which[off % 3]);
    }
    if (slot < base_ctr + v->nctr_total) {
        return vm_rolef(v, "SLOT_COUNTER%d", slot - base_ctr);
    }
    /* [M6.5.2] the pending block, named by its GROUP rather than by its index
     * — `SLOT_GROUP3_PENDING` beside `SLOT_GROUP3_START`/`_END` is what makes
     * publish-at-close readable in the artifact. The search is over `pend_of`,
     * the same map the emitter writes through, so a name here cannot describe
     * a slot the emitter uses for something else. */
    int base_pend     = base_ctr  + v->nctr_total;
    int base_lookmark = base_pend + v->npend_total;
    int base_lookpos  = base_lookmark + v->nlookmark_total;
    if (slot < base_lookmark) {
        int off = slot - base_pend;
        for (int g = 1; g <= v->ngroups; g++)
            if (v->pend_of && v->pend_of[g] == off) {
                return vm_rolef(v, "SLOT_GROUP%d_PENDING", g);
            }
        return NULL;
    }
    /* [M6.6.2] the lookaround's two families, at the TOP of the layout. The
     * bound above is what keeps the pending search from claiming them: before
     * this module every slot past the counters WAS a pending slot, and an
     * unbounded search would have named a LOOK slot "not accounted for" and
     * silently fallen back to the bare number. */
    if (slot < base_lookpos) {
        return vm_rolef(v, "SLOT_LOOK_MARK%d", slot - base_lookmark);
    }
    if (slot < base_lookpos + v->nlookpos_total) {
        return vm_rolef(v, "SLOT_LOOK_POS%d", slot - base_lookpos);
    }
    /* [DD-14 wave G] the splice family, above the lookaround block for the
     * same reason that one is above the pending block: every base below it is
     * unmoved, so a splice-free artifact's numbering is byte-identical. */
    int base_splice = base_lookpos + v->nlookpos_total;
    if (slot < base_splice + v->nsplice_total) {
        return vm_rolef(v, "SLOT_SPLICE_SAVE%d", slot - base_splice);
    }
    return NULL;
}

/* Spells `slot` as it is WRITTEN IN THE ARTIFACT: the legend macro when the
 * layout accounts for the slot, the bare number when it does not [M6-READ].
 * One helper, so every site that names a slot inside an emitted expression
 * spells it the same way `vm_set` does — the alternative is each site
 * re-deriving `<PREFIX>_` + `vm_slot_name`, which is three spellings of one
 * convention. */
static const char *vm_slot_expr(Vm *v, int slot)
{
    /* [REVW.2] wave 2 stage 3: arena-owned, and the two hand-sized buffers
     * this used to need — its own `char nm[48]` and the caller's `buf` — are
     * both gone. The old comment argued the 48 from what it holds, which was
     * a correct answer to the wrong question: a silently TRUNCATED slot name
     * is an artifact that names the WRONG CELL, so the right answer is a
     * fragment that cannot truncate rather than a size that happens to fit. */
    const char *nm = vm_slot_name(v, slot);
    if (nm) return vm_rolef(v, "%s_%s", v->up, nm);
    return vm_rolef(v, "%d", slot);
}

/* Spells `slot` as an emitted LVALUE, `slot_values[<the expression
 * above>]` [EP2-E1] — `vm_slot_expr`'s sibling, one bracket out. Every
 * site that parks,
 * delivers or restores a slot's VALUE wants this, and before this helper four
 * of them re-derived `<PREFIX>_` + `vm_slot_name` by hand into a pair of
 * caller-sized buffers — exactly the three-spellings-of-one-convention defect
 * `vm_slot_expr`'s own header names.
 *
 * Returns ARENA-OWNED text (`vm_rolef`'s mechanism), so no caller sizes a
 * buffer and the string outlives the call for as long as the compile does.
 * Reads `v->up` and the slot layout; writes nothing but the arena. */
static const char *vm_slot_ref(Vm *v, int slot)
{
    return vm_rolef(v, "slot_values[%s]", vm_slot_expr(v, slot));
}

/* The counter rung's slot for loop `i` — `SLOT_COUNTER<i>`, one TRAILED
 * iteration counter per counter loop, sitting above the three-slot
 * reverse-deterministic block. Like every base here it is the sum of the
 * family TOTALS the counting pass found, never of a running counter, so the
 * counting pass and the emitter compute the same index. */
static int vm_slot_ctr(Vm *v, int i)
{
    return 2 * (v->ngroups + 1) + v->nguard_total + v->nlow_total
         + v->nmark_total + 3 * v->nrev_total + i;
}

/* Returns the slot index of the PENDING-capture slot for capturing group `group`, one per MARKED group.
 *
 * [M6.5.2] THE SIXTH SLOT CLASS: one PENDING slot per MARKED group — a group
 * some backreference in this pattern names (backrefs_design.md §3.2.4).
 *
 * WHAT IT IS FOR. `A_CAP` used to WRITE ON TRAVERSE: the start slot at the
 * opening position, the end slot at the closing one. On iteration n > 1 of a
 * quantified group that leaves `slot_values[2k]` holding iteration n's start
 * and `slot_values[2k+1]` holding iteration n-1's END — neither is
 * `PCREC_UNSET`, so an "is it set" test passes on a pair that is NOT A CAPTURE.
 * `(a|b\1)+` on "ab" is libpcre2 (0,1) with group 1 = (0,1); the
 * write-on-traverse model answers (0,2) with group 1 = (1,2). Worse,
 * `^(?:(a|b\1)y)+` on "aybay" leaves `ref_s = 2 > ref_e = 1`, so the emitted
 * `(size_t)(ref_e - ref_start)` underflows to `SIZE_MAX` and the compare reads
 * out of bounds — K27's class, in a matcher someone else compiles.
 *
 * SO THE OPENING POSITION GOES HERE and the (start, end) PAIR is published
 * TOGETHER at the closing position. A backreference then reads only PUBLISHED
 * pairs, and "published" means "some iteration of this group COMPLETED", which
 * is exactly what libpcre2's reference sees. MEASURED arm-vs-arm over 5,808
 * cells in one simulator differing only in publication discipline:
 * publish-at-open gives 138 divergences and 40 reversed spans, publish-at-close
 * 0 and 0; a backref-FREE control population is 0/0 in BOTH, which is what
 * licenses scoping the change to marked groups instead of rewriting capture
 * semantics for every pattern pcrec compiles.
 *
 * IT SITS AT THE TOP OF THE LAYOUT, above the counters, so every base below it
 * is unmoved and a backref-free artifact's slot numbering is untouched.
 * Sabotage row S103 restores publish-at-open; S104 marks only one member
 * of a duplicated name's run. */
static int vm_slot_pend(Vm *v, int group)
{
    return 2 * (v->ngroups + 1) + v->nguard_total + v->nlow_total
         + v->nmark_total + 3 * v->nrev_total + v->nctr_total
         + v->pend_of[group];
}

/* Returns the slot index of lookaround slot `i`'s CUT-MARK, the seventh slot family.
 *
 * [M6.6.2] THE SEVENTH AND EIGHTH SLOT CLASSES: a lookaround's CUT MARK (the
 * resume-stack depth at the assertion's entry, what `RX_CUT` truncates back
 * to) and its SAVED CURSOR (the position `L_ok` puts `scan_position` back to).
 *
 * They sit ABOVE the pending block, so every base below is unmoved: a pattern
 * with no lookaround gets exactly the slot numbering it got before this
 * module, which is what makes the identity gate's FREE bucket a real claim
 * rather than a tautology.
 *
 * TWO SEPARATE FAMILIES rather than a two-slot stride, because the shapes do
 * not all take both — §3.3's table:
 *
 *   (?=X)  positive lookahead    mark YES  pos YES
 *   (?!X)  negative lookahead    mark YES  pos NO   (P7: the pushed frame
 *                                                    restores the cursor)
 *   (?*X)  non-atomic lookahead  mark NO   pos YES  (nothing is cut)
 *   (?<=X) positive lookbehind   mark YES  pos YES  (wave D)
 *   (?<!X) negative lookbehind   mark YES  pos YES  (the end-check still
 *                                                    compares against entry)
 *   (?<*X) non-atomic lookbehind mark NO   pos YES  (wave D)
 *
 * A stride of two would allocate slots no shape writes, and §3.6's "no mark
 * slot is allocated for a non-atomic form" would stop being observable. */
static int vm_slot_lookmark(Vm *v, int i)
{
    return 2 * (v->ngroups + 1) + v->nguard_total + v->nlow_total
         + v->nmark_total + 3 * v->nrev_total + v->nctr_total
         + v->npend_total + i;
}
/* Returns the slot index of splice slot `i`, the eighth and topmost slot family.
 *
 * [DD-14 wave G] the EIGHTH family, above everything — see the `Vm` field. */
static int vm_slot_splice(Vm *v, int i)
{
    return 2 * (v->ngroups + 1) + v->nguard_total + v->nlow_total
         + v->nmark_total + 3 * v->nrev_total + v->nctr_total
         + v->npend_total + v->nlookmark_total + v->nlookpos_total + i;
}

/* A lookaround's cursor-snapshot slot `i` — the layout's TOP family but for
 * the splice block, holding the position the assertion was entered at so
 * `vm_look` can restore it. `vm_look_needs_pos` decides which lookarounds
 * take one. */
static int vm_slot_lookpos(Vm *v, int i)
{
    return 2 * (v->ngroups + 1) + v->nguard_total + v->nlow_total
         + v->nmark_total + 3 * v->nrev_total + v->nctr_total
         + v->npend_total + v->nlookmark_total + i;
}

/* Does lookaround `a` need a CUT-MARK slot -- one of the two questions `vm_count_slots` and `vm_look` must answer identically.
 *
 * [M6.6.2] WHICH SLOTS THIS LOOKAROUND TAKES — the table above as two
 * predicates, and they are predicates for the reason `vm_marked` and
 * `vm_is_counter` are: `vm_count_slots` and `vm_look` MUST agree exactly, and
 * a rule each of them re-derives is a rule one of them will eventually derive
 * differently. Under-counting here is not a missed optimisation — it is
 * `vm_slot_lookmark(v, v->nlookmark++)` past `RX_NSLOTS`, an out-of-bounds
 * write in EMITTED code, K27's class. */
static bool vm_look_needs_mark(const Ast *a)
{
    /* Something is CUT exactly when the assertion commits: the atomic forms
     * commit to the body's first success, and EVERY negative form commits on
     * body success (§3.3's `L_body_won` cut is not an optimisation — without
     * it a failing assertion leaves a live choice point that later resumes at
     * `L_neg_ok` and proceeds AS IF the assertion had held). There is no
     * non-atomic negative spelling in PCRE2 at all (§2.1: `(*nanla:` is err
     * 195), so `neg` implies a cut with no third case to consider. */
    return a->u.look.atomic || a->u.look.neg;
}
/* Does this lookaround need a position SNAPSHOT — that is, is there nothing
 * else that already restores the cursor when its body finishes? The second of
 * the pair the header above describes, and the body names the one form that
 * gets its restore for free and the one that needs the slot anyway. */
static bool vm_look_needs_pos(const Ast *a)
{
    /* The cursor has to be RESTORED from a slot unless something else already
     * restores it. For a negative LOOKAHEAD nothing does the restoring but the
     * fail label's own pop of the `L_neg_ok` frame, which records
     * `scan_position` at push time — P7, §3.3's finding, and the reason that
     * form needs no snapshot machinery. A negative LOOKBEHIND still needs the
     * slot even though the restore is free, because §3.4's END-CHECK compares
     * the body's finishing position against the ENTRY position (wave D). */
    return !a->u.look.neg || a->u.look.behind;
}

/* [VLOOKBEHIND] Does branch `i` of lookbehind `a` VARY (`lo < hi`), taking
 * the candidate loop (the `range` row) rather than today's one-length
 * emission? THE emission table's one key (vlookbehind.md §5.1b), read by the
 * count pass, the cost pass and the emitter, never re-derived. */
static bool vm_lb_varies(const Ast *a, int i)
{
    return a->u.look.widths[i].lo < a->u.look.widths[i].hi;
}
/* How many branches of lookbehind `a` vary (0 for a lookahead, or a
 * lookbehind whose table is still pending). */
static int vm_lb_nvaries(const Ast *a)
{
    int n = 0;
    if (!a->u.look.behind || !a->u.look.widths) return 0;
    for (int i = 0; i < a->u.look.nbranch; i++) n += vm_lb_varies(a, i);
    return n;
}

/* Is group `g` MARKED — does some backreference in this pattern name it? ONE
 * predicate, read at the four sites that must agree (the cost analysis, the
 * slot count, `A_CAP`'s emission and the slot legend), for the reason
 * src/gen/NOTES.md states about `vm_cursor_fits`: a fact three sites each
 * re-derive is a fact one of them will eventually derive differently. */
static bool vm_marked(const Vm *v, int group)
{
    return v->pend_of && group > 0 && group <= v->ngroups
        && v->pend_of[group] >= 0;
}

/* Does this quantifier take the COUNTER rung, and if so which shape.
 *
 * [ENG-BREP counter-K] Does this quantifier take the COUNTER rung, and is the
 * shape the one implemented so far?
 *
 * ONE predicate, called from all three sites that must agree — vm_cost_rep,
 * vm_count_slots and vm_rep's real emission — for the reason src/gen/NOTES.md
 * states about `vm_cursor_fits`: a rung decided by three separate readings of
 * "does this look like a counter loop" is a rung that will eventually be
 * emitted by one of them and not costed by another, and the failure mode is a
 * slot two live loops share.
 *
 * SCOPE: §3.1's mandatory phase AND §3.2/§3.3's optional phase, greedy and
 * lazy. The POSSESSIVE arm (§3.4) is a separate slice and still falls through
 * to the frames rung, as does any unbounded tail.
 *
 * THE THRESHOLD IS PER PHASE, and that is deliberate rather than a shortcut:
 * K is a threshold on emitted SIZE and the two phases contribute to it
 * independently, so `{20,22}` counts its mandatory half and replicates its two
 * optional copies. A single whole-quantifier test would either unroll two
 * copies for nothing or leave twenty replicated.
 *
 * THE STRICTNESS IS §3.2's [R25 E3] and it is structural, not arithmetic. A
 * phase's trip guard is `slot_values[ctr] + K > count` evaluated at ctr = 0, so at
 * count < K it takes the tail immediately and the tail emits all `count`
 * copies — which for the optional phase IS `vm_opt_chain`, so the emission is
 * byte-identical to the frames rung by construction. At count == K the loop
 * RUNS one trip: the same NUMBER of copies as replication, not the same CODE.
 * So byte-identity holds at K > count and nowhere else.
 *
 * [r61 F6] A PURE SHAPE PREDICATE, like `vm_cursor_fits`/`vm_revdet_fits` --
 * `PCREC_XKEY(COUNTER)` is read at each of the three call sites, not in here.
 * It used to be read in here too, and that made this the one rung predicate
 * out of the three that reads the option flags at all: `vm_cursor_fits` has
 * no deny axis, and `vm_revdet_fits` reads nothing because its own
 * `--harness=no-revdet` gates the ANALYSIS PASS that writes `u.rep.revbody`
 * (src/opt/select_engine.c's `run_revdet`), so a denied build never
 * produces a revbody for this predicate to see. The counter rung has no
 * separate analysis pass to gate — its shape and its flag are both decided
 * fresh at emission time — so the flag has to be read at each of the three
 * callers directly (vm_cost_rep, vm_count_slots_rep, vm_rep) for the same
 * reason a fact three sites each re-derive is a fact one of them will
 * eventually derive differently: a deny flag read in one predicate and
 * skipped at another is exactly how the ladder's three copies drift. */
static bool vm_counter_fits(const Vm *v, const Ast *a)
{
    if (a->u.rep.rmin == 0 && a->u.rep.rmax == 0) return false;
    /* UNBOUNDED: only the MANDATORY prefix is the counter's (§11 residual 1).
     * The tail stays on the frames star, which already emits one body copy and
     * has nothing to gain. `X*` and `X+` therefore never reach this rung —
     * their rmin is 0 or 1 — while `X{4000,}` does, and before this clause it
     * did not: it replicated 4,001 mandatory copies and was REFUSED while
     * `X{4000}` compiled. §8.5 cell 3 names both spellings.
     *
     * The `rmin >= 2` term is what makes that claim hold at K = 1, where
     * `rmin >= K` alone sends `X+` to a one-trip counter: two trail entries
     * per entry (the init and the trip write) to emit the one copy the
     * frames rung emits anyway, and the lower declared capacity that follows
     * (cfcount_report.md). */
    if (a->u.rep.rmax < 0) return a->u.rep.rmin >= v->unroll_k && a->u.rep.rmin >= 2;
    return a->u.rep.rmin >= v->unroll_k
        || (a->u.rep.rmax - a->u.rep.rmin) >= v->unroll_k;
}

/* How many times the counter rung EMITS the body for an exact count: K copies
 * inside the trip, plus the `m mod K` residue copies in the tail. This is the
 * number that replaces `m` everywhere the frames rung would have replicated,
 * and it is what makes `((a)|ab){4000}` compile — 8 copies where the frames
 * rung wanted four thousand. Shared by the emitter and both pre-passes so the
 * three cannot disagree about how much body there is. */
static int vm_counter_copies(const Vm *v, const Ast *a, bool cuts)
{
    const int K = v->unroll_k;
    const int m = a->u.rep.rmin, nopt = a->u.rep.rmax - a->u.rep.rmin;
    const int mand = (m >= K ? K + m % K : m);
    if (a->u.rep.rmax < 0) return mand + 1;   /* + the star's own single body copy */
    /* The POSSESSIVE optional phase has NO trip, NO tail and NO K [R25 E6]:
     * it is ONE emitted body re-entered per iteration, because the cut at each
     * iteration boundary is what the shape buys and unrolling buys nothing on
     * top of it. That is also why §8.5's byte-identity cell is scoped away
     * from this arm — a possessified repeat cannot satisfy it at any --unroll. */
    /* [M6.4.2] `cuts`, not `a->u.rep.possessive`: a LIFTED semantic possessive takes
     * the same single re-entered body, and a copy count that disagreed with
     * emission would size PCREC_MAX_VM_REPEAT_COPIES against the wrong tree. */
    if (cuts) return mand + (nopt >= K ? 1 : nopt);
    return mand + (nopt >= K ? K + nopt % K : nopt);
}

/* Would the counter rung at `K` = 1 write `a`'s body fewer than `copies` times?
 * 1 is the unroll ladder's last factor and no factor writes fewer copies of any
 * one repeat, so "no" for every repeat means that no factor helps the program
 * (K207). Asked through the two functions above, so it cannot disagree with
 * what an attempt at `K` = 1 emits. */
static bool vm_unroll_would_help(Vm *v, const Ast *a, bool cuts, int copies)
{
    if (pcrec_cx_xhas(v->cx, PCREC_XKEY(COUNTER))) return false;
    const int k = v->unroll_k;
    v->unroll_k = 1;
    const bool fewer = vm_counter_fits(v, a) && vm_counter_copies(v, a, cuts) < copies;
    v->unroll_k = k;
    return fewer;
}

/* ---- AST predicates ------------------------------------------------------*/

/* The node under any capturing wrappers. `A_CAP` adds capture bookkeeping and
 * no matching, so `(((x)))` and `x` are the same subject to a SHAPE question
 * — which is why `vm_det_seq` strips them before it classifies, and a body
 * written with groups in it is still recognised as the deterministic sequence
 * it is. */
static const Ast *bare(const Ast *a)
{
    while (a->k == A_CAP) a = a->l;
    return a;
}

/* ---- [M6.4.2] THE ATOMIC LIFT: two predicates, five callers ---------------
 *
 * `(?>X q)` and `X q+` are the same construct (parse.c desugars the suffix to
 * `A_ATOMIC(A_REP(X))`), and the naive lowering — vm_atomic's general shape
 * around an ordinary quantifier — costs `RX_RESUME_FRAMES` where the SAME
 * language spelled `a*+` costs one frame: `vm_star` pushes one frame per
 * iteration and the cut only reclaims them at the group's exit. So an
 * `A_ATOMIC` whose child is an `A_REP` LIFTS its cut into that quantifier's own
 * possessive rung, which cuts per iteration.
 *
 * THE LIFT IS NOT FREE, AND THE R31 PANEL REFUTED THE CLAIM THAT IT IS TWICE,
 * THE SAME WAY BOTH TIMES. The possessive rungs' shape is licensed by
 * eng_brep_design.md §2.2's verdict, and each licence is a separate CONJUNCT
 * of that verdict which a USER-WRITTEN possessive deletes:
 *
 *   - `vm_poss_star` HAS NO EMPTY-ITERATION GUARD, and says so, because §2.2
 *     refuses to possessify a NULLABLE body at all. `(?>(?:a*)*)b` is legal in
 *     both oracles and has one; routed onto that rung the emitted matcher
 *     PUSHES AND CUTS AT ZERO CONSUMPTION FOREVER, and no work charge fires to
 *     stop it. Sabotage row S100's expected result is a TIMEOUT.
 *   - THE POSSESSIVE RUNGS ARE GREEDY-ONLY BY SIGNATURE — `vm_opt_chain` takes
 *     `bool greedy`, `vm_poss_chain`/`vm_poss_star`/`vm_counter_poss_opt` do
 *     not and never read it, and `vm_cursor_rep`'s possessive scan is
 *     unconditionally maximal — because :2053-2062 argues the PREFERENCE
 *     COLLAPSE as a §2.2 consequence: under disjointness both preferences land
 *     on the maximal exit. `(?>a*?)b` has no §2.2 verdict and its lazy exit is
 *     NOT the maximal one. MEASURED: 7 of 8 lift-eligible lazy cells
 *     miscompile — `(?>a*?)b` on "aaab" is (3,4) in BOTH oracles and (0,4)
 *     through the lift. Sabotage row S99.
 *
 * §14 item 9 records the shape rather than the two instances: this claim has
 * been refuted twice the same way, so the enumeration of §2.2 consequences the
 * emitted shapes depend on is EMPIRICAL and may be incomplete. The systematic
 * version — read §2.2's conjuncts and ask of EACH which emitted shape depends
 * on it — is what found the third one, the RUNG'S OWN GATE (`vm_rev_canmove`'s
 * exact-count clause), which is condition (d) at that function.
 *
 * SO THE LIFT'S SCOPE IS GREEDY, NON-NULLABLE `A_REP` BODIES, CHECKED HERE AND
 * ASSERTED AGAIN AT EACH RUNG'S OWN ENTRY. Everything else takes the general
 * shape, which is correct for every body and merely more expensive. */
static bool vm_lifts(const Ast *a)
{
    const Ast *r = a->l;
    if (r->k != A_REP)     return false;   /* the lift is an A_REP shape */
    if (!r->u.rep.greedy)        return false;   /* carve-out TWO  (§3.2.2a) */
    if (pcrec_nullable(r->l)) return false;   /* carve-out ONE  (§3.2.2)  */
    return true;
}

/* DOES THIS `A_REP` EMIT A CUT? The ONE predicate the emitter and all four
 * pre-passes call instead of reading `->u.rep.possessive` — src/gen/NOTES.md's
 * one-call-one-truth rule, and `vm_cut`'s own header gives the precedent (the
 * work charge became a primitive because "the charge has THREE emission sites
 * in two different spellings" and a probe missed one).
 *
 * IT MUST BE ONE PREDICATE BECAUSE THE PRE-PASSES ARE NOT ADVISORY. `->
 * possessive` is read at 23 sites over 8 functions, three of them pre-passes
 * that must agree with emission EXACTLY or the artifact is malformed rather
 * than merely slow: `vm_count_slots` allocates the cut-mark slot (a lift it
 * cannot see runs `vm_slot_mark(v, v->nmark++)` past `RX_NSLOTS` — an
 * OUT-OF-BOUNDS WRITE IN EMITTED CODE, K27's class), `vm_cost_rep` computes
 * the frame and trail budgets from the possessive branch, and `vm_counter_
 * copies` decides how many body copies exist. Sabotage row S98.
 *
 * `vm_rev_canmove` is the SHARPEST of the four and the reason this is a
 * predicate rather than a convention: it returns `!a->u.rep.possessive && ...`, so a
 * lifted possessive read through the raw field is handed a RETREAT FRAME and
 * CAN GIVE BACK — the uncut semantics, silently. §6.5's `rd_shape` decline
 * closes the plain-group case and cannot reach this one, because `rd_shape`
 * sees the `A_REP`, not the `A_ATOMIC` above it.
 *
 * THREADED, NOT STORED, and that is a correctness choice rather than an
 * elegant one (D67's corollary, R31 re-check N2). `struct Ast` has no parent
 * pointer and the pre-passes are independent descents from the root, so a node
 * cannot ask whether it is under an `A_ATOMIC`; the obvious alternative is a
 * `lifted` flag written at parse time, and it goes STALE — under
 * `--harness=no-possessify` the free discharge RUNS and `run_possessify` DOES NOT, so
 * a flag left behind by a deleted `A_ATOMIC` would cut a loop the flag was
 * passed to leave uncut. Threading has no state a rewrite can leave behind,
 * because the answer is recomputed from the shape that is actually there.
 *
 * `under_atomic` is a ONE-LEVEL EDGE PROPERTY: true only for the `A_REP` that
 * is the DIRECT child of a lifting `A_ATOMIC`, false everywhere inside that
 * quantifier's body. A greedy `A_REP` containing a lazy one is closed by that
 * definition rather than by a special case — measured `(?>(?:a*?b)*)d` at
 * RUNGS 0x5 / STRATS 0x3, the outer collapse not leaking inward. */
static bool vm_cuts(const Ast *a, bool under_atomic)
{
    return a->u.rep.possessive || under_atomic;
}

/* DOES THIS `A_REP` TAKE THE REVERSE-DETERMINISTIC RUNG? `a->u.rep.revbody` is
 * src/opt/revdet.c's verdict AND the material the backward walk is emitted
 * from, so it was read directly at three sites — the emitter, `vm_cost_rep` and
 * `vm_count_slots`. [M6.4.2] adds a SECOND condition, so it becomes a
 * predicate, on `vm_counter_fits`'s own precedent ("the one shared predicate
 * the two pre-passes also call, never a second reading of the same
 * conditions").
 *
 * THE SECOND CONDITION IS RULE 3's (d), and putting it at only ONE of the three
 * sites is a MEASURED defect rather than a tidiness argument. With the decline
 * in `vm_rep` alone, `pcrec --engine=vm --no-captures --harness=no-possessify
 * '(?>(?:a|bc){2})d'` emitted an artifact whose pre-pass had allocated three
 * REVDET slots and no mark while the emitter took the FRAMES rung and asked for
 * a mark — so `RX_SET(RX_SLOT_REVDET0_ENTRY, resume_depth)` and `RX_CUT(2)`
 * both landed on the revdet loop's OWN entry slot. That is exactly the
 * two-live-loops-share-one-slot failure `vm_count_slots`' header names, and
 * exactly why E4 asked for one named predicate rather than three agreeing
 * readings.
 *
 * See `vm_rev_canmove` for what condition (d) IS and why (a), (b) and (c) do
 * not imply it. The population is measured EMPTY at the default flags —
 * `rd_shape`'s gate is strictly stronger than §2.2's on everything
 * constructible, so a revdet-approved exact-count body is always possessified
 * too — and `--harness=no-possessify` is what makes the branch live, since the
 * discharge and the lift both run while `run_possessify` does not. */
static bool vm_revdet_fits(const Ast *a, bool under_atomic)
{
    if (!a->u.rep.revbody) return false;
    if (under_atomic && !a->u.rep.possessive && a->u.rep.rmax >= 0 && a->u.rep.rmin == a->u.rep.rmax)
        return false;
    return true;
}

/* ---- the class pool -----------------------------------------------------*/

/* A pool class's members as the kit's interval-set input: the bitmap's
 * maximal runs, ascending (cpset.c's sorted, disjoint, non-adjacent
 * invariant by construction). Arena-backed; the count goes to `*n`. */
static const PcrecCpRange *vm_cls_runs(Vm *v, const uint8_t *bits, int *n)
{
    PcrecCpRange *iv = pcrec_arena_alloc(&v->cx->arena, 128 * sizeof *iv);
    int k = 0;
    for (unsigned c = 0; c < 256; ) {
        if (!cls_has(bits, c)) { c++; continue; }
        iv[k].lo = c;
        while (c < 256 && cls_has(bits, c)) c++;
        iv[k++].hi = c - 1;
    }
    *n = k;
    return iv;
}

/* Interns a 256-bit class bitmap in the pool and returns its index, returning
 * the EXISTING index for a bitmap already there — so a pattern that tests the
 * same class at twenty sites emits one table, not twenty. The index is the
 * only name the emitted test and the emitted table array share. Pool is
 * arena-backed and doubled.
 *
 * A NEW class's form is chosen here by `pcrec_clskit_select` at the
 * artifact's `--tune` position ([CLS-TREE] S2; clskit.c's byte rows), as
 * one call's worth; `vm_cls_tables` re-asks for a table-or-kit class once
 * the program is written and its call count is known. The flags reach the
 * rows through `pcrec_clskit_deny_of`. */
static int vm_cls(Vm *v, const uint8_t *bits)
{
    const size_t at = pcrec_names_get(&v->cls_at, (const char *)bits, 32,
                                      &v->cls_probes);
    if (at != SIZE_MAX) return (int)at;
    if (v->ncls == v->clscap) {
        int ncap = v->clscap ? v->clscap * 2 : 16;
        uint8_t (*nv)[32] = pcrec_arena_alloc(&v->cx->arena, (size_t)ncap * 32);
        ClsChoice *nch = pcrec_arena_alloc(&v->cx->arena, (size_t)ncap * sizeof *nch);
        if (v->ncls) {
            memcpy(nv, v->cls, (size_t)v->ncls * 32);
            memcpy(nch, v->clsch, (size_t)v->ncls * sizeof *nch);
        }
        v->cls = nv;
        v->clsch = nch;
        v->clscap = ncap;
    }
    memcpy(v->cls[v->ncls], bits, 32);
    /* the key is this row's bytes: a growth leaves the old array in the arena */
    pcrec_names_add(&v->cx->arena, &v->cls_at, (const char *)v->cls[v->ncls],
                    32, (size_t)v->ncls);
    ClsSelectIn in = { v->cx->opt->tune, pcrec_clskit_deny_of(pcrec_cx_denies(v->cx)),
                       NULL, CLSS_VM, 1 };
    int n;
    const PcrecCpRange *iv = vm_cls_runs(v, bits, &n);
    pcrec_clskit_select(&v->cx->arena, iv, n, &in, &v->clsch[v->ncls]);
    return v->ncls++;
}

/* ---- [CLS-TREE] S4 the wide class: its byte child, or one decode + kit ----
 *
 * An `A_WCLASS` (a class some member of which encodes deeper than one code
 * unit, S3's node) reaches the VM carrying two representations of one set:
 * its code-point set and the byte alternation `pcrec_lower_enc` built. This
 * is the ONE question which the VM emits, and every reader that must agree
 * with the emission asks it — `vm_emit_node`, `vm_cost`, `vm_count_slots`
 * and the two spine flatteners through `vm_seethru` — so a program, its
 * capacities and its listing cannot disagree about a class.
 *
 * THE BYTE CHILD, when any of three holds:
 *   - `-fno-cls-kit` (`PCREC_NO_CLS_KIT`, D129 Q2's one kit-level deny);
 *   - the encoding's table has no `PCREC_ENCE_DECODE` row — the emitter asks
 *     the TABLE, never which encoding it is (DD-12 (7));
 *   - the set is ONE code point. That is a LITERAL, not a class: its child
 *     is exactly its encoding, and every literal form this emitter owns — a
 *     `pcrec_lit_run` compare, an island word, a cursor stride — reads
 *     bytes. Decoding a known byte string buys neither bytes nor time.
 * Otherwise ONE decode + kit test (design §2.2, §6.1). */
static bool vm_wcls_bytes(Ctx *cx, const Ast *a)
{
    if (pcrec_opt_has(cx->opt, PCREC_NO_CLS_KIT)) return true;
    if (!pcrec_enc_has_entry(pcrec_enc_by_id(cx->opt->encoding), PCREC_ENCE_DECODE))
        return true;
    int n;
    const PcrecCpRange *iv = pcrec_wcls_set(cx, a, &n);
    return n == 1 && iv[0].lo == iv[0].hi;
}

/* `pcrec_ast_seethru` narrowed to the wide classes that emit their byte
 * child here (`vm_wcls_bytes`): the VM's spine flatteners unroll exactly
 * those into the enclosing spine, as S3 did for all of them, and keep a
 * kit-tested class as ONE element. */
static const Ast *vm_seethru(Ctx *cx, const Ast *a)
{
    while (a->k == A_WCLASS && vm_wcls_bytes(cx, a)) a = a->l;
    return a;
}

/* Interns wide class `a`'s set in the pool and returns its index: the one
 * `<prefix>_wcls<i>` every site testing that set shares. A new set's form is
 * chosen here, once, by `pcrec_clskit_select` at the artifact's `--tune`
 * position (D131's first-match table, unchanged; the flags' row denies
 * through `pcrec_clskit_deny_of`, which no wide set's row carries). */
static int vm_wcls(Vm *v, const Ast *a)
{
    int n;
    const PcrecCpRange *iv = pcrec_wcls_set(v->cx, a, &n);
    const size_t key_len = (size_t)n * sizeof *iv;
    const size_t at = pcrec_names_get(&v->wcls_at, (const char *)iv, key_len,
                                      &v->wcls_probes);
    if (at != SIZE_MAX) return (int)at;
    if (v->nwcls == v->wclscap) {
        int ncap = v->wclscap ? v->wclscap * 2 : 8;
        VmWcls *nv = pcrec_arena_alloc(&v->cx->arena, (size_t)ncap * sizeof *nv);
        if (v->nwcls) memcpy(nv, v->wcls, (size_t)v->nwcls * sizeof *nv);
        v->wcls = nv;
        v->wclscap = ncap;
    }
    VmWcls *w = &v->wcls[v->nwcls];
    ClsSelectIn in = { v->cx->opt->tune, pcrec_clskit_deny_of(pcrec_cx_denies(v->cx)),
                       NULL, CLSS_VM, 1 };
    w->iv = iv;
    w->n = n;
    pcrec_names_add(&v->cx->arena, &v->wcls_at, (const char *)iv, key_len,
                    (size_t)v->nwcls);
    pcrec_clskit_select(&v->cx->arena, iv, n, &in, &w->ch);
    return v->nwcls++;
}

/* How a pool class's membership test is spelled — the one reading of its
 * `ROWS` choice (`clsch[ci].row`, taken at intern) with three readers:
 * `vm_cls_test` (the test expression), the class-table emission in
 * `vm_emit_search_body` (which must emit a table or matcher for EXACTLY the
 * classes whose test reads one) and the two stamps that count forms.
 *
 * INLINE: the `byte-range` row (one interval: a singleton compare, the
 * unsigned-subtract range trick, or no test for all 256) and the
 * `byte-fold` row ([FORM-CHAR]'s ASCII fold pair `(byte | 0x20) == lower`,
 * which gcc -O2 compiles to one mask + one compare with NO LOAD,
 * docs/dev/form_char_step0.md §2). Neither reads memory, so neither has a
 * table.
 *
 * Every other class is a TABLE-OR-KIT read. The program is written in the
 * per-class bitmap spelling (`VCR_SITE`), and once the pool is final the
 * table selection (`vm_cls_tables`) decides each one's final spelling: the
 * shared atom table (`VCR_ATOM`), the class's kit matcher (`VCR_KIT`, the
 * `byte-kit` row at the size-leaning positions, D131 item 5), or the bitmap
 * as written. */
typedef enum {
    VCR_INLINE,
    VCR_SITE,
    VCR_ATOM,
    VCR_KIT
} VmClsRead;

/* Is class `ci` tested by an inline compare rather than a table or kit
 * read? (One interval, or the ASCII fold pair.) */
static bool vm_cls_inline(const Vm *v, int ci)
{
    ClsTest t = pcrec_clskit_test(&v->clsch[ci]);
    return t == CLS_TEST_RANGE || t == CLS_TEST_FOLD;
}

/* A TABLE-OR-KIT READ's text: class `ci`'s membership of byte expression
 * `byte`, spelled for read form `f` — the class's own 32-byte bitmap, its
 * matcher over the shared atom table, or its kit matcher. The one spelling
 * of all three, so the re-spelling in `vm_cls_tables` finds exactly what was
 * written. */
static const char *vm_cls_read(Vm *v, VmClsRead f, int ci, const char *byte)
{
    Arena *a = &v->cx->arena;
    switch (f) {
    case VCR_SITE:
        return pcrec_clskit_read(a, CLS_TEST_TABLE, CLST_SITE,
                                 vm_rolef(v, "%s_class_bitmap%d", v->p, ci), byte);
    case VCR_ATOM:
        return pcrec_clskit_read(a, CLS_TEST_TABLE, CLST_ATOM,
                                 vm_rolef(v, "%s_class_atom%d", v->p, ci), byte);
    case VCR_KIT:
        return pcrec_clskit_read(a, CLS_TEST_KIT, CLST_SITE,
                                 vm_rolef(v, "%s_class_kit%d", v->p, ci), byte);
    case VCR_INLINE:
        break;
    }
    return "";
}

/* Records that the program read class `ci`'s table on `byte`, once per
 * distinct pair (arena-backed, grown by doubling). */
static void vm_cls_note_read(Vm *v, int ci, const char *byte)
{
    const char *key = pcrec_sb_fragf(&v->cx->arena, "%d %s", ci, byte);
    const size_t len = strlen(key);
    if (pcrec_names_get(&v->tabrd_at, key, len, &v->tabrd_probes) != SIZE_MAX) return;
    pcrec_names_add(&v->cx->arena, &v->tabrd_at, key, len, 0);
    if (v->ntabrd == v->tabrdcap) {
        int ncap = v->tabrdcap ? v->tabrdcap * 2 : 16;
        VmTabRead *nv = pcrec_arena_alloc(&v->cx->arena, (size_t)ncap * sizeof *nv);
        if (v->ntabrd) memcpy(nv, v->tabrd, (size_t)v->ntabrd * sizeof *nv);
        v->tabrd = nv;
        v->tabrdcap = ncap;
    }
    v->tabrd[v->ntabrd].ci = ci;
    v->tabrd[v->ntabrd].byte = byte;
    v->ntabrd++;
}

/* The membership test for class `ci` on byte expression `byte`. Forms and
 * their selection: `VmClsRead` above. The bitmap is the same 256-bit
 * representation the AST and the DFA already use (§2.9), so nothing here has
 * to agree with a second encoding of "which bytes". */
static void vm_cls_test(Vm *v, StrBuf *b, int ci, const char *byte)
{
    if (vm_cls_inline(v, ci)) {
        pcrec_clskit_emit_inline(b, &v->clsch[ci], byte);
        return;
    }
    pcrec_sb_puts(b, vm_cls_read(v, VCR_SITE, ci, byte));
    vm_cls_note_read(v, ci, byte);
}

/* The same membership test appended to a record's condition `f`: the class
 * kit's inline piece, or the table read as text (recorded for the
 * re-spelling), exactly as vm_cls_test spells it. */
static void vm_cls_frag(Vm *v, VmFrag *f, int ci, const char *byte)
{
    if (vm_cls_inline(v, ci)) {
        pcrec_vm_frag_cls(v->sb, f, &v->clsch[ci], byte);
        return;
    }
    pcrec_vm_frag_text(v->sb, f, vm_cls_read(v, VCR_SITE, ci, byte));
    vm_cls_note_read(v, ci, byte);
}

/* Counts how many interned classes take the FOLD comparison.
 *
 * [FORM-CHAR] the `<PREFIX>_VM_CLS_FOLDS` stamp's one derivation: how many
 * pool classes took the `byte-fold` row. Distinct pool entries are distinct
 * sets, so distinct fold classes have distinct compare constants — which is
 * what lets a structural check count the stamp against the artifact's own
 * text. */
static int vm_cls_fold_count(const Vm *v)
{
    int n = 0;
    for (int i = 0; i < v->ncls; i++)
        if (pcrec_clskit_test(&v->clsch[i]) == CLS_TEST_FOLD) n++;
    return n;
}

/* Counts the pool classes whose test is their KIT matcher (`VCR_KIT`), the
 * byte half of `<PREFIX>_VM_CLS_KIT` ([CLS-TREE] S2). */
static int vm_cls_kit_count(const Vm *v)
{
    int n = 0;
    for (int i = 0; i < v->ncls; i++)
        if (v->clsrd[i] == VCR_KIT) n++;
    return n;
}

/* Re-spells the finished program's table reads for their final form: every
 * recorded read of a class whose `clsrd` is not `VCR_SITE` becomes that
 * form's spelling, in one pass over the body. Every `(<prefix>_class_bitmap`
 * in the program must be a recorded read — the program is the text
 * `vm_cls_test` wrote — so one that is not is an internal error, never a
 * table read left unconverted. */
static void vm_cls_respell(Vm *v)
{
    const char *needle = vm_rolef(v, "(%s" VM_CLS_READ, v->p);
    const char **from = pcrec_arena_alloc(&v->cx->arena, (size_t)v->ntabrd * sizeof *from);
    const char **to = pcrec_arena_alloc(&v->cx->arena, (size_t)v->ntabrd * sizeof *to);
    for (int i = 0; i < v->ntabrd; i++) {
        from[i] = vm_cls_read(v, VCR_SITE, v->tabrd[i].ci, v->tabrd[i].byte);
        to[i] = vm_cls_read(v, (VmClsRead)v->clsrd[v->tabrd[i].ci],
                            v->tabrd[i].ci, v->tabrd[i].byte);
    }
    /* The body's ONE declared post-render rewrite (vm_stmt.h), which closes
     * it. */
    pcrec_vm_stmt_respell(v->sb, needle, from, to, v->ntabrd);
}

/* How many times the finished program reads each class's table, by class: the
 * occurrences of its bitmap read's opening in the body, the text
 * `vm_cls_respell` re-spells — each one a call a kit matcher would be
 * inlined at. (`tabrd` records distinct (class, byte) PAIRS, so two span
 * loops on the same cursor expression are one record and two calls.) One
 * search of the body counts them all; a search for each class read the body
 * once a class. */
static const int *vm_cls_reads(Vm *v)
{
    int *reads = pcrec_arena_alloc(&v->cx->arena, (size_t)(v->ncls ? v->ncls : 1) * sizeof *reads);
    const char *needle = vm_rolef(v, "(%s_class_bitmap", v->p);
    const size_t nl = strlen(needle);
    const char *q = pcrec_vm_stmt_text(v->sb), *end = q + strlen(q);
    while ((q = pcrec_text_find(q, end, needle, nl)) != NULL) {
        char *after;
        q += nl;
        long ci = strtol(q, &after, 10);
        if (after != q && *after == '[' && ci >= 0 && ci < v->ncls) reads[ci]++;
    }
    return reads;
}

/* [OPT-CLSPACK] THE TABLE SELECTION (clskit.c `TAB_ROWS`, D131 item 6),
 * taken once the pool is final — after the program is emitted, because the
 * pool is discovered by emitting it, and after `vm_plan_entry` has chosen
 * the entry rung on the program's length (`VmEntry.program_bytes`), so the
 * re-spelling cannot move the rung: measured, a twelve-class witness whose
 * atom spelling is shorter crossed the 4,096-byte knee and took rung
 * `inline`, 2.5x the `__text` of its bitmap twin. Its input is every pool
 * class whose test is a table-or-kit read (`vm_cls_inline` false), as a
 * byte set; its deny is `-fno-cls-pack`. The atom row gives all of them the
 * atom form; otherwise each takes its `ROWS` form re-asked at the number of
 * reads the program makes of it — its kit matcher where `byte-kit` finds
 * the kit smaller ([CLS-TREE] S2, D139 item 1), else its bitmap. Fills
 * `v->clstab`, `v->clsatom` and `v->clsrd`, and re-spells the program
 * (`vm_cls_respell`) when any read is not the bitmap it was written as. */
static void vm_cls_tables(Vm *v)
{
    Ctx *cx = v->cx;
    size_t cap = (size_t)(v->ncls ? v->ncls : 1);
    const PcrecCpRange **sets = pcrec_arena_alloc(&cx->arena, cap * sizeof *sets);
    int *nivs = pcrec_arena_alloc(&cx->arena, cap * sizeof *nivs);
    int n = 0;
    v->clsatom = pcrec_arena_alloc(&cx->arena, cap * sizeof *v->clsatom);
    v->clsrd = pcrec_arena_alloc(&cx->arena, cap);
    for (int i = 0; i < v->ncls; i++) {
        v->clsatom[i] = -1;
        v->clsrd[i] = VCR_INLINE;
        if (vm_cls_inline(v, i)) continue;
        sets[n] = v->clsch[i].kit.iv;
        nivs[n] = v->clsch[i].kit.n;
        v->clsatom[i] = n++;
    }
    /* `-fno-cls-pack`, and `-fno-cls-kit` since the atom table is a kit form
     * (clskit.c `pcrec_clskit_tabdeny_of`). */
    pcrec_clskit_select_tables(&cx->arena, sets, nivs, n, cx->opt->tune, CLSS_VM,
                               pcrec_clskit_tabdeny_of(cx->opt->flags), &v->clstab);
    bool respell = false;
    const int *reads = n ? vm_cls_reads(v) : NULL;
    for (int i = 0; i < v->ncls; i++) {
        if (v->clsatom[i] < 0) continue;
        /* The class's form again, now priced at the number of times the
         * program reads it: a kit is inlined per read, a table is paid once
         * (clskit.c's `byte-kit` predicate, D139 item 1). */
        ClsKit k = v->clsch[i].kit;
        ClsSelectIn in = { cx->opt->tune, pcrec_clskit_deny_of(pcrec_cx_denies(cx)),
                           &k, CLSS_VM, reads[i] };
        pcrec_clskit_select(&cx->arena, k.iv, k.n, &in, &v->clsch[i]);
        if (v->clstab.form == CLST_ATOM)             v->clsrd[i] = VCR_ATOM;
        else if (pcrec_clskit_test(&v->clsch[i]) == CLS_TEST_KIT) v->clsrd[i] = VCR_KIT;
        else                                         v->clsrd[i] = VCR_SITE;
        if (v->clsrd[i] != VCR_SITE) respell = true;
    }
    if (respell) vm_cls_respell(v);
}

/* ---- §2.5's cursor ladder: is this body a deterministic fixed-length run? --
 *
 * Returns the body's length in bytes (>= 1) and fills `out` with its class
 * sequence, or 0 when the body does not qualify.
 *
 * WHY THIS RUNG IS NOT OPTIONAL. §2.5's STRUCTURAL note: a quantified SIMPLE
 * item must not push one frame per iteration, because an 8 MB `a*` cannot
 * store 8 M frames in an allocation-free matcher. So this is not a speed
 * optimization that could be deferred to M4.6 — without it the VM cannot run
 * `a*` on a long subject at all.
 *
 * EXACTNESS CONDITION (§2.5): determinism plus fixed length give any consumed
 * run a UNIQUE decomposition into iterations, so every retreat position is a
 * real iteration boundary and no other exists. A choice-bearing body like
 * `(a|bc)` breaks the constant stride and falls back to frames — which is why
 * A_ALT is rejected here even when its branches happen to have equal length:
 * equal length is not determinism, and the capture spans D44.1 derives from
 * the cursor would be wrong for the branch not taken.
 *
 * D44.1 EXTENDS the rung to CAPTURE-BEARING bodies, which §2.5 as originally
 * written excluded by definition (a capture write needs an RX_SET call, which
 * a plain span loop never makes) — so every capture-bearing quantifier fell
 * back to one frame PER ITERATION regardless of whether its body was actually
 * deterministic, which is where the panel's measured Θ(n) working set came
 * from. Here A_CAP is transparent to the length computation and its group's
 * span is DERIVED FROM THE CURSOR at loop exit instead (see vm_cap_offsets),
 * so a deterministic capture-bearing body allocates no per-iteration frame
 * AND no per-iteration trail entry.
 *
 * THE RUNGS THIS DOES NOT IMPLEMENT, named so they are not mistaken for
 * oversights: disjoint-follow auto-possessification (§6.3 schedules it at
 * M4.6 with the island work it shares an analysis with), the
 * reverse-deterministic backwards walk, and the boundary-record rung. Each is
 * a strict improvement over falling back to frames, none is needed for
 * correctness, and the last two need a per-quantifier reversed automaton this
 * milestone has no other customer for. */
/* Decomposes `a` into a run of up to `cap` deterministic class bitmaps written into `out`, returning how many it found, or 0 if `a` is not such a run.
 *
 * [M5.0 stage 1] `out` IS STORAGE NOW, NOT A LIST OF BORROWED POINTERS
 * (§2.5.1's AFTER row 9, the first of the four sites r54 E1 is about). It used
 * to hand back `&a->u.cls.bits[0]` — a pointer INTO the node, valid because a
 * class payload WAS 32 bytes of bitmap. There is no bitmap in a node to point
 * at any more, so each approved leaf RENDERS into the caller's row. The
 * caller's array grew from 32 pointers to 32x32 bytes (1 KB of stack at three
 * sites), which is the whole cost of removing the aliasing. */
static int vm_det_seq(Ctx *cx, const Ast *a, uint8_t (*out)[32], int cap)
{
    a = bare(a);
    switch (a->k) {
    /* [CLS-TREE] S3: its byte child, which is what sat here before the kind
     * existed — `é` is a two-byte deterministic stride, and the cursor rung
     * (`vm_cursor_fits`) takes it on ANY quantifier body, not only a revdet
     * one, so a decline here would move artifacts. */
    case A_WCLASS:
        return vm_det_seq(cx, a->l, out, cap);
    case A_CLASS:
        if (cap < 1) return 0;
        pcrec_cls_bits(cx, a, out[0]);
        return 1;
    case A_CAT: {
        /* Every approved element is at least one byte, so a spine longer
         * than `cap` cannot fit: declining FIRST bounds the recursion down
         * the left-nested spine by `cap` rather than by the pattern ([DD-10]). */
        int len = 1;
        for (const Ast *t = a; t->k == A_CAT; t = t->l)
            if (++len > cap) return 0;
        int nl = vm_det_seq(cx, a->l, out, cap);
        if (nl == 0) return 0;
        int nr = vm_det_seq(cx, a->r, out + nl, cap - nl);
        if (nr == 0) return 0;
        return nl + nr;
    }
    case A_REP: {
        /* A fixed count is still deterministic: `(?:ab){2}` is a 4-byte run.
         * Anything else — a range, or unbounded — is a choice point. */
        if (a->u.rep.rmin != a->u.rep.rmax || a->u.rep.rmin <= 0) return 0;
        int total = 0;
        for (int i = 0; i < a->u.rep.rmin; i++) {
            int nl = vm_det_seq(cx, a->l, out + total, cap - total);
            if (nl == 0) return 0;
            total += nl;
        }
        return total;
    }
    /* [CLS-TREE] S3 (D-6): the `default:` that stood here became this full
     * enumeration, so a kind added later is a `-Wswitch` alarm here rather
     * than a silent decline. `A_CAP` is unreachable (`bare` above). */
    case A_ALT: case A_EMPTY: case A_EOL:
    case A_CTX: case A_GSTART: case A_KRESET: case A_CAP: case A_BOOL: case A_ATOMIC:
    case A_LOOK: case A_BREF: case A_VAR: case A_CALL: case A_CALLOUT:
        /* A_ALT (choice), A_EMPTY (zero length), A_EOL/A_CTX (zero-width
         * assertions, which would make "scan ahead by stride" wrong).
         *
         * [M6.2 wave C] ONE OF §8.3's FOUR `default:` SITES, inspected for
         * multiline awareness and needing none: this DECLINES on the kind, and
         * a `$` is zero-width under either spelling (a `(?m)$` is an A_CTX
         * node since [DD-11.5]).
         *
         * [M6.6.2] RE-INSPECTED FOR `A_LOOK` and SOUND UNCHANGED, for the
         * sentence directly above: a lookaround is ZERO-WIDTH, so "scan ahead
         * by stride" is wrong for it exactly as it is for `$`, and declining
         * on the kind is the right answer without reading a field. This is
         * also the site that GATES the next one — `vm_cap_offsets` runs only
         * on a body this function approved.
         *
         * [DD-14] RE-INSPECTED BY HAND FOR `A_CALL`, one of design §4.4a's
         * four `default:`-carrying sites (its site 2), and SOUND WITH NO ARM
         * ADDED — recorded here because `-Wswitch` will not name this switch.
         * A call is not a STRIDE: its width is the callee's, unbounded for a
         * recursive one, and not a compile-time fact at all without the call
         * graph. `return 0` IS the decline and it is the answer a correct arm
         * would have written, so an explicit `case A_CALL:` here would be a
         * restatement rather than a decision. The decline is also what keeps
         * this function's own gate honest for the next two sites: a
         * call-bearing body is never `vm_det_seq`-approved, which is what
         * makes `vm_cap_offsets`' and the cursor rung's declines
         * unreachable rather than merely correct. */
        return 0;
    }
    return 0;   /* unreachable: the switch is exhaustive (-Wswitch) */
}

/* For the D44.1 extension: every capturing group inside a deterministic
 * fixed-length body, with its byte offset and length RELATIVE to the
 * iteration start. Returns the count, or -1 if more than `cap` were found. */
typedef struct { int group, off, len; } CapOff;

/* Walks a `vm_det_seq`-approved fixed-width body, appending one `CapOff` row
 * per capturing group found, and RETURNS the body's end offset measured from
 * `base` — so one walk yields both the group table and the iteration width.
 * Returns -1 for any node it cannot place and for an overflow of `cap`, and a
 * -1 anywhere aborts the whole walk: a caller must treat a negative return as
 * "no table", never as a partial one. */
static int vm_cap_offsets(const Ast *a, int base, CapOff *out, int *n, int cap)
{
    switch (a->k) {
    /* [CLS-TREE] S3: its byte child, for `vm_det_seq`'s reason — the two
     * must agree on the stride, and a wide class is as many bytes as its
     * child is. */
    case A_WCLASS: return vm_cap_offsets(a->l, base, out, n, cap);
    case A_CLASS: return base + 1;
    case A_CAP: {
        int end = vm_cap_offsets(a->l, base, out, n, cap);
        if (end < 0) return -1;
        if (*n >= cap) return -1;
        out[*n].group = a->u.cap.no;
        out[*n].off = base;
        out[*n].len = end - base;
        (*n)++;
        return end;
    }
    case A_CAT: {
        int mid = vm_cap_offsets(a->l, base, out, n, cap);
        if (mid < 0) return -1;
        return vm_cap_offsets(a->r, mid, out, n, cap);
    }
    case A_REP: {
        int at = base;
        for (int i = 0; i < a->u.rep.rmin; i++) {
            at = vm_cap_offsets(a->l, at, out, n, cap);
            if (at < 0) return -1;
        }
        return at;
    }
    /* [CLS-TREE] S3 (D-6): the `default:` that stood here became this full
     * enumeration; the answer is unchanged. */
    case A_ALT: case A_EMPTY: case A_EOL:
    case A_CTX: case A_GSTART: case A_KRESET: case A_BOOL: case A_ATOMIC: case A_LOOK:
    case A_BREF: case A_VAR: case A_CALL: case A_CALLOUT:
        /* [M6.6.2] RE-INSPECTED FOR `A_LOOK`, the third of design §11's four
         * `default:`-carrying sites. SOUND, and GATED by the row above: `-1`
         * IS the decline, and this runs only on a body `vm_det_seq` already
         * approved — which it cannot be with a lookaround in it, since that
         * function declines on the kind. Both halves hold independently.
         *
         * [DD-14] RE-INSPECTED BY HAND FOR `A_CALL` (design §4.4a site 3) and
         * SOUND WITH NO ARM ADDED, both halves again and independently: `-1`
         * IS the decline the design's table asks for, and a call-bearing body
         * cannot be `vm_det_seq`-approved because that function declines on
         * the kind one site up. Note this walk computes byte OFFSETS relative
         * to the iteration start — a quantity a call does not have, since its
         * width is the callee's — so declining is the only answer available
         * as well as the right one. */
        return -1;   /* unreachable for a vm_det_seq-approved body */
    }
    return -1;   /* unreachable: the switch is exhaustive (-Wswitch) */
}

/* THE RUNG DECISION, in ONE place (§2.5's ladder, D44.1's extension).
 *
 * Three call sites need it and they MUST agree: the slot counter (which sizes
 * `slot_values` before anything is emitted), the capacity analysis (which sizes the
 * two arrays and stamps the ceiling), and the emitter itself. Two of them
 * disagreeing does not produce a diagnostic — it produces a matcher whose
 * arrays are sized for a shape it does not have.
 *
 * It returns false when the body is not deterministic-fixed-length, AND when
 * its captures overflow `VM_MAX_BODY_CAPS`. The second condition is not a
 * tidiness bound: the cursor rung writes each group's span from the cursor at
 * loop exit, so a group the offset table could not hold would simply never be
 * written and would report UNSET on a match it participated in — a silent
 * wrong span, the one failure mode this project's compatibility standard
 * refuses outright. Falling back to the frames rung costs frames and is
 * always correct. */
static bool vm_cursor_fits(Ctx *cx, const Ast *rep, uint8_t (*seq)[32],
                           int *stride, CapOff *caps, int *ncaps)
{
    int n = 0;
    int len = vm_det_seq(cx, rep->l, seq, VM_MAX_STRIDE);
    if (len <= 0) return false;
    if (vm_cap_offsets(rep->l, 0, caps, &n, VM_MAX_BODY_CAPS) < 0) return false;
    *stride = len;
    *ncaps = n;
    return true;
}

/* Whether `rep` takes the cursor rung, and its body's capture count, for the
 * two pre-passes that need only those: `vm_cursor_fits` with its 2 KB of
 * scratch in this frame, which is the point ([DD-10]) — both callers recurse
 * into the body afterwards, and the scratch would otherwise ride every level
 * of that recursion. */
static PCREC_OWN_FRAME bool vm_cursor_applies(Ctx *cx, const Ast *rep,
                                              int *ncaps)
{
    uint8_t seq[VM_MAX_STRIDE][32];
    CapOff caps[VM_MAX_BODY_CAPS];
    int stride = 0;
    *ncaps = 0;
    return vm_cursor_fits(cx, rep, seq, &stride, caps, ncaps);
}

/* ---- §2.5's REVERSE-DETERMINISTIC rung: the two facts every site needs ----
 *
 * The VERDICT itself is not computed here: src/opt/revdet.c decides it and
 * leaves the body's REVERSED AST on `Ast.u.rep.revbody`, non-NULL exactly when the
 * rung applies. That is deliberate — the rung has three call sites that must
 * agree (the slot counter, the capacity analysis and the emitter) and the
 * cursor rung's own history is that a condition read three times is a condition
 * that can drift. One field, read three times, cannot.
 *
 * These two helpers are the DERIVED facts the three sites still share.
 *
 * `vm_rev_canmove`: whether the loop owes a resume frame at all. It does not
 * when it CUTS (no retreat is reachable) and it does not at an EXACT count
 * (there is one exit, so top and bottom of §2.3's chain are the same
 * position). Both cases still run the backward walk when the body has groups,
 * because the captures still have to be derived.
 *
 * [M6.4.2] THE FIRST CLAUSE READS `vm_cuts`, AND THIS IS THE SHARPEST OF THE
 * FOUR PRE-PASS SITES (R31 E4). Under RULE 2 the module never writes
 * `Ast.u.rep.possessive`, so a LIFTED possessive read through the raw field gets
 * `!a->u.rep.possessive == true` here, is handed a retreat frame, and CAN GIVE BACK
 * — answering the UNCUT language, silently. `rd_shape`'s decline (§6.5) closes
 * the plain-group case and structurally cannot reach this one: it sees the
 * `A_REP`, never the `A_ATOMIC` above it.
 *
 * THE SECOND CLAUSE IS RULE 3's CONDITION (d), AND IT IS NOT IMPLIED BY THE
 * OTHER THREE (r31eng's final finding). (a) cut-equivalence, (b)
 * preference-preservation and (c) nullable-safety are properties of the BODY;
 * a lift also inherits whatever gate the RUNG it lands on applies to itself,
 * and those gates were written for a population §2.2 had already filtered.
 * "There is one exit at an exact count" is a (U1)/(U2) UNIQUE-ITERATION
 * statement that consults no verdict, and for a body §2.2 REJECTS at
 * `rmin == rmax` it is false.
 *
 * MEASURED EMPTY TODAY, and that is why it is a comment plus a decline rather
 * than a computation: 14 bodies x 3 exact counts found no body that is
 * revdet-APPROVED and possessify-REJECTED at `rmin == rmax` — `rd_shape`'s
 * gate is strictly stronger than §2.2's on everything constructible
 * (`(?:a|ab){2}c` takes FRAMES_BOUNDED and answers correctly). The
 * NEIGHBOURING cell is NOT empty and the distinction is the point:
 * `(?:ab|cd){2,4}c` IS revdet-approved and possessify-rejected, but `rmax >
 * rmin` there, so `canmove` is true and what would break is the FIRST clause,
 * which `vm_cuts` covers. One clause of one predicate is covered by E4's fix
 * and the other by nothing, which is why (d) is its own condition.
 *
 * THE DECLINE THAT MAKES IT SAFE BY CONSTRUCTION rather than by luck is in
 * `vm_rep`: a LIFTED `A_REP` at an exact count does not take this rung at all.
 * The cell being empty today means that decline costs nothing measurable; the
 * day either gate moves it is what keeps the answer right. */
static bool vm_rev_canmove(const Ast *a, bool cuts)
{
    return !cuts && (a->u.rep.rmax < 0 || a->u.rep.rmax > a->u.rep.rmin);
}

/* Returns the body's capturing group NUMBERS, in AST order -- the dense
 * index the emitted recovery locals are addressed by. One number per
 * A_CAP node and not per emitted instance — a fixed-count repeat around a group
 * emits it several times and they all share one number and one pair of slots
 * (revdet.c's shape scan counts the same way, which is what keeps its
 * PCREC_MAX_REVDET_BODY_GROUPS bound meaning the same thing this array's size
 * means). */
static void vm_rev_caps(const Ast *a, int *out, int *n, int cap)
{
    for (;;) {
        switch (a->k) {
        case A_CLASS: case A_EMPTY: case A_EOL:
        /* [M6.2 wave E] `\K` carries no capture NUMBER, so it contributes
         * nothing to this dense index. It is also unreachable here — this
         * runs only on a revdet-approved body and src/opt/revdet.c's shape
         * scan declines every body carrying a `\K`, for a reason that is this
         * function's own subject matter: the rung recovers capture values by
         * a backward walk over iteration boundaries, and a `\K` position is
         * not on that lattice. */
        case A_CTX: case A_GSTART: case A_KRESET:
        /* [M6.5.2] carries no capture NUMBER and is UNREACHABLE for `\K`'s
         * reason: `rd_shape` declines every body holding a backreference,
         * because there is no reversed spelling of "compare against what group
         * k captured". */
        case A_BREF:
        /* [VAR] carries no capture NUMBER either, and is unreachable here for `A_BREF`'s own reason: `rd_shape` declines a body holding one. */
        case A_VAR:
        case A_CALLOUT:
        /* [DD-14] DECLINES, joining `A_BREF` and `A_ATOMIC`: it carries no
         * capture NUMBER of its own, and it is UNREACHABLE for their reason —
         * `rd_shape` (src/opt/revdet.c) declines every body holding a call.
         * RETURNING rather than reaching the callee is what keeps this dense
         * index a faithful mirror of what `rd_shape` counted: a group number
         * this walk found through `u.call.body` but `rd_shape` never saw would
         * shift every later entry and address the wrong recovery local. */
        case A_CALL:
        /* [M6.4.2] UNREACHABLE, and it declines rather than descending. This
         * runs only on a revdet-APPROVED body, and `rd_shape` (src/opt/revdet.c)
         * declines every body containing an `A_ATOMIC` — an atomic group is not
         * reversal-invariant, because its cut is defined relative to the
         * FORWARD priority order. Returning (rather than walking into the body)
         * keeps this dense index a faithful mirror of what `rd_shape` counted:
         * a group number this walk invented but `rd_shape` never saw would
         * break the correspondence PCREC_MAX_REVDET_BODY_GROUPS rests on.
         *
         * [M6.6.2] A LOOKAROUND JOINS IT, same arm and same reason one step
         * further out: `rd_shape` declines every body containing one (a
         * lookaround has no reversed spelling at all — its body runs FORWARD
         * even for a lookbehind, design §3.5), so this is unreachable, and
         * returning rather than walking into the body keeps this dense index a
         * faithful mirror of what `rd_shape` counted. A group number this walk
         * invented from inside a lookaround body would break exactly the
         * correspondence named above. */
        case A_LOOK:
        case A_BOOL: case A_ATOMIC:
            return;
        case A_CAP:
            if (*n < cap) out[(*n)++] = a->u.cap.no;
            a = a->l;
            continue;
        case A_REP:
        case A_WCLASS:   /* [CLS-TREE] S3: its byte child holds no group */
            a = a->l;
            continue;
        case A_CAT:
            while (a->k == A_CAT) { vm_rev_caps(a->r, out, n, cap); a = a->l; }
            continue;
        case A_ALT:
            while (a->k == A_ALT) { vm_rev_caps(a->r, out, n, cap); a = a->l; }
            continue;
        }
        return;
    }
}

/* How many capturing groups `vm_rev_caps` finds in `body` — the count alone,
 * for the walks that size the rung (`vm_cost_rep`, `vm_count_slots_rep`) and
 * never read the numbers. ITS OWN FRAME ([DD-10], K146): the scratch array
 * is dead before those walks recurse into the body, so it must not sit in
 * the frame every nesting level of a quantifier pays. */
static PCREC_OWN_FRAME int vm_rev_ncaps(const Ast *body)
{
    int grp[PCREC_MAX_REVDET_BODY_GROUPS];
    int ng = 0;
    vm_rev_caps(body, grp, &ng, PCREC_MAX_REVDET_BODY_GROUPS);
    return ng;
}

/* ---- capacity analysis (§2.5's two capacities, §4.5's SECOND bound) -------
 *
 * Two bounds, two errors, and they are different failures with different
 * diagnoses (§4.5): a pattern can overflow the frame array in a handful of
 * steps (`((a)|b){0,10000}` on a long subject) and a pattern can burn the step
 * budget with a two-frame stack (`(a*)b`).
 *
 * `unbounded` marks the residual class D44.1 names: quantifier bodies that are
 * NOT provably single-path, whose depth grows with the subject. For those the
 * artifact carries an HONEST STAMPED CEILING rather than silently capping at
 * whatever the default array size happens to be — a caller can then know the
 * limit without discovering it by triggering PCREC_ERR_FRAMES.
 *
 * Conservative in the safe direction throughout: over-estimating cost lowers
 * the stamped ceiling, which under-promises rather than over-promises. */
/* THE TWO WIDTH KNEES ARE `src/core/limits.def` ROWS (`VM_ISL_MIN_BRANCHES`,
 * `VM_ISL_MIN_BRANCHES_PREFIXED`), expanded by this file's own EMIT_VM home
 * dispatch above — not `#define`s here. They were bare defines until panel
 * r53's doc lens pointed out that a SELECTION KNEE is precisely what that
 * table catalogues, alongside `PCREC_DEFAULT_UNROLL_K` and
 * `PCREC_SIZE_TERM_THRESHOLD`. The measurement behind each value is cited at
 * the row and again at the decline site below. */

typedef struct {
    int idx;      /* the branch's ORIGINAL alternation index (0-based) */
    int len;      /* its literal length in bytes */
    int next;     /* the next accept AT THIS NODE, or -1 */
} VmIslAcc;

typedef struct {
    int child;    /* first child, or -1 — children in ASCENDING edge byte */
    int sib;      /* next sibling, or -1 */
    int parent;   /* -1 at the root */
    int acc;      /* first accept record at this node, or -1 */
    int acclast;  /* last accept record, so appending is O(1) and the list
                   * stays in ascending original index: branches are inserted
                   * in index order, so appending IS sorting */
    int nacc;
    int nkids;
    int depth;    /* bytes consumed to reach this node */
    int npath;    /* accepts on the root..here path, this node's included —
                   * the study's MASK DEPTH, as a compile-time number */
    int chain;    /* the node owning the candidate chain this node's
                   * walk-dies-here exit takes: the deepest ancestor-or-self
                   * with an accept, or -1 for "no branch matched, fail" */
    int lbl;      /* the dispatch label */
    int chainlbl; /* the FIRST candidate's label, on a node with accepts */
    unsigned char byte; /* the edge byte that reaches this node */
} VmIslNode;

typedef struct {
    VmIslNode *nd;
    int        nnd, ndcap;
    VmIslAcc  *acc;
    int        nacc, acccap;
    int        nbr;
    int        maxdepth;
    int        maxpath;    /* the largest npath over the trie */
    long long  trysites;   /* candidate try sites the emission will write */
    long long  pushes;     /* RX_PUSH sites the emission will write */
    /* [ENG-ISL] the size rule's own two numbers, kept so `--emit-ir` can
     * REPORT them: a reader asking "why did my alternation not get an island"
     * gets the comparison rather than a shrug, and the factor that separates
     * the two populations was chosen by reading these off a corpus. */
    long long  est_isl, est_chain;
} VmIsl;


/* [ENG-ISL] the analysis, defined beside `vm_alt` where it is emitted and
 * declared here because `vm_count_slots` below must ask the SAME question. */
static bool vm_isl_build(Vm *v, VmIsl *t, const Ast *a);

/* What one array (the frames, or the trail) can hold at once, as a line in the
 * bytes a node has consumed: after `k` bytes a finished node has left at most
 * `empty + per * k` entries, and while it ran at most `peak` more were live.
 * `empty` is what NO byte pays for: an iteration that matched empty, a
 * capture's writes, a lookaround's whole body. `first` is what the node's own
 * first byte can cost, at most `per`: a loop's iteration adds its price to that
 * byte alone, not to every byte inside it. K236. */
typedef struct {
    long long empty, peak, per, first;
} Hold;

struct Cost {
    long long frames, trail;  /* max simultaneously live (bounded part) */
    long long pf, pt;         /* per-ITERATION frames/trail of the outermost
                               * growing quantifier, read as per byte: the
                               * declared ceiling is never more than the
                               * capacity over it. An iteration that consumes
                               * nothing is `hf`/`ht`'s to count, not this
                               * number's (`vm_plan_ceiling`). */
    bool      unbounded;      /* depth grows without a static bound */
    bool      growable;       /* depth grows WITH the subject at all — true for
                               * `unbounded`, and ALSO for a bounded repeat
                               * whose count is large. The two are stamped the
                               * same way and the distinction only decides
                               * whether the EXACT requirement is worth trying
                               * to honour. */
    /* THE BOUND THE CEILING IS HELD TO (K236): what the node can really hold,
     * frames and trail, whatever it consumes. */
    Hold      hf, ht;
    long long fixed;          /* bytes every match consumes that `per` pays for
                               * and no growing loop can take: they pay for the
                               * constant part */
    bool      open;           /* something in it grows without leaving the
                               * bytes that follow it (a linked call, a cut
                               * group: the follow-min stops there) */
    long long bytes;          /* least bytes consumed outside the calls of the
                               * cycle being priced */
    bool      recurs;         /* holds such a call, `before` such bytes at
                               * least in front of it */
    long long before;
};

/* The cost walk writes its answer through `c`: it recurses once a nesting
 * level, and a `Cost` returned by value is a copy on every level's stack
 * (docs/spec/limits.md 3.10, K236). */
static void vm_cost(Vm *v, const Ast *a, bool under_atomic, Cost *c);

/* Where every number of a `Cost` stops. Counts multiply down a nest and pass
 * 2^63 at four levels of `{65535}` (r294 F1: a wrapped product declared a
 * capacity of ONE frame), so each is held here at every node: far past any
 * capacity an artifact can declare (an `int`), and so far under 2^63 that one
 * node's own arithmetic, two products by a repeat count (at most 65535) and a
 * few small terms, cannot overflow. */
#define VM_COST_MOST (1LL << 40)

static void cost_clamp(Cost *c)
{
    if (c->frames > VM_COST_MOST) c->frames = VM_COST_MOST;
    if (c->trail  > VM_COST_MOST) c->trail  = VM_COST_MOST;
    if (c->pf     > VM_COST_MOST) c->pf     = VM_COST_MOST;
    if (c->pt     > VM_COST_MOST) c->pt     = VM_COST_MOST;
    long long *const more[] = { &c->hf.empty, &c->hf.peak, &c->hf.per,
                                &c->hf.first, &c->ht.empty, &c->ht.peak,
                                &c->ht.per, &c->ht.first,
                                &c->fixed, &c->bytes, &c->before };
    for (size_t i = 0; i < sizeof more / sizeof *more; i++)
        if (*more[i] > VM_COST_MOST) *more[i] = VM_COST_MOST;
}

/* A node's own entries, `frames` and `trail` of them, that it pushes once
 * whatever it consumes: into both tallies, so that a construct cannot be
 * priced in one and forgotten in the other. */
static void cost_charge(Cost *c, long long frames, long long trail)
{
    c->frames   += frames;
    c->hf.empty += frames;
    c->trail    += trail;
    c->ht.empty += trail;
}

/* What two nodes that run one after the other hold: both leave their constant
 * part, and each byte goes to one of them. The second can hold the first byte
 * where the first can be `empty`. */
static void hold_add(Hold *acc, Hold r, bool empty)
{
    if (empty && r.first > acc->first) acc->first = r.first;
    acc->empty += r.empty;
    acc->peak   = acc->peak > r.peak ? acc->peak : r.peak;
    acc->per    = acc->per  > r.per  ? acc->per  : r.per;
}

/* What one of two nodes holds, whichever runs. */
static void hold_max(Hold *acc, Hold r)
{
    acc->empty = acc->empty > r.empty ? acc->empty : r.empty;
    acc->peak  = acc->peak  > r.peak  ? acc->peak  : r.peak;
    acc->per   = acc->per   > r.per   ? acc->per   : r.per;
    acc->first = acc->first > r.first ? acc->first : r.first;
}

/* A cut discards the frames the node left; they were live until then. */
static void hold_cut(Hold *h)
{
    h->peak += h->empty;
    h->empty = 0;
}

/* The follow-min stops at this node's edge, so a loop inside it can consume
 * the bytes that what follows needs. */
static void cost_open(Cost *c)
{
    c->open = c->open || c->hf.per > 0 || c->ht.per > 0;
}

/* Adds `r` into `*acc`, field by field -- the SUM a concatenation's cost
 * takes, since every element's frames/trail/steps are simultaneously live
 * or sequentially charged. `unbounded`/`growable` OR, since either
 * contributor being unbounded makes the sum unbounded too. See `vm_cost_alt`
 * below for the sibling combiner, `cost_max`, and why the two read as SUM
 * versus ONE-PLUS-MAX rather than sharing one shape. */
static void cost_add(Cost *acc, const Cost *r)
{
    acc->frames += r->frames;
    acc->trail  += r->trail;
    acc->pf     += r->pf;
    acc->pt     += r->pt;
    hold_add(&acc->hf, r->hf, acc->bytes == 0);
    hold_add(&acc->ht, r->ht, acc->bytes == 0);
    if (!acc->open) acc->fixed += r->fixed;
    acc->open = acc->open || r->open;
    if (r->recurs && (!acc->recurs || acc->bytes + r->before < acc->before))
        acc->before = acc->bytes + r->before;
    acc->recurs = acc->recurs || r->recurs;
    acc->bytes += r->bytes;
    cost_clamp(acc);
    acc->unbounded = acc->unbounded || r->unbounded;
    acc->growable  = acc->growable  || r->growable;
}

/* Takes the field-wise max of `*acc` and `r` -- the MAX an alternation's
 * cost takes, since at most one branch's frames/trail/steps are live at a
 * time. `unbounded`/`growable` OR, for the same reason `cost_add` ORs them.
 * The chain's own `1 +` on `frames` per level tried is deliberately NOT
 * folded in here: `vm_cost_alt` adds it at its own call site, so a reader
 * sees the alternation's max-plus-one shape at the point that owns it
 * rather than buried inside a generic combiner. */
static void cost_max(Cost *acc, const Cost *r)
{
    acc->frames = acc->frames > r->frames ? acc->frames : r->frames;
    acc->trail  = acc->trail  > r->trail  ? acc->trail  : r->trail;
    acc->pf     = acc->pf     > r->pf     ? acc->pf     : r->pf;
    acc->pt     = acc->pt     > r->pt     ? acc->pt     : r->pt;
    hold_max(&acc->hf, r->hf);
    hold_max(&acc->ht, r->ht);
    acc->fixed = acc->fixed < r->fixed ? acc->fixed : r->fixed;
    acc->open  = acc->open || r->open;
    if (r->recurs && (!acc->recurs || r->before < acc->before))
        acc->before = r->before;
    acc->recurs = acc->recurs || r->recurs;
    acc->bytes  = acc->bytes < r->bytes ? acc->bytes : r->bytes;
    acc->unbounded = acc->unbounded || r->unbounded;
    acc->growable  = acc->growable  || r->growable;
}

/* Flattens a left-nested `A_ALT` chain into a branch array, ascending
 * original order -- the one walk `vm_cost_alt` and `vm_alt`'s own emission
 * share, called from both rather than kept as two copies that could drift.
 * `*out` is set to an arena array of the returned count, `(*out)[0]` being
 * the chain's leftmost (first-written) branch. */
static int vm_alt_flatten(Ctx *cx, const Ast *a, const Ast ***out)
{
    int nbr = 1;
    for (const Ast *t = a; t->k == A_ALT; t = vm_seethru(cx, t->l)) nbr++;
    const Ast **br = pcrec_arena_alloc(&cx->arena, (size_t)nbr * sizeof(Ast *));
    int i = nbr;
    const Ast *t = a;
    while (t->k == A_ALT) { br[--i] = t->r; t = vm_seethru(cx, t->l); }
    br[0] = t;
    *out = br;
    return nbr;
}

/* Flattens a left-nested `A_CAT` spine into an element array in written
 * order, `(*out)[0]` the leftmost — the one flattening the concatenation's
 * three readers (`vm_cat`'s emission, `vm_cost_cat`, `vm_count_slots`) share,
 * so `pcrec_lit_run` sees the same element array at all three. Walked
 * iteratively (D10): a spine is as long as the pattern. */
static int vm_cat_flatten(Ctx *cx, const Ast *a, const Ast ***out)
{
    int n = 1;
    for (const Ast *t = a; t->k == A_CAT; t = vm_seethru(cx, t->l)) n++;
    const Ast **el = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof(Ast *));
    int i = n;
    const Ast *t = a;
    while (t->k == A_CAT) { el[--i] = t->r; t = vm_seethru(cx, t->l); }
    el[0] = t;
    *out = el;
    return n;
}

/* The literal run at element `j` of a flattened concatenation as THIS
 * program emits it: `pcrec_lit_run`'s length, or 0 under `-fno-lit-run`
 * (`PCREC_NO_LIT_RUN`, docs/spec/tuning.md §2.31). The one question
 * `vm_cat`, `vm_cost_cat` and `vm_count_slots` ask, so the deny reaches all
 * three readers at once. */
static int vm_lit_run(Vm *v, const Ast *const *el, int n, int j,
                      unsigned char *out)
{
    if (pcrec_opt_has(v->cx->opt, PCREC_NO_LIT_RUN)) return 0;
    return pcrec_lit_run(v->cx, el, n, j, out);
}

/* What a repeat's rung writes of its own, for `vm_hold_rep`. */
typedef struct {
    bool      cuts;     /* cut back to the loop's mark at every boundary */
    bool      scan;     /* revdet: the scan leaves none of the body's frames */
    bool      back;     /* revdet: ... and can give back bytes it has scanned */
    long long once;     /* trail entries whatever the iterations */
    long long each;     /* trail entries an iteration */
    bool      tested;   /* the rung tests the length before EACH iteration, so
                         * one that starts has the body's least width left; a
                         * rung that does not say so is charged for it */
} RepOwn;

/* Whether the counter rung tests the length before each of its iterations: a
 * mandatory trip of K tests once (`vm_counter_phase`), so its later iterations
 * can start where a linked call in the body has eaten what the test saw. */
static bool vm_counter_tests_each(const Vm *v, int m)
{
    return m < v->unroll_k || v->unroll_k == 1;
}

/* A loop over `body` whose iteration's first byte pays `step` more. */
static Hold hold_loop(Hold body, long long empty, long long peak, long long step)
{
    const long long first = body.first + step;
    return (Hold){ empty, body.peak + peak,
                   body.per > first ? body.per : first, first };
}

/* Fills `c`'s hold fields for the repeat `a` over the body cost `b`: what the
 * loop holds, split into what a byte pays for and what none does. By the ways
 * out of a loop:
 *
 *  an iteration that consumed   its first byte pays for its constant part
 *                               (`step`, `note`): the body's, and the frame a
 *                               GREEDY loop pushed for it. A LAZY loop's frame
 *                               was popped to run it.
 *  an iteration that matched    nothing pays. There are as many as the count
 *  empty                        allows (`(?:(a)?){4000}`: 4000 on the empty
 *                               subject), an unbounded tail's being one, since
 *                               its guard ends the loop after it. So nested
 *                               counts MULTIPLY, through `b`'s constant part.
 *  a LAZY loop left with        nothing pays for the one frame that would run
 *  iterations to go             another iteration (`lazy`).
 *  an iteration UNDER WAY that  the byte it will consume, where the rung tests
 *  has consumed nothing yet     the length before each iteration (`tested`):
 *                               the byte is there. Else nobody (`late`): it is
 *                               one more while the loop runs, unless it is
 *                               counted already: in a count priced whole, or
 *                               as the empty iteration of a nullable body.
 *  a body that cannot consume   every iteration is an empty one (`never`): the
 *                               loop has no price per byte.
 *  a cut loop                   the frames go; the mandatory iterations' and
 *                               one more were live (`peak`). The trail stays.
 *  a scan that gives bytes back the frames go; the trail keeps what the scan
 *  (`back`)                     wrote, and the bytes that would pay are free
 *                               again. So the whole scan is constant, over the
 *                               `hold_len` bytes it can read. No witness: the
 *                               artifact's trail compaction frees the repeated
 *                               writes first, and no price here counts on it.
 *
 * The length test covers an iteration only while the loop is in its body: that
 * is why the lazy frame above, which outlives the loop, is not covered.
 *
 * A bounded repeat's iterations may also be counted whole, whatever they
 * consume. Which form is the smaller depends on the capacity, so a nullable
 * body and a single iteration, where whole is never worse, take it always and
 * the others take it as `hold_whole` says; `vm_held` asks both ways. */
static void vm_hold_rep(Vm *v, Cost *c, const Ast *a, const Cost *b, RepOwn own)
{
    const long long m = a->u.rep.rmin;
    const bool ends  = a->u.rep.rmax >= 0;
    const long long opt = ends ? a->u.rep.rmax - m : 1;
    const bool null  = pcrec_nullable(a->l);
    const bool never = null && pcrec_cwmax(a->l) == 0;
    const bool whole = never || (ends && (null || m + opt == 1 || v->hold_whole));
    /* a proved possessive loop runs greedy whatever is written */
    const long long lazy = !a->u.rep.greedy && !a->u.rep.possessive && opt > 0;
    const long long step = (opt > 0 && !lazy) + b->hf.empty;
    const long long note = own.each + b->ht.empty;
    const bool untested = !(v->mrl && own.tested);
    const bool late = untested && !whole && !null;

    if (own.scan) {
        c->hf = hold_loop(b->hf, c->frames - b->frames, b->hf.empty, 0);
    } else if (own.cuts) {
        const bool all = null || m <= 1 || v->hold_whole;
        c->hf = hold_loop(b->hf, 0, (all ? m * b->hf.empty : 0) + (opt > 0 || late ? step : 0),
                          all ? 0 : b->hf.empty);
    } else {
        c->hf = hold_loop(b->hf, (whole || null ? m * b->hf.empty + opt * step : 0) + lazy,
                          late ? step : 0, whole ? 0 : step);
    }
    if (own.back && (note > 0 || b->ht.per > 0)) {
        const long long bw = pcrec_minw(a->l);
        long long runs = v->hold_len / (bw > 0 ? bw : 1) + untested;
        if (ends && a->u.rep.rmax < runs) runs = a->u.rep.rmax;
        own.once = pcrec_sat_add(own.once, pcrec_sat_add(
                       pcrec_sat_mul(runs, note, VM_COST_MOST),
                       pcrec_sat_mul(b->ht.per, v->hold_len, VM_COST_MOST),
                       VM_COST_MOST), VM_COST_MOST);
        v->hold_reads_len = true;
    }
    if (own.back && !lazy)
        c->ht = (Hold){ .empty = own.once, .peak = b->ht.peak };
    else
        c->ht = hold_loop(b->ht, own.once + (whole || null ? (m + opt) * note : 0),
                          late ? note : 0, whole ? 0 : note);

    c->fixed  = c->hf.per > 0 || c->ht.per > 0 ? 0 : m * b->fixed;
    c->open   = b->open;
    if (!v->mrl) cost_open(c);    /* no test keeps the follow's bytes from it */
    c->bytes  = m * b->bytes;
    c->recurs = b->recurs;
    c->before = b->before;
}

/* Computes the frame/trail/step Cost of one `A_REP` quantifier -- the cost dispatcher's `A_REP` arm.
 *
 * [M6.4.2] `under_atomic` is threaded, never stored — see vm_cuts(). It is
 * TRUE only for the A_REP that is the direct child of a LIFTING A_ATOMIC. */
static PCREC_OWN_FRAME void vm_cost_rep(Vm *v, const Ast *a, bool under_atomic, Cost *c)
{
    const bool cuts = vm_cuts(a, under_atomic);
    int nc;
    const bool cursor = vm_cursor_applies(v->cx, a, &nc);
    Cost body;

    if (a->u.rep.rmin == 0 && a->u.rep.rmax == 0) return;

    /* [ENG-BREP] The REVERSE-DETERMINISTIC arm is taken BEFORE the body's cost
     * is computed, because on this rung the body is costed with capture writes
     * SUPPRESSED and that changes the number. The ladder order is the emitter's
     * (vm_rep): cursor first, then this, then frames.
     *
     * THE HEADLINE IS `pf = 0`. Frames do not grow with the iteration count —
     * the scan cuts the body's choice points at every iteration boundary and
     * the whole loop owes ONE resume frame — so an artifact whose only growing
     * quantifier is on this rung declares no subject ceiling at all, where the
     * frames rung declared one per iteration.
     *
     * The TRAIL still can grow, and saying so is the honest half (the same
     * honesty the possessive arm below already carries). Suppressed captures
     * cost nothing per iteration, so a body like `((a)|b)` grows nothing; a
     * body containing a nested quantifier that owns slots of its own still
     * writes them once per iteration, and that case is bounded, by what
     * `vm_hold_rep` prices. */
    /* [ENG-BREP counter-K] §3.1's mandatory phase, costed BEFORE the frames
     * arm for the same ladder-order reason the revdet arm below is.
     *
     * FRAMES ARE NOT WHAT THIS RUNG SHRINKS, and the note owes that plainly
     * (§3.5, [R25 E7]). The rung shrinks emitted SIZE; the frame requirement is
     * whatever the body needs, times the iterations that can be live at once.
     * The mandatory phase pushes nothing of its own — a mandatory copy that
     * fails fails the quantifier — but the BODY's choice points are still live
     * across all m iterations, exactly as under replication, because nothing
     * cuts between mandatory copies. So the requirement is per-ITERATION and
     * counted over m, not over the K + residue copies the emitter writes.
     *
     * Counting the EMITTED copies here instead of the ITERATIONS would be a
     * silent cap of precisely the kind the revdet arm below records finding the
     * hard way: the artifact would size for 8 iterations and take 4000. */
    if (!cursor
        && !vm_revdet_fits(a, under_atomic)
        && !pcrec_cx_xhas(v->cx, PCREC_XKEY(COUNTER))
        && vm_counter_fits(v, a)) {
        vm_cost(v, a->l, false, &body);
        const long long K = v->unroll_k;
        const long long mm = a->u.rep.rmin;
        const long long opt = a->u.rep.rmax < 0 ? 0 : a->u.rep.rmax - mm;
        /* The counter's own writes: an init per counted phase, and one a trip,
         * the trips counted whole or one an iteration. */
        const long long trips = (mm >= K ? mm / K : 0)
                              + (opt >= K ? cuts ? opt : opt / K : 0);
        RepOwn own = { .cuts = cuts, .once = (mm >= K) + (opt >= K),
                       .tested = vm_counter_tests_each(v, a->u.rep.rmin) };
        if (v->hold_whole) own.once += trips; else own.each += trips > 0;
        if (a->u.rep.rmax < 0) {
            /* UNBOUNDED: only the mandatory prefix is the counter's, so this
             * is the frames rung's own unbounded arm plus the counter's trail
             * writes. Computing `rmax - rmin` here would be -1 - m, a negative
             * count that made the frame requirement garbage and returned
             * RX_ERR_FRAMES on every subject — found by writing §8.5 cell 3's
             * `{4000,}` member as a check the moment the emitter accepted it. */
            c->unbounded = c->growable = true;
            c->pf = 1 + body.frames + body.pf;
            c->pt = (pcrec_nullable(a->l) ? 1 : 0) + body.trail + body.pt;
            c->frames = mm * body.frames;
            c->trail  = mm * body.trail + (mm >= K ? 1 + mm / K : 0);
            /* K128: a nullable body's last-mandatory-iteration guard write,
             * once per trip when the residue is empty (vm_counter_phase). */
            if (pcrec_nullable(a->l)) {
                c->trail += mm % K ? 1 : mm / K;
                own.once += mm % K ? 1 : mm / K;
                own.each += 1;
            }
            own.cuts = false;    /* the tail is the frames star: cut at its exit */
            vm_hold_rep(v, c, a, &body, own);
            if (cuts) {
                hold_cut(&c->hf);
                c->ht.empty += 1;                          /* the cut mark */
            }
            return;
        }
        const long long nn = a->u.rep.rmax - a->u.rep.rmin;
        /* Frames and trail are the frames rung's OWN numbers, and they must
         * be: the rung changes how much C is WRITTEN, not how many iterations
         * RUN or what they push. This is the frames arm's bounded expression
         * verbatim — mandatory copies contribute the body only, optional
         * copies contribute a loop frame each as well. If these lines ever
         * diverge from the frames arm below, one of them is wrong. */
        if (cuts) {
            /* Possessified, the frame requirement stops depending on the
             * iteration count entirely — the cut at every iteration boundary
             * keeps ONE loop frame live at a time — so this mirrors the frames
             * rung's own possessive arm rather than the bounded one. The TRAIL
             * still depends on the count, because the cut deliberately does not
             * rewind it, and saying so is the honest half. */
            /* THE TWO PHASES' PEAKS ADD; they do not max. The frames rung's
             * own possessive arm takes the max, and copying that here was a
             * SILENT CAP measured by §8.1's differential: `((a)|bc){9,20}d` on
             * twelve 'a's returned RX_ERR_FRAMES where replication matched.
             *
             * The reason is an ordering the max reading assumes away. The cut
             * mark is recorded BEFORE the mandatory copies, and nothing cuts
             * between them, so all `mm * body.frames` mandatory frames are
             * still live when the optional loop pushes its stop frame and
             * enters its body. Only the cut at the END of that first optional
             * iteration discards them. So the peak is during optional
             * iteration 1, with both phases resident at once — and after it,
             * exactly one frame survives, which is what the rung buys.
             *
             * Over-counting here costs capacity; under-counting is a wrong
             * answer on a subject the artifact should have matched. */
            long long peak_mandatory = mm * body.frames;
            long long peak_loop      = 1 + body.frames;
            c->frames = peak_mandatory + peak_loop;
            c->trail  = (mm + nn) * body.trail
                     + 1                                  /* the cut mark */
                     + (mm >= K ? 1 + mm / K : 0)
                     + (nn >= K ? 1 + nn : 0);            /* +1 per iteration */
            c->pf     = body.pf;
            c->pt     = 1 + body.trail + body.pt;
            c->unbounded = body.unbounded;
            c->growable  = true;
            own.once += 1;
            vm_hold_rep(v, c, a, &body, own);
            return;
        }
        c->frames = mm * body.frames + nn * (1 + body.frames);
        c->trail  = (mm + nn) * body.trail
                 /* the counter: an init plus one write per TRIP, per PHASE
                  * that actually runs a loop. A phase below K replicates and
                  * writes the counter not at all. */
                 + (mm >= K ? 1 + mm / K : 0)
                 + (nn >= K ? 1 + nn / K : 0);
        /* Per iteration, as the frames arm, with the counter rounded UP from
         * its true 1/K to 1. These bound the first guess of a ceiling only
         * (`per_byte` of `vm_plan_ceiling`); that it is kept is the work of
         * the held costs, `vm_hold_rep`. */
        c->pf     = 1 + body.frames + body.pf;
        c->pt     = 1 + body.trail + body.pt;
        c->unbounded = body.unbounded;
        c->growable  = true;
        vm_hold_rep(v, c, a, &body, own);
        return;
    }

    if (!cursor
        && vm_revdet_fits(a, under_atomic)) {
        const bool move = vm_rev_canmove(a, cuts);
        const int ng = vm_rev_ncaps(a->l);
        v->nocap++;
        vm_cost(v, a->l, false, &body);
        v->nocap--;
        c->frames = 1 + body.frames + (move ? 1 : 0);
        c->pf     = 0;
        /* THE TRAIL ACCUMULATES ACROSS ITERATIONS AND THE FRAMES DO NOT, and
         * the asymmetry is the cut's doing: the scan discards the body's frames
         * at every boundary and deliberately does NOT rewind its trail (the
         * same rule vm_cut carries, for the same reason — a failure OUTSIDE the
         * loop still has to restore what the loop wrote). So a body that owns
         * any trailed slot of its own pays for it once per ITERATION.
         *
         * Counting one iteration's worth here was this arm's first version and
         * it is a SILENT CAP, which is the one failure mode this analysis
         * exists to prevent. MEASURED: `(?:x((a)|b){2}y){0,3}z`'s body contains
         * a possessified exact-count repeat, whose cut mark is one trailed
         * write per entry, so three outer iterations need three of them — and
         * the artifact stamped a capacity for one and returned RX_ERR_FRAMES on
         * "xabyxabyxaayz", a subject it should answer. Caught by this rung's
         * own .rxt corpus on the run that added the nested-repeat family.
         *
         * Capture writes inside the body are SUPPRESSED on this rung, so the
         * common case has `periter == 0` and nothing accumulates at all — which
         * is why the defect needed a body with a nested quantifier owning a
         * slot to show up. */
        {
            const long long periter = body.trail + body.pt;
            const long long base = 3 + 2 * (long long)ng;
            c->pt = periter;
            if (a->u.rep.rmax >= 0) {
                /* K276: a LAZY loop that can move commits at its minimum with
                 * the whole scan's writes still live, and each further
                 * iteration runs the body AGAIN (vm_revdet_rep's extension). */
                const long long again = move && !a->u.rep.greedy
                                      ? a->u.rep.rmax - a->u.rep.rmin : 0;
                c->trail = base + (a->u.rep.rmax + again) * periter;
                c->unbounded = body.unbounded;
            } else {
                /* No static iteration bound, so no exact requirement exists
                 * when the body writes anything: the stamp bounds it. */
                c->trail = base + periter;
                c->unbounded = body.unbounded || periter > 0;
            }
            c->growable = body.growable || c->unbounded || periter > 0;
            vm_hold_rep(v, c, a, &body, (RepOwn){ .scan = true, .back = move,
                                                  .once = base, .tested = true });
        }
        return;
    }

    vm_cost(v, a->l, false, &body);

    if (cursor) {
        /* cursor rung: ONE live frame ever, one low-water write per entry,
         * plus one write per capture in the body per (re)try — all of which
         * the resume frame's own mark rewinds, so they do not accumulate.
         *
         * [ENG-BREP] Possessified, the frame and the low-water write are both
         * gone (vm_cursor_rep's possessive path emits neither), so the honest
         * requirement is zero frames and the capture writes alone. This is
         * where §7's "those artifacts newly stamp no limit truthfully" comes
         * from: an artifact whose every quantifier is possessified reports a
         * frame requirement of 0, and pcrec_emit_vm's `fits` test then finds
         * nothing to declare a ceiling for. Under-reporting here would be a
         * silent cap, so the branch has to mirror the emitter exactly. */
        cost_charge(c, cuts ? 0 : 1, (cuts ? 0 : 1) + (v->nocap ? 0 : 2 * nc));
        c->fixed = c->bytes = a->u.rep.rmin * body.fixed;
        return;
    }

    /* [ENG-BREP] the possessified frames rung, both bounds in one arm because
     * the whole point is that the two now cost the same: ONE loop frame is
     * live at a time (vm_poss_chain / vm_poss_star cut back to the mark at
     * every copy boundary), so the frame requirement stops depending on the
     * iteration count entirely.
     *
     * The TRAIL still does depend on it, and saying so is the honest half. The
     * cut discards frames and deliberately does not rewind the trail, so a
     * body that writes captures still adds entries per iteration. That is why
     * `growable` is decided on the trail here rather than assumed false: for a
     * capture-free body nothing grows and the artifact stamps "no limit"
     * truthfully (§7's prediction), while a capture-bearing one is bounded
     * by its trail. */
    if (cuts) {
        long long peak_mandatory = (long long)a->u.rep.rmin * body.frames;
        long long peak_loop      = 1 + body.frames;
        c->frames = peak_mandatory > peak_loop ? peak_mandatory : peak_loop;
        c->trail  = 1 + (a->u.rep.rmax < 0 ? (long long)a->u.rep.rmin
                                    : (long long)a->u.rep.rmax) * body.trail;
        c->pf     = body.pf;                    /* frames: NOT per iteration */
        c->pt     = body.trail + body.pt;       /* trail: still per iteration */
        {
            bool grows = body.unbounded || body.growable || c->pt > 0;
            c->unbounded = a->u.rep.rmax < 0 ? grows : body.unbounded;
            c->growable  = a->u.rep.rmax < 0 ? grows : (body.growable || c->pt > 0);
        }
        vm_hold_rep(v, c, a, &body, (RepOwn){ .cuts = true, .once = 1, .tested = true });
        return;
    }

    if (a->u.rep.rmax < 0) {
        /* frames rung, unbounded: one frame per iteration, and an iteration
         * that consumes nothing terminates the loop (§3.3's guard), so every
         * completed iteration but the last consumes at least one byte. */
        c->unbounded = c->growable = true;
        c->pf = 1 + body.frames + body.pf;
        c->pt = (pcrec_nullable(a->l) ? 1 : 0) + body.trail + body.pt;
        c->frames = (long long)a->u.rep.rmin * body.frames;
        c->trail = (long long)a->u.rep.rmin * body.trail;
        /* K128: the last mandatory iteration's guard write (vm_star_lastg). */
        if (a->u.rep.rmin >= 1 && pcrec_nullable(a->l)) c->trail += 1;
        vm_hold_rep(v, c, a, &body,
                    (RepOwn){ .once = a->u.rep.rmin >= 1 && pcrec_nullable(a->l),
                              .each = pcrec_nullable(a->l), .tested = true });
        return;
    }

    /* frames rung, bounded: rmin mandatory copies plus (rmax - rmin) nested
     * optionals, each optional contributing its own live frame (§3.3's RULED
     * replication reading — a bounded quantifier compiles as its copies, with
     * no guard slot and no suppression test at all).
     *
     * `growable` is set here too, and that is the point of the flag. A bounded
     * repeat's requirement IS statically known — but "statically known" and
     * "fits the emitted array" are different claims, and `((a)|b){0,4000}c`
     * satisfies the first and not the second. Stamping subject_ceiling = 0
     * ("no ceiling") for such an artifact says there is no limit when
     * there is one, which is exactly the silent cap D44.1's honest stamp
     * exists to replace. The ceiling is stamped whenever the requirement does
     * not fit, from the held costs; `pf` and `pt` only cap it. */
    c->frames = (long long)a->u.rep.rmin * body.frames
             + (long long)(a->u.rep.rmax - a->u.rep.rmin) * (1 + body.frames);
    c->trail = (long long)a->u.rep.rmax * body.trail;
    c->unbounded = body.unbounded;
    c->growable = true;
    c->pf = 1 + body.frames + body.pf;
    c->pt = body.trail + body.pt;
    vm_hold_rep(v, c, a, &body, (RepOwn){ .tested = true });
}

/* Charges one trail entry for `\K`'s slot-0 write -- the one assertion-family
 * node whose cost here is not free.
 *
 * [M6.2 wave E] Every other assertion arm emits a test and nothing else;
 * `\K` emits `<PREFIX>_SET(0, pos)`, which is a TRAIL ENTRY — one slot save,
 * so the write can be undone exactly when a backtrack passes back over it.
 * Returning the zero Cost here would size `trail_frames` one entry short per
 * `\K` on the deepest path, and the artifact would answer PCREC_ERR_FRAMES on
 * a pattern it can match. Inside a quantifier the multiplication is A_REP's,
 * exactly as it is for A_CAP's two entries.
 *
 * It allocates no SLOT and vm_count_slots says so: slot 0 is group 0's
 * start, which `slot_values` has always reserved and nothing has ever
 * written.
 *
 * `v->nocap` is not consulted, unlike A_CAP below, and the reason is
 * structural rather than an omission: `nocap` is set only inside a
 * reverse-deterministic body's forward scan, and src/opt/revdet.c declines
 * every body containing a `\K`. There is no state of the emitter in which
 * this write is suppressed. */
static void vm_cost_kreset(Cost *c)
{
    cost_charge(c, 0, 1);
}

/* Computes an `A_CAP` capture group's cost as its body's cost plus the
 * capture's own trailed writes -- see the trail charge below, beside the
 * arithmetic it explains. */
static PCREC_OWN_FRAME void vm_cost_cap(Vm *v, const Ast *a, Cost *c)
{
    vm_cost(v, a->l, false, c);
    /* [ENG-BREP] no trail entry while capture writes are suppressed —
     * vm_emit's own A_CAP arm reads the same flag, so the cost and the
     * emitted code cannot disagree about whether the write happens.
     *
     * [M6.5.2] THREE for a MARKED group, two for every other: publish-at-
     * close writes the pending slot at the open and BOTH published slots
     * at the close. `vm_emit`'s A_CAP arm reads the same `vm_marked`
     * predicate, so the number the trail array is sized from and the
     * number of writes the artifact makes are one decision, not two. */
    if (!v->nocap) {
        const int w = vm_marked(v, a->u.cap.no) ? 3 : 2;
        cost_charge(c, 0, w);
    }
}

/* Computes an `A_CAT` concatenation's cost as the SUM of its elements' costs
 * -- every element's frames/trail/steps are simultaneously live or
 * sequentially charged, so the total is additive rather than a max.
 *
 * Spine walked ITERATIVELY (R1 R-2 / D10) — see pcrec_nullable's comment for
 * the segfault that says why. The accumulation order reproduces the
 * recursive definition exactly: A_CAT sums both sides, so summing along the
 * spine is the same number. `cost_add` is the sum. */
static PCREC_OWN_FRAME void vm_cost_cat(Vm *v, const Ast *a, Cost *c)
{
    const Ast **el;
    int n = vm_cat_flatten(v->cx, a, &el);
    for (int j = 0; j < n; ) {
        /* [OPT-LITSCAN] S2a a literal run is ONE compare, the run `vm_cat`
         * emits: no frame, no slot, no trail entry, which is each of its
         * bytes' own `A_CLASS` cost, once. */
        int len = vm_lit_run(v, el, n, j, NULL);
        if (len) {
            cost_add(c, &(const Cost){ .fixed = len, .bytes = len });
            j += len;
            continue;
        }
        Cost one;
        vm_cost(v, el[j], false, &one);
        cost_add(c, &one);
        j++;
    }
}

/* `vm_alt_island`'s charge: an island costs one frame if its trie pushes
 * any, nothing else; -1 when `a` is not an island. ITS OWN FRAME ([DD-10],
 * K146), for `vm_alt_island`'s reason: the trie is dead before
 * `vm_cost_alt` recurses into the branches. */
static PCREC_OWN_FRAME int vm_cost_alt_island(Vm *v, const Ast *a)
{
    VmIsl isl;
    if (!vm_isl_build(v, &isl, a)) return -1;
    return isl.pushes > 0 ? 1 : 0;
}

/* Computes an `A_ALT` alternation's cost as the WORST live branch plus one
 * resume frame per chain level -- at most one branch's frames/trail/steps
 * are live at a time (see `vm_alt`), and a failed branch's own frames are
 * popped before the next branch runs, so this is max-plus-one, not a sum.
 *
 * [ENG-ISL] an alternation whose language is a finite set of literal byte
 * strings takes the ISLAND shape instead, whose frame requirement is a
 * property of the TRIE (`vm_isl_build`, the same analysis `vm_alt` and
 * `vm_count_slots` read — the third reader of one analysis), not of the
 * branch count. IT IS NOT A TIDINESS FIX: `1 + max` is SAFE in the sense
 * that over-charging frames only over-sizes the array, but `pf`/`pt` and
 * `frames` are also what `subject_ceiling` is DIVIDED from, so an
 * over-charge makes an artifact DECLARE a smaller subject than it can
 * actually match. MEASURED as a failing check before it was a comment:
 * `tests/possessify/run_possessify_tests.sh`'s boundary row drives
 * `(x)(?:a|bc)+d`, whose `--harness=no-possessify` build stamps a ceiling of 1024
 * and must start failing within 64 bytes above it. `isl.pushes` is the
 * count of chain entries beyond the first, summed over end nodes, positive
 * exactly where some alternative is a prefix of another; the branches
 * contribute nothing, since they are literal chains by construction.
 *
 * The chain fold below is INNERMOST-FIRST because that is the shape the
 * recursion had: a flat alternation is a LEFT-NESTED chain, so `1 + max`
 * applied at each node accumulates outward. Folding in any other order
 * would silently change the number this function reports, which is what
 * sizes the frame array. `cost_max` is the field-wise max; the `1 +` on
 * `frames` stays visible at this call site rather than folded into the
 * combiner, so this arm reads as ONE-PLUS-MAX against `vm_cost_cat`'s plain
 * SUM. `vm_alt_flatten` is the same branch-array walk `vm_alt`'s own
 * emission does — see its header. */
static PCREC_OWN_FRAME void vm_cost_alt(Vm *v, const Ast *a, Cost *c)
{
    const int isl_frames = vm_cost_alt_island(v, a);
    if (isl_frames >= 0) {
        cost_charge(c, isl_frames, 0);
        c->fixed = c->bytes = pcrec_minw(a);
        return;
    }
    const Ast **br;
    int nbr = vm_alt_flatten(v->cx, a, &br);

    vm_cost(v, br[0], false, c);
    for (int j = 1; j < nbr; j++) {
        Cost one;
        vm_cost(v, br[j], false, &one);
        cost_max(c, &one);
        c->frames += 1;
    }
    if (nbr > 1) c->hf.empty += 1;    /* one at a time: the next branch's */
}

/* Computes an atomic group's cost as its body's cost plus one trailed write
 * for the cut mark -- or, when possessify's LIFT applies, the body's cost
 * alone, charged as an ordinary quantifier by `vm_cost_rep` instead.
 *
 * [M6.4.2] R31 C10, and "no new give-up code; the caps are unchanged" was
 * WRONG. The atomic group's mark is written with `vm_set`, which is the
 * TRAILED writer — that is what makes NESTING and RE-ENTRY work (an outer
 * backtrack restores the mark and the entry label re-sets it) — so an
 * A_ATOMIC inside a quantifier costs ONE TRAIL ENTRY PER ENTRY TO THE GROUP.
 * Inside a repeat the multiplication is A_REP's, exactly as it is for
 * A_CAP's two entries.
 *
 * AN UNCHARGED TRAILED WRITE IS THE DEFECT `tests/mech/sabotages/
 * S87_kreset_trail_uncharged.sh` already guards one construct over: the
 * artifact sizes `trail_frames` one entry short per group on the deepest
 * path and answers PCREC_ERR_FRAMES on a subject it can match. Sabotage row
 * S95 is this module's own, and it needs its OWN row because the answers do
 * not change — only the stamped `subject_ceiling` moves.
 *
 * A LIFTED group charges NOTHING here: its cut mark is the RUNG's, already
 * counted by `vm_cost_rep`'s possessive arms, and charging again would
 * double-count. FRAMES are the body's either way — the group pushes none of
 * its own, and the body's are live until the cut.
 *
 * One STRUCTURAL consequence worth knowing, reported rather than fixed:
 * because the cut discards frames and NOT trail entries, a capture-bearing
 * atomic body under a quantifier (`(?>(a))*`) makes the TRAIL the binding
 * cap where FRAMES normally binds first. That is a shift in which cap
 * fires, not a new failure mode, and rx_info's stamped `subject_ceiling`
 * reports it honestly either way. */
static PCREC_OWN_FRAME void vm_cost_atomic(Vm *v, const Ast *a, Cost *c)
{
    const bool lifts = vm_lifts(a);
    vm_cost(v, a->l, lifts, c);
    cost_open(c);
    if (lifts) return;
    cost_charge(c, 0, 1);
    hold_cut(&c->hf);
}

/* Computes a lookaround's cost as its body's cost plus one resume frame and
 * two trail entries -- design §3.2/§3.3's shape, charged as the UNION of
 * what any polarity or atomicity needs rather than read off which one this
 * node is.
 *
 * [M6.6.2] the three numbers are three separate claims:
 *
 *   frames += 1   the NEGATIVE form pushes a resume frame BEFORE the body
 *                 (§3.3, and sabotage row S-LA4 moves the push after it),
 *                 so a lookaround's own frame is not zero the way an atomic
 *                 group's is. Charged for BOTH polarities rather than read
 *                 off `.neg`: see below.
 *   trail  += 2   one for the cut's mark, exactly as A_ATOMIC charges
 *                 (`RX_CUT` on the atomic spellings), and one for the cursor
 *                 SAVE — `slot_values[POS] = scan_position`, the write §3.2
 *                 restores from and sabotage row S-LA2 drops. A trailed
 *                 write that is not charged sizes `trail_frames` short on
 *                 the deepest path and answers PCREC_ERR_FRAMES on a
 *                 subject the artifact can match; S87 is the standing guard
 *                 for that failure on another construct.
 *
 * IT DOES NOT READ `.neg` OR `.atomic`, ON PURPOSE, and that is the decision
 * rather than an oversight. This analysis is documented as "conservative in
 * the safe direction throughout: over-estimating cost lowers the stamped
 * ceiling, which under-promises rather than over-promises". Charging the
 * union of what any spelling needs is therefore free in the safe direction,
 * and it keeps design §3.1(a)'s one-reader property intact — the three
 * flags stay read at `vm_look` alone, so there is no second reader to drift
 * and no D62 control 3 obligation lands on this file.
 *
 * RE-CHECKED AT WAVE B+C AGAINST `vm_look` AS LANDED, and both constants
 * stand as the safe-direction UNION they were written to be:
 *
 *   frames +1  EXACT for the negative form (its one `L_neg_ok` push) and an
 *              OVER-charge of one for the positive and non-atomic forms,
 *              which push nothing of their own.
 *   trail  +2  EXACT for the positive ATOMIC form (both slot writes are
 *              `vm_set`, i.e. trailed) and an over-charge of one for the
 *              negative form (mark only) and for the non-atomic one (cursor
 *              only). `RX_CUT` adds no trail entry.
 *
 * An over-charge costs a lower stamped `subject_ceiling` and nothing else;
 * an under-charge is the K27-class failure named above.
 *
 * [WAVE D] `+ nbranch` IS THE LOOKBEHIND's OWN FRAMES, and it is read off
 * the WIDTH TABLE's companion count rather than off `.look.behind` — so
 * this analysis still reads NONE of design §3.1(a)'s three flags and
 * `vm_look` remains their single reader. `nbranch` is 0 for a LOOKAHEAD (the
 * parse hook writes the two width fields together and NULL/0 is the
 * lookahead's ANSWER, not a placeholder), so a lookahead's charge is
 * unchanged to the line. For a lookbehind the exact figure is `m - 1` — one
 * retry frame per NON-final branch, all of which the cut discards on
 * success (§3.7) — so `+ m` deliberately over-charges by one, in the
 * direction this whole analysis is documented to err in.
 *
 * [VLOOKBEHIND] A VARYING BRANCH (vlookbehind.md §5.5). Its candidate loop
 * keeps at most one frame of its own live (each candidate's is popped
 * before the next is pushed), and its last branch pushes too, so `1 + m`
 * stays a safe bound. Its trail is ONE entry per varying branch per
 * evaluation, the nearest-start slot `LO_i` written once before the first
 * push (every candidate's frame marks above it, so the body's writes never
 * accumulate across candidates; an exhausted branch's entry stays live
 * while the next runs), hence `2 + (varying branches)`, whatever `hi - lo`
 * is. Witness W12: a per-candidate write, or the term one short per branch,
 * gives PCREC_ERR_FRAMES where libpcre2 answers. */
static PCREC_OWN_FRAME void vm_cost_look(Vm *v, const Ast *a, Cost *c)
{
    vm_cost(v, a->l, false, c);
    /* THE BODY READS BYTES THE LOOKAROUND DOES NOT CONSUME, so all it can hold
     * on a subject of `hold_len` bytes is constant here, and a loop around it
     * pays that again at every iteration. The cut drops its frames, never its
     * trail. A call back into the cycle from here re-reads bytes, and nothing
     * bounds how often. */
    if (c->hf.per > 0 || c->ht.per > 0) v->hold_reads_len = true;
    Hold *const h[] = { &c->hf, &c->ht };
    const long long most[] = { c->frames, c->trail };
    for (int i = 0; i < 2; i++) {
        long long all = h[i]->empty + h[i]->peak
                      + pcrec_sat_mul(h[i]->per, v->hold_len, VM_COST_MOST);
        if (!c->unbounded && most[i] < all) all = most[i];
        *h[i] = (Hold){ .empty = c->recurs ? VM_COST_MOST : all };
    }
    cost_charge(c, 1 + a->u.look.nbranch, 2 + vm_lb_nvaries(a));
    if (vm_look_needs_mark(a)) hold_cut(&c->hf);
    c->fixed = c->bytes = 0;
    c->open  = false;
}

/* Computes an `A_CALL` subroutine call's cost as the callee region's own
 * cost plus this call's save/restore trail and, for a linked call, its own
 * resume frame.
 *
 * [DD-14 wave B+C] THREE CHARGES, and design §5.7's own headline is that
 * only the second is new machinery: "nothing new is needed to COUNT a
 * call's work", because the callee is emitted by `vm_emit` and every push,
 * pop and cut inside it goes through the same primitives the fail label's
 * single decrement already sees.
 *
 *   1. THE CALLEE REGION'S OWN COST, read from the per-region memo
 *      `pcrec_emit_vm` computed before this walk. It cannot be computed
 *      here: `vm_cost(v, a->u.call.body, false)` recurses for ever on a
 *      recursive callee, which is design §4.4's hang in the one function
 *      that has a `Ctx` to fail through and therefore the one place where
 *      failing loudly would have been available and still wrong.
 *   2. THE SAVE/RESTORE — `2 * |W|` trail entries per call site, a
 *      compile-time constant (§5.3 property 4). An artifact that
 *      under-sizes `trail_frames` returns PCREC_ERR_FRAMES on a pattern it
 *      can MATCH, which is S87/S95's exact failure mode, and S-SR7 is the
 *      two-site row that pins it against the emission.
 *   3. THE CALL FRAME ITSELF, one resume frame per activation. It is not
 *      popped by the return (§5.1 — the callee's choice points must survive
 *      it, §3.2 MEASURED), so it is LIVE for the whole activation and
 *      belongs in the simultaneous count. [DD-14 wave G] A SPLICE COSTS NO
 *      FRAME, which is the point: §5.1's frame is the CALL RECORD — the
 *      return label and the activation chain — and a spliced site has
 *      neither, so this charge is skipped for `CALL_SPLICE`. The trail
 *      charge stays either way: the park and the restore are `2 * |W|`
 *      trailed writes on either linkage.
 *
 * A CYCLIC TARGET IS `unbounded` AND `growable`, which is P12's
 * honest-ceiling machinery reused rather than rebuilt: the depth of a
 * recursion is data-dependent by nature, so the artifact stamps a
 * `subject_ceiling` and says what it enforces instead of pretending the
 * limit is not there. `RX_CHARGE_WORK` is NOT used (§5.7): a call discards
 * nothing, and the work counter's customers are cuts and back-steps.
 *
 * [DD-13b.W1.3] THE DELIVERY'S OWN TRAIL, CHARGED PER SITE. A delivering
 * site emits two trailed writes per exported group (the span's two halves)
 * at its return, before the restore — so the charge is `2 * deliver->n`, and
 * it is per SITE for the same reason the destination slots are: two
 * delivering calls of one definition are two scopes with two slot sets.
 * `deliver` is NULL on every plain call, so this line adds nothing to any
 * pattern that does not deliver, which is what keeps every existing
 * artifact's trail arithmetic where it was.
 *
 * THE UN-RUN CASE IS THE SOUND ONE. Before `pcrec_emit_vm` fills the memo
 * there is no `cg` at all, and this arm would then charge only the frame
 * and the (zero) saves — but the arm is unreachable in that state, because
 * a tree with an `A_CALL` has a graph by construction (compile.c runs the
 * pass before emission). The guard is written anyway, in the OVER-charging
 * direction, because a cost analysis that reads an absent table should
 * refuse to under-promise rather than trust its caller. Before [DD-14] wave
 * B+C landed this arm was a loud `pcrec_ctx_fail` refusal instead of a
 * number; see `docs/design/subroutines_design.md` §4.4a/§5.7 for that
 * history. */
static PCREC_OWN_FRAME void vm_cost_call(Vm *v, const Ast *a, Cost *c)
{
    int idx = v->cg ? pcrec_callgraph_index(v->cg, a->u.call.target) : -1;
    if (idx < 0 || !v->rgn_cost) {
        c->frames += 1;
        c->hf.empty = c->ht.empty = VM_COST_MOST;
        c->unbounded = c->growable = true;
        return;
    }
    *c = v->rgn_cost[idx];
    cost_charge(c, a->u.call.link != CALL_SPLICE,
                2LL * a->u.call.nsave + 2LL * pcrec_call_deliver(a).n);
    if (a->u.call.link != CALL_SPLICE) cost_open(c);
    if (pcrec_callgraph_cyclic(v->cg, idx))
        c->unbounded = c->growable = true;
}

/* The resume-frame/trail/slot COST of emitting `a` — the analysis
 * `vm_count_slots`/`vm_render_listing`'s sizing arms and the caller-frame
 * buffer surface all read, emitting no text itself. `under_atomic` narrows
 * the frame charge for a body a cut will discard on failure. Every arm's
 * cost must match what the corresponding emitting function (`vm_emit` and
 * its rung helpers) actually writes — a leaf that emits a trail entry
 * (`\K`) and is priced as free here undersizes `<PREFIX>_TRAIL_FRAMES` and
 * the artifact answers a give-up on a pattern it can match.
 *
 * A DISPATCHER, one static function per arm with a body or a correctness
 * argument of its own ([TOUR-2] step 2) — `vm_cost_<kind>` is placed beside
 * this function rather than beside its `vm_<kind>` emitter counterpart,
 * following `vm_cost_rep`'s own precedent above: the emitters live in their
 * own feature-wave banner sections thousands of lines downstream (`vm_cap`,
 * `vm_atomic`, `vm_look`, `vm_call`/`vm_splice`), so true adjacency is not
 * available without scattering this pre-pass across the file. The free-node
 * kinds (classes, anchors, word boundaries, `\G`, backreference) stay ONE
 * shared zero-cost group rather than one function apiece — a function
 * returning zero for six kinds is ceremony.
 * An arm is handed `*c` at zero. */
/* [CHECKERS] U7b no `&` may reach this engine: the engine row `span`
 * (src/opt/select_engine.c) admits only the DFA. Loud, never a program. */
static void __attribute__((noreturn)) vm_no_bool(const Vm *v, const Ast *a)
{
    pcrec_ctx_fail(v->cx, a->u.span->at,
                   "internal error: an '&' reached the VM emitter");
}

static void vm_cost_node(Vm *v, const Ast *a, bool under_atomic, Cost *c)
{
    *c = (Cost){ 0 };
    switch (a->k) {
    /* [M6.2 wave B] one emitted test, no frame, no slot, no trail entry --
     * the same cost every other assertion arm has. [M6.2 wave D] `\G` is
     * one more comparison against a parameter, so the same nothing.
     *
     * [M6.5.2] backreference is the other zero arm here, and it is worth
     * saying why the construct that LOOKS expensive is the one that costs
     * nothing: it writes no slot, pushes no frame and creates no choice
     * point, since for a given state there is exactly one length it can
     * consume, so `vm_alt` is not involved and neither capacity moves. What
     * this module costs in capacity is entirely `A_CAP`'s — one extra
     * trailed write per MARKED group per traverse, `vm_cost_cap` above —
     * which is the opposite of where a first reading puts it. The compare's
     * byte-by-byte work is charged against the WORK budget at the emission
     * site instead (§3.8), because that is per-SUBJECT work the fail label
     * never sees, which is exactly what that budget meters and not what
     * this analysis sizes. */
    case A_CLASS: c->fixed = c->bytes = 1; return;
    case A_EMPTY: case A_EOL:
    /* [VAR] ZERO analysis cost, `A_BREF`'s cell for `A_BREF`'s reason: the
     * compare's byte-by-byte work is charged against the WORK budget at the
     * emission site, which is per-SUBJECT work this analysis does not size. */
    case A_VAR:
    case A_CALLOUT:
    case A_CTX: case A_GSTART: case A_BREF: return;
    case A_KRESET: vm_cost_kreset(c); return;
    /* [CLS-TREE] S3: its byte child's cost — the alternation's choice points
     * are real frames, and a leaf-style zero here would under-size the
     * artifact (D-4: the wrapper costs nothing of its own, and `vm_emit`
     * charges nothing of its own for it). */
    /* [CLS-TREE] S4: a kit-tested class is ONE test and costs what
     * `A_CLASS` costs — nothing — by the same `vm_wcls_bytes` answer
     * `vm_emit_node` reads. */
    case A_WCLASS:
        if (vm_wcls_bytes(v->cx, a)) vm_cost(v, a->l, under_atomic, c);
        else c->fixed = c->bytes = 1;
        return;
    case A_CAP:    vm_cost_cap(v, a, c); return;
    case A_CAT:    vm_cost_cat(v, a, c); return;
    case A_ALT:    vm_cost_alt(v, a, c); return;
    case A_REP:    vm_cost_rep(v, a, under_atomic, c); return;
    case A_ATOMIC: vm_cost_atomic(v, a, c); return;
    case A_LOOK:   vm_cost_look(v, a, c); return;
    case A_CALL:   vm_cost_call(v, a, c); return;
    case A_BOOL:   vm_no_bool(v, a);
    }
}

/* The cost of emitting `a`, each number held at `VM_COST_MOST`: the one entry
 * every arm above recurses through, so no arm multiplies an unclamped number. */
static void vm_cost(Vm *v, const Ast *a, bool under_atomic, Cost *c)
{
    vm_cost_node(v, a, under_atomic, c);
    cost_clamp(c);
}

/* ---- slot counting (must mirror the emitter's own rung decisions) --------*/

static void vm_count_slots(Vm *v, const Ast *a, long long repl,
                           bool under_atomic);

/* Counts the slot and resume-point demand of one lookaround (`A_LOOK`) node -- the slot-counting dispatcher's `A_LOOK` arm.
 *
 * [M6.6.2 wave B+C] THE LOOKAROUND'S OWN SLOTS, AND ITS OWN RESUME POINT,
 * counted here — the arm wave A2 landed deliberately incomplete and this
 * wave completes, in the same edit as `vm_look`.
 *
 * The three lines below mirror `vm_look` site for site and read the SAME
 * two predicates it does, which is the whole reason those predicates
 * exist: an under-count is `vm_slot_lookmark(v, v->nlookmark++)` past
 * `RX_NSLOTS`, an out-of-bounds write in EMITTED code (K27's class), and
 * a missed `npush` lets an artifact past the resume-point cap.
 *
 * `false` is passed for `under_atomic`: a lookaround's cut, when it has
 * one, is the ASSERTION's and not a lift of a quantifier beneath it — the
 * same reading `vm_atomic`'s unlifted branch takes. Descending is
 * required either way, because the body's own groups, marks and resume
 * points are emitted through `vm_emit`.
 *
 * [REVW.2 step 13] Extracted verbatim from `vm_count_slots`'s A_LOOK arm,
 * on `vm_cost`/`vm_cost_rep`'s own precedent: the dispatcher names what it
 * dispatches and each fat arm is a function. */
static void vm_count_slots_look(Vm *v, const Ast *a, long long repl)
{
    if (vm_look_needs_mark(a)) v->nlookmark++;
    if (vm_look_needs_pos(a))  v->nlookpos++;
    /* The negative form's ONE extra frame: the "body failed" continuation
     * pushed BEFORE the body (§3.3). The positive and non-atomic forms
     * push nothing of their own. */
    if (a->u.look.neg) v->npush++;
    /* [WAVE D] AND A LOOKBEHIND's PER-BRANCH RETRY FRAMES, one per
     * NON-final branch (§3.4): `vm_look_behind` pushes `&&L_b(i+1)` for
     * every branch but the last, so the count is `nbranch - 1`. EXACT
     * here rather than the safe-direction union `vm_cost` takes, because
     * this walk's under-count is the one that lets an artifact past the
     * resume-point cap. `nbranch` is 0 for a lookahead, so the guard is
     * what keeps `-1` from being charged to one. */
    /* [VLOOKBEHIND] A VARYING branch pushes its candidate frame whether or
     * not it is last, and owns one `low` slot (its nearest start); the
     * one-length rows keep the count above (vlookbehind.md §5.1b). */
    for (int i = 0; a->u.look.behind && a->u.look.widths && i < a->u.look.nbranch; i++)
        if (vm_lb_varies(a, i)) {
            v->nlblow++;
            if (i + 1 == a->u.look.nbranch) v->npush++;
        }
    if (a->u.look.nbranch > 1) v->npush += a->u.look.nbranch - 1;
    const long long body0 = v->prog_nodes, isl0 = v->prog_isl, chain0 = v->prog_chain;
    vm_count_slots(v, a->l, repl, false);
    /* a lookbehind's branches are emitted one by one: the alternation is no
     * node, and where it counted as an island each branch is at least one */
    if (a->u.look.behind && a->u.look.nbranch > 1) {
        if (v->prog_isl == isl0) v->prog_nodes--;
        else v->prog_nodes = body0 + a->u.look.nbranch;
        v->prog_isl = isl0;
        v->prog_chain = chain0;
    }
}

/* The value of a counter after `copies` equal steps, given that one step took
 * it from `was` to `now`; it stops at `most`. */
static long long vm_copied(long long was, long long now, int copies,
                           long long most)
{
    const long long one = now - was;
    if (one <= 0) return now;
    if (copies > (most - was) / one) return was > most ? was : most;
    return was + one * copies;
}

/* Where every slot counter stops: far past the node limit, and small enough
 * that the families' sum, `RX_NSLOTS`, is an `int`. `vm_node_floor` and
 * `vm_plan` refuse a program that reached it. */
#define VM_SLOTS_MOST (INT_MAX / 16)

/* Counts `copies` emitted copies of the repeated body `b` by walking it ONCE:
 * the emitter writes every copy from the same tree, so each copy adds what the
 * first one added. Walking every copy instead costs the product of the nested
 * counts, in time and in the island analysis' memory (K196).
 *
 * The maxima (`maxcopies`, `nrevcaps`) are the same for one copy and for many.
 * A new counter `vm_count_slots` adds to gets a row here; `vm_plan` holds every
 * slot family's total to what the emitter then assigned. */
static void vm_count_copies(Vm *v, const Ast *b, long long repl, int copies)
{
    if (copies < 1) return;
    int *const fam[] = { &v->nguard, &v->nlow, &v->nlblow, &v->nmark, &v->nrev,
                         &v->nctr, &v->nlookmark, &v->nlookpos, &v->nsplice,
                         &v->nspliced };
    long long *const sum[] = { &v->npush, &v->isl_est_sum, &v->isl_chain_sum,
                               &v->prog_nodes, &v->prog_isl, &v->prog_chain };
    enum { NFAM = sizeof fam / sizeof *fam, NSUM = sizeof sum / sizeof *sum };
    int fam0[NFAM];
    long long sum0[NSUM];
    for (int i = 0; i < NFAM; i++) fam0[i] = *fam[i];
    for (int i = 0; i < NSUM; i++) sum0[i] = *sum[i];
    vm_count_slots(v, b, repl, false);
    for (int i = 0; i < NFAM; i++)
        *fam[i] = (int)vm_copied(fam0[i], *fam[i], copies, VM_SLOTS_MOST);
    for (int i = 0; i < NSUM; i++)
        *sum[i] = vm_copied(sum0[i], *sum[i], copies, LLONG_MAX / 2);
}

/* The nodes `vm_rev_emit` charges for the reversed body `a`: one per node it
 * visits, a concatenation's and an alternation's inner spine nodes aside. */
static long long vm_rev_nodes(const Ast *a)
{
    long long n = 1;
    if (a->k == A_CAT || a->k == A_ALT) {
        const AKind k = a->k;
        for (; a->k == k; a = a->l) n = pcrec_vm_fadd(n, vm_rev_nodes(a->r));
        return pcrec_vm_fadd(n, vm_rev_nodes(a));
    }
    if (a->k == A_CAP) return pcrec_vm_fadd(n, vm_rev_nodes(a->l));
    if (a->k == A_REP && a->u.rep.rmin > 0)
        return pcrec_vm_fadd(n, pcrec_vm_fmul(vm_rev_nodes(a->l), a->u.rep.rmin));
    return n;
}

/* Counts the slot demand of one `A_REP` quantifier node -- which rung it will take and what that rung allocates -- the slot-counting dispatcher's `A_REP` arm.
 *
 * [ENG-BREP] The A_REP arm of `vm_count_slots`: which RUNG this quantifier
 * will take, and what that rung allocates. Extracted verbatim from the
 * dispatcher ([REVW.2] step 13) on `vm_cost_rep`'s precedent — and it is the
 * SAME rung decision read a second time, which is the standing hazard
 * `vm_count_slots`'s own header states.
 *
 * The four rungs are tried in the emitter's order (cursor, revdet, counter,
 * frames) and each one RETURNS, so the replication arithmetic at the bottom
 * is reached by the frames rung alone — which is what the rungs above it are
 * for. `repl` is the nesting product [K22] bounds; the three scratch locals
 * are `vm_cursor_fits`'s out-parameters and have no other reader. */
static void vm_count_slots_rep(Vm *v, const Ast *a, long long repl,
                               bool under_atomic)
{
    const bool cuts = vm_cuts(a, under_atomic);
    if (a->u.rep.rmin == 0 && a->u.rep.rmax == 0) return;
    int nc;
    const bool cursor = vm_cursor_applies(v->cx, a, &nc);
    if (cursor) {
        /* [ENG-BREP] the possessive span loop allocates NEITHER — no
         * low-water slot and no resume point. Mirrors vm_cursor_rep's own
         * branch; the two are the same condition read twice, which is the
         * standing hazard this function's header comment is about. */
        if (!cuts) {
            v->nlow++;
            v->npush++;              /* vm_cursor_rep: exactly one */
        }
        return;
    }
    /* [ENG-BREP] the REVERSE-DETERMINISTIC rung. Three slots, one loop, and
     * NO REPLICATION — which is the whole point, and is also why this arm
     * returns before the `maxcopies` line below ever sees the quantifier:
     * `((a)|b){0,4000}c` demands one body copy here where the frames rung
     * demanded four thousand.
     *
     * The push arithmetic, site for site with vm_revdet_rep:
     *   1  the scan's exit frame (this iteration cannot run -> leave)
     *   1  the retreat/extension frame, only when the loop can move
     * and NOTHING for the backward walk, which is emitted as a
     * DETERMINISTIC matcher with no choice point at all — reverse
     * one-unambiguity is exactly the licence to dispatch on the next byte
     * instead of pushing a frame per branch.
     *
     * The forward body is walked ONCE, or twice for a lazy loop that can
     * move, because that shape emits a second forward copy for its
     * extension step. The REVERSED body allocates no slots and pushes
     * nothing, so it is not walked here at all. */
    if (vm_revdet_fits(a, under_atomic)) {
        const int ng = vm_rev_ncaps(a->l);
        bool move = vm_rev_canmove(a, cuts);
        if (ng > v->nrevcaps) v->nrevcaps = ng;
        if (ng > 0 || (move && a->u.rep.greedy))    /* the backward walk */
            v->prog_nodes += vm_rev_nodes(a->u.rep.revbody);
        v->nrev++;
        v->npush += 1 + (move ? 1 : 0);
        vm_count_copies(v, a->l, repl, move && !a->u.rep.greedy ? 2 : 1);
        return;
    }
    /* [ENG-BREP counter-K] the COUNTER rung, and like the revdet arm above
     * it returns BEFORE the `copies` replication line — which is the whole
     * point of the rung. The body is emitted K + (m mod K) times, not m
     * times, so `((a)|ab){4000}` charges 8 copies against
     * PCREC_MAX_VM_REPEAT_COPIES where the frames rung charged four
     * thousand and was refused.
     *
     * NO PUSHES: §3.1's mandatory phase has no choice point at the loop
     * level (a mandatory copy that fails fails the quantifier), so the only
     * frames are the body's own, counted by the walk below. ONE slot, the
     * trailed counter.
     *
     * `repl` is passed through UNCHANGED rather than multiplied by the copy
     * count: K22's product guard bounds the replication a nesting path
     * performs, and this rung does not replicate per iteration — it emits a
     * fixed K + residue whatever `m` is. Multiplying here would re-import
     * exactly the explosion the rung removes. */
    if (!pcrec_cx_xhas(v->cx, PCREC_XKEY(COUNTER)) && vm_counter_fits(v, a)) {
        const int K = v->unroll_k;
        const int nopt = a->u.rep.rmax - a->u.rep.rmin;
        int copies = vm_counter_copies(v, a, cuts);
        v->nctr++;
        if (cuts) v->nmark++;   /* the cut mark, as the frames rung */
        /* Emitted PUSH sites: the mandatory phase has none, and the
         * optional phase has one per emitted optional copy — K inside the
         * trip plus the residue's, which is what vm_opt_chain emits for
         * the tail. The POSSESSIVE optional phase emits exactly ONE, at
         * its single re-entered body. Emitted SITES, not live frames:
         * vm_cost_rep counts the runtime requirement, which is still one
         * per ITERATION for the non-possessive shapes and ONE for the
         * whole loop possessified. */
        /* [CC-CLANG fix, 2026-09-01] UNBOUNDED (`rmax < 0`) FIRST: there
         * `nopt` is NEGATIVE (rmax - rmin = -1 - rmin), and feeding it to
         * either arm below SUBTRACTS from npush — measured cancelling the
         * replicated body's real pushes to zero on `(?:ab|b){8,}+c`,
         * which then omitted the fail label's pop-and-resume dispatch
         * from an artifact with ten live RX_PUSH sites (a miscompile:
         * nomatch on every subject needing the second alternative). The
         * unbounded tail is the frames star, one push site, possessive
         * or not — the frames-rung arm below says the same for its own
         * rmax < 0 case. */
        v->npush += a->u.rep.rmax < 0 ? 1
                  : cuts ? (nopt >= K ? 1 : nopt)
                         : (nopt >= K ? K + nopt % K : nopt);
        if (copies > v->maxcopies) v->maxcopies = copies;
        if (!v->unroll_helps) v->unroll_helps = vm_unroll_would_help(v, a, cuts, copies);
        vm_count_copies(v, a->l, repl, copies);
        /* The unbounded tail is vm_star's, and a nullable body's star owns a
         * guard here exactly as on the frames rung. Uncounted, that guard
         * shared its slot with the counter (K128 found it: the last
         * mandatory iteration's guard write landed on the live counter). */
        if (a->u.rep.rmax < 0 && pcrec_nullable(a->l)) v->nguard++;
        return;
    }
    /* frames rung: the star's own push, or one per optional copy. The
     * possessive shapes push at the SAME sites (vm_poss_star once,
     * vm_poss_chain once per optional copy) — what changes is how many are
     * live at a time, not how many are emitted — so this arithmetic is
     * unchanged. The cut mark is the one new slot. */
    v->npush += a->u.rep.rmax < 0 ? 1 : (a->u.rep.rmax - a->u.rep.rmin);
    if (cuts) v->nmark++;
    /* Frames rung: the body's code is REPLICATED once per mandatory copy
     * and once per optional copy, and each copy's own loops need their own
     * slots — so the count must replicate exactly as the emitter does or
     * two live loops would share one slot. */
    {
        int copies = a->u.rep.rmax < 0 ? a->u.rep.rmin + 1 : a->u.rep.rmax;
        if (copies < 1) copies = 1;
        /* THE REPLICATION FACTOR, recorded before any of it is emitted.
         * Only the frames rung reaches here: a body the cursor rung
         * accepts is single-path and compiles to a span loop whatever the
         * count, so `a{0,65535}` never contributes. */
        if (copies > v->maxcopies) v->maxcopies = copies;
        if (!v->unroll_helps) v->unroll_helps = vm_unroll_would_help(v, a, cuts, copies);
        /* [K22] and the factor's PRODUCT down the nesting path.
         * `v->maxcopies` above is a MAX and structurally cannot see this:
         * nesting multiplies factors that are individually far under
         * PCREC_MAX_VM_REPEAT_COPIES. A product past the limit is RECORDED and
         * the walk goes on, since it visits a body once whatever its copies
         * (K196) and `vm_plan` refuses with the declared capacity known, which
         * the unroll ladder needs (K207). Overflow is not reachable: past the
         * limit the running product stays at limit + 1, so it never carries
         * more than that times PCREC_MAX_REPEAT. */
        {
            long long total = repl * copies;
            if (total > PCREC_MAX_VM_REPLICATION_PRODUCT) {
                if (!v->repl_over) v->repl_over = total;
                total = PCREC_MAX_VM_REPLICATION_PRODUCT + 1LL;
            }
            vm_count_copies(v, a->l, total, copies);
        }
        if (a->u.rep.rmax < 0 && pcrec_nullable(a->l)) v->nguard++;
    }
}

/* Counts slot_values slots AND emitted resume points, in one walk that mirrors the
 * emitter's own rung decisions and its replication. Both counts have to be
 * exact for the same reason: a slot count that under-counts makes two live
 * loops share one slot, and a resume-point count that under-counts lets an
 * artifact past the cap that the cap exists to stop. The push arithmetic
 * matches the emitter site for site — vm_alt pushes nbr-1 for an nbr-branch
 * alternation (which is one per A_ALT node, since a flat alternation is
 * left-nested), vm_cursor_rep pushes 1, the unbounded star pushes 1, and
 * vm_opt_chain pushes one per optional copy. Verified against the emitted
 * `&&label` count over the corpus.
 *
 * [K22] `repl` is the PRODUCT of the replication factors of every frames-rung
 * bounded repeat this call is nested inside — 1 at the root. It exists because
 * this walk is the one place in the compiler that pays the copy tree's full
 * cost before anything bounds it: `PCREC_MAX_VM_REPEAT_COPIES` bounds one
 * quantifier's own factor (a `{0,2}` tower never comes near it) and
 * `PCREC_MAX_VM_NODES` is charged during EMISSION, which this pre-pass runs
 * before. So a depth-40 `{0,2}` tower walked 2^40 nodes here and hung the
 * compiler with no diagnostic. Since K196 the walk itself is linear, and the
 * product is what names the cause in the diagnostic; see limits.h for why it
 * shares the node limit's value and why that makes the check unable to refuse
 * anything that compiles today. */
/* Counts, over the whole AST, how many of each slot family the emitted program will need.
 *
 * [M6.4.2] `under_atomic` threaded exactly as in vm_cost — see vm_cuts(). A
 * lift this pre-pass cannot see runs `vm_slot_mark(v, v->nmark++)` past
 * `RX_NSLOTS`: an out-of-bounds write in EMITTED code, K27's class. */
static void vm_count_slots(Vm *v, const Ast *a, long long repl,
                           bool under_atomic)
{
    v->prog_nodes++;            /* `vm_emit`'s own charge */
    switch (a->k) {
    case A_CLASS: case A_EMPTY: case A_EOL:
    /* [M6.2 wave E] `\K` allocates NO slot, and that is the mechanism rather
     * than an accident. Its write goes to slot 0 — group 0's start — which
     * `nstate`'s `2 * ncaps` term has reserved since [M4.5b] and which
     * nothing has ever written (`vm_set` for group k uses `2*k`, and k >= 1;
     * every other family bases at `2 * (ngroups + 1)`). Choosing the slot
     * that already MEANS "the reported start" is what makes the trail, the
     * per-search UNSET initialisation and the exact-restore undo apply to
     * `\K` with no new machinery at all. See vm_emit's A_KRESET arm. */
    /* [M6.5.2] allocates NO slot and pushes NO resume point. The PENDING
     * slots publish-at-close needs are not counted here at all: the marked set
     * is a whole-tree property known before this walk starts, so
     * `pcrec_emit_vm` sizes that block from `Vm.npend_total` directly. A
     * counter incremented during the walk would allocate one slot per emitted
     * INSTANCE of a group rather than one per group, which for a fixed-count
     * repeat around a marked group is the "slot two live loops share" failure
     * this file's own warning names. */
    case A_BREF:
    /* [VAR] allocates no slot: its span is EXTERNAL — resolved into the
     * entry wrapper's own stack table before the match loop begins — which
     * is this feature's whole distinction from a backreference. */
    case A_VAR:
    case A_CALLOUT:
    case A_CTX: case A_GSTART: case A_KRESET:
        return;
    case A_CAP: vm_count_slots(v, a->l, repl, false); return;
    /* [CLS-TREE] S3: its byte child, site for site with `vm_emit`'s arm, and
     * with `under_atomic` passed THROUGH — the wrapper is not a bracket. */
    /* [CLS-TREE] S4: a kit-tested class allocates nothing (`vm_emit_node`'s
     * own `vm_wcls_bytes` answer). */
    case A_WCLASS:
        if (!vm_wcls_bytes(v->cx, a)) return;
        v->prog_nodes--;        /* `vm_emit_node`, which charges nothing */
        vm_count_slots(v, a->l, repl, under_atomic);
        return;
    case A_LOOK: vm_count_slots_look(v, a, repl); return;
    /* [DD-14] A LOUD REFUSAL, and design §4.4c is emphatic that this site is
     * the one whose FIRST answer was wrong: "the first version said LEXICAL
     * ONLY and it was WRONG — the consequence is an out-of-bounds slot
     * write", K27's class and this function's own header warning.
     *
     * THE RULE §4.4c LANDS ON: the layout must account for EVERY EMITTED
     * REGION — each lexical occurrence as today, PLUS one for each emitted
     * callee region — and `W` is computed over the CALLEE REGION's own slot
     * indices. Three separate facts make a lexical count wrong, and each was
     * measured:
     *
     *   1. `X{0}` EMITS NOTHING AND COUNTS NOTHING (this function returns at
     *      its `rmin == 0 && rmax == 0` guard), AND A CALLEE CAN LIVE THERE —
     *      the classic pre-DEFINE idiom. Measured on 10.46:
     *      `^(?:(?<g>a|ab)){0}(?&g)c$` on "abc" is (0,3), and the atomic and
     *      rung-bearing variants match too. So the region the emitter must
     *      produce for the call has slot instances NOTHING COUNTED. Measured
     *      in-pcrec: `^((?>a)){1}b$` allocates 2 cut marks, `^((?>a)){0}b$`
     *      allocates none.
     *   2. The `CALL_LINKAGE` shape emits the callee region SEPARATELY
     *      (§6.3), so it needs its OWN instances. "Double-counting" is the
     *      CORRECT count here, not a bug to avoid.
     *   3. `u.call.save` lists SLOT INDICES, and the lexical copy's and the
     *      callee region's differ. A restore written against the wrong
     *      indices is §5.3b's axis-C miscompile by a second route.
     *
     * SO THIS ARM CANNOT BE WRITTEN WITHOUT `src/opt/callgraph.c`, which
     * knows which groups get an emitted region — and §4.4c adds that this
     * function gains a PARAMETER for "count this subtree as a region even if
     * a `{0,0}` ancestor would prune it". Both are wave B+C's, in the same
     * edit as `vm_emit`'s arm.
     *
     * LOUD BECAUSE THERE IS A `Ctx` AND NO SAFE BOTTOM. Under-counting is an
     * out-of-bounds write in EMITTED code; over-counting by a guess would
     * make `RX_NSLOTS` wrong in the other direction on every artifact.
     * S-SR19 is the detector, and §4.4c records that its cell must carry a
     * RUNG-BEARING or ATOMIC callee — a callee with only capture slots
     * allocates from a family `{0}` does not prune, and the row would go
     * green for the wrong reason.
     *
     * AND EVERY OTHER `LEXICAL ONLY` VERDICT IN THIS WAVE WAS RE-CHECKED
     * AGAINST THAT PRUNE (§4.4c): `dis_walk` (src/opt/atomic.c) and
     * `br_strip_caps` (src/parse/mod_backrefs.c) descend `A_REP`
     * UNCONDITIONALLY — no `{0,0}` guard at all — and the three whole-tree
     * predicates have no prune either, so THIS was the only site affected. */
    /* [DD-14 wave B+C] THE CALL SITE ITSELF ALLOCATES NOTHING AND DESCENDS
     * NOWHERE, and §4.4c's "GRAPH" verdict is discharged ONE LEVEL UP rather
     * than here — which is a simplification of the design and is worth stating
     * as one.
     *
     * §4.4c's rule is "the layout accounts for EVERY EMITTED REGION — each
     * lexical occurrence as today, PLUS one for each emitted callee region".
     * `pcrec_emit_vm` implements exactly that by calling this function ONCE
     * PER REGION, in ascending target order, after the main-body walk — and
     * `vm_emit` then emits the regions in the same order, so the running
     * counters and the pre-pass agree site for site, which is the property
     * this whole function exists to hold. There is nothing left for the arm to
     * do: a call SITE emits a frame push, |W| trailed writes and a `goto`, and
     * not one of them allocates a slot.
     *
     * THAT IS ALSO WHY §4.4c's PROPOSED PARAMETER ("count this subtree as a
     * region even if a `{0,0}` ancestor would prune it") IS NOT HERE. The
     * region walk starts AT the callee's own `A_CAP`, so no `{0,0}` ancestor
     * is on the path at all — the prune this function takes at its `rmin == 0
     * && rmax == 0` guard is in the MAIN-BODY walk, where it is CORRECT
     * (`X{0}` emits nothing lexically and must allocate nothing). The region's
     * slots are counted by the separate call, which is what closes the hole
     * S-SR19 defends: `^(?:((?>a|ab))){0}(?1)z$` allocates the region's cut
     * mark even though the lexical occurrence allocates none.
     *
     * `repl` DOES NOT MULTIPLY A REGION. A call under `{0,4000}` replicates
     * the SITE — a push and a goto per copy — and the region is emitted ONCE,
     * so the region's own count is taken at `repl == 1`.
     *
     * [DD-14 wave G] A SPLICED SITE IS THE OTHER CASE ENTIRELY, and it is the
     * one this arm has to do work for. The callee's body is emitted AT THIS
     * SITE, so it allocates a full set of per-copy slot instances HERE — and
     * `repl` DOES multiply it, because a spliced call under a frames-rung
     * `{0,4000}` replicates the body 4000 times, which is exactly what
     * `PCREC_MAX_VM_REPEAT_COPIES` and K22's product guard exist to bound.
     * Plus |W| of this site's own `SLOT_SPLICE_SAVE` block, whose SIZE is
     * `spl_nw[idx]`, a count that needs no slot layout. Under-counting either half is K27's class in emitted
     * code, and `vm_splice` re-checks the block bound as it assigns. */
    case A_CALL: {
        v->prog_nodes++;        /* `vm_call`'s, or `vm_splice`'s */
        if (a->u.call.link != CALL_SPLICE) return;
        const int idx = v->cg
            ? pcrec_callgraph_index(v->cg, a->u.call.target) : -1;
        if (idx < 0 || !a->u.call.body)
            pcrec_ctx_fail(v->cx, 0, "internal error: subroutine call to group %d is "
                               "spliced but has no bound body",
                     a->u.call.target);
        int nw = v->spl_nw[idx];
        v->nspliced++;
        if (nw > VM_SLOTS_MOST - v->nsplice) nw = VM_SLOTS_MOST - v->nsplice;
        v->nsplice += nw;
        if (++v->splice_depth > v->nregion)
            pcrec_ctx_fail(v->cx, 0, "internal error: a spliced subroutine call "
                               "nested more than %d deep, so the splice "
                               "eligibility rule admitted a cycle",
                     v->nregion);
        vm_count_slots(v, a->u.call.body, repl, false);
        v->splice_depth--;
        return;
    }
    /* [M6.4.2] A LIFTED group allocates NO mark of its own — the rung below
     * allocates it, and counting one here as well would make `RX_NSLOTS` one
     * too large on every possessive spelling. An UNLIFTED one allocates
     * `vm_atomic`'s mark and pushes nothing. */
    case A_ATOMIC:
        if (vm_lifts(a)) {      /* one node: `vm_atomic` calls `vm_rep` */
            v->prog_nodes--;
            vm_count_slots(v, a->l, repl, true);
            return;
        }
        v->nmark++;
        vm_count_slots(v, a->l, repl, false);
        return;
    case A_ALT: {
        /* [ENG-ISL] THE ISLAND'S PUSH COUNT IS A PROPERTY OF THE TRIE, not of
         * the branch count, so this arm asks the SAME `vm_isl_build` `vm_alt`
         * will — the "site for site" discipline this function's header states.
         * An island emits one push per pending candidate beyond the first at
         * each end node, which is ZERO on a branch set where no branch is a
         * prefix of another (274 of the corpus's 429 qualifying alternations)
         * and can exceed `nbr - 1` where several are (`a|ab|abc` emits three
         * against the chain's two) — an argument from branch counts would be
         * wrong in BOTH directions. A declined alternation falls through to
         * the chain arithmetic below, unchanged. */
        {
            VmIsl isl;
            if (vm_isl_build(v, &isl, a)) {
                v->npush += isl.pushes;
                /* THE PRE-PASS IS WHERE THE ARTIFACT-WIDE TOTAL IS TAKEN. */
                v->isl_est_sum   += isl.est_isl;
                v->isl_chain_sum += isl.est_chain;
                v->prog_isl += isl.nnd + isl.trysites;
                /* its leaves: `est_chain` prices them and one node between
                 * every two */
                v->prog_chain += (isl.est_chain / VM_ISL_BYTES_PER_CHAIN_NODE + 1) / 2;
                /* The branches are literal chains by construction: no slot, no
                 * mark, no resume point of their own. Nothing to descend
                 * into, and descending would be the second derivation this
                 * arm exists to avoid. */
                return;
            }
        }
        /* Iterative spine walk (R1 R-2 / D10) — see pcrec_nullable. One push per
         * A_ALT NODE, which for a left-nested flat alternation of k branches
         * is k-1, exactly what vm_alt emits. */
        while (a->k == A_ALT) {
            v->npush++;
            vm_count_slots(v, a->r, repl, false);
            a = vm_seethru(v->cx, a->l);
        }
        vm_count_slots(v, a, repl, false);
        return;
    }
    case A_CAT: {
        /* [OPT-LITSCAN] S2a the elements `vm_cat` emits, a literal run as the
         * one compare it is: it allocates no slot and pushes nothing. */
        const Ast **el;
        int n = vm_cat_flatten(v->cx, a, &el);
        for (int j = 0; j < n; ) {
            int len = vm_lit_run(v, el, n, j, NULL);
            v->prog_nodes += len;       /* one a byte, `vm_lit` */
            if (len) { j += len; continue; }
            vm_count_slots(v, el[j], repl, false);
            j++;
        }
        return;
    }
    case A_REP: vm_count_slots_rep(v, a, repl, under_atomic); return;
    case A_BOOL:   vm_no_bool(v, a);
    }
}

/* ---- emission -----------------------------------------------------------*/

static void vm_emit(Vm *v, int entry, const Ast *a, int next);

/* THE FIVE PRIMITIVES. Every one of them writes C *and* records the listing
 * event for what it just wrote — one call, one truth (engine_m4.md S10). A
 * label that does not appear in the listing is not a listing bug, it is an
 * impossibility: there is no other way to emit a label. */

static void vm_lbl(Vm *v, int id, const char *role)
{
    /* The `__attribute__((unused))` follows emit_attempt's precedent: a label
     * that is only ever reached through a resume frame's `&&` address, or one
     * the flattening below makes unreachable, must not fail the harness's
     * -Werror generated-code build. */
    /* [M6-READ] The label's INTENT, emitted as a line comment from the SAME
     * `role` string the listing gets. One call writes both, so the C and
     * `--emit-ir` cannot drift about what a label is for -- which is the
     * property S10 asks of the listing, now extended to the code it describes.
     *
     * The label NUMBER is deliberately not renamed: it is shared vocabulary
     * with the listing and with tests/codegen/run_ir_listing.sh, so it is a
     * documented cross-artifact identifier rather than an opaque local. It
     * gets a name in a comment, not a new spelling. */
    pcrec_vm_b_label(v->sb, id, role);
    vm_ev(v, VE_LABEL, id, 0, role);
    if (id >= v->lbl_cap) {
        int ncap = v->lbl_cap ? v->lbl_cap * 2 : 256;
        while (ncap <= id) ncap *= 2;
        long long *nl = pcrec_arena_alloc(&v->cx->arena, (size_t)ncap * sizeof *nl);
        memset(nl, 0, (size_t)ncap * sizeof *nl);
        if (v->lbl_cap) memcpy(nl, v->lbl_nset, (size_t)v->lbl_cap * sizeof *nl);
        v->lbl_nset = nl;
        v->lbl_cap = ncap;
    }
    v->lbl_nset[id] = v->nset + 1;
}

/* [K134] The text of one trail CHECKPOINT, counted and logged: the one place
 * the trail is compacted (`<prefix>_trail_compact`), placed on every edge
 * that can close a cycle of trail writes so a run that loops or recurses
 * passes one at least once per turn. The ONE counter of a checkpoint: both
 * spellings (a CHECKPOINT record, vm_trail_check; a guarded jump's target,
 * vm_jump_tgt) are counted here, so `ncheck` and the listing's note count
 * the same sites the C has. The checkpoints and the margin are
 * vm_emit_trail_compact's argument; the trail write itself keeps its plain
 * give-up. */
static void vm_trail_check_count(Vm *v)
{
    v->ncheck++;
    vm_ev(v, VE_NOTE, 0, 0, "trail checkpoint: compact the trail if it is past"
                            " its trigger (K134)");
}

/* Writes a trail checkpoint as a statement (a CHECKPOINT record). */
static void vm_trail_check(Vm *v)
{
    vm_trail_check_count(v);
    pcrec_vm_b_checkpoint(v->sb);
}

/* [K134] Whether a jump to label `id` written NOW goes back in the text over
 * a trail write: the label is already written and a `<PREFIX>_SET` was
 * written since. Such a jump may close a cycle that writes the trail, so it
 * carries a checkpoint (vm_emit_trail_compact says why that covers every
 * such cycle). */
static bool vm_jump_closes_trail_cycle(const Vm *v, int id)
{
    return id < v->lbl_cap && v->lbl_nset[id] && v->lbl_nset[id] <= v->nset;
}

/* The target of a guarded jump to label `id` (a BRANCH record's): the bare
 * jump, or one that passes a trail checkpoint first when the jump closes a
 * trail-writing cycle, the checkpoint counted here. */
static VmTgt vm_jump_tgt(Vm *v, int id)
{
    bool ckpt = vm_jump_closes_trail_cycle(v, id);
    if (ckpt) vm_trail_check_count(v);
    return pcrec_vm_tgt_label(id, ckpt);
}

/* Writes the artifact's unconditional jump to label `id` and records the
 * matching listing event, so the emitted C and `--emit-ir` cannot disagree
 * about where control goes. */
static void vm_goto(Vm *v, int id)
{
    if (vm_jump_closes_trail_cycle(v, id))
        vm_trail_check(v);
    pcrec_vm_b_goto(v->sb, id);
    vm_ev(v, VE_GOTO, id, 0, NULL);
}

/* Writes the jump to the program's ONE fail label — the single backtracking
 * site, and the only indirect jump in the emitted function — and records the
 * event. Every failure edge in the matcher is written through here. */
static void vm_fail(Vm *v)
{
    pcrec_vm_b_fail(v->sb);
    vm_ev(v, VE_FAIL, 0, 0, NULL);
}

/* Pushes a resume frame at label `lblid`, recording `posexpr` as the
 * position it resumes at.
 *
 * `pos` is `pos` for every ordinary choice point, and the span-loop
 * cursor for S2.5's rung and the revdet loop's previous boundary (loop
 * `loop`), the sites that resume somewhere other than the current
 * position. Under --trace the macro takes the label
 * id too, so the instrumented artifact can name the frame it is pushing;
 * that extra argument is the ONLY difference --trace makes to this line,
 * and it makes none at all without it. */
static void vm_push_at(Vm *v, int lblid, VmPosKind pos, int loop, const char *role)
{
    pcrec_vm_b_push(v->sb, lblid, pos, loop);
    v->emitted_push = true;
    vm_ev(v, VE_PUSH, lblid, 0, role);
}

/* Pushes an ordinary choice-point resume frame at label `lblid`, resuming
 * at the CURRENT position -- `vm_push_at`'s common case. Every caller but
 * the span-loop rung wants this one. */
static void vm_push(Vm *v, int lblid, const char *role)
{
    vm_push_at(v, lblid, VPOS_CURSOR, 0, role);
}

/* Records a trail write just built (SET, SNAPSHOT or RESTORE): the
 * artifact touches the trail, the write count, and the listing event — the
 * counters every trail-write record shares, at the program point it is
 * written. */
static void vm_set_counted(Vm *v, int slot, const char *role)
{
    /* [CC-DIFF] STEP 2: in the SAME call that writes the bytes — see the
     * field's comment for why the trail counts as touched storage. */
    v->emitted_set = true;
    v->nset++;
    vm_ev(v, VE_SET, slot, 0, role);
}

/* Writes one TRAILED slot assignment — the `<PREFIX>_SET` line, naming the
 * slot through its legend macro where the layout accounts for it and by bare
 * number where it does not — records that the artifact touches the trail, and
 * appends the listing event. One call, all three, for the reason the
 * primitives around it share. */
static void vm_set(Vm *v, int slot, const char *val, const char *role)
{
    pcrec_vm_b_set(v->sb, slot, vm_slot_name(v, slot), val);
    vm_set_counted(v, slot, role);
}

/* A call site's PARK of `slot`'s own value on the trail: vm_set's line with
 * the slot itself as the source, built as the SNAPSHOT it is (FIX-1). */
static void vm_snapshot(Vm *v, int slot, const char *role)
{
    pcrec_vm_b_snapshot(v->sb, slot, vm_slot_name(v, slot));
    vm_set_counted(v, slot, role);
}

/* A region exit's RESTORE of `slot` from ordinal `j` of the activation's
 * parked values (FIX-1): vm_set's line with that trail entry as the source. */
static void vm_restore(Vm *v, int slot, int j, const char *role)
{
    pcrec_vm_b_restore(v->sb, slot, vm_slot_name(v, slot), j);
    vm_set_counted(v, slot, role);
}

/* [ENG-BREP] THE CUT — the possessive loop's one new operation, and a
 * primitive rather than an inline pcrec_sb_printf for the same "one call, one truth"
 * reason as the five above.
 *
 * It truncates the resume stack back to the depth recorded in `slot`,
 * discarding every frame the loop and its body pushed since. That is exactly
 * what a positive §2.2 verdict licenses: no retreat into this loop can produce
 * a match the preferred path does not, so those frames are provably dead.
 *
 * IT DOES NOT TOUCH THE TRAIL, and must not. The frames are dead; the capture
 * writes they would have rewound are NOT, because a failure OUTSIDE the loop
 * still has to restore the loop's groups to their pre-loop values. A frame
 * below the cut carries a trail mark from before the loop ran, so unwinding to
 * it still rewinds everything the loop wrote — which is why discarding frames
 * without rewinding the trail is safe rather than merely convenient. */
/* [ENG-BREP counter-K] THE WORK CHARGE (D47 SECOND ADDENDUM, settlement 4;
 * counterk_design.md §7.4). A SEVENTH primitive, and a primitive for a reason
 * this section learned the hard way: the charge has THREE emission sites in
 * two different spellings, and the probe that priced this design reported a
 * confident zero for the revdet rung because the first version instrumented
 * only the `RX_CUT` macro and missed the rung that cuts by assigning `run->resume_depth`
 * directly. One call here is what keeps a fourth site from repeating that.
 *
 * WHAT IS CHARGED, and equally WHAT IS NOT. The rule is "per-iteration work
 * the fail label NEVER SEES", and the second half is the part two earlier
 * drafts got wrong:
 *
 *   pushed, then CUT            -> CHARGED, at every cut: the frames being
 *                                  discarded were never popped through
 *                                  rx_fail, so nothing counted them.
 *   never pushed, no retreat    -> CHARGED, at scan completion: the
 *     frame (possessified scan)    frameless scan's iteration count.
 *   scanned, then RETREATED     -> NOT CHARGED. Its iterations pop through
 *     one stride per pop          the fail label 1:1 and are ALREADY charged
 *                                 in full. Charging here double-bills the
 *                                 triangular quantity, which is exactly what
 *                                 R25 finding 26 refuted — and the refuting
 *                                 number (the same 50,005,000 under `steps`
 *                                 and under `scan`) was sitting in the note's
 *                                 own published control row.
 *
 * The emitted subtraction is SIGNED and the cast order is load-bearing:
 * `run->resume_depth` is `unsigned` and `slot_values[]` is `ptrdiff_t`, so the count must be
 * taken as `(ptrdiff_t)run->resume_depth - slot_values[slot]` and never the other way, or a
 * momentarily-negative intermediate wraps to an enormous positive charge. */
/* Counts one `<PREFIX>_CHARGE_WORK` work-budget charge and logs its listing
 * event, returning the count expression to print, or NULL where the artifact
 * has no budget.
 *
 * [M6.5.2] Two charge sites sit inside an emitted BLOCK rather than at
 * statement level (the A_BREF and caller-variable compares declare locals,
 * so they need braces): their records (BREF, VAR) print the charge from the
 * count returned here. Counting in ONE place is what keeps `nwork` and the
 * listing's NOTE event counting exactly the charges the artifact makes. */
static const char *vm_work_count(Vm *v, const char *countexpr, const char *role)
{
    if (!v->has_budget) return NULL;
    v->nwork++;
    vm_ev(v, VE_NOTE, 0, 0, role);
    return countexpr;
}

/* Charges one WORK unit at statement level, as a WORK record -- every
 * work-charge site but the two inside an emitted block. */
static void vm_work(Vm *v, const char *countexpr, const char *role)
{
    const char *n = vm_work_count(v, countexpr, role);
    if (n) pcrec_vm_b_work(v->sb, n);
}

/* Writes the possessive loop's CUT — the `<PREFIX>_CUT` line that truncates
 * the resume stack back to the depth parked in `slot` — after charging the
 * discarded frames as work. The order is load-bearing and not stylistic: the
 * CUT overwrites `run->resume_depth`, so after it runs the count the charge
 * needs no longer exists. Why those frames are provably dead is argued
 * above. */
static void vm_cut(Vm *v, int slot, const char *role)
{
    /* BEFORE the cut, necessarily: RX_CUT overwrites `run->resume_depth` with the mark,
     * so after it runs the count this charge needs no longer exists. */
    {
        vm_work(v, vm_rolef(v, "(ptrdiff_t)run->resume_depth - slot_values[%d]", slot),
                "work charge: frames discarded by this cut");
    }
    pcrec_vm_b_cut(v->sb, slot);
    vm_ev(v, VE_CUT, slot, 0, role);
}

/* Records which RUNG and STRATEGY one quantifier took, in the artifact-wide summary bitmasks and the per-quantifier listing event.
 *
 * [D46] the SIXTH primitive: writes no C (the rung was already selected by
 * the C written around this call), but records the SAME "one call, one
 * truth" way every other primitive does — sets the artifact-wide summary
 * bit AND appends the per-quantifier VE_RUNG event in one place, so the
 * bitmask macro and the RUNGS listing section can never drift apart. Called
 * once per A_REP, at the point vm_cursor_rep / vm_rep's frames fallthrough
 * already knows which rung THIS quantifier took — never a second pass over
 * the AST re-deciding it (that would risk drifting from vm_cursor_fits's
 * three real call sites, exactly what the 0b4b0be fix consolidated away). */
static void vm_rung_mark(Vm *v, int lblid, VmRungKind k, bool possessive,
                         const char *role)
{
    VmStratKind s = possessive ? VM_STRAT_POSSESSIVE : VM_STRAT_BACKTRACKING;
    v->rungs  |= vm_rung_bit[k];
    v->strats |= vm_strat_bit[s];
    vm_ev(v, VE_RUNG,  lblid, (int)k, role);
    vm_ev(v, VE_STRAT, lblid, (int)s, role);
}

/* ---- [M4.6d] MINIMUM-REMAINING-LENGTH PRUNING ---------------------------
 *
 * docs/design/backtracking_vm/k23_impl/k23_design.md, adopted by D51 ruling 1. At a program
 * point `q` the emitter knows `minrest(q)` — a compile-time lower bound on
 * the bytes any accepting continuation from `q` must still consume — as
 * `pcrec_minw(node) + v->fmin`. A position with fewer bytes left than that is
 * DOOMED: no continuation from it can accept, so it is cut before a choice
 * point is pushed for it.
 *
 * TWO FORMS, and which one applies is fixed by the rung (§4.5). The
 * difference is not cosmetic and §4.1 states the rule once:
 *
 *   TEST  — where the bound examines a position the engine has ALREADY
 *           reached. One comparison; nothing is assigned, so nothing has to
 *           be a position the loop could occupy.
 *   CLAMP — where the bound SELECTS a position out of a range (the greedy
 *           cursor rung). An assigned value must land ON THE CURSOR'S
 *           ITERATION LATTICE, so the cap is rounded DOWN to `pos + W*k`.
 *           R26 E1 measured the unrounded form UNSOUND at stride > 1: it
 *           substitutes a position the loop can never occupy for one it can,
 *           which satisfies "removes only doomed candidates" and still
 *           deletes the correct answer.
 *
 * THE CEILING is `<prefix>_ceil`, a parameter of the match function rather
 * than a member of `<prefix>_work` (the note's §9.1 sketch): a parameter
 * cannot be left stale by an entry point that forgets to set it, because
 * forgetting is a compile error. Its VALUE is `min(n, win[0][1])` — the
 * prefilter's match-end window, D51 ruling 2 — on the entries that run a
 * prefilter, and the subject end everywhere else (obligation (a)).
 *
 * SOUNDNESS IS PREFERENCE-BLIND (§2.8). `minrest` bounds whether an accepting
 * continuation EXISTS, which is a property of the language and therefore
 * order-invariant: a subtree with no accepting leaf has none under greedy,
 * under lazy and under any future preference spelling, so deleting it cannot
 * move the first accepting leaf in ANY order. That is why nothing below
 * branches on `a->u.rep.greedy` for CORRECTNESS — only for which of the two forms
 * the emitted shape wants. */

/* The saturating add the follow-min accumulator needs. pcrec_minw saturates
 * its own arithmetic at PCREC_MINW_MAX; the accumulator has to hold the same
 * ceiling or a long enough concatenation of saturated subtrees could still
 * overflow. Under-estimating is the safe direction and saturation is an
 * under-estimate, so pinning here costs nothing but the line. */
/* [REVW.U L5-R2] not `static`: tests/core/sat_arith_check.c links this
 * symbol directly (declared in core/internal.h). No behaviour change —
 * this is pcrec's own compile-time arithmetic, never emitted text. */
long long pcrec_vm_fadd(long long a, long long b)
{
    long long r = a + b;
    return r > PCREC_MINW_MAX ? PCREC_MINW_MAX : r;
}

/* Its multiplying sibling, for the per-replica constant `k * minw(body)`.
 * [REVW.U L5-R2] not `static`, same reason as pcrec_vm_fadd above. */
long long pcrec_vm_fmul(long long a, long long b)
{
    if (a <= 0 || b <= 0) return 0;
    if (a > PCREC_MINW_MAX / b) return PCREC_MINW_MAX;
    return a * b;
}

/* Emit `a` with an explicit follow-min, restoring the caller's on the way
 * out. THE ONLY MUTATOR of `v->fmin`: a site that changes what follows says
 * so here and nowhere else, and a site that says nothing correctly inherits.
 * `v->fdyn` is deliberately NOT touched -- a runtime term set by an enclosing
 * loop is still in force inside every node under it. */
static PCREC_OWN_FRAME void vm_emit_f(Vm *v, int entry, const Ast *a, int next, long long fmin)
{
    long long save = v->fmin;
    v->fmin = fmin;
    vm_emit(v, entry, a, next);
    v->fmin = save;
}

/* The same, additionally setting the RUNTIME half. Only the counter rung's
 * mandatory phase calls it. */
static void vm_emit_fd(Vm *v, int entry, const Ast *a, int next,
                       long long fmin, const char *fdyn)
{
    const char *sd = v->fdyn;
    long long sf = v->fmin;
    v->fdyn = fdyn;
    v->fmin = fmin;
    vm_emit(v, entry, a, next);
    v->fmin = sf;
    v->fdyn = sd;
}

/* Sum two runtime follow-min terms, either of which may be absent.
 *
 * THE LENGTH CAP IS A SOUNDNESS-PRESERVING RETREAT, not a defensive check.
 * Nested counter trips concatenate their terms, and a deep enough tower would
 * put an unbounded expression at every bound site in the emitted C. Past the
 * cap the OUTER term is dropped, which UNDER-estimates the follow-min -- the
 * safe direction, and the only one available: an expression that is merely
 * long is not wrong, but silently emitting megabytes of it would be a
 * different defect. Unreachable on anything pcrec compiles today; written
 * down because the arithmetic must be right where nobody is watching. */
enum { VM_MRL_DYN_MAX = 240 };

/* Joins two runtime follow-min terms into the emitted expression `a + b`,
 * passing the other straight through when either is absent. Past
 * `VM_MRL_DYN_MAX` bytes it DROPS `a`, the outer term, and counts the retreat
 * in `v->ndynskip` — the under-estimate the comment above argues is the safe
 * direction. Arena-owned text, so no caller sizes a buffer. */
static const char *vm_dyn_add(Vm *v, const char *a, const char *b)
{
    size_t n;
    char *p;
    if (!a) return b;
    if (!b) return a;
    n = strlen(a) + strlen(b) + 4;
    if (n > VM_MRL_DYN_MAX) { v->ndynskip++; return b; }
    p = pcrec_arena_alloc(&v->cx->arena, n);
    snprintf(p, n, "%s + %s", a, b);
    return p;
}

/* The minrest OPERAND as the emitted C spells it: a bare constant when the
 * bound is wholly compile-time, and `k + (runtime term)` when a counter trip
 * is in force. Arena-owned so the caller does not have to size a buffer for
 * an expression whose length it cannot know. */
static const char *vm_mrl_amt(Vm *v, long long k)
{
    size_t n;
    char *p;
    if (!v->fdyn) {
        p = pcrec_arena_alloc(&v->cx->arena, 32);
        snprintf(p, 32, "%lld", k);
        return p;
    }
    n = strlen(v->fdyn) + 40;
    p = pcrec_arena_alloc(&v->cx->arena, n);
    snprintf(p, n, "%lld + (%s)", k, v->fdyn);
    return p;
}

/* Records that one quantifier received an MRL prune bound, in the artifact-wide summary bitmask and the per-quantifier listing event.
 *
 * [M4.6d] the EIGHTH primitive, and vm_rung_mark's sibling: writes no C (the
 * bound was already written by the site that called this), records the
 * artifact-wide summary bit AND the per-quantifier VE_PRUNE event in one
 * place. Called once per A_REP by every rung, with the quantifier's OWN
 * minrest — so "did this quantifier get a bound" is answered by the site that
 * decided it rather than by a second reading of the AST. */
static void vm_prune_mark(Vm *v, int lblid, bool clamped, const char *role)
{
    VmPruneKind k = clamped ? VM_PRUNE_CLAMPED : VM_PRUNE_UNCLAMPED;
    v->prunes |= vm_prune_bit[k];
    vm_ev(v, VE_PRUNE, lblid, (int)k, role);
}

/* The TEST form. `posexpr` is the position under test — `pos` at an ordinary
 * program point, the cursor local where a loop is about to commit to one.
 * `dst` is where a doomed position goes: a label id, or -1 for the fail label.
 *
 * Returns whether anything was emitted, so a caller can mark the quantifier
 * clamped-or-not from the same call that decided it. A `minrest` of 0 emits
 * NOTHING — the test would be vacuous, and an artifact whose pattern has no
 * length constraint stays byte-for-byte what it was before MRL existed. */
static bool vm_mrl_test(Vm *v, const char *posexpr, long long minrest,
                        int dst, const char *role)
{
    if (!v->mrl || (minrest <= 0 && !v->fdyn)) return false;
    pcrec_vm_b_branch(v->sb, pcrec_vm_frag_of(v->sb, vm_rolef(v, "%s_PRUNE_TOO_SHORT(%s, %s)",
                                                   v->up, posexpr, vm_mrl_amt(v, minrest))),
                dst < 0 ? pcrec_vm_tgt_fail() : pcrec_vm_tgt_label(dst, false));
    v->nclamp++;
    vm_ev(v, VE_NOTE, 0, 0, role);
    return true;
}

/* The TEST form used as a GATE on a whole subtree: emits the test at `entry`
 * and returns the label the subtree should be emitted at instead. When no
 * bound applies it returns `entry` unchanged and costs not one byte, which is
 * what keeps an unconstrained pattern's emitted C identical. */
static int vm_mrl_gate(Vm *v, int entry, long long minrest, int dst,
                       const char *role)
{
    int pass;
    if (!v->mrl || (minrest <= 0 && !v->fdyn)) return entry;
    pass = vm_label(v);
    vm_lbl(v, entry, role);
    vm_mrl_test(v, "scan_position", minrest, dst, role);
    vm_goto(v, pass);
    return pass;
}

/* Flat alternation as a CHAIN (§2.2 property 4, refined). The design's text
 * says "N-way alternation pushes a chain, one frame per untried branch, in
 * reverse preference order"; pushing all N-1 frames eagerly and pushing them
 * one at a time as each branch is tried are both correct, and this emits the
 * second because it holds ONE live frame per alternation instead of N-1,
 * which is what keeps `(a|b|c|...)` off the frame-capacity bound. The
 * preference order is identical either way: the frame pushed at branch k
 * resumes branch k+1. */
/* ---- [ENG-ISL] STEP 1: the ALTERNATION ISLAND ----------------------------
 *
 * `docs/design/alt_dispatch_study.md` algorithm (e), built here as the VM's
 * lowering for a flat alternation whose every branch is a bare literal byte
 * run. The measured need is the plan row's ([ENG-ISL], bench O-15): branch
 * ORDER costs `vm_alt`'s serial chain ×8.87 at width 256 and ×20.1 at 512
 * while the DFA artifact for the same pattern is byte-identical, because the
 * chain spends one push/fail/pop round trip per untried branch on ONE subject
 * byte. The island spends a byte compare instead.
 *
 * THE SHAPE. The branches are inserted into a TRIE keyed by their literal
 * bytes, sorted by byte at every node, each end node tagged with the ORIGINAL
 * alternation indices of the branches that end there. A node with one child
 * emits a byte compare, a node with several a `switch` on the subject byte.
 * `scan_position` is NOT advanced during the walk — every test reads
 * `subject[scan_position + depth]` — so the alternation's entry position is
 * still in `scan_position` at every point in the island, which is what a
 * resume frame needs to record and what the try sites add a branch's length
 * to.
 *
 * WHY IT ANSWERS WHAT `vm_alt` ANSWERS. Leftmost-first over an alternation of
 * literals is `min{ i : branch i matches at this position }` — a pure function
 * of WHICH branches match, never of their length or of trie depth
 * (`src/ir/nfa.c:192`'s own counter-example: `abc|a|abd` on "abd" is the `a`
 * branch, index 1, length 1, not the longer `abd` at index 2). The trie's
 * construction reorders nothing and discards nothing: a node's accepts are
 * exactly the branches whose literal equals the prefix consumed to reach it,
 * so the branches matching at a position are exactly the accepts on the ONE
 * path the subject selects. And when the continuation fails, PCRE backtracks
 * INTO the alternation (`(ab|abc)d` on "abcd" must fall from `ab` to `abc`),
 * so those accepts have to be tried in ASCENDING ORIGINAL INDEX — which is
 * the order `vm_alt`'s chain tries them in, and the order this emits.
 *
 * THE DEFERRED MASK IS A COMPILE-TIME CONSTANT, WHICH IS WHY NO SLOT IS
 * ALLOCATED AND NO MASK IS EMITTED. Every trie edge here is a single BYTE, so
 * sibling edges are DISJOINT by construction and the walk is a single
 * deterministic path — there is no sibling subtree left unvisited that could
 * still produce a candidate. The set of still-live branches at the point the
 * walk dies is therefore a function of WHICH NODE it died at, known while the
 * emitter is standing on that node. The study's §3.2 commit rule ("commit only
 * if this accept beats everything deeper in the subtree AND the best already
 * deferred") is the RUNTIME form of the same fact, needed only by a walker
 * that discovers the path as it goes; an EMITTER already knows the whole path,
 * so it emits the candidate list itself, in index order, with no runtime
 * decision and no mask to size. The census (`scripts/alt_census.py`) measured
 * that list at length 1 for 274 of the corpus's 429 qualifying alternations
 * and never longer than 4.
 *
 * ONE CHAIN PER END NODE, SHARED DOWNWARD. A node with no accepts of its own
 * has the same candidate list as its parent, so the chains are keyed by the
 * deepest ancestor-or-self carrying an accept (`chain` below) — the number of
 * chains is the number of end nodes, not the number of nodes.
 *
 * WHAT IT DECLINES, and every one of these is a SCOPE BOUNDARY rather than a
 * refusal: the alternation is emitted by `vm_alt` unchanged.
 *   - any branch whose language is not a finite set of literal byte words
 *     within the enumeration budgets: a quantifier, a capture, a
 *     backreference, a lookaround or an assertion. A multi-member class is
 *     NOT a decline: it is read as its member bytes, one word each (see
 *     `vm_isl_words`), so a trie edge is still one byte and siblings stay
 *     disjoint, the property the whole argument above rests on
 *     (`src/ir/nfa.c`'s rule 2 in the emitter's own vocabulary).
 *   - fewer than `VM_ISL_MIN_BRANCHES` branches.
 *   - the internal key `PCREC_XKEY(ALT_ISLAND)` (a test lever, or the
 *     size-cap ladder's `drop-islands`).
 *
 * The analysis is ONE function (`vm_isl_build`), called by `vm_alt` to emit
 * and by `vm_count_slots` to count the resume points it will emit — the "site
 * for site" discipline that function's header states, and the reason the push
 * count is not re-derived from an argument about branch counts. */

/* ---- the island's INPUT: the subtree's literal words, in PREFERENCE ORDER --
 *
 * THE FIRST VERSION OF THIS READ ONE BRANCH AND THE MEASUREMENT REFUTED IT.
 * It asked "is this branch a bare literal byte run", which is what the charter
 * says and is right about a pattern AS WRITTEN — and wrong about the AST this
 * emitter is handed, because `src/opt/altcls.c`'s stage-2 factoring runs first
 * and rewrites a wide alternation into a PARTIALLY FACTORED tree: a shared
 * first byte followed by a nested alternation. Every branch altcls touched is
 * then an `A_CAT` ending in an `A_ALT`, not a literal run, so the branch test
 * DECLINED the top-level alternation and took the island only on the small
 * residues altcls had just created. MEASURED on the bench's own altwide set:
 * `w-256` stamped ELEVEN islands (exactly `RX_ALTCLS_FACTORED`'s own count for
 * that pattern) and the artifact came out 3.0% LARGER than the chain it was
 * supposed to replace. The island was firing everywhere except on the shape
 * the measured need is about.
 *
 * SO THE INPUT IS THE SUBTREE'S LANGUAGE, NOT ITS BRANCH LIST: every literal
 * word the alternation can match, enumerated in the order PCRE would try them.
 * That is a strictly more general question than "is each branch a literal" —
 * it asks whether the subtree's language is FINITE AND LITERAL — and it is the
 * question that survives an upstream pass rearranging the tree, which is the
 * property the branch test lacked.
 *
 * THE ORDER IS PCRE'S OWN, and the concatenation case is the one to check:
 * `XY` where both are alternations tries X's first branch against every one of
 * Y's, then X's second, and so on, so the cross product is X-MAJOR. Worked
 * against a shape where the naive reading differs: `(?:a|ab)(?:c|bc)` on
 * "abc" enumerates `ac`, `abc`, `abc`, `abbc`; the lowest index that matches
 * is 1, and PCRE's own answer is X=`a`, Y=`bc` — the same word.
 *
 * IT IS BUDGETED IN BOTH DIRECTIONS, and the budget is a DECLINE rather than a
 * refusal. The cross product is where a literal language gets big
 * (`(?:a|b)(?:c|d)(?:e|f)…` is 2^k words in 6k characters), and the recursion
 * is over ALTERNATION NESTING, which a pattern controls — D10/R-2's class, the
 * one this file has already had to fix three times. Over either bound the
 * island simply is not built and `vm_alt`'s chain emits the alternation
 * exactly as it did before. */

/* The three enumeration budgets are `src/core/limits.def` rows too, and they
 * are COMPILE BUDGETS rather than knees: over any of them the alternation
 * falls back to a chain that is never SMALLER than the island, so a pattern
 * can land above the emitted-code cap where the island fit under it — the row
 * carries the measured witness. */

typedef struct { const uint8_t *b; int len; } VmIslW;
typedef struct { VmIslW *w; int n; } VmIslWL;

/* The island's SET READING of a wide class: the alternation of its canonical
 * split's boxes (the lowering's own splitter, before any merge), ascending,
 * or NULL when the split is empty or wider than the word cap (`\p{L}`), so
 * no word list is built for it. The enumeration and the chain's size
 * estimate both read a wide class through this one function, so a merge of
 * the class's byte child cannot make the two disagree (review r5 altcode
 * EMIT-3). */
static const Ast *vm_isl_set_split(Vm *v, const Ast *a)
{
    int n, nb;
    const PcrecCpRange *iv = pcrec_wcls_set(v->cx, a, &n);
    Ast **box = pcrec_lower_boxes(v->cx, iv, n, &nb);
    if (nb == 0 || nb > VM_ISL_MAX_WORDS) return NULL;
    return pcrec_spine_build(v->cx, A_ALT, box, nb);
}

/* Enumerates AST subtree `a`'s language into `out` as a list of literal
 * byte strings, returning false when it is not such a finite set or the
 * enumeration's byte allowance runs out.
 *
 * `budget` is the REMAINING literal-byte allowance, shared across the whole
 * enumeration and decremented as words are materialised, so a cross product
 * cannot spend it twice. */
static bool vm_isl_words(Vm *v, const Ast *a, VmIslWL *out, int depth,
                         long long *budget)
{
    static const uint8_t empty[1] = { 0 };
    if (depth > VM_ISL_MAX_DEPTH) return false;

    switch (a->k) {
    /* [RUN-POS-SET] stage 1 (docs/design/alt_normal_form.md §5 stage 1, G-2):
     * a wide class is read as its code-point SET (`vm_isl_set_split`), never
     * its byte child, which the alternation owner may have merged (`[éà]`'s
     * `c3 a0|c3 a9` becomes `c3 [a0 a9]`). Its words are the members'
     * encodings in ascending code point, enumerated by the same arms and
     * budget charges as any other alternation; a box holding a byte range
     * reaches the `A_CLASS` arm below and is read as its members. The
     * `default: return false` this switch used to carry would have dropped
     * the island SILENTLY (docs/dev/cls_s3_reader_inventory.md §3 row 10). */
    case A_WCLASS: {
        const Ast *split = vm_isl_set_split(v, a);
        if (!split) return false;
        return vm_isl_words(v, split, out, depth, budget);
    }
    case A_EMPTY:
        out->w = pcrec_arena_alloc(&v->cx->arena, sizeof *out->w);
        out->w[0].b = empty; out->w[0].len = 0;
        out->n = 1;
        return true;
    /* A class is read as its MEMBER WORDS, one one-byte word per member in
     * ascending byte order (the CLASS-MEMBER widening of [ENG-ISL-S2]; review
     * r5 altcode EMIT-1). A literal is the one-member case. The order among
     * the members cannot matter: they are distinct bytes at one position, so
     * at most one of them matches, and the class keeps its own place in the
     * branch order. Without this arm a class that rule M merged out of
     * single-position-differing branches (`c[ao]t` from `cat|cot`) declined
     * the whole alternation's island and its VM ran the chain: bench altwide
     * w-256 measured ~130x the instructions. Members are charged to the
     * same word cap and byte budget as any other word; over either, the
     * island declines and the chain emits the alternation, as for any
     * language too wide to enumerate. */
    case A_CLASS: {
        uint8_t bits[32];
        pcrec_cls_bits(v->cx, a, bits);
        int nm = 0;
        for (unsigned c = 0; c < 256; c++) nm += cls_has(bits, c);
        if (nm == 0 || nm > VM_ISL_MAX_WORDS) return false;
        *budget -= nm;
        if (*budget < 0) return false;
        uint8_t *p = pcrec_arena_alloc(&v->cx->arena, (size_t)nm);
        out->w = pcrec_arena_alloc(&v->cx->arena, (size_t)nm * sizeof *out->w);
        out->n = 0;
        for (unsigned c = 0; c < 256; c++)
            if (cls_has(bits, c)) {
                p[out->n] = (uint8_t)c;
                out->w[out->n].b = &p[out->n];
                out->w[out->n].len = 1;
                out->n++;
            }
        return true;
    }
    case A_ALT: {
        /* Iterative spine walk (D10): a flat alternation of any width must not
         * cost pcrec's own C stack one frame per branch. Preference order is
         * left to right, which for a LEFT-NESTED chain means the deepest `l`
         * first. */
        /* [RUN-POS-SET] stage 1: the ISLAND-LOCAL step `t->l` stops at an
         * `A_WCLASS` in a head slot, so the class reaches the set arm above
         * exactly as one in a right slot does. Since the `A_CLASS` arm reads
         * a class as its members (review r5 altcode EMIT-1), the merged byte
         * child `pcrec_ast_seethru` would hand the switch enumerates the same
         * words, so the step no longer decides an island (its sabotage rows
         * S1884/S1885 retired); unifying it with the other spine readers is
         * the SLOT-5 plan row. */
        int nbr = 1;
        for (const Ast *t = a; t->k == A_ALT; t = t->l) nbr++;
        const Ast **br = pcrec_arena_alloc(&v->cx->arena, (size_t)nbr * sizeof *br);
        int i = nbr;
        const Ast *t = a;
        while (t->k == A_ALT) { br[--i] = t->r; t = t->l; }
        br[0] = t;

        VmIslWL *sub = pcrec_arena_alloc(&v->cx->arena, (size_t)nbr * sizeof *sub);
        long long total = 0;
        for (int j = 0; j < nbr; j++) {
            if (!vm_isl_words(v, br[j], &sub[j], depth + 1, budget)) return false;
            total += sub[j].n;
            if (total > VM_ISL_MAX_WORDS) return false;
        }
        out->w = pcrec_arena_alloc(&v->cx->arena, (size_t)total * sizeof *out->w);
        out->n = 0;
        for (int j = 0; j < nbr; j++)
            for (int k = 0; k < sub[j].n; k++) out->w[out->n++] = sub[j].w[k];
        return true;
    }
    case A_CAT: {
        /* [RUN-POS-SET] stage 1: the island-local step `t->l`, as in the
         * `A_ALT` walk: a wide class at the spine head is ONE element, read
         * as its set (the same words as its byte child since EMIT-1). */
        int nsp = 1;
        for (const Ast *t = a; t->k == A_CAT; t = t->l) nsp++;
        const Ast **el = pcrec_arena_alloc(&v->cx->arena, (size_t)nsp * sizeof *el);
        int i = nsp;
        const Ast *t = a;
        while (t->k == A_CAT) { el[--i] = t->r; t = t->l; }
        el[0] = t;

        if (!vm_isl_words(v, el[0], out, depth + 1, budget)) return false;
        for (int j = 1; j < nsp; j++) {
            VmIslWL rhs;
            if (!vm_isl_words(v, el[j], &rhs, depth + 1, budget)) return false;
            long long n = (long long)out->n * rhs.n;
            if (n > VM_ISL_MAX_WORDS) return false;
            VmIslW *w = pcrec_arena_alloc(&v->cx->arena, (size_t)n * sizeof *w);
            int m = 0;
            for (int x = 0; x < out->n; x++)
                for (int y = 0; y < rhs.n; y++) {
                    int len = out->w[x].len + rhs.w[y].len;
                    *budget -= len;
                    if (*budget < 0) return false;
                    uint8_t *p = pcrec_arena_alloc(&v->cx->arena, (size_t)len + 1);
                    memcpy(p, out->w[x].b, (size_t)out->w[x].len);
                    memcpy(p + out->w[x].len, rhs.w[y].b, (size_t)rhs.w[y].len);
                    w[m].b = p; w[m].len = len; m++;
                }
            out->w = w; out->n = m;
        }
        return true;
    }
    /* [CLS-TREE] S3 (D-6): the `default: return false` that stood here became
     * this full enumeration, so a kind added later is a `-Wswitch` alarm
     * rather than a silent lost island. Every one of these declines: a
     * repeat, a capture, an assertion or a runtime-width operand is not a
     * finite set of literal words this enumeration writes. */
    case A_REP: case A_CAP: case A_BOOL: case A_ATOMIC: case A_LOOK:
    case A_EOL: case A_CTX: case A_GSTART:
    case A_KRESET: case A_BREF: case A_VAR: case A_CALL: case A_CALLOUT:
        return false;
    }
    return false;
}

/* Counts the AST nodes in one island-trie candidate subtree, the unit an island's size is compared to a chain's emitted bytes in.
 *
 * [ENG-ISL] THE CHAIN'S OWN SIZE, in the only unit both arms can be compared
 * in: AST nodes of the subtree `vm_alt` would otherwise emit. `vm_emit` writes
 * roughly one test, one label and one goto per node, so the chain's emitted
 * bytes are linear in this count — measured at ~98 B/node. A wide class is
 * counted through to its byte child, which is what the chain emits.
 *
 * Without `unfold` it counts what the chain EMITS: every `A_CAT`/`A_ALT` node
 * and every leaf. With it, the chain is counted as it stood before rule M's
 * folds (review r5 altcode EMIT-3): a class that M folded out of `k`
 * single-position-differing branches (`pcrec_cls_branches`) makes its
 * concatenation count as the `k` branches it replaced, joined by `k - 1`
 * alternation nodes, the classes of one concatenation multiplying. The
 * island's words are the same before and after a fold, so this is the chain
 * read at the island's own reading, and a fold cannot flip the comparison
 * (it did: `x(?:cat|cot|dog)y`, `x(?:[éà]|q2|r3)y` under the VM lost their
 * islands at 1.4x-2.7x the matching work). A class as written counts as the
 * one test the chain emits for it, so a wide class the island reads as many
 * words (`a.|bc`) is still compared against the chain it really replaces.
 *
 * Spines are walked iteratively ([DD-10]); it recurses only on nesting, which
 * `vm_isl_words` bounded at `VM_ISL_MAX_DEPTH` before this function is asked
 * (it is called only on a subtree whose words were enumerated). A fixed-size
 * explicit stack here once truncated at `w-256` and understated the chain. */
static long long vm_isl_subtree_nodes(Vm *v, const Ast *a, bool unfold)
{
    const Ast *t = pcrec_ast_seethru(a);
    if (t->k == A_ALT) {
        long long n = -1;
        PCREC_SPINE_EACH(e, t, A_ALT) n += 1 + vm_isl_subtree_nodes(v, e, unfold);
        return n;
    }
    if (t->k == A_CAT) {
        long long n = -1, copies = 1;
        PCREC_SPINE_EACH(e, t, A_CAT) {
            const Ast *x = pcrec_ast_seethru(e);
            if (unfold && x->k == A_CLASS) {
                copies *= pcrec_cls_branches(v->cx, x);
                n += 2;
            } else {
                n += 1 + vm_isl_subtree_nodes(v, x, unfold);
            }
        }
        return copies * n + (copies - 1);
    }
    if (unfold && t->k == A_CLASS) {
        long long k = pcrec_cls_branches(v->cx, t);
        return k + (k - 1);
    }
    return 1;
}

/* Appends one node to the island trie and returns its INDEX: `parent`, the
 * edge `byte` that reaches it and its `depth` in bytes recorded, every list
 * field empty. The node array is arena-backed and doubled, so a `VmIslNode *`
 * does not survive the next call — callers index `t->nd[i]` rather than hold
 * a pointer across an insert. */
static int vm_isl_node(Vm *v, VmIsl *t, int parent, int depth, unsigned char byte)
{
    if (t->nnd == t->ndcap) {
        int ncap = t->ndcap ? t->ndcap * 2 : 16;
        VmIslNode *nv = pcrec_arena_alloc(&v->cx->arena, (size_t)ncap * sizeof *nv);
        if (t->nnd) memcpy(nv, t->nd, (size_t)t->nnd * sizeof *nv);
        t->nd = nv;
        t->ndcap = ncap;
    }
    VmIslNode *n = &t->nd[t->nnd];
    n->child = n->sib = n->acc = n->acclast = -1;
    n->parent = parent;
    n->nacc = n->nkids = n->npath = 0;
    n->depth = depth;
    n->chain = -1;
    n->lbl = n->chainlbl = -1;
    n->byte = byte;
    return t->nnd++;
}

/* Insert one branch. `idx` ascends across calls, so appending to a node's
 * accept list keeps that list in ascending ORIGINAL INDEX with no sort. */
static void vm_isl_insert(Vm *v, VmIsl *t, const uint8_t *w, int len, int idx)
{
    int cur = 0;
    for (int i = 0; i < len; i++) {
        int prev = -1, ch = t->nd[cur].child;
        while (ch >= 0 && t->nd[ch].byte < w[i]) { prev = ch; ch = t->nd[ch].sib; }
        if (ch < 0 || t->nd[ch].byte != w[i]) {
            int nn = vm_isl_node(v, t, cur, t->nd[cur].depth + 1, w[i]);
            t->nd[nn].sib = ch;
            if (prev < 0) t->nd[cur].child = nn;
            else          t->nd[prev].sib  = nn;
            t->nd[cur].nkids++;
            ch = nn;
        }
        cur = ch;
    }
    if (t->nacc == t->acccap) {
        int ncap = t->acccap ? t->acccap * 2 : 16;
        VmIslAcc *nv = pcrec_arena_alloc(&v->cx->arena, (size_t)ncap * sizeof *nv);
        if (t->nacc) memcpy(nv, t->acc, (size_t)t->nacc * sizeof *nv);
        t->acc = nv;
        t->acccap = ncap;
    }
    int ai = t->nacc++;
    t->acc[ai].idx = idx;
    t->acc[ai].len = len;
    t->acc[ai].next = -1;
    if (t->nd[cur].acc < 0) t->nd[cur].acc = ai;
    else                    t->acc[t->nd[cur].acclast].next = ai;
    t->nd[cur].acclast = ai;
    t->nd[cur].nacc++;
}

/* Build the island for an alternation, or return false and leave `t` unusable.
 * `a` is the `A_ALT` node itself: the enumeration above turns its whole
 * subtree into the ordered word list, so a partially factored tree and the
 * flat alternation it was factored from produce the SAME island.
 *
 * ONE ANALYSIS, TWO READERS. `vm_alt` calls this to emit; `vm_count_slots`
 * calls it to learn `pushes` before emission, which is the only honest way to
 * mirror an emission whose push count is a property of the trie rather than of
 * the branch count. */
static bool vm_isl_try(Vm *v, VmIsl *t, const Ast *a)
{
    memset(t, 0, sizeof *t);
    if (pcrec_cx_xhas(v->cx, PCREC_XKEY(ALT_ISLAND))) return false;

    long long budget = VM_ISL_MAX_BYTES;
    VmIslWL wl;
    if (!vm_isl_words(v, a, &wl, 0, &budget)) return false;
    if (wl.n < VM_ISL_MIN_BRANCHES) return false;

    t->nbr = wl.n;
    (void)vm_isl_node(v, t, -1, 0, 0);      /* the root */
    for (int j = 0; j < wl.n; j++) {
        vm_isl_insert(v, t, wl.w[j].b, wl.w[j].len, j);
        if (wl.w[j].len > t->maxdepth) t->maxdepth = wl.w[j].len;
    }

    /* npath / chain, by an ITERATIVE pre-order walk — the trie is as deep as
     * the longest branch, which a pattern controls, so a recursion here would
     * be a stack the pattern sizes. */
    int *stk = pcrec_arena_alloc(&v->cx->arena, (size_t)t->nnd * sizeof *stk);
    int sp = 0;
    t->nd[0].npath = t->nd[0].nacc;
    t->nd[0].chain = t->nd[0].nacc ? 0 : -1;
    stk[sp++] = 0;
    while (sp) {
        int x = stk[--sp];
        if (t->nd[x].npath > t->maxpath) t->maxpath = t->nd[x].npath;
        if (t->nd[x].nacc) {
            t->trysites += t->nd[x].npath;
            t->pushes   += t->nd[x].npath - 1;
        }
        for (int c = t->nd[x].child; c >= 0; c = t->nd[c].sib) {
            t->nd[c].npath = t->nd[x].npath + t->nd[c].nacc;
            t->nd[c].chain = t->nd[c].nacc ? c : t->nd[x].chain;
            stk[sp++] = c;
        }
    }

    /* [ENG-ISL] THE NARROW WIDTH DECLINE, and it is a MEASUREMENT rather than
     * a guess — the hand-twin's own table (docs/dev/lanes/isl1_report.md §12.1,
     * quiet box, 11 interleaved rounds, answers checked every round):
     *
     *   foo|bar             width 2, prefix-FREE     island/chain 0.175
     *   (?:cat|dog|cow)s    width 3, prefix-FREE                  0.140
     *   fo|foo              width 2, prefix-bearing               1.131
     *   (?:ab|abc)d         width 2, prefix-bearing               1.144
     *   (?:a|ab|abc|abcd)z  width 4, prefix-bearing               1.001
     *   w-64 x2 + a tail    width 128, prefix-bearing             0.010
     *
     * THE DISCRIMINATOR IS PREFIX FREEDOM, NOT WIDTH, which is why this reads
     * `pushes` and not just the count. A prefix-FREE island's candidate chain
     * has one entry, so it pushes nothing, the artifact comes out frameless
     * and [CC-DIFF]'s `always_inline` deletes the entry frame on top — that is
     * the biggest per-pattern win in the table and it happens AT WIDTH 2, so a
     * width floor alone would throw away exactly the population that gains
     * most. A prefix-BEARING island keeps a push, stays framed, and below the
     * knee the trie walk plus that frame is simply more work than two short
     * byte runs.
     *
     * FOUR AND NOT FIVE (the manager's ruling on the table above): width 4
     * MEASURED a wash at 1.001, so it keeps the mechanism at no cost; width 2
     * loses by 13-14%; width 3 is unmeasured and sits on the losing side of
     * the knee, so it declines with 2 rather than being admitted on a guess.
     *
     * It is ONE condition on two numbers this function has already computed,
     * not a second analysis — and it is read by all three callers through the
     * same return, so the emitter, the slot pre-pass and the cost model cannot
     * disagree about which alternations are islands. */
    if (t->pushes > 0 && t->nbr < VM_ISL_MIN_BRANCHES_PREFIXED) return false;

    /* [ENG-ISL] THE SIZE RULE, and it is here because the island SHIPPED A
     * CALLER-OBSERVABLE REGRESSION without it (panel r53's semantics lens, F1).
     *
     * `((?:aa|bb)(?:aa|bb)…×10|zzz)` — 10 factors, 96 characters, default
     * flags, default engine — was REFUSED under the island at 897,983 bytes of
     * emitted code against the 500,000 cap, and compiles at 30,179 under
     * `--harness=no-alt-island`. An optimization axis had made pcrec REJECT a pattern
     * it accepts without it, which is not a size regression but an ACCEPTANCE
     * one, and no answer-identity sweep can see it: `make test-axes` counted
     * `refused=0` because no corpus pattern has the shape.
     *
     * WHY THE BUDGETS DID NOT CATCH IT. `VM_ISL_MAX_WORDS`/`_BYTES` bound the
     * WORD LIST; the emitted size scales with TRIE NODES, and the A_CAT cross
     * product blows the second up while the first is still comfortable — at
     * the byte budget the trie reaches ~200,000 nodes, about 44 MB of C. A
     * budget on the wrong quantity is not a smaller version of the right one.
     *
     * THE RULE: build the island only where its emitted size is NOT LARGER
     * than the chain's for the same subtree. Both sides are estimated from the
     * analysis in the same unit, with MEASURED per-node constants (see their
     * limits.def rows), so the comparison is between two emissions rather than
     * against an absolute ceiling — which is what makes it hold at every cap,
     * including a raised one.
     *
     * WHY A FACTOR AND NOT "NOT LARGER", which is what the finding asked for.
     * The island's emitted program is LARGER than the chain's on every narrow
     * shape — its value there is SPEED, not size (report §12: 0.140-0.175
     * island/chain ns) — so "not larger" declines the entire population the Q4
     * knee was just ruled to keep. MEASURED program-region ratios, island over
     * chain, with the rule disabled:
     *
     *   KEEP    cat|dog|cow 1.10   abcdefghij|... 1.12   foo|bar 1.23
     *           thin|think|thinker|thinking 1.45   w-64 0.97   s-256 0.85
     *   DECLINE ((?:aa|bb)x4|zzz) 3.06   x6 8.78   x8 27.65
     *           the census's own worst two 31.67 and 146.95
     *
     * THE ESTIMATOR'S OWN RATIO is what the rule compares, and it errs HIGH on
     * narrow shapes (`abcdefghij|...` estimates 2.57 against a real 1.12) and
     * tracks at the extremes (145.91 against 146.95). Its populations separate
     * at 2.60 against 4.02, so the factor is 2: inside that gap, and validated
     * against the census rather than argued.
     *
     * WHAT FACTOR 2 COSTS, stated because it is a real loss: `(?:abcd|abc|ab|a)z`
     * (estimate 2.34, real 1.66) declines. Its own hand-twin cell measured
     * 1.001 — a wash — so nothing measured is given up, and 66% of growth is
     * avoided. Factor 3 keeps it and takes the census's max artifact growth
     * from 1.03x to 1.18x, which is the trade that was made and refused.
     *
     * IT CAN ONLY DECLINE, so it costs no answer and needs no timing: a
     * declined alternation is emitted by `vm_alt` exactly as before. */
    {
        /* NODES **PLUS TRY SITES**, and the second term is not a refinement —
         * it is where the estimator was WRONG. A trie node and a candidate try
         * site cost about the same emitted bytes, and with EMPTY alternatives
         * in the cross product the try sites outnumber the nodes by two orders
         * of magnitude: the census's worst pattern builds a **12-node** trie
         * with **3,404 try sites**. A nodes-only estimate saw a 12-node trie,
         * admitted it, and emitted 682,000 bytes of program. Fitted on three
         * such shapes plus the narrow and wide populations, `(nodes + try
         * sites) x 180` tracks the measured program within 10% across four
         * orders of magnitude, always erring LOW by a few percent — which the
         * factor below absorbs. */
        const long long isl_bytes   = ((long long)t->nnd + t->trysites)
                                      * VM_ISL_BYTES_PER_NODE;
        const long long chain_nodes = vm_isl_subtree_nodes(v, a, false);
        const long long chain_bytes = chain_nodes * VM_ISL_BYTES_PER_CHAIN_NODE;
        t->est_isl = isl_bytes;
        t->est_chain = chain_bytes;
        /* THE FACTOR READS THE CHAIN BEFORE RULE M'S FOLDS (review r5
         * altcode EMIT-3; `vm_isl_subtree_nodes`), the reading the island's
         * words come from, so a fold the island reads through cannot flip
         * it. The cap guard below and `est_chain` (the artifact-wide
         * verdict's sum, the listing) keep the emitted count: their question
         * is what the chain would really emit against an absolute cap. */
        const long long chain_unfolded_bytes =
            vm_isl_subtree_nodes(v, a, true) * VM_ISL_BYTES_PER_CHAIN_NODE;
        if (isl_bytes > chain_unfolded_bytes * VM_ISL_SIZE_FACTOR) return false;

        /* THE CAP GUARD, and the factor alone does NOT imply it. The factor
         * bounds the island RELATIVE to the chain; acceptance is bounded by an
         * ABSOLUTE cap. A chain estimated at 300 KB and an island at 550 KB is
         * comfortably inside a factor of 2 and is REFUSED by
         * `PCREC_MAX_VM_EMIT_CODE_BYTES` where the chain compiles — the same
         * acceptance regression the factor was added to prevent, arriving
         * through the one door it does not cover. So the rule carries both:
         * relative, and then absolute.
         *
         * THE THRESHOLD IS THE CAP TIMES 0.9, AND THE ESTIMATE'S ERROR IS
         * SHAPE-DEPENDENT RATHER THAN ONE-SIDED — which is worth stating
         * plainly, because an earlier draft of this comment claimed it "errs
         * low every time" and the witness search refuted that within the hour.
         * On the cross-product shapes it was fitted against it reads 7-10%
         * UNDER the measured program (614,880 against 681,974; 135,180 against
         * 148,446; 94,140 against 100,719). On a wide set of SHORT words with
         * prefix extensions it reads ~48% OVER (659,160 against a measured
         * 445,269). So the 0.9 is a margin against the LOW direction, where
         * being wrong costs the caller a pattern; where the estimate runs high
         * the guard simply fires early and costs speed on a pattern that still
         * compiles. Both errors are absorbed in the direction that keeps
         * acceptance, which is the only property this guard exists to
         * protect.
         *
         * The `chain_bytes <=` conjunct is what keeps this a claim about the
         * AXIS rather than a second size cap: where the CHAIN would also cross
         * the cap, the artifact is oversized whatever this emitter chooses,
         * and the refusal is not the island's doing. */
        {
            const long long cap_guard =
                (long long)PCREC_MAX_VM_EMIT_CODE_BYTES * 9 / 10;
            /* THE TWO SIDES TAKE DIFFERENT THRESHOLDS, and that asymmetry is
             * the point. The ISLAND side is discounted (0.9) because an
             * estimate that just clears the cap may describe a program that
             * does not. The CHAIN side is compared against the FULL cap,
             * because its question is "would the chain be refused too" and a
             * discounted threshold answers YES too readily — which switches
             * the guard OFF exactly where it is needed. Measured: at a 1,360-
             * word ladder the chain estimates 471,811 and really emits
             * 485,728, so a 0.9 threshold called it over-cap, declined to act,
             * and let the artifact be refused at 500,000+. */
            if (isl_bytes > cap_guard
                && chain_bytes <= (long long)PCREC_MAX_VM_EMIT_CODE_BYTES)
                return false;
        }
    }
    /* AND THE ARTIFACT-WIDE VERDICT, computed once in the pre-pass and read
     * here by every caller (see `Vm.isl_over_cap`). A pattern whose islands
     * COLLECTIVELY cross the cap while its chains do not takes none of them:
     * declining all is coarse, but it is deterministic, identical across the
     * three readers, and it restores the one property that matters — pcrec
     * accepts what it accepted. */
    if (v->isl_over_cap) return false;
    {
    }
    return true;
}

/* `vm_isl_try`, giving back the arena of a DECLINED analysis: the word list and
 * the trie of an alternation that stays a chain, up to `VM_ISL_MAX_WORDS`
 * words, are asked for again at every emitted copy, and kept they were
 * gigabytes (K208). Nothing the analysis allocates outlives it but the trie of
 * an accepted island, which its caller emits from, in text of its size. */
static bool vm_isl_build(Vm *v, VmIsl *t, const Ast *a)
{
    ABlock *blk;
    size_t used;
    pcrec_arena_top(&v->cx->arena, &blk, &used);
    const bool island = vm_isl_try(v, t, a);
    if (!island) pcrec_arena_release_to(&v->cx->arena, blk, used);
    return island;
}

/* The candidate list at node `x`: every accept on the root..x path, ASCENDING
 * ORIGINAL INDEX. Written into `out` (which the caller sized at
 * `nd[x].npath`), by walking UP to the root and inserting each node's
 * already-ascending accept list into the right place — an insertion sort over
 * a list the census measured at length 1 for the overwhelming majority and
 * never longer than 4. */
static void vm_isl_cands(VmIsl *t, int x, VmIslAcc *out)
{
    int n = 0;
    for (int y = x; y >= 0; y = t->nd[y].parent) {
        for (int a = t->nd[y].acc; a >= 0; a = t->acc[a].next) {
            int i = n++;
            while (i > 0 && out[i - 1].idx > t->acc[a].idx) {
                out[i] = out[i - 1];
                i--;
            }
            out[i] = t->acc[a];
        }
    }
}

/* Where a node's walk goes when no child matches the subject byte (or the
 * subject ran out): its chain, or the fail label. Every exit from the island's
 * forward walk is one of these, which is why the WORK CHARGE for the bytes the
 * walk examined is written here and nowhere else. */
static void vm_isl_die(Vm *v, VmIsl *t, int x)
{
    if (t->nd[x].depth > 0) {
        vm_work(v, vm_rolef(v, "%d", t->nd[x].depth),
                "work charge: alternation-island trie bytes examined on this "
                "path, which the fail label never sees");
    }
    if (t->nd[x].chain < 0) vm_fail(v);
    else                    vm_goto(v, t->nd[t->nd[x].chain].chainlbl);
}

/* [MEMFN] M1b the VMRUN site (docs/design/memfn/integration.md §15.6,
 * §R4.8): the literal run `run[0..len)` at `off` bytes past `scan_position`,
 * one kit expression behind pcrec's own bounds guard (VERIFY / EXPR / BOOL,
 * `guard_by_caller`; `empty` EXCLUDED, Q-M1b-5; a BOOL is never read as a
 * position). The VM never passes a mask. */
static mf_site *vm_run_site(Vm *v, const unsigned char *run, int len, int off)
{
    mf_site *s = pcrec_memfn_site(v->cx, DELEG_VMRUN);
    s->body = MF_BODY_ONESHOT;          /* R-23 */
    s->form = MF_FORM_EXPR;
    s->op = MF_OP_VERIFY;
    s->handoff = MF_H_BOOL;
    s->empty = MF_EMPTY_EXCLUDED;
    s->guard_by_caller = 1;
    s->use = MF_USE_DISCARD;
    s->pred.nterm = 1;
    s->pred.need = MF_REQUIRED;
    pcrec_memfn_term_run(&s->pred.term[0], off, run, NULL, len, MF_REQUIRED);
    return s;
}

/* Appends to `f` the compare of the literal run `run[0..len)` at `subject +
 * scan_position + off`, a kit piece rendered by the kit (memfn/src/runcmp.c)
 * when its record is: the expression the two literal-run callers (`vm_lit`,
 * `vm_isl_emit`) conjoin after their bounds guard. Its word-load helpers are
 * recorded on the attempt's art and declared by the prologue
 * (`pcrec_emit_prologue`), which is written after the body. The hooks' use
 * record is arena-owned: the piece is rendered after this returns. */
static void vm_run_compare(Vm *v, VmFrag *f, const unsigned char *run, int len,
                           int off)
{
    mf_site *s = vm_run_site(v, run, len, off);
    PcrecMfU *u = pcrec_arena_alloc(&v->cx->arena, sizeof *u);
    *u = (PcrecMfU){ v->cx, s, NULL, NULL };
    mf_hooks h = {
        .s = "subject", .n = "subject_length", .lo = "scan_position",
        .comment_tier = PCREC_CMT_NONESSENTIAL, .u = u,
    };
    pcrec_memfn_check_use(v->cx, s, false);
    pcrec_vm_frag_kit(v->sb, f, DELEG_VMRUN, s, &h);
}

/* Emits the alternation-island trie `t` (already BUILT by `vm_isl_build`,
 * which does no emission at all): one dispatch state per trie node,
 * iteratively over an explicit stack rather than recursively (the trie can
 * be as deep as the alternation's shared-prefix run), each node charging
 * the work budget per trie byte examined. The root takes the caller's own
 * `entry` — the island IS the alternation's entry point — and every
 * accepting node gets its own `chainlbl` to jump to on a completed match. */
static void vm_isl_emit(Vm *v, VmIsl *t, int entry, int next)
{
    /* Labels first, so a node's dispatch can `goto` a child emitted later.
     * The ROOT takes the caller's `entry` — the island IS the alternation's
     * entry point, not a region reached from one. */
    t->nd[0].lbl = entry;
    /* [OPT-LITSCAN] S2a a node INSIDE a literal run — no accept, one child,
     * and a one-child parent — is compared by its parent's run compare and
     * is never emitted, so it takes no label. */
    bool *inrun = pcrec_arena_alloc(&v->cx->arena, (size_t)t->nnd * sizeof *inrun);
    const bool runs = !pcrec_opt_has(v->cx->opt, PCREC_NO_LIT_RUN);
    for (int x = 1; x < t->nnd; x++)
        inrun[x] = runs && t->nd[x].nacc == 0 && t->nd[x].nkids == 1
                && t->nd[t->nd[x].parent].nkids == 1;
    for (int x = 1; x < t->nnd; x++)
        if (!inrun[x]) t->nd[x].lbl = vm_label(v);
    for (int x = 0; x < t->nnd; x++)
        if (t->nd[x].nacc) t->nd[x].chainlbl = vm_label(v);

    int *stk = pcrec_arena_alloc(&v->cx->arena, (size_t)t->nnd * sizeof *stk);
    int sp = 0;
    stk[sp++] = 0;
    while (sp) {
        int x = stk[--sp];
        const VmIslNode *n = &t->nd[x];

        /* The emitted-node budget, charged per TRIE node. NOTE what this can
         * and cannot bound (panel r53, S1): `PCREC_MAX_VM_NODES` is 131,072
         * while the 500,000-byte code cap binds at roughly 2,800 trie nodes at
         * the measured ~180 B/node — so this charge is ~47x too loose to ever
         * be what stops an oversized island, and the earlier wording here
         * ("the island's size is its node count") implied a bound it does not
         * provide. What bounds it is the island-vs-chain size rule in
         * `vm_isl_build`; this charge remains the emitter-wide node budget
         * every other site pays into. */
        vm_charge(v);

        /* A ROLE ON THE ROOT AND ON THE ACCEPT-BEARING NODES ONLY, and the
         * silence in between is a size decision measured rather than assumed.
         * `vm_lbl` writes the role as a line COMMENT beside the label, and an
         * island's node count is the pattern's: a 55-byte comment on each of
         * `w-256`'s ~3,000 interior nodes is ~165 KB of an artifact whose
         * whole emitted-size delta against the chain is 53 KB. An interior
         * node has nothing to say that its own emitted compare does not
         * already say; `vm_emit`'s A_CLASS arm passes NULL for the same
         * reason. The listing keeps every node either way — `vm_lbl` records
         * the VE_LABEL event whether or not there is a role to print. */
        if (x == 0)
            /* [ENG-ISL] THE LISTING'S OWN RECORD, written by the emitter that
             * writes the island — engine_m4.md S10's rule, and the reason the
             * ISLANDS section could say "honestly empty" for as long as it
             * did. `a` is the island's entry label and `b` its width, so the
             * section can name WHERE and HOW WIDE without re-walking the AST. */
            vm_ev(v, VE_ISLAND, entry, t->nbr,
                  vm_rolef(v, "alternation island: %d literal alternatives, "
                              "%d trie nodes, depth %d, %lld try site%s, "
                              "%lld resume point%s; size est %lld B vs the "
                              "chain's %lld B",
                           t->nbr, t->nnd, t->maxdepth,
                           t->trysites, t->trysites == 1 ? "" : "s",
                           t->pushes, t->pushes == 1 ? "" : "s",
                           t->est_isl, t->est_chain));
        vm_lbl(v, n->lbl, x == 0
               ? vm_rolef(v, "alternation island: trie dispatch over %d "
                             "literal alternatives", t->nbr)
               : n->nacc
               ? vm_rolef(v, "island: %d alternative%s end here (depth %d)",
                          n->nacc, n->nacc == 1 ? "" : "s", n->depth)
               : NULL);

        if (n->nkids == 1 && inrun[n->child]) {
            /* [OPT-LITSCAN] S2a THE ISLAND'S OWN RECOGNIZER, sharing only the
             * run compare (patfacts design §8.2 item 3; S4's, the kit's
             * since [MEMFN] M1b, `vm_run_compare`): the trie's single-child
             * chain from here to the first node that branches or accepts is
             * one literal run, compared at this node's depth in one bounds
             * check and one run compare. Its nodes charge the node budget
             * each, as the per-node compares did. A mismatch dies at
             * THIS node, which charges the work budget this node's depth:
             * the run is one compare, charged as one (docs/spec/limits.md
             * §3.1), and a run node has no accept, so this node's candidate
             * chain is every run node's. */
            int len = 0, c = n->child;
            while (inrun[c]) { len++; c = t->nd[c].child; }
            len++;
            unsigned char *run = pcrec_arena_alloc(&v->cx->arena, (size_t)len);
            for (int i = 0, y = n->child; i < len; i++, y = t->nd[y].child) {
                run[i] = t->nd[y].byte;
                if (i + 1 < len) vm_charge(v);
            }
            VmFrag cnd = pcrec_vm_frag_of(v->sb, vm_rolef(v, "scan_position + %d <= "
                                                    "subject_length && ", n->depth + len));
            vm_run_compare(v, &cnd, run, len, n->depth);
            v->nlitrun++;
            pcrec_vm_b_branch(v->sb, cnd, pcrec_vm_tgt_label(t->nd[c].lbl, false));
            vm_ev(v, VE_GOTO, t->nd[c].lbl, 0,
                  vm_rolef(v, "island: %d-byte literal run compare", len));
            vm_isl_die(v, t, x);
            stk[sp++] = c;
            continue;
        } else if (n->nkids == 1) {
            int c = n->child;
            pcrec_vm_b_branch(v->sb, pcrec_vm_frag_of(v->sb, vm_rolef(v,
                            "scan_position + %d < subject_length && "
                            "subject[scan_position + %d] == %d",
                            n->depth, n->depth, (int)t->nd[c].byte)),
                        pcrec_vm_tgt_label(t->nd[c].lbl, false));
            vm_ev(v, VE_GOTO, t->nd[c].lbl, 0, "island: single-child byte compare");
        } else if (n->nkids > 1) {
            VmCase *cs = pcrec_arena_alloc(&v->cx->arena, (size_t)n->nkids * sizeof *cs);
            int ncs = 0;
            for (int c = n->child; c >= 0; c = t->nd[c].sib) {
                cs[ncs++] = (VmCase){ (int)t->nd[c].byte, t->nd[c].lbl };
                vm_ev(v, VE_GOTO, t->nd[c].lbl, 0, "island: first-byte switch arm");
            }
            pcrec_vm_b_switch(v->sb, n->depth, cs, ncs);
        }
        vm_isl_die(v, t, x);

        for (int c = n->child; c >= 0; c = t->nd[c].sib) stk[sp++] = c;
    }

    /* THE CANDIDATE CHAINS. One per end node, tried in ascending original
     * index — `vm_alt`'s own resume order, computed at compile time. The push
     * comes BEFORE the `scan_position` advance so the frame records the
     * ALTERNATION'S entry position, which is exactly where the next candidate
     * has to start measuring from. */
    for (int x = 0; x < t->nnd; x++) {
        if (!t->nd[x].nacc) continue;
        int k = t->nd[x].npath;
        VmIslAcc *cand = pcrec_arena_alloc(&v->cx->arena, (size_t)k * sizeof *cand);
        vm_isl_cands(t, x, cand);
        int *lbl = pcrec_arena_alloc(&v->cx->arena, (size_t)k * sizeof *lbl);
        lbl[0] = t->nd[x].chainlbl;
        for (int j = 1; j < k; j++) lbl[j] = vm_label(v);
        for (int j = 0; j < k; j++) {
            vm_charge(v);
            vm_lbl(v, lbl[j],
                   vm_rolef(v, "island: branch %d of %d matched here (%d byte%s)"
                               "%s", cand[j].idx + 1, t->nbr, cand[j].len,
                            cand[j].len == 1 ? "" : "s",
                            j + 1 < k ? "; resume tries the next one that did"
                                      : "; the last candidate on this path"));
            if (j + 1 < k)
                vm_push(v, lbl[j + 1],
                        vm_rolef(v, "island: branch %d preferred; resume tries "
                                    "branch %d", cand[j].idx + 1,
                                 cand[j + 1].idx + 1));
            if (cand[j].len)
                pcrec_vm_b_seek(v->sb, VSK_ADVANCE, NULL, cand[j].len);
            vm_goto(v, next);
        }
    }
}

/* [ENG-ISL] the island first, and it is a SELECTION rather than a special
 * case: `vm_isl_build` either returns the trie for a flat alternation of
 * literal branches or declines (false), and a declined alternation falls
 * straight through to `vm_alt`'s chain unchanged — which is what makes
 * `--harness=no-alt-island` a byte-identity control on every pattern the predicate
 * declines. `v->nislands` is bumped HERE, in the call that emits, so
 * `<PREFIX>_VM_ALT_ISLANDS` cannot drift from the program text.
 *
 * ITS OWN FRAME ([DD-10], K146): the trie (`VmIsl`) is dead before `vm_alt`
 * recurses into its branches, so it must not sit in the frame every nesting
 * level of an alternation pays. */
static PCREC_OWN_FRAME bool vm_alt_island(Vm *v, int entry, const Ast *a,
                                          int next)
{
    VmIsl isl;
    if (!vm_isl_build(v, &isl, a)) return false;
    v->nislands++;
    vm_isl_emit(v, &isl, entry, next);
    return true;
}

/* Emits an alternation at label `entry` whose every branch continues to
 * `next`. `vm_alt_island` takes the flat literal alternations first (its
 * header says how that is a selection); otherwise this writes the CHAIN —
 * branch j+1's resume frame pushed just before branch j runs, so one frame is
 * live per alternation at any instant rather than one per untried branch. The
 * branch spine is walked iteratively (D10). */
static PCREC_OWN_FRAME void vm_alt(Vm *v, int entry, const Ast *a, int next)
{
    Ctx *cx = v->cx;
    const Ast **br;
    int nbr = vm_alt_flatten(cx, a, &br);

    if (vm_alt_island(v, entry, a, next)) return;

    int *bentry = pcrec_arena_alloc(&cx->arena, (size_t)nbr * sizeof(int));
    int *resume = pcrec_arena_alloc(&cx->arena, (size_t)nbr * sizeof(int));
    for (int j = 0; j < nbr; j++) bentry[j] = vm_label(v);
    resume[0] = entry;
    for (int j = 1; j < nbr; j++) resume[j] = vm_label(v);

    for (int j = 0; j < nbr; j++) {
        vm_lbl(v, resume[j], j == 0
               ? vm_rolef(v, "alternation entry (%d branches)", nbr)
               : vm_rolef(v, "alternation resume: try branch %d of %d",
                          j + 1, nbr));
        if (j + 1 < nbr)
            vm_push(v, resume[j + 1],
                    vm_rolef(v, "branch %d of %d preferred; resume tries "
                                "branch %d", j + 1, nbr, j + 2));
        vm_goto(v, bentry[j]);
    }
    for (int j = 0; j < nbr; j++) vm_emit(v, bentry[j], br[j], next);
}

/* The cursor rung's span scan as ONE in-loop ADVANCE site for any stride
 * ([MEMFN] R4h VMSPAN at 1, M6 VMSTRIDE above): the body's W per-position
 * classes `seq` (256-bit bitmaps), `more` the scan's bound proving the W
 * bytes readable (`bound`: the folded clamp's `lim_` or the subject end),
 * the cursor `<prefix>_span_cursor` stepped by W, each member pcrec's own
 * class test of its position (`vm_cls_test`'s text, `members[i]`), the
 * subject (the kit's own byte at offset i is subject[cursor + i], Q-R10-4),
 * and, where `cap` >= 0, the caller's `it_` (declared and read by pcrec's
 * text, 0 at the loop) capped at `cap` ITERATIONS (Q-R10-5): rmax for a
 * bounded possessive/greedy scan, rmin for the lazy arm's prefix; -1 is
 * unbounded. */
static PcrecAdvance vm_span_advance(Vm *v, const uint8_t (*seq)[32],
                                    int stride, const char *const *members,
                                    const char *bound, int cap)
{
    uint8_t *set = pcrec_arena_alloc(&v->cx->arena, 256 * (size_t)stride);
    for (int i = 0; i < stride; i++)
        for (int c = 0; c < 256; c++)
            set[256 * i + c] = (uint8_t)((seq[i][c >> 3] >> (c & 7)) & 1);
    const char *cur = vm_rolef(v, "%s_span_cursor", v->p);
    return (PcrecAdvance){
        .stride = stride, .set = set, .member = members, .subject = "subject",
        .more = vm_rolef(v, "%s + %d <= %s", cur, stride, bound),
        .peek = vm_rolef(v, "subject[%s + 0]", cur),
        .step = vm_rolef(v, "%s += %d", cur, stride), .cursor = cur,
        .count = cap >= 0 ? "it_" : NULL, .count_start = 0,
        .span = cap >= 0 ? (uint64_t)cap : MF_SPAN_UNBOUNDED,
        .indent = "        " };
}

/* Emits the bounded span-scan block that advances the cursor forward in fixed strides for as long as every position's class test holds.
 *
 * [EP2-E2] THE BOUNDED SPAN SCAN, emitted once for all three of
 * `vm_cursor_rep`'s arms: the possessive and greedy scans, and since [MEMFN]
 * R-12 the lazy arm's rmin prefix (VMLAZY, deleted: those iterations are
 * this same site, capped at rmin, then the rung's reach test).
 *
 * Produces the `{ … }` block that walks `<prefix>_span_cursor` forward in
 * `stride` steps for as long as each position's test (`members[i]`) holds.
 * The loop itself is the memfn kit's ([MEMFN] R4h/M6): ONE ADVANCE site,
 * DELEG_SITES row VMSPAN at stride 1 and VMSTRIDE above (a fact read, not a
 * cost: Q-R10-6), whose text the kit writes; the block, `it_`, `lim_`, the
 * cursor init and every member text stay pcrec's. `clamp` is the MRL amount when
 * the bound is the FOLDED window — the block then declares `lim_` itself and
 * bounds on it — or NULL for the unclamped `subject_length` form. The
 * declaration cannot be left to the caller: this helper opens the brace, and
 * `lim_` lives inside it.
 *
 * `cap` is the iteration cap (`it_` is declared only when `cap` >= 0; -1 is
 * unbounded). Reads `v->p`/`v->up`; writes one SPAN record.
 */
static void vm_emit_span_scan(Vm *v, const uint8_t (*seq)[32], int stride,
                              const char *const *members, const char *clamp, int cap)
{
    const char *bound = clamp ? "lim_" : "subject_length";
    PcrecAdvance sa = vm_span_advance(v, seq, stride, members, bound, cap);
    DelegSite id = stride == 1 ? DELEG_VMSPAN : DELEG_VMSTRIDE;
    mf_hooks h;
    mf_site *s = pcrec_memfn_advance_site(v->cx, id, &sa, &h);
    /* Built while `sa` (which the hooks may point into) is live: the record
     * renders at once. */
    pcrec_vm_b_span(v->sb, cap, clamp, stride, id, s, &h);
}

/* Emits the cursor rung's reach test: fail unless the cursor stands at least
 * `lo_off` (rmin blocks of W bytes) past the loop's entry, read from the
 * trailed low-water slot `low`. The greedy arm asks it at the continuation
 * (every retreat lands there); the lazy arm asks it once, after its rmin
 * prefix. */
static void vm_span_reach(Vm *v, int low, long long lo_off)
{
    pcrec_vm_b_branch(v->sb, pcrec_vm_frag_of(v->sb, vm_rolef(v, "(ptrdiff_t)%s_span_cursor < "
                                                   "slot_values[%d] + %lld", v->p, low, lo_off)),
                pcrec_vm_tgt_fail());
}

/* §2.5's cursor rung, with D44.1's capture extension.
 *
 * GREEDY: consume greedily to the furthest position, then push exactly ONE
 * resume frame recording the cursor. On BACKTRACK the engine decrements the
 * cursor by the stride and RE-PUSHES the same frame (same label, new pos)
 * before retrying the continuation — so a second backtrack into the loop has
 * somewhere to land, and the stack still holds never more than one live frame
 * for this loop even though the loop may be re-entered (furthest − low-water)
 * times across the whole match. Each re-push REPLACES the just-popped frame
 * rather than growing the stack (D44/R21 E-4's re-push discipline, written out
 * explicitly there because it had been left unshown).
 *
 * The cursor is a plain local; the resume frame's own `pos` field is its save
 * point. What the frame cannot carry is where the loop STARTED, which the
 * low-water test needs and which an OUTER backtrack must restore — a second
 * entry to the same loop at a different position would otherwise leave a stale
 * low-water mark behind for the first entry's frame to retreat against. That
 * is what the trailed low-water slot is for, and it is written once per loop
 * ENTRY, so the mechanism designed to avoid per-iteration trail entries does
 * not quietly reintroduce one.
 *
 * CAPTURES (D44.1): a deterministic body's group spans are computed FROM THE
 * CURSOR at the point the continuation is taken, not written per iteration —
 * `[cursor − stride + off, cursor − stride + off + len)` for a group at
 * relative offset `off`. The writes go AFTER the push, so the frame's own mark
 * rewinds them on every retreat and they never accumulate on the trail. */
static void vm_cursor_rep(Vm *v, int entry, const Ast *a, int next,
                          const uint8_t (*seq)[32], int stride,
                          const CapOff *caps, int ncaps, bool under_atomic)
{
    /* [ENG-BREP] A POSSESSIFIED span loop owes NOTHING but the scan: no resume
     * frame, no low-water slot and no trail entry of its own.
     *
     * The low-water slot exists so the RETREAT can tell "still above rmin"
     * from "exhausted", and it has to be a trailed slot rather than a local
     * because the frame that resumes the retreat may be popped long after the
     * loop was left. With no retreat there is no such reader — and `pos` is
     * still the loop's entry position at every point below, because the scan
     * writes only `<p>_cur` and `pos` is not assigned until the loop commits.
     * So the possessive path reads `pos` where the backtracking one reads
     * `slot_values[low]`, allocates no slot, and writes no trail entry. vm_cost_rep
     * and vm_count_slots carry the same branch; all three must agree or two
     * live loops share one slot. */
    const bool poss = vm_cuts(a, under_atomic);
    /* [M6.4.2] THE PREFERENCE PRECONDITION, CHECKED, and this rung is where
     * R31's N1 was FOUND: it satisfies CUT-EQUIVALENCE (it is frameless — no
     * slot, no labels, no push, so there is nothing a cut would remove) and
     * still answers the WRONG LANGUAGE on a lazy body. Cut-equivalence is a
     * claim about FRAMES only; the scan below is unconditionally MAXIMAL, and
     * `(?>a*?)b` on "aaab" is (3,4) in both oracles and (0,4) here. */
    if (poss && !a->u.rep.greedy && !a->u.rep.possessive)
        pcrec_ctx_fail(v->cx, 0,
                 "internal error: the cursor rung's possessive scan was given "
                 "a LAZY body with no section 2.2 verdict behind it. The scan is "
                 "unconditionally maximal, which that verdict is what "
                 "licenses (see the preference-collapse note below)");
    /* [ENG-BREP] a cursor loop NESTED in a revdet loop's forward scan writes no
     * captures either (v->nocap): the enclosing rung's backward walk recovers
     * this body's groups along with every other group in it, and a per-iteration
     * write here would reintroduce the trail growth the enclosing rung removed.
     * vm_cost_rep's cursor arm reads the same flag for the same number. */
    if (v->nocap) ncaps = 0;
    int low = poss ? -1 : vm_slot_low(v, v->nlow++);
    int retry = poss ? -1 : vm_label(v), again = poss ? -1 : vm_label(v);
    long long lo_off = (long long)a->u.rep.rmin * stride;
    /* The loop's entry position, spelled for whichever of the two it is. */
    const char *entrypos = poss ? "(ptrdiff_t)scan_position"
                                : vm_rolef(v, "slot_values[%d]", low);

    /* class ids first, so the pool is stable before any test is written */
    int *ci = pcrec_arena_alloc(&v->cx->arena, (size_t)stride * sizeof(int));
    for (int i = 0; i < stride; i++) ci[i] = vm_cls(v, seq[i]);

    /* The body's own inline test, written once and reused by both rungs. */
    /* Job-owned SCRATCH, not a local: this text stays live while the loop
     * below is emitted into the body, and a size-term ladder trial can longjmp
     * out of any of those appends (r42 S3 armed vmsb's abort; the battery's
     * LeakSanitizer axis found the local it orphaned). See Job.scr_test. */
    StrBuf *t = &v->cx->job->scr_test;
    t->len = 0; if (t->p) t->p[0] = 0;
    /* each position's class test: the span scan site's members */
    const char **members = pcrec_arena_alloc(&v->cx->arena,
                                             (size_t)stride * sizeof *members);
    for (int i = 0; i < stride; i++) {
        /* K38: was char byte[64] -- "subject[" + prefix + "_span_cursor + "
         * + digits + "]" exceeds 64 at the 60-char prefix maximum, and
         * truncated mid-suffix ("..._sp"), losing the closing ']'. Now
         * arena-owned, so there is no size here to widen a second time. */
        const char *byte = vm_rolef(v, "subject[%s_span_cursor + %d]", v->p, i);
        pcrec_sb_puts(t, " && (");
        size_t at = t->len;
        vm_cls_test(v, t, ci[i], byte);
        members[i] = vm_rolef(v, "%.*s", (int)(t->len - at), t->p + at);
        pcrec_sb_puts(t, ")");
    }
    const char *test = t->p ? t->p : "";

    const char *bounds = vm_bounds_text(v, a);
    /* The PREFERENCE disappears when the quantifier is possessified, and that
     * is the analysis's conclusion rather than a shortcut. On the exact-count
     * arm there is one exit, so top and bottom of §2.3's chain are the same
     * position. On the disjointness arm a greedy loop tops out by preference,
     * and a LAZY one is FORCED to the same top: at any non-maximal exit the
     * body could iterate again, so that byte is in FIRST(X), so by
     * disjointness the follow cannot begin there — and the lazy conjunct
     * (non-nullable remainder) is what rules out the match simply ENDING
     * there instead. Both preferences therefore land on the maximal exit,
     * which is what makes one emitted shape correct for both. */
    const char *rung = vm_rolef(v, "span-loop cursor %s, stride %d, %s%s",
                                bounds, stride,
                                a->u.rep.greedy ? "greedy" : "lazy",
                                poss ? ", POSSESSIFIED (no frame, no giveback)"
                                     : "");
    vm_lbl(v, entry, rung);
    /* [D46] this A_REP's own rung, reusing the SAME role text vm_lbl just
     * wrote — one description, two views (the PROGRAM section's label line
     * and the RUNGS section's per-quantifier entry), not two computations
     * of "what is this quantifier doing" that could disagree. */
    vm_rung_mark(v, entry, VM_RUNG_CURSOR, poss, rung);
    /* [M4.6d] THE BOUND THIS LOOP CARRIES. `v->fmin` is what must still be
     * consumed after the loop, so a cursor value `c` is viable only while
     * `CEIL - c >= fmin`. That is the whole of K23's fix at this rung: the
     * exemplar's inner span loop is asked for 90 bytes of follow at the first
     * replica, 80 at the second, and the clamp deletes ten of its eleven
     * choices at each one. */
    const long long mrl = v->mrl ? v->fmin : 0;
    vm_prune_mark(v, entry, v->mrl && (mrl > 0 || v->fdyn != NULL), rung);
    /* The loop's ENTRY position, trailed. Both rungs derive their bounds from
     * it: low-water is entry + stride*rmin, ceiling is entry + stride*rmax.
     * The possessive path reads `pos` for the same quantity and writes no
     * slot at all — see the note at the top of this function. */
    if (!poss)
        vm_set(v, low, "(ptrdiff_t)scan_position",
               "span-loop low-water mark (loop entry scan_position)");

    if (poss) {
        /* The scan, and then the commit. One straight line: consume to the
         * furthest position the bound allows, refuse if that is short of
         * rmin, publish the groups, take the continuation. Nothing here can
         * be resumed, which is the whole point — the emitted C contains no
         * label the loop could come back to. */
        vm_emit_span_scan(v, seq, stride, members, NULL, a->u.rep.rmax);
        /* [counter-K] THE FRAMELESS SCAN'S CHARGE, and this is the exact site
         * counterk_design.md §7.4 specifies: AFTER the scan loop and BEFORE the
         * rmin test. The scan has completed, `pos` is still the loop's entry
         * (the possessive path writes no low-water slot and never moves `pos`),
         * so the cursor delta IS the work done; after the rmin test the value
         * is consumed. Charging here rather than one line later is what makes a
         * scan that then FAILS the rmin test still pay for the bytes it read.
         *
         * Divided by the stride because the unit is an ITERATION, not a byte —
         * a compile-time constant division that folds away entirely at the
         * stride of 1 every measured shape has. Whether a wide-stride iteration
         * should cost proportionally more is a real question the measurement
         * does not answer (it swept stride-1 shapes only); iterations is what
         * §7.4 specifies and what its calibration identity is stated over, so
         * iterations is what ships. Recorded as a residual rather than decided
         * here. */
        {
            vm_work(v, vm_rolef(v, "((ptrdiff_t)(%s_span_cursor - %s)) / %d",
                                v->p, entrypos, stride),
                    "work charge: frameless scan iterations");
        }
        pcrec_vm_b_branch(v->sb, vm_condf(v, "(ptrdiff_t)%s_span_cursor < %s + %lld",
                                    v->p, entrypos, lo_off), pcrec_vm_tgt_fail());
        vm_ev(v, VE_NOTE, 0, 0,
              "fewer than rmin iterations: the loop cannot be satisfied");
        /* [M4.6d] MRL on the POSSESSIFIED arm is the TEST form, deliberately,
         * and this is the one place the choice is not simply "which shape the
         * rung wants".
         *
         * A possessified loop has exactly ONE exit position — that is what
         * the §2.2 verdict says — so if that position is doomed the whole
         * quantifier is, and one comparison says so. CLAMPING here would be a
         * different thing: it would move the loop to a SMALLER position and
         * then run the continuation from there, i.e. re-introduce the very
         * retreat possessification proved dead. Under a correct verdict that
         * position cannot match either and the clamp would be harmless; under
         * a subtly wrong one it would manufacture a match neither the
         * possessive nor the plain greedy semantics produces. MRL's soundness
         * must not come to depend on possessify's, so it does not. */
        {
            /* K38: was char cx[64] -- prefix + "_span_cursor" reaches 72
             * bytes at the 60-char prefix maximum, truncating to "..._sp". */
            vm_mrl_test(v, vm_rolef(v, "%s_span_cursor", v->p), mrl, -1,
                        "MRL: too few bytes remain after the loop's one exit "
                        "position for any accepting continuation");
        }
        if (ncaps) {
            pcrec_vm_b_guard(v->sb, VG_BRACED, vm_condf(v, "(ptrdiff_t)%s_span_cursor >= %s + %d",
                                                  v->p, entrypos, stride));
            for (int i = 0; i < ncaps; i++) {
                /* K38: the per-site size guess is gone entirely -- this was
                 * widened to PCREC_MAX_EMIT_NAME_LEN alongside the family
                 * above (from 96) and is now arena-owned, so the ONE buffer
                 * that was written twice is two independent fragments. */
                vm_set(v, 2 * caps[i].group,
                       vm_rolef(v, "(ptrdiff_t)(%s_span_cursor - %d)", v->p,
                                stride - caps[i].off),
                       vm_rolef(v, "group %d open, derived from the cursor",
                                caps[i].group));
                vm_set(v, 2 * caps[i].group + 1,
                       vm_rolef(v, "(ptrdiff_t)(%s_span_cursor - %d)", v->p,
                                stride - caps[i].off - caps[i].len),
                       vm_rolef(v, "group %d close, derived from the cursor",
                                caps[i].group));
            }
            pcrec_vm_b_guard_end(v->sb, VG_BRACED);
        }
        pcrec_vm_b_seek(v->sb, VSK_SPAN_COMMIT, NULL, 0);
        vm_goto(v, next);
        /* `t` is Job-owned scratch: nothing to free here (job_cleanup does). */
        return;
    }

    if (a->u.rep.greedy) {
        /* [M4.6d] THE CLAMP, FOLDED INTO THE SCAN'S OWN BOUND (§4.6). Two
         * separate wins from one expression, and they are different
         * quantities:
         *
         *  - STEPS. The cursor starts at the largest position an accepting
         *    continuation could use instead of at the largest position the
         *    body matches, so the doomed suffix of the retreat chain is never
         *    walked. That is the collapse: 10,621,636 -> 1 on the exemplar.
         *  - FORWARD WORK, which the step counter is structurally blind to.
         *    Applying the clamp AFTER the scan would still read every byte
         *    the scan can reach; folding it into the loop guard means the
         *    scan stops at the cap, and the measured proxy drops from 190 to
         *    100 — exactly one forward pass per accepting iteration, the
         *    floor.
         *
         * THE LATTICE (§4.1, R26 E1), AND WHAT ACTUALLY MAKES IT HOLD —
         * CREDIT THE FOLD, NOT THE ROUNDING. R26 E1's defect is an
         * OFF-LATTICE CURSOR: a value assigned to `<p>_cur` that the span loop
         * could never occupy, which poisons the whole retreat chain below it.
         * §4.1 answers it by rounding the cap down to `pos + W*k`, because
         * there the clamp ASSIGNS. Here it does not: the cap is the scan's own
         * LOOP BOUND, and `<p>_cur` starts at `pos` and only ever moves by
         * `W`. The largest value the loop can reach is therefore
         * `pos + W*floor((lim_ - pos)/W)` whether or not `lim_` was
         * pre-rounded — the bound is SELF-ROUNDING, and an off-lattice cursor
         * has no spelling in this emission at all.
         *
         * MEASURED, twice and from both directions: sabotage S60's first form
         * removed the rounding and came back UNDETECTED across a
         * 202,458-cell differential; the landing panel's soundness critic
         * independently removed it and got byte-identical answers at strides
         * 2 and 3. Convergent, from opposite ends.
         *
         * `<PREFIX>_MRL_CAP` KEEPS THE ROUNDING ANYWAY, and this is the one
         * thing to understand before deleting it as dead code. It is
         * DEFENCE-IN-DEPTH FOR A FUTURE UN-FOLDING: the day a site consumes
         * the cap by ASSIGNING it — a rung that picks a position rather than
         * bounding a loop, which §4.5 says the variable-length boundary-record
         * rung would — the rounding is what keeps that site sound, and it will
         * be there rather than needing to be rediscovered from R26 E1.
         * `run_mrl_tests.sh` cell 2 greps for the DIVISION so that this
         * deliberately-dead defence cannot be quietly removed by a refactor
         * that read "dead" as "deletable".
         *
         * WHAT IS LOAD-BEARING HERE IS THE GUARD ABOVE THE BLOCK. It is what
         * makes the subtraction inside `MRL_CAP` well-defined: a ceiling below
         * `pos + minrest` means no continuation is feasible from here at all,
         * which is a failure and not a clamp. Vacuous, the subtraction wraps,
         * `lim_` becomes enormous and the loop stops bounding the SUBJECT —
         * measured as an ASAN heap-buffer-overflow (sabotage S60's second
         * form, asserted structurally by `run_mrl_tests.sh` §2b).
         *
         * At W = 1 the rounding is the identity in any case. */
        const bool fold = vm_mrl_test(v, "scan_position", mrl, -1,
                                      "MRL: the continuation cannot fit from "
                                      "this loop's entry at all");
        vm_emit_span_scan(v, seq, stride, members,
                          fold ? vm_mrl_amt(v, mrl) : NULL, a->u.rep.rmax);
        if (fold)
            vm_ev(v, VE_NOTE, 0, 0,
                  "MRL: the clamp IS the scan's own bound, so the doomed suffix "
                  "is never scanned and never retreated over -- and the bound "
                  "is self-rounding, since the cursor only ever moves by W");
        vm_goto(v, retry);

        vm_lbl(v, retry, "span-loop: take the continuation at the cursor");
        vm_span_reach(v, low, lo_off);
        vm_ev(v, VE_NOTE, 0, 0, "below the low-water mark: exhausted");
    } else {
        /* LAZY: the shortest acceptable run first, extended one stride per
         * backtrack. Greedy vs lazy is which side is the fallthrough (S2.2
         * property 3) — here the CONTINUATION is, and the frame resumes the
         * extension, exactly mirroring the greedy rung's frame resuming the
         * retreat. Getting this wrong is not a performance difference: `(a*?)a`
         * on "aa" gives [0,2)/g1=[0,1) under a greedy scan where both oracles
         * give [0,1)/g1=[0,0). */
        /* The rmin prefix: the rung's mandatory iterations, spelled as the
         * other two arms spell theirs -- the span scan capped at rmin
         * iterations, then the reach test ([MEMFN] R-12, r12scope_report.md
         * §1.3: "reached rmin" is "the cursor stands at entry + rmin*W", the
         * scan stopping at the cap, at the first block a member rejects, or
         * where the subject ends). The scan block writes its own cursor
         * init; the bound is `subject_length`, since this arm folds no MRL
         * clamp (the MRL test sits at the retry label). */
        if (a->u.rep.rmin > 0) {
            vm_emit_span_scan(v, seq, stride, members, NULL, a->u.rep.rmin);
            vm_span_reach(v, low, lo_off);
        } else
            pcrec_vm_b_span_init(v->sb);
        vm_goto(v, retry);

        vm_lbl(v, retry, "span-loop: take the continuation at the cursor");
        /* [M4.6d] THE LAZY MIRROR, and it needs NO LATTICE ROUNDING (§2.7,
         * R26 V7). A lazy cursor walks UP from the minimum, so the bound caps
         * how far the ascent may go rather than choosing a starting maximum —
         * it TESTS a cursor that is already on the lattice by construction
         * (it started at `pos + rmin*W` and has only ever been incremented by
         * `W`). Copying the greedy expression here would give the same answer
         * and pay for a division it does not need.
         *
         * Placed at the shared continuation label rather than at the
         * extension: every ascent passes through here, and the cursor only
         * ever GROWS, so one doomed arrival means every later one is doomed
         * too and the whole remaining ascent is cut by this one comparison. */
        {
            /* K38: same family as the possessive arm's cx above -- was 64. */
            vm_mrl_test(v, vm_rolef(v, "%s_span_cursor", v->p), mrl, -1,
                        "MRL: the ascent has passed the last position an "
                        "accepting continuation could attempt_position from");
        }
    }

    {
        /* K38: was char cur[64] -- identical overflow to cx above. */
        vm_push_at(v, again, VPOS_SPAN, 0, a->u.rep.greedy
                   ? "shorter run is the resume (retreat one stride)"
                   : "longer run is the resume (extend one stride)");
    }
    if (ncaps) {
        /* Only a loop that ran at least once wrote its groups. Below that the
         * previous value stands, which is what `(a)*` matching zero times must
         * report — and, inside an enclosing loop, is what makes a failed final
         * iteration restore group k to the value the SUCCESSFUL earlier
         * iteration left rather than to unset (S3.2). */
        pcrec_vm_b_guard(v->sb, VG_BRACED, vm_condf(v, "(ptrdiff_t)%s_span_cursor >= "
                                              "slot_values[%d] + %d", v->p, low, stride));
        for (int i = 0; i < ncaps; i++) {
            /* K38: widened alongside the family above (was 96); arena-owned
             * now, so the twice-written buffer is two fragments. */
            vm_set(v, 2 * caps[i].group,
                   vm_rolef(v, "(ptrdiff_t)(%s_span_cursor - %d)", v->p,
                            stride - caps[i].off),
                   vm_rolef(v, "group %d open, derived from the cursor "
                               "(D44.1: not written per iteration)",
                            caps[i].group));
            vm_set(v, 2 * caps[i].group + 1,
                   vm_rolef(v, "(ptrdiff_t)(%s_span_cursor - %d)", v->p,
                            stride - caps[i].off - caps[i].len),
                   vm_rolef(v, "group %d close, derived from the cursor",
                            caps[i].group));
        }
        pcrec_vm_b_guard_end(v->sb, VG_BRACED);
    }
    pcrec_vm_b_seek(v->sb, VSK_SPAN_COMMIT, NULL, 0);
    vm_goto(v, next);

    vm_lbl(v, again, a->u.rep.greedy ? "span-loop retreat (resumed from the frame)"
                               : "span-loop extend (resumed from the frame)");
    /* the fail label restored pos from this frame, i.e. to the cursor value
     * the push recorded — so the retreat/extension needs no save slot */
    pcrec_vm_b_span_move(v->sb, VSM_SEED, 0);
    if (a->u.rep.greedy) {
        pcrec_vm_b_branch(v->sb, vm_condf(v, "(ptrdiff_t)%s_span_cursor < slot_values[%d] + %lld + %d",
                                    v->p, low, lo_off, stride), pcrec_vm_tgt_fail());
        pcrec_vm_b_span_move(v->sb, VSM_BACK, stride);
    } else {
        if (a->u.rep.rmax >= 0)
            pcrec_vm_b_branch(v->sb, vm_condf(v, "(ptrdiff_t)%s_span_cursor >= slot_values[%d] + %lld",
                                        v->p, low, (long long)a->u.rep.rmax * stride),
                        pcrec_vm_tgt_fail());
        pcrec_vm_b_branch(v->sb, vm_condf(v, "!(%s_span_cursor + %d <= subject_length%s)",
                                    v->p, stride, test), pcrec_vm_tgt_fail());
        pcrec_vm_b_span_move(v->sb, VSM_FWD, stride);
    }
    vm_goto(v, retry);
    /* `t` is Job-owned scratch: nothing to free here (job_cleanup does). */
}

/* Nested optional chain for a bounded repeat: `X{0,3}` is `(X(X(X)?)?)?`,
 * NESTED and not chained. The two accept the same language and differ in
 * BACKTRACK PREFERENCE — with chained optionals a later copy's alternation
 * choice outranks an earlier copy's, so lazy bounded repeats pick the wrong
 * span. nfa.c's A_REP arm carries the measurement that found this
 * (`(?:ab|a){0,2}?b` on "abab" gave [0,2) where PCRE2 and python give [0,4)),
 * and the VM must make the same choice for the same reason. */
static void vm_opt_chain(Vm *v, int entry, const Ast *body, int count,
                         int next, bool greedy, long long bw)
{
    if (count <= 0) {
        vm_lbl(v, entry, "bounded repeat: all optional copies exhausted");
        vm_goto(v, next);
        return;
    }
    int bentry = vm_label(v), other = vm_label(v), inner = vm_label(v);
    vm_lbl(v, entry, vm_rolef(v, "optional copy (%d remaining), %s",
                              count, greedy ? "greedy" : "lazy"));
    /* [M4.6d] CUT BEFORE PUSH, in the literal sense the design names it. If
     * one more iteration plus everything after the loop cannot fit in what
     * remains, the BODY branch has no accepting leaf — so the skip is the
     * only survivor and the frame that would have offered the other branch is
     * never pushed.
     *
     * ONE test covers the whole rest of the chain: every later copy is
     * entered at this same position with this same minrest, so a doomed copy
     * here means a doomed copy at every level below, and jumping straight to
     * `next` skips them all. That is also why the emitted answer is the same
     * for both preferences — `next` is the greedy fallback and the lazy
     * fallthrough alike, which is §2.8's preference-blindness showing up as
     * one line of code instead of two. */
    vm_mrl_test(v, "scan_position", pcrec_vm_fadd(bw, v->fmin), next,
                "MRL: no room for another iteration and the follow -- take "
                "the skip, push nothing");
    if (greedy) {
        vm_push(v, other, "body preferred; resume SKIPS this copy");
        vm_goto(v, bentry);
    } else {
        vm_push(v, other, "skip preferred; resume TAKES this copy");
        vm_goto(v, next);
    }
    vm_lbl(v, other, greedy ? "optional copy: the skip"
                            : "optional copy: the body");
    vm_goto(v, greedy ? next : bentry);
    /* The copy's own follow is the loop's follow: what comes after THIS copy
     * is a chain of OPTIONAL copies (minimum width 0) and then the
     * continuation. Nothing to add, which is why this reads as an inherit. */
    vm_emit(v, bentry, body, inner);
    vm_opt_chain(v, inner, body, count - 1, next, greedy, bw);
}

/* Emits the possessified frames rung for a BOUNDED optional tail (`X{m,n}`'s copies after its mandatory prefix), one loop frame live at a time.
 *
 * [ENG-BREP] The possessified frames rung, bounded: `X{m,n}` after its `m`
 * mandatory copies, with `count` optional copies left to run.
 *
 * The shape, and why it is not simply vm_opt_chain minus the pushes. In this
 * VM a frame serves TWO purposes at an optional copy — resume when the
 * CONTINUATION fails (retreat into the loop), and resume when the BODY fails
 * (this copy cannot run, so exit the loop). Possessification kills the first
 * and leaves the second completely alive: `(?:a|bc){0,4}d` still has to notice
 * that neither branch matches and leave the loop. Deleting the push would
 * break that, which is why this is a different emission rather than a smaller
 * one.
 *
 * So exactly ONE loop frame is live at a time, whatever the count:
 *
 *     Lj:  CUT(mark)          <- the previous copy is committed; its frames,
 *                                and its body's, are dead by the verdict
 *          PUSH(exit, pos)    <- the only loop frame: if this copy's body
 *                                fails, resume here with pos back at the
 *                                start of the copy that failed
 *          <body>  -> L(j+1)
 *     L(count+1): CUT(mark); goto next     <- every copy taken
 *     exit:       goto next                <- the pop already restored pos,
 *                                             and left resume_depth exactly at mark
 *
 * The body's OWN frames are not disturbed while it runs, which matters: a
 * one-unambiguous body still needs them to FIND its match (`(?:a|bc)` on "bc"
 * tries `a` first and backtracks). One-unambiguity says at most one branch can
 * SUCCEED, not that the emitter guesses right — so the cut is at the copy
 * boundary, where the previous body has already succeeded, and never inside
 * one.
 *
 * The frame requirement is therefore `1 + body` instead of
 * `(n-m) * (1 + body)`, and it no longer depends on the count at all. That is
 * the §7 prediction about `rx_info`'s stamped ceiling, and vm_cost_rep carries
 * the matching arithmetic. */
static void vm_poss_chain(Vm *v, int entry, const Ast *body, int count,
                          int next, int mslot, long long bw, bool pref_ok)
{
    int exitl = vm_label(v);
    /* [M6.4.2] THE PREFERENCE PRECONDITION, CHECKED. This rung takes no
     * `greedy` parameter and never reads one — `vm_opt_chain` above does —
     * because :2053-2062 argues the PREFERENCE COLLAPSE as a §2.2 CONSEQUENCE:
     * under disjointness a greedy loop tops out by preference and a LAZY one
     * is FORCED to the same top, so one emitted shape is correct for both.
     *
     * SO THE LICENCE IS "GREEDY **OR** §2.2-PROVED", not "greedy". A lazy
     * quantifier with a POSITIVE verdict is legitimately possessified today —
     * measured on all six dispatch paths — and the collapse is sound there
     * BECAUSE the verdict holds. What has no licence is a cut that arrives
     * with NO verdict: a LIFTED user-written possessive over a lazy body,
     * where 7 of 8 eligible cells miscompile (`(?>a*?)b` on "aaab" is (3,4) in
     * both oracles and (0,4) through the lift). `vm_lifts` refuses those, and
     * this is the checked restatement — a precondition a new caller can
     * silently violate is the shape R31's E1 and N1 are both made of. */
    if (!pref_ok)
        pcrec_ctx_fail(v->cx, 0,
                 "internal error: the possessified bounded rung was given a "
                 "LAZY body with no section 2.2 verdict behind it. Its shape ignores "
                 "preference, which that verdict is what licenses");
    int cur = entry;

    for (int j = 0; j < count; j++) {
        int bentry = vm_label(v), after = vm_label(v);
        vm_lbl(v, cur, vm_rolef(v, "possessified optional copy (%d remaining)",
                                count - j));
        vm_cut(v, mslot,
               "cut: the previous copy is committed, its choice points are dead");
        /* [M4.6d] cut before push, on the possessive arm too. The one frame
         * this copy would push exists to notice that the body cannot run;
         * where MRL already knows it cannot, the frame is pure cost. */
        vm_mrl_test(v, "scan_position", pcrec_vm_fadd(bw, v->fmin), next,
                    "MRL: no room for another copy and the follow");
        vm_push_at(v, exitl, VPOS_CURSOR, 0,
                   "the loop's ONLY frame: this copy failing leaves the loop");
        vm_goto(v, bentry);
        vm_emit(v, bentry, body, after);
        cur = after;
    }

    vm_lbl(v, cur, "possessified repeat: every copy taken");
    vm_cut(v, mslot, "cut: the loop is complete and owns no live choice point");
    vm_goto(v, next);

    if (count > 0) {
        vm_lbl(v, exitl, "possessified repeat: a copy could not run -- exit "
                         "with the iterations that did");
        /* The pop restored `pos` to this copy's start AND left the resume
         * stack at exactly `mark`, because the frame it popped was the one
         * this loop pushed at that depth. Nothing to undo. */
        vm_goto(v, next);
    } else {
        /* X{m,m}: no optional copy, so nothing ever pushed `exitl`. The label
         * is still emitted so the listing's label set matches the artifact's
         * — vm_lbl is the only way to emit one, and a label the emitter
         * allocated but never wrote would break that correspondence. */
        vm_lbl(v, exitl, "possessified repeat: unreachable (exact count)");
        vm_goto(v, next);
    }
}

/* Emits the possessified frames rung for an UNBOUNDED tail (`X{m,}`), the bounded chain's sibling with a real loop instead of copies.
 *
 * [ENG-BREP] The possessified frames rung, UNBOUNDED (`X{m,}`). Same one-frame
 * discipline as the bounded chain, with the copies replaced by a real loop.
 *
 * NO EMPTY-ITERATION GUARD IS NEEDED, and that is structural rather than an
 * omission. §3.3's guard exists to stop a NULLABLE body iterating forever;
 * §2.2's rule refuses to possessify a nullable body at all, and the two
 * nullability predicates are the same function computed twice — src/opt/
 * possessify.c's Glushkov nullability (A_CLASS false, zero-width true, CAT
 * and, ALT or, REP `|| rmin == 0`, A_CAP transparent) is `pcrec_nullable` above,
 * arm for arm. So `a->u.rep.possessive` on an unbounded repeat implies
 * `!pcrec_nullable(a->l)`, every iteration consumes at least one byte, and the
 * loop terminates on the subject rather than on a guard. */
static void vm_poss_star(Vm *v, int entry, const Ast *body, int next, int mslot,
                         long long bw, bool pref_ok)
{
    int bentry = vm_label(v), bend = vm_label(v), exitl = vm_label(v);
    /* [M6.4.2] BOTH PRECONDITIONS, CHECKED rather than commented, because a
     * precondition a NEW CALLER can silently violate is the shape R31's E1 and
     * N1 are both made of.
     *
     * NULLABLE: the paragraph above says this rung needs no empty-iteration
     * guard because §2.2 refuses nullable bodies. `(?>(?:a*)*)b` is legal in
     * both oracles, HAS one, and routed here would push and cut at zero
     * consumption forever with no work charge to stop it — sabotage row S100,
     * whose expected result is a TIMEOUT (loud under D45, not a hang).
     *
     * LAZY: see vm_poss_chain's own check for why the licence is "greedy OR
     * §2.2-proved" rather than "greedy". */
    if (pcrec_nullable(body))
        pcrec_ctx_fail(v->cx, 0,
                 "internal error: the possessified unbounded rung was given a "
                 "NULLABLE body. It emits no empty-iteration guard, and that "
                 "is licensed by section 2.2 refusing such bodies -- not by anything "
                 "this rung does");
    if (!pref_ok)
        pcrec_ctx_fail(v->cx, 0,
                 "internal error: the possessified unbounded rung was given a "
                 "LAZY body with no section 2.2 verdict behind it; its shape ignores "
                 "preference, which that verdict is what licenses");

    vm_lbl(v, entry, "possessified unbounded repeat: one frame for the whole "
                     "loop, however many iterations run");
    vm_cut(v, mslot,
           "cut: the previous iteration is committed, its choice points are dead");
    /* [M4.6d] cut before push. Reached once per iteration, so this also
     * bounds the loop: the first position at which another iteration plus the
     * follow cannot fit ends the loop without a frame. */
    vm_mrl_test(v, "scan_position", pcrec_vm_fadd(bw, v->fmin), exitl,
                "MRL: no room for another iteration and the follow");
    vm_push_at(v, exitl, VPOS_CURSOR, 0,
               "the loop's ONLY frame: the iteration failing leaves the loop");
    vm_goto(v, bentry);

    vm_emit(v, bentry, body, bend);

    vm_lbl(v, bend, "possessified unbounded repeat: one iteration done");
    vm_goto(v, entry);

    vm_lbl(v, exitl, "possessified unbounded repeat: the exit");
    /* No cut here: the frame this loop pushed sat at depth `mark`, so popping
     * it left the stack there already, and the body's frames above it were
     * popped on the way. */
    vm_goto(v, next);
}

/* ---- [ENG-BREP] the REVERSE-DETERMINISTIC rung ---------------------------
 *
 * engine_m4.md §2.5's rung, between the cursor and the frames. Design and the
 * full derivation: docs/design/rungselect_impl/rungselect_design.md.
 *
 * ONE body copy instead of `rmax` of them. The emitted loop is a deterministic
 * FORWARD SCAN that counts iterations, ONE resume frame for the whole loop, and
 * a BACKWARD WALK over the reversed body that serves two jobs at once — it
 * finds the previous iteration boundary for a retreat, and it recovers §3.4's
 * last-iteration captures.
 *
 * THE BACKWARD WALK HAS NO CHOICE POINTS, and that is the rung's name made
 * concrete. src/opt/revdet.c only selects the rung when the REVERSED body is
 * one-unambiguous, so at an alternation the next byte decides the branch and
 * the walk dispatches on it instead of pushing a frame per branch. A failure
 * anywhere in a step is therefore final for that step, which is why every
 * failure edge below goes to ONE label (the walk's end) rather than to
 * `rx_fail`.
 *
 * IT NEVER TOUCHES `pos`. The walk is a DERIVATION, not a move: it runs on its
 * own cursor local, so the boundary the loop committed at is still `pos` when
 * the walk finishes and the continuation is taken. */
typedef struct {
    const char *cur;    /* the walk's own cursor local */
    const char *floor;  /* the loop's entry position, as a slot_values read */
    const char *ga;     /* the capture-recovery locals: spans */
    const char *gs;     /* ... and their seen flags */
    const char *ns;     /* the seen counter */
    const int  *grp;    /* body group numbers, in the dense index's order */
    int         ngrp;
    int         faill;  /* where any failure in a step lands */
    int         loop;   /* the revdet loop's index (its locals' `rv<loop>`) */
} Rev;

/* The DENSE index of capture group `capno` within the reversed body, or -1
 * when the group is not one of the body's — the position its span and
 * seen-flag locals occupy in `R->ga`/`R->gs`. Linear over `R->ngrp`, which is
 * one body's group count and not the pattern's. */
static int vm_rev_index(const Rev *R, int capno)
{
    for (int i = 0; i < R->ngrp; i++) if (R->grp[i] == capno) return i;
    return -1;
}

/* Emits `a`'s BACKWARD walk for the reverse-deterministic rung: one state
 * per node, testing the byte just before `R->cur` and decrementing it on
 * success, so `vm_revdet_rep` can recover a bounded repeat's per-iteration
 * captures after the fact instead of writing them on every forward step.
 * `R` carries the shared cursor/floor/fail-label names every arm reads.
 * Reversal is NOT emitted as the forward walk mirrored — a distinct
 * program, not a parameterisation (the second pass's own finding) — and
 * this function is reached only on a body `revdet.c`'s analysis already
 * approved as reversal-eligible. */
static void vm_rev_emit(Vm *v, int entry, const Ast *a, int next, const Rev *R)
{
    /* K38: was char byte[80] -- "subject[" + R->cur (a prefix + "_rv%d_cursor"
     * name, up to ~81 bytes at the 60-char prefix maximum) + " - 1]" exceeds
     * 80, truncating the closing bracket ("expected ']'" on the artifact). */
    vm_charge(v);
    const char *byte = vm_rolef(v, "subject[%s - 1]", R->cur);

    switch (a->k) {
    case A_CLASS: {
        /* [M5.0 stage 1] §2.5.1's AFTER row 9, third site — the BACKWARD walk.
         * `vm_cls` interns "the 32 bytes at this address", which is exactly the
         * read r54 E1 found: handed an interval list it would have interned its
         * first 32 bytes and emitted a class test for a set nobody wrote. It is
         * handed a rendered bitmap instead, and `pcrec_cls_bits` refuses a node
         * the lowering has not confined. */
        uint8_t bits[32];
        pcrec_cls_bits(v->cx, a, bits);
        int ci = vm_cls(v, bits);
        vm_lbl(v, entry, NULL);
        vm_ev(v, VE_CLASS, ci, next, "consumed BACKWARD");
        VmFrag cnd = vm_condf(v, "%s > %s && (", R->cur, R->floor);
        vm_cls_frag(v, &cnd, ci, byte);
        pcrec_vm_frag_text(v->sb, &cnd, ")");
        pcrec_vm_b_consume_back(v->sb, R->loop, cnd, next);
        vm_goto(v, R->faill);
        return;
    }
    case A_CAP: {
        /* §3.4's rule, delivered by the direction of travel. Going backward the
         * FIRST time a group is met is the LAST iteration that ENTERED it,
         * which is exactly the value PCRE2 reports — and exactly what the plan
         * row's constant-offset formula got wrong on 1,799 of 15,036 matches,
         * because a later iteration taking the other branch does not CLEAR a
         * group an earlier one wrote.
         *
         * The writes go to LOCALS, not through RX_SET. Two reasons and both are
         * load-bearing: the values must be published AFTER the loop's resume
         * frame is pushed (so a retreat rewinds them rather than accumulating
         * them, the cursor rung's own ordering rule), and a walk that wrote
         * through the trail would cost entries per ITERATION where publishing
         * costs them per GROUP.
         *
         * A partially-written group is harmless: `seen` is set only at the
         * group's left edge, i.e. only once the whole group has matched, so a
         * step that dies in the middle leaves a stale span nobody publishes. */
        int j = vm_rev_index(R, a->u.cap.no);
        int inner = vm_label(v), close = vm_label(v);
        vm_lbl(v, entry, vm_rolef(v, "group %d: its END, met first going backward",
                                  a->u.cap.no));
        if (j >= 0) {
            pcrec_vm_b_guard(v->sb, VG_INLINE, vm_condf(v, "!%s[%d]", R->gs, j));
            pcrec_vm_b_lset(v->sb, (VmLocal){ VL_GROUP_SPAN, R->loop, j, 1 }, VLO_ASSIGN,
                      vm_rolef(v, "(ptrdiff_t)%s", R->cur), 0, true);
            pcrec_vm_b_guard_end(v->sb, VG_INLINE);
        }
        vm_goto(v, inner);
        vm_rev_emit(v, inner, a->l, close, R);
        vm_lbl(v, close, vm_rolef(v, "group %d: its START -- the last iteration "
                                     "that entered it wins", a->u.cap.no));
        if (j >= 0) {
            pcrec_vm_b_guard(v->sb, VG_INLINE_BRACED, vm_condf(v, "!%s[%d]", R->gs, j));
            pcrec_vm_b_lset(v->sb, (VmLocal){ VL_GROUP_SPAN, R->loop, j, 0 }, VLO_ASSIGN,
                      vm_rolef(v, "(ptrdiff_t)%s", R->cur), 0, true);
            pcrec_vm_b_lset(v->sb, (VmLocal){ VL_GROUP_SEEN, R->loop, j, 0 }, VLO_ASSIGN,
                      "1", 0, true);
            pcrec_vm_b_lset(v->sb, (VmLocal){ VL_RV_GROUPS_SEEN, R->loop, 0, 0 }, VLO_INC,
                      NULL, 0, true);
            pcrec_vm_b_guard_end(v->sb, VG_INLINE_BRACED);
        }
        vm_goto(v, next);
        return;
    }
    case A_CAT: {
        /* The tree is ALREADY reversed (src/opt/revdet.c swapped every A_CAT's
         * children), so this walks it in the ordinary left-to-right way and the
         * reversal is not re-applied here. Spine flattened iteratively for
         * nfa.c's R-2 reason. */
        int nsp = 0;
        const Ast *t = a;
        while (t->k == A_CAT) { nsp++; t = t->l; }
        const Ast **rs = pcrec_arena_alloc(&v->cx->arena, (size_t)nsp * sizeof(Ast *));
        int i = nsp;
        t = a;
        while (t->k == A_CAT) { rs[--i] = t->r; t = t->l; }
        int cur = entry, nx = vm_label(v);
        vm_rev_emit(v, cur, t, nx, R);
        cur = nx;
        for (int j = 0; j < nsp; j++) {
            int after = (j + 1 == nsp) ? next : vm_label(v);
            vm_rev_emit(v, cur, rs[j], after, R);
            cur = after;
        }
        return;
    }
    case A_ALT: {
        /* THE BYTE DECIDES, so there is no frame here. Reverse one-unambiguity
         * makes the branches' first sets pairwise disjoint — checked directly
         * on this tree by src/opt/revdet.c's `rd_alt_disjoint`, at the place the
         * emitter depends on it rather than inherited from (U1) three functions
         * away — so at most one test below can succeed and a branch that fails
         * after being chosen has no alternative to try. */
        int nbr = 1;
        for (const Ast *t = a; t->k == A_ALT; t = t->l) nbr++;
        const Ast **br = pcrec_arena_alloc(&v->cx->arena, (size_t)nbr * sizeof(Ast *));
        int i = nbr;
        const Ast *t = a;
        while (t->k == A_ALT) { br[--i] = t->r; t = t->l; }
        br[0] = t;
        int *bentry = pcrec_arena_alloc(&v->cx->arena, (size_t)nbr * sizeof(int));
        for (int j = 0; j < nbr; j++) bentry[j] = vm_label(v);

        vm_lbl(v, entry, vm_rolef(v, "backward alternation (%d branches):"
                                     " the byte selects, no frame", nbr));
        pcrec_vm_b_branch(v->sb, vm_condf(v, "%s <= %s", R->cur, R->floor),
                    pcrec_vm_tgt_label(R->faill, false));
        for (int j = 0; j < nbr; j++) {
            uint8_t f[32];
            pcrec_revdet_first(v->cx, br[j], f);
            int ci = vm_cls(v, f);
            VmFrag cnd = pcrec_vm_frag();
            vm_cls_frag(v, &cnd, ci, byte);
            pcrec_vm_b_branch(v->sb, cnd, pcrec_vm_tgt_label(bentry[j], false));
        }
        vm_goto(v, R->faill);
        for (int j = 0; j < nbr; j++) vm_rev_emit(v, bentry[j], br[j], next, R);
        return;
    }
    case A_REP: {
        /* Only an EXACT count reaches here (revdet.c's shape scan declines
         * every other kind), and an exact count is literal replication, which
         * reverses to literal replication of the reversed sub-body. */
        int cur = entry;
        for (int i = 0; i < a->u.rep.rmin; i++) {
            int nx = (i + 1 == a->u.rep.rmin) ? next : vm_label(v);
            vm_rev_emit(v, cur, a->l, nx, R);
            cur = nx;
        }
        return;
    }
    /* [CLS-TREE] S3 (D-1): a reversed body is built above the encoding
     * lowering and cleared by it when the lowering would change it, so it
     * never holds a wide class; LOUD, because this arm would render its set. */
    case A_WCLASS:
        pcrec_wcls_misplaced(v->cx, "vm_rev_emit");
    /* [CLS-TREE] S3 (D-6): the `default:` that stood here became this full
     * enumeration, still falling to the hard error below. */
    case A_EMPTY: case A_EOL: case A_CTX:
    case A_GSTART: case A_KRESET: case A_BOOL: case A_ATOMIC: case A_LOOK:
    case A_BREF: case A_VAR: case A_CALL: case A_CALLOUT:
        /* [M6.6.2] RE-INSPECTED FOR `A_LOOK`, the fourth and last of design
         * §11's `default:`-carrying sites. SOUND AND LOUD: this falls to a
         * hard compile error rather than a silent accept, which is the right
         * outcome, because a lookaround reaching the BACKWARD WALK would mean
         * the reversed body contains one — a thing that has no meaning (design
         * §3.5 lowers even a lookbehind with a FORWARD body). It is now
         * doubly unreachable: `rd_shape` declines the body, and `rd_reverse`
         * raises its own named error before this walk is ever emitted.
         *
         * [DD-14] RE-INSPECTED BY HAND FOR `A_CALL` (design §4.4a site 7),
         * SOUND AND LOUD WITH NO ARM ADDED — and §4.4a records that this
         * default is REACHABLE IN A NEW WAY for this construct: a call can
         * carry a WHOLE SUBTREE into the backward walk rather than a single
         * node, because `u.call.body` names one. What keeps that a diagnostic
         * rather than a miscompile is the FIVE DECLINES in src/opt/revdet.c
         * (sites 14-18) — `rd_shape` refuses the body, so no reversed program
         * containing a call is ever built, and `rd_reverse` raises its own
         * named `A_CALL` error if one somehow is. The hard `pcrec_ctx_fail` below is
         * the third layer, and a silent accept here would emit a backward walk
         * that simply skipped the call. */
        break;
    }
    pcrec_ctx_fail(v->cx, 0, "internal error: bad AST node in the backward walk");
}

/* Emits the reverse-deterministic rung's forward scan for bounded repeat
 * `a`: ONE body copy that counts iterations without saving per-iteration
 * captures, followed (on exit) by `vm_rev_emit`'s backward walk over the
 * scanned span to recover the last iteration's slots from the RIGHT. What
 * distinguishes this from `vm_rep`'s frame-based emission is exactly that
 * trade — one forward pass plus a bounded backward recovery, instead of a
 * resume frame per iteration — and it is reached only when `revdet.c` has
 * already certified the body's forward AND reverse unique-iteration proof
 * (`Ast.u.rep.revbody` non-NULL). */
static void vm_revdet_rep(Vm *v, int entry, const Ast *a, int next,
                          bool under_atomic)
{
    const bool cuts = vm_cuts(a, under_atomic);
    const int loop = v->nrev++;
    const int se = vm_slot_rev(v, loop, 0);
    const int sl = vm_slot_rev(v, loop, 1);
    const int sh = vm_slot_rev(v, loop, 2);
    const bool move   = vm_rev_canmove(a, cuts);
    const bool greedy = a->u.rep.greedy;
    int grp[PCREC_MAX_REVDET_BODY_GROUPS];
    int ng = 0;
    vm_rev_caps(a->l, grp, &ng, PCREC_MAX_REVDET_BODY_GROUPS);
    /* The walk runs when something needs it: a GREEDY loop that can move needs
     * the previous boundary, and any loop with groups needs their values. A
     * lazy loop moves FORWARD, so it needs the walk only for captures. */
    const bool walk = (greedy && move) || ng > 0;

    /* One named scalar per field per loop, rather than one array of structs.
     * Not a style choice: the emitted matcher is built -Wall -Wextra -Werror,
     * and gcc cannot see through a computed-goto control flow well enough to
     * prove an array element is written before it is read, so the array form
     * failed -Wmaybe-uninitialized on four corpus patterns. A scalar carries
     * its own `= 0` at its declaration and the question does not arise. */
    /* K38: rv/cur were hand-sized 80/96, widened once to the shared
     * emitted-name size, and are now arena-owned -- the family of
     * prefix-plus-suffix buffers this file stopped hand-sizing one at a time
     * has stopped being buffers at all. `flr` carries no prefix and never had
     * the hazard; it goes with them because the three are one statement and
     * one idea, not because it was at risk. */
    const char *rv  = vm_rolef(v, "%s_rv%d", v->p, loop);
    const char *cur = vm_rolef(v, "%s_rv%d_cursor", v->p, loop);
    const char *flr = vm_rolef(v, "(size_t)slot_values[%d]", se);

    const char *bounds = vm_bounds_text(v, a);
    const char *role = vm_rolef(v, "reverse-deterministic rung %s, %s%s"
                                   " -- ONE body copy, no replication",
                                bounds, greedy ? "greedy" : "lazy",
                                !cuts ? ""
                                  : a->u.rep.possessive ? ", POSSESSIFIED"
                                                  : ", ATOMIC (a written cut)");

    int scanl = vm_label(v), bodyl = vm_label(v), bodyok = vm_label(v);
    int shortl = vm_label(v), fulll = vm_label(v), commitl = vm_label(v);
    int walkl = 0, revl = 0, wstepl = 0, wendl = 0, extl = 0, extbl = 0, extok = 0;
    if (walk) {
        walkl = vm_label(v); revl = vm_label(v);
        wstepl = vm_label(v); wendl = vm_label(v);
    }
    if (move && !greedy) {
        extl = vm_label(v); extbl = vm_label(v); extok = vm_label(v);
    }

    /* ---- entry ---------------------------------------------------------- */
    vm_lbl(v, entry, role);
    /* [M6.4.2] THE STAMP REPORTS WHAT WAS EMITTED, which for a LIFTED
     * possessive is the cutting shape. §6.4(c) of the design says the stamp
     * "stays exactly possessify's verdict" so that `--list-rungs` consumers
     * can keep reading it as the optimisation's own verdict; that sentence is
     * about `Ast.u.rep.possessive` (RULE 2, which holds — this module never writes
     * the field) and it does not survive the LIFT, which genuinely routes a
     * semantic possessive onto this rung. A STRATS of BACKTRACKING on an
     * artifact whose loop cuts is a D46 stamp that lies, and it is the exact
     * class of lie K29 was opened for. Reported as a deliberate deviation. */
    vm_rung_mark(v, entry, VM_RUNG_REVDET, cuts, role);
    /* [M4.6d] PREDICTION 6, answered. k23_design.md §4.5 and §13's prediction 6
     * expected this rung to need its own lattice argument and NOT to get it
     * from §4.1's division, because its iteration boundaries are recovered by
     * a BACKWARDS WALK rather than by arithmetic. Both halves are right, and
     * the consequence is the opposite of the one predicted: the argument is
     * re-made here, and it is SIMPLER than the cursor rung's, not harder.
     *
     * The cursor rung has to ROUND because it assigns — it picks a cursor
     * value out of a range and must land on `pos + W*k`. This rung never
     * assigns a boundary at all. Its FORWARD SCAN is itself the walk onto the
     * boundary set: every value `pos` takes during the scan is a boundary the
     * body actually matched, by construction. So the bound is applied by
     * STOPPING the walk one boundary early — the TEST form, at the scan's own
     * loop head, cutting before the frame is pushed — and the position it
     * stops at is a member of the choice set for exactly the reason `pos +
     * W*k` is one on the cursor rung. There is nothing to round, and the E1
     * class of bug (substituting a position the loop cannot occupy) is not
     * expressible here: no code path writes a boundary this rung did not
     * reach by matching the body.
     *
     * The retreat chain needs no bound of its own, and that is the second
     * half. It walks BACKWARDS from the committed boundary, so every position
     * it visits has MORE bytes remaining than the one the bound already
     * admitted — the whole chain below a viable commit is viable. Pruning it
     * would be dead code, which is why none is emitted.
     *
     * NOT the possessive arm's problem either: a possessified revdet loop
     * takes the same scan and the same stop, and the stop is a test rather
     * than a substitution, so vm_cursor_rep's possessive caution does not
     * arise here. */
    const long long F  = v->fmin;
    const long long bw = pcrec_minw(a->l);
    vm_prune_mark(v, entry,
                  v->mrl && (pcrec_vm_fadd(bw, F) > 0 || v->fdyn != NULL), role);
    vm_set(v, se, "(ptrdiff_t)scan_position",
           "revdet: the loop's entry position (the capture walk's floor)");
    if (a->u.rep.rmin == 0)
        vm_set(v, sl, "(ptrdiff_t)scan_position",
               "revdet: low-water = the entry, since rmin is 0");
    pcrec_vm_b_lset(v->sb, (VmLocal){ VL_RV_ITERATION, loop, 0, 0 }, VLO_ASSIGN, "0", 0, false);
    vm_goto(v, scanl);

    /* ---- the forward scan ------------------------------------------------
     * One body copy, run to the maximal boundary. The CUT at every iteration
     * boundary is what makes the resume stack O(1) in the iteration count, and
     * it is licensed by the forward unique-iteration property: once the body
     * has matched [p,q) there is no other way to match an iteration there, so
     * its internal choice points are provably dead. The cut is at a BOUNDARY
     * and never inside a body — a one-unambiguous body still needs its own
     * frames to FIND its match, which is vm_poss_chain's own recorded lesson. */
    vm_lbl(v, scanl, "revdet scan: try one more iteration");
    if (a->u.rep.rmax >= 0)
        pcrec_vm_b_branch(v->sb, vm_condf(v, "%s_iteration >= %dUL", rv, a->u.rep.rmax),
                    pcrec_vm_tgt_label(fulll, false));
    /* [M4.6d] the stop, and it goes to `shortl` rather than to `fulll` — which
     * is not cosmetic. `fulll` is reached from the rmax test above, where the
     * iteration count is known to have met rmin; an MRL stop can fire at ANY
     * count, so it must pass through the label that checks it. `shortl` is
     * also the resume label of the frame this test skips pushing, and
     * arriving there directly leaves exactly the state that frame's pop would
     * have restored: `pos` is this boundary either way, `it` is untouched, and
     * `run->resume_depth` is already at the depth the pop would have left it. */
    vm_mrl_test(v, "scan_position", pcrec_vm_fadd(bw, F), shortl,
                "MRL: no room for another iteration and the follow -- stop the "
                "scan on the boundary it is standing on");
    pcrec_vm_b_lset(v->sb, (VmLocal){ VL_RV_FRAME_MARK, loop, 0, 0 }, VLO_ASSIGN,
              "run->resume_depth", 0, false);
    vm_push_at(v, shortl, VPOS_CURSOR, 0,
               "this iteration cannot run -- leave the loop with the ones that did");
    vm_goto(v, bodyl);

    /* Capture writes SUPPRESSED for the whole forward body: they are what would
     * make the trail grow per iteration, and the backward walk recovers every
     * one of them from the committed span.
     *
     * [M4.6d] the body's follow-min is the LOOP's, not the loop's minus this
     * iteration: ONE body copy serves every iteration, so the only sound
     * constant is the weakest one — what must be consumed after the LAST
     * iteration. The rung's own scan-head test above is what recovers the
     * per-iteration strength a replicated rung gets from its copies. */
    v->nocap++;
    vm_emit_f(v, bodyl, a->l, bodyok, F);
    v->nocap--;

    vm_lbl(v, bodyok, "revdet scan: one iteration committed");
    /* [counter-K] THE SECOND SPELLING OF A CUT, and the one the step-charge
     * probe first reported a confident zero for. This is a cut — it discards
     * every frame the body pushed — and it is charged like one, even though it
     * never goes near the RX_CUT macro. */
    {
        /* K38: this was 192, then PCREC_MAX_EMIT_NAME_LEN + 64 -- widened
         * not because its real content grew but because gcc's
         * -Wformat-truncation sized `rv`'s worst case off ITS buffer
         * CAPACITY, so a destination had to cover a worst case nothing ever
         * produced. That whole second-order sizing problem is gone with the
         * buffers: an arena fragment has no capacity to propagate. */
        vm_work(v, vm_rolef(v, "(ptrdiff_t)run->resume_depth - (ptrdiff_t)%s_frame_mark", rv),
                "work charge: frames discarded by the revdet scan cut");
    }
    pcrec_vm_b_cut_local(v->sb, loop);
    vm_ev(v, VE_NOTE, 0, 0, "cut to the iteration's entry depth: a unique-iteration"
                            " body has no second parse of what just matched");
    pcrec_vm_b_lset(v->sb, (VmLocal){ VL_RV_ITERATION, loop, 0, 0 }, VLO_INC, NULL, 0, false);
    if (a->u.rep.rmin > 0) {
        pcrec_vm_b_guard(v->sb, VG_BRACED, vm_condf(v, "%s_iteration == %dUL", rv, a->u.rep.rmin));
        vm_set(v, sl, "(ptrdiff_t)scan_position",
               "revdet: low-water = the boundary after rmin iterations");
        pcrec_vm_b_guard_end(v->sb, VG_BRACED);
    }
    vm_goto(v, scanl);

    /* `it` is read HERE and never at the commit label, which a retreat re-enters
     * long after an outer backtrack may have re-entered the loop and reset it.
     * Everything the commit tests is a slot or `pos`. */
    vm_lbl(v, shortl, "revdet scan: the body could not run at this boundary");
    if (a->u.rep.rmin > 0)
        pcrec_vm_b_branch(v->sb, vm_condf(v, "%s_iteration < %dUL", rv, a->u.rep.rmin),
                    pcrec_vm_tgt_fail());
    vm_goto(v, fulll);

    vm_lbl(v, fulll, "revdet: the forward scan is complete");
    vm_set(v, sh, "(ptrdiff_t)scan_position",
           "revdet: the maximal boundary reached (the lazy extension's ceiling)");
    if (!greedy && move) {
        pcrec_vm_b_seek(v->sb, VSK_RESTORE, vm_rolef(v, "%d", sl), 0);
        vm_ev(v, VE_NOTE, 0, 0,
              "lazy: commit at the MINIMUM and extend on backtrack");
    }
    vm_goto(v, commitl);

    /* ---- commit ---------------------------------------------------------- */
    vm_lbl(v, commitl, "revdet: commit at this boundary");
    if (walk) {
        Rev R;
        /* K38: was char ga[64], gs[64], ns[64] -- "%s_revdet_group_span" and
         * "%s_revdet_group_seen" both reach 78 bytes at the 60-char prefix
         * maximum and truncated IDENTICALLY, to "..._re" (both names share
         * their first 18 suffix bytes), which is why the artifact's group-
         * span write and group-seen flag collapsed onto one wrong
         * identifier. ns ("%s_rv%d_groups_seen") truncated the same way. */
        const char *ga = vm_rolef(v, "%s_revdet_group_span", v->p);
        const char *gs = vm_rolef(v, "%s_revdet_group_seen", v->p);
        const char *ns = vm_rolef(v, "%s_rv%d_groups_seen", v->p, loop);
        R.cur = cur; R.floor = flr; R.ga = ga; R.gs = gs; R.ns = ns;
        R.grp = grp; R.ngrp = ng; R.faill = wendl; R.loop = loop;

        pcrec_vm_b_lset(v->sb, (VmLocal){ VL_RV_CURSOR, loop, 0, 0 }, VLO_ASSIGN,
                  "scan_position", 0, false);
        pcrec_vm_b_lset(v->sb, (VmLocal){ VL_RV_PREV, loop, 0, 0 }, VLO_ASSIGN, "-1", 0, false);
        if (ng) {
            pcrec_vm_b_lset(v->sb, (VmLocal){ VL_RV_GROUPS_SEEN, loop, 0, 0 }, VLO_ASSIGN,
                      "0", 0, false);
            pcrec_vm_b_lset(v->sb, (VmLocal){ VL_GROUP_SEEN, loop, 0, 0 }, VLO_ZERO, NULL, ng,
                      false);
        }
        vm_goto(v, walkl);

        vm_lbl(v, walkl, "revdet walk: one step back over the committed span");
        pcrec_vm_b_branch(v->sb, vm_condf(v, "%s <= %s", cur, flr), pcrec_vm_tgt_label(wendl, false));
        vm_goto(v, revl);
        vm_rev_emit(v, revl, a->u.rep.revbody, wstepl, &R);

        vm_lbl(v, wstepl, "revdet walk: landed on the previous boundary");
        pcrec_vm_b_guard(v->sb, VG_INLINE, vm_condf(v, "%s_prev_position < 0", rv));
        pcrec_vm_b_lset(v->sb, (VmLocal){ VL_RV_PREV, loop, 0, 0 }, VLO_ASSIGN,
                  vm_rolef(v, "(ptrdiff_t)%s", cur), 0, true);
        pcrec_vm_b_guard_end(v->sb, VG_INLINE);
        if (ng) {
            pcrec_vm_b_branch(v->sb, vm_condf(v, "%s_groups_seen >= %d", rv, ng),
                        pcrec_vm_tgt_label(wendl, false));
            vm_goto(v, walkl);
        } else {
            vm_ev(v, VE_NOTE, 0, 0,
                  "no group to witness: one step is all the retreat needs");
            vm_goto(v, wendl);
        }
        vm_lbl(v, wendl, "revdet walk: done (all groups witnessed, or the "
                         "loop's entry reached)");
    }

    /* The frame is pushed BEFORE the captures are published, so its trail mark
     * sits below them and every retreat rewinds the previous commit's values
     * instead of accumulating them (the cursor rung's own ordering rule). */
    if (move) {
        if (greedy) {
            /* K38: was 112, then PCREC_MAX_EMIT_NAME_LEN + 32 -- see the
             * scan-cut site above for the capacity-propagation reason, now
             * retired with the buffer. */
            pcrec_vm_b_guard(v->sb, VG_BRACED, vm_condf(v, "(ptrdiff_t)scan_position > "
                                                  "slot_values[%d] && %s_prev_position >= 0",
                                                  sl, rv));
            vm_push_at(v, commitl, VPOS_REVDET_PREV, loop,
                       "retreat: resume this very label with scan_position at the "
                       "PREVIOUS boundary, and re-derive from there");
            pcrec_vm_b_guard_end(v->sb, VG_BRACED);
        } else {
            pcrec_vm_b_guard(v->sb, VG_BRACED, vm_condf(v, "(ptrdiff_t)scan_position < "
                                                  "slot_values[%d]", sh));
            vm_push_at(v, extl, VPOS_CURSOR, 0,
                       "extend: one more iteration is the lazy resume");
            pcrec_vm_b_guard_end(v->sb, VG_BRACED);
        }
    }
    for (int j = 0; j < ng; j++) {
        /* K38: was char val[64] -- same "%s_revdet_group_span[...]" formula
         * as ga above (78+ bytes at the 60-char prefix maximum); this site's
         * truncated string is textually IDENTICAL to ga's own truncation,
         * which is why gcc's dedup ("each undeclared identifier is reported
         * only once") hid it as a distinct error during the repro. */
        pcrec_vm_b_guard(v->sb, VG_BRACED, vm_condf(v, "%s_revdet_group_seen[%d]", v->p, j));
        vm_set(v, 2 * grp[j], vm_rolef(v, "%s_revdet_group_span[%d][0]", v->p, j),
               vm_rolef(v, "group %d open, recovered by the backward walk",
                        grp[j]));
        vm_set(v, 2 * grp[j] + 1, vm_rolef(v, "%s_revdet_group_span[%d][1]", v->p, j),
               vm_rolef(v, "group %d close, recovered by the backward walk",
                        grp[j]));
        pcrec_vm_b_guard_end(v->sb, VG_BRACED);
    }
    vm_ev(v, VE_NOTE, 0, 0, "a group the walk never witnessed keeps its previous"
                            " value -- which is section 3.4's ZERO-ITERATION clause at"
                            " the boundary where the loop never ran");
    vm_goto(v, next);

    /* ---- the lazy extension --------------------------------------------- */
    if (move && !greedy) {
        vm_lbl(v, extl, "revdet: extend by one iteration (lazy resume)");
        /* [M4.6d] the lazy mirror of the scan-head stop. The extension only
         * ever moves FORWARD, so the first boundary at which another
         * iteration plus the follow cannot fit exhausts the whole ascent —
         * and unlike the scan's stop this one FAILS, because there is no
         * shorter alternative left to fall back to: the shorter ones were
         * already tried, which is what "lazy" means. */
        vm_mrl_test(v, "scan_position", pcrec_vm_fadd(bw, F), -1,
                    "MRL: the lazy ascent has nowhere left to go");
        pcrec_vm_b_lset(v->sb, (VmLocal){ VL_RV_FRAME_MARK, loop, 0, 0 }, VLO_ASSIGN,
                  "run->resume_depth", 0, false);
        vm_goto(v, extbl);
        v->nocap++;
        vm_emit_f(v, extbl, a->l, extok, F);
        v->nocap--;
        vm_lbl(v, extok, "revdet: the extra iteration matched");
        {
            /* K38: was 192, same reason as the scan-cut site above. */
            vm_work(v, vm_rolef(v, "(ptrdiff_t)run->resume_depth - (ptrdiff_t)%s_frame_mark", rv),
                    "work charge: frames discarded by the revdet "
                    "extra-iteration cut");
        }
        pcrec_vm_b_cut_local(v->sb, loop);
        vm_goto(v, commitl);
        /* The body FAILING here needs no frame of its own: the push above only
         * happens below `hi`, and below `hi` the chain guarantees a next
         * boundary — so a failure means this path is genuinely exhausted, which
         * is what falling through to rx_fail already means. */
    }
}

/* [ENG-BREP counter-K] §3.1's MANDATORY PHASE: m iterations, no choice point
 * at the loop level.
 *
 *   L_min:    RX_SET(ctr, 0)
 *   L_mtrip:  if (slot_values[ctr] + K > m) goto L_mtail
 *             <K copies of the body>       ; no PUSH: a mandatory copy that
 *             RX_SET(ctr, slot_values[ctr] + K)    ; fails fails the whole quantifier
 *             goto L_mtrip
 *   L_mtail:  <m mod K copies>             ; the residue, as emitted today
 *             goto next
 *
 * WHY NO PUSH ANYWHERE IN IT. A mandatory copy is not optional: if it cannot
 * match, the quantifier cannot match, and falling through to `rx_fail` is
 * already the right answer. The BODY's own choice points still push, which is
 * the whole reason the counter has to be trailed.
 *
 * THE RESIDUE IS A COMPILE-TIME CONSTANT, not a runtime remainder. `L_mtail`
 * is reachable only through the trip guard, and `slot_values[ctr]` is only ever 0 or
 * incremented by exactly K, so the tail is entered at ctr = K*floor(m/K) and
 * the residue is exactly `m mod K` copies. eng_brep_design.md §4.2 writes the
 * tail as "(n - slot_values[ctr]) copies", which reads as a runtime quantity; it is
 * not, and that is what keeps the tail as ordinary replication at a smaller
 * count rather than something new.
 *
 * THE COUNTER IS WRITTEN ONCE PER TRIP, not per iteration — a second,
 * independent reason K > 1 pays, and one the §4.4 curves do not measure: the
 * counter's trail cost is 1/K per iteration. Inside a trip the K copies are
 * distinct code and the program counter distinguishes them, which is
 * replication's own encoding used at scale K. */
static void vm_opt_chain(Vm *v, int entry, const Ast *body, int count,
                         int next, bool greedy, long long bw);
static void vm_poss_chain(Vm *v, int entry, const Ast *body, int count,
                          int next, int mslot, long long bw, bool pref_ok);
static void vm_star(Vm *v, int cur, const Ast *a, int next, int lastg, bool greedy);
static int vm_star_lastg(Vm *v, const Ast *a);
static int vm_lastg_entry(Vm *v, int entry, int lastg);

/* ONE PHASE of the counter rung: `count` iterations, K at a time, with the
 * `count mod K` residue emitted by the caller's own tail.
 *
 * The two phases differ in exactly one way and share everything else, which is
 * why they are one function: the MANDATORY phase pushes nothing (a mandatory
 * copy that fails fails the whole quantifier, so falling through to rx_fail is
 * already right), while the OPTIONAL phase pushes one frame per iteration
 * because each iteration is a choice point.
 *
 * WHY A LOOP IS NEST-EQUIVALENT AND NOT CHAIN-EQUIVALENT, which is the one
 * place getting this shape wrong is a MEASURED live defect rather than a
 * slowdown. `vm_opt_chain` emits X{0,3} as (X(X(X)?)?)? -- NESTED -- and its
 * own comment records why: with CHAINED optionals a later copy's alternation
 * choice outranks an earlier copy's, and `(?:ab|a){0,2}?b` on "abab" gives
 * [0,2) where PCRE2 and python give [0,4).
 *
 * A counter loop LOOKS like a chain and is not. An iteration's skip frame
 * means "the loop ran j-1 times and then left", which is identical to the
 * nested form's `other` label; the frames are pushed in the same order and
 * popped LIFO in the same order, so the preference sequence is the same --
 * n, n-1, ..., 0 greedy and 0, 1, ..., n lazy. What a CHAIN would additionally
 * admit is skipping copy 1 and taking copy 2, and a loop structurally cannot
 * express that. Unrolling does not disturb it: at K > 1 the pushes occur in
 * the same order and mean the same thing. */
static void vm_counter_phase(Vm *v, int entry, const Ast *a, int count,
                             int next, int ctr, bool optional, long long bw,
                             int lastg)
{
    const int K = v->unroll_k;
    const int residue = count % K;
    /* [M4.6d] the loop's follow-min, taken before anything below changes it —
     * and, for a MANDATORY phase, what the phase's own RESIDUE adds to it.
     *
     * The residue is not optional and it is not somewhere else: every exit
     * from the trip loop lands on `tail`, which emits `count mod K`
     * replicated copies before handing over. So a copy inside a trip is
     * followed by the rest of its trip AND those copies AND the loop's own
     * follow. Leaving the residue out is sound (an under-estimate always is)
     * and it is exactly what stops K23's exemplar collapsing: at K = 8 and
     * rmin = 10 it under-counts by two whole iterations, which is enough
     * slack at the first copy for the ambiguity to survive. Found by
     * measuring the exemplar rather than by reading the code. */
    const long long F   = v->fmin;
    const long long res = optional ? 0 : pcrec_vm_fmul(count % K, bw);
    const long long TF  = pcrec_vm_fadd(F, res);
    const int trip = vm_label(v);
    const int tail = vm_label(v);
    const int skip = optional ? vm_label(v) : -1;

    vm_lbl(v, entry, optional ? "counter: optional phase begins"
                              : "counter: mandatory phase begins");
    /* The reset is TRAILED like every other write to this slot, and that is
     * what makes ONE slot serve both phases (§2.3, RULED): a resume into a
     * MANDATORY-phase body frame rewinds past the optional phase's reset and
     * recovers the mandatory count. */
    vm_set(v, ctr, "0", "counter rung: iteration counter (trailed)");
    vm_goto(v, trip);

    {
        int body0 = vm_label(v);
        int cur;
        vm_lbl(v, trip, "counter trip: another K iterations, or the residue");
        pcrec_vm_b_branch(v->sb, vm_condf(v, "slot_values[%d] + %d > %d", ctr, K, count),
                    pcrec_vm_tgt_label(tail, false));
        vm_ev(v, VE_NOTE, 0, 0,
              "trip guard: the residue is a compile-time constant");
        /* [M4.6d] ONCE PER TRIP (`vm_counter_tests_each` says so to the
         * price), which is §4.5's own recommendation for this
         * rung and is where the design says the check's natural home is. Past
         * the guard, K MANDATORY iterations are certain to run, so `K*bw + F`
         * is a sound compile-time minrest and a position short of it fails
         * the quantifier outright.
         *
         * Once-per-trip prunes by a factor of K less often than
         * once-per-iteration would, and stays sound for the reason a check
         * omitted is always sound: pruning forgone, never an answer changed.
         * The runtime-expression form §4.5 sketches
         * (`max(0, rmin - slot_values[ctr]) * bw + F`, reading the counter) is
         * strictly stronger and is NOT taken in v1 — it puts a load, a
         * multiply and a subtract on the trip path to tighten a bound whose
         * population nobody has measured. Recorded as a residual rather than
         * guessed at. */
        /* [M4.6d] THE RUNTIME FOLLOW-MIN (§4.5), and this rung is the only
         * place it is needed. One body copy serves every trip, so the
         * compile-time view sees at most `K + residue` iterations of follow
         * where the truth is `count - slot_values[ctr] - j`. On `(a{1,3}){65}` those
         * are 9 and 65: the compile-time bound leaves the whole ambiguous
         * decomposition alive, and the blinded test author measured exactly
         * that before this expression existed. The counter is a TRAILED slot
         * (R25 E5), so a resume into a body frame restores the right value
         * and the expression is correct on the backtracking path too. */
        if (!optional) {
            const char *dyn = NULL;
            if (v->mrl && bw > 0) {
                dyn = vm_dyn_add(v, v->fdyn,
                                 vm_rolef(v, "%lld * ((ptrdiff_t)%d - slot_values[%d])",
                                          bw, count, ctr));
            }
            {
                const char *sd = v->fdyn;
                v->fdyn = dyn ? dyn : v->fdyn;
                vm_mrl_test(v, "scan_position", dyn ? F : pcrec_vm_fadd(pcrec_vm_fmul(K, bw), TF), -1,
                            dyn ? "MRL: the mandatory iterations still owed "
                                  "(counter-derived) plus the follow do not fit"
                                : "MRL: this trip's K mandatory iterations, the "
                                  "residue and the follow do not fit");
                v->fdyn = sd;
            }
        }
        vm_goto(v, body0);
        cur = body0;
        for (int i = 0; i < K; i++) {
            int nx = vm_label(v);
            /* Within a MANDATORY trip, `K - 1 - i` further copies are certain
             * to run after this one; within an OPTIONAL trip none is, so the
             * body inherits the loop's own follow. */
            const long long cf = optional ? F
                                          : pcrec_vm_fadd(pcrec_vm_fmul(K - 1 - i, bw), TF);
            if (!optional) {
                /* Copy `i` is followed by `count - slot_values[ctr] - (i+1)` further
                 * MANDATORY iterations -- across the rest of this trip, every
                 * later trip, and the residue, all of which are certain to
                 * run. The compile-time `cf` above is the same quantity seen
                 * from inside one trip, and the two agree exactly at the LAST
                 * trip; everywhere else the runtime form is larger, which is
                 * the whole point. */
                const char *dyn = NULL;
                if (v->mrl && bw > 0) {
                    dyn = vm_dyn_add(v, v->fdyn,
                                     vm_rolef(v, "%lld * ((ptrdiff_t)%d - slot_values[%d])",
                                              bw, count - (i + 1), ctr));
                }
                /* With no residue, copy K-1 of the LAST trip is the last
                 * mandatory iteration; every trip records it and the last
                 * trip's write is the one the star reads (K128). */
                if (residue == 0 && i == K - 1)
                    cur = vm_lastg_entry(v, cur, lastg);
                if (dyn) vm_emit_fd(v, cur, a->l, nx, F, dyn);
                else     vm_emit_f(v, cur, a->l, nx, cf);
            } else if (a->u.rep.greedy) {
                /* GREEDY: the body is the preferred path and LEAVING is the
                 * resume, so the frame carries the skip label. */
                int bodyl = vm_label(v);
                vm_lbl(v, cur, "counter iteration (greedy): body preferred");
                vm_mrl_test(v, "scan_position", pcrec_vm_fadd(bw, F), skip,
                            "MRL: no room for another iteration and the follow");
                vm_push(v, skip, "greedy: leaving the loop here is the resume");
                vm_goto(v, bodyl);
                vm_emit_f(v, bodyl, a->l, nx, cf);
            } else {
                /* LAZY: leaving is the preferred path and TAKING another
                 * iteration is the resume, mirroring vm_opt_chain's own lazy
                 * arm. Greedy vs lazy is which side is the fallthrough. */
                int bodyl = vm_label(v);
                vm_lbl(v, cur, "counter iteration (lazy): leaving preferred");
                vm_mrl_test(v, "scan_position", pcrec_vm_fadd(bw, F), skip,
                            "MRL: no room for another iteration and the follow");
                vm_push(v, bodyl, "lazy: taking another iteration is the resume");
                vm_goto(v, skip);
                vm_emit_f(v, bodyl, a->l, nx, cf);
            }
            cur = nx;
        }
        vm_lbl(v, cur, "counter trip complete: charge K and go round");
        {
            vm_set(v, ctr, vm_rolef(v, "slot_values[%d] + %d", ctr, K),
                   "counter rung: += K, once per TRIP");
        }
        vm_goto(v, trip);
    }

    /* THE RESIDUE. For the optional phase the tail IS `vm_opt_chain` at a
     * smaller count -- today's emission, verbatim -- which is what makes the
     * K > count case byte-identical to the frames rung by construction rather
     * than by careful arithmetic. */
    if (optional) {
        vm_opt_chain(v, tail, a->l, residue, next, a->u.rep.greedy, bw);
        vm_lbl(v, skip, "counter: the loop is done, take the continuation");
        vm_goto(v, next);
        return;
    }
    if (residue == 0) {
        /* The tail label still EXISTS -- the trip guard branches to it -- so
         * it is emitted and hands straight over rather than being elided,
         * which would leave the guard jumping at an undefined label. */
        vm_lbl(v, tail, "counter residue: none (count is a multiple of K)");
        vm_goto(v, next);
        return;
    }
    {
        int res0 = vm_label(v);
        int cur;
        vm_lbl(v, tail, "counter residue: count mod K copies, replicated");
        vm_goto(v, res0);
        cur = res0;
        for (int i = 0; i < residue; i++) {
            int nx = vm_label(v);
            /* Mandatory replicated copies: the frames rung's own arithmetic,
             * at a smaller count. */
            if (i == residue - 1) cur = vm_lastg_entry(v, cur, lastg);
            int at = vm_mrl_gate(v, cur, pcrec_vm_fadd(pcrec_vm_fmul(residue - i, bw), F),
                                 -1, "MRL: mandatory residue copies plus the "
                                     "follow do not fit");
            vm_emit_f(v, at, a->l, nx,
                      pcrec_vm_fadd(pcrec_vm_fmul(residue - i - 1, bw), F));
            cur = nx;
        }
        vm_lbl(v, cur, "counter residue complete");
        vm_goto(v, next);
    }
}

/* Emits the counter rung's POSSESSIVE optional phase: one frame for the whole loop rather than one per iteration.
 *
 * [ENG-BREP counter-K] §3.4's POSSESSIVE optional phase: ONE frame for the
 * whole loop instead of one per iteration, via RX_CUT against a mark recorded
 * at loop entry — `vm_poss_chain`'s discipline applied per ITERATION rather
 * than per COPY.
 *
 *   L_trip:  if (slot_values[ctr] >= NOPT) goto next
 *            PUSH(L_stop)          ; this iteration cannot run -> leave
 *            <body>  -> L_step
 *   L_step:  RX_CUT(mark); RX_SET(ctr, slot_values[ctr] + 1); goto L_trip
 *   L_stop:  RX_CUT(mark); goto next
 *
 * THE PUSH STAYS, and deleting it is not available. `vm_poss_chain`'s recorded
 * lesson applies unchanged: a frame at an iteration serves TWO purposes —
 * resume when the CONTINUATION fails, which possessification kills, and resume
 * when the BODY fails (this iteration cannot run, so leave the loop), which
 * stays completely alive. Cutting at the boundary is what possessification
 * buys; removing the frame is not.
 *
 * NO TRIP, NO TAIL, NO K [R25 E6]. Unrolling buys nothing here: the cut at
 * every iteration boundary already makes the frame requirement independent of
 * the count, which is the only thing K was bought for. One emitted body copy,
 * re-entered.
 *
 * THE COUNTER IS THE SAME TRAILED SLOT AS EVERYWHERE ELSE, and the "saving"
 * an earlier draft proposed for it — a plain untrailed local, on the revdet
 * rung's `_it` precedent — was a MANDATORY-PHASE MISCOMPILE [R25 E5]. The cut
 * argument that licenses an untrailed local is true of THIS phase and false of
 * the mandatory one: mandatory copies have no cut between them, so a
 * body-internal frame pushed during mandatory iteration 1 survives, resumes
 * reading a stale local, and `(?:a|bc){3}+` runs one iteration where it must
 * run three. */
static void vm_counter_poss_opt(Vm *v, int entry, const Ast *a, int nopt,
                                int next, int ctr, int mark, long long bw)
{
    const long long F = v->fmin;
    const int trip = vm_label(v);
    const int body0 = vm_label(v);
    const int step = vm_label(v);
    const int stop = vm_label(v);

    /* [M6.4.2] the same checked preference precondition as the two rungs
     * above: this function never reads `a->u.rep.greedy`, and that is licensed by
     * §2.2's collapse rather than by anything here. */
    if (!a->u.rep.greedy && !a->u.rep.possessive)
        pcrec_ctx_fail(v->cx, 0,
                 "internal error: the counter rung's possessive optional phase "
                 "was given a LAZY body with no section 2.2 verdict behind it; its "
                 "shape ignores preference, which that verdict is what "
                 "licenses");
    vm_lbl(v, entry, "counter: possessive optional phase begins");
    vm_set(v, ctr, "0", "counter rung: iteration counter (trailed)");
    vm_goto(v, trip);

    vm_lbl(v, trip, "counter trip (possessive): one iteration, or leave");
    pcrec_vm_b_branch(v->sb, vm_condf(v, "slot_values[%d] >= %d", ctr, nopt),
                pcrec_vm_tgt_label(next, false));
    vm_ev(v, VE_NOTE, 0, 0, "the bound is a compile-time constant");
    /* [M4.6d] cut before push, once per iteration. `stop` cuts and takes the
     * continuation, which is exactly what the popped frame would have done. */
    vm_mrl_test(v, "scan_position", pcrec_vm_fadd(bw, F), stop,
                "MRL: no room for another iteration and the follow");
    vm_push(v, stop, "possessive: this iteration cannot run, so leave the loop");
    vm_goto(v, body0);
    vm_emit_f(v, body0, a->l, step, F);

    vm_lbl(v, step, "counter iteration committed: cut, count, go round");
    vm_cut(v, mark, "cut: the iteration is committed and owns no live choice point");
    {
        vm_set(v, ctr, vm_rolef(v, "slot_values[%d] + 1", ctr),
               "counter rung: += 1 (possessive: no trip, no K)");
    }
    vm_goto(v, trip);

    vm_lbl(v, stop, "counter: the loop is done (possessive), take the continuation");
    vm_cut(v, mark, "cut: the loop is complete and owns no live choice point");
    vm_goto(v, next);
}

/* Emits the counter rung for `X{m,n}`: the mandatory and optional phases composed.
 *
 * [ENG-BREP counter-K] §3's COUNTER RUNG: the two phases composed.
 *
 * `X{m,n}` is a MANDATORY phase of m iterations (no choice point) followed by
 * an OPTIONAL phase of n-m (one choice point each). Each phase independently
 * takes the counter loop when its own count reaches K and ordinary replication
 * when it does not, so a `{20,22}` unrolls its mandatory half and replicates
 * its two optional copies -- which is the right split, because K is a
 * threshold on emitted SIZE and the two phases contribute independently.
 *
 * ONE counter slot serves both (§2.3, RULED ASK 4), with the explicit
 * NOPT == 0 carve-out: a quantifier with rmin == rmax emits no optional-phase
 * reset at all, because a slot written but never read would break the
 * byte-identity property §3.2 promises unconditionally at K > NOPT. */
static void vm_counter_rep(Vm *v, int entry, const Ast *a, int next,
                           bool under_atomic)
{
    const bool cuts = vm_cuts(a, under_atomic);
    const int K = v->unroll_k;
    const int m = a->u.rep.rmin;
    const bool unbounded = a->u.rep.rmax < 0;
    const int nopt = unbounded ? 0 : a->u.rep.rmax - a->u.rep.rmin;
    const int ctr = vm_slot_ctr(v, v->nctr++);
    /* The possessive arm needs a cut mark as well, recorded BEFORE the
     * mandatory copies rather than after them: the cut at the first optional
     * iteration then also discards the mandatory bodies' own dead frames, so
     * the loop is atomic as a whole, which is what "possessive" means. */
    const int mark = cuts ? vm_slot_mark(v, v->nmark++) : -1;
    /* K128: the empty-iteration guard of an unbounded nullable tail, written
     * by the LAST mandatory iteration (vm_star_lastg). -1 otherwise. */
    const int lastg = vm_star_lastg(v, a);
    /* [M4.6d] the rung's two MRL quantities, taken once (the frames rung's
     * own reason: per-copy recomputation would be quadratic in the count). */
    const long long F  = v->fmin;
    const long long bw = pcrec_minw(a->l);
    int cur;

    const char *role;
    /* `unbounded` IS `vm_bounds_text`'s own predicate (`rmax < 0`), so the
     * bound text is that helper's and only the two tails differ here. */
    if (unbounded)
        role = vm_rolef(v, "counter rung, %s, K=%d, %s "
                           "(mandatory counted, tail on the frames star)",
                        vm_bounds_text(v, a), K,
                        a->u.rep.greedy ? "greedy" : "lazy");
    else
        role = vm_rolef(v, "counter rung, %s, K=%d, %s "
                           "(mandatory %s, optional %s)",
                        vm_bounds_text(v, a), K,
                        a->u.rep.greedy ? "greedy" : "lazy",
                        m >= K ? "counted" : "replicated",
                        nopt == 0 ? "none"
                                  : (nopt >= K ? "counted" : "replicated"));
    vm_lbl(v, entry, role);
    vm_rung_mark(v, entry, VM_RUNG_COUNTER, cuts, role);
    vm_prune_mark(v, entry,
                  v->mrl && (pcrec_vm_fadd(bw, F) > 0 || v->fdyn != NULL), role);
    if (cuts)
        vm_set(v, mark, "(ptrdiff_t)run->resume_depth",
               "possessive cut mark (resume-stack depth at loop entry)");
    cur = vm_label(v);
    vm_goto(v, cur);

    if (m >= K) {
        int done = vm_label(v);
        vm_counter_phase(v, cur, a, m, done, ctr, false, bw, lastg);
        cur = done;
    } else {
        for (int i = 0; i < m; i++) {
            int nx = vm_label(v);
            if (i == m - 1) cur = vm_lastg_entry(v, cur, lastg);
            int at = vm_mrl_gate(v, cur, pcrec_vm_fadd(pcrec_vm_fmul(m - i, bw), F), -1,
                                 "MRL: mandatory copies left plus the follow "
                                 "do not fit");
            vm_emit_f(v, at, a->l, nx, pcrec_vm_fadd(pcrec_vm_fmul(m - i - 1, bw), F));
            cur = nx;
        }
    }

    if (unbounded) {
        /* §11 residual 1: the TAIL is the frames star's, unchanged. The
         * counter shrank the mandatory prefix and claims nothing else.
         *
         * [M6.4.2] **K29's FIX, AND IT LANDS BEFORE THE LIFT ON PURPOSE.**
         * `vm_counter_fits` accepts an unbounded repeat when `rmin >= K`, and
         * this arm hands the tail to `vm_star`, which never reads
         * `a->u.rep.possessive` and emits neither spelling of a cut. So
         * `(?:ab|b){8,}c` was stamped POSSESSIVE, allocated and WROTE
         * `RX_SLOT_CUT_MARK0`, and READ IT NOWHERE — a dead slot, a D46 stamp
         * that lies, and a frame/trail budget computed for a path that was not
         * emitted. Harmless for ANSWERS while possessification is proof-gated
         * (the cut it failed to emit would have discarded provably-dead
         * frames), which is why it survived since [ENG-BREP].
         *
         * UNDER THE LIFT IT IS A MISCOMPILE: a semantic `X{n,}+` routed here
         * would answer the UNCUT language. That is why K29's fix is ordered
         * BEFORE the lift rather than after it — landing the lift first turns
         * an observability defect into a wrong answer.
         *
         * THE FIX IS THE GENERAL SHAPE'S OWN EXIT CUT, at the star's exit. The
         * star pushes one frame per iteration and every one of them is live
         * until the loop leaves; the loop leaves ONLY through `vm_star`'s
         * `exit` label (its MRL test, its empty-iteration guard, and the pop of
         * any pushed frame all land there), so one cut there discards the whole
         * loop's frames AND the mandatory phase's, back to the mark recorded
         * before any of them. `resume_depth >= mark` holds at that label
         * because the mark is set before the first push.
         *
         * IT CHANGES EMITTED BYTES FOR PATTERNS THAT HAVE NOTHING TO DO WITH
         * THIS MODULE — every `X{n,}` with `n >= K` and a positive §2.2
         * verdict. That is deliberate: K29 is a fix to code that predates the
         * module, and the identity claim in §11.1 is about ATOMIC-FREE patterns
         * whose emitted C this module does not touch, not about a pre-existing
         * defect this wave is required to carry. */
        if (cuts) {
            int cutl = vm_label(v);
            vm_star(v, cur, a, cutl, lastg,
                    a->u.rep.greedy || a->u.rep.possessive);
            vm_lbl(v, cutl, "counter rung, unbounded tail: the loop is "
                            "complete -- cut back to the mark (K29)");
            vm_cut(v, mark, "cut: the loop is complete and owns no live "
                            "choice point");
            vm_goto(v, next);
            return;
        }
        vm_star(v, cur, a, next, lastg, a->u.rep.greedy);
        return;
    }
    if (nopt == 0) {
        vm_lbl(v, cur, "counter: exact count complete");
        /* K214: the mark is read on EVERY exit of this function: here, at the
         * unbounded tail's exit above (K29), and in both optional phases
         * below. An exact count has no optional iteration whose cut would
         * discard the mandatory bodies' frames, so it cuts for itself. */
        if (cuts)
            vm_cut(v, mark, "cut: the loop is complete and owns no live "
                            "choice point");
        vm_goto(v, next);
        return;
    }
    if (cuts) {
        if (nopt >= K) vm_counter_poss_opt(v, cur, a, nopt, next, ctr, mark, bw);
        else           vm_poss_chain(v, cur, a->l, nopt, next, mark, bw,
                                     a->u.rep.greedy || a->u.rep.possessive);
        return;
    }
    if (nopt >= K) vm_counter_phase(v, cur, a, nopt, next, ctr, true, bw, -1);
    else           vm_opt_chain(v, cur, a->l, nopt, next, a->u.rep.greedy, bw);
}

/* Assigns the empty-iteration guard an unbounded repeat's LAST MANDATORY
 * iteration writes, or returns -1 when there is none to write (a bounded
 * repeat, `rmin == 0`, or a body that cannot match empty). The star then
 * uses this slot as its own guard rather than assigning a second one, so
 * vm_count_slots' one-guard-per-loop count is unchanged (K128). */
static int vm_star_lastg(Vm *v, const Ast *a)
{
    if (a->u.rep.rmax >= 0 || a->u.rep.rmin < 1 || !pcrec_nullable(a->l))
        return -1;
    return vm_slot_guard(v, v->nguard++);
}

/* Emits, at `entry`, the guard write that records where the last mandatory
 * iteration begins, and returns the label that iteration's copy is emitted
 * at; with `lastg < 0` it emits nothing and returns `entry` (K128). */
static int vm_lastg_entry(Vm *v, int entry, int lastg)
{
    if (lastg < 0) return entry;
    int body = vm_label(v);
    vm_lbl(v, entry, "the last mandatory iteration: record where it began");
    vm_set(v, lastg, "(ptrdiff_t)scan_position",
           "empty-iteration guard: where the last mandatory iteration began");
    vm_goto(v, body);
    return body;
}

/* Emits the unbounded star (`X{m,}` past its mandatory prefix) on the frames rung.
 *
 * [ENG-BREP counter-K] THE UNBOUNDED STAR, extracted from vm_rep so the
 * COUNTER rung can hand its tail to it.
 *
 * `X{m,}` is a mandatory phase of m iterations followed by an unbounded tail,
 * and §11 residual 1 is explicit that only the tail stays on the frames star —
 * the mandatory prefix is the counter's, exactly as it is for `X{m,n}`. Before
 * this extraction the counter rung declined `rmax < 0` outright, so
 * `((a)|ab){4000,}` still replicated its 4,001 mandatory copies and was
 * REFUSED while `((a)|ab){4000}` compiled. §8.5 cell 3 names all three
 * spellings, and the gap was found by writing that cell as a check rather than
 * by reading the code.
 *
 * The body is moved VERBATIM: same locals, same order, same emitted text. Its
 * one parameter change is the entry label's name.
 *
 * `lastg` is the guard slot the caller's LAST MANDATORY iteration wrote
 * (vm_star_lastg), or -1 where there is none: the star then reuses it as its
 * own guard and tests it once at entry (K128, below). With -1 the emitted
 * text is the extraction's, byte for byte.
 *
 * `greedy` is the CALLER'S: a caller that cuts at `next` passes the cut's
 * licence, "greedy or proved possessive", as `vm_poss_star`'s callers do. A
 * lazy loop that is cut at its exit must run to the top first; left as it is
 * written it leaves at once and the cut discards the frame that would have
 * gone on (K258). */
static void vm_star(Vm *v, int cur, const Ast *a, int next, int lastg, bool greedy)
{
    /* the unbounded star */
    bool guard = pcrec_nullable(a->l);
    int gslot = lastg >= 0 ? lastg : guard ? vm_slot_guard(v, v->nguard++) : -1;
    int bentry = vm_label(v), bend = vm_label(v), exit = vm_label(v);
    int top = cur;

    /* [K128] THE LAST MANDATORY ITERATION IS THE LOOP'S FIRST. PCRE2 compiles
     * `X{m,}` as m-1 plain copies and ONE repeating bracket, so its empty-
     * iteration test (the KET's "matched an empty string: do not repeat")
     * already applies to iteration m. Here iteration m is a mandatory copy
     * emitted by the caller, which recorded where it began in this guard
     * (`lastg`): if it consumed nothing the loop runs no iteration at all and
     * takes the exit, exactly as the bend's test below does for the loop's
     * own iterations. Without this, `(?:()|a)+?b` on "ab" ran a second
     * iteration after the empty first one and kept group 1 = (0,0) from it,
     * where libpcre2 backtracks into the first and leaves group 1 unset. */
    if (lastg >= 0) {
        top = vm_label(v);
        vm_lbl(v, cur, "unbounded repeat: entered after the mandatory "
                       "iterations");
        pcrec_vm_b_branch(v->sb, vm_condf(v, "(ptrdiff_t)scan_position == slot_values[%d]", gslot),
                    pcrec_vm_tgt_label(exit, false));
        vm_ev(v, VE_NOTE, 0, 0,
              "empty-iteration rule: the last mandatory iteration consumed "
              "nothing, so the loop does not iterate (K128)");
        vm_goto(v, top);
    }

    vm_lbl(v, top, vm_rolef(v, "unbounded repeat, %s, frames rung%s",
                            greedy ? "greedy" : "lazy",
                            guard ? ", nullable body (empty-iteration guard)"
                                  : ""));
    /* [M4.6d] cut before push, at the top of every iteration. A nullable body
     * has `bw == 0` and the test collapses to the loop's own follow-min,
     * which is still worth having: `(a*)*b` on a subject with no `b` left is
     * cut here rather than at the guard. */
    vm_mrl_test(v, "scan_position", pcrec_vm_fadd(pcrec_minw(a->l), v->fmin), exit,
                "MRL: no room for another iteration and the follow");
    if (guard)
        vm_set(v, gslot, "(ptrdiff_t)scan_position",
               "empty-iteration guard: where this iteration began");
    if (greedy) {
        vm_push(v, exit, "another iteration preferred; resume is the EXIT");
        vm_goto(v, bentry);
    } else {
        vm_push(v, bentry, "the exit is preferred; resume is another ITERATION");
        vm_goto(v, exit);
    }

    vm_emit(v, bentry, a->l, bend);

    vm_lbl(v, bend, "unbounded repeat: one iteration done");
    if (guard) {
        /* THE EMPTY-ITERATION RULE (§3.3), and its exact shape matters.
         *
         * An iteration that consumed nothing must not iterate again — but it
         * is NOT rolled back. Control takes the EXIT CONTINUATION, so the
         * empty iteration's own capture writes STAND. §3.3 says exactly this
         * ("control takes the exit continuation") and it is worth stating why,
         * because the mechanism invites the other reading: failing the path
         * instead would let the trail undo the write for free, and it is
         * WRONG. Both oracles give `(a*)*` on "a" a group 1 of [1,1) — the
         * second, empty iteration at position 1 ran, wrote its group, and then
         * stopped the loop. The roll-back reading reports [0,1), the FIRST
         * iteration's value, across the whole nullable-body family; `(|a)+`
         * additionally loses the WHOLE MATCH, reporting [0,1) where both
         * oracles give [0,0), because rolling back the empty iteration lets
         * the loop go round again.
         *
         * The exit frame this iteration pushed stays on the stack, so a later
         * failure of the continuation resumes it and enters the exit once more
         * with the empty iteration's writes rewound. That duplicate is
         * harmless — same position, same continuation, and base-tier matching
         * never reads captures, so the second attempt fails exactly as the
         * first did — but it is real work and one charged step. Dropping the
         * frame instead is not available: it need not be on top, because the
         * body may have left its own choice points above it and those must
         * still get their turn. Recorded for [M4.6] rather than solved with a
         * mechanism that mutates a frame in place, which does not survive the
         * loop being re-entered. */
        pcrec_vm_b_branch(v->sb, vm_condf(v, "(ptrdiff_t)scan_position != slot_values[%d]", gslot),
                    vm_jump_tgt(v, top));
        vm_goto(v, exit);
    } else {
        vm_goto(v, cur);
    }

    vm_lbl(v, exit, "unbounded repeat: the exit");
    vm_goto(v, next);}

/* Emits `a` on the cursor rung when it takes it, answering whether it did.
 * Its own frame holds the rung's 2 KB of scratch, so `vm_rep`'s frame, which
 * the frames rung below re-enters once per nesting level, does not ([DD-10]). */
static PCREC_OWN_FRAME bool vm_cursor_try(Vm *v, int entry, const Ast *a,
                                          int next, bool under_atomic)
{
    uint8_t seq[VM_MAX_STRIDE][32];
    CapOff caps[VM_MAX_BODY_CAPS];
    int stride = 0, ncaps = 0;
    if (!vm_cursor_fits(v->cx, a, seq, &stride, caps, &ncaps)) return false;
    vm_cursor_rep(v, entry, a, next, seq, stride, caps, ncaps, under_atomic);
    return true;
}

/* Emits a bounded/unbounded repeat's FRAME-based rung: one resume frame
 * per iteration, pushed on entry and popped on backtrack, the fallback
 * shape every quantifier this file's other rungs (possessify's frameless
 * cut, revdet's forward/backward pair, the counter unroll) exist to avoid
 * where they can prove it safe. `under_atomic` decides whether a failed
 * iteration's frame is discarded outright (a cut above it) or kept for a
 * real backtrack. Reached whenever no cheaper rung applies — the ladder's
 * last rung, never itself declined. */
static PCREC_OWN_FRAME void vm_rep(Vm *v, int entry, const Ast *a, int next, bool under_atomic)
{
    const bool cuts = vm_cuts(a, under_atomic);

    if (a->u.rep.rmin == 0 && a->u.rep.rmax == 0) {   /* X{0} matches empty */
        /* [M6.4.2] CUT-EQUIVALENT trivially, under the lift as well: no code is
         * emitted, so nothing is pushed and a cut would have nothing to
         * discard. `(?>a{0})b` and `a{0}+b` both reduce to `b`. */
        vm_lbl(v, entry, "X{0}: matches empty, no code");
        vm_goto(v, next);
        return;
    }

    if (vm_cursor_try(v, entry, a, next, under_atomic))
        return;

    /* [ENG-BREP] the ladder's second rung, below the cursor and above the
     * frames. `a->u.rep.revbody` is src/opt/revdet.c's verdict AND the material the
     * backward walk is emitted from, so this site cannot select the rung
     * without having the thing the rung needs.
     *
     * [M6.4.2] RULE 3's CONDITION (d), AND IT IS THIS SITE'S TO ENFORCE. A lift
     * inherits the SELECTED RUNG's own gate, and `vm_rev_canmove`'s EXACT-COUNT
     * clause is such a gate: "there is one exit" is a (U1)/(U2)
     * unique-iteration statement consulting no verdict, so for a body §2.2
     * rejects at `rmin == rmax` it is false and the retreat frame this rung
     * then omits is one the loop needed. (a) cut-equivalence, (b)
     * preference-preservation and (c) nullable-safety are all properties of the
     * BODY and none of them implies this.
     *
     * MEASURED EMPTY TODAY — 14 bodies x 3 exact counts found no
     * revdet-approved, possessify-rejected body at an exact count, because
     * `rd_shape`'s gate is strictly stronger than §2.2's on everything
     * constructible. So DECLINING here costs nothing measurable, and it turns a
     * cell that is "safe by luck" into one that is safe by construction: a
     * LIFTED exact-count repeat falls through to the frames rung, which emits
     * `vm_poss_chain` with `count == 0` — one mark, one cut, no retreat frame
     * to get wrong. `a->u.rep.possessive` (the PROVED case) is unaffected and keeps
     * the rung, because there the verdict is exactly what licenses the gate. */
    if (vm_revdet_fits(a, under_atomic)) {
        vm_revdet_rep(v, entry, a, next, under_atomic);
        return;
    }

    /* [ENG-BREP counter-K] the ladder's LAST rung before replication, and the
     * one that catches the bodies all three above decline. Selected by the one
     * shared predicate the two pre-passes also call, never by a second reading
     * of the same conditions. */
    if (!pcrec_cx_xhas(v->cx, PCREC_XKEY(COUNTER)) && vm_counter_fits(v, a)) {
        vm_counter_rep(v, entry, a, next, under_atomic);
        return;
    }

    /* [D46] the fallthrough below is the WHOLE frames rung for this
     * quantifier — mandatory copies, the bounded opt-chain and the unbounded
     * star are marked once here rather than at each of their own returns.
     * `a->u.rep.rmax` already distinguishes bounded from unbounded at this point
     * (nothing downstream can change it), so the split is made HERE rather
     * than duplicated at each return site below. */
    /* [M4.6d] the two quantities every MRL site on this rung is derived from,
     * taken ONCE here: the loop's own follow-min (what must be consumed after
     * the whole quantifier) and the body's minimum width. Computing them per
     * copy instead would make the emitter quadratic in a replication count
     * that reaches 4,000. */
    const long long F  = v->fmin;
    const long long bw = pcrec_minw(a->l);

    {
        bool bounded = a->u.rep.rmax >= 0;
        const char *fbounds = vm_bounds_text(v, a);
        const char *frole = vm_rolef(v, "frames rung, %s %s, %s%s",
                                     bounded ? "bounded" : "unbounded", fbounds,
                                     a->u.rep.greedy ? "greedy" : "lazy",
                                     !cuts ? ""
                                       : a->u.rep.possessive
                                       ? ", POSSESSIFIED (one frame for the"
                                         " whole loop, no giveback)"
                                       : ", ATOMIC (a written cut: one frame"
                                         " for the whole loop, no giveback)");
        vm_rung_mark(v, entry, bounded ? VM_RUNG_FRAMES_BOUNDED
                                        : VM_RUNG_FRAMES_UNBOUNDED,
                     cuts, frole);
        /* One more iteration plus the follow: the minrest every site on this
         * rung tests, and therefore exactly the predicate for "did this
         * quantifier get a bound at all". */
        vm_prune_mark(v, entry,
                  v->mrl && (pcrec_vm_fadd(bw, F) > 0 || v->fdyn != NULL), frole);
    }

    /* ---- the frames rung ------------------------------------------------
     * rmin mandatory copies, then either the unbounded star or (rmax - rmin)
     * nested optionals. RULED (D44/R21 E-2): the empty-iteration guard exists
     * ONLY for rmax == -1. The panel MEASURED the "or high-bounded" reading
     * against libpcre2 — with the guard applied to bounded repeats too, 60 of
     * 225,240 generated pairs diverge; restricted to rmax == -1, 0 of 225,240.
     * PCRE2's actual behaviour is that bounded repeats REPLICATE: a {1,2} body
     * is body-body?, each copy an independent opportunity to match empty or
     * not, because there IS no "continuation" test at a bounded count — there
     * is just the next copy. */
    int cur = entry;

    /* [ENG-BREP] The possessified frames rung takes the SAME mandatory copies
     * and then a different tail. The cut mark is recorded FIRST, before the
     * mandatory copies rather than after them, so the cut at the first
     * optional copy also discards the mandatory bodies' own dead frames — the
     * loop is atomic as a whole, which is what "possessive" means. Leaving
     * them would also be correct (the verdict says they are dead, so resuming
     * one cannot change the answer); discarding them is simply the win. */
    if (cuts) {
        int mslot = vm_slot_mark(v, v->nmark++);
        int body0 = vm_label(v);
        vm_lbl(v, entry, "possessified repeat: record the resume-stack depth "
                         "to cut back to");
        vm_set(v, mslot, "(ptrdiff_t)run->resume_depth",
               "possessive cut mark (resume-stack depth at loop entry)");
        vm_goto(v, body0);
        cur = body0;
        for (int i = 0; i < a->u.rep.rmin; i++) {
            int nx = vm_label(v);
            int at = vm_mrl_gate(v, cur, pcrec_vm_fadd(pcrec_vm_fmul(a->u.rep.rmin - i, bw), F),
                                 -1, "MRL: mandatory copies left plus the "
                                     "follow do not fit");
            vm_emit_f(v, at, a->l,  nx,
                      pcrec_vm_fadd(pcrec_vm_fmul(a->u.rep.rmin - i - 1, bw), F));
            cur = nx;
        }
        if (a->u.rep.rmax >= 0) vm_poss_chain(v, cur, a->l, a->u.rep.rmax - a->u.rep.rmin, next,
                                        mslot, bw, a->u.rep.greedy || a->u.rep.possessive);
        else              vm_poss_star(v, cur, a->l, next, mslot, bw,
                                       a->u.rep.greedy || a->u.rep.possessive);
        return;
    }

    /* [M4.6d] THE MANDATORY COPIES, and this is where K23's fix lands on the
     * frames rung. Copy `i` is followed by `rmin - i - 1` further mandatory
     * copies and then the loop's own follow, so the emitter threads exactly
     * that down and gates the copy on one more than it — §4.3's second
     * threading line, which the design note calls "the whole of K23's fix".
     *
     * Failing OUTRIGHT is the right answer here and only here: a mandatory
     * copy is not optional, so a position from which the remaining mandatory
     * copies cannot fit fails the whole quantifier. Every other site on this
     * rung takes an EXIT instead, because every other copy is optional. */
    const int lastg = vm_star_lastg(v, a);
    for (int i = 0; i < a->u.rep.rmin; i++) {
        int nx = vm_label(v);
        if (i == a->u.rep.rmin - 1) cur = vm_lastg_entry(v, cur, lastg);
        int at = vm_mrl_gate(v, cur, pcrec_vm_fadd(pcrec_vm_fmul(a->u.rep.rmin - i, bw), F),
                             -1, "MRL: mandatory copies left plus the follow "
                                 "do not fit");
        vm_emit_f(v, at, a->l, nx,
                  pcrec_vm_fadd(pcrec_vm_fmul(a->u.rep.rmin - i - 1, bw), F));
        cur = nx;
    }

    if (a->u.rep.rmax >= 0) {
        vm_opt_chain(v, cur, a->l, a->u.rep.rmax - a->u.rep.rmin, next, a->u.rep.greedy, bw);
        return;
    }

    vm_star(v, cur, a, next, lastg, a->u.rep.greedy);
}

/* ---- [M6.4.2] THE ATOMIC GROUP ------------------------------------------
 *
 * `(?>X)` in the GENERAL shape (design §3.3) — everything the lift declines,
 * which is every body that is not a greedy, non-nullable `A_REP`:
 *
 *     L_entry:  RX_SET(SLOT_CUT_MARKk, run->resume_depth)   // BEFORE any push
 *               goto L_body
 *     L_body:   <body>  -> L_cut          // ordinary emission, ordinary frames
 *     L_cut:    RX_CHARGE_WORK(depth - mark);  RX_CUT(SLOT_CUT_MARKk)
 *               goto L_next
 *
 * `vm_cut` is REUSED UNCHANGED, and that is the design's single most
 * load-bearing claim (CUT-INV, §3.1). The invariant people worry about — the
 * cut does not rewind the trail — is INDEPENDENT of the §2.2 proof that
 * licenses today's cuts. `vm_cut`'s own header gives two reasons for the rule
 * and only ONE of them is possessify's: discarding the FRAMES is what §2.2
 * licenses (an atomic group has no such licence, and discards frames that are
 * NOT dead — that is precisely the semantics), while leaving the TRAIL alone
 * rests on nothing but frame arithmetic. Stated as the invariant:
 *
 *   Let M be the resume depth at entry and T0 the trail depth there. Every
 *   frame below M was pushed before T0, so its `trail_mark <= T0`; every trail
 *   entry the body writes has index >= T0; `RX_CUT` sets `resume_depth = M`
 *   and leaves `trail_depth` alone. So any later pop of any frame below the
 *   mark still satisfies `trail_depth > frame.trail_mark` for every one of the
 *   body's entries and unwinds them all. The fail label's `>`-not-`==` is what
 *   makes that last step true.
 *
 * THREE PROPERTIES OF THE SHAPE, each with the line that makes it true:
 *
 *  1. THE MARK'S `RX_SET` PRECEDES EVERY `RX_PUSH` IN THE BODY — CUT-INV's
 *     clause 2, and the reason the emission order below is not cosmetic. It
 *     also makes the mark itself TRAILED (`vm_set` is the trailing writer),
 *     which is what makes NESTING and RE-ENTRY work: an outer backtrack
 *     restores the mark slot and this entry label re-sets it on every entry, so
 *     `(?>a|b)*c` cuts independently per iteration. Sabotage row S90 moves the
 *     `RX_SET` after the first push; codegen rule 3 is the check.
 *  2. `RX_CUT` IS AN ASSIGNMENT, NOT A `min()`, so it is only correct while
 *     `resume_depth >= mark` at every cut site. That holds because control
 *     cannot reach `L_cut` after a pop below the entry frame — such a pop
 *     jumps to a resume label OUTSIDE the group — and nested marks are
 *     monotone by construction (an inner group's mark is taken at a depth at
 *     or above this one's).
 *  3. NOTHING REWINDS THE TRAIL. Captures written inside the body are RETAINED
 *     on success (`(?>(a)|ab)` on "ab" is (0,1) with group 1 = (0,1)) and
 *     UNDONE on an outer failure (`((?>(a)|ab))c|(abc)` on "abc" is (0,3) with
 *     groups 1 and 2 UNSET). Only RETENTION discriminates the invariant: a cut
 *     that wrongly rewound the trail gets the UNDO half trivially right,
 *     because it did the undo early. Sabotage row S89.
 *
 * The mark slot joins the existing `SLOT_CUT_MARK<n>` family, so it is
 * greppable and the slot legend names it, and it is spelled in ONE place —
 * src/gen/NOTES.md's two rules. */
/* Emits an atomic group `(?>X)`, scoping the follow to zero across the body so an uncut match cannot be swayed by what comes after.
 *
 * [M6.4.4] THE FOLLOW DOES NOT CROSS A CUT — the tier-1 miscompile the
 * blinded D27 corpus found on `(?:aa|a)++ab`, and the reason this scoping is a
 * SEMANTIC boundary rather than a missed optimisation.
 *
 * `(?>X)` matches X's OWN FIRST SUCCESS. Which success that is must be decided
 * without consulting what follows the group, because the cut makes the choice
 * final: a determination that peeked at the follow would pick a DIFFERENT (and
 * always later) success than X alone reaches, and then commit to it.
 *
 * `v->fmin` is exactly such a peek. It is the minimum width of what follows,
 * and the MRL machinery turns it into a bound: every possessive rung ends its
 * loop at the first position where "one more iteration PLUS THE FOLLOW" does
 * not fit (`vm_poss_star` :2791, `vm_poss_chain` :2714), and the mandatory
 * copies gate on it likewise. FOR AN UNCUT LOOP THAT SHORTCUT IS
 * ANSWER-PRESERVING and `vm_opt_chain`'s own comment proves it: the body
 * branch has no accepting leaf there, so the skip is the only survivor — and
 * the skip is still AVAILABLE to retreat to. UNDER A CUT IT IS NOT. The loop
 * must run as far as the BODY goes and then commit; stopping early at a
 * position the greedy run would have walked past manufactures an exit the cut
 * exists to destroy.
 *
 * MEASURED, on `(?:aa|a)++ab` over "aaab" (libpcre2 10.46 and python3 `re`
 * both NOMATCH): the loop takes "aa", reaches offset 2 with two bytes left,
 * MRL says one more iteration (1) plus the follow (2) does not fit in 2, exits
 * without the third `a`, and the follow matches "ab" — (0,4), the UNCUT
 * language. With the follow cut off at the group boundary the bound is the
 * body's own width, the loop takes the third `a`, the follow fails at offset 3
 * and there is nothing to retreat to. `--harness=no-length-prune` gave the right
 * answer throughout, which is what identified the prune as the carrier.
 *
 * SO BOTH ROUTES OUT OF THIS FUNCTION SCOPE IT, and the general shape needed
 * it just as much as the lift: `(?>a(?:aa|a)+)ab` puts the loop one level
 * INSIDE the group, where `under_atomic` is false and possessify's own §2.2
 * verdict was computed against the body's EMPTY follow while the emitter was
 * still carrying `ab` — the two disagreeing about which follow they mean is
 * the whole defect. Cutting `fmin`/`fdyn` at the boundary makes them agree by
 * construction, for every shape, instead of at each rung by hand.
 *
 * WHAT IS NOT LOST: the body's INTERNAL follows. The concatenation arm rebuilds
 * suffix sums from `v->fmin` (:4321), so `(?>(?:aa|a)+a)` still gives its loop
 * the trailing `a` as a follow — only the group's OUTER follow is dropped. And
 * nothing atomic-FREE changes: this function is reached for `A_ATOMIC` alone,
 * so `run_atomic_identity.sh`'s claim is untouched.
 *
 * This is H3 (§4.4) one level down and it is the same sentence: the prefilter
 * answers for the UNCUT language, so its span end is not a bound on a cut
 * match's end; `v->fmin` answers for the follow, so it is not a bound on a cut
 * body's search. */
static PCREC_OWN_FRAME void vm_atomic(Vm *v, int entry, const Ast *a, int next)
{
    const char *sd = v->fdyn;
    long long   sf = v->fmin;
    v->fmin = 0;
    v->fdyn = NULL;

    /* THE LIFT (§3.2, RULE 3): route the cut into the quantifier's own
     * possessive rung, which cuts PER ITERATION where this shape cuts once at
     * the group's exit. Without it `(?>a*)` exhausts RX_RESUME_FRAMES where
     * `a*+` — a spelling PCRE2 calls identical — costs one frame. `vm_lifts`
     * carries the scope and the evidence. */
    if (vm_lifts(a)) {
        vm_rep(v, entry, a->l, next, true);
        v->fmin = sf;
        v->fdyn = sd;
        return;
    }

    int mslot = vm_slot_mark(v, v->nmark++);
    int bodyl = vm_label(v), cutl = vm_label(v);

    vm_lbl(v, entry, "atomic group: record the resume-stack depth to cut "
                     "back to (BEFORE the body pushes anything)");
    vm_set(v, mslot, "(ptrdiff_t)run->resume_depth",
           "atomic-group cut mark (resume-stack depth at group entry)");
    vm_goto(v, bodyl);

    /* The body's follow-min is ZERO, not the group's — see this function's
     * header. The group consumes exactly what the body consumes, so a
     * CAPTURING wrapper would inherit `v->fmin` unchanged (A_CAP's arm's own
     * reading); an ATOMIC one must not, because the cut makes the body's
     * choice final and the follow is not allowed to influence it. */
    vm_emit(v, bodyl, a->l, cutl);

    vm_lbl(v, cutl, "atomic group: the body's FIRST success -- cut, and never "
                    "reconsider");
    vm_cut(v, mslot, "cut: the group is committed; every choice point the body "
                     "created is discarded, dead or not");
    vm_goto(v, next);

    /* The follow is back in force AFTER the cut: `next` and everything past it
     * are outside the group and prune normally. Only the body was scoped. */
    v->fmin = sf;
    v->fdyn = sd;
}

/* ---- [M6.6.2] THE LOOKAROUND ---------------------------------------------
 *
 * `(?=X)` `(?!X)` `(?*X)` `(?<=X)` `(?<!X)` `(?<*X)` — all six, since wave D
 * landed the back-step seam entry. Design: docs/design/lookaround_design.md
 * §3. TWO functions: `vm_look_behind` below emits §3.4's per-branch back-step
 * chain, and `vm_look` after it is the whole construct.
 *
 * A lookaround is A SUB-MATCH WHOSE RESULT IS A VERDICT AND WHOSE POSITION IS
 * DISCARDED, and every line below follows from that one sentence. It is not a
 * new kind of matching — the body is the same AST `vm_emit` already walks,
 * emitted with ordinary frames — so unlike a backreference it needs no new
 * operation. What it needs is A CUT AND A POSITION RESTORE, plus (behind
 * only) a BACK-STEP and an END-CHECK.
 *
 *   POSITIVE ATOMIC (§3.2) — `vm_atomic`'s shape plus a saved cursor:
 *
 *     L_entry:  RX_SET(SLOT_LOOK_MARKk, run->resume_depth)   // BEFORE any push
 *               RX_SET(SLOT_LOOK_POSk,  scan_position)       // trailed, like the mark
 *               goto L_body
 *     L_body:   <X>                              -> L_ok
 *     L_ok:     RX_CHARGE_WORK(depth - mark);  RX_CUT(SLOT_LOOK_MARKk)
 *               scan_position = (size_t)slot_values[SLOT_LOOK_POSk];
 *               goto L_next
 *
 *   THE TWO `RX_SET`/restore LINES ARE THE ENTIRE DIFFERENCE between `(?>ab)c`
 *   and `(?=ab)c`, which is the strongest form §3's central claim can take.
 *
 *   NEGATIVE (§3.3) — the same, with ONE FRAME PUSHED FIRST AND NO SNAPSHOT
 *   MACHINERY AT ALL, which is the finding that makes `vm_look` short:
 *
 *     L_entry:  RX_SET(SLOT_LOOK_MARKk, run->resume_depth)
 *               RX_PUSH(&&L_neg_ok, scan_position)      // "the body failed"
 *               goto L_body
 *     L_body:   <X>                              -> L_body_won
 *     L_body_won:   RX_CHARGE_WORK(...); RX_CUT(SLOT_LOOK_MARKk); goto rx_fail
 *     L_neg_ok: goto L_next
 *
 *   `RX_PUSH` records the cursor AND `trail_depth`, and the fail label
 *   restores the first and rewinds to the second before jumping (:6061-6073,
 *   emitted verbatim into every VM artifact). So arriving at `L_neg_ok` means
 *   the cursor is already back and every capture the body wrote is already
 *   undone — no position slot, no capture snapshot. MEASURED that this is the
 *   right semantics: `(?!(a)x)ab` on "ab" is (0,2) with g1 UNSET, and
 *   `(?!(a)x)(a)` on "ab" is (0,1) with g1 unset and g2=(0,1) (the second cell
 *   proves the answer is READ rather than truncated by libpcre2's
 *   trailing-unset rule).
 *
 *   THE `L_body_won` CUT IS NOT AN OPTIMISATION. It discards the body's frames
 *   AND the `L_neg_ok` frame, because the mark was taken before the push. If
 *   it did not, the failing assertion would leave a live choice point that
 *   later resumes at `L_neg_ok` and lets the whole pattern proceed AS IF THE
 *   NEGATIVE ASSERTION HAD HELD — the exact wrong answer. Sabotage row S124.
 *
 *   NON-ATOMIC (§3.6) — the atomic shape MINUS the cut, and nothing else:
 *
 *     L_entry:  RX_SET(SLOT_LOOK_POSk, scan_position)   // no mark: nothing is cut
 *               goto L_body
 *     L_body:   <X>                              -> L_ok
 *     L_ok:     scan_position = (size_t)slot_values[SLOT_LOOK_POSk];
 *               goto L_next
 *
 *   It is correct without further machinery for a reason worth stating: when
 *   the follow fails, a frame inside the body resumes, the body reaches a
 *   SECOND success, and control arrives at `L_ok` AGAIN — where the slot is
 *   re-read and the cursor restored again. The slot survives that round trip
 *   because `vm_set` wrote it (trailed) BEFORE any body frame was pushed, so
 *   every body frame's `trail_mark` is above the slot's trail entry and no
 *   rewind to a body frame can undo it; a rewind to a frame BELOW the
 *   assertion does undo it, which is exactly when it should be. MEASURED, on
 *   "abab": `(?*(a|ab))\1$` is (2,4) where `(?=(a|ab))\1$` is NOMATCH.
 *
 * THREE PROPERTIES OF THE SHAPE, each with the line that makes it true — they
 * are `vm_atomic`'s three, restated because a reader must not have to go and
 * check that they still hold:
 *
 *  1. THE MARK'S `RX_SET` PRECEDES EVERY `RX_PUSH`, the negative form's own
 *     included. It also makes the mark TRAILED, which is what makes NESTING
 *     and RE-ENTRY work: an outer backtrack restores the slot and this entry
 *     label re-sets it on every entry, so `(?=a|b)*c` marks independently per
 *     iteration. The same is true of the POS slot and it has to be —
 *     `(?=(?=a)b)c` has two live position slots at once.
 *  2. `RX_CUT` IS AN ASSIGNMENT, NOT A `min()`. Correct while
 *     `resume_depth >= mark` at every cut site, which holds because control
 *     cannot reach the cut after a pop below the entry frame — such a pop
 *     jumps to a resume label OUTSIDE the assertion — and nested marks are
 *     monotone by construction.
 *  3. NOTHING REWINDS THE TRAIL, AND THAT IS THE SEMANTICS. Captures written
 *     inside a POSITIVE lookaround are RETAINED on success and UNDONE on an
 *     outer failure. MEASURED both ways: `(?=(a))a` on "a" is (0,1) with
 *     g1=(0,1); `(?:(?=(a))x|(a))` on "ab" is (0,1) with g1 UNSET and
 *     g2=(0,1). Only RETENTION discriminates — a cut that wrongly rewound the
 *     trail gets the UNDO half right by accident.
 *
 * THE FOLLOW IS SCOPED ACROSS THE BODY, AND NOT BECAUSE OF THE CUT (§3.2.1,
 * R33 C1-1). This is the one silent miscompile in §3 and the attribution is
 * the part that matters. `vm_atomic`'s own header attributes its identical
 * save-zero-restore to the CUT — "the group matches X's own first success, so
 * the choice must be made without peeking at the follow" — and THAT REASON
 * DOES NOT TRANSFER. Here the reason is the OVERLAP: a lookahead's follow
 * starts at the assertion's ENTRY position, so the body's bytes and the
 * follow's bytes are THE SAME BYTES and `body_remaining + fmin` DOUBLE-COUNTS
 * them. That argument is untouched by deleting the cut, which is why the
 * NON-ATOMIC arm below scopes just as hard as the atomic one.
 *
 * WHAT AN UNSCOPED BODY WOULD ANSWER, measured against both oracles:
 *
 *   (?=(a+)b)a+b  on "aab"  truth (0,3) g1=(0,2)  unscoped: body bound 1+2=3
 *                                                 -> MISSED MATCH
 *   (?!(a+)b)a+b  on "aab"  truth NOMATCH         unscoped: the body is pruned
 *                                                 to fail, so the NEGATIVE
 *                                                 assertion SUCCEEDS
 *                                                 -> FALSE MATCH
 *
 * The negative row is the dangerous one: an unsound prune inside a negative
 * assertion turns "the body could not be shown to match" into "the assertion
 * holds". Sabotage row S132 is its detector, and that row's anchor has to
 * include this function's own text — `v->fmin = 0; v->fdyn = NULL;` is the
 * SAME TWO LINES `vm_atomic` carries.
 *
 * RESTORED ON EVERY RETURN PATH, not at one label (R33 V-8). `vm_look` still
 * has a SINGLE EXIT and the restore sits on it, and wave D kept that property
 * on purpose rather than attaching the restore to a label some path skips:
 * the per-branch lookbehind chain is emitted by a HELPER that returns
 * normally, and every branch leaves through the same `L_ok` the lookahead
 * arm uses. There is no return path in this section that does not pass the
 * two restore lines at `vm_look`'s end.
 *
 * `vm_cut` IS REUSED UNCHANGED, on the argument `atomic_groups_design.md` §3.1
 * established and this construct consumes rather than re-proves: the
 * no-trail-rewind invariant rests on FRAME ARITHMETIC, not on possessify's
 * §2.2 verdict. A lookahead's cut discards frames that are NOT dead, exactly
 * as an atomic group's does — which is the semantics, and is what §2.2's
 * atomicity discriminator measures. */
/* [VLOOKBEHIND] One lookbehind's per-branch labels, allocated by
 * `vm_look_behind`: today's three for every branch, and the candidate loop's
 * four (`far`, `try`, `adv`, `n`) for a VARYING branch only, so an artifact
 * with no varying branch numbers its labels as it always did. `n` is -1 on
 * the last branch, whose exhaustion is `rx_fail`. */
typedef struct { int *b, *body, *end, *far, *try_, *adv, *n; } VmLbLabels;

/* [VLOOKBEHIND] A varying branch's candidate set-up, emitted after its
 * nearest back-step (vlookbehind.md §5.1): records the nearest start in the
 * trailed slot `lox` ONCE per evaluation, steps back to the farthest start
 * the seam reaches within `hi - lo` more characters (retried one shorter on
 * the sentinel: UTF-8 only, dead under the byte backend where the count is
 * exact), and pushes the first candidate's frame. `<p>_lb_count` is written
 * and read only here, before the first push, so it needs no trail. */
static void vm_look_behind_far(Vm *v, int i, int lox, int lo, int hi,
                               const VmLbLabels *L)
{
    const VmLocal kx = { VL_LB_COUNT, 0, 0, 0 };
    const char *kn = pcrec_vm_local_name(v->sb, kx);
    const int d = hi - lo;

    vm_set(v, lox, "(ptrdiff_t)scan_position",
           "lookbehind: the NEAREST candidate start, trailed, written once "
           "per evaluation");
    pcrec_vm_b_lset(v->sb, kx, VLO_ASSIGN,
                    vm_rolef(v, "scan_position < %d ? scan_position : %d", d, d),
                    0, false);
    vm_ev(v, VE_NOTE, 0, 0, vm_rolef(v,
          "lookbehind: the far step's count, min(%d, the nearest start) -- "
          "exact under the byte backend, an upper bound under UTF-8", d));
    vm_lbl(v, L->far[i], "lookbehind: step back to the FARTHEST candidate start");
    vm_work(v, kn, "work charge: the far back-step, charged as its count");
    pcrec_vm_b_seek_local(v->sb, VSK_BACKSTEP, kx);
    vm_ev(v, VE_NOTE, 0, 0,
          "lookbehind: the ENCODING SEAM's back-step to the FARTHEST start, "
          "a run-time count");
    pcrec_vm_b_branch(v->sb, vm_condf(v, "scan_position != %s_BACK_STEP_NONE", v->p),
                      pcrec_vm_tgt_label(L->try_[i], false));
    vm_ev(v, VE_ASSERT, L->try_[i], 0,
          "lookbehind: the farthest start exists: try it first");
    pcrec_vm_b_seek(v->sb, VSK_RESTORE, vm_slot_expr(v, lox), 0);
    pcrec_vm_b_lset(v->sb, kx, VLO_ASSIGN, vm_rolef(v, "%s - 1", kn), 0, false);
    vm_ev(v, VE_NOTE, 0, 0,
          "lookbehind: the far step ran off the subject or into an ill-formed "
          "run: retry one shorter -- dead under the byte backend, where the "
          "count min(hi - lo, LO) is exact");
    vm_goto(v, L->far[i]);
    vm_lbl(v, L->try_[i], "lookbehind: try this candidate start");
    vm_push(v, L->adv[i],
            "lookbehind: the candidate's retry -- the next candidate is one "
            "character nearer");
    vm_goto(v, L->body[i]);
}

/* [VLOOKBEHIND] A varying branch's retry and exhaustion blocks (§5.1):
 * `L_adv_i`, reached only by popping the candidate frame, tests whether the
 * nearest start `lox` was the candidate just tried and otherwise steps one
 * CHARACTER nearer through the seam's `$_fwd_step`, bounded by the cursor in
 * `POS`; `L_n_i` restores the cursor from `POS` for the next branch. The last
 * branch has no `L_n_i`: its exhaustion is `rx_fail`, whose pop restores its
 * own position. */
static void vm_look_behind_retry(Vm *v, int i, bool last, int pslot, int lox,
                                 const VmLbLabels *L)
{
    const char *posx = vm_slot_expr(v, pslot);
    vm_lbl(v, L->adv[i],
           "lookbehind: the next candidate, one character nearer (reached "
           "only by popping this branch's candidate frame)");
    pcrec_vm_b_branch(v->sb, vm_condf(v, "scan_position == (size_t)slot_values[%s]",
                                      vm_slot_expr(v, lox)),
                      last ? pcrec_vm_tgt_fail() : pcrec_vm_tgt_label(L->n[i], false));
    vm_ev(v, VE_NOTE, 0, 0,
          "lookbehind: the nearest start was tried -- this branch is exhausted");
    pcrec_vm_b_seek(v->sb, VSK_STEP_CHAR, posx, 0);
    vm_ev(v, VE_NOTE, 0, 0,
          "lookbehind: one CHARACTER nearer, never past the cursor");
    vm_work(v, "1", "work charge: one candidate step");
    vm_goto(v, L->try_[i]);
    if (last) return;
    vm_lbl(v, L->n[i], "lookbehind: this branch is exhausted -- back to the cursor");
    pcrec_vm_b_seek(v->sb, VSK_RESTORE, posx, 0);
    vm_ev(v, VE_NOTE, 0, 0,
          "lookbehind: the cursor restored from the assertion's position slot");
    vm_goto(v, L->b[i + 1]);
}

/* ONE BRANCH of the lookbehind chain above: step back to a candidate start
 * through the encoding seam, run the branch FORWARD through `vm_emit`, and
 * re-check at the END-CHECK that it finished exactly where the assertion
 * started. Two emission rows, selected by the stored width pair through
 * `vm_lb_varies` (vlookbehind.md §5.1b's declared table, not a constant
 * fold):
 *
 *   ONE-LENGTH (`lo == hi`, today's bytes): one candidate `k` back; a
 *   non-last branch pushes the NEXT-BRANCH frame at the cursor; a failed
 *   end-check on the negative arm returns RX_R_INTERNAL.
 *
 *   RANGE (`lo < hi`, §5.1's cursor-rung loop): the NEAREST start `lo` back
 *   is written once to the trailed slot `LO_i`; the far count `<p>_lb_count
 *   = min(hi - lo, LO_i)` steps back to the FARTHEST start (retried one
 *   shorter on the seam's sentinel, UTF-8 only); each candidate pushes a
 *   frame at itself and its retry `L_adv_i` steps one CHARACTER nearer
 *   (`$_fwd_step`, bounded by the cursor) until `LO_i` was tried; a failed
 *   end-check declines on both polarities; every exit restores the cursor
 *   from `POS` (`L_n_i`) or leaves by `rx_fail`.
 *
 * `last` (derived from `i` and `m`) sends the final branch's failures to
 * `rx_fail`. The label arrays and `br` are the caller's, indexed here and
 * never written. Read `vm_look_behind`'s own header for notes 1 and 3, which
 * this function's emitted text is governed by. */
static void vm_look_behind_branch(Vm *v, const Ast *a, int i, int m, int okl,
                                  int pslot, const Ast **br,
                                  const VmLbLabels *L)
{
    const bool neg = a->u.look.neg;
    const bool range = vm_lb_varies(a, i);
    const int hi = a->u.look.widths[i].hi;
    /* The FIRST back-step's count, which is also the guard's: the width of a
     * one-length branch, the nearest start of a varying one. */
    const int k = a->u.look.widths[i].lo;
    const bool last = (i + 1 == m);
    const int *bl = L->b, *bodl = L->body, *endl = L->end;
    /* The nearest-start slot, in emission order: the count pass sized the
     * sub-block by the same `vm_lb_varies` test, one per varying branch. */
    const int lox = range ? vm_take_lblow(v) : -1;

    if (range)
        vm_lbl(v, bl[i], vm_rolef(v,
               "lookbehind branch %d of %d, width %d..%d: candidates farthest "
               "first", i + 1, m, k, hi));
    else
        vm_lbl(v, bl[i], vm_rolef(v,
               "lookbehind branch %d of %d, fixed width %d: step back and run "
               "the branch FORWARD%s", i + 1, m, k,
               last ? " (the LAST branch: no retry frame)" : ""));

    /* The start-of-subject guard. ABSOLUTE, never relative to startpos —
     * see this function's header, note 1, and sabotage row S135.
     *
     * NOT EMITTED FOR A ZERO-WIDTH BRANCH, and that is the CONDITION
     * being unsatisfiable rather than an exception carved out for one
     * body shape: "fewer than 0 characters precede the cursor" is false
     * for every cursor, and `scan_position` is a `size_t`, so the emitted
     * test would be `scan_position < 0` — which gcc proves false under
     * `-Wextra` (`-Wtype-limits`) and the harness's `-Werror` generated
     * build then REFUSES. Found by `(?<=)x` and `(?<!)x`, §2.6's
     * degenerate bodies, which are legal in both oracles and ship. The
     * back-step call and its sentinel check are still emitted at width 0,
     * because D58's rule is about WHERE the arithmetic lives and not
     * about whether this particular constant makes it a no-op. */
    if (last) {
        if (k > 0)
            pcrec_vm_b_branch(v->sb, vm_condf(v, "scan_position < %d", k), pcrec_vm_tgt_fail());
        /* A NOTE AND NOT AN `assert`, and the reason is the listing's
          * own convention rather than taste: `VE_ASSERT` renders
          * "-> L<a>" and `a` is the label taken when the assertion HOLDS
          * (the `^` and `(?m)^` arms set it to `next`). These three sites
          * leave by `rx_fail`, which is not a label id, so an ASSERT event
          * here would print a confident `-> L0` naming a label the code
          * never jumps to. */
        vm_ev(v, VE_NOTE, 0, 0, k > 0 ? vm_rolef(v,
              "lookbehind: fewer than %d characters precede the cursor, "
              "and this is the last branch -- the assertion fails here", k)
              : "lookbehind: a ZERO-WIDTH branch, so no start-of-subject "
                "guard is emitted -- the condition it would test is false "
                "for every cursor");
    } else {
        if (k > 0) {
            pcrec_vm_b_branch(v->sb, vm_condf(v, "scan_position < %d", k),
                        pcrec_vm_tgt_label(bl[i + 1], false));
            vm_ev(v, VE_ASSERT, bl[i + 1], 0, vm_rolef(v,
                  "lookbehind: fewer than %d characters precede the "
                  "cursor, so try the next branch", k));
        } else {
            vm_ev(v, VE_NOTE, 0, 0,
                  "lookbehind: a ZERO-WIDTH branch, so no start-of-subject "
                  "guard is emitted -- the condition it would test is "
                  "false for every cursor");
        }
        if (!range)
            vm_push(v, bl[i + 1],
                    "lookbehind: the NEXT-BRANCH continuation -- this branch's "
                    "body failing retreats into the branch written after it");
    }

    if (!range)
        vm_work(v, vm_rolef(v, "%d", k),
                "work charge: the back-step, charged as the "
                "compile-time width rather than the runtime cost "
                "so the accounting does not depend on the "
                "encoding backend");
    else if (k > 0)
        vm_work(v, vm_rolef(v, "%d", k),
                "work charge: the back-step, charged as the back-step's "
                "count");

    /* THE SEAM CALL. Never `scan_position - k` here: that is byte
     * arithmetic which is correct today and silently wrong under a UTF-8
     * backend, it is what D58 scope item 3 exists to prevent, and the
     * [M6.6] plan row forbids it in its own text. Sabotage row S133
     * inlines it and the [M5-SEAM] fixture-declared per-site count is its
     * only possible detector, because inlining changes NO ANSWER under
     * this backend. ONE builder line for both rows' first back-step. */
    const VmTgt k_none = range && !last ? pcrec_vm_tgt_label(L->n[i], false)
                                        : pcrec_vm_tgt_fail();
    pcrec_vm_b_seek(v->sb, VSK_BACKSTEP, NULL, k);
    vm_ev(v, VE_NOTE, 0, 0, range
          ? vm_rolef(v, "lookbehind: the ENCODING SEAM's back-step to the "
                        "NEAREST start, %d character%s", k, k == 1 ? "" : "s")
          : vm_rolef(v, "lookbehind: the ENCODING SEAM's back-step, %d "
                        "character%s", k, k == 1 ? "" : "s"));
    pcrec_vm_b_branch(v->sb, vm_condf(v, "scan_position == %s_BACK_STEP_NONE", v->p),
                k_none);
    vm_ev(v, VE_NOTE, 0, 0, range
          ? vm_rolef(v, "lookbehind: fewer than %d characters precede: try "
                        "the next branch -- dead under the byte backend, "
                        "where the guard above is exact", k)
          : "lookbehind: the back-step ran off the start of the subject -- "
            "dead under the byte backend, where the guard above is exact");
    if (range)
        vm_look_behind_far(v, i, lox, k, hi, L);
    else
        vm_goto(v, bodl[i]);

    /* The body, forward, through `vm_emit` unchanged (§3.5(3)). */
    vm_emit(v, bodl[i], br[i], endl[i]);

    vm_lbl(v, endl[i], neg && !range
           ? "lookbehind END-CHECK (negative): the branch must finish "
             "exactly where the assertion started. On THIS polarity a "
             "declined branch would be the assertion SUCCEEDING, i.e. a "
             "FALSE MATCH, so a disagreement returns HARD"
           : range
           ? "lookbehind END-CHECK: the candidate must finish exactly where "
             "the assertion started, or this candidate declines"
           : "lookbehind END-CHECK: the branch must finish exactly where "
             "the assertion started -- the only runtime evidence that the "
             "width analysis and this emission agree");
    {
        /* K38: `vm_slot_expr` is arena-owned and cannot truncate, so
         * there is no size here to get wrong. It used to be a hand-picked
         * 64, which silently truncated -- its content reaches prefix +
         * "_" + a 47-byte slot name, 108 bytes at the legal maximum. */
        const char *sl = vm_slot_expr(v, pslot);
        if (neg && !range) {
            /* [DD-14 wave A commit 2] RX_R_INTERNAL, not RX_R_FRAMES --
             * see this function's header comment, note 3, "WHICH
             * RX_R_*". Below PCREC_ERR_FLOOR: not a give-up, the
             * artifact's own inconsistency check firing. A VARYING
             * branch's end-check can fail on a correct compiler, so it
             * declines instead (§5.3). */
            pcrec_vm_b_branch(v->sb, vm_condf(v, "scan_position != (size_t)slot_values[%s]", sl),
                        pcrec_vm_tgt_return("INTERNAL"));
            vm_ev(v, VE_NOTE, 0, 0,
                  "lookbehind end-check FAILED on the negative arm -- a "
                  "hard return (RX_R_INTERNAL, below the give-up floor) "
                  "rather than a decline, because a decline here is a "
                  "false match");
        } else {
            pcrec_vm_b_branch(v->sb, vm_condf(v, "scan_position != (size_t)slot_values[%s]", sl),
                        pcrec_vm_tgt_fail());
            vm_ev(v, VE_NOTE, 0, 0, range
                  ? "lookbehind end-check FAILED -- this candidate declines"
                  : "lookbehind end-check FAILED -- this branch declines");
        }
    }
    vm_goto(v, okl);
    if (range)
        vm_look_behind_retry(v, i, last, pslot, lox, L);
}

/* Emits a lookbehind's branch chain: each fixed-width branch tried in written order, in a forward scan starting `k_i` bytes back.
 *
 * [M6.6.2 wave D] THE LOOKBEHIND's BRANCH CHAIN (design §3.4), emitted here
 * rather than inline in `vm_look` because it is the one part of this
 * construct that is a LOOP over a table and everything else is straight-line.
 *
 * Per TOP-LEVEL BRANCH `i` of fixed width `k_i`, in WRITTEN ORDER (§2.4 level
 * 1 — MEASURED: `(?<=(a)|(aa))c` on "aac" reports g1=(1,2) and
 * `(?<=(aa)|(a))c` reports g1=(0,2), so the FIRST branch written wins in
 * both, whichever is longer):
 *
 *     L_bi:     if (scan_position < k_i) goto L_b(i+1);   // not enough subject
 *               RX_PUSH(&&L_b(i+1), scan_position)        // retry the NEXT branch
 *               RX_CHARGE_WORK(k_i)
 *               scan_position = $_back_step(subject, subject_length,
 *                                           scan_position, k_i);
 *               if (scan_position == $_BACK_STEP_NONE) goto rx_fail;
 *               goto L_bodyi
 *     L_bodyi:  <B_i>                                     -> L_endi
 *     L_endi:   if (scan_position != (size_t)slot_values[POS]) <decline>
 *               goto L_ok
 *
 * and the LAST branch pushes nothing and sends both of its failure paths to
 * `rx_fail` — for `(?<=` that is the assertion failing, and for `(?<!` it is
 * the pop of the `L_neg_ok` frame, i.e. the assertion HOLDING (§3.3's wrapper
 * needs no second shape: running out of branches IS ordinary failure).
 *
 * WHY FORWARD-PLUS-END-CHECK AND NOT A REVERSE MACHINE (§3.5), in one line
 * each, because an implementer will ask: pcrec's reverse pass is a DFA over
 * the CAPTURE-ERASED pattern and a lookbehind body may contain captures
 * (measured: `(?<=(a)(b))c` on "abc" reports g1=(0,1) g2=(1,2)), a
 * backreference and nested lookaround, none of which survive erasure; a
 * reverse VM would be a SECOND emitter over a mirrored AST, whose measured
 * cost is `revdet.c`'s `rd_node` clearing `Ast.possessive` on the reversed
 * copy; and the forward body reuses `vm_emit` UNCHANGED, so every rung, prune
 * and budget charge works inside a lookbehind on the day it works outside one.
 * The price is stated rather than hidden: `m` branches run the body up to `m`
 * times per candidate position, bounded by the compile-time constant Σk_i.
 *
 * THREE THINGS IN THIS SHAPE ARE NOT THE FIRST THING A READER EXPECTS.
 *
 * 1. `scan_position < k_i` IS THE START-OF-SUBJECT GUARD, AND IT READS THE
 *    ABSOLUTE POSITION, NEVER `startpos`. A lookbehind READS SUBJECT BYTES
 *    BEFORE THE SEARCH WINDOW and that is the semantics, not an oversight —
 *    MEASURED in both oracles: `(?<=a)b` on "ab" AT STARTPOS 1 MATCHES (1,2),
 *    and `(?<!a)b` on the same input at the same startpos does NOT. Clamping
 *    this to `scan_position - startpos < k` is sabotage row S135, whose
 *    prediction is that `startpos.rxt`'s `ms` cells go red while every
 *    startpos-0 cell stays green. The guard is emitted AS WELL AS delegated
 *    to the seam entry's sentinel because a `size_t` compare against a
 *    compile-time constant is free and because the branch has somewhere
 *    better to go than failure — the NEXT branch.
 *
 * 2. THE SENTINEL CHECK IS FOR THE BACKEND THAT DOES NOT EXIST YET (§4.2(3),
 *    R33 C1-4). Under the byte backend the guard above is EXACT, so
 *    `$_BACK_STEP_NONE` can never come back and this comparison is dead code
 *    that changes no answer — which is exactly why sabotage row S134 deleting
 *    it is a CODEGEN row rather than a behavioural one. Under UTF-8, `k`
 *    characters is at least `k` bytes, so the guard still soundly rejects but
 *    stops being exact, and this check is what keeps the shape correct.
 *    IT LEAVES BY `rx_fail` RATHER THAN BY `goto L_b(i+1)`, and the design's
 *    own sketch had the latter: the assignment has already CLOBBERED
 *    `scan_position` with the sentinel, so a direct jump would run the next
 *    branch's guard against `(size_t)-1` and back-step from there — and the
 *    frame pushed two lines up would be left live to retry that branch a
 *    SECOND time. `rx_fail` pops that very frame, which restores both the
 *    cursor and the trail and lands on `L_b(i+1)`, which is the retry the
 *    push was written for.
 *
 * 3. THE END-CHECK IS PROVABLY REDUNDANT FOR THE SUBSET THIS MODULE SHIPS AND
 *    IS EMITTED ANYWAY. A branch with `cwmin == cwmax == k` consumes exactly k
 *    bytes on every successful path, so a body started at `pos - k` that
 *    succeeds ends at `pos` and this comparison cannot fail on a correct
 *    compiler. It is emitted because it is THE ONLY RUNTIME EVIDENCE that
 *    `pcrec_cwmax` — this module's one piece of genuinely new analysis — agrees
 *    with what the emitter did with it, and because it stops being redundant
 *    the day the variable-length follow-on lands.
 *
 *    AND ITS FAILURE ACTION SPLITS BY POLARITY (R33 C1-5; Frank's ASK 2
 *    ruling). For `(?<=X)` a declined branch is the assertion FAILING, so a
 *    wrong width degrades to a clean no-match — weaker than an abort, far
 *    better than a miscompile, and the cheap `goto rx_fail` is right. For
 *    `(?<!X)` a declined branch is the assertion SUCCEEDING, so a wrong width
 *    is a FALSE MATCH indistinguishable from a legitimate non-match: on that
 *    arm the end-check would BE the miscompile it exists to prevent. So the
 *    negative arm returns HARD out of the matcher instead.
 *
 *    WHICH `RX_R_*` — [DD-14] WAVE A COMMIT 2 (D71 item 1) MINTS THE CODE
 *    THIS SITE NEEDS, RATHER THAN ELIMINATING AMONG ONES THAT DON'T FIT.
 *    Before this commit D49 gave the artifact exactly three give-up codes —
 *    `RX_R_STEPS`, `RX_R_FRAMES`, `RX_R_WORK` — and none of the three MEANS
 *    "internal error"; this site used `RX_R_FRAMES` by ELIMINATION (the one
 *    least entangled with this module's own measured failure modes — S127's
 *    `RX_R_STEPS` prediction, §3.7's `RX_R_WORK` prediction), a compromise
 *    kept only until the code space had room for the honest answer. D49
 *    reserves everything strictly below `PCREC_ERR_FLOOR` for "a future
 *    abort semantic", and THIS IS EXACTLY THAT SEMANTIC: not a give-up (no
 *    resource was exhausted) but the artifact catching its own analysis
 *    disagreeing with its own emission — `pcrec_cwmax` said one width, the
 *    emitter walked another. `RX_R_INTERNAL` (`PCREC_ERR_INTERNAL`, -6, BELOW
 *    the floor) is minted for exactly this shape. A composed call site
 *    honouring F2's `if (ret < PCREC_ERR_FLOOR) __builtin_trap();` traps on
 *    it — that IS the design, not a gap this site works around. The SAFETY
 *    property the ASK 2 ruling asked for is unchanged: a hard return out of
 *    the matcher is not a false match, whichever code carries it.
 *
 * THE BRANCH NODES ARE WALKED HERE AND THE WIDTHS ARE NOT RE-DERIVED. §3.1(c)
 * stores `u.look.widths` precisely so this function does not recompute them;
 * what it must still do is find the branch SUBTREES, because `vm_emit` needs
 * them. They come from `pcrec_lookbehind_branches` (mod_lookaround.c), the
 * one split `la_widths` also reads, so index `i` pairs branch `i` with
 * `widths[i]` by construction: it peels exactly `nbranch - 1` spine nodes
 * from the END (a flat alternation is LEFT-NESTED) and takes what is left as
 * branch 0, which may itself be an alternation (K123); a spine SHORTER than
 * `nbranch` is `pcrec_ctx_fail`, not a silently mispaired table. */
static PCREC_OWN_FRAME void vm_look_behind(Vm *v, const Ast *a, int okl,
                                           int mslot, int pslot)
{
    const int m = a->u.look.nbranch;

    /* [DD-14.LB] AND THIS IS NOW A LIVE DETECTOR RATHER THAN A GUARD AGAINST
     * THE IMPOSSIBLE. `widths == NULL` on a lookbehind is the PENDING state
     * (internal.h's `u.look.widths`): the parse hook records it when the body
     * carries an `A_CALL` and `pcrec_postresolve` (src/opt/postresolve.c)
     * fills it in. So the two ways here are "the hook did not run" and "the
     * post-resolution pass did not run", and BOTH are named — a compiler that
     * lost the second pass would otherwise emit a back-step of width zero for
     * a lookbehind it never checked, which is a miscompile and not a
     * diagnostic. Sabotage row S-LB1 deletes the pass and lands here. */
    if (m < 1 || a->u.look.widths == NULL)
        pcrec_ctx_fail(v->cx, 0, "internal error: a LOOKBEHIND reached vm_look with "
                           "no width table -- the parse hook did not run, or "
                           "its deferred width re-check did not");
    if (pslot < 0)
        pcrec_ctx_fail(v->cx, 0, "internal error: a LOOKBEHIND reached vm_look with "
                           "no position slot -- the end-check has nothing to "
                           "compare against");

    /* THE SEAM, CONSULTED BEFORE THE CALL IS EMITTED, exactly as the `A_BREF`
     * arm consults it and for that arm's reason: an emitter may route a
     * construct through a residual entry only if the BACKEND declares that
     * entry callable from an engine body. Unreachable for the byte backend,
     * which declares this one `true`; it is the NEXT backend this line is
     * for. */
    if (!pcrec_enc_entry_engine_callable(
            pcrec_enc_by_id(v->cx->opt->encoding), PCREC_ENCE_BACK_STEP))
        pcrec_ctx_fail(v->cx, 0,
                 "internal error: this encoding's back-step is not declared "
                 "engine-callable, so a lookbehind cannot be routed through "
                 "the seam from an engine body");
    v->enc_mask |= PCREC_ENCE_BACK_STEP;
    /* [VLOOKBEHIND] the candidate loop's forward step, the same consult. */
    if (vm_lb_nvaries(a) > 0) {
        if (!pcrec_enc_entry_engine_callable(
                pcrec_enc_by_id(v->cx->opt->encoding), PCREC_ENCE_FWD_STEP))
            pcrec_ctx_fail(v->cx, 0,
                     "internal error: this encoding's forward step is not "
                     "declared engine-callable, so a varying lookbehind cannot "
                     "be routed through the seam from an engine body");
        v->enc_mask |= PCREC_ENCE_FWD_STEP;
    }

    /* The label table lives in the ARENA, not in this frame: this frame
     * sits on the recursion of a nested lookbehind (the branches are emitted
     * from here), so a table on the stack here would be paid at every level
     * ([DD-10], limits.md §3.10). The frame is its own (`PCREC_OWN_FRAME`,
     * K146) so that a nest with no lookbehind pays none of it. */
    Arena *ar = &v->cx->arena;
    const Ast **br = pcrec_arena_alloc(ar, (size_t)m * sizeof *br);
    VmLbLabels *L = pcrec_arena_alloc(ar, sizeof *L);
    int *col = pcrec_arena_alloc(ar, 7 * (size_t)m * sizeof *col);
    L->b = col;  L->body = col + m;  L->end = col + 2 * m;
    L->far = col + 3 * m;  L->try_ = col + 4 * m;  L->adv = col + 5 * m;
    L->n = col + 6 * m;
    pcrec_lookbehind_branches(v->cx, a->l, m, br);
    /* Today's three labels for every branch; the candidate loop's four only
     * for a VARYING branch (`n` not on the last), so an artifact with no
     * varying branch numbers every later label as it always did. */
    for (int i = 0; i < m; i++) {
        L->b[i]    = vm_label(v);
        L->body[i] = vm_label(v);
        L->end[i]  = vm_label(v);
        L->far[i] = L->try_[i] = L->adv[i] = L->n[i] = -1;
        if (vm_lb_varies(a, i)) {
            L->far[i]  = vm_label(v);
            L->try_[i] = vm_label(v);
            L->adv[i]  = vm_label(v);
            if (i + 1 < m) L->n[i] = vm_label(v);
        }
    }

    vm_goto(v, L->b[0]);

    for (int i = 0; i < m; i++)
        vm_look_behind_branch(v, a, i, m, okl, pslot, br, L);
    (void)mslot;
}

/* Emits one lookaround assertion — all four polarity/direction
 * combinations (lookahead/lookbehind × positive/negative), atomic or not —
 * dispatching each branch to `vm_emit`/`vm_look_behind`. §3.2.1's save/
 * zero/restore around the body (`v->fmin`/`fdyn`) is what stops the
 * assertion's own scan-edge accounting leaking into the caller's; the
 * lookbehind branches additionally record a mark slot and re-check the
 * cursor lands exactly where the width analysis said it would (the
 * "END-CHECK", this function's only runtime evidence that the two agree). */
static PCREC_OWN_FRAME void vm_look(Vm *v, int entry, const Ast *a, int next)
{

    /* §3.2.1 — SAVE, ZERO, and (at the single exit below) RESTORE. */
    const char *sd = v->fdyn;
    long long   sf = v->fmin;
    v->fmin = 0;
    v->fdyn = NULL;

    const bool neg    = a->u.look.neg;
    const bool atomic = a->u.look.atomic;
    const bool behind = a->u.look.behind;

    /* The two families, allocated per shape off the shared predicates. -1 is
     * "this shape does not take one", and every use below is guarded. */
    const int mslot = vm_look_needs_mark(a) ? vm_slot_lookmark(v, v->nlookmark++) : -1;
    const int pslot = vm_look_needs_pos(a)  ? vm_slot_lookpos(v,  v->nlookpos++)  : -1;

    const int okl = vm_label(v);
    const int negokl = neg ? vm_label(v) : -1;

    /* THE ENTRY LABEL'S ROLE IS THE LISTING'S RECORD OF THE THREE FLAGS
     * (design §11's wave-A2 amendment: `--emit-ir` renders the VEvent stream,
     * so a lookaround's listing is whatever this function records). One call
     * writes the emitted C comment and the VE_LABEL event, so the two cannot
     * drift about what this construct is. */
    vm_lbl(v, entry,
           neg    ? (behind ? "negative lookbehind: record the resume-stack depth to cut back to (BEFORE any push), the cursor the END-CHECK compares against, then push the body-failed continuation"
                            : "negative lookahead: record the resume-stack depth to cut back to (BEFORE any push), then push the body-failed continuation")
           : atomic ? (behind ? "positive lookbehind (atomic): record the resume-stack depth to cut back to, and the cursor to come back to (which is also what the END-CHECK compares against)"
                              : "positive lookahead (atomic): record the resume-stack depth to cut back to, and the cursor to come back to")
                    : (behind ? "positive lookbehind (NON-ATOMIC): record the cursor to come back to; nothing is cut, so no mark slot is allocated and the per-branch retry frames STAY LIVE"
                              : "positive lookahead (NON-ATOMIC): record the cursor to come back to; nothing is cut, so no mark slot is allocated"));

    if (mslot >= 0)
        vm_set(v, mslot, "(ptrdiff_t)run->resume_depth",
               "lookaround cut mark (resume-stack depth at the assertion's entry)");
    if (pslot >= 0)
        vm_set(v, pslot, "(ptrdiff_t)scan_position",
               "lookaround: the cursor to restore -- the assertion consumes nothing");
    if (neg)
        vm_push(v, negokl, "negative lookaround: the BODY-FAILED continuation "
                           "-- reaching it means the assertion HOLDS");

    /* The body's follow-min is ZERO, not the assertion's — see this function's
     * header. Emitted through `vm_emit` like any other subtree, which is why
     * §3.7's budget needs nothing new to count its work.
     *
     * A LOOKBEHIND SENDS EVERY BRANCH TO THE SAME `okl`, so the tail below is
     * one shape for both directions: what changes is how control GETS there
     * (one body, or `m` back-step-then-body branches), never what happens
     * once it has. */
    if (behind) {
        vm_look_behind(v, a, okl, mslot, pslot);
    } else {
        const int bodyl = vm_label(v);
        vm_goto(v, bodyl);
        vm_emit(v, bodyl, a->l, okl);
    }

    if (neg) {
        vm_lbl(v, okl, "negative lookaround: the body SUCCEEDED, so the "
                       "ASSERTION FAILS -- cut away the body's frames AND the "
                       "body-failed continuation, then fail");
        vm_cut(v, mslot, "cut: the assertion has failed; the body-failed "
                         "continuation must not survive to be resumed later");
        vm_fail(v);

        vm_lbl(v, negokl, "negative lookaround: the body is EXHAUSTED, so the "
                          "assertion HOLDS -- the fail label's pop of this "
                          "frame has already restored the cursor and rewound "
                          "every capture the body wrote");
        vm_goto(v, next);
    } else {
        vm_lbl(v, okl, atomic
               ? "positive lookaround: the body's FIRST success -- cut, "
                 "restore the cursor, and never reconsider"
               : "positive lookaround (NON-ATOMIC): a body success -- restore "
                 "the cursor, leaving the body's choice points LIVE so a "
                 "later failure can re-enter and reach a DIFFERENT success");
        if (atomic)
            vm_cut(v, mslot, "cut: the assertion is committed; every choice "
                             "point the body created is discarded, dead or not");
        {
            const char *sl = vm_slot_expr(v, pslot);
            pcrec_vm_b_seek(v->sb, VSK_RESTORE, sl, 0);
            vm_ev(v, VE_NOTE, 0, 0,
                  "lookaround: the position is DISCARDED -- the cursor goes "
                  "back to the assertion's entry");
        }
        vm_goto(v, next);
    }

    v->fmin = sf;
    v->fdyn = sd;
}

/* [DD-14 wave B+C] `W`, THE ACTIVATION-PRIVATE RESTORE SET (design §5.3a).
 *
 *   W(g) = every SLOT INSTANCE the EMITTED REGION for g can write,
 *          union W(h) for every h that region calls,
 *          MINUS slots 0 and 1.
 *
 * IT IS NOT "THE CAPTURE SLOTS", AND THAT ANSWER IS MEASURED WRONG RATHER
 * THAN MERELY INCOMPLETE — the row this design had refuted TWICE, by two
 * different executions:
 *
 *   `SLOT_GROUP<n>_PENDING`  a LOST MATCH. `^(a(?1)?b)\1$` on "aabbaabb"
 *                            answers nomatch where 10.46 answers (0,8): the
 *                            backreference MARKS group 1, so it lowers
 *                            publish-at-close, and the inner activation
 *                            overwrites the outer's pending value. 11/2.
 *   `SLOT_CUT_MARK<n>`       SIX FALSE MATCHES, and the false-match set is
 *                            EXACTLY the non-atomic control's language:
 *                            `^((?>a(?1)?))a$` starts matching "aa".."aaaaaaaa"
 *                            because the inner activation's mark overwrites
 *                            the outer's, so the outer's `RX_CUT` — an
 *                            ASSIGNMENT — becomes a no-op and the atomic group
 *                            stops being atomic. 4/6.
 *
 * EVERY FAMILY IS THE SAME SHAPE: each is written at a construct's ENTRY and
 * read at that construct's EXIT, and two ACTIVATIONS of one construct are
 * NESTED rather than sequential, so the inner write is still in the slot when
 * the outer reads it. Five of the seven families replicate PER EMITTED COPY,
 * not per lexical construct (`^((?>a)){3}$` has ONE atomic group and FOUR cut
 * marks), which is why the set is built from the COUNTER RANGES this region's
 * own `vm_count_slots` pass consumed rather than from a walk over its nodes.
 *
 * SLOTS 0 AND 1 ARE EXCLUDED BY CONSTRUCTION rather than by a filter: the
 * capture half below starts at group 1, and no other family's base reaches
 * below `2 * (ngroups + 1)`. §3.4(b) MEASURED why it matters — `\K` is NOT
 * restored by a return (`^(a\Kb)(?1)$` on "abab" is (3,4)) and pcrec spells
 * `\K` as a write to `RX_SLOT_WHOLE_START`, which is slot 0. A return that
 * restored "everything the callee wrote" would answer (0,4).
 *
 * AND `g`'s OWN CAPTURE SLOTS ARE MEMBERS, which an earlier draft left out and
 * the design's own prototype refuted: `^((a)(?1)?(b))$` on "aabb" is g1 =
 * (0,4), so the recursive call OVERWROTE group 1's start with 1 and the return
 * put 0 back. Without them the matcher reports g1 = (1,4) — a wrong span on a
 * correct match, which no `m`/`n` expectation catches and only a `g` line
 * does. */
typedef struct { int guard, low, lblow, mark, rev, ctr, lookmark, lookpos; } VmSnap;

/* The per-family slot counters as they stand RIGHT NOW — `nguard`, `nlow`,
 * `nmark`, `nrev`, `nctr`, `nlookmark`, `nlookpos`. Taken either side of a
 * region's emission so the save-set build can turn "what this region
 * allocated" into slot RANGES. It reads the RUNNING counters, not the family
 * totals, which is why it is only ever useful in pairs. */
static VmSnap vm_snap(const Vm *v)
{
    VmSnap s;
    s.guard = v->nguard; s.low = v->nlow; s.lblow = v->nlblow; s.mark = v->nmark;
    s.rev = v->nrev; s.ctr = v->nctr;
    s.lookmark = v->nlookmark; s.lookpos = v->nlookpos;
    return s;
}

/* Walks `a`'s AST, calling `on_cap` once per capturing group reachable without crossing a subroutine-call boundary.
 *
 * [EP2-E0] THE CALLEE-BODY CAPTURE WALK, written ONCE.
 *
 * The ONE rule that must not be got wrong is **STOP AT `A_CALL`**:
 * `src/opt/callgraph.c`'s header records that following `.body` from a bare
 * walker "hangs the COMPILER" on `(a(?1))`; what a nested call writes arrives
 * instead through the closure walk over the GRAPH (`vm_reach`), which
 * terminates by construction.
 *
 * Its callback (`vm_own_group`) records GROUP numbers, once per region and
 * before the slot layout exists: a SPLICE has to know the SIZE of its save
 * block before the counting pass runs. Slot indices are made from those
 * groups later (`vm_w_caps`), with no second walk of the tree.
 *
 * Spines are walked ITERATIVELY (D10/DD-10/K20) and recursion is only into
 * items hanging off them. */
static void vm_walk_caps(Vm *v, const Ast *a,
                         void (*on_cap)(Vm *, int g, void *), void *u)
{
    for (;;) {
        switch (a->k) {
        case A_CLASS: case A_EMPTY: case A_EOL:
        case A_CTX: case A_GSTART: case A_KRESET:
        case A_BREF: case A_CALL:
        case A_VAR:
        case A_CALLOUT:
            return;
        case A_CAP:
            on_cap(v, a->u.cap.no, u);
            a = a->l;
            continue;
        case A_REP: case A_ATOMIC: case A_LOOK:
        case A_WCLASS:   /* [CLS-TREE] S3: its byte child holds no group */
            a = a->l;
            continue;
        case A_CAT: case A_ALT: {
            const AKind k = a->k;
            const Ast *t = a;
            for (; t->k == k; t = t->l) vm_walk_caps(v, t->r, on_cap, u);
            a = t;
            continue;
        }
        case A_BOOL:
            PCREC_FILTER_EACH(f, a) vm_walk_caps(v, f->body, on_cap, u);
            a = a->l;
            continue;
        }
        return;
    }
}

/* A growable int list in the compile's arena. */
typedef struct { int *v; int n, cap; } VmInts;

/* Appends `x` to `l`. */
static void vm_ints_push(Vm *v, VmInts *l, int x)
{
    if (l->n == l->cap) {
        const int nc = l->cap ? 2 * l->cap : 16;
        int *nv = pcrec_arena_alloc(&v->cx->arena, (size_t)nc * sizeof *nv);
        if (l->n) memcpy(nv, l->v, (size_t)l->n * sizeof *nv);
        l->v = nv;
        l->cap = nc;
    }
    l->v[l->n++] = x;
}

/* qsort order of two ints. */
static int vm_int_cmp(const void *a, const void *b)
{
    const int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}

/* The runs being collected by `vm_own_group`. */
typedef struct { VmRun *r; int n, cap; int from; } VmRuns;

/* The `vm_walk_caps` callback that records one group number of a region's own
 * body, extending the last run where it can: a body's groups are numbered
 * together, so a region is one run however many groups it holds. */
static void vm_own_group(Vm *v, int g, void *u)
{
    VmRuns *w = u;
    if (g <= 0 || g > v->ngroups) return;
    if (w->n > w->from) {
        VmRun *t = &w->r[w->n - 1];
        if (g == t->lo - 1) { t->lo = g; return; }
        if (g == t->hi + 1) { t->hi = g; return; }
        if (g >= t->lo && g <= t->hi) return;
    }
    if (w->n == w->cap) {
        const int nc = w->cap ? 2 * w->cap : 16;
        VmRun *nr = pcrec_arena_alloc(&v->cx->arena, (size_t)nc * sizeof *nr);
        if (w->n) memcpy(nr, w->r, (size_t)w->n * sizeof *nr);
        w->r = nr;
        w->cap = nc;
    }
    w->r[w->n++] = (VmRun){ g, g };
}

/* How many capture-half slots group `g` is: its pair, and its PENDING slot
 * when it is marked. */
static int vm_grp_slots(const Vm *v, int g)
{
    return 2 + (vm_marked(v, g) ? 1 : 0);
}

/* Puts target `r` into the walk. */
static void vm_reach_add(Vm *v, int r)
{
    v->in_rgn[r] = true;
    v->reach_end[r].n = 0;
    v->reach_own += v->rgn_own[r];
    v->reach_q[v->reach_n++] = r;
}

/* Takes the walk back to its first `n` targets and `ng` groups. */
static void vm_reach_back(Vm *v, int n, int ng)
{
    while (v->reach_n > n) {
        const int r = v->reach_q[--v->reach_n];
        v->in_rgn[r] = false;
        v->reach_own -= v->rgn_own[r];
    }
    while (v->reach_ng > ng) {
        const int g = v->reach_grp[--v->reach_ng];
        v->in_grp[g] = false;
        v->reach_cap -= vm_grp_slots(v, g);
    }
}

/* THE CLOSURE WALK: every target region `i` reaches through calls, itself
 * among them, into `v->reach_q`, and every group any of them can write, each
 * once, into `v->reach_grp`; `reach_cap` and `reach_own` are their slots.
 *
 * It goes on from the last walk where it can (K219: walked from nothing at
 * every target, a chain of n cost n * n). A target `c` with `reach_end[c].n`
 * set stands in the walk at the end of a stretch from the walk's start that is
 * exactly what `c` reaches. If `i` or one of its cycle is `c` or calls it, `i`
 * reaches that whole stretch, and no call leads out of it, so it is kept and
 * only the rest is walked. Taking the walk back leaves every shorter stretch
 * whole, and a target taken out and put in again has no stretch until its own
 * walk ends. THE ORDER of the two lists therefore depends on what was asked
 * before; a reader sorts. THE ORDER ASKED IN moves the cost and never the
 * answer. `vm_plan_regions` and `vm_build_region_saves` ask in the call
 * graph's callees-first order, a target's largest callee last (`cg_order`,
 * src/opt/callgraph.c). `vm_splice_w` asks as sites are emitted, callers
 * before callees; the save it writes for each slot pays for the walk, which
 * the `regions` record does not count (it is printed before emission). */
static void vm_reach(Vm *v, int i)
{
    int nm, nc, n = 0, ng = 0;
    const int *m = pcrec_callgraph_cycle(v->cg, i, &nm);
    for (int k = 0; k < nm; k++) {
        const int *c = pcrec_callgraph_callees(v->cg, m[k], &nc);
        for (int x = -1; x < nc; x++) {
            const int r = x < 0 ? m[k] : c[x];
            if (v->in_rgn[r] && v->reach_end[r].n > n) {
                n  = v->reach_end[r].n;
                ng = v->reach_end[r].ng;
            }
        }
        v->reach_steps += nc;
    }
    vm_reach_back(v, n, ng);
    if (!v->in_rgn[i]) vm_reach_add(v, i);
    for (int h = n; h < v->reach_n; h++) {
        const int j = v->reach_q[h];
        for (int x = v->rgn_runoff[j]; x < v->rgn_runoff[j + 1]; x++)
            for (int g = v->rgn_run[x].lo; g <= v->rgn_run[x].hi; g++) {
                v->reach_steps++;
                if (v->in_grp[g]) continue;
                v->in_grp[g] = true;
                v->reach_cap += vm_grp_slots(v, g);
                v->reach_grp[v->reach_ng++] = g;
            }
        const int *c = pcrec_callgraph_callees(v->cg, j, &nc);
        for (int k = 0; k < nc; k++)
            if (!v->in_rgn[c[k]]) vm_reach_add(v, c[k]);
        v->reach_steps += 1 + nc;
    }
    for (int k = 0; k < nm; k++) {
        v->reach_end[m[k]].n  = v->reach_n;
        v->reach_end[m[k]].ng = v->reach_ng;
    }
}

/* Appends the last walk's CAPTURE half of W, in slot indices: each group's
 * pair, and its pending slot when it is marked. */
static void vm_w_caps(Vm *v, VmInts *w)
{
    for (int k = 0; k < v->reach_ng; k++) {
        const int g = v->reach_grp[k];
        vm_ints_push(v, w, 2 * g);
        vm_ints_push(v, w, 2 * g + 1);
        if (vm_marked(v, g)) vm_ints_push(v, w, vm_slot_pend(v, g));
    }
}

/* Walks `a`'s AST, calling `on_call` once per `A_CALL` node reachable without descending into a nested call's own body.
 *
 * [EP2-E0] THE `A_CALL`-PUBLISHING WALK, written ONCE — and a SEPARATE walker
 * from `vm_walk_caps` on purpose, because the `A_CALL` edge policy is the
 * opposite one and the constness differs with it.
 *
 * `vm_walk_caps` treats `A_CALL` as a STOP-LEAF (the callee's contents arrive
 * through the graph). This walker treats it as an ACT-LEAF: the node itself is
 * the destination, the callback writes it, and the walk still does not follow
 * `.body` — the AST's one back edge, and `src/opt/callgraph.c`'s header
 * records that following it hangs the compiler on `(a(?1))`. Both walkers get
 * the rule right and they get it right DIFFERENTLY; merging them would make
 * one of the two answers silent.
 *
 * Takes `Ast *`, not `const Ast *`: these passes MUTATE the node. Spines are
 * walked ITERATIVELY (D10/DD-10/K20). */
static void vm_walk_calls(Vm *v, Ast *a,
                          void (*on_call)(Vm *, Ast *call, void *), void *u)
{
    for (;;) {
        switch (a->k) {
        case A_CLASS: case A_EMPTY: case A_EOL:
        case A_CTX: case A_GSTART: case A_KRESET:
        case A_BREF:
        case A_VAR:
        case A_CALLOUT:
            return;
        case A_CALL:
            on_call(v, a, u);
            return;
        case A_CAP: case A_REP: case A_ATOMIC: case A_LOOK:
        case A_WCLASS:   /* [CLS-TREE] S3: its byte child holds no call */
            a = a->l;
            continue;
        case A_CAT: case A_ALT: {
            const AKind k = a->k;
            Ast *t = a;
            for (; t->k == k; t = t->l) vm_walk_calls(v, t->r, on_call, u);
            a = t;
            continue;
        }
        case A_BOOL:
            PCREC_FILTER_EACH(f, a) vm_walk_calls(v, f->body, on_call, u);
            a = a->l;
            continue;
        }
        return;
    }
}

/* Publish `W` onto every `A_CALL` node (its size alone on an inlined call,
 * whose list is built at the site): `u.call.save`/`nsave`, read by
 * `vm_call`'s save emission, by `vm_region`'s restore emission and by
 * `vm_cost`'s `2 * |W|` trail charge. Three readers, one write. */
static void vm_publish_saves(Vm *v, Ast *a, void *u)
{
    (void)u;
    int i = pcrec_callgraph_index(v->cg, a->u.call.target);
    if (i < 0)
        pcrec_ctx_fail(v->cx, 0, "internal error: subroutine call to group "
                           "%d is not in the call graph",
                 a->u.call.target);
    a->u.call.save  = v->rgn_w[i];
    a->u.call.nsave = v->rgn_emit[i] ? v->rgn_nw[i] : v->spl_nw[i];
}

/* How many slots of the per-copy families the region between two snapshots
 * owns: the length of the ranges `vm_build_region_saves` lists. */
static int vm_snap_slots(const VmSnap *b, const VmSnap *a)
{
    return (a->guard - b->guard) + (a->low - b->low) + (a->lblow - b->lblow)
         + (a->mark - b->mark) + 3 * (a->rev - b->rev) + (a->ctr - b->ctr)
         + (a->lookmark - b->lookmark) + (a->lookpos - b->lookpos);
}

/* Appends slots `[lo, hi)` to the save set `w`; an empty range is legitimate. */
static void vm_w_range(Vm *v, VmInts *w, int lo, int hi)
{
    for (int i = lo; i < hi; i++) vm_ints_push(v, w, i);
}

/* Every restore line `vm_region` writes is at least this many bytes of code:
 * `    X_SET(0, run->trail[run->resume_stack[run->call_top].trail_mark + 0]` and
 * its tail. A LOWER bound, checked where the lines are written. */
#define VM_RESTORE_MIN_CODE 64

/* Builds each subroutine target's save set `W` -- every slot family a shared callee region can write and must therefore restore on return.
 *
 * [EP2-P3] THE `W` SAVE-SET BUILD, lifted out of `pcrec_emit_vm`.
 *
 * PRODUCES: `v->rgn_w[i]` / `v->rgn_nw[i]` per LINKED target, and — through
 * `vm_publish_saves` — `u.call.nsave` on every `A_CALL` node and `save` on
 * every linked one. A SPLICED target's list is built by `vm_splice_w` when
 * its first site is emitted.
 * READS: `v->cg`, `v->rgn_emit` and the closure walk (`vm_plan_regions`), the
 * slot layout, and the per-region counter SNAPSHOTS.
 *
 * THE SNAPSHOTS ARE PARAMETERS AND HAVE TO BE (EP2 §3.2's correction to lens
 * 11's proposed signature): `before[i]`/`after[i]` are the counter ranges THIS
 * region's own `vm_count_slots` pass consumed, produced by the counting pass
 * INTERLEAVED between `vm_plan_regions` and this one. They are the only place
 * a region's own per-copy slot indices exist, so a `(Vm *, Ast *)`
 * signature cannot express this pass — it would fail at compile time, not at
 * design time.
 *
 * THE INVARIANT A CALLER MUST NOT BREAK: `vm_plan_regions` and the region
 * counting pass both run first, and `vm_memo_region_costs` runs after —
 * `vm_cost`'s call arm charges `2 * |W|` of trail and cannot do so before `W`
 * exists.
 *
 * The three families of member are collected in three different ways and each
 * way is forced by the layout: the CAPTURE slots by a walk (they are indexed
 * by GROUP NUMBER and are shared with the lexical occurrence), the other seven
 * families by the COUNTER RANGES above (they are per EMITTED COPY), and the
 * callees' sets by walking everything the region reaches (`vm_reach`).
 *
 * COST: the lists ARE the emitted restores (`vm_region` writes one per
 * member), so an artifact that fits the emitted-code limit has short ones.
 * One that cannot fit is only COUNTED from the region that takes the running
 * sum past the size stop (K151: a chain of n mutually linked targets restores
 * ~n * n slots), or from the first where the caller already knows it
 * (`count_only`). RETURNS that sum: `vm_plan` refuses on it once the attempt's
 * capacities, which need the counts, are published (K196). Targets in one
 * cycle have one closure, so they share one list. */
static unsigned long long vm_build_region_saves(Vm *v, Ast *root,
                                                const VmSnap *before,
                                                const VmSnap *after,
                                                bool count_only)
{
    const int nt = v->nregion;
    unsigned long long restores = 0;
    vm_reach_back(v, 0, 0);     /* its sum is of the slots counted since */
    for (int i = 0; i < nt; i++) v->rgn_own[i] = vm_snap_slots(&before[i], &after[i]);
    for (int k = 0; k < nt; k++) {
        const int i = pcrec_callgraph_order(v->cg, k);
        const int prev = k ? pcrec_callgraph_order(v->cg, k - 1) : i;
        if (prev != i && pcrec_callgraph_same_cycle(v->cg, prev, i)) {
            v->rgn_w[i]  = v->rgn_w[prev];
            v->rgn_nw[i] = v->rgn_nw[prev];
        } else {
            VmInts w = { NULL, 0, 0 };
            vm_reach(v, i);     /* a spliced target's too: its callers go on from it */
            if (!v->rgn_emit[i]) continue;
            const int n = v->reach_cap + v->reach_own;
            v->rgn_nw[i] = n;
            /* K151: every linked region is emitted once and writes one
             * restore per member (`vm_region`, which holds the line to this
             * minimum). */
            if (pcrec_size_past_stop(v->cx, (restores + (unsigned long long)n)
                                            * VM_RESTORE_MIN_CODE))
                count_only = true;
            if (count_only) { restores += (unsigned long long)n; continue; }
            vm_w_caps(v, &w);
            /* The seven per-copy families, from every LINKED region the walk
             * met. A SPLICED target had no region pass, so its ranges are
             * empty by construction; `vm_splice`'s header derives that a
             * splice's per-copy slots CANNOT need restoring, because two
             * activations of one emitted splice site cannot nest, and
             * §5.3b's two measured counterexamples (the lost match, the six
             * false matches) are both about nested activations of ONE SHARED
             * COPY. */
            for (int h = 0; h < v->reach_n; h++) {
                const int j = v->reach_q[h];
                vm_w_range(v, &w, vm_slot_guard(v, before[j].guard),
                                  vm_slot_guard(v, after[j].guard));
                vm_w_range(v, &w, vm_slot_low(v, before[j].low),
                                  vm_slot_low(v, after[j].low));
                vm_w_range(v, &w, vm_slot_lblow(v, before[j].lblow),
                                  vm_slot_lblow(v, after[j].lblow));
                vm_w_range(v, &w, vm_slot_mark(v, before[j].mark),
                                  vm_slot_mark(v, after[j].mark));
                vm_w_range(v, &w, vm_slot_rev(v, before[j].rev, 0),
                                  vm_slot_rev(v, after[j].rev, 0));
                vm_w_range(v, &w, vm_slot_ctr(v, before[j].ctr),
                                  vm_slot_ctr(v, after[j].ctr));
                vm_w_range(v, &w, vm_slot_lookmark(v, before[j].lookmark),
                                  vm_slot_lookmark(v, after[j].lookmark));
                vm_w_range(v, &w, vm_slot_lookpos(v, before[j].lookpos),
                                  vm_slot_lookpos(v, after[j].lookpos));
            }
            /* ASCENDING, and no member twice: groups are walked once and
             * every other family's ranges are disjoint per region. SLOTS 0
             * AND 1 ARE NEVER MEMBERS (§3.4(b)'s `\K` measurement): groups
             * start at 1 and no family's base reaches below
             * `2 * (ngroups + 1)`. */
            if (w.n) qsort(w.v, (size_t)w.n, sizeof *w.v, vm_int_cmp); /* K232: an empty list is NULL */
            if (w.n != n)
                pcrec_ctx_fail(v->cx, 0, "internal error: a region's save list "
                               "was counted as %d slots and holds %d", n, w.n);
            v->rgn_w[i] = w.v;
        }
        restores += (unsigned long long)v->rgn_nw[i];
    }
    vm_walk_calls(v, root, vm_publish_saves, NULL);
    pcrec_walk_trace("regions", nt, v->reach_steps);
    return restores;
}

/* W of a SPLICED target `i` in slot indices, built when its first site is
 * emitted.
 *
 * [DD-14 wave G, FIX] IT IS THE TRANSITIVE GROUP SET AND NOTHING MORE, and
 * that is not the union of what the regions it reaches save. A spliced site
 * must restore what its inlined body writes that is SHARED with the caller
 * and that NOTHING ELSE restores. A reached LINKED target's per-copy slots
 * are not that: its own `RX_RETURN` restores every slot in ITS `W` before
 * control comes back. What is shared is the CAPTURE PAIRS and the
 * `SLOT_GROUP<n>_PENDING` slots, which are indexed by GROUP NUMBER and are
 * therefore the cells the caller's own lexical occurrence writes. Adding the
 * linked families was a measured bug: `(?:(a{2,5}(?1)?b)((?1)c)){0}(?2)`
 * refused with "the splice save block overflowed (7 of 6 slots)"
 * (tests/recursion/bothlinkage.rxt holds the interaction).
 *
 * `spl_nw[i]` is this set's COUNT, taken before the layout existed; the
 * check below catches a set that moved between the two readings. It cannot
 * catch a set that is WRONG (both sides read one walk): the oracle rows of
 * bothlinkage.rxt do that. */
static const int *vm_splice_w(Vm *v, int i)
{
    if (!v->rgn_w[i]) {
        VmInts w = { NULL, 0, 0 };
        vm_reach(v, i);
        vm_w_caps(v, &w);
        if (w.n) qsort(w.v, (size_t)w.n, sizeof *w.v, vm_int_cmp);
        if (w.n != v->spl_nw[i])
            pcrec_ctx_fail(v->cx, 0, "internal error: the spliced callee for group "
                            "%d reserved %d save slots and needs %d -- the "
                            "pre-pass and the W build disagree about its "
                            "transitive group set",
                     pcrec_callgraph_target(v->cg, i), v->spl_nw[i], w.n);
        v->rgn_w[i] = w.v;
    }
    return v->rgn_w[i];
}

/* A call from region `from` that can run before its activation has consumed a
 * byte: the target, by its place in the cycle's member list. */
typedef struct ZeroCall {
    int                    to;
    const struct ZeroCall *next;
} ZeroCall;

/* Lists the calls of one cycle that a match of `a` can reach with nothing
 * consumed, onto `*out`, and answers whether `a` can end that way too. `pos`
 * is each target's place in the cycle, -1 outside it. */
static bool vm_zero_calls(Vm *v, const Ast *a, const int *pos,
                          const ZeroCall **out)
{
    switch (a->k) {
    case A_CLASS:
        return false;
    case A_WCLASS:
        return vm_zero_calls(v, a->l, pos, out);
    case A_EMPTY: case A_EOL: case A_VAR: case A_CALLOUT: case A_CTX:
    case A_GSTART: case A_BREF: case A_KRESET:
        return true;
    case A_CAP: case A_ATOMIC:
        return vm_zero_calls(v, a->l, pos, out);
    case A_LOOK:
        (void)vm_zero_calls(v, a->l, pos, out);
        return true;
    case A_REP:
        if (a->u.rep.rmax == 0) return true;
        return vm_zero_calls(v, a->l, pos, out) || a->u.rep.rmin == 0;
    case A_CAT: {
        const Ast **el;
        const int n = vm_cat_flatten(v->cx, a, &el);
        for (int j = 0; j < n; j++)
            if (!vm_zero_calls(v, el[j], pos, out)) return false;
        return true;
    }
    case A_ALT: {
        const Ast **br;
        const int n = vm_alt_flatten(v->cx, a, &br);
        bool any = false;
        for (int j = 0; j < n; j++)
            if (vm_zero_calls(v, br[j], pos, out)) any = true;
        return any;
    }
    case A_CALL: {
        const int to = pos[pcrec_callgraph_index(v->cg, a->u.call.target)];
        if (to >= 0) {
            ZeroCall *z = pcrec_arena_alloc(&v->cx->arena, sizeof *z);
            *z = (ZeroCall){ to, *out };
            *out = z;
        }
        return !a->u.call.nonnullable;
    }
    case A_BOOL: vm_no_bool(v, a);
    }
    return true;
}

/* Orders the `n` members of a cycle so that each stands after every member it
 * reaches with nothing consumed; false when there is no such order, which is a
 * recursion that can go round without a byte. */
static bool vm_zero_order(Vm *v, const ZeroCall *const *zero, int n, int *order)
{
    int *callers = pcrec_arena_alloc(&v->cx->arena, (size_t)n * sizeof *callers);
    int at = n, done = n;
    memset(callers, 0, (size_t)n * sizeof *callers);
    for (int j = 0; j < n; j++)
        for (const ZeroCall *z = zero[j]; z; z = z->next) callers[z->to]++;
    for (int j = 0; j < n; j++) if (!callers[j]) order[--at] = j;
    while (done > at)
        for (const ZeroCall *z = zero[order[--done]]; z; z = z->next)
            if (!--callers[z->to]) order[--at] = z->to;
    return at == 0;
}

/* The price of one array over a cycle, gathered member by member. */
typedef struct {
    long long byte;     /* most entries an activation puts on one of its bytes */
    long long loop;     /* ... and its loops' iterations put on theirs */
    long long stand;    /* most the activations that share one position hold */
} CyclePrice;

/* Prices the `n` targets `mem` of one cycle: `v->rgn_cost` for each.
 *
 * WHAT PAYS FOR AN ACTIVATION. Its constant part (`all`) is spent once. If it
 * consumes `lead` bytes of its own before its first call back into the cycle,
 * those bytes are in no other activation, so they pay: while a call is live
 * the activation has not closed (`shut` entries less) and has at least `lead`
 * bytes, and when it is done it has at least `own`. If it can call back with
 * no byte of its own, its first byte pays, and it shares that byte with the
 * activations it stands on at one position, each a different member
 * (`vm_zero_order`), so their prices add along that chain. A loop's iteration
 * is paid by its first byte, which can also be an activation's. An activation that matched EMPTY is
 * the constant part of the call that made it.
 *
 * Where members can call round with no byte consumed there is no price: every
 * number stands at VM_COST_MOST and the ceiling at 1. So too a call back from
 * inside a lookaround (`vm_cost_look`). */
static void vm_cycle_costs(Vm *v, const int *mem, int n, int *pos)
{
    Arena *ar = &v->cx->arena;
    const ZeroCall **zero = pcrec_arena_alloc(ar, (size_t)n * sizeof *zero);
    bool *null = pcrec_arena_alloc(ar, (size_t)n * sizeof *null);
    int *order = pcrec_arena_alloc(ar, (size_t)n * sizeof *order);
    long long (*sum)[2][2] = pcrec_arena_alloc(ar, (size_t)n * sizeof *sum);
    CyclePrice price[2] = { { 0 } };

    for (int j = 0; j < n; j++) {
        pos[mem[j]] = j;
        v->rgn_cost[mem[j]] = (Cost){ .unbounded = true, .growable = true,
                                      .open = true, .recurs = true };
    }
    for (int j = 0; j < n; j++) {
        zero[j] = NULL;
        null[j] = vm_zero_calls(v, pcrec_callgraph_body(v->cg, mem[j]), pos, &zero[j]);
    }
    const bool ends = vm_zero_order(v, zero, n, order);
    for (int k = 0; ends && k < n; k++) {      /* what an empty match leaves */
        const int j = order[k];
        if (!null[j]) continue;
        Cost c;
        vm_cost(v, pcrec_callgraph_body(v->cg, mem[j]), false, &c);
        v->rgn_cost[mem[j]].hf.empty = c.hf.empty;
        v->rgn_cost[mem[j]].ht.empty = c.ht.empty;
    }
    for (int k = 0; ends && k < n; k++) {
        const int j = order[k];
        const Ast *body = pcrec_callgraph_body(v->cg, mem[j]);
        Cost c;
        vm_cost(v, body, false, &c);
        const long long lead = c.recurs ? c.before : 1;
        const long long own  = c.bytes > 0 ? c.bytes : 1;
        const long long close = body->k != A_CAP ? 0
                              : vm_marked(v, body->u.cap.no) ? 2 : 1;
        for (int r = 0; r < 2; r++) {
            const Hold h = r ? c.ht : c.hf;
            const long long shut = r ? v->rgn_nw[mem[j]] + close : 0;
            const long long all = h.empty + h.peak;
            long long byte = 0, stand = 0;
            for (const ZeroCall *z = zero[j]; z; z = z->next) {
                if (sum[z->to][r][0] > byte)  byte  = sum[z->to][r][0];
                if (sum[z->to][r][1] > stand) stand = sum[z->to][r][1];
            }
            if (lead > 0) {
                const long long live = (all - shut + lead - 1) / lead;
                const long long over = (all + own - 1) / own;
                byte = live > over ? live : over;
            } else
                byte += all;
            byte  = pcrec_sat_add(byte, h.first, VM_COST_MOST);
            stand = pcrec_sat_add(stand, all, VM_COST_MOST);
            sum[j][r][0] = byte;
            sum[j][r][1] = stand;
            if (byte  > price[r].byte)  price[r].byte  = byte;
            if (h.per > price[r].loop)  price[r].loop  = h.per;
            if (stand > price[r].stand) price[r].stand = stand;
        }
    }
    for (int j = 0; j < n; j++) {
        Cost *c = &v->rgn_cost[mem[j]];
        c->recurs = false;
        c->hf.peak = ends ? price[0].stand : VM_COST_MOST;
        c->ht.peak = ends ? price[1].stand : VM_COST_MOST;
        c->hf.per   = price[0].byte + price[0].loop;
        c->ht.per   = price[1].byte + price[1].loop;
        c->hf.first = sum[j][0][0];
        c->ht.first = sum[j][1][0];
        cost_clamp(c);
        pos[mem[j]] = -1;
    }
}

/* Fills the per-region cost memo every `A_CALL` arm of `vm_cost` reads.
 *
 * PRODUCES: `v->rgn_cost[i]` for every target.
 * READS: `v->cg`, `v->nregion`, and — through `vm_cost` — everything the
 * layout and the call graph's `nonnullable` have already settled.
 * THE INVARIANT A CALLER MUST NOT BREAK: `vm_plan_regions` runs first (this
 * reads nothing of the closure walk directly, but `vm_cost`'s call arm charges
 * `2 * |W|` of trail, so `vm_build_region_saves` must have published `W`).
 *
 * A CYCLIC TARGET IS `unbounded`: a recursion's depth is data-dependent by
 * nature, so P12's honest-ceiling machinery is reused rather than a number
 * invented, and the cycle is priced as one (`vm_cycle_costs`) once the ceiling
 * is asked for (`hold_len`). Everything else
 * is a finite DAG evaluation, one pass in the call graph's callees-first
 * order, in which a cycle's targets are consecutive. */
static void vm_memo_region_costs(Vm *v)
{
    int *pos = pcrec_arena_alloc(&v->cx->arena, (size_t)v->nregion * sizeof *pos);
    for (int i = 0; i < v->nregion; i++) pos[i] = -1;
    for (int k = 0; k < v->nregion; k++) {
        const int i = pcrec_callgraph_order(v->cg, k);
        if (pcrec_callgraph_cyclic(v->cg, i) && !v->hold_len) {
            v->rgn_cost[i] = (Cost){ .unbounded = true, .growable = true };
        } else if (pcrec_callgraph_cyclic(v->cg, i)) {
            int n;
            const int *mem = pcrec_callgraph_cycle(v->cg, i, &n);
            vm_cycle_costs(v, mem, n, pos);
            k += n - 1;
        } else
            vm_cost(v, pcrec_callgraph_body(v->cg, i), false, &v->rgn_cost[i]);
    }
}

/* How many subject bytes a capacity affords when each byte costs `per`
 * frames: 0 where it does not hold one byte's cost, LLONG_MAX where no byte
 * costs anything, so the smaller of two arrays is the limit (K209). */
static long long vm_ceiling(long long cap, long long per)
{
    return per <= 0 ? LLONG_MAX : cap / per;
}

/* The longest subject whose need, `h` over the whole pattern `c`, a capacity of
 * `cap` entries covers, at least 1; LLONG_MAX where no byte adds to it. The
 * constant part comes off first. The pattern's `fixed` bytes no loop can take
 * are not paid for at `per`. */
static long long vm_hold_reach(const Cost *c, Hold h, long long cap)
{
    const long long left = cap - h.empty - h.peak;
    if (left < 0) return 1;
    if (h.per == 0) return LLONG_MAX;
    const long long n = left / h.per + c->fixed;
    return n < 1 ? 1 : n;
}

/* The longest subject both arrays are sure to be enough for, priced for a
 * subject of `len` bytes: right where the answer is at least `len`. A bounded
 * repeat has two sound prices (`vm_hold_rep`), so the better total counts. */
static long long vm_held(Vm *v, const Ast *root, long long len,
                         long long frames, long long trail)
{
    long long best = 1;
    v->hold_len = len;
    for (int whole = 0; whole < 2; whole++) {
        v->hold_whole = whole;
        if (v->has_calls) vm_memo_region_costs(v);
        Cost c;
        vm_cost(v, root, false, &c);
        const long long f = vm_hold_reach(&c, c.hf, frames);
        const long long t = vm_hold_reach(&c, c.ht, trail);
        const long long n = f < t ? f : t;
        if (n > best) best = n;
    }
    return best;
}

/* What the capacity policy decides, in one value — §2.5's two capacities, the
 * honest ceiling that goes in the stamp, and D49's two budgets.
 *
 * `Cost` and the `fits` predicate are NOT here: they are intermediates the
 * policy consumes on the way to these six and have no reader outside it.
 * Returned rather than written through out-parameters, and NOT stored on
 * `Vm`: only `has_budget` is needed DURING the walk (which is why
 * `vm_plan_capacities` sets that one field on `v` itself), and the rest
 * belong to the emitting tail, so a `Vm` field would widen the struct for
 * no reader. */
typedef struct {
    long long bt_frames, trail_frames, ceiling;
    long long per_byte;   /* the ceiling by the per-byte cost alone, for the K
                           * ladder and `vm_plan_ceiling`; 0: no limit */
    long long budget, work_budget;
    bool      has_budget;
} VmCaps;

/* Decides the artifact's frame/trail/step/work capacity policy from the whole pattern's measured Cost.
 *
 * [EP2 sequence step 9 / lens 11's third proposal] THE CAPACITY AND BUDGET
 * POLICY, lifted out of `pcrec_emit_vm`.
 *
 * PRODUCES: the `VmCaps` above, and the one field the WALK needs — it sets
 * `v->has_budget` itself, because the WORK charge sites are emitted DURING
 * `vm_emit` and cannot read a local of the caller.
 * READS: `cx->opt`'s three knobs (`frame_capacity`, `step_budget`,
 * `work_budget`) and `vm_cost`'s answer for the whole pattern.
 * THE INVARIANT A CALLER MUST NOT BREAK: it runs AFTER `vm_memo_region_costs`
 * — `vm_cost` on the root descends into `A_CALL` and reads `rgn_cost`.
 *
 * EP2 §3.2 calls this a POLICY BLOCK rather than a fixpoint, and that is the
 * right description: everything here is a decision about what the artifact
 * will ENFORCE, taken once, from numbers the passes above settled. */
static VmCaps vm_plan_capacities(Vm *v, const Ast *root)
{
    Ctx *cx = v->cx;
    VmCaps c;
    Cost cost;
    vm_cost(v, root, false, &cost);
    long long bt_frames, trail_frames, per_byte = 0;
    bool fits;
    if (cx->opt->frame_capacity > 0) {
        bt_frames = cx->opt->frame_capacity;
        trail_frames = cx->opt->frame_capacity;
    } else if (cost.unbounded) {
        bt_frames = VM_DEFAULT_RESUME_FRAMES;
        trail_frames = VM_DEFAULT_TRAIL_FRAMES;
    } else {
        bt_frames = cost.frames + 1;
        trail_frames = cost.trail + 1;
        if (bt_frames > VM_MAX_AUTO_RESUME_FRAMES) bt_frames = VM_MAX_AUTO_RESUME_FRAMES;
        if (trail_frames > VM_MAX_AUTO_TRAIL_FRAMES)
            trail_frames = VM_MAX_AUTO_TRAIL_FRAMES;
    }
    if (bt_frames < 1) bt_frames = 1;
    if (trail_frames < 1) trail_frames = 1;

    /* THE STAMP IS ABOUT WHAT THE ARTIFACT ENFORCES, NOT WHAT IT WANTED.
     * A ceiling is owed EXACTLY where the exact requirement does not fit the
     * arrays actually emitted — which covers the unbounded class (where no
     * exact requirement exists) and the large-bounded one (where it exists
     * and is too big) with one rule. A pattern whose requirement DOES fit has
     * no limit to declare, and it alone stamps 0 (K209). Where the depth does
     * not grow with the subject (`--backtrack-frames` under a fixed
     * sequence's need) no per-byte cost exists to divide by, and
     * the least a limit declares, 1, is the value. Getting this wrong in the other direction is what a
     * silent cap looks like: `((a)|b){0,4000}c` is statically bounded at 4000
     * frames, gets the VM_MAX_AUTO_RESUME_FRAMES clamp, and would otherwise have stamped "not applicable". */
    fits = !cost.unbounded && cost.frames + 1 <= bt_frames
                           && cost.trail + 1 <= trail_frames;
    if (!fits) {
        long long a = cost.growable ? vm_ceiling(bt_frames, cost.pf) : LLONG_MAX;
        long long b = cost.growable ? vm_ceiling(trail_frames, cost.pt) : LLONG_MAX;
        per_byte = a < b ? a : b;
        /* no figure at all: the need is over the capacity and does not grow
         * with the subject */
        if (per_byte < 1 || per_byte == LLONG_MAX) per_byte = 1;
    }

    long long budget = cx->opt->step_budget;
    if (budget == PCREC_STEP_BUDGET_DEFAULT) budget = VM_DEFAULT_STEP_BUDGET;
    const bool has_budget = budget != PCREC_STEP_BUDGET_NONE;

    /* [CC-CLANG] IS THERE ANY RESUME FRAME TO POP, ANYWHERE IN THIS PROGRAM.
     * `v.npush` (set by the `vm_count_slots` pre-pass above) counts every
     * `RX_PUSH` site — but deliberately NOT a linked call SITE's own frame
     * (vm_count_slots's `A_CALL` arm: "the call site itself allocates
     * nothing", by design, because a call frame is not a SLOT). `RX_CALL`
     * still increments `run->resume_depth` at run time (see its own
     * comment), so a call-only program can push despite `npush == 0` and
     * both terms are needed. A COUNTER-RUNG-ONLY program (no alternation, no
     * optional copy, no lookaround, no call — the frameless witness is
     * `[a-z]{0,4096}` --engine=vm) has neither, and `resume_depth` can then
     * never become nonzero: the fail label's pop-and-resume block below is
     * unreachable in that program, has no address-of-label expression
     * anywhere in the function, and is what clang refuses ("indirect goto in
     * function with no address-of-label expressions") where gcc accepts it.
     * `has_push` is the gate that omits it there instead of emitting dead
     * dispatch code.
     *
     * [CC-CLANG fix, 2026-09-01] `has_push` is NO LONGER computed here from
     * `v.npush`: the pre-pass's push count is an ESTIMATE whose original
     * consumer is the resume-point cap (where an error is an accounting bug),
     * and the counter rung's unbounded arm measured it NEGATIVE, which made
     * the dispatch-omission gate a miscompile. The gate is now derived from
     * the EMITTED PROGRAM TEXT at `pcrec_emit_vm`'s fail-label
     * emission site — one
     * derivation (the bytes) with the emitter itself as the only writer. */

    /* [ENG-BREP counter-K] The THIRD bound. ONE existence gate in v1 (D49):
     * `--fno-step-budget` suppresses BOTH counters, which is what keeps
     * tests/vm/run_vm_tests.sh:147-157's no-counter pin true exactly as
     * written. `--work-budget=N` is the independent VALUE knob, so the two are
     * separately tunable while they exist; splitting the gate later is purely
     * additive. */
    long long work_budget = cx->opt->work_budget;
    if (work_budget == PCREC_WORK_BUDGET_DEFAULT)
        work_budget = VM_DEFAULT_WORK_BUDGET;
    if (!has_budget) work_budget = PCREC_WORK_BUDGET_NONE;

    /* Set BEFORE the walk, and that is not incidental: the WORK charge sites
     * are emitted DURING vm_emit (at each cut, at each frameless scan
     * completion), unlike the fail label's step charge, which is written after
     * the walk and can simply read the local. */
    v->has_budget = has_budget;

    c.bt_frames = bt_frames;
    c.trail_frames = trail_frames;
    c.ceiling = 0;      /* `vm_plan_ceiling`'s, below */
    c.per_byte = per_byte;
    c.budget = budget;
    c.work_budget = work_budget;
    c.has_budget = has_budget;
    return c;
}

/* Publishes the ceiling an artifact that has a limit declares: the per-byte
 * figure, lowered to what the arrays really hold on a subject that long (K236)
 * and never raised. Exact unless the price depends on the subject's length,
 * and then too low: `vm_plan_ceiling_search` has the rest. */
static void vm_plan_ceiling(Vm *v, const Ast *root, VmCaps *caps)
{
    const long long most = caps->per_byte;
    caps->ceiling = most;
    if (most > 1) {
        v->hold_reads_len = false;
        const long long n = vm_held(v, root, most, caps->bt_frames, caps->trail_frames);
        if (n < most) caps->ceiling = n;
    }
    v->cx->job->vm_subject_ceiling = (SubjectReach){ caps->ceiling, most };
}

/* Raises `vm_plan_ceiling`'s figure to the longest length the price covers.
 * Two things make the price depend on the length: a lookaround whose body
 * grows, and a scan that gives bytes back. It only rises with it, so the
 * answer is found by halving; each step walks the pattern twice, and a cycle's
 * targets once each. */
static void vm_plan_ceiling_search(Vm *v, const Ast *root, VmCaps *caps)
{
    long long lo = caps->ceiling, hi = caps->per_byte;
    if (hi < 2 || !v->hold_reads_len) return;
    while (hi - lo > 1) {
        const long long mid = lo + (hi - lo) / 2;
        if (vm_held(v, root, mid, caps->bt_frames, caps->trail_frames) >= mid) lo = mid;
        else hi = mid;
    }
    caps->ceiling = lo;
    v->cx->job->vm_subject_ceiling.stamp = lo;
}

/* Which targets a SPLICED one reaches, the spliced ones among them: one pass
 * from the callers' end of the call graph's order, where every caller stands
 * before its callees. A cycle is reached whole. */
static const bool *vm_spliced_reach(Vm *v)
{
    bool *need = pcrec_arena_alloc(&v->cx->arena, (size_t)v->nregion * sizeof *need);
    for (int i = 0; i < v->nregion; i++) need[i] = !v->rgn_emit[i];
    int nm, nc;
    for (int k = v->nregion - 1; k >= 0; k -= nm) {
        const int *m = pcrec_callgraph_cycle(v->cg, pcrec_callgraph_order(v->cg, k), &nm);
        bool in = false;
        for (int x = 0; x < nm; x++) in = in || need[m[x]];
        for (int x = 0; in && x < nm; x++) {
            const int *c = pcrec_callgraph_callees(v->cg, m[x], &nc);
            need[m[x]] = true;
            for (int y = 0; y < nc; y++) need[c[y]] = true;
        }
    }
    return need;
}

/* Decides, for every subroutine target, whether it still needs a shared emitted region, and readies the walk that answers what it reaches.
 *
 * [EP2-P2] THE REGION PLAN, lifted out of `pcrec_emit_vm` verbatim: which
 * targets still need a shared region, and each one's OWN groups, from which
 * the closure walk (`vm_reach`) answers its transitive set when asked.
 *
 * PRODUCES: `v->rgn_emit`, `v->has_linked_calls`, `v->rgn_run`/`rgn_runoff`
 * and the walk's scratch, `v->spl_nw`.
 * READS: `v->cg`, `v->nregion`, `v->ngroups`, and `v->pend_of` through
 * `vm_marked`.
 * THE INVARIANT A CALLER MUST NOT BREAK: it runs BEFORE a slot is counted.
 * `vm_count_slots` needs `spl_nw` (a spliced site's save-block size) and the
 * region pre-pass needs `rgn_emit`, so both decisions are made here rather
 * than where they are consumed. `vm_build_region_saves` and
 * `vm_memo_region_costs` read its outputs and therefore follow it.
 *
 * A target every one of whose sites splices needs NO region: no entry label,
 * no exit label, no `RX_RETURN`, no second `goto *` and — the part that
 * matters for the size claim — none of its slot instances. §6.3 makes the
 * linkage a per-TARGET decision, so this is one flag per target and not a
 * survey of sites. */
static void vm_plan_regions(Vm *v)
{
    Ctx *cx = v->cx;
    const int nt = v->nregion;

    v->rgn_emit = pcrec_arena_alloc(&cx->arena, (size_t)nt * sizeof *v->rgn_emit);
    v->has_linked_calls = false;
    for (int i = 0; i < nt; i++) {
        v->rgn_emit[i] = !pcrec_callgraph_spliced(v->cg, i);
        if (v->rgn_emit[i]) v->has_linked_calls = true;
    }

    const size_t zt = (size_t)nt, zg = (size_t)v->ngroups + 1;
    v->rgn_runoff = pcrec_arena_alloc(&cx->arena, (zt + 1) * sizeof *v->rgn_runoff);
    v->reach_q    = pcrec_arena_alloc(&cx->arena, zt * sizeof *v->reach_q);
    v->reach_end  = pcrec_arena_alloc(&cx->arena, zt * sizeof *v->reach_end);
    v->rgn_own    = pcrec_arena_alloc(&cx->arena, zt * sizeof *v->rgn_own);
    v->in_rgn     = pcrec_arena_alloc(&cx->arena, zt * sizeof *v->in_rgn);
    v->reach_grp  = pcrec_arena_alloc(&cx->arena, zg * sizeof *v->reach_grp);
    v->in_grp     = pcrec_arena_alloc(&cx->arena, zg * sizeof *v->in_grp);
    v->spl_nw     = pcrec_arena_alloc(&cx->arena, zt * sizeof *v->spl_nw);
    VmRuns own = { NULL, 0, 0, 0 };
    for (int i = 0; i < nt; i++) {
        v->spl_nw[i] = v->rgn_own[i] = 0;
        v->in_rgn[i] = false;
        v->rgn_runoff[i] = own.from = own.n;
        vm_walk_caps(v, pcrec_callgraph_body(v->cg, i), vm_own_group, &own);
    }
    v->rgn_runoff[nt] = own.n;
    v->rgn_run = own.r;
    memset(v->in_grp, 0, zg * sizeof *v->in_grp);

    /* The spliced targets' save blocks, all of them now. The linked targets a
     * spliced one reaches are walked too, so that every walk goes on from a
     * callee's; the others are not asked here. A spliced target is in no
     * cycle, and one walk of a cycle serves its callers. */
    const bool *need = vm_spliced_reach(v);
    for (int k = 0; k < nt; k++) {
        const int i = pcrec_callgraph_order(v->cg, k);
        if (!need[i]) continue;
        if (k && pcrec_callgraph_same_cycle(v->cg, pcrec_callgraph_order(v->cg, k - 1), i))
            continue;
        vm_reach(v, i);
        if (!v->rgn_emit[i]) v->spl_nw[i] = v->reach_cap;
    }
}

/* Emits a subroutine CALL site: a resume frame carrying the return label, plus trailed self-writes parking the caller's save-set values.
 *
 * [DD-14 wave B+C] THE CALL SITE (design §5.1, §5.3).
 *
 *     L_site:  RX_CALL(&&L_ret, scan_position)   ; a resume frame carrying a
 *                                                 ; RETURN LABEL
 *              RX_SET(W[0], slot_values[W[0]])   ; |W| trailed SELF-writes
 *              ...                               ; parking the caller's values
 *              RX_SET(W[n-1], slot_values[W[n-1]])
 *              goto L_callee_g
 *     L_ret:   <the continuation>
 *
 * THE SAVES COME AFTER THE PUSH AND THE ORDER IS LOAD-BEARING (§5.1). The call
 * frame's `trail_mark` is then EXACTLY the index of the first save, so the
 * return reads `W[j]`'s parked value at `trail[trail_mark + j]` with `j` a
 * compile-time constant — no search, no loop, no runtime slot test. It also
 * means a rewind that ABANDONS the call discards the saves along with the
 * frame that owned them.
 *
 * THE SELF-WRITE IS HOW THE TRAIL BECOMES THE STORAGE, with no new array
 * anywhere. `RX_SET` is `RX_TRAIL` then the write, and `RX_TRAIL` records the
 * old value UNCONDITIONALLY with no same-value elision (P7, quoted at the
 * macro) — so `RX_SET(s, slot_values[s])` leaves the slot UNCHANGED and parks
 * its current value on the trail at a known offset. The restore at the
 * region's exit is itself TRAILED, which is why backtracking INTO a returned
 * call correctly re-establishes the callee's own values (§3.2 requires it;
 * §3.1's per-level cells show it is the observable semantics).
 *
 * WHY THE SET IS `W` AND NOT "THE CAPTURES", and this is the row the design
 * had refuted TWICE: the capture-only version loses `SLOT_GROUP<n>_PENDING`
 * (a LOST MATCH, measured 11/2) and `SLOT_CUT_MARK<n>` (SIX FALSE MATCHES
 * whose language is exactly the non-atomic control's, measured 4/6). `W` is
 * every slot the emitted REGION can write, over the REGION's own indices,
 * minus slots 0 and 1 — `\K` writes slot 0 and is MEASURED not to be restored
 * by a return (§3.4(b)). `vm_region_w` builds it.
 *
 * NOTHING IS CUT HERE. §3.2 MEASURED the call BACKTRACKABLE on 10.46 (atomic
 * before 10.30), with four atomic controls refusing, so the return may not be
 * an `RX_CUT` and the callee's choice points stay live across it. */
static void vm_call(Vm *v, int entry, const Ast *a, int next)
{
    vm_charge(v);
    const int idx = v->cg ? pcrec_callgraph_index(v->cg, a->u.call.target) : -1;
    if (idx < 0 || !v->rgn_lbl)
        pcrec_ctx_fail(v->cx, 0, "internal error: subroutine call to group %d has no "
                           "emitted region", a->u.call.target);

    const int ret = vm_label(v);
    vm_lbl(v, entry, a->u.call.target == 0
                     ? "call the WHOLE PATTERN (anchors included)"
                     : "call a capture group's pattern");
    /* Through a primitive, like every other emitted push: the listing's
     * PROGRAM trace and the artifact are two views of one walk (§10's drift
     * rule), and a call is a thing that EXECUTES. */
    pcrec_vm_b_call(v->sb, ret);
    vm_ev(v, VE_CALL, v->rgn_lbl[idx], ret,
          vm_rolef(v, "call group %d; the frame carries the return label",
                   a->u.call.target));
    v->ncall++;
    for (int j = 0; j < a->u.call.nsave; j++) {
        vm_snapshot(v, a->u.call.save[j],
                    "park this activation's value on the trail (a trailed SELF-write)");
    }
    vm_goto(v, v->rgn_lbl[idx]);
    vm_lbl(v, ret, "the call returned; continue here");
    vm_goto(v, next);
}

/* Emits a subroutine call whose callee is small and acyclic INLINE, with its own private save slots and its own exit.
 *
 * [DD-14 wave G] THE SPLICE (design §6.3, §8.3, S-SR18).
 *
 * A call site whose callee `src/opt/callgraph.c` proved ACYCLIC and small
 * enough emits the callee's body INLINE, WITH ITS OWN EXIT:
 *
 *     L_site:  RX_SET(SPLICE_SAVE[j], slot_values[W[j]])   ; park, j = 0..|W|
 *              goto L_body
 *     L_body:  <the callee's body, emitted here, exiting to L_done>
 *     L_done:  RX_SET(W[j], slot_values[SPLICE_SAVE[j]])   ; restore
 *              goto <the continuation>
 *
 * NO FRAME, NO RETURN LABEL, NO `call_top`, NO SECOND `goto *` — which is the
 * whole point: the specimen's deep-repetition subjects gave up with
 * PCREC_ERR_FRAMES about two thousand iterations in because every `(?&x)`
 * iteration was a resume frame that SURVIVED its return (§5.1). A splice
 * consumes no frame at all.
 *
 * IT MAY SHARE THE BODY AND NEVER THE EXIT (§6.3, §3.5). Nothing here reuses
 * the lexical occurrence's label: the body is emitted afresh at this site with
 * `L_done` as its continuation, so a callee whose lexical home is inside a
 * lookbehind, an atomic group or a negative assertion leaves through ITS OWN
 * exit and not through that construct's. S-SR18's twin sabotages exactly this.
 *
 * ================================================================
 * WHY A SPLICE NEEDS A SLOT FAMILY WHERE THE LINKAGE NEEDS ONLY THE TRAIL
 * ================================================================
 *
 * `vm_call` parks the caller's values with TRAILED SELF-WRITES and the region
 * reads them back at `trail[frame.trail_mark + j]` — a compile-time offset off
 * the ACTIVATION's own frame. A splice has no frame, so it has no anchor, and
 * "the trail entry I wrote |W| entries ago" is not addressable. So this site
 * gets |W| SLOTS of its own and the park/restore are ordinary trailed writes
 * through them — the same shape as all seven existing slot families, whose
 * rule is "written at a construct's ENTRY, read at that construct's EXIT".
 *
 * AND THAT SHAPE IS SOUND ONLY BECAUSE TWO ACTIVATIONS OF ONE EMITTED SPLICE
 * SITE CANNOT NEST, which is a THEOREM about §6.3's eligibility rule and not
 * an assumption:
 *
 *   Between this site's park and its restore, control is inside the callee's
 *   inlined body (or inside what that body calls). For the SAME EMITTED SITE
 *   to be entered again in that window, control must reach this site's
 *   position again, which means reaching the region (or the main body) this
 *   copy lives in. If this copy lives in region R for group r, that requires
 *   the callee C to reach r — and R contains a call to C, so r reaches C.
 *   C and r are then mutually reachable: C IS IN A CYCLE, which §6.3
 *   condition 1 has already excluded. A copy in the MAIN body is reached once
 *   per attempt and cannot be re-entered at all (a `(?R)` is a call to target
 *   0, which gets its own emitted region, not a jump back into the main body).
 *
 * SEQUENTIAL activations DO happen — a splice under a `*` runs many times —
 * and the trail repairs them with no help from this code: activation 1 parks
 * V1, returns; activation 2 parks V2, TRAILED over V1; a backtrack into
 * activation 1's still-live choice point rewinds to a frame pushed INSIDE
 * activation 1's body, which is above activation 1's park and below activation
 * 2's, so the rewind restores V2 -> V1 before control re-enters. Every slot
 * write in this emitter goes through `RX_SET`, which is `RX_TRAIL` then the
 * write with NO same-value elision (P7), so this holds for cut marks and
 * counters exactly as it does for captures.
 *
 * ================================================================
 * WHICH IS WHY `W` IS SMALLER HERE, AND IT IS THE CAPTURE HALF
 * ================================================================
 *
 * §5.3a's `W` for the LINKAGE is every slot the emitted REGION can write,
 * because the region is ONE copy that many activations share and §5.3b
 * MEASURED what dropping the non-capture families costs (a lost match from
 * `SLOT_GROUP<n>_PENDING`, six FALSE MATCHES from `SLOT_CUT_MARK<n>`). Both
 * measurements are about NESTED activations of one copy. A splice's copy is
 * private to this site and cannot nest with itself, so its per-copy families
 * — guards, span lows, cut marks, revdet triples, counters, look marks and
 * look positions, all of which `vm_count_slots` gives FRESH indices to for
 * this inlined copy — need no restore at all.
 *
 * WHAT DOES need restoring is what the inlined body shares with everything
 * else: the CAPTURE PAIRS `(2g, 2g+1)` and `SLOT_GROUP<g>_PENDING`, which are
 * indexed by GROUP NUMBER and are therefore the same slots the caller's own
 * lexical occurrence writes. Restoring them is §3.1's measured semantics —
 * "a subroutine call is CAPTURE-TRANSPARENT" — and it is the ONLY thing that
 * separates a splice from writing the callee's text out by hand.
 *
 * SLOTS 0 AND 1 ARE EXCLUDED BY CONSTRUCTION here as they are there: the
 * capture collection starts at group 1, and §3.4(b) MEASURED that `\K` (which
 * writes slot 0) is NOT restored by a return. */
static void vm_splice(Vm *v, int entry, const Ast *a, int next)
{
    vm_charge(v);
    const int idx = v->cg ? pcrec_callgraph_index(v->cg, a->u.call.target) : -1;
    if (idx < 0 || !a->u.call.body)
        pcrec_ctx_fail(v->cx, 0, "internal error: subroutine call to group %d is "
                           "spliced but has no bound body", a->u.call.target);

    const int base = v->nsplice;
    const int *save = vm_splice_w(v, idx);
    v->nsplice += a->u.call.nsave;
    if (v->nsplice > v->nsplice_total)
        /* K27's class, and the one this family can produce: the pre-pass and
         * this walk disagreed about how many sites there are or how big `W`
         * is, and the next `vm_slot_splice` would name a slot past
         * `RX_NSLOTS`. LOUD, because the alternative is an out-of-bounds write
         * in EMITTED code. */
        pcrec_ctx_fail(v->cx, 0, "internal error: the splice save block overflowed "
                           "(%d of %d slots)", v->nsplice, v->nsplice_total);

    const int body_lbl = vm_label(v);
    const int done_lbl = vm_label(v);

    vm_lbl(v, entry, a->u.call.target == 0
                     ? "splice the WHOLE PATTERN inline (anchors included)"
                     : "splice a capture group's pattern inline");
    for (int j = 0; j < a->u.call.nsave; j++) {
        vm_set(v, vm_slot_splice(v, base + j), vm_slot_ref(v, save[j]),
               "park this site's caller value (a trailed write into this "
               "splice's own save slot)");
    }
    vm_ev(v, VE_CALL, body_lbl, done_lbl,
          vm_rolef(v, "splice group %d inline; no frame, no return label",
                   a->u.call.target));
    v->nsplicesite++;
    vm_goto(v, body_lbl);

    /* THE BODY, WITH THIS SITE'S OWN CONTINUATION. The follow is NOT scoped to
     * zero the way `vm_region`'s is (§5.4): that scoping exists because a
     * SHARED body's follow is UNKNOWN — many callers, different follows, and a
     * prune bound baked from one is wrong for the others. A spliced site has
     * exactly ONE follow and it is right here, so the inlined body gets the
     * same minimum-remaining-length pruning the hand-written body would get,
     * which is the whole claim the splice makes. */
    if (++v->splice_depth > v->nregion)
        pcrec_ctx_fail(v->cx, 0, "internal error: a spliced subroutine call nested "
                           "more than %d deep, so the splice eligibility rule "
                           "admitted a cycle", v->nregion);
    vm_emit(v, body_lbl, a->u.call.body, done_lbl);
    v->splice_depth--;

    vm_lbl(v, done_lbl, "the spliced callee is complete; restore and continue");

    /* ---- [DD-13b.W1.3] RETENTION, AND IT IS BEFORE THE RESTORE ----------
     *
     * D89 addendum 4(2): on a DELIVERING site's return path, the callee's
     * exported spans are copied into THIS SITE's own slots, as trailed
     * writes, BEFORE the ordinary restore puts the caller's values back.
     *
     * THE ORDER IS THE WHOLE MECHANISM. One statement later and the loop
     * below has already overwritten the callee's pairs with the caller's, so
     * the copy would move the caller's own values into the delivered slots —
     * silently, and looking exactly like a working delivery on any pattern
     * where the caller's group happened to be unset.
     *
     * THE DESTINATION IS PER SITE AND THAT IS WHY THIS IS IN `vm_splice`
     * RATHER THAN IN `vm_region`. Two delivering calls of one definition
     * under two site names are two scopes with two slot sets (D89 addendum
     * point 3); a shared region has one exit for every site and could not
     * tell them apart. `src/opt/callgraph.c` FORCES a delivering site to
     * `CALL_SPLICE` for exactly this reason and refuses a delivering call it
     * cannot splice, so reaching here with a delivery and no per-site
     * body is not a state this file has to defend against.
     *
     * THE PAIRS ARE `(2g, 2g+1)`, the capture-pair layout this file already
     * uses, and both halves are copied because a span is two numbers and a
     * half-copied span is a lie in the worse direction (a start with a stale
     * end reads as a match that did not happen). The region is sized by
     * `nstate`'s `2 * (ngroups + 1)` term, and the composer allocated every
     * destination below `cx->ncap`, so no slot here is outside it.
     *
     * A PLAIN CALL CARRIES NO `deliver` AND THIS LOOP EMITS NOTHING —
     * D87 rule 5's "an undeclared call stays capture-transparent at zero
     * cost" held at the emitter rather than argued about. */
    const AstDeliver dl = pcrec_call_deliver(a);
    for (int j = 0; j < dl.n; j++) {
        const int from = dl.from[j];
        const int to   = dl.to[j];
        for (int half = 0; half < 2; half++) {
            vm_set(v, 2 * to + half, vm_slot_ref(v, 2 * from + half),
                   "DELIVER: keep the callee's exported span in this site's "
                   "own slot (trailed, and BEFORE the restore below)");
        }
    }

    for (int j = 0; j < a->u.call.nsave; j++) {
        const char *val = vm_slot_ref(v, vm_slot_splice(v, base + j));
        /* ITSELF TRAILED, which is why backtracking INTO a completed splice
         * re-establishes the callee's own values — §3.2 MEASURED the call
         * BACKTRACKABLE on 10.46 and §3.1's per-level cells show that is the
         * observable semantics. */
        vm_set(v, save[j], val,
               "restore the caller's value, itself TRAILED so a retreat into "
               "this splice re-establishes the callee's own");
    }
    vm_ev(v, VE_RETURN, done_lbl, 0,
          "the splice's own exit (never the lexical occurrence's)");
    vm_goto(v, next);
}

/* Emits one shared callee region -- the body shared by every non-spliced call to one subroutine target -- after the main body, with its own exit.
 *
 * [DD-14 wave B+C] ONE SHARED CALLEE REGION PER DISTINCT CALLED GROUP, EMITTED
 * AFTER THE MAIN BODY, WITH ITS OWN EXIT (design §3.5, §5.4, §6.3).
 *
 * THE EXIT IS THE WHOLE OF §6.3's SPLIT, and §3.5 is why it is a RULE rather
 * than an optimisation. A call reaches the GROUP, not the group's LEXICAL
 * OCCURRENCE, and the occurrence's wrapper is a property of the occurrence:
 * MEASURED on 10.46, `^ab(?<=(ab))(?1)$` matches "abab" (the callee must leave
 * through its OWN exit, not the lookbehind's end-check-cut-and-restore),
 * `^(?!(z|zy))x(?1)c$` matches "xzyc" (it must RETRY inside a region whose
 * lexical home is cut on the assertion's success), and `^(?>(a|ab))z(?1)c$`
 * matches "azabc" (it must GIVE BACK, though its lexical home is atomic). An
 * emitter that let the region fall out through the occurrence's continuation
 * gets all three wrong, and `^(?:(?<g>a|ab)){0}(?&g)c$` has no lexical
 * emission to fall out of at all.
 *
 * THE FOLLOW IS SCOPED TO ZERO ACROSS THE BODY (§5.4), for a reason one
 * construct over from `vm_look`'s: there the follow OVERLAPS the body, here it
 * is UNKNOWN, because a shared body has many callers with different follows
 * and a prune bound baked from one caller's follow is wrong for every other.
 * `vm_emit_fd` saves, zeroes and restores both terms on every path out.
 *
 * THE RESTORE READS THE TRAIL AT A COMPILE-TIME OFFSET off the ACTIVATION's
 * own frame (§5.3c). The saves cannot have been rewound while the activation
 * is live: every frame the body pushed has a `trail_mark` at or above
 * `trail_mark + |W|`, so no rewind that keeps the call alive can reach them,
 * and one that does has popped the call frame itself.
 *
 * AND THE `goto *` IS WRITTEN OUT HERE RATHER THAN HIDDEN IN AN `RX_RETURN`
 * MACRO, which is a deliberate deviation from §5.1's sketch. §5.8's invariant
 * is `goto *` count == 1 + the number of emitted SHARED CALLEE BODIES, and
 * S-SR13 asserts THE RELATION rather than a constant — so it must be
 * assertible over the artifact's TEXT. A macro puts one `goto *` in the
 * definition and none at the uses, which makes the count `1 + (has_calls ? 1 :
 * 0)` and the relation unstateable. Inline, the artifact carries exactly one
 * per region and the check is a grep. */
static void vm_region(Vm *v, int i)
{
    const int g = pcrec_callgraph_target(v->cg, i);
    const Ast *body = pcrec_callgraph_body(v->cg, i);

    vm_emit_fd(v, v->rgn_lbl[i], body, v->rgn_exit[i], 0, NULL);
    vm_lbl(v, v->rgn_exit[i],
           vm_rolef(v, "the callee region for %s returns",
                    g == 0 ? "the whole pattern" : "a capture group"));
    /* THE SENTINEL TEST IS D72's CODE, not a give-up. Reaching a region's exit
     * with no live activation means the artifact's own analyses disagree — a
     * region is only ever entered from the `RX_CALL` two lines above its
     * `goto`, so it is unreachable — and PCREC_ERR_INTERNAL is exactly the
     * "the artifact detected an inconsistency between its own analyses" code
     * D72 minted, strictly below the give-up floor so a caller's raise-a-bound
     * retry cannot loop on it. Without the test the same event is
     * `resume_stack[(unsigned)-1]`, which is K27's class in emitted code.
     * It is FIRST (K36): the restores below and the return both read through
     * `call_top`, and nothing between here and the return writes it. */
    pcrec_vm_b_branch(v->sb, vm_condf(v, "run->call_top >= run->resume_cap"),
                      pcrec_vm_tgt_return("INTERNAL"));
    const size_t floor0 = pcrec_vm_b_code_floor(v->sb);
    for (int j = 0; j < v->rgn_nw[i]; j++) {
        vm_restore(v, v->rgn_w[i][j], j,
                   "restore the caller's value, itself TRAILED so a retreat into "
                   "this callee re-establishes the callee's own");
    }
    if (pcrec_vm_b_code_floor(v->sb) - floor0 <
        (size_t)v->rgn_nw[i] * VM_RESTORE_MIN_CODE)
        pcrec_ctx_fail(v->cx, 0, "internal error: a region's restore line is under "
                       "%d bytes, the minimum its early size refusal counts",
                       VM_RESTORE_MIN_CODE);
    /* [K134] The return jumps back to a label of the CALLER's, which is not a
     * `vm_goto`: a chain of returns writes the restores above once per level
     * and passes no backward goto, so the return carries its own checkpoint. */
    vm_trail_check(v);
    /* THE SECOND INDIRECT JUMP (§5.8), and the amendment to this file's own
     * opening comment: the property that matters is that the indirect jumps
     * are OFF THE HOT PATH — one per backtrack, one per call return — and that
     * there is still no per-byte dispatch, so D13's table-vs-computed-goto
     * arbitration does not arise.
     *
     * THE FRAME IS NOT POPPED. §3.2 MEASURED the call backtrackable, so the
     * callee's choice points must survive the return and so must the return
     * label they will come back through. `call_top` walks DOWN the activation
     * chain to the frame this one was entered from — a linked list through
     * frames that already exist, which is what makes it stable under the frame
     * array's own growth (§5.1 property 2). */
    pcrec_vm_b_return(v->sb);
    vm_ev(v, VE_RETURN, v->rgn_lbl[i], 0,
          "return to the caller through the frame's own label");
}

/* [UCP] U2 THE CONTEXT ASSERTION'S EMITTED FORMS, one row per truth
 * function: which side(s) the test reads, how two sides combine, and whether
 * one side is negated. A table rather than a branch per spelling, and the
 * function is the only key — no row knows whether `\b` or a lookaround
 * produced its node. The two two-sided rows are [M6.2] wave B's `\b`/`\B`
 * text, character for character, so every shipped `\b` artifact is unmoved.
 *
 * [DD-11.5] THE ROWS ARE src/core/ctxfn.def's, the one truth table's VM
 * columns, so a function cannot gain a row without gaining its form. */
enum { VMCTX_BOTH, VMCTX_PREV, VMCTX_NEXT, VMCTX_MLBOL, VMCTX_MLEOL,
       VMCTX_START, VMCTX_END };
typedef struct {
    uint16_t    fn;      /* CTXFN_* */
    int         side;    /* VMCTX_*: which neighbour(s) the test reads */
    const char *join;    /* VMCTX_BOTH: the comparison between the two sides */
    bool        neg;     /* one side: the assertion holds when it is NOT in */
    const char *role;    /* the listing's description */
} VmCtxForm;

static const VmCtxForm vm_ctx_forms[] = {
#define CTXFN_ROW(name, hex, a, b, c, d, e, f, g, h, i, cls, side, join, neg, role) \
    { CTXFN_##name, side, join, neg, role },
#include "core/ctxfn.def"
#undef CTXFN_ROW
};

/* One side's guarded membership test, `(bound && (set test))`. */
static void vm_ctx_side(Vm *v, VmFrag *f, int ci, int side)
{
    pcrec_vm_frag_text(v->sb, f, side == VMCTX_PREV ? "(scan_position > 0 && ("
                                              : "(scan_position < subject_length && (");
    vm_cls_frag(v, f, ci, side == VMCTX_PREV ? "subject[scan_position-1]"
                                             : "subject[scan_position]");
    pcrec_vm_frag_text(v->sb, f, "))");
}

/* A_CTX — `\b`, `\B`, every recognized one-character lookaround, the `(?m)`
 * anchors and the subject pins `^`/`\A`/`\z` — as one guarded test of the
 * byte(s) around the cursor, in the form `vm_ctx_forms` names for the node's
 * truth function. A row that reads no membership (the pins) tests the
 * position alone and interns no set (`vm_ctx_row`'s -1).
 *
 * THE GUARDS ARE IN THE EXPRESSION, and that is R30 m2's correction rather
 * than defensive padding: the natural spelling reads `s[-1]` at `pos == 0`
 * and `s[n]` at `pos == n`, and docs/spec/match_api.md §3.1 makes
 * `(s == NULL, n == 0)` a LEGAL subject — K27's exact class. Out-of-subject
 * counts as NOT IN THE SET, which is what makes the guard and the semantics
 * the same expression.
 *
 * THE SET COMES OUT OF THE CLASS POOL (§7.2 item 3), interned by content, so
 * `\b`'s is `pcrec_cls_word_esc`'s bitmap — the same one `\w` emits — and
 * the two constructs cannot disagree about what a word character is. It is
 * the byte image under §2.3's precondition (`pcrec_enc_set_bytes`), which
 * every producer asked first; failing it here is an internal error. */
static void vm_ctx_row(Vm *v, int entry, uint16_t fn, int si, int next);

static PCREC_OWN_FRAME void vm_ctx(Vm *v, int entry, const Ast *a, int next)
{
    if (!ctxfn_reads_membership(a->u.ctx.fn)) {
        vm_ctx_row(v, entry, a->u.ctx.fn, -1, next);
        return;
    }
    uint8_t bits[32];
    if (!pcrec_enc_set_bytes(pcrec_enc_by_id(v->cx->opt->encoding),
                             a->u.ctx.iv, a->u.ctx.n, bits))
        pcrec_ctx_fail(v->cx, 0, "internal error: a context assertion's set "
                       "is not byte-expressible under this encoding "
                       "(ucp_design.md section 2.3); it needs [UCP] U4");
    int si = vm_cls(v, bits);
    vm_ctx_row(v, entry, a->u.ctx.fn, si, next);
}

/* One context row's test at the cursor, in the form `vm_ctx_forms` names for
 * truth function `fn`, reading class-pool set `si` (-1 for a row that reads
 * no membership: `^`/`\A`/`\z`'s, which test the position alone and intern
 * no set). */
static void vm_ctx_row(Vm *v, int entry, uint16_t fn, int si, int next)
{
    const VmCtxForm *f = NULL;
    for (size_t k = 0; k < sizeof vm_ctx_forms / sizeof vm_ctx_forms[0]; k++)
        if (vm_ctx_forms[k].fn == fn) { f = &vm_ctx_forms[k]; break; }
    if (!f)
        pcrec_ctx_fail(v->cx, 0, "internal error: a context assertion carries "
                       "truth function 0x%x, which has no emitted form",
                       (unsigned)fn);
    vm_lbl(v, entry, NULL);
    vm_ev(v, VE_ASSERT, next, 0, f->role);
    VmFrag c = pcrec_vm_frag();
    if (f->side == VMCTX_BOTH) {
        pcrec_vm_frag_text(v->sb, &c, "(");
        vm_ctx_side(v, &c, si, VMCTX_PREV);
        pcrec_vm_frag_text(v->sb, &c, vm_rolef(v, " %s ", f->join));
        vm_ctx_side(v, &c, si, VMCTX_NEXT);
        pcrec_vm_frag_text(v->sb, &c, ")");
    } else if (f->side == VMCTX_MLBOL) {
        /* [DD-11.5] `(?m)^`, the two rows that read an ABSENT side: the
         * position half is the expression's first disjunct, so `pos == 0`
         * short-circuits before `s[pos-1]` is formed (K27's discipline on the
         * legal `(s == NULL, n == 0)` subject). `pos < n` is NOT a bounds
         * guard — it is the row's `in`/`absent` cell: PCRE2's `(?m)^` does
         * not hold after a newline that ends the string (U11). */
        pcrec_vm_frag_text(v->sb, &c, "scan_position == 0 || (scan_position < subject_length && (");
        vm_cls_frag(v, &c, si, "subject[scan_position-1]");
        pcrec_vm_frag_text(v->sb, &c, "))");
    } else if (f->side == VMCTX_MLEOL) {
        /* `(?m)$`: end of subject, or before ANY newline. `pos == n`
         * short-circuits before `s[pos]`. */
        pcrec_vm_frag_text(v->sb, &c, "scan_position == subject_length || (");
        vm_cls_frag(v, &c, si, "subject[scan_position]");
        pcrec_vm_frag_text(v->sb, &c, ")");
    } else if (f->side == VMCTX_START) {
        /* `^`/`\A` — start of SUBJECT, absolute: it anchors to offset 0
         * whatever startpos was (the emitted contract in lib/pcrec.h). */
        pcrec_vm_frag_text(v->sb, &c, "scan_position == 0");
    } else if (f->side == VMCTX_END) {
        /* `\z` — end of subject, and NOT before a final newline. A position
         * test reading no byte, so it needs none of the guards above. */
        pcrec_vm_frag_text(v->sb, &c, "scan_position == subject_length");
    } else {
        if (f->neg) pcrec_vm_frag_text(v->sb, &c, "!");
        vm_ctx_side(v, &c, si, f->side);
    }
    pcrec_vm_b_branch(v->sb, c, pcrec_vm_tgt_label(next, false));
    vm_fail(v);
}

/* A CAPTURING GROUP's two slot writes and the body between them.
 *
 * [REVW.2 step 12] Extracted verbatim from `vm_emit`'s A_CAP arm (lens 11's
 * F7), beside `vm_alt` / `vm_rep` / `vm_atomic` / `vm_look` / `vm_call`,
 * which the file already named. */
static PCREC_OWN_FRAME void vm_cap(Vm *v, int entry, const Ast *a, int next)
{
    /* §3.2 WRITE ON TRAVERSE: caps[k][0] when control passes the opening
     * position, caps[k][1] when it passes the closing one. Undo is EXACT
     * RESTORE of the previous value, never a clear — the trail, not this
     * site, is where that lives.
     *
     * [M6.5.2] EXCEPT FOR A MARKED GROUP — one a backreference names —
     * where the pair is PUBLISHED TOGETHER AT THE CLOSE
     * (backrefs_design.md §3.2, `vm_slot_pend`'s comment for the two
     * measured refutations of write-on-traverse). The open position goes
     * to the pending slot; the close writes both published slots from it.
     *
     * WRITE-ON-TRAVERSE IS UNOBSERVABLE WITHOUT A BACKREFERENCE, which is
     * why the correction is scoped rather than universal: at match
     * completion every group is closed and the published pair equals what
     * write-on-traverse leaves. The 5,808-cell sweep's backref-free
     * control arm is 0 divergences in BOTH disciplines, and §11.3's
     * byte-identity gate then holds by construction — an unmarked group
     * takes the same two lines it always did. */
    const bool marked = vm_marked(v, a->u.cap.no);
    int inner = vm_label(v), close = vm_label(v);
    vm_lbl(v, entry, vm_rolef(v, "group %d opens", a->u.cap.no));
    /* [ENG-BREP] SUPPRESSED inside a revdet loop's forward scan (v->nocap):
     * a per-iteration write is exactly the trail growth that rung exists to
     * remove, and §3.4's backward walk recovers the value the scan would
     * have left. vm_cost's A_CAP arm reads the same flag, so the emitted
     * code and the number the capacities are sized from cannot disagree.
     *
     * [M6.5.2] THE SUPPRESSION COVERS THE PENDING SLOT TOO, and it must:
     * the pending write and the pair it feeds are ONE publication, so
     * suppressing half of it would leave the backward walk's reconstructed
     * pair sitting beside a stale pending value from an earlier iteration.
     * Writing it as one guarded block is what makes "in step with the
     * pair" structural rather than a rule someone has to remember —
     * sabotage row S118 drops the pending write alone. (The backward
     * walk writes the published pair DIRECTLY, both halves adjacent, so it
     * is already a publication in the sense a reference needs.) */
    if (!v->nocap) {
        if (marked)
            vm_set(v, vm_slot_pend(v, a->u.cap.no), "(ptrdiff_t)scan_position",
                   vm_rolef(v, "group %d open, PENDING until this "
                               "iteration closes", a->u.cap.no));
        else
            vm_set(v, 2 * a->u.cap.no, "(ptrdiff_t)scan_position",
                   vm_rolef(v, "group %d open, written on traverse",
                            a->u.cap.no));
    }
    vm_goto(v, inner);
    vm_emit(v, inner, a->l, close);
    vm_lbl(v, close, vm_rolef(v, "group %d closes", a->u.cap.no));
    if (!v->nocap) {
        if (marked) {
            /* [REVW.2] a FIFTH hand-rolled slot-ref: `slot_values[` +
             * `vm_slot_expr` + `]` is exactly what `vm_slot_ref` (EP2's
             * E1) builds, and E1's own four sites were all in
             * `vm_call`/`vm_splice`, so this one was never reached. */
            vm_set(v, 2 * a->u.cap.no, vm_slot_ref(v, vm_slot_pend(v, a->u.cap.no)),
                   vm_rolef(v, "group %d PUBLISHED: the pair goes out "
                               "together, so a reference never sees a "
                               "half-open span", a->u.cap.no));
        }
        vm_set(v, 2 * a->u.cap.no + 1, "(ptrdiff_t)scan_position",
               vm_rolef(v, "group %d close, written on traverse",
                        a->u.cap.no));
    }
    vm_goto(v, next);
}

/* [K94] WHICH CASELESS SEAM ENTRY a compare calls: the UCP one when UCP is in
 * force at the construct AND the encoding's table carries one, the plain one
 * otherwise. The emitter asks the table, never the encoding (DD-12 (7)). */
static unsigned vm_caseless_entry(const Vm *v, bool ucp)
{
    return ucp && pcrec_enc_has_entry(pcrec_enc_by_id(v->cx->opt->encoding),
                                      PCREC_ENCE_SPAN_CASELESS_UCP)
        ? PCREC_ENCE_SPAN_CASELESS_UCP : PCREC_ENCE_SPAN_CASELESS;
}

/* A BACKREFERENCE: the DUPNAMES resolution chain, the unset test, the seam
 * call and its work charge.
 *
 * [REVW.2 step 12] Extracted verbatim from `vm_emit`'s A_BREF arm (lens 11's
 * F7) — at ~80 lines the largest of the four, and the one whose inline
 * presence hid five of this file's sabotage anchors inside a `switch`. */
static PCREC_OWN_FRAME void vm_bref(Vm *v, int entry, const Ast *a, int next)
{
    /* [M6.5.2] THE COMPARE (backrefs_design.md §3.2.3, §8.3).
     *
     * A chain of tests and a call. It reads the two PUBLISHED slots —
     * never a saved copy — and the trail discipline is what makes that
     * safe: the fail label rewinds to the popped frame's `trail_mark`
     * BEFORE transferring control, so by the time any label runs
     * `slot_values` holds exactly what that path published.
     *
     * THE UNSET TEST IS TOTAL, and only because of publish-at-close.
     * `run_state_init` fills every slot with `PCREC_UNSET` once per search
     * and the trail restores it on every rewind, so a PUBLISHED slot is
     * UNSET iff no live path has published it. Under write-on-traverse the
     * same sentence was FALSE for a re-entered group, and that is R32 E1
     * (see `vm_slot_pend` for the two measured refutations).
     *
     * PCRE2 FAILS on an unset reference; it does not match empty.
     * `^(a)?\1$` on "" is NO MATCH — measured, with python3 `re` agreeing
     * on all eight such cells. `PCRE2_MATCH_UNSET_BACKREF` would flip two
     * of them and is explicitly out of scope (§3.3).
     *
     * THE CHAIN IS §8.3's DUPNAMES RESOLUTION, emitted uniformly. For a
     * reference to a duplicated name, `refs` is the whole name-run in
     * ASCENDING GROUP NUMBER and the rule is "the FIRST member that is
     * SET" — measured against four candidate rules over eighteen cells,
     * with the "yy" cell killing "first by number" and the "xyy" cell
     * killing "last set". PCRE2 does NOT retry later members when the
     * first set one's COMPARE fails, which is what makes this a
     * frame-free if/else chain rather than a choice point. For
     * `nrefs == 1` it degenerates to a single `if`, which is the argument
     * for carrying the set uniformly: the dupnames path is the ordinary
     * path with the chain length at one, not a second, rarer,
     * less-tested path.
     *
     * "SET" INCLUDES SET-TO-EMPTY, and testing only the START slot is what
     * gets that right: `ref_start == ref_end` is a published empty
     * capture, the entry returns 0, and the reference succeeds having
     * consumed nothing. An implementation testing `ref_end > ref_start` as
     * a proxy for "is it set" turns every empty capture into a failure —
     * sabotage row S105.
     *
     * `ref_start <= ref_end` IS STRUCTURAL, not hoped for: a published
     * pair records the start before the body ran and the end after it, so
     * the subtraction the entry makes cannot underflow. That is the whole
     * memory-safety half of publish-at-close, and the entry's contract
     * states the precondition rather than paying for a runtime check.
     *
     * THE SEAM CALL IS NOT AN OPTIMISATION BOUNDARY. The compare must
     * route through the encoding residual FROM BIRTH (D58 scope item 3):
     * an inline `(s[i] | 32) == (s[j] | 32)` here is byte arithmetic that
     * is correct today and silently wrong under a UTF-8 backend, where one
     * captured character can fold to two and the consumed LENGTH stops
     * equalling `ref_end - ref_start`. That is why the entry returns a
     * length rather than a bool, and why there are TWO entries rather than
     * one with a `caseless` flag — D18/D23's rule is that an option
     * compiles away, and D23 measured a runtime fold indirection costing
     * 26% on a pattern with no letters in it. Sabotage row S109 inlines
     * the compare, and the codegen check's fixture-declared per-site count
     * is its only possible detector: inlining changes NO ANSWER under the
     * byte backend. */
    /* NOT named `entry`: that is `vm_emit`'s LABEL parameter, and naming
     * a local after it here shadowed it — `vm_lbl(v, entry, ...)` then
     * emitted the label `PCREC_ENCE_SPAN` (2) instead of the caller's, so
     * every `^(a)\1$`-shaped artifact carried a DUPLICATE LABEL and did
     * not compile. Caught by the corpus within one run; recorded because
     * `-Wall -Wextra` does not include `-Wshadow`. */
    const unsigned seam_entry = a->u.bref.caseless
        ? vm_caseless_entry(v, a->u.bref.ucp) : PCREC_ENCE_SPAN;
    /* THE BACKEND'S OWN DECLARATION IS CONSULTED BEFORE THE CALL IS
     * EMITTED, and this is `engine_callable`'s one consumer on the compile
     * path (enc.h). DD-12 (7) forbids the matching machinery from
     * depending on the encoding, and `tests/codegen`'s [M5-SEAM] check
     * enforces it from OUTSIDE, on the artifact. This is the same rule
     * enforced from INSIDE, at the one site that could break it: an
     * emitter may route a construct through a residual entry only if the
     * backend says that entry may be called from an engine body.
     *
     * A backend whose compare declared `engine_callable = false` would
     * otherwise emit an artifact the codegen check then rejects — a
     * failure two steps and one test run away from its cause. Refusing
     * here makes it one step and names it. Unreachable for the byte
     * backend, which declares both compare entries callable; it is the
     * NEXT backend this line is for. */
    if (!pcrec_enc_entry_engine_callable(
            pcrec_enc_by_id(v->cx->opt->encoding), seam_entry))
        pcrec_ctx_fail(v->cx, 0,
                 "internal error: this encoding's backreference compare is "
                 "not declared engine-callable, so it cannot be routed "
                 "through the seam from an engine body");
    v->enc_mask |= seam_entry;
    vm_lbl(v, entry, vm_rolef(v, "backreference to %s%s",
                              a->u.bref.nrefs == 1 ? "one group" : "a name-run",
                              a->u.bref.caseless ? ", caseless" : ""));
    const int nr = a->u.bref.nrefs;
    const char **rs = pcrec_arena_alloc(&v->cx->arena, (size_t)nr * sizeof *rs);
    const char **re = pcrec_arena_alloc(&v->cx->arena, (size_t)nr * sizeof *re);
    for (int i = 0; i < nr; i++) {
        rs[i] = vm_slot_expr(v, 2 * a->u.bref.refs[i]);
        re[i] = vm_slot_expr(v, 2 * a->u.bref.refs[i] + 1);
    }
    vm_ev(v, VE_FAIL, 0, 0, NULL);
    /* §3.8's WORK CHARGE, counted through the SAME primitive every other
     * charge site uses — one call, one truth, and no charge on an artifact
     * with no budget. `took` on success; on failure the entry's negative
     * encoding carries the PREFIX it compared, so the bytes the fail label
     * never sees are charged EITHER WAY. Without it `(a*)\1` over a long
     * subject does unbounded byte comparison per step and DD-2's
     * robustness claim is quietly false for this module's whole
     * population. The BREF record prints it inside its block. */
    const char *work = vm_work_count(v, "took >= 0 ? took : -took - 1",
                                     "backreference compare: the bytes it examined, "
                                     "which the fail label never sees");
    /* [VAR ruling, 2026-09-23] THE REFERENCE SIDE IS A POINTER AND A LENGTH,
     * which is what lets one seam entry serve this construct and a `${name}`
     * variable both: the BREF record spells the subject slice. */
    const VmBrefOps o = { rs, re, nr, a->u.bref.caseless, work, next };
    pcrec_vm_b_bref(v->sb, &o);
    vm_ev(v, VE_FAIL, 0, 0, NULL);
    vm_ev(v, VE_GOTO, next, 0, NULL);
}

/* A CALLER VARIABLE: the resolved span, the seam call and its work charge.
 *
 * [VAR] `vm_bref` ABOVE WITH THE SPAN SOURCE SWAPPED, and that is the whole
 * design (`variables_pattern.md` §1.2). Everything downstream of "here is a
 * pointer and a length" is that function's and is reused unchanged: the seam
 * call through `engine_callable`, the LENGTH return a length-changing
 * caseless fold needs, the work charge on a partial compare, the two fail
 * events.
 *
 * WHAT IS *NOT* HERE, and its absence is the point. There is no unset test
 * and no evaluation of the expansion's operator: both happen ONCE PER CALL in
 * `<prefix>_vars_resolve`, before the match loop begins, and by the time this
 * instruction runs `run->var_value[slot]` is a concrete non-NULL span. A test
 * here would be D23's measured 26% per-POSITION indirection for a fact that
 * cannot change during a call. */
static PCREC_OWN_FRAME void vm_var(Vm *v, int entry, const Ast *a, int next)
{
    const unsigned seam_entry = a->u.var.caseless
        ? vm_caseless_entry(v, a->u.var.ucp) : PCREC_ENCE_SPAN;
    /* `vm_bref`'s own rule, one construct over: the BACKEND's declaration is
     * consulted before the call is emitted, so a backend whose variable
     * compare is not engine-callable fails HERE and by name rather than two
     * steps and one test run later at the [M5-SEAM] codegen check. */
    if (!pcrec_enc_entry_engine_callable(
            pcrec_enc_by_id(v->cx->opt->encoding), seam_entry))
        pcrec_ctx_fail(v->cx, 0,
                 "internal error: this encoding's runtime span compare is "
                 "not declared engine-callable, so it cannot be routed "
                 "through the seam from an engine body");
    v->enc_mask |= seam_entry;
    /* The expansion's intern key (its canonical render, made once per
     * expansion), not a render per reference (review r96 COST-1's class). */
    vm_lbl(v, entry, vm_rolef(v, "caller variable %s%s",
                              v->cx->var_exp_keys[a->u.var.slot],
                              a->u.var.caseless ? ", caseless" : ""));
    /* The SAME `vm_work` primitive and the same charge expression the
     * backreference uses: `took` on success, and on failure the entry's
     * negative encoding carries the PREFIX it compared, so the bytes the fail
     * label never sees are charged either way. Without it `(${v})*` over a
     * long subject does unbounded uncharged byte comparison per step. */
    const VmVarOps o = {
        a->u.var.slot, a->u.var.caseless,
        vm_work_count(v, "took >= 0 ? took : -took - 1",
                      "caller-variable compare: the bytes it examined, which the "
                      "fail label never sees"),
        next };
    pcrec_vm_b_var(v->sb, &o);
    vm_ev(v, VE_FAIL, 0, 0, NULL);
    vm_ev(v, VE_GOTO, next, 0, NULL);
}

/* Renders a literal run for the `--emit-ir` listing: the bytes in single
 * quotes, printable ASCII as itself and anything else (with `\\` and `'`) as
 * `\\xNN` — `vm_cls_describe`'s one-byte spelling, applied per byte. */
static const char *vm_lit_describe(Vm *v, const unsigned char *run, int len)
{
    /* Arena text sized exactly, never a function-local StrBuf: a ladder
     * trial longjmps out of the emission, and a live local buffer would leak
     * (Job's scr_desc comment has the LeakSanitizer finding). */
    char *q = pcrec_arena_alloc(&v->cx->arena, (size_t)len * 4 + 1);
    char *w = q;
    for (int i = 0; i < len; i++) {
        int ch = run[i];
        if (ch >= 32 && ch < 127 && ch != '\\' && ch != '\'')
            *w++ = (char)ch;
        else
            w += snprintf(w, 5, "\\x%02x", ch);
    }
    *w = 0;
    return vm_rolef(v, "'%s' (%d bytes)", q, len);
}

/* Emits a literal run at label `entry` as ONE run compare, continuing at
 * `next`: `pos + len <= n`, then `vm_run_compare` (the kit's: a constant-length
 * `memcmp`, or two overlapping words at the lengths gcc decomposes), so the
 * run reads exactly its own bytes and never past the subject's end (P8,
 * compare_stack.md §4). [OPT-LITSCAN] S2a, patfacts design §8.2; the bytes come from
 * `pcrec_lit_run`, the fact `vm_cost_cat` and `vm_count_slots` read too.
 *
 * WHAT IT CHARGES IS WHAT THE PER-BYTE CHAIN CHARGED. The node budget pays
 * one node per byte, so `PCREC_MAX_VM_NODES` refuses the same patterns it did.
 * The step budget meters backtracks, and a mismatch anywhere in the run enters
 * the fail label once, as the chain did at whichever byte mismatched; forward
 * progress is free under D51 either way (docs/spec/limits.md §3.1). */
static void vm_lit(Vm *v, int entry, const unsigned char *run, int len, int next)
{
    for (int i = 0; i < len; i++) vm_charge(v);
    vm_lbl(v, entry, NULL);
    vm_ev(v, VE_LIT, len, next, vm_lit_describe(v, run, len));
    VmFrag c = vm_condf(v, "scan_position + %d <= subject_length && ", len);
    vm_run_compare(v, &c, run, len, 0);
    v->nlitrun++;
    pcrec_vm_b_consume(v->sb, c, VADV_BY, len, next);
    vm_fail(v);
}

/* A CONCATENATION: the left-leaning spine flattened iteratively, then each
 * element emitted with its own follow-min.
 *
 * [REVW.2 step 12] Extracted verbatim from `vm_emit`'s A_CAT arm (lens 11's
 * F7). */
static PCREC_OWN_FRAME void vm_cat(Vm *v, int entry, const Ast *a, int next)
{
    /* flatten the left-leaning spine iteratively (nfa.c's R-2 hardening,
     * for the same reason: a flat concatenation of any length must not
     * overflow the C stack of pcrec's OWN emitter) */
    const Ast **el;
    int n = vm_cat_flatten(v->cx, a, &el);
    /* [M4.6d] §4.3's FIRST threading line, over the flattened spine: the
     * element at index j is followed by everything after it plus this
     * concatenation's own follow. Computed as a SUFFIX SUM in one backward
     * pass — `minw` per element rather than per element-pair — so the
     * threading costs one walk over the spine and not one per position.
     *
     * `fol[j]` is the follow-min of element j; `fol[n - 1]` is the whole
     * concatenation's own, i.e. what the caller set. */
    long long *fol = pcrec_arena_alloc(&v->cx->arena,
                                 (size_t)n * sizeof(long long));
    fol[n - 1] = v->fmin;
    for (int j = n - 2; j >= 0; j--)
        fol[j] = pcrec_vm_fadd(pcrec_minw(el[j + 1]), fol[j + 1]);
    /* Each element's `next` label is taken just before it is emitted, the
     * order the listing and every label-numbered check read. A literal run
     * (`pcrec_lit_run`, the fact `vm_cost_cat` and `vm_count_slots` also
     * read) is ONE element here: one label, one compare. */
    int cur = entry;
    for (int j = 0; j < n; ) {
        int len = vm_lit_run(v, el, n, j, NULL);
        int span = len ? len : 1;
        int after = (j + span == n) ? next : vm_label(v);
        if (len) {
            unsigned char *run = pcrec_arena_alloc(&v->cx->arena, (size_t)len);
            vm_lit_run(v, el, n, j, run);
            vm_lit(v, cur, run, len, after);
        } else {
            vm_emit_f(v, cur, el[j], after, fol[j]);
        }
        cur = after;
        j += span;
    }
}

/* THE DISPATCHER: emits `a`'s VM code at label `entry`, continuing at
 * `next` on success and falling to the enclosing fail label otherwise —
 * recursively, one exhaustive `AKind` arm per construct, each choosing
 * among that construct's own rungs (possessify's frameless cut, revdet's
 * reverse walk, the counter unroll, the plain frame) via the fields
 * `select_engine.c`/`possessify.c`/`revdet.c` already decided. Every arm's
 * emission must match `vm_cost`'s charge for the same node exactly — the
 * two are read together, never audited separately. */
static void vm_emit_node(Vm *v, int entry, const Ast *a, int next);

static void vm_emit(Vm *v, int entry, const Ast *a, int next)
{
    vm_charge(v);
    vm_emit_node(v, entry, a, next);
}

/* [INLINE-C] 1b THE CALLOUT SITE: `VE_CALLOUT`'s producer, the ONE emitter
 * of a call out of the pattern (docs/design/inline_c/inline_c.md §1.2), here with the
 * `vm-slots` view source. In order:
 *
 *   1. ONE STEP charged to the match budget (§1.11): a fire is a step, so a
 *      site that fires too often gives up PCREC_ERR_STEPS like any
 *      backtracking blow-up, and the callee cannot read or spend the meter.
 *   2. A FRESH `rx_ctx` on the stack: the subject, the position, the WHOLE
 *      capture array as the view (`ncap` = every group plus one at every
 *      site, §1.3: a group not yet written reads {-1,-1}, and every group is
 *      published at close because the site's row READS all of them), the
 *      binding's `user`, and the caller's variables (NULL/0 when the pattern
 *      takes none).
 *   3. SLOT 0 SAVED, SET TO THE ATTEMPT START, RESTORED (§1.3): slot 0 is
 *      `\K`'s live register, and the view's slot 0 is {attempt start,
 *      PCREC_UNSET} whether or not a `\K` was crossed.
 *   4. THE CALL, its return routed through the ONE call-site table
 *      (src/gen/callsite_rows.c, the `matchfn` convention): -1 backtracks; a
 *      give-up propagates and sets the run's callee-gave-up bit, so the
 *      tiered entry does not replay the outer match for a give-up that was
 *      the callee's (§1.6); a contract break traps; a check (`W_PRED`) passes
 *      on 0; a consumer (`consume`) continues at `pos + r`.
 *
 * The callee is the binding (rows 2-3 of §1.4): `rx_callout_<n>` or
 * `rx_callout_<name>`, an `extern const rx_callout_ref` the artifact's
 * header declares and the user defines. */
static void vm_callout(Vm *v, int entry, const Ast *a, int next)
{
    Ctx *cx = v->cx;
    const PcrecCalloutBinding bind = pcrec_callout_binding(cx, a);
    const char *sym = bind.symbol;
    const bool pred = !a->u.callout->consume;
    vm_lbl(v, entry, vm_rolef(v, "callout site %d: %s, %s", a->u.callout->site,
                              sym, pred ? "a check" : "consumes"));
    vm_ev(v, VE_CALLOUT, entry, a->u.callout->site, a->u.callout->why);
    /* [INLINE-C] stage 3: a non-zero view is THE DEFINITION-SITE VIEW
     * (§1.9), the definition's groups in its own numbering, copied out of
     * the caller's slots at the fire; the CALLOUT record writes it. */
    const VmCalloutOps o = {
        .steps = v->has_budget, .callee_sym = bind.callee, .user = bind.user,
        .ncap = v->ngroups + 1, .view_n = a->u.callout->view_n,
        .view_map = a->u.callout->view_map, .vars = cx->n_vars > 0,
        .pred = pred, .lbl = next,
        .callee = {
            .conv = CS_CONV_MATCHFN, .vm = true, .guarded = true, .utf_check = true,
            .pred = pred, .pos = "scan_position", .subj = "subject",
            .len = "subject_length",
            .enc = pcrec_enc_by_id(cx->opt->encoding),
        },
    };
    pcrec_vm_b_callout(v->sb, &o);
    vm_ev(v, VE_FAIL, 0, 0, NULL);
    vm_ev(v, VE_GOTO, next, 0, NULL);
}

/* `vm_emit`'s arms without its charge — the one entry that emits a node the
 * caller has already counted. Only `A_WCLASS` recurses here directly: the
 * wrapper's own charge stands in for its child's, so the program's node count
 * is what it was before the kind existed and `PCREC_MAX_VM_NODES` refuses the
 * same patterns (D-4, docs/dev/cls_s3_reader_inventory.md §10).
 *
 * THE ARMS THAT CARRY LOCALS ARE EACH THEIR OWN FRAME ([DD-10], K146;
 * `PCREC_OWN_FRAME`, internal.h's second use):
 * this switch is entered once per AST level, several times per paren level,
 * so an arm inlined here would put its locals (and every other inlined arm's,
 * the union) on every level of every nest. Marked out of line, the arms are
 * tail calls and a level costs only the frames on its own path; `vm_cost`'s
 * arms follow the same rule but are CALLS, not tail calls (each returns its
 * `Cost` by value). Arms that recurse and are NOT marked:
 * `vm_splice`, `vm_call` and `vm_callout` stay inlined here (nothing measured
 * makes their frames matter, D77); `vm_ctx`, `vm_bref` and `vm_var` are marked
 * without recursing, for the uniformity of the table. One more walk is
 * exempt: `vm_count_slots`'s A_ALT arm keeps its `VmIsl` (the third
 * `vm_isl_build` reader) in the recursive dispatcher itself; its frame is
 * 0x70 bytes and no measured family needs it moved (D77), so if it ever is
 * the cost, build the trie in a marked helper as `vm_alt_island` does. A new arm that recurses
 * and carries locals is marked the same way; tests/thread/run_compile_stack.sh
 * measures the result. */
static void vm_emit_node(Vm *v, int entry, const Ast *a, int next)
{

    switch (a->k) {
    /* [CLS-TREE] S3: its byte child, uncharged. MUST NOT join the `A_CLASS`
     * arm below: that renders the SET, and a set confined to U+0080..U+00FF
     * would render as a valid bitmap of the wrong bytes — `pcrec_cls_bits`'
     * kind guard is what makes that mistake loud. */
    case A_WCLASS: {
        if (vm_wcls_bytes(v->cx, a)) {
            vm_emit_node(v, entry, a->l, next);
            return;
        }
        /* [CLS-TREE] S4 ONE CHARACTER, decoded once and tested by the set's
         * kit matcher (design §2.2). `$_decode` returns 0 on exactly the
         * automaton's ill-formed set, so a subject the byte child would not
         * match is one this does not match either. `cp_` is initialised
         * only so -Wmaybe-uninitialized cannot object: decode writes it on
         * every non-zero return, and a zero return never reads it. */
        int wi = vm_wcls(v, a);
        v->enc_mask |= PCREC_ENCE_DECODE;
        vm_lbl(v, entry, NULL);
        vm_ev(v, VE_WCLASS, wi, next, NULL);
        pcrec_vm_b_consume_wcls(v->sb, wi, next);
        vm_fail(v);
        return;
    }
    case A_CLASS: {
        /* [M5.0 stage 1] §2.5.1's AFTER row 9, fourth site — the FORWARD walk,
         * and the one every capture-bearing pattern in the corpus goes
         * through. See the backward arm above for what the render is
         * defending. */
        uint8_t bits[32];
        pcrec_cls_bits(v->cx, a, bits);
        int ci = vm_cls(v, bits);
        vm_lbl(v, entry, NULL);
        vm_ev(v, VE_CLASS, ci, next, NULL);
        VmFrag c = pcrec_vm_frag_of(v->sb, "scan_position < subject_length && (");
        vm_cls_frag(v, &c, ci, "subject[scan_position]");
        pcrec_vm_frag_text(v->sb, &c, ")");
        pcrec_vm_b_consume(v->sb, c, VADV_INC, 1, next);
        vm_fail(v);
        return;
    }
    case A_EMPTY:
        vm_lbl(v, entry, "empty");
        vm_goto(v, next);
        return;
    case A_EOL:
        /* A `(?m)$` is an A_CTX row (`vm_ctx`'s MLINE_EOL form). */
        vm_lbl(v, entry, NULL);
        vm_ev(v, VE_ASSERT, next, 0,
              "$ end of subject, or before a final newline");
        pcrec_vm_b_branch(v->sb, pcrec_vm_frag_of(v->sb, "scan_position == subject_length || "
                                      "(scan_position + 1 == subject_length && "
                                      "subject[scan_position] == '\\n')"),
                    pcrec_vm_tgt_label(next, false));
        vm_fail(v);
        return;
    case A_GSTART:
        /* [M6.2 wave D] `\G` — the first matching position
         * (assertions_design.md §9.3's table row, §4).
         *
         * IT IS THE ONLY ASSERTION IN THIS SWITCH THAT READS A VALUE FROM
         * OUTSIDE THE PROGRAM, and that is what costs the extra parameter on
         * `<prefix>_match_impl`. `pos`, `n` and `s` are all in scope already;
         * "the offset this search was started from" is not, because
         * `ctx->pos` is the offset THIS ATTEMPT was started from and the
         * search entry's retry loop moves it. The parameter is emitted only
         * where a `\G` exists (`v->ngst`), on the MRL ceiling's precedent and
         * for the same discharge: an obligation of the form "every caller
         * must remember to pass X" becomes a compile error rather than a
         * convention.
         *
         * WHAT THE THREE ENTRIES PASS, and R30 E8 is the reason the two
         * match-here ones are not an oversight:
         *   `<prefix>_search`      -> its own `startpos` argument;
         *   `<prefix>_match`       -> `ctx->pos`;
         *   `<prefix>_match_caps`  -> `ctx->pos`.
         * Under a match-here entry `\G` means `pos == ctx->pos`, trivially
         * true at entry — the same answer the design's first draft reached
         * through a premise ("the rx_ctx has no startpos") that is factually
         * wrong. It is threaded; it IS `ctx->pos`.
         *
         * No guard is needed and none is written: this arm reads no byte, so
         * K27's class does not arise here any more than it does for `\z`. */
        vm_lbl(v, entry, NULL);
        vm_ev(v, VE_ASSERT, next, 0,
              "\\G the first matching position (search_from)");
        v->ngst++;
        pcrec_vm_b_branch(v->sb, vm_condf(v, "scan_position == %s_search_from", v->p),
                    pcrec_vm_tgt_label(next, false));
        vm_fail(v);
        return;
    case A_KRESET:
        /* [M6.2 wave E] `\K` — RESET THE REPORTED START (§6.2, §9.3's last
         * table row). The module's last construct, and the only arm in this
         * switch that emits no test and cannot fail: there is no `vm_fail`
         * below it and no `goto` guarded by anything.
         *
         * IT IS A CAPTURE WRITE, SPELLED AS ONE. `vm_set` is the same
         * primitive A_CAP's two writes go through, so `\K` inherits the whole
         * of §3.2's write-and-undo discipline for free rather than by a
         * parallel mechanism:
         *
         *   - it is TRAILED, so a backtrack past this point restores the
         *     PREVIOUS value exactly (never a clear). That is not a corner
         *     case: `(?:a\K)*ab` on "aaab" is PCRE2 (2,4), reached by writing
         *     3 on the greedy path, failing the follow, and retreating to a
         *     state where the write of 3 must be GONE and the write of 2 must
         *     stand. `(?:a\K|ax)c` on "axc" is the same requirement across an
         *     alternation instead of a loop: (0,3), which needs the `a\K`
         *     branch's write of 1 undone when that branch loses. Both are
         *     corpus cells; both are libpcre2-measured.
         *   - it is rewound by `<prefix>_unwind` on a failed attempt, so a
         *     `\K` reached during a doomed attempt at `start` cannot leak into
         *     the answer for `start + 1`.
         *   - it appears in the listing as a slot write, through the same
         *     `vm_ev` the primitive already does.
         *
         * THE SLOT IS 0, AND CHOOSING IT IS THE WHOLE DESIGN. Slot 0 is group
         * 0's start — reserved by `nstate`'s `2 * ncaps` term since [M4.5b],
         * and never written by anything, because `vm_set` for group k uses
         * `2*k` with k >= 1 and every other slot family bases at
         * `2 * (ngroups + 1)`. So the slot that already MEANS "the reported
         * start of the match" is the one `\K` writes, no slot is allocated,
         * no capacity changes, and `<prefix>_caps_out` reads one existing
         * array element instead of taking a new parameter.
         *
         * PCREC_UNSET IS THE "NO `\K` WAS CROSSED" SIGNAL and it is not an
         * overload: `run_state_init` fills every slot with it once per search, and
         * the trail restores it by construction on every rewind to mark 0. A
         * position can never legitimately be PCREC_UNSET (-1), so the test in
         * `report_captures` is total. `(?:a\K)?b` on "b" is the cell — PCRE2 (0,1),
         * the `\K` not crossed — beside `(?:a\K)?b` on "ab", which is (1,2).
         *
         * `vm_charge` in `vm_emit` has already counted the node; nothing
         * else here costs anything. */
        v->nkreset++;
        vm_lbl(v, entry, NULL);
        vm_set(v, 0, "(ptrdiff_t)scan_position",
               "\\K resets the reported start of the match to here");
        vm_goto(v, next);
        return;
    case A_CTX:    vm_ctx(v, entry, a, next); return;
    case A_CAP:    vm_cap(v, entry, a, next);   return;
    case A_BREF:   vm_bref(v, entry, a, next);  return;
    case A_VAR:    vm_var(v, entry, a, next);   return;
    case A_CAT:    vm_cat(v, entry, a, next);   return;
    case A_ALT:
        vm_alt(v, entry, a, next);
        return;
    case A_REP:
        /* NOT under an atomic lift: `vm_atomic` is the ONLY caller that passes
         * true, which is what makes `under_atomic` a one-level edge property
         * rather than an inherited context. */
        vm_rep(v, entry, a, next, false);
        return;
    case A_ATOMIC:
        vm_atomic(v, entry, a, next);
        return;
    /* [M6.6.2 wave B+C] THE LOOKAROUND — `vm_look` above, which is `vm_atomic`
     * plus a saved cursor for the positive form, one pushed frame for the
     * negative one, and the atomic shape minus the cut for `(?*`. Wave A2's
     * loud `pcrec_ctx_fail` stood here; the three edits it made inseparable all
     * landed together — this arm, `vm_count_slots`' own (which now allocates
     * both slot families and the negative form's frame), and the re-check of
     * `vm_cost`'s two constants recorded at that arm. */
    case A_LOOK:
        vm_look(v, entry, a, next);
        return;
    /* [DD-14] THE PRODUCER SITE, AND IT IS A HARD FAILURE UNTIL WAVE B+C.
     *
     * The call linkage is design §5: `RX_CALL` writes the return label into
     * the RESUME FRAME (§5.1 — the frame IS the call record; §5.2 derives and
     * §5.9's prototype REPRODUCES the clobber bug a separate `call_stack[]`
     * array has, three of fifty cells wrong, one a FALSE MATCH), the
     * activation-private save/restore of `u.call.save` rides the trail
     * (§5.3), `RX_RETURN` and the fail label's two lines close it, and
     * `CALL_SPLICE` (wave G) inlines the callee instead.
     *
     * IT IS NAMED RATHER THAN LEFT TO THE TAIL's generic "bad AST node in VM
     * emitter", which would send the next reader hunting for tree corruption
     * after a half-landed wave B+C. THIS ARM IS WHAT MAKES THE THREE COUPLED
     * EDITS INSEPARABLE: this one, `vm_count_slots`' region accounting
     * (§4.4c) and `vm_cost`'s graph-fed charge. Any two of them without the
     * third fail here, loudly, instead of emitting an artifact. */
    case A_CALL:
        /* [DD-14 wave G] §6.3's two linkages, ONE contract. Both consume the
         * same `u.call.save`/`nsave` and the same bound `.body`; they differ
         * only in how control reaches the body — which is what makes
         * `-fno-splice-calls` a real differential (§9.2's `A == B`) rather
         * than two programs that happen to agree. */
        if (a->u.call.link == CALL_SPLICE) vm_splice(v, entry, a, next);
        else                               vm_call(v, entry, a, next);
        return;
    case A_CALLOUT:
        vm_callout(v, entry, a, next);
        return;
    case A_BOOL:   vm_no_bool(v, a);
    }
    pcrec_ctx_fail(v->cx, 0, "internal error: bad AST node in VM emitter");
}

/* ---- [M4.5c] rendering the listing ---------------------------------------
 *
 * Every section below is a VIEW over v->ev, the stream the emitter's own walk
 * produced. Nothing here re-derives anything from the AST — if it did, it
 * would be the parallel description engine_m4.md S10 forbids, and the first
 * time someone changed the emitter without changing the dump the dump would
 * start lying quietly. */

/* A byte class as a human reads it: 'a', [a-z], [0-9a-fx], or a count when it
 * is too scattered to spell. Derived from the SAME 256-bit bitmap the emitted
 * test is derived from (the class pool), not from the pattern text. */
static void vm_cls_describe(Vm *v, StrBuf *o, int ci)
{
    const uint8_t *bits = v->cls[ci];
    int count = 0;
    for (int c = 0; c < 256; c++) if (cls_has(bits, (unsigned)c)) count++;
    if (count == 256) { pcrec_sb_puts(o, "any byte"); return; }
    if (count == 0)   { pcrec_sb_puts(o, "(empty class)"); return; }

    /* Spell at most eight ranges; past that the count is more informative
     * than a wall of hex. */
    int nr = 0, shown = 0;
    for (int c = 0; c < 256; ) {
        if (!cls_has(bits, (unsigned)c)) { c++; continue; }
        int lo = c;
        while (c < 256 && cls_has(bits, (unsigned)c)) c++;
        nr++;
        if (nr > 8) continue;
        if (shown++ == 0) pcrec_sb_puts(o, count == 1 ? "" : "[");
        else pcrec_sb_puts(o, "");
        int hi = c - 1;
        /* [REVW.2] the pair was `char a[8], b[8]` written through a
         * `char *dst = k ? b : a` alias; arena-owned fragments cannot be
         * aliased that way, so the loop fills the array it is building. */
        const char *ab[2];
        for (int k = 0; k < 2; k++) {
            int ch = k ? hi : lo;
            ab[k] = (ch >= 32 && ch < 127 && ch != '\\' && ch != ']' && ch != '\'')
                  ? vm_rolef(v, "%c", ch)
                  : vm_rolef(v, "\\x%02x", ch);
        }
        if (lo == hi) pcrec_sb_printf(o, count == 1 ? "'%s'" : "%s", ab[0]);
        else          pcrec_sb_printf(o, "%s-%s", ab[0], ab[1]);
    }
    if (nr > 8) {
        pcrec_sb_printf(o, "...%d ranges, %d bytes]", nr, count);
    } else if (count != 1) {
        pcrec_sb_puts(o, "]");
    }
}

/* The listing's spelling of wide pool entry `wi`'s test: the code-point set
 * (at most four intervals, then a count), the matcher's form and the
 * `--tune` class-table row that chose it. */
static void vm_wcls_describe(Vm *v, StrBuf *o, int wi)
{
    const VmWcls *w = &v->wcls[wi];
    int nrows;
    const ClsRow *rows = pcrec_clskit_rows(&nrows);
    pcrec_sb_puts(o, "decode, [");
    for (int i = 0; i < w->n && i < 4; i++) {
        if (i) pcrec_sb_puts(o, " ");
        if (w->iv[i].lo == w->iv[i].hi) pcrec_sb_printf(o, "U+%04X", w->iv[i].lo);
        else pcrec_sb_printf(o, "U+%04X-U+%04X", w->iv[i].lo, w->iv[i].hi);
    }
    if (w->n > 4) pcrec_sb_printf(o, " ...%d intervals", w->n);
    pcrec_sb_printf(o, "] kit %s (row %s)", pcrec_clskit_form_name(w->ch.form),
                    w->ch.row >= 0 && w->ch.row < nrows ? rows[w->ch.row].name : "?");
}

typedef struct {
    long long budget, bt_frames, trail_frames, ceiling;
    int       nstate, nguard, nlow, nmark, ncaps;
    bool      has_budget, prefilter;
    /* [OPT-4] was that prefilter built from the COUNT-COLLAPSED language?
     * Read only by the listing's prefilter line, for the same reason the two
     * fields below exist: without it the line says "an exact window" of a
     * machine that answers for a superset. Copied off `job->fit`, never
     * re-derived (K39; docs/design/prefilter_count_independence.md). */
    bool      prefilter_collapsed;
    /* [DD-14.EMPTY] the root's MINIMUM WIDTH, `pcrec_minw(root)` read AFTER
     * `pcrec_callgraph_build` has run its fixpoint (see the search entry's
     * own comment for why the ORDER is the whole content of this field). */
    long long root_minw;
    const char *why;
} VmStamp;

/* ==== THE LISTING, AS docs/spec/table_contract.md TSV ([DD-8], D106) ======
 *
 * MACHINE-FIRST, RULED (D106 addendum item 1). Every section of `--emit-ir`'s
 * output is a `#section NAME` block with its own `#`-header naming its
 * columns, THE PROGRAM BODY INCLUDED (`label|op|args|target|note`) -- so
 * there is no sibling line-oriented contract to design, no flat-schema
 * contortion, and one rendering of one source of truth (the `VEvent` walk).
 * A wrapper pretty-prints for a human if anyone wants that.
 * `docs/spec/ir_listing.md` is the section-and-column contract;
 * `docs/spec/table_contract.md` is the TSV contract it conforms to.
 *
 * THE ROWS GO THROUGH THE KIT ([REVW.1] wave 1's `pcrec_sb_row`), and that is what
 * buys the two properties a hand-rolled producer kept having to re-earn: the
 * FIELD COUNT is a countable argument at the call site (the contract's own
 * integrity rule), and the framing escape is a property of the primitive --
 * `pcrec_sb_text` sends a TAB or a newline inside any cell out as `\xNN`, so
 * contract rule 5 ("a field never contains a TAB") holds for a role string
 * nobody audited. D108: every function below takes VALUES and appends TEXT.
 *
 * COLUMN WIDTH IS NOT A CONTRACT (D106 addendum 3, Q3, answering lens 10's
 * L10-6). The fields are unpadded; the `%-28s`/`%-22s`/`%-12s` alignment the
 * old listing carried is gone, and nothing may pin it back.
 *
 * THE ONE RULE THE SECTION HELPERS EXIST TO KEEP: a `#` line may never
 * follow a section's data. Contract rule 3 makes the LAST `#` line before a
 * section's first data row that section's HEADER, so a trailing `#` remark
 * inside an EMPTY section would silently BECOME its header and every
 * conforming consumer would read a comment as a column list. That is why an
 * empty population is a ROW with empty cells carrying its sentence in the
 * note column, never a remark -- and it is why the reach census can count an
 * empty family at all (w2y S3.3: a byte-identity green over a family that
 * never renders is not evidence about that family). */

/* Renders one summary bitmask (rungs or strategies) as a comma-joined TSV cell listing every kind that appears anywhere in the program.
 *
 * [D46/DD-8] THE MASK SUMMARIES, ONE MECHANISM FOR TWO MASKS. `v->rungs` and
 * `v->strats` both answer "which KINDS appear ANYWHERE in this program" --
 * read straight off the bitmask `vm_rung_mark()` built during the real
 * emission walk, never re-derived from the AST (engine_m4.md S10: one
 * structure, walked once, is what every view has to agree with). The rung and
 * the strategy are chosen per `A_REP`, so a pattern with two quantified
 * bodies can and does MIX kinds, which is exactly the case a scalar summary
 * would get wrong; "none" is a real, distinct answer (there was nothing to
 * select between) and not a missing value. The per-quantifier detail is the
 * `rungs`/`strategies` sections, built from the same events.
 *
 * ARENA-OWNED, and that is forced by the format rather than chosen: a TSV
 * CELL is a `const char *` handed to `pcrec_sb_row` ALONGSIDE ITS SIBLINGS, so a
 * cell may not be built in a shared scratch buffer the next cell of the same
 * row would clobber. `vm_rolef` is this file's arena sprintf and the arena
 * chains blocks rather than reallocating, so the accumulated `s` stays valid
 * across the next allocation. Quadratic in the number of SET bits, which is
 * at most five.
 *
 * THE SEPARATOR IS A BARE COMMA, no space (docs/spec/ir_listing.md's
 * multi-valued-cell rule), so a consumer splits on one byte. Before [DD-8]
 * this was `vm_rungs_describe` and `vm_strats_describe`, the same twelve-line
 * program twice, writing ", " into the listing buffer directly. */
static const char *vm_mask_names(Vm *v, unsigned mask, const unsigned *bits,
                                 const char *const *names, int n)
{
    if (!mask) return "none";
    const char *s = NULL;
    for (int k = 0; k < n; k++) {
        if (!(mask & bits[k])) continue;
        s = s ? vm_rolef(v, "%s,%s", s, names[k]) : names[k];
    }
    return s;
}

/* One section announcement and its header, which is `#` IMMEDIATELY followed
 * by the column names (contract rule 3) -- i.e. `pcrec_sb_row` with a `#` in front,
 * so the names are TAB-joined and framed by the same primitive that writes
 * the rows and a column name that could not be a field cannot be declared as
 * one. The leading blank line is the separator; the contract's own readers
 * skip blank lines, and `tests/lib/table.sh` is the in-tree proof. */
static void vm_sec(StrBuf *o, const char *name,
                   const char *const *cols, size_t ncol)
{
    pcrec_sb_printf(o, "\n#section %s\n#", name);
    pcrec_sb_row(o, cols, ncol);
}

/* The three-cell row, which is six of the nine sections' shape (`summary`'s
 * fact/value/note, the three per-quantifier event sections' label/kind/detail,
 * `choicepoints`, `islands`). A NULL cell is an EMPTY FIELD and empty means
 * "none" (contract rule 5) -- which is how an absent population says so
 * without a comment line. */
static void vm_row3(StrBuf *o, const char *a, const char *b, const char *c)
{
    const char *cells[3] = { a, b, c };
    pcrec_sb_row(o, cells, 3);
}

/* Writes one row of the `--emit-ir` SLOTS section. The `family` column is
 * the point of the [DD-8] shape rather than decoration. Before it, a reader
 * told the six slot
 * families apart by recognising their `holds` PROSE -- and w2y S3.3 records a
 * reach census defeated by exactly that, three families' markers being
 * substrings of another family's sentence. The family is now a declared
 * column with a fixed vocabulary, so "which families does this artifact use"
 * is a projection rather than a guess. */
static void vm_listing_slot_row(StrBuf *o, const char *family,
                                const char *slot, const char *holds,
                                const char *note)
{
    const char *cells[4] = { family, slot, holds, note };
    pcrec_sb_row(o, cells, 4);
}

/* Emits every row of one single-index slot family in the SLOTS section. An
 * EMPTY family still emits ONE row -- family named, slot and holds empty,
 * the family's own sentence (or nothing,
 * where it has none) in the note -- because "this artifact reserves no
 * low-water slots" is a fact a debug listing owes its reader and because an
 * absent section arm is a reach hole no byte-identity gate can see. */
static void vm_listing_slots(StrBuf *o, Vm *v, const char *family, int n,
                             int (*slot)(Vm *, int),
                             const char *holds, const char *note,
                             const char *none_msg)
{
    if (n == 0) {
        vm_listing_slot_row(o, family, NULL, NULL, none_msg);
        return;
    }
    for (int i = 0; i < n; i++)
        vm_listing_slot_row(o, family, vm_rolef(v, "%d", slot(v, i)),
                            holds, note);
}

/* The revdet loop's three slots, in the order a reader needs them. */
static const char *const vm_revdet_slot_desc[3][2] = {
    { "revdet loop entry", "the capture walk's floor (S2.5)" },
    { "revdet low-water",  "boundary after rmin iterations: the retreat's floor" },
    { "revdet ceiling",    "maximal boundary reached: the lazy extension's cap" },
};

/* Lists every event of kind `kind`, or states that there are none -- the
 * shared body behind the `rungs`, `strategies` and `pruning` sections,
 * which are the same program three times, differing in the event kind, the
 * name table and the empty-population sentence. The column WIDTH argument
 * this helper carried
 * before [DD-8] is gone with the padding (D106 addendum 3), which also
 * retires w2x S8's `%-*s`-at-width-0 blind spot rather than documenting it. */
static void vm_listing_events(StrBuf *o, Vm *v, VEKind kind,
                              const char *const *kindname,
                              const char *none_msg)
{
    int n = 0;
    for (int i = 0; i < v->nev; i++) {
        if (v->ev[i].k != kind) continue;
        n++;
        vm_row3(o, vm_rolef(v, "L%d", v->ev[i].a), kindname[v->ev[i].b],
                v->ev[i].role);
    }
    if (n == 0)
        vm_row3(o, NULL, NULL, none_msg);
}

/* THE PROGRAM SECTION's row: `label|op|args|target|note`, the column set
 * D106 addendum item 1 names. `op` is the instruction word and is the column
 * a consumer selects on; `args` is its operand (compound where the operand
 * is compound, e.g. `slot_values[2] <- scan_position`); `target` is the
 * label control reaches (the resume label for a `push`, the RETURN label for
 * a `call`, whose `args` is its callee); `note` is the role text the walk
 * recorded. */
static void vm_prow(StrBuf *o, const char *label, const char *op,
                    const char *args, const char *target, const char *note)
{
    const char *cells[5] = { label, op, args, target, note };
    pcrec_sb_row(o, cells, 5);
}

/* [START-TABLE] C5 WIDTH's row, read by the listing below and by the search
 * entry's test and stamp (defined beside the reseed calibration, far below). */
static const CandRow *vm_width_row(const Vm *v);

/* Renders `--emit-ir`'s VM program listing into `o` — a DIFFERENT stream
 * from the emitted `.c`, so byte-identity gates over the artifact say
 * nothing about this function and it has its own arm
 * (`run_ir_listing.sh`). Reads the `VEvent` stream `pcrec_emit_vm` already
 * recorded during real emission (labels, choice points and their
 * preference order, capture slots, island boundaries, callout sites) and
 * `st`'s summary stamps, so the listing cannot drift from the code it
 * describes — it never re-walks the AST. */
static void vm_render_listing(Vm *v, StrBuf *o, const VmStamp *st)
{
    Ctx *cx = v->cx;
    /* Counted here rather than beside their own sections, because [DD-8]
     * moves the two COUNTS into `summary` (they are artifact-wide facts) and
     * leaves the two sections to carry rows. Empty BY COUNT rather than by a
     * hardcoded blank, which is what let the ISLANDS section start working
     * the day a producer existed with no change to this block's shape. */
    int nisl = 0, ncallout = 0;
    for (int i = 0; i < v->nev; i++) {
        if (v->ev[i].k == VE_ISLAND)  nisl++;
        if (v->ev[i].k == VE_CALLOUT) ncallout++;
    }

    pcrec_sb_puts(o, "# pcrec VM program listing (DD-8; docs/design/backtracking_vm/engine_m4.md S10)\n");
    pcrec_sb_puts(o, "#\n");
    pcrec_sb_puts(o, "# Produced BY the emitter's own walk, not by a second walk over the\n");
    pcrec_sb_puts(o, "# AST: every row below was written by the same call that wrote the\n");
    pcrec_sb_puts(o, "# corresponding C. S10's one constraint -- \"the dump must be derived\n");
    pcrec_sb_puts(o, "# from the same structure the emitter walks, never a parallel\n");
    pcrec_sb_puts(o, "# description\" -- is therefore structural here, not a discipline.\n");
    pcrec_sb_puts(o, "#\n");
    pcrec_sb_puts(o, "# TAB-separated, one #section per table, each with its own #header of\n");
    pcrec_sb_puts(o, "# column names: docs/spec/ir_listing.md is this listing's contract and\n");
    pcrec_sb_puts(o, "# docs/spec/table_contract.md is the TSV contract it conforms to.\n");
    pcrec_sb_puts(o, "# Resolve a column BY NAME; column WIDTH is not a contract. A DEBUG\n");
    pcrec_sb_puts(o, "# listing: complete for control structure, lossy on operands (D106).\n");

    /* ---- summary -------------------------------------------------------
     * The artifact-wide facts, one row each: `value` is the machine-readable
     * half and `note` the prose. They were a block of one-off `; ` lines,
     * each a different fact with its own spacing, which is the block every
     * consumer parsed by remembered shape. */
    {
        static const char *const cols[3] = { "fact", "value", "note" };
        vm_sec(o, "summary", cols, 3);
    }
    {
        /* The pattern's own bytes, framed by `pcrec_sb_text`'s vocabulary and not
         * `pcrec_sb_field`'s (core/internal.h states why they are not
         * interchangeable): this is a DUMP column like every registry dump's
         * `syntax`, so a BACKSLASH passes through as itself and only a byte no
         * line-oriented frame can carry goes out as `\xNN`. Pre-framed into
         * the Job-owned scratch because `cx->pat` is bytes-plus-length and not
         * a C string; running `pcrec_sb_text` over the result a second time (inside
         * `pcrec_sb_row`) is a no-op BY CONSTRUCTION, since its output contains no
         * byte `pcrec_sb_text` escapes.
         *
         * A HIGH BYTE NOW PASSES THROUGH RAW where the old listing spelled it
         * `\xNN`. Deliberate: the framing escape protects the FRAME and never
         * transcodes the content, and a raw 0x80..0xff in a TSV field is what
         * the six registry dumps already carry. */
        StrBuf *pat = &cx->job->scr_desc;
        pat->len = 0; if (pat->p) pat->p[0] = 0;
        pcrec_sb_textn(pat, cx->pat, cx->patlen);
        vm_row3(o, "pattern", pat->p ? pat->p : "", NULL);
    }
    vm_row3(o, "engine", "vm",
            vm_rolef(v, "forced by: %s", st->why ? st->why : "--engine=vm"));
    /* [M4.6f] the "off" reason has SEVEN routes now, and the listing names
     * the one that actually fired rather than assuming the older,
     * single-route text. [DD-8] splits each route into a stable VALUE TOKEN
     * and its prose: the token is what a consumer compares (an equality
     * against a fixed vocabulary), the note is what a human reads, and
     * neither is a needle hunted for inside a sentence -- which is what every
     * one of this listing's prefilter consumers did before.
     *
     * [DEC-FALLBACK] B4: THE ROUTE IS THE ADMISSION ROW THAT DECIDED IT
     * (`fit.pf_admit`, T2 in src/opt/select_engine.c), and its `list`/`note`
     * cells are the token and prose this line used to choose by a chain of
     * its own over the same facts in a different order. T2's order is
     * load-bearing for the reason the chain's was: the construct and analysis
     * rows are asked BEFORE the two flag rows, because no flag explains them
     * and falling through to a flag row would print a diagnostic naming a
     * flag the caller did not pass. */
    const char *pf_val, *pf_note;
    if (st->prefilter) {
        /* [OPT-4] TWO "yes" ARMS, because "an exact window" stopped being
         * true of every hybrid. On a collapse RUNG (Frank's ruling B: a DFA
         * state cap overflowed, or a size cap refused the exact artifact) --
         * or under -fprefilter-collapse -- the pair is built from the
         * count-collapsed lowering, so it hands the VM a CANDIDATE window the
         * VM verifies: rejection sound, start a lower bound, END not a bound,
         * which is why `prune-ceiling` reads "subject-end" on exactly these
         * artifacts. */
        if (st->prefilter_collapsed) {
            pf_val  = "yes-collapsed";
            pf_note = "COUNT-COLLAPSED -- the pair is built from the"
                      " count-collapsed superset (every X{m,n} as X{min(m,1),},"
                      " K39/[OPT-4]), so its rejection is sound and its span"
                      " START is a lower bound the VM verifies from; its span END"
                      " is NOT a bound, hence no prefilter-window ceiling."
                      " -fno-prefilter-collapse restores the exact machine";
        } else {
            pf_val  = "yes";
            pf_note = "the capture-erased forward+reverse DFA pair hands the VM"
                      " a window (S6.1); the VM never scans";
        }
    } else {
        const PfAdmit *pfa = cx->job->fit.pf_admit;
        pf_val  = pfa->list;
        pf_note = vm_rolef(v, pfa->note, cx->dfa_overflow_why);
    }
    vm_row3(o, "prefilter", pf_val, pf_note);
    /* [CHOICE-TIES] the two facts the token cannot state: a prefilter whose
     * counts are exact may still be wider (an atomic group, a lookaround). */
    if (st->prefilter) {
        const PcrecScanTexts t = pcrec_scan_texts(cx);
        vm_row3(o, "prefilter-span", t.span,
                "is the prefilter's span the match's, or only a lower bound of its start");
        vm_row3(o, "prefilter-refuses", t.needs,
                "does the prefilter refuse every text without the needed bytes"
                " (no: not shown)");
    }
    /* D164 B3 the prefilter body's `rev-end` walk FORM and, on `tagged`, the
     * `mark_prio` fact (docs/design/endmark.md §R.1, D164 add. 2 Q4: the mark is
     * internal bookkeeping, visible only in pcrec's own listings). Listed only
     * where the form table was asked, `root-minw`'s shape. */
    if (cx->job->revend_form != RF_UNASKED) {
        vm_row3(o, "rev-end-form", pcrec_revend_form_name(cx->job->revend_form),
                "the prefilter body's reverse-from-end walk (endmark.md R.1)");
        if (cx->job->mark_prio != MP_UNASKED)
            vm_row3(o, "mark-prio", pcrec_mark_prio_name(cx),
                    "which mark distance priority picks where several accept (R.1.4)");
    }
    /* [DD-14.EMPTY] the ROOT MINIMUM WIDTH, listed only when it reached the
     * analysis ceiling -- the debug-listing half of the artifact stamp
     * `<PREFIX>_VM_ROOT_MINW`, off the SAME `root_minw` value the emitted
     * guard is built from. Below the ceiling there is nothing to report that
     * the `pruning` section does not already say per quantifier.
     * [START-TABLE] C5 listed where WIDTH's row (H1 `ceiling`) is, the
     * selection the guard and the stamp read. */
    if (pcrec_cand_width(vm_width_row(v))->ceiling)
        vm_row3(o, "root-minw", vm_rolef(v, "%lld", st->root_minw),
                "unbounded -- matches nothing: the search entry answers NOMATCH"
                " before any frame is pushed (SS4.4b's fixpoint, SS12 P-12)");
    /* [D46] the rung stamp's QUICK-GLANCE summary: which rung KINDS appear
     * ANYWHERE in this program, not which one "the" program uses. Read
     * straight off v->rungs, the same bitmask the <PREFIX>_VM_RUNGS macro is
     * built from. */
    vm_row3(o, "rungs",
            vm_mask_names(v, v->rungs, vm_rung_bit, vm_rung_kindname, VM_NRUNG),
            "comma-joined; the rungs section below says which quantifier took"
            " which");
    /* [ENG-BREP] the ladder's first rung, summarized the same way and for the
     * same reason. "possessive" here means at least one quantifier needs no
     * backtracking machinery at all; "backtracking" means at least one still
     * does. Both appearing is the mixed artifact a scalar would misreport. */
    vm_row3(o, "strategies",
            vm_mask_names(v, v->strats, vm_strat_bit, vm_strat_kindname, 2),
            "comma-joined; the strategies section below says which quantifier"
            " took which");
    /* [ENG-BREP] the pass's OWN census, from src/opt/possessify.c, and it is
     * deliberately not derived from the strategies rows below. Those are per
     * EMITTED quantifier, so a replicated bounded-repeat body contributes one
     * row per copy; these are per SOURCE `A_REP`, which is the only population
     * comparable with eng_brep_design.md §2.6's own census. Counting the rows
     * instead would measure replication as much as it measures the rule. */
    if (pcrec_cx_xhas(cx, PCREC_XKEY(POSSESSIFY)))
        /* The value is EMPTY, not "0/0": "0 of 0" would read as "this program
         * has no quantifiers", which is a different fact and usually a false
         * one. A denied pass has not counted anything, and an empty field is
         * the contract's own way of saying there is no value here. */
    {
        char why[160];
        snprintf(why, sizeof why, "DENIED (%s): the pass did not run, so nothing"
                 " here was analysed", PCREC_XKEY(POSSESSIFY)->lever);
        vm_row3(o, "possessify", NULL, why);
    }
    else
        vm_row3(o, "possessify",
                vm_rolef(v, "%d/%d", cx->poss_marked, cx->poss_total),
                "marked/total SOURCE quantifiers possessified"
                " (eng_brep_design.md S2)");
    /* The macro is <PREFIX>_NCAPS, not RX_NCAPS: naming a macro the artifact
     * does not contain would send a reader of a `-p myrx` listing looking for
     * a symbol that is not there. Every emitted name in this listing comes
     * from the caller's prefix. [K79] It is `cx->user_prefix`, not `v->up`:
     * `v->up` is the placeholder, and a listing cell passes through
     * `pcrec_sb_row`'s escaper, which would write it as the text `\x01Q`
     * that the finished-text render can no longer recognise (the seam
     * core/internal.h names). The listing is output only — no decision
     * measures it — so naming the real prefix here reads nothing K79 bars. */
    vm_row3(o, "caps", vm_rolef(v, "%d", st->ncaps),
            vm_rolef(v, "%s_NCAPS; %d capturing group%s in the pattern text",
                     pcrec_sb_upper(&cx->arena, cx->user_prefix),
                     (int)cx->ncap, cx->ncap == 1 ? "" : "s"));
    if (st->has_budget)
        vm_row3(o, "step-budget", vm_rolef(v, "%lld", st->budget),
                "backtrack resumptions");
    else
        vm_row3(o, "step-budget", NULL, "none (--fno-step-budget)");
    /* THREE ROWS where the old listing had one `; capacities` line carrying
     * two or three numbers: a consumer that wants the trail capacity should
     * ask for the trail capacity, not sub-parse a sentence. */
    vm_row3(o, "resume-frames", vm_rolef(v, "%lld", st->bt_frames), NULL);
    vm_row3(o, "trail-entries", vm_rolef(v, "%lld", st->trail_frames), NULL);
    if (st->ceiling > 0)
        vm_row3(o, "subject-ceiling", vm_rolef(v, "%lld", st->ceiling),
                "bytes");
    else
        vm_row3(o, "subject-ceiling", NULL, "exact: no subject ceiling");
    vm_row3(o, "labels", vm_rolef(v, "%d", v->nlabel), NULL);
    vm_row3(o, "events", vm_rolef(v, "%d", v->nev), NULL);
    /* The PRE-PASS count, not a recount of the event stream. It is what
     * PCREC_MAX_VM_RESUME_POINTS is checked against before emission, so
     * reporting it here is what lets a check compare the cap's own input
     * against the artifact that came out (tests/codegen/run_ir_listing.sh). */
    vm_row3(o, "resume-points", vm_rolef(v, "%lld", v->npush),
            "the PRE-PASS count the resume-point cap is checked against,"
            " never a recount of the event stream");
    vm_row3(o, "max-replicas", vm_rolef(v, "%lld", v->maxcopies),
            vm_rolef(v, "limit %d, checked before emission",
                     PCREC_MAX_VM_REPEAT_COPIES));
    /* [M4.6d] the MRL ceiling's three artifact-wide facts, which used to be a
     * three-line prose head on the PRUNING section. The VALUE vocabulary is
     * deliberately the same three words the `<PREFIX>_VM_PRUNE_CEILING` stamp
     * uses, so the FOURTH reader of `v.mrl_win` (design S9.3 S-LA13) and the
     * stamp are comparable by EQUALITY rather than by hunting a phrase inside
     * a sentence -- which is what tests/codegen's rule 1(d) had to do. The two
     * remain independently computed: R31 E3's defect was the stamp and the
     * ceiling-builders disagreeing, and this listing is one of the readers
     * that makes that visible. */
    vm_row3(o, "prune-ceiling",
            !v->mrl ? "none" : v->mrl_win ? "prefilter-window" : "subject-end",
            !v->mrl ? PCREC_XKEY(LENGTH_PRUNE)->lever
            : v->mrl_win
              ? "min(subject_length, prefilter window end) -- D51 ruling 2"
              : "the subject end -- either no prefilter, or the prefilter's"
                " window END is not a bound on this match's end: the pattern"
                " carries an ATOMIC GROUP (atomic_groups_design.md 4.4 H3) or a"
                " LOOKAROUND (lookaround_design.md 5.6), or the prefilter was"
                " built from the COUNT-COLLAPSED superset"
                " (prefilter_count_independence.md 2 H3, K39/[OPT-4]) -- the"
                " prefilter row above says which");
    vm_row3(o, "prune-bound-sites", vm_rolef(v, "%lld", v->nclamp), NULL);
    vm_row3(o, "prune-retreats", vm_rolef(v, "%lld", v->ndynskip),
            v->ndynskip ? "an outer counter-derived term was DROPPED (sound: it"
                          " under-estimates), so this artifact prunes less than"
                          " the analysis could"
                        : NULL);
    vm_row3(o, "islands", vm_rolef(v, "%d", nisl), NULL);
    vm_row3(o, "callout-sites", vm_rolef(v, "%d", ncallout), NULL);

    /* ---- slots ---------------------------------------------------------
     * The layout comes from vm_slot_guard/vm_slot_low, the same two functions
     * the emitter indexes with; "written" is derived from the VE_SET events,
     * so a slot the layout reserves and the program never writes shows up as
     * exactly that. */
    {
        static const char *const cols[4] = { "family", "slot", "holds", "note" };
        vm_sec(o, "slots", cols, 4);
    }
    /* The GROUP family is the one whose `slot` cell names a PAIR -- a capture
     * group owns its start and its end together and the "written" verdict is
     * a property of the pair, not of either half. `2,3` is the pair cell;
     * every other family is single-valued. */
    const size_t npair = (size_t)v->ngroups + 1;
    bool *written = pcrec_arena_alloc(&v->cx->arena, npair * sizeof *written);
    memset(written, 0, npair * sizeof *written);
    long long nread = 0;
    for (int i = 0; i < v->nev; i++, nread++)
        if (v->ev[i].k == VE_SET && v->ev[i].a >= 0 && (size_t)v->ev[i].a < 2 * npair)
            written[v->ev[i].a / 2] = true;
    pcrec_walk_trace("listset", v->ngroups, nread);
    for (int k = 0; k <= v->ngroups; k++) {
        const bool w = written[k];
        const char *what = k == 0 ? "$0 whole match" : vm_rolef(v, "group %d", k);
        vm_listing_slot_row(o, "group", vm_rolef(v, "%d,%d", 2 * k, 2 * k + 1),
                            what,
                            /* [M6.2 wave E] slot 0 STOPS being entry-only the
                             * moment a `\K` exists: that is the whole of the
                             * construct's mechanism, and a listing still
                             * claiming "written by the ENTRY, not the VM"
                             * would describe a different program from the one
                             * beside it. The listing's own constraint (S10:
                             * derived from the structure the emitter walks) is
                             * about drift like this, and it costs one
                             * condition. */
                            k == 0 ? (v->nkreset > 0
                                        ? "start written by the VM (\\K); end by the ENTRY"
                                        : "written by the ENTRY, not the VM (S3.4)")
                                   : (w ? "written on traverse, trailed" : "never written"));
    }
    vm_listing_slots(o, v, "guard", v->nguard_total, vm_slot_guard,
                     "empty-iteration guard",
                     "where the current iteration began (S3.3)",
                     "no empty-iteration guard slots: no nullable unbounded"
                     " quantifier on the frames rung");
    vm_listing_slots(o, v, "low", v->nlow, vm_slot_low,
                     "span-loop low-water", "the loop's entry position (S2.5)",
                     "no span-loop low-water slots: no cursor rung in this"
                     " program");
    if (v->nlblow_total > 0)
        vm_listing_slots(o, v, "low", v->nlblow_total, vm_slot_lblow,
                         "lookbehind nearest start",
                         "a varying lookbehind branch's nearest candidate"
                         " start (vlookbehind S5.1)", NULL);
    vm_listing_slots(o, v, "mark", v->nmark, vm_slot_mark, "cut mark",
                     "resume-stack depth at entry -- a possessified loop's "
                     "(eng_brep_design.md S2) or an atomic group's ([M6.4.2])",
                     NULL);
    /* The one family with MORE THAN ONE ROW PER INDEX, which is why it cannot
     * use vm_listing_slots: its three rows come from ONE loop index, so the
     * section reads entry, low-water, ceiling, entry, low-water, ceiling for
     * two revdet loops, and a per-family walk would reorder it. */
    if (v->nrev == 0)
        vm_listing_slot_row(o, "revdet", NULL, NULL, NULL);
    else
        for (int i = 0; i < v->nrev; i++)
            for (int j = 0; j < 3; j++)
                vm_listing_slot_row(o, "revdet",
                                    vm_rolef(v, "%d", vm_slot_rev(v, i, j)),
                                    vm_revdet_slot_desc[j][0],
                                    vm_revdet_slot_desc[j][1]);
    /* [M6.6.2] the lookaround's two families. They are listed SEPARATELY and
     * their counts can differ, which is the point: `nlookmark < nlookpos` says
     * this artifact contains a NON-ATOMIC form, and that is how a reader tells
     * the two atomicities apart in the listing (design §3.6). */
    vm_listing_slots(o, v, "lookmark", v->nlookmark, vm_slot_lookmark,
                     "lookaround cut mark",
                     "resume-stack depth at the assertion's entry -- the atomic "
                     "and negative forms commit ([M6.6.2])", NULL);
    vm_listing_slots(o, v, "lookpos", v->nlookpos, vm_slot_lookpos,
                     "lookaround cursor",
                     "the entry position the assertion restores: a lookaround "
                     "keeps the VERDICT and discards the POSITION", NULL);

    /* ---- rungs -----------------------------------------------------------
     * [D46] the PER-QUANTIFIER detail the summary's `rungs` row folds into one
     * bitmask. One row per A_REP, in emission order, each naming the label the
     * rung was recorded against (vm_rung_mark's own `entry` argument) and the
     * rung kind — never re-derived: every row below is a VE_RUNG event
     * vm_cursor_rep / vm_rep's frames fallthrough appended at the same call
     * that decided the rung. */
    {
        static const char *const cols[3] = { "label", "kind", "detail" };
        vm_sec(o, "rungs", cols, 3);
        vm_listing_events(o, v, VE_RUNG, vm_rung_kindname,
                          "none: no quantifier in this program consulted the"
                          " rung ladder at all");

        /* ---- strategies --------------------------------------------------
         * [ENG-BREP] the per-quantifier possessification verdict, as ACTED ON:
         * every row is a VE_STRAT event appended by the same vm_rung_mark()
         * call that decided the emitted shape, so a row saying "possessive"
         * and an artifact that emitted a resume frame for that quantifier are
         * not two things that could disagree — there is one call and it did
         * both. */
        vm_sec(o, "strategies", cols, 3);
        vm_listing_events(o, v, VE_STRAT, vm_strat_kindname,
                          "none: this program has no quantifier to possessify");

        /* ---- pruning -----------------------------------------------------
         * [M4.6d] the per-quantifier MRL verdict, as ACTED ON. Same
         * construction and same guarantee as the two sections above: every row
         * is a VE_PRUNE event appended by the site that had the quantifier's
         * own minrest in hand, so "clamped" here and a bound in the emitted C
         * are one fact recorded once, not two that could disagree. The
         * ceiling, the bound-site count and the retreat count are `summary`
         * rows: they are artifact-wide, not per quantifier. */
        vm_sec(o, "pruning", cols, 3);
        vm_listing_events(o, v, VE_PRUNE, vm_prune_kindname,
                          "none: this program has no quantifier to bound");
    }

    /* ---- program -------------------------------------------------------*/
    {
        static const char *const cols[5] =
            { "label", "op", "args", "target", "note" };
        vm_sec(o, "program", cols, 5);
    }
    for (int i = 0; i < v->nev; i++) {
        const VEvent *e = &v->ev[i];
        switch (e->k) {
        case VE_LABEL:
            vm_prow(o, vm_rolef(v, "L%d", e->a), "label", NULL, NULL, e->role);
            break;
        case VE_CLASS: {
            /* Job-owned scratch (see Job.scr_desc): the `pcrec_sb_row` into `o`
             * below can longjmp on a ladder trial's abort while this text is
             * live, and a local's buffer would be orphaned. The `summary`
             * section's pattern cell uses the same buffer and is long
             * finished; no two cells of ONE row are ever built in it. */
            StrBuf *d = &v->cx->job->scr_desc;
            d->len = 0; if (d->p) d->p[0] = 0;
            vm_cls_describe(v, d, e->a);
            vm_prow(o, NULL, "consume", d->p ? d->p : "?",
                    vm_rolef(v, "L%d", e->b), NULL);
            break;
        }
        case VE_WCLASS: {
            /* `VE_CLASS`'s Job-owned scratch, for its reason. */
            StrBuf *d = &v->cx->job->scr_desc;
            d->len = 0; if (d->p) d->p[0] = 0;
            vm_wcls_describe(v, d, e->a);
            vm_prow(o, NULL, "consume", d->p ? d->p : "?",
                    vm_rolef(v, "L%d", e->b), NULL);
            break;
        }
        case VE_LIT:
            vm_prow(o, NULL, "compare", e->role, vm_rolef(v, "L%d", e->b), NULL);
            break;
        case VE_ASSERT:
            vm_prow(o, NULL, "assert", e->role ? e->role : "?",
                    vm_rolef(v, "L%d", e->a), NULL);
            break;
        case VE_PUSH:
            vm_prow(o, NULL, "push", NULL, vm_rolef(v, "L%d", e->a),
                    e->role ? e->role : "choice point");
            break;
        case VE_SET:
            vm_prow(o, NULL, "set",
                    vm_rolef(v, "slot_values[%d] <- scan_position", e->a),
                    NULL, e->role);
            break;
        case VE_GOTO:
            vm_prow(o, NULL, "goto", NULL, vm_rolef(v, "L%d", e->a), NULL);
            break;
        case VE_FAIL:
            vm_prow(o, NULL, "fail", NULL, NULL, "backtrack");
            break;
        case VE_NOTE:
            vm_prow(o, NULL, "note", NULL, NULL, e->role);
            break;
        case VE_ACCEPT:
            vm_prow(o, NULL, "accept", NULL, NULL, NULL);
            break;
        case VE_ISLAND: case VE_CALLOUT:
            break;
        case VE_RUNG:
        case VE_STRAT:
        case VE_PRUNE:
            /* the rungs, strategies and pruning sections above are these
             * events' own views; program stays a straight-line trace of what
             * actually executes, and neither a rung nor a strategy selection
             * writes C of its own to trace. */
            break;
        /* [DD-14 wave B+C] BOTH WRITE C, so like VE_CUT and unlike
         * VE_RUNG/VE_STRAT/VE_PRUNE they belong in the straight-line trace:
         * a call and a return are things that EXECUTE. `args` is the CALLEE
         * and `target` the RETURN label. */
        case VE_CALL:
            vm_prow(o, NULL, "call", vm_rolef(v, "L%d", e->a),
                    vm_rolef(v, "L%d", e->b),
                    e->role ? e->role : "subroutine call");
            break;
        case VE_RETURN:
            vm_prow(o, NULL, "return", "goto* frame.call_ret", NULL,
                    e->role ? e->role
                            : "the callee region's own exit (never the "
                              "lexical occurrence's)");
            break;
        case VE_CUT:
            /* [ENG-BREP] this one DOES write C, so unlike the two above it
             * belongs in the trace. */
            vm_prow(o, NULL, "cut",
                    vm_rolef(v, "frames <- slot_values[%d]", e->a), NULL,
                    e->role ? e->role : "commit: discard the loop's frames");
            break;
        }
    }
    /* The two TERMINAL labels, which are labels like any other and are rows
     * like any other -- they were two trailing prose lines with no column
     * structure at all. */
    vm_prow(o, "accept", "label", NULL, NULL,
            "return scan_position - ctx->pos; the capture slots at this instant"
            " ARE the answer (S3.1)");
    vm_prow(o, "fail", "label", NULL, NULL,
            "the ONLY backtracker and the only indirect jump; one step charged"
            " here (S4.2)");

    /* ---- choicepoints --------------------------------------------------*/
    {
        static const char *const cols[3] = { "label", "resume", "note" };
        vm_sec(o, "choicepoints", cols, 3);
        int n = 0, cur = -1;
        for (int i = 0; i < v->nev; i++) {
            if (v->ev[i].k == VE_LABEL) cur = v->ev[i].a;
            if (v->ev[i].k != VE_PUSH) continue;
            n++;
            vm_row3(o, vm_rolef(v, "L%d", cur), vm_rolef(v, "L%d", v->ev[i].a),
                    v->ev[i].role);
        }
        if (n == 0)
            vm_row3(o, NULL, NULL,
                    "none: this program never backtracks -- it is a straight"
                    " line, and the resume stack is never pushed. PREFERENCE"
                    " ORDER: the frame pushed at a site resumes the LESS"
                    " preferred alternative");
    }

    /* ---- islands / callouts --------------------------------------------
     * [ENG-ISL] STEP 1, 2026-09-03: THE PRODUCER EXISTS. Every row below is a
     * VE_ISLAND event `vm_isl_emit` appended in the same call that wrote the
     * trie, so this section cannot claim an island the program does not
     * contain — S10's rule, and the reason a listing is not a second walk.
     * The COUNTS are `summary` rows (`islands`, `callout-sites`); these two
     * sections carry the rows. */
    {
        static const char *const cols[3] = { "label", "width", "note" };
        vm_sec(o, "islands", cols, 3);
        for (int i = 0; i < v->nev; i++) {
            if (v->ev[i].k != VE_ISLAND) continue;
            vm_row3(o, vm_rolef(v, "L%d", v->ev[i].a),
                    vm_rolef(v, "%d", v->ev[i].b), v->ev[i].role);
        }
        if (nisl == 0)
            vm_row3(o, NULL, NULL,
                    "none: no flat alternation in this program has a finite"
                    " literal language, so src/gen/emit_vm.c's alternation"
                    " island declined every one -- docs/spec/tuning.md S2.20");
    }
    {
        /* [INLINE-C] 1b THE PRODUCER EXISTS (`vm_callout`), and the section
         * has the shape the islands section had when its producer landed: a
         * row per VE_CALLOUT event, so it cannot claim a site the program
         * does not contain. A site emitted twice (an unrolled repeat) is two
         * rows with one site number. The firing class and its reason are
         * `pcrec_callout_sites`' (inline_c.md §1.10), read off the node. */
        static const char *const cols[7] = { "label", "site", "binding",
                                             "width", "class", "tail", "note" };
        vm_sec(o, "callouts", cols, 7);
        for (int i = 0; i < v->nev; i++) {
            if (v->ev[i].k != VE_CALLOUT) continue;
            const Ast *a = v->cx->callout_nodes[v->ev[i].b];
            const char *row[7] = {
                vm_rolef(v, "L%d", v->ev[i].a),
                vm_rolef(v, "%d", v->ev[i].b),
                pcrec_callout_binding(v->cx, a).symbol,
                a->u.callout->consume ? "consume" : "check",
                pcrec_callout_class_name(a->u.callout->fclass),
                a->u.callout->tail ? "tail" : "-",
                v->ev[i].role,
            };
            pcrec_sb_row(o, row, 7);
        }
        if (ncallout == 0) {
            const char *cells[7] = {
                NULL, NULL, NULL, NULL, NULL, NULL,
                "none: this pattern has no callout site"
            };
            pcrec_sb_row(o, cells, 7);
        }
    }
}

/* ---- the artifact -------------------------------------------------------*/

/* [DD-14.FB] (D71 item 2, spec §10.4) THE RESUME FRAME AND TRAIL ENTRY, AS
 * ONE MEMBER LIST WITH TWO CONSUMERS.
 *
 * The caller-buffer surface publishes a BYTE SIZE per frame and per trail
 * entry, because the descriptor takes CAPACITIES and the caller has to turn
 * its `mmap` length into one. That size cannot be a `sizeof` in the emitted
 * header: the two structs are `.c`-private (design §5.4 — exporting the frame
 * layout would pin, as ABI, a layout that `has_linked_calls` and `--trace`
 * both move), so the header would be naming a type it does not declare. It is
 * therefore a STAMPED LITERAL, and a stamped literal computed independently of
 * the struct text is exactly the two-sources-that-can-disagree defect this
 * project has recorded three times.
 *
 * SO THERE IS ONE SOURCE. `vm_frame_fields`/`vm_trail_fields` build a member
 * list; `vm_layout` computes the size and alignment from it; the struct is
 * EMITTED from the same list. A member added to the struct is a member added
 * to the size by construction, not by remembering.
 *
 * AND THE ARTIFACT CHECKS THE RESULT ANYWAY. `vm_layout` applies C's ordinary
 * layout rule using the sizes and alignments of the compiler that runs pcrec,
 * which is exact for the overwhelmingly common case (compile the pattern on
 * the machine that compiles the artifact) and can be wrong for a
 * cross-compile. So the emitted file carries a `_Static_assert` per macro
 * comparing it against the real `sizeof`: a mismatch is a loud compile error
 * naming the fix, never a silent under-allocation in a caller who divided by
 * the wrong number. That same assertion is what catches sabotage row S-FB6
 * (`_RESUME_FRAME_SIZE` stamped from the wrong struct) at build time rather
 * than as an overrun under ASan. */
typedef struct {
    const char *decl;   /* the member's emitted text, e.g. "size_t trail_mark;" */
    size_t      size;
    size_t      align;
} VmField;

/* C's struct layout rule, applied to the list: align each member up to its own
 * alignment, then round the total up to the widest member's. Bit-fields,
 * over-aligned types and packed attributes would all break this and none of
 * them appear in either struct — which is a property of the two lists below,
 * checked by the `_Static_assert` the artifact carries. */
static int vm_layout(const VmField *f, int n, int *out_align)
{
    size_t off = 0, maxa = 1;
    int i;
    for (i = 0; i < n; i++) {
        if (f[i].align > maxa) maxa = f[i].align;
        off = (off + f[i].align - 1) / f[i].align * f[i].align;
        off += f[i].size;
    }
    off = (off + maxa - 1) / maxa * maxa;
    if (out_align) *out_align = (int)maxa;
    return (int)off;
}

/* THE FRAME'S MEMBERS, IN EMISSION ORDER, and the order is load-bearing twice
 * over: it is what the size arithmetic above measures, and it is the order the
 * pre-[DD-14.FB] artifact already had, so a call-free untraced artifact's
 * frame stays 24 bytes and a call-bearing one stays 40 (MEASURED — the two
 * counters widening from `unsigned` to `size_t`, §11 item 9, lands entirely in
 * padding on an LP64 target).
 *
 * `trail_mark` AND `call_top` ARE `size_t`, NOT `unsigned`, and that is §11
 * item 9's answer rather than a style choice. The descriptor's counts are
 * `size_t`; a caller reserving 4 GB of frames — the very caller this feature
 * targets — would otherwise have its capacity silently truncated at
 * `UINT_MAX` and its depth counter wrap past the guard, which is design
 * §12's P-3 predicting that the first implementation clamps without saying
 * so. Widening is the alternative to clamping and it costs nothing here:
 * both fields sit in what was padding. */
static int vm_frame_fields(bool has_linked_calls, bool tracing, VmField *out)
{
    int n = 0;
    out[n].decl = "const void *resume_label;";
    out[n].size = sizeof(const void *); out[n].align = _Alignof(const void *); n++;
    out[n].decl = "size_t resume_position;";
    out[n].size = sizeof(size_t);       out[n].align = _Alignof(size_t);       n++;
    out[n].decl = "size_t trail_mark;";
    out[n].size = sizeof(size_t);       out[n].align = _Alignof(size_t);       n++;
    if (tracing) {
        out[n].decl = "int id;";
        out[n].size = sizeof(int);      out[n].align = _Alignof(int);          n++;
    }
    if (has_linked_calls) {
        out[n].decl = "const void *call_ret;";
        out[n].size = sizeof(const void *); out[n].align = _Alignof(const void *); n++;
        out[n].decl = "size_t call_top;";
        out[n].size = sizeof(size_t);   out[n].align = _Alignof(size_t);       n++;
    }
    return n;
}

/* The trail entry. `slot_index` stays `unsigned` deliberately: it indexes the
 * SLOT array, whose size is the compile-time `<PREFIX>_NSLOTS`, and has no
 * relation to any caller-supplied capacity — the argument that widens the two
 * depth counters says nothing about it. */
static int vm_trail_fields(VmField *out)
{
    int n = 0;
    out[n].decl = "unsigned slot_index;";
    out[n].size = sizeof(unsigned);   out[n].align = _Alignof(unsigned);   n++;
    out[n].decl = "ptrdiff_t saved_value;";
    out[n].size = sizeof(ptrdiff_t);  out[n].align = _Alignof(ptrdiff_t);  n++;
    return n;
}

/* Join a member list into one line of struct body text. */
static void vm_fields_join(StrBuf *sb, const VmField *f, int n)
{
    int i;
    for (i = 0; i < n; i++) {
        if (i) pcrec_sb_puts(sb, " ");
        pcrec_sb_puts(sb, f[i].decl);
    }
}


/* WHAT THE PLAN PHASE HANDS THE EMISSION PHASES: every number the artifact's
 * text is sized, bound and stamped from, decided once, before a byte of that
 * text is written. `vm_plan` produces it; the five `vm_emit_*` phases only
 * read it.
 *
 * It is a TRANSPORT, not a namespace. Each phase unpacks the two or three
 * members it uses into the local names its own body already spells: §2.5's
 * `bt_frames`, `ceiling` and their four siblings are read at ~60 sites across
 * the emission, and `pl->caps.x` at every one of them would buy a reader
 * nothing (coding_guide §1.7 and §4's editing principle) while rewriting text
 * sabotage rows sit on.
 *
 * WHY NOT `Vm`, which is the other place a fact could live. `Vm` carries what
 * the WALK reads and writes — the slot counters, the region tables, and what
 * the emitted program turned out to CONTAIN. This carries what the walk is
 * already finished with, and putting it in `Vm` would make a phase-ordered
 * fact look like walk state. `VmCaps` immediately above is the precedent: a
 * policy block's verdict, returned rather than parked. */
typedef struct {
    VmCaps      caps;      /* §2.5's two capacities, D49's two budgets and the
                             * honest ceiling — `vm_plan_capacities`' verdict,
                             * carried whole so the policy has one home */
    int         nstate;    /* the slot array's width: `<PREFIX>_NSLOTS` */
    BufSurface  bufs;      /* [DD-14.FB] the caller-buffer sizing surface. The
                             * prologue writes the macros from it and `rx_info`
                             * reflects it, so they are one value read twice */
    VmField     frame_fields[8], trail_fields[4];
    int         nframe_fields, ntrail_fields;
    long long   fast_frames, fast_trail;  /* [OPT-1] the fast tier's capacity
                                            * pair; equal to the stamped
                                            * default pair when !tiered */
    bool        tiered;    /* [OPT-1] the fast tier differs from the default,
                             * so the artifact emits the two-tier shape */
    /* THREE SPELLINGS BUILT ONCE, because several phases write each of them
     * and a rename must not be able to leave one behind. */
    const char *frames_sentinel;  /* `<PREFIX>_R_FRAMES` — the private FRAMES
                                    * give-up the two ANCHORED entries see */
    const char *mrl_param;        /* `, const size_t <p>_window_end` — the MRL
                                    * ceiling's parameter, at the declaration,
                                    * the definition and three call sites */
    const char *gst_param;        /* `, const size_t <p>_search_from` — `\G`'s,
                                    * appended AFTER the ceiling's so the two
                                    * are order-independent at every site */
} VmPlan;

/* WHICH RUNG OF THE ENTRY CHAIN THIS ARTIFACT TAKES, and the two attribute
 * strings that spell it. `vm_plan_entry` decides it; `vm_emit_stamps` reports
 * it and `vm_emit_search_body`/`vm_emit_entries` write it.
 *
 * Separate from `VmPlan` because it is decided from a DIFFERENT input — the
 * emitted program's own byte count and what it turned out to touch, not the
 * pattern's cost — and because a reader asking "what shape are the entries"
 * should not have to read the capacity policy to find out. */
typedef struct {
    int         shape;       /* PCREC_VM_ENTRY_{PLAIN,SHARED,FORWARD,INLINE},
                               * never AUTO: the ladder below resolves it */
    const char *ai;          /* the thin helpers' attribute text, or "" */
    const char *ai_body;     /* the matcher body's attribute text, or "" */
    bool        fwd_entries; /* the un-suffixed entries FORWARD to `_in` */
    size_t      program_bytes; /* the program length the size term compared
                                 * (and `<PREFIX>_VM_PROGRAM_BYTES` reports):
                                 * taken BEFORE [OPT-CLSPACK]'s re-spelling,
                                 * so the table form never moves the rung */
} VmEntry;

/* Fills `v` with every fact the emission phases read that does not depend on
 * emitting: the context, scratch-buffer and prefix handles, the slot-layout
 * group count with its backreference pending map, the artifact-wide axes
 * (tracing, unroll K, MRL and the prefilter-window predicate), the reported
 * capture count, the root's minimum width, and the call graph with its
 * per-region tables. Also fills `g` — `pcrec_gen_names`' entry-point names —
 * whose uppercased prefix `v->up` then points at.
 *
 * Nothing here reads anything a later phase computes, which is what makes it
 * one phase. What does matter is that all of it happens BEFORE the slot
 * pre-pass and the walk: `unroll_k`, `tracing`, `mrl` and `mrl_win` are read
 * off `v` at the emission sites rather than passed to them, so a field set
 * late is a field the pre-pass and the emitter disagree about.
 *
 * Call it once, on a `Vm` the caller owns for the whole emission: `pend_of`
 * and the region tables are arena text with the compile's lifetime. */
static void vm_init(Vm *v, Ctx *cx, Ast *root, GenNames *g)
{
    memset(v, 0, sizeof *v);
    v->cx = cx;
    v->p = cx->opt->prefix;

    /* [DD-14.EMPTY] THE ROOT'S MINIMUM WIDTH, READ HERE AND NOT AT ENGINE
     * SELECTION. `pcrec_minw` reads an `A_CALL`'s contribution off
     * `u.call.minw`, the Kleene-from-infinity fixpoint `pcrec_callgraph_build`
     * computes and caches on the node (src/opt/mrl.c's `A_CALL` arm, design
     * §4.4b). The check belongs to THIS emitter whatever the pass order,
     * because it is about what the ARTIFACT enforces at its search entry and
     * only this emitter writes a search entry. MEASURED on all three
     * empty-language cells of tests/recursion/leftrec.rxt + mrl.rxt: asked
     * here the fixpoint is final and all three read PCREC_MINW_MAX
     * (1099511627776 = 2^40); asked in `select_engine.c` under the pass order
     * that shipped before [DD-14 wave G] they read 1, 1, 0 — sound, since
     * this analysis's safe direction is UNDER-estimating, and useless, since
     * a root check placed there could never fire.
     *
     * WHY THIS EMITTER AND NOT emit_dfa.c TOO. The only construct that can
     * drive a root minw to the ceiling is a call whose callee's language is
     * EMPTY (`X = a? X b`), and `A_CALL` is structurally VM_ONLY (design
     * §8.1), so a pattern that can reach the ceiling can only reach THIS
     * emitter. MEASURED rather than argued: over every `pattern` line under
     * tests/ (2,568 distinct), exactly FOUR reach the ceiling and all four
     * are call-bearing -- so the DFA arm would be dead code AND would move
     * bytes on a population the identity gates hold constant.
     *
     * The pass-order move this comment used to narrate, and the retracted
     * premise it once defended the move with: docs/dev/plan_completed.md
     * [DD-14.EMPTY]. */
    v->root_minw = pcrec_minw(root);
    /* [M6.5.2] `ngroups` IS THE SLOT-LAYOUT GROUP COUNT, and it is no longer
     * the same number as the artifact's reported `NCAPS`.
     *
     * §6.3's ruling: under `--no-captures` a group a BACKREFERENCE names keeps
     * its internal slots and reports none — `\K`'s precedent, where the flag
     * drops the group slots a CALLER can see and not the machinery a match
     * needs. So the slot array must span the highest MARKED group even when no
     * capture is reported, while `NCAPS` stays 1 and `caps_out` copies only
     * the whole-match pair. For a captures-on build the two numbers coincide
     * exactly as they always have, and for a `--no-captures` build with no
     * backreference `ngroups` is 0 and every downstream number is what it was
     * before this module existed.
     *
     * The parser has already deleted the `A_CAP` wrapper of every UNMARKED
     * group on a `--no-captures` build (`pcrec_bref_resolve`), so the slots
     * this reserves for the gaps below the highest marked number are never
     * written. They are reserved because the layout indexes by GROUP NUMBER —
     * `(a)(b)(c)\3` needs slot 6, whatever groups 1 and 2 do — and a
     * compacting map would be a second numbering for the emitter, the
     * listing and `report_captures` to agree about. */
    {
        int nmarkarr = (int)cx->ncap + 1;
        bool *mk = pcrec_arena_alloc(&cx->arena, (size_t)nmarkarr * sizeof *mk);
        memset(mk, 0, (size_t)nmarkarr * sizeof *mk);
        pcrec_bref_mark(&cx->arena, root, mk, nmarkarr);
        int *pend = pcrec_arena_alloc(&cx->arena, (size_t)nmarkarr * sizeof *pend);
        int npend = 0, highest = 0;
        for (int grp = 0; grp < nmarkarr; grp++) {
            pend[grp] = -1;
            if (grp > 0 && mk[grp]) { pend[grp] = npend++; highest = grp; }
        }
        v->ngroups = cx->want_caps ? (int)cx->ncap : highest;
        v->pend_of = pend;
        v->npend_total = npend;
    }
    /* Set BEFORE the walk: vm_push_at reads it to decide whether the emitted
     * RX_PUSH carries its label id. */
    v->tracing = pcrec_opt_has(cx->opt, PCREC_TRACE);
    /* [ENG-BREP counter-K] K, resolved ONCE here. Set BEFORE vm_count_slots,
     * which is the first of the three consumers to run — vm_counter_fits reads
     * it, and a zero would make every quantifier "below K" and silently
     * disable the rung in the pre-pass while the emitter used the real value. */
    v->unroll_k = cx->opt->unroll_k > 0 ? cx->opt->unroll_k
                                       : PCREC_DEFAULT_UNROLL_K;
    /* [M4.6d] MRL's two artifact-wide facts, both set BEFORE the walk. The
     * enable flag is read at every emission site; the ceiling FORM is read
     * only by the stamp and by the entry points, because the walk itself sees
     * the ceiling through a macro and never needs to know which of the two it
     * is. `fit.prefilter` is select_engine's verdict and is final by now. */
    v->mrl     = !pcrec_cx_xhas(cx, PCREC_XKEY(LENGTH_PRUNE));
    /* [M6.4.2 / M6.6.2 wave E / OPT-4] RULE H3 — THE PREFILTER'S SPAN END IS
     * AN UPPER BOUND ONLY WHERE THE PREFILTER ANSWERS FOR THIS EXACT
     * LANGUAGE, and the three conjuncts are three ways it does not.
     *
     * The prefilter is the capture-erased DFA, built from a lowering that can
     * be LOOSER than the pattern. On every one of the three, H1 (rejection —
     * no prefilter match means no match) and H2 (the span START, a lower
     * bound the emitted loop re-asks on every retry) survive verbatim,
     * because a SUPERSET language cannot reject what the pattern accepts.
     * The span END does not survive: the forward machine is a PRIORITY DFA
     * reporting the leftmost-FIRST end, so enlarging the language can let an
     * EARLIER branch win and move that end DOWN, below the real match's end
     * — silent match loss in the DEFAULT engine.
     *
     *   - ATOMIC (`pcrec_has_atomic`): src/ir/nfa.c lowers an atomic body
     *     transparently — a subset construction keeps every alternative alive,
     *     which IS the non-atomic semantics — so the prefilter answers for the
     *     UNCUT language. `(?>a|ab)c|abcd` on "abcd" is (0,4); the uncut twin
     *     is (0,3). MEASURED: 122 refuting cells over 17,640, and — on the
     *     EMITTED prefilter rather than inferred from an oracle — 114 cells
     *     across 42 patterns carrying a "prefilter-window" ceiling AND a
     *     window end strictly BELOW the cut match's end.
     *   - LOOKAROUND (`pcrec_has_lookaround`; design §5.6(2)): the `A_LOOK`
     *     arm lowers to EPSILON — the assertion is simply erased — so the
     *     prefilter answers for the lookaround-FREE language
     *     (`L(P) SUBSET L(erase(P))` at every position, §5.3's one-line
     *     proof). `((?:a(?!q)|aq)(?:xy){0,4}q)` on "aqq" is (0,3); the erased
     *     twin `((?:a|aq)(?:xy){0,4}q)` anchored there ends at 2. The witness
     *     is in tests/lookaround/prefilter.rxt by name, and before this
     *     conjunct landed pcrec answered NOMATCH on every one of that block's
     *     matching subjects. MEASURED (§5.4/§5.5): 8 sharp H3 violations over
     *     45 cells, and 16 of 30 swept shapes carrying a LIVE
     *     "prefilter-window" ceiling AND a window end strictly below the true
     *     match's end.
     *   - COUNT-COLLAPSED (`fit.prefilter_collapsed`;
     *     docs/design/prefilter_count_independence.md §2/§3): on a collapse
     *     rung, or under `-fprefilter-collapse`, the prefilter is built from
     *     the count-collapsed lowering (src/ir/nfa.c's `A_REP` arm, every
     *     counted repeat as `X{min(m,1),}`), a strict superset by §3's
     *     one-line proof — the identical hazard reached by enlarging the
     *     language rather than by uncutting it, with no new argument needed.
     *
     * EACH PREDICATE IS FLAT AND THAT IS DELIBERATE. §5.4 shows the
     * lookaround hazard needs a lookaround inside an ALTERNATION, so a
     * narrower predicate could ask for that shape; it is rejected, there and
     * for the collapse, because the shape condition is a second analysis with
     * no independent check, and its failure mode is silent match loss where
     * the flat one's is a pruning ceiling a pattern rarely had — 221 of the
     * corpus's 244 counted-repeat hybrid artifacts keep theirs, because they
     * stay under the knee and are never collapsed at all. Dropping the
     * PREFILTER entirely was the other alternative and is strictly worse: it
     * discards H1 and H2 as well, a DD-2 regression by engine_m4.md §4.7's
     * own standard, where keeping rejection and the start seed and dropping
     * only the ceiling costs one predicate.
     *
     * EACH READ OFF THE RIGHT SOURCE, FOR ITS OWN REASON. The two AST
     * kinds are the E1 record's, sealed on the POST-DISCHARGE tree, so a pass
     * that ever proves a cut or an assertion vacuous gives the pattern its
     * ceiling back (`[^"]*+"` loses nothing). The collapse is a per-artifact SELECTION and
     * is read off `fit`, never re-derived: `pcrec_has_collapsible_rep(root)`
     * asked here would disagree with the builder whenever the knee or a flag
     * decided otherwise — the two-sources defect R31 E3 found in this very
     * expression.
     *
     * THREE SITES READ THIS ONE FLAG, and the three-ness is R31 E3's whole
     * finding: the `--emit-ir` description, the `RX_VM_PRUNE_CEILING` STAMP,
     * and the two lines that BUILD the ceiling — the search entry's
     * `window_end = min(window[0][1], n)` and the retry recompute. Those two
     * were once gated on `prefn` and `v->nclamp > 0` and not on this flag at
     * all, so flipping it would have stamped "subject-end" on an artifact
     * whose ceiling was still live. codegen rule 1 asserts on BOTH sources,
     * because either alone is satisfiable by a half-done edit; S-LA13 is the
     * row, and it sabotages the two BUILDERS while leaving the stamp reading
     * the flag. */
    /* [OPT-REVEND] L0 THE LOCATE -> FINISH BOUNDARY's ONE SITE
     * (locate_finish.md §1.2, LR-S2): the inlined body's span is the match's
     * (`SPAN`) where its language is the pattern's, and only a lower bound
     * (`LOWER`) where an erasure widened it. The entry, the RETRY recompute
     * and the adaptive re-seed all read this field, so the projection covers
     * the three window consumers by construction. */
    v->mrl_win = pcrec_scan_says(cx, SCAN_ASK_VM_WINDOW);
    if (pcrec_artifact_has_dfa_scan(cx))
        PCREC_CAND_TRACE_REC("BOUNDARY", "vm", v->mrl_win ? "SPAN" : "LOWER", "boundary");
    v->fmin    = 0;   /* nothing follows the whole pattern */

    pcrec_gen_names(cx, g);
    /* [REVW.2] wave 2: ONE derivation, pointed at twice. This was a `memcpy`
     * of `g->upper`'s 80 bytes into `v`'s own 80-byte copy, the last fixed
     * scratch buffer in either emitter outside the encoding seam; both are
     * now `pcrec_sb_upper`'s arena text, which outlives the emission that reads
     * it. Every one of `v->up`'s readers is a `%s` or a `const char *`
     * parameter and none of them changed. */
    v->up = g->upper;
    /* The body opens here, on the spellings it renders with; nothing has
     * been written to it yet. */
    v->sb = pcrec_vm_stmt_open(cx, v->p, v->up, pcrec_opt_has(cx->opt, PCREC_TRACE));
#ifdef PCREC_SIMD_WITNESS
    pcrec_vm_b_witness(v->sb);   /* [MEMFN] RQ-3: the knee's own block */
#endif

    /* THE REPORTED capture count, which `--no-captures` pins at 1 whatever
     * the slot layout holds (§6.3, and §10's measured row: `--no-captures
     * '(a)\1'` must still MATCH "aa" and must deliver no group offsets). */
    v->ncaps = cx->want_caps ? v->ngroups + 1 : 1;

    /* [DD-14 wave B+C] THE CALL GRAPH.
     *
     * `cx->callgraph` is NULL for a call-free pattern, so `has_calls` is the
     * ONE flag every byte this module adds to an artifact is gated on — the
     * frame's two fields, `RX_PUSH`'s extra line, `RX_CALL`, the fail label's
     * line and the two resets. §9.1's identity claim is therefore structural.
     *
     * `pcrec_nullable`, which `vm_cost`, `vm_count_slots`, `vm_lifts` and the
     * emitter all consult, reads `u.call.nonnullable` for a call. The emitter
     * used to run that fixpoint here, first; since K69 it is published by
     * `pcrec_callgraph_build` (`cg_publish`, read off `minw`), before the
     * E1 seal, so every walk below reads the settled answer. */
    v->cg = cx->callgraph;
    v->has_calls = v->cg != NULL;
    v->nregion = pcrec_callgraph_ntargets(v->cg);
    if (v->has_calls) {
        const int nt = v->nregion;

        v->rgn_lbl  = pcrec_arena_alloc(&cx->arena, (size_t)nt * sizeof *v->rgn_lbl);
        v->rgn_exit = pcrec_arena_alloc(&cx->arena, (size_t)nt * sizeof *v->rgn_exit);
        v->rgn_w    = pcrec_arena_alloc(&cx->arena, (size_t)nt * sizeof *v->rgn_w);
        v->rgn_nw   = pcrec_arena_alloc(&cx->arena, (size_t)nt * sizeof *v->rgn_nw);
        v->rgn_cost = pcrec_arena_alloc(&cx->arena, (size_t)nt * sizeof *v->rgn_cost);
        for (int i = 0; i < nt; i++) { v->rgn_w[i] = NULL; v->rgn_nw[i] = 0; }

        vm_plan_regions(v);
    }
}

/* The fewest nodes the counted program can have, read from the slot totals: a
 * node owns at most one slot of a family, a splice site, whatever the size of
 * its save block, is one node, and a lookbehind's `low` slots are one for a
 * varying branch, which is a node itself. `vm_plan` checks it against the
 * nodes emission charged. */
static long long vm_node_floor(const Vm *v)
{
    const int fam[] = { v->nguard_total, v->nlow_total - v->nlblow_total,
                        v->nlblow_total, v->nmark_total, v->nrev_total,
                        v->nctr_total, v->nlookmark_total, v->nlookpos_total,
                        v->nspliced };
    long long most = 0;
    for (size_t i = 0; i < sizeof fam / sizeof *fam; i++)
        if (fam[i] > most) most = fam[i];
    return most;
}

/* The nodes the counted program will charge, or fewer: a lookbehind of several
 * branches may count one a branch, and an island turned into a chain its leaves. */
static long long vm_prog_floor(const Vm *v)
{
    return pcrec_vm_fadd(v->prog_nodes, v->isl_over_cap ? v->prog_chain : v->prog_isl);
}

/* Counts the artifact's slots, emits its program into the scratch buffer, and
 * decides every capacity, budget and storage size the emission that follows is
 * written from — filling `pl`, and the running-total halves of `v` the
 * emission reads.
 *
 * It is one phase because it is one dependency chain: the slot pre-pass has to
 * finish before `<PREFIX>_NSLOTS` can be known, `NSLOTS` before the run-state
 * type, the region `W` sets before `vm_cost` can charge a call, the cost before
 * the capacities, the capacities before the frame sizes, and the frame sizes
 * before the fast tier. The PROGRAM is emitted in the middle of that chain,
 * into `job->vmsb` rather than into the artifact, because three of the facts
 * the text above it must carry — the class pool, the cursor local's presence
 * and the emitted-node count — are discovered by emitting and would otherwise
 * need a second, drift-prone analysis to predict.
 *
 * THE INVARIANT A CALLER MUST NOT BREAK: `vm_init` first, and nothing may emit
 * into `job->csb` before this returns. It also REFUSES — `PCREC_MAX_VM_NODES`
 * and the emitted-bytes cap are checked here, after the pre-pass and before
 * the artifact's first byte, so a refusal costs no output. */
static void vm_plan(Vm *v, Ast *root, VmPlan *pl)
{
    Ctx *cx = v->cx;
    Job *job = cx->job;

    /* Slot counting first: RX_NSLOTS has to be known before the rx_run_state type
     * is emitted, and it must agree EXACTLY with what the emitter goes on to
     * assign — so the counter mirrors the emitter's own rung decisions rather
     * than approximating them. */
    vm_count_slots(v, root, 1, false);
    /* [DD-14 wave B+C] AND ONE PASS PER EMITTED CALLEE REGION, IN ASCENDING
     * TARGET ORDER — design §4.4c's rule, and the order is what makes the
     * running counters and the emitter agree.
     *
     * §4.4c: "the layout accounts for EVERY EMITTED REGION — each lexical
     * occurrence as today, PLUS one for each emitted callee region — and `W`
     * is computed over the CALLEE REGION's own indices." Three separate facts
     * make a lexical-only count wrong, and the first is the one no reasoning
     * from the tree finds: `X{0}` EMITS NOTHING AND COUNTS NOTHING, and a
     * callee parked there is a REAL IDIOM (the classic pre-DEFINE spelling,
     * measured matching on 10.46 for plain, recursive, atomic and rung-bearing
     * callees), so the region the emitter must produce has slot instances that
     * NOTHING COUNTED. The failure is `vm_slot_mark(v, v->nmark++)` past
     * `RX_NSLOTS` — an out-of-bounds write in EMITTED code, K27's class, which
     * this function's own header names. S-SR19 is its detector and its cell
     * must carry a RUNG-BEARING or ATOMIC callee: a callee with only capture
     * slots allocates from a family `{0}` does not prune, so a plain cell goes
     * green on a broken layout.
     *
     * "DOUBLE-COUNTING" IS THE CORRECT COUNT. A called group's body is walked
     * twice — once at its lexical position, once as a region — because the
     * emitter emits it twice, as two programs with different exits (§3.5,
     * §6.3). The SNAPSHOTS taken around each region pass are what `W` is built
     * from: they are exactly the counter ranges that region consumed, which is
     * the only place the region's own indices exist. */
    VmSnap *snap_before = NULL, *snap_after = NULL;
    if (v->has_calls) {
        snap_before = pcrec_arena_alloc(&cx->arena,
                                  (size_t)v->nregion * sizeof *snap_before);
        snap_after  = pcrec_arena_alloc(&cx->arena,
                                  (size_t)v->nregion * sizeof *snap_after);
        for (int i = 0; i < v->nregion; i++) {
            /* [DD-14 wave G] A SPLICED TARGET HAS NO REGION, so it counts
             * nothing here — its body's instances were counted AT EACH SITE by
             * the main-body walk's `A_CALL` arm, which is where they are
             * emitted. Counting them here as well would size `RX_NSLOTS` for a
             * region the emitter never writes. The snapshots still bracket the
             * (empty) pass so `W`'s range arithmetic below reads zero-width
             * ranges rather than uninitialised ones. */
            snap_before[i] = vm_snap(v);
            if (v->rgn_emit[i])
                vm_count_slots(v, pcrec_callgraph_body(v->cg, i), 1, false);
            snap_after[i] = vm_snap(v);
        }
    }
    /* [ENG-ISL] THE ARTIFACT-WIDE ISLAND VERDICT, taken HERE: after every
     * `vm_count_slots` walk (the root's and each region's) and before both
     * `vm_cost` and the real emission, so the three readers of
     * `vm_isl_build` cannot disagree about it. See `Vm.isl_over_cap` for the
     * measured shape that made a per-subtree rule insufficient — fifteen
     * individually-reasonable islands whose SUM crossed the cap. */
    {
        const long long cap_guard =
            (long long)PCREC_MAX_VM_EMIT_CODE_BYTES * 9 / 10;
        v->isl_over_cap = (v->isl_est_sum > cap_guard
                          && v->isl_chain_sum
                             <= (long long)PCREC_MAX_VM_EMIT_CODE_BYTES);
    }

    /* [M4.5c fix] REFUSE BEFORE EMITTING. PCREC_MAX_VM_NODES alone let
     * `((a)|b){0,4000}c` through at 3.5 MB (D45's own case); this is the
     * compiler-side bound that stops it, and it is checked here — after the
     * pre-pass, before a single byte of the matcher is written — because the
     * whole point is not to do the work. See limits.h for the measurement
     * behind the number and for why the cap is on REPLICATION rather than on
     * total emitted size. */
    job->vm_unroll_helps = v->unroll_helps;
    if (v->maxcopies > PCREC_MAX_VM_REPEAT_COPIES)
        pcrec_size_stop_count(cx, SIZE_REF_COPIES, v->maxcopies,
                              cx->first_cap_pos == (size_t)-1 ? 0 : cx->first_cap_pos);
    /* [VLOOKBEHIND] `nlow_total` is the WHOLE `low` family: span lows, then
     * the lookbehind lows' sub-block (vm_slot_lblow). */
    const int nguard_total = v->nguard, nlow_total = v->nlow + v->nlblow;
    const int nlblow_total = v->nlblow;
    /* [ENG-BREP] possessive cut marks, and since [M6.4.2] atomic-group cut
     * marks too — one family, because they are the same operation with two
     * different licences (a proof, or the user writing the cut). */
    const int nmark_total = v->nmark;
    const int nctr_total  = v->nctr;    /* [ENG-BREP] counter loops, 1 slot each */
    /* K151: said now as well as from the emitted program below, so an attempt
     * refused mid-program still tells the driver the unroll ladder applies. */
    if (nctr_total > 0) job->vm_rungs |= vm_rung_bit[VM_RUNG_COUNTER];
    const int nrev_total  = v->nrev;    /* [ENG-BREP] revdet loops, 3 slots each */
    /* [M6.6.2] the lookaround's two families — at most two per assertion and
     * sometimes one, decided per shape by `vm_look_needs_mark`/`_pos`, which
     * `vm_count_slots` and `vm_look` both read so they cannot disagree. */
    const int nlookmark_total = v->nlookmark;
    const int nlookpos_total  = v->nlookpos;
    /* [DD-14 wave G] the splice save block, one |W| per EMITTED splice site. */
    const int nsplice_total   = v->nsplice;
    v->nguard_total = nguard_total;
    v->nlow_total   = nlow_total;
    v->nlblow_total = nlblow_total;
    v->nmark_total  = nmark_total;
    v->nrev_total   = nrev_total;
    v->nctr_total   = nctr_total;
    v->nlookmark_total = nlookmark_total;
    v->nlookpos_total  = nlookpos_total;
    v->nsplice_total   = nsplice_total;
    v->nguard = v->nlow = v->nmark = v->nrev = v->nctr = 0;
    v->nlblow = 0;
    v->nlookmark = v->nlookpos = 0;
    v->nsplice = 0;
    /* [M6.5.2] `2 * (ngroups + 1)`, not `2 * v->ncaps`: the capture-pair region
     * is sized by the SLOT LAYOUT, which under `--no-captures` can hold marked
     * groups the artifact reports none of. The two are equal on every
     * captures-on build and on every backref-free one, so no existing
     * artifact's `RX_NSLOTS` moves. The pending block sits on top — see
     * `vm_slot_pend` — so every base below it is unmoved as well. */
    const int nstate = 2 * (v->ngroups + 1) + nguard_total + nlow_total
                     + nmark_total + 3 * nrev_total + nctr_total
                     + v->npend_total + nlookmark_total + nlookpos_total
                     + nsplice_total;

    /* [DD-14 wave B+C] `W` PER REGION, THEN THE REGIONS' OWN COSTS — in that
     * order, because `vm_cost`'s call arm charges `2 * |W|` of trail and
     * cannot do so before `W` exists.
     *
     * The three families of member are collected in three different ways and
     * each way is forced by the layout: the CAPTURE slots by a walk (they are
     * indexed by GROUP NUMBER and are shared with the lexical occurrence), the
     * other seven families by the COUNTER RANGES this region's own
     * `vm_count_slots` pass consumed (they are per EMITTED COPY, so the ranges
     * are the only place the region's own indices exist), and the callees'
     * sets by the closure walk. */
    const long long node_floor = vm_node_floor(v);
    unsigned long long restores = 0;
    if (v->has_calls) {
        restores = vm_build_region_saves(v, root, snap_before, snap_after,
                                         node_floor > PCREC_MAX_VM_NODES || v->repl_over);
        vm_memo_region_costs(v);
    }

    /* §2.5's two capacities, D49's two budgets and the honest ceiling — one
     * policy block, `vm_plan_capacities`. Unpacked into the names the
     * emission below already uses: those readers are ~60 sites across the
     * rest of this function, and renaming them to `caps.x` would buy a reader
     * nothing (coding_guide §1.7 and §4's editing principle) while rewriting
     * text that sabotage rows sit on. */
    pl->caps = vm_plan_capacities(v, root);
    /* [ART-SIZE] ...AND PUBLISHED BEFORE ANY SIZE STOP: the size term's
     * capacity floor (`size_term_capacity_holds`, src/core/compile.c) holds
     * every smaller K to what the default K declares, and the default's attempt
     * may be the one that stops (K196). They are the two variables
     * `pcrec_emit_info` prints, so the ladder and `rx_info` cannot disagree.
     * The ceiling's price can walk the pattern many times, so before the stops
     * only an attempt the ladder can use pays, and for the first walk alone:
     * the floor an attempt that is stopped sets can be too low, never too high. */
    const bool ladder = v->unroll_helps || nctr_total > 0 || cx->opt->unroll_k > 0;
    job->vm_frame_capacity = pl->caps.bt_frames;
    if (ladder) vm_plan_ceiling(v, root, &pl->caps);
    /* THE PRE-PASS' OWN SIZE STOPS, first for the limit the slot counts are
     * proof against, before a byte of the program is written. */
    if (v->repl_over) pcrec_size_stop_count(cx, SIZE_REF_PRODUCT, v->repl_over, 0);
    if (node_floor > PCREC_MAX_VM_NODES) pcrec_size_stop_nodes(cx, node_floor);
    job->vm_nodes_fit = vm_prog_floor(v) <= PCREC_MAX_VM_NODES && nsplice_total < VM_SLOTS_MOST;
    /* `--size-cap=refuse` asks whether this attempt is past the NODE limit even
     * where a byte limit would stop it first (`size_ask_nodes`; r294 F3), and
     * where the unroll ladder would answer it. */
    if (cx->size_ask_nodes && nctr_total > 0 && vm_prog_floor(v) > PCREC_MAX_VM_NODES)
        pcrec_size_stop_nodes(cx, vm_prog_floor(v));
    pcrec_size_floor(cx, restores * VM_RESTORE_MIN_CODE, restores * VM_RESTORE_MIN_CODE);
    if (nsplice_total >= VM_SLOTS_MOST) {   /* a stopped count, and few enough sites for the node limit */
        pcrec_size_floor(cx, nsplice_total, nsplice_total);   /* a statement a slot */
        pcrec_size_stop_count(cx, SIZE_REF_SLOTS, nsplice_total, 0);
    }
    if (!ladder) vm_plan_ceiling(v, root, &pl->caps);
    vm_plan_ceiling_search(v, root, &pl->caps);
    const long long bt_frames = pl->caps.bt_frames;
    const long long trail_frames = pl->caps.trail_frames;
    /* Always present (docs/spec/match_api.md §3.1 promises it unconditionally,
     * and tests/codegen's K27 fixture calls it directly), with [UTF-VALID]'s
     * subject validator beside it (§3.1.2, the same promise); the A_BREF arm ORs
     * in whichever compare entries it actually emits. */
    v->enc_mask = PCREC_ENCE_NEXT_POS | PCREC_ENCE_VALID_UPTO;

    /* Emit the program into the scratch buffer FIRST: the class pool, the
     * cursor-local's presence and the emitted-node count are all discovered
     * by emitting, and all three have to appear in text that precedes the
     * program. Assembling in this order is what keeps them from being
     * predicted by a second, drift-prone analysis. */
    {
        int rootentry = vm_label(v);
        int acc = vm_label(v);
        /* [DD-14 wave B+C] THE REGIONS' LABELS ARE ALLOCATED BEFORE THE MAIN
         * BODY IS WALKED, because a call site in the main body needs the
         * region's entry label to `goto`, and a region may call another region
         * (or itself) — so no emission order makes the labels available late.
         * The regions themselves are emitted AFTER the accept label, which is
         * where §6.3 puts them: one shared copy per DISTINCT called group,
         * reached only by `goto`, never fallen into. */
        for (int i = 0; i < v->nregion; i++) {
            /* [DD-14 wave G] A SPLICED TARGET GETS NO LABELS. Two ids per
             * region would otherwise be burned on a region nothing jumps to,
             * and `--emit-ir`'s label-set check compares the listing's labels
             * against the artifact's. */
            if (!v->rgn_emit[i]) { v->rgn_lbl[i] = v->rgn_exit[i] = -1; continue; }
            v->rgn_lbl[i]  = vm_label(v);
            v->rgn_exit[i] = vm_label(v);
        }
        vm_emit(v, rootentry, root, acc);
        /* THROUGH vm_lbl, not a direct pcrec_sb_printf. This was the one place that
         * emitted a label by a second route, and it is exactly the drift
         * engine_m4.md S10 warns about: the label existed in the artifact and
         * not in the listing, so the listing described a program one label
         * short of the emitted one. Caught by
         * tests/codegen/run_ir_listing.sh's label-set check on its first run,
         * which is the argument for having written that check at all — the
         * "one call, one truth" property is structural only while there is
         * genuinely one call. */
        vm_lbl(v, acc, "the pattern is complete");
        vm_ev(v, VE_ACCEPT, 0, 0, NULL);
        pcrec_vm_b_accept(v->sb);
        /* rootentry is label 0 by construction; the prologue jumps to it */

        /* [DD-14 wave B+C] THE SHARED CALLEE REGIONS (§6.3). Emitted in the
         * SAME ascending target order the slot pre-pass counted them in, which
         * is what keeps the running slot counters and `vm_count_slots`'
         * totals agreeing site for site. */
        for (int i = 0; i < v->nregion; i++)
            if (v->rgn_emit[i]) vm_region(v, i);
        /* THE COUNT'S CONTROL: emission numbered every slot one by one, and
         * each family must have come out at the size the count pass gave it
         * (an over-count is a slot nothing writes, an under-count a write into
         * the next family; review r4 F15). */
        const struct { const char *name; long long counted, emitted; } fam[] = {
            { "guard",             nguard_total,             v->nguard },
            { "low-water",         nlow_total - nlblow_total, v->nlow },
            { "lookbehind low",    nlblow_total,             v->nlblow },
            { "cut mark",          nmark_total,              v->nmark },
            { "reverse walk",      nrev_total,               v->nrev },
            { "counter",           nctr_total,               v->nctr },
            { "lookaround mark",   nlookmark_total,          v->nlookmark },
            { "lookaround cursor", nlookpos_total,           v->nlookpos },
            { "splice save",       nsplice_total,            v->nsplice },
            { "splice site",       v->nspliced,              v->nsplicesite },
        };
        for (size_t i = 0; i < sizeof fam / sizeof *fam; i++)
            if (fam[i].counted != fam[i].emitted)
                pcrec_ctx_fail(v->cx, 0, "internal error: the %s slots were "
                               "counted as %lld and %lld were emitted",
                               fam[i].name, fam[i].counted, fam[i].emitted);
        if (node_floor > v->nodes)
            pcrec_ctx_fail(v->cx, 0, "internal error: the slot counts promised "
                           "%lld nodes and %lld were emitted", node_floor, v->nodes);
#ifdef PCREC_SIZE_FLOOR_CHECK
        if (vm_prog_floor(v) > v->nodes)
            pcrec_ctx_fail(v->cx, 0, "internal error: the count pass promised "
                           "%lld nodes and %lld were emitted", vm_prog_floor(v), v->nodes);
#endif
    }

    /* [DD-14.FB] The caller-buffer sizing surface, computed HERE — after the
     * two capacities and after `has_linked_calls`, which are the only three
     * inputs — and handed to the prologue, which is where the header is
     * written. The same struct reaches `rx_info` at the bottom of this
     * function, so the macros and the reflection fields cannot disagree: they
     * are one value read twice, never two computations of one fact. */
    VmField frame_fields[8], trail_fields[4];
    int nframe_fields = vm_frame_fields(v->has_linked_calls, v->tracing, frame_fields);
    int ntrail_fields = vm_trail_fields(trail_fields);
    BufSurface bufs;
    bufs.resume_frames = bt_frames;
    bufs.trail_frames  = trail_frames;
    {
        int fa = 1, ta = 1;
        bufs.resume_frame_size = vm_layout(frame_fields, nframe_fields, &fa);
        bufs.trail_frame_size  = vm_layout(trail_fields, ntrail_fields, &ta);
        bufs.align = fa > ta ? fa : ta;
    }

    /* [OPT-1] THE FAST TIER'S CAPACITIES, derived HERE because this is where
     * the three inputs meet: the stamped default pair, the two frame SIZES
     * just computed, and `nstate` (the slot array, which sits on the same
     * frame). docs/design/two_tier_entry.md §3.
     *
     * ONE DERIVATION, TWO READERS -- the stamps below and the emitted entries
     * further down read these two variables, never a second computation of
     * them. That is the [DD-13] lesson (`unanch_start`) applied here: a
     * capacity the artifact BINDS and a capacity it STAMPS that are computed
     * twice are two facts that can disagree, and the disagreement is invisible
     * because both halves look right on their own.
     *
     * `tiered` is false in the three cases §3.1 enumerates, and in each the
     * artifact emits the single-tier shape that shipped before [OPT-1] with
     * `FAST == RESUME/TRAIL`. That is not a special case beside the general
     * one: when the two tiers have the same capacity there IS one tier, and
     * emitting two identical ones would be the parallel mechanism Frank's
     * standing direction rules out. */
    long long fast_frames = bt_frames, fast_trail = trail_frames;
    bool tiered = false;
    if (!pcrec_opt_has(cx->opt, PCREC_NO_TIERED_ENTRY)) {
        const long long slots = (long long)(nstate < 1 ? 1 : nstate)
                              * (long long)sizeof(ptrdiff_t);
        const long long avail = (long long)VM_FAST_TIER_BYTES - slots;
        const long long total = bt_frames * bufs.resume_frame_size
                              + trail_frames * bufs.trail_frame_size;
        /* `total <= avail` is §3.1 case 1 -- the stamped default ALREADY fits
         * under a page, which is the common case and the one [OPT-1] STEP 1
         * measured paying nothing. `avail <= 0` is case 2: the slot array
         * alone is over the budget, so no arrangement of the arrays helps. */
        if (avail > 0 && total > avail) {
            /* Scaled in the SAME RATIO as the default pair. That ratio is
             * `vm_cost`'s derivation from the pattern, not an arbitrary pick
             * (2.000 frames and 8.982 trail entries per level on the
             * `^(a(?1)?b)$` specimen -- frame_buffer_design.md §4), so scaling
             * the two independently would make the fast tier give up on the
             * wrong axis first. Integer division rounds DOWN, so the product
             * is <= `avail` by construction rather than by a check. */
            const long long ff = bt_frames * avail / total;
            const long long ft = trail_frames * avail / total;
            if (ff >= VM_FAST_TIER_MIN && ft >= VM_FAST_TIER_MIN) {
                fast_frames = ff;
                fast_trail  = ft;
                tiered = true;
            }
        }
    }
    /* The FRAMES give-up as the two ANCHORED entries see it -- the private
     * sentinel, one layer below the public code `<prefix>_search` compares
     * against (§4.4). Built once here rather than at each of the two call
     * sites for the reason `fwd_own`'s header gives (src/gen/emit_comb.c). */
    /* K38 (2026-08-26): a 64-byte buffer truncated this sentinel NAME for a
     * max-length prefix (gcc -Wformat-truncation caught it in the identity
     * scripts' -O2 reference builds). Fixed same-day with a one-off
     * `PCREC_MAX_PREFIX_LEN + 32`; that hand-picked size is what the later
     * K38 sweep replaced everywhere, including here, with the shared
     * PCREC_MAX_EMIT_NAME_LEN -- a second hand-picked constant for the same
     * problem is exactly the mistake this fix exists to stop repeating. */
    const char *frames_sentinel = vm_rolef(v, "%s_R_FRAMES", v->up);
    /* The ceiling parameter's spelling, written once: the declaration, the
     * definition and the three call sites all read these two strings rather
     * than re-deriving the name, so a rename cannot leave one of them behind. */
    const char *mrl_param = vm_rolef(v, ", const size_t %s_window_end", v->p);
    /* [M6.2 wave D] `\G`'s parameter, written once for the same reason and
     * appended AFTER the ceiling's so the two are order-independent at every
     * site: each is emitted or omitted on its own flag, and a program with
     * both gets `(ctx, w, ceil, startpos)`. */
    const char *gst_param = vm_rolef(v, ", const size_t %s_search_from", v->p);

    /* [VAR] THE VALUE-VALIDITY ENTRY'S BIT IS SET HERE, not where the check
     * is emitted, and the reason is this comment's own next sentence: the
     * mask is copied BEFORE the prologue. `vm_var` can OR its compare's bit
     * during the body walk because the walk runs above this line;
     * `vm_emit_vars_resolve` runs BELOW it, so a bit set there would never
     * reach the prologue and the artifact would CALL a residual it had not
     * declared. Measured exactly that way — the first utf8 build failed at
     * `implicit declaration of rx_var_valid`.
     *
     * The need is fully known here: this artifact has variables iff
     * `cx->n_var_exps > 0`, and this BACKEND answers the validity question
     * iff its table carries the row. No encoding test (DD-12 (7)). */
    if (cx->n_var_exps > 0 &&
        pcrec_enc_has_entry(pcrec_enc_by_id(cx->opt->encoding),
                            PCREC_ENCE_VAR_VALID))
        v->enc_mask |= PCREC_ENCE_VAR_VALID;

    /* [START-LANDING] the hybrid's inlined prefilter body may take RECOVER
     * `landing`, whose guard calls the encoding's DECODE entry
     * (`pcrec_dfa_landing_guard`); the inline definitions below precede it. */
    if (pcrec_dfa_landing_guard(cx))
        v->enc_mask |= PCREC_ENCE_DECODE;

    /* BEFORE the prologue, which is where the declarations are written, and
     * AFTER the walk, which is where the need was discovered. */
    job->enc_mask = v->enc_mask;

    /* PUBLISHED. The locals above keep the spellings the emission already
     * uses; `pl` is how they cross the phase boundary, so every phase below
     * reads one value rather than deriving a second one. */
    pl->nstate          = nstate;
    pl->bufs            = bufs;
    pl->nframe_fields   = nframe_fields;
    pl->ntrail_fields   = ntrail_fields;
    memcpy(pl->frame_fields, frame_fields, sizeof pl->frame_fields);
    memcpy(pl->trail_fields, trail_fields, sizeof pl->trail_fields);
    pl->fast_frames     = fast_frames;
    pl->fast_trail      = fast_trail;
    pl->tiered          = tiered;
    pl->frames_sentinel = frames_sentinel;
    pl->mrl_param       = mrl_param;
    pl->gst_param       = gst_param;
}

/* Chooses which of the four entry-chain rungs this artifact takes and fills
 * `en` with the rung and the two attribute strings that spell it; also sets
 * `v->has_push`, the one bool three later readers share.
 *
 * READS what the emitted program turned out to be — `v->emitted_push`,
 * `v->emitted_set`, `v->has_linked_calls` and `job->vmsb`'s own byte count —
 * plus `pl->tiered` and `cx->opt->vm_entry_shape`. Emits nothing.
 *
 * THE INVARIANT A CALLER MUST NOT BREAK: it runs after `vm_plan` (the program
 * must already be in the scratch buffer) and before the first stamp, because
 * `<PREFIX>_VM_FRAMELESS` and `<PREFIX>_VM_ENTRY_SHAPE` report what it
 * decided and the fail label and the entries spell it. */
static void vm_plan_entry(Vm *v, const VmPlan *pl, VmEntry *en)
{
    Ctx *cx = v->cx;
    Job *job = cx->job;

    /* [EMIT-VERB] `pcrec_sb_len_uncut`, never `len`: a size DECISION, and the
     * comment axis must not reach it. [MEMFN] RQ-3: read through the decision
     * view, which also subtracts the CPU-guarded bytes, so the SIMD switch
     * cannot reach it either (D155 addendum 2). */
    en->program_bytes = pcrec_vm_stmt_program_bytes(v->sb);

    /* [CC-CLANG fix, 2026-09-01] DOES THIS ARTIFACT EVER PUSH A RESUME FRAME
     * — the ONE bool three later readers share: the `<PREFIX>_VM_FRAMELESS`
     * stamp, the entry-rung ladder below, and the fail label's pop-and-resume
     * dispatch far downstream.
     *
     * It is read off `v->emitted_push`, which `vm_push_at` (the ONE primitive
     * that writes a push, in EITHER tracing spelling) sets in the same call
     * that writes the bytes, so the gate cannot drift from the program text.
     * The first form of this fix was a strstr over the emitted buffer for
     * `<UP>_PUSH(&&`, and the battery refuted it the same day: the TRACED
     * spelling is `<UP>_PUSH(id, &&…)`, so every traced backtracking artifact
     * lost its dispatch and nomatched — a needle is a second spelling of the
     * emission, and the flag-in-the-primitive is the one-derivation form.
     * `v->has_linked_calls` is the second term because `RX_CALL` increments
     * `run->resume_depth` at run time and its own emission is gated on that
     * same flag. `v->npush` is deliberately NOT consulted: it is the
     * resume-point cap's ESTIMATE, and the counter rung's unbounded arm once
     * drove it negative, which omitted the dispatch from a program with ten
     * live pushes (S217 is the row).
     *
     * BOTH TERMS ARE FINAL HERE, which is what licenses one derivation for
     * three readers ([OPT-VMFL] STEP 0 §4.2): the program was emitted into
     * the scratch buffer by `vm_plan`, which is the only place `vm_push_at`
     * runs, and `has_linked_calls` is set from `rgn_emit[]` before that. */
    v->has_push = v->emitted_push || v->has_linked_calls;
    /* [K64] ...and a FOURTH reader outside this file: the pre-check admission
     * asks whether the one attempt can backtrack, in the prologue, which runs
     * after this and before the stamps. Published, not re-derived. */
    job->vm_frameless = !v->has_push;

    /* [CC-DIFF] STEP 2 — THE ENTRY SHAPE AS AN ORDINAL RUNG, AND EVERY TERM
     * OF IT READ OFF SOMETHING ALREADY DERIVED.
     *
     * WHAT THE LADDER IS FOR ([CC-DIFF] STEP 0, docs/dev/ccdiff_step0.md
     * §3-6). gcc 15 at -O2 stops inlining at the first call boundary below
     * `<prefix>_search`: the entry materialises a 152-byte frame for
     * `<prefix>_run_state` plus `<prefix>_run_buffers`, stores the four
     * binding fields, pays a `-fstack-protector-strong` canary (the arrays in
     * the frame are what trip it; Ubuntu's gcc has the flag on by default)
     * and CALLs `<prefix>_search_run` out of line — once per search attempt,
     * for storage a FRAMELESS artifact provably never touches. clang inlines
     * the same chain on its own and then proves the whole run state dead and
     * deletes it, which is the single transformation behind the bench
     * ledger's forced-VM signal (a median of 0.599 over 43 throughput cells).
     * So an attribute here constrains only the compiler that was not already
     * doing this; it pins neither toolchain to a shape.
     *
     * STEP 1(a) SHIPPED THE TOP RUNG AS A BOOLEAN AND THAT CONFLATED TWO
     * EFFECTS. Its attribute deletes the entry's frame, canary and
     * out-of-line call — a measured 0.611 on `dig-upto-16` — and, because SIX
     * entries each honour it, replicates the matcher body six times. isl1's
     * ladder priced that replication (§12.2): x2.58 .text at w-8 rising to
     * x6.51 at w-256, for a run-time benefit that stays flat at 16-23%. The
     * rungs separate them:
     *
     *   PLAIN   (1)  no attribute — the pre-[CC-DIFF] shape. ONE body, six
     *                entries, each paying its frame, canary and call.
     *   SHARED  (2)  matcher `noinline` (ONE body, called), helpers inlined,
     *                un-suffixed entries FORWARDED — no frame, no canary.
     *   FORWARD (3)  the same forwards, matcher inlined: THREE bodies.
     *   INLINE  (4)  STEP 1(a) as shipped: SIX bodies.
     *
     * LEGALITY, and a rung not taken is a SELECTION OUTCOME, never a refusal.
     * Rungs 2-4 need `has_push` false: gcc REFUSES `always_inline` on a
     * function containing a computed goto — a hard error, not a warning — and
     * this file's own invariant (see the header comment) is that the `goto *`
     * count is `(has_push ? 1 : 0) + shared-callee-bodies`, both terms of
     * `has_push`, so `has_push` false means there is no computed goto
     * anywhere in the artifact and the attribute is legal on every helper
     * including the matcher. The MEASUREMENT agrees independently: on the
     * three FRAMED cells STEP 0 timed, the attribute bought 0.990, 0.954 and
     * — on `stack-frame` — **1.032**, a mild regression in 11 of 15 rounds,
     * because there the storage is genuinely live, so inlining deletes
     * nothing and only inflates the entry (`rx_search` 40 -> 97
     * instructions). A FRAMED artifact therefore takes no attribute at all
     * and is byte-identical to what it was before this change, the `_VM_ABI`
     * bump aside. Rungs 2 and 3 need MORE: they forward through a NULL
     * descriptor, so the artifact must never WRITE the working storage, which
     * is `has_push` AND `emitted_set` (the trail is storage too — see that
     * field).
     *
     * WHY `tiered` DECLINES THE FORWARD. A tiered artifact's un-suffixed
     * entry is not a binder but a fast-tier run plus a FRAMES escalation
     * ([OPT-1]); forwarding would delete a mechanism rather than re-spell it.
     * A storage-untouched artifact can never reach a FRAMES give-up in the
     * first place — `RX_PUSH` and `RX_TRAIL` are its only two sites — so the
     * two conditions are expected never to co-occur, and this term is the
     * belt to that argument's braces rather than a case.
     *
     * ONE DERIVATION, on [OPT-VMFL] §4.2's discipline: every term here reads
     * the SAME `v->has_push` the frameless stamp and the fail label's
     * dispatch omission read, and the size comparison reads `job->vmsb`'s own
     * length — the buffer the program was just emitted into — rather than a
     * second walk of the AST. It is deliberately NOT recomputed from
     * `v->npush` (an estimate that has gone negative), from a strstr for
     * `goto *` in the emitted buffer (refuted the same day it was written —
     * the traced push is a second spelling), or from the stamp's own text. */
    const bool touches_storage = v->has_push || v->emitted_set;
    /* Which rungs this artifact can legally take, decided before any of them
     * is wanted, so the request and the legality never argue. */
    const bool may_attr = !v->has_push;                   /* rungs 2, 3, 4 */
    const bool may_fwd  = !touches_storage && !pl->tiered;  /* rungs 2, 3   */
    int shape = cx->opt->vm_entry_shape;
    if (shape == PCREC_VM_ENTRY_AUTO) {
        /* AUTO PICKS BETWEEN FORWARD AND SHARED, AND NEVER INLINE, WHICH IS A
         * CHANGE FROM WHAT STEP 1(a) SHIPPED AND IS MEASURED RATHER THAN
         * PREFERRED. Rung FORWARD has INLINE's object-code properties exactly
         * — no entry frame, no canary anywhere in the artifact, no
         * out-of-line chain symbol — at 0.50x-0.61x of its `.text` and gcc
         * time at every width from 646 to 305,686 program bytes, 20 artifacts,
         * no exception (docs/dev/lanes/ccd2_report.md §3). INLINE's six copies
         * come from six entries each honouring the attribute; the mechanism
         * needs three, because there are three distinct call shapes. INLINE
         * remains reachable, as the ladder's max-speed rung, by asking.
         *
         * WHERE THE FORWARD RUNGS ARE ILLEGAL there is no ladder to walk and
         * the artifact takes what it took before this change: INLINE below
         * the term (STEP 1(a)'s shape) and PLAIN above it (the pre-[CC-DIFF]
         * shape). Neither step is novel code. */
        /* [OPT-DIAL] THE DIAL MOVES THE TERM, NEVER THE RUNG. `--tune=+1`
         * raises it to 8,192 — the measured band just above today's 4,096,
         * where a forwarded entry costs 0.061-0.067 bytes per ns/call saved,
         * five times better than the next cell up. The em-dash sentinel (0)
         * falls back to this file's own built-in, which stays this limit's
         * one home. The dial names the TERM and never a rung because rung
         * `shared` has no measured run time and the allowlist forbids
         * naming it (design §3.4); an explicit `--vm-entry-shape=N` still
         * overrides the decision outright, since it never reaches AUTO. */
        long long term = pcrec_tune_vm_inline_chain_max(cx->opt->tune);
        if (!term) term = VM_INLINE_CHAIN_MAX_BYTES;
        /* [EMIT-VERB] `pcrec_sb_len_uncut`, never `len`: this comparison is a size
         * DECISION, and the comment axis must not reach it ([MEMFN] RQ-3: nor
         * the SIMD switch; `program_bytes` is `pcrec_sb_len_decide`). */
        if ((long long)en->program_bytes <= term)
            shape = may_fwd ? PCREC_VM_ENTRY_FORWARD : PCREC_VM_ENTRY_INLINE;
        else
            shape = may_fwd ? PCREC_VM_ENTRY_SHARED : PCREC_VM_ENTRY_PLAIN;
    }
    if (!may_attr) shape = PCREC_VM_ENTRY_PLAIN;
    else if (!may_fwd && shape == PCREC_VM_ENTRY_SHARED)
        /* A forward rung was asked for and cannot be spelled. The fallback is
         * by INTENT, not by ordinal distance: SHARED and PLAIN are the two
         * ONE-BODY rungs and FORWARD and INLINE the two body-per-entry ones,
         * so a caller who asked for one body gets the other one-body rung and
         * a caller who asked for copies gets the other copying rung. Falling
         * SHARED up to INLINE would answer "min size" with six copies. */
        shape = PCREC_VM_ENTRY_PLAIN;
    else if (!may_fwd && shape == PCREC_VM_ENTRY_FORWARD)
        shape = PCREC_VM_ENTRY_INLINE;
    /* The thin helpers (bind / init / reset / report_captures / the three
     * `_run`s): inlined on every rung but PLAIN. They are a handful of
     * statements each, so their copies are not what the size term prices. */
    en->ai = pcrec_attr_text(shape == PCREC_VM_ENTRY_PLAIN
                               ? PCREC_ATTR_NONE : PCREC_ATTR_INLINE);
    /* The MATCHER BODY, which is the whole of what the size term prices.
     * `noinline` on the SHARED rung is load-bearing, not a hint: without it
     * gcc is free to inline a small body into the three `_in` entries and the
     * rung would silently become FORWARD. */
    en->ai_body = pcrec_attr_text(shape >= PCREC_VM_ENTRY_FORWARD
                                    ? PCREC_ATTR_INLINE
                                    : (shape == PCREC_VM_ENTRY_SHARED
                                         ? PCREC_ATTR_NOINLINE : PCREC_ATTR_NONE));
    en->fwd_entries = (shape == PCREC_VM_ENTRY_SHARED
                        || shape == PCREC_VM_ENTRY_FORWARD);
    en->shape = shape;
}

/* ---- [OPT-HYB-RESEED] THE HYBRID RETRY'S RE-SEED DECISION ---------------
 *
 * docs/design/dfa_engine/hyb_reseed.md is the note; docs/spec/tuning.md §2.35 the
 * contract. After a failed attempt the hybrid's loop either STEPS to the
 * next character or asks the prefilter again (RE-SEEDS). A failed attempt
 * can only follow a prefilter answer when the prefilter's language is larger
 * than the pattern's — the three erasures `Vm.mrl_win` already excludes — so
 * that is where the choice matters, and which arm is cheaper depends on how
 * far away the next prefilter answer is: re-seeding costs one prefilter call
 * (~25 ns on the Mac, about constant), stepping costs one failed VM attempt
 * per character (1.6 ns frameless to 8.6 ns framed, measured).
 *
 * The choice is the RETRY rows of the one start table `cand_rows[]`
 * (src/gen/emit_dfa.c, since [START-TABLE] C5; before it this file's
 * `pcrec_reseed_rows[]`, whose predicates were a closed tag set read by an
 * exhaustive switch): `exact`, `clamped`, `anchored`, `adaptive-dense`,
 * `adaptive`, `fixed`, in first-match order, each row's action and starting
 * state in its `u.reseed` (core/internal.h `CandReseed`). The table carries
 * each row's reason; `vm_plan_reseed` asks it. */

/* The measured calibration, one row per program class (hyb_reseed.md §3),
 * indexed by `has_push`. `gap` and `first` (frameless) are measured
 * crossovers; the rest are chosen settings §3 names as such:
 *
 *   gap    the crossover, in subject bytes, below which a re-seed's jump
 *          counts as SHORT (stepping that far is cheaper than re-seeding);
 *   block  the first step block's length, in failed attempts, entered on a
 *          short gap once the block is ARMED (an earlier short gap arms
 *          it). Each short PROBE after a block doubles the next one, so a
 *          long dense run pays a vanishing share of re-seeds, and a long
 *          gap disarms it;
 *   cap    the longest block, which bounds what one wrong block (the
 *          subject turned sparse inside it) can waste. A power-of-two
 *          multiple of `block`, so the doubling lands on it exactly;
 *   first  the step budget a call spends before its first re-seed. A
 *          find-all over a match-dense subject makes many short calls,
 *          each re-learning its density, so a frameless call (a step costs
 *          almost nothing) steps a whole block first, while a framed call
 *          (a step costs a third of a re-seed) re-seeds almost at once.
 *
 * The emitted retry spells all four as literals, and tests/codegen's
 * [OPT-HYB-RESEED] calibration check reads them back per class. The
 * `clskit.c` `PLACE` precedent: a `--tune` cell would move these, and none
 * does today (D103: a cell needs a measured two-axis rate). */
typedef struct { unsigned gap, block, cap, first; } VmReseedCal;
static const VmReseedCal vm_reseed_cal[2] = {
    { 16, 64, 1024, 64 },  /* frameless: a failed attempt is a few compares */
    {  4, 16,   64,  2 },  /* framed: a slot write, a trail entry, a push, a pop */
};

/* [START-TABLE] C5 THE START TABLE's VM-ROUTE QUESTIONS. This file asks
 * three slots of `cand_rows[]` (src/gen/emit_dfa.c) on the VM route — RETRY
 * (`vm_plan_reseed`), WIDTH (`vm_width_row`) and BOUND (`vm_bound_row`) —
 * over the `Vm` facts their rows read. */

/* The `CandVmFacts` of `v`: the fields H1, R1, R2 and R4 read. */
static CandVmFacts vm_cand_facts(const Vm *v)
{
    return (CandVmFacts){ .root_minw = v->root_minw, .mrl_win = v->mrl_win,
                          .nclamp = v->nclamp, .has_push = v->has_push,
                          .reseed_gap = vm_reseed_cal[v->has_push].gap };
}

/* The trace build's hit counter at a VM reader (emit_dfa.c's `cand_hit`); in
 * the default build `(void)0`, evaluating nothing. */
#ifdef PCREC_CAND_TRACE
#define VM_CAND_HIT(v, slot, row, site)                                       \
    do {                                                                      \
        CandVmFacts hit_vm_ = vm_cand_facts(v);                               \
        pcrec_cand_hit_vm((v)->cx, (slot), &hit_vm_, (row), "" site);         \
    } while (0)
#else
#define VM_CAND_HIT(v, slot, row, site) ((void)sizeof("" site))
#endif

/* WIDTH's row for this program (H1 `ceiling` where the root minimum width is
 * at the analysis ceiling, else H2): the one selection the search entry's
 * root-minw test, the `<PREFIX>_VM_ROOT_MINW` stamp and the `--emit-ir`
 * listing's `root-minw` row read. No trace record (the test's site prints
 * it). */
static const CandRow *vm_width_row(const Vm *v)
{
    CandVmFacts f = vm_cand_facts(v);
    return pcrec_cand_select_vm(v->cx, CAND_SLOT_WIDTH, &f);
}

/* Is WIDTH's row the general [FIND-MINW] check (`min-width`), not the
 * ceiling's stamped spelling? The one condition the entry's check and the
 * attempt loop's `attempt_max` both read. */
static bool vm_general_min_width(const CandRow *width)
{
    return pcrec_cand_width(width)->check && !pcrec_cand_width(width)->ceiling;
}

/* BOUND's row on the VM route (B3 `anchored`, B4 `gstart` under the
 * `start_anchor` fact, else B5 `all`): the one selection the attempt loop's
 * `attempt_max` and the `<PREFIX>_VM_START` stamp read. No trace record (the
 * loop's site prints it). */
static const CandRow *vm_bound_row(const Vm *v)
{
    CandVmFacts f = vm_cand_facts(v);
    return pcrec_cand_select_vm(v->cx, CAND_SLOT_BOUND, &f);
}

/* The decision `vm_plan_reseed` hands the stamp and the search body. */
typedef struct {
    const CandRow *row;                 /* NULL: no prefilter, nothing to decide */
    VmReseedCal cal;                    /* the class calibration the text spells */
    unsigned steps0, block0;            /* the row's starting state, resolved */
} VmReseed;

/* Chooses the hybrid retry's re-seed row (RETRY's, on the VM route) and its
 * calibration into `rs`.
 *
 * READS `job->fit.prefilter` (the flag `prefn` is built from), `v->mrl_win`,
 * `v->nclamp`, `v->has_push` and the deny mask; the dense row asks the
 * candidate scan's rate. Emits nothing.
 *
 * THE INVARIANT A CALLER MUST NOT BREAK: it runs after `vm_plan_entry`
 * (`has_push` is final there) and before the first stamp, because
 * `<PREFIX>_VM_RESEED` reports it and the search body spells it. */
static void vm_plan_reseed(Vm *v, VmReseed *rs)
{
    memset(rs, 0, sizeof *rs);
    if (!v->cx->job->fit.prefilter) return;
    rs->cal = vm_reseed_cal[v->has_push];
    CandVmFacts f = vm_cand_facts(v);
    rs->row = pcrec_cand_select_vm(v->cx, CAND_SLOT_RETRY, &f);
    const CandReseed *u = pcrec_cand_reseed(rs->row);
    PCREC_CAND_TRACE_REC("RETRY", "vm", pcrec_cand_tok(rs->row), "reseed");
    VM_CAND_HIT(v, CAND_SLOT_RETRY, rs->row, "reseed");
    rs->steps0 = u->start == CAND_RS_S_CAP ? rs->cal.cap
               : u->start == CAND_RS_S_FIRST ? rs->cal.first : 0;
    rs->block0 = u->armed ? rs->cal.block : 0;
}

/* Writes the artifact's STAMPS: the `#define <PREFIX>_…` block a consumer, a
 * tests/codegen structural check or a build-time `#ifdef` reads the
 * compiler's own decisions off. Engine and why; the prefilter and which
 * language it answers for; the call linkage; the size term's selection
 * facts; the root minimum width; the frameless, island and fold-form facts;
 * the entry-shape rung with the program byte count it was chosen on; the
 * rung/strategy/prune masks; the ceiling; the slot legend; and the two
 * capacity pairs the caller and the fast tier are sized from.
 *
 * IT DECIDES NOTHING. Every number here was settled by `vm_plan` or
 * `vm_plan_entry` and is read off `pl`, `en` or `v` — which is the property
 * that keeps a stamp from disagreeing with the code it describes (D46's
 * observability half, and the "ONE DERIVATION" rule the individual stamp
 * comments below keep restating). A stamp that recomputed its own value
 * would be a second source, and this file has had to go back and fix that
 * twice.
 *
 * THE INVARIANT A CALLER MUST NOT BREAK: it runs after `pcrec_emit_prologue`
 * — which writes the declarations — and before any storage type, macro or
 * entry, because those are declared FROM the sizing macros written here. */
static void vm_emit_stamps(Vm *v, const VmPlan *pl, const VmEntry *en,
                           const VmReseed *rs)
{
    Ctx *cx = v->cx;
    Job *job = cx->job;
    StrBuf *c = &job->csb;

    const long long bt_frames   = pl->caps.bt_frames;
    const long long budget      = pl->caps.budget;
    const long long work_budget = pl->caps.work_budget;
    const bool      has_budget  = pl->caps.has_budget;


    /* §5.5's stamp. RETAINED alongside rx_info (D43.1 makes rx_info the
     * CANONICAL machine-readable record) because the two serve different
     * consumers and are therefore not redundant: rx_info is a .rodata symbol,
     * readable only by LINKING against the artifact or reading the compiled
     * binary, while these are preprocessor-visible at COMPILE time, which is
     * what a tests/codegen structural check or a build-time `#ifdef` needs.
     *
     * [DD-13], 2026-08-25 (D81): this stamp is UNCONDITIONAL — the DFA path
     * emits it too, through the same `pcrec_emit_engine_stamp` — and the
     * byte-identity gate learned to live with it the D76 way: a scaffolding
     * change is an abi event with a re-pin (abi 3 -> 4), not a filter. The
     * deviation an earlier version of this comment reported ("VM artifacts
     * ONLY") is CLOSED, not deviated; read emit_dfa.c's `emit_dfa_stamps` and
     * match_api.md §6.3's (a)/(b) split before adding a stamp here. */
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_printf(c, "/* Engine: vm (forced by: %s) */\n",
              job->fit.why ? job->fit.why : "--engine=vm");
    if (has_budget)
        pcrec_sb_printf(c, "/* Step steps_left: %lld backtrack resumptions; backtrack "
                     "frames: %lld */\n", budget, bt_frames);
    else
        pcrec_sb_printf(c, "/* Step steps_left: none (--fno-step-steps_left); backtrack "
                     "frames: %lld */\n", bt_frames);
    pcrec_sb_cmt_close(c);
    pcrec_emit_engine_stamp(c, v->up, "vm", pcrec_engine_sel_name(cx));
    const size_t why_at = pcrec_sb_stamp_open(c, v->up, "ENGINE_WHY", 0);
    pcrec_emit_c_string_literal(c, job->fit.why ? job->fit.why : "--engine=vm",
                                strlen(job->fit.why ? job->fit.why : "--engine=vm"));
    pcrec_sb_stamp_close(c, v->up, "ENGINE_WHY", why_at);
    /* [M4.6f] THE PREFILTER STAMP: D46's observability half for
     * select_engine.c's fit.prefilter, in the SAME PLACEMENT as
     * RX_ENGINE/RX_ENGINE_WHY immediately above and for the same reason -- a
     * per-prefix, preprocessor-visible macro. Its VALUE SET is the VM's
     * ("hybrid"/"none"); the DFA scan's own candidate-start decision is a
     * different vocabulary and stamps as `_DFA_SCAN`/`_DFA_PREFILTER`
     * (emit_dfa.c `emit_dfa_stamps`, [DD-13]/D81) — the earlier claim here
     * that a DFA artifact "has no separate prefilter decision" was the
     * premise [DD-13] retired.
     *
     * [DD-13c] DISCHARGED THE FORWARD REFERENCE THIS COMMENT USED TO CARRY
     * ("a VM HYBRID's inlined DFA scan is [DD-13c]'s to stamp", r37 A6): it
     * stamps it, on the line below. The two macros are TWO DIFFERENT
     * SELECTIONS and both are now readable on a hybrid — this one says
     * whether the VM runs a capture-erased DFA ahead of its program at all
     * (select_engine.c's `fit.prefilter`), `_DFA_PREFILTER` says what
     * candidate-start filter that scan itself carries.
     *
     * ARTIFACT-LEVEL, not per-quantifier -- select_engine.c decides
     * fit.prefilter ONCE per pattern, so this is a SCALAR string like
     * RX_ENGINE and RX_VM_PRUNE_CEILING rather than a bitmask like
     * RX_VM_RUNGS/RX_VM_STRATS/RX_VM_PRUNES: those are masks because the
     * rung/strategy/clamp is selected per A_REP and a scalar would lie on a
     * mixed artifact ([M4.5e]'s own corrected design note); there is no
     * per-quantifier axis here to mix.
     *
     * job->fit.prefilter is FINAL by the time this runs (this file's own
     * comment at the MRL ceiling site: "fit.prefilter is select_engine's
     * verdict and is final by now"), and it is the SAME value `prefn`
     * below is built from -- one flag, read twice, never a second
     * computation of it. It also carries D47.3's do-or-die: a request this
     * artifact could not honour would have REFUSED in select_engine.c before
     * emission ever started, so a build that reaches this line already
     * reflects whatever `-fprefilter`/`-fno-prefilter` asked for (or the
     * derived default when neither was passed). */
    pcrec_sb_stamp_str(c, v->up, "VM_PREFILTER",
                 job->fit.prefilter ? "hybrid" : "none");
    /* [ENG-TDFA] U4d WHO FINISHES A SEARCH, on every VM artifact: "dfa" where
     * the scan's own span is the answer and the groups are written from it (a
     * split; this program then answers the match-here entries alone), "vm"
     * where the program runs behind every hit (match_api.md section 6.3.3). */
    pcrec_sb_stamp_str(c, v->up, "VM_SEARCH", pcrec_fit_split(&job->fit) ? "dfa" : "vm");
    /* [PF-DROP] (D135) AND WHY IT IS "none", when the size-cap ladder's
     * last rung dropped it — the one "none" a caller did not ask for.
     * `_PREFILTER_LANG_WHY`'s shape: the refused artifact's bytes and the
     * cap they exceeded, both carried from `compile_driver`, which decided.
     * Written only where a fired T1 row carries a `pfwhy` cell (the latest
     * such row; `drop-prefilter` is the one that does), so no other artifact
     * moves. The cell IS the stamp's format ([DEC-FALLBACK] B5; the
     * `size_drop_rung` test it replaced is dec_fallback.md §4.2's). */
    const char *pfwhy = NULL;
    for (int i = cx->fit_nseq; i-- > 0 && !pfwhy; )
        pfwhy = cx->fit_seq[i]->pfwhy;
    if (pfwhy)
        pcrec_sb_stampf(c, v->up, "VM_PREFILTER_WHY", pfwhy,
                  cx->size_cap_bytes, cx->size_cap_limit);
    /* [OPT-4] AND WHICH LANGUAGE THAT HYBRID ANSWERS FOR (K39; docs/design/
     * prefilter_count_independence.md). `RX_VM_PREFILTER` says a DFA scan is
     * in this artifact; this says whether that scan recognises the pattern's
     * own language or a count-collapsed SUPERSET of it — a distinction with
     * two consequences a reader can see elsewhere in the same artifact (the
     * table is smaller, and `RX_VM_PRUNE_CEILING` reads `subject-end`), and
     * which nothing else in the stamp block states.
     *
     * GATED ON `fit.prefilter` FOR THE SAME REASON THE `RX_DFA_*` PAIR BELOW
     * IS: with no prefilter there is no language to name, and an artifact that
     * has never had one must not grow a macro describing it. So this line is
     * emitted exactly where `RX_VM_PREFILTER` reads "hybrid", which
     * tests/codegen/run_dfa_stamps.sh asserts both ways.
     *
     * ONE DERIVATION, TWO READERS (D81): `job->fit.prefilter_collapsed` is
     * written once, at src/core/compile.c's build gate, and read here, at the
     * `--emit-ir` listing's `; prefilter` line, and at `v->mrl_win`. It is not
     * re-derived from the flags — a build that asked for the collapse and did
     * not get it (no collapsible repeat, or the machine was already under the
     * knee) must stamp `"exact"`, because the artifact reports what the
     * emitter DID. */
    if (job->fit.prefilter) {
        /* [OPT-REVEND] L0 the machine's recorded COUNT erasure, the one
         * member this vocabulary names (atomic and lookaround erasures stamp
         * "exact" here: F-13, a vocabulary mover filed for a later abi). */
        pcrec_sb_stamp_str(c, v->up, "VM_PREFILTER_LANG",
                     (job->nfa.erased & NFA_ERASED_COUNT) ? "count-collapsed" : "exact");
        /* [OPT-4] AND WHY (D81's `_WHY` convention, `_UNROLL_K_WHY`'s shape).
         * The LANG line above says which language was built; without this one
         * an artifact stamping `"exact"` cannot be told apart into the three
         * quite different situations that produce it — the knee was consulted
         * and the machine was small (`"exact nfa 42 <= 128"`), there was
         * nothing to collapse (`"no counted repeat"`), or the caller denied
         * the axis (`"denied"`). A user reading a size they did not expect
         * needs to know which, and so does a check.
         *
         * THE NUMBER IS IN THE STRING WHERE THERE IS ONE, and it is the
         * measurement that CAUSED the rung — the exact NFA's size for the
         * [SEL-1] rung, the refused artifact's bytes and the cap it exceeded
         * for the size rung. Not a remark about a threshold: the actual
         * comparison, so a reader can see what the collapse avoided, or decide
         * to raise a cap instead, without rebuilding anything.
         *
         * NO SECOND DERIVATION HERE. Both halves come off `EngineFit`, the reason
         * written by selection and the NFA's size by `src/core/compile.c`'s
         * build gate; this site formats and does not decide. `prefilter_lang_why >= PFLW_FORCED` iff
         * `prefilter_collapsed` on an attempt whose machines were built
         * (internal.h), which is the cross-check
         * tests/codegen/run_prefilter_collapse.sh §2 asserts on the artifact
         * rather than on the predicate. */
        switch (job->fit.prefilter_lang_why) {
        case PFLW_NO_REP:
            /* Distinct from `"exact"` because it is the state
             * `-fprefilter-collapse` is HONOURED but vacuous in: a caller who
             * passed the flag and got the exact language needs to know that
             * there was nothing to collapse, not that a rung declined. */
            pcrec_sb_stamp_str(c, v->up, "VM_PREFILTER_LANG_WHY",
                         "no counted repeat");
            break;
        case PFLW_NULLABLE:
            /* [OPT-4.1] DISTINCT FROM BOTH VALUES ABOVE for the reason they
             * are distinct from each other: this artifact HAD something to
             * collapse and the collapse was refused as useless, which is a
             * POLICY a caller can read and act on (drop the flag, or reshape
             * the pattern so something outside the repeat survives), where
             * "no counted repeat" is a vacuity and "exact" is the default.
             * The line appears only where a prefilter still exists — on a
             * ladder rung the same decline leaves none, and the artifact says
             * so through `<PREFIX>_ENGINE_SEL "declined-nullable"` instead. */
            pcrec_sb_stamp_str(c, v->up, "VM_PREFILTER_LANG_WHY",
                         "nullable collapsed language");
            break;
        case PFLW_FORCED:
            pcrec_sb_stamp_str(c, v->up, "VM_PREFILTER_LANG_WHY", "forced");
            break;
        case PFLW_SEL1:
            /* The [SEL-1] rung, not a budget. `RX_ENGINE_WHY` on this artifact
             * reads "dfa overflowed: ..." and a reader would otherwise expect
             * `RX_VM_PREFILTER "none"` beside it; this line explains the
             * prefilter that is there instead. The measured NFA is the EXACT
             * machine's, i.e. the scale of what the collapse avoided. */
            pcrec_sb_stampf(c, v->up, "VM_PREFILTER_LANG_WHY",
                      job->fit.prefilter_nfa_over
                      ? "\"dfa overflow retry, exact nfa over %u\""
                      : "\"dfa overflow retry, exact nfa %u\"",
                      job->fit.prefilter_nfa_states);
            break;
        case PFLW_SIZECAP:
            /* [OPT-4] RULING B'S OWN VALUE. The numbers are the EMITTED SIZE
             * that was refused and the cap it exceeded — not NFA states —
             * because that is the comparison that caused this retry, and a
             * reader deciding whether to raise a cap instead needs it. */
            pcrec_sb_stampf(c, v->up, "VM_PREFILTER_LANG_WHY",
                      "\"size cap retry, exact %llu > %llu\"",
                      job->fit.prefilter_sizecap_bytes,
                      job->fit.prefilter_sizecap_limit);
            break;
        default:
            pcrec_sb_stamp_str(c, v->up, "VM_PREFILTER_LANG_WHY", "exact");
            break;
        }
        /* [OPT-HYB-RESEED] AND WHAT THE RETRY DOES WITH IT: the spelling of
         * the RETRY row that fired (`cand_rows[]`, src/gen/emit_dfa.c),
         * decided once in `vm_plan_reseed`. Gated with its two neighbours for
         * their reason — with no prefilter there is nothing for a retry to
         * re-ask. */
        pcrec_sb_stamp_str(c, v->up, "VM_RESEED", pcrec_cand_tok(rs->row));
    }
    /* [DD-13c] (r37 #6) A HYBRID ALSO STAMPS THE SCAN IT INLINES, and this is
     * the finding stated as code: `RX_VM_PREFILTER "hybrid"` says a DFA scan is
     * IN this artifact and then says nothing about it, while the scan in
     * question is a full ENG_UNANCH/ENG_ATTEMPT body with its own tables and
     * its own memchr/bitmap candidate-start filter — the mechanism the email
     * specimen's ~23x actually comes from, invisible in exactly the artifact
     * kind that ships it. pcrec-bench buckets rows by these two macros and
     * could not bucket a hybrid at all.
     *
     * THE SAME TWO LINES THE DFA ARTIFACT WRITES, FROM THE SAME EMITTER
     * (`pcrec_emit_dfa_scan_stamps`, src/gen/emit_dfa.c) AND THE SAME
     * DERIVATIONS (`unanch_start`/`attempt_cand`) THE INLINED LOOP BELOW IS
     * EMITTED FROM. Not a VM-side restatement with a VM-side vocabulary: the
     * inlined scan IS emit_dfa.c's scan — `pcrec_emit_dfa_engine` at the
     * prefilter site further down is literally the same function the DFA-only
     * artifact calls — so a second spelling here could only ever drift from it.
     *
     * GATED ON `fit.prefilter` AND NOTHING ELSE, in both directions. That flag
     * is what makes src/core/compile.c build `job->dfa`/`job->rdfa` and set
     * `job->engine` at all, so on a non-hybrid VM artifact there is no DFA to
     * describe and the fields these values are read from were never written.
     * §6.3 rules the resulting iff — a VM artifact carries `RX_DFA_*` if and
     * only if `RX_VM_PREFILTER` is `"hybrid"` — and
     * tests/codegen/run_dfa_stamps.sh asserts it from the emitted TEXT (the
     * presence of the `static <prefix>_prefilter` body), both ways.
     *
     * PLACED HERE, immediately after the macro whose "hybrid" it elaborates,
     * rather than beside the prefilter emission ~700 lines down: the whole D46
     * stamp block is one contiguous run of `#define`s in every artifact this
     * compiler emits, and a reader (or a grep) finds the selection facts in one
     * place on both artifact kinds. */
    if (pcrec_artifact_has_dfa_scan(cx)) pcrec_emit_dfa_scan_stamps(cx, c, v->up);
    /* [DD-14 wave G] THE LINKAGE, PER ARTIFACT, and it reports what the
     * emitter DID rather than what it was asked — `RX_VM_RUNGS`/`RX_VM_STRATS`/
     * `RX_VM_PREFILTER`'s rule, which is the D46 half a denied request
     * (`-fno-splice-calls`) is checked against.
     *
     * TWO NUMBERS AND NOT A STRING, because the interesting question is a
     * RATIO: how many of this artifact's call sites the eligibility rule was
     * able to inline. `SPLICED + LINKED` is every site the emitter WROTE, which
     * is not the pattern's lexical call count — a call under `X{0}` emits no
     * site at all, and a call inside a shared region is written once per
     * emitted copy. Counted as they are written (`v->ncall`, `v->nsplicesite`),
     * which is `nclamp`'s discipline: a check can assert the sites EXIST rather
     * than trusting that the graph ran.
     *
     * EMITTED ONLY ON A CALL-BEARING ARTIFACT, so a call-free pattern's
     * artifact is byte-identical to what it was — §9.1's claim held by
     * construction rather than by a filtered diff. */
    if (v->has_calls) {
        pcrec_sb_stampf(c, v->up, "VM_CALL_SPLICED", "%lld", v->nsplicesite);
        pcrec_sb_stampf(c, v->up, "VM_CALL_LINKED",  "%lld", v->ncall);
    }
    /* [ART-SIZE] THE SIZE TERM'S SELECTION FACTS (D81, D84;
     * docs/design/artifact_size_term.md §7.1). UNCONDITIONAL on every VM
     * artifact — that is D81's whole point: a fact stamped only when it fired
     * is a hint, and `"default"` is a fact, not an absence.
     *
     * `_UNROLL_K_WHY` has SIX values (`option` / `denied` / `default` /
     * `size-model` / `size-model-declined` / `cap-rescue` /
     * `capacity-declined`) because a check
     * must be able to tell them apart; three of them would collapse four
     * reachable states into one.
     *
     * The two `_MAX_EMIT_*` lines report the EFFECTIVE limits this artifact
     * was built under, so a reader can tell an artifact that fitted from one
     * built with a raised cap without having the command line. */
    pcrec_sb_stampf(c, v->up, "UNROLL_K", "%d", v->unroll_k);
    pcrec_sb_stamp_str(c, v->up, "UNROLL_K_WHY",
                 cx->size_term_why ? cx->size_term_why : "default");
    pcrec_sb_stampf(c, v->up, "MAX_EMIT_CODE_BYTES", "%llu",
              (unsigned long long)pcrec_limit_value(
                  cx, PCREC_LIMIT_ID(PCREC_MAX_VM_EMIT_CODE_BYTES)));
    pcrec_sb_stampf(c, v->up, "MAX_EMIT_BYTES", "%llu",
              (unsigned long long)pcrec_limit_value(
                  cx, PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES)));
    /* [DD-14.EMPTY] THE ROOT MINIMUM-WIDTH STAMP, emitted only when the
     * search entry's root check above was emitted -- one condition, read
     * twice, never two conditions that could disagree. It is a NUMBER
     * rather than a string because the emitted guard READS it: a stamp the
     * artifact only talks about can drift from the artifact's behaviour,
     * and this one cannot. The accompanying comment is the SR-8-shaped
     * sentence a reader greps for ("matches nothing"). [START-TABLE] C5 the
     * condition is WIDTH's row, the selection the test reads; the value
     * stays its landmark's (`root_minw`). */
    if (pcrec_cand_width(vm_width_row(v))->ceiling) {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* [DD-14] root minw unbounded: matches nothing. This pattern's\n"
            " * minimum width is at the analysis ceiling -- design\n"
            " * subroutines_design.md SS4.4b's call-graph fixpoint reached\n"
            " * INFINITY, which SS12 P-12 rules a legal compile meaning the\n"
            " * language is EMPTY. <prefix>_search answers NOMATCH before any\n"
            " * frame is pushed. */\n");
        pcrec_sb_cmt_close(c);
        pcrec_sb_stampf(c, v->up, "VM_ROOT_MINW", "%lluULL",
                  (unsigned long long)v->root_minw);
    }
    /* [OPT-VMFL] THE FRAMELESS STAMP — §6.3 family (b), VM route only, and
     * UNCONDITIONAL on every VM artifact including a hybrid: `0` on a
     * pushing program and `1` on a frameless one, both spelled. A fact
     * readable by a macro's ABSENCE is the discriminator [DD-13] had to go
     * back and remove from two checks ([OPT-1]'s own `_FAST_FRAMES`
     * precedent).
     *
     * IT IS (b) AND NOT (a), and the reason is the same one that puts
     * `_VM_CALL_SPLICED`/`_LINKED` there: it is not a decision the compiler
     * MADE before emitting — there is no frameless mode anywhere upstream —
     * it is what the emitted program turned out to CONTAIN, discovered by
     * emitting, exactly as `Job.enc_mask` and the cursor local are.
     *
     * A SCALAR BOOLEAN AND NOT A MASK, unlike the three below it: those are
     * masks because the rung/strategy/clamp is chosen PER `A_REP` and a
     * scalar would lie on a mixed artifact ([M4.5e]'s corrected design).
     * "Did ANY site emit a push" is a whole-artifact fact with no
     * per-quantifier axis to mix.
     *
     * NO `rx_info` MIRROR, on `RX_DFA_TABLE`'s precedent: no consumer reads
     * this at RUN time today — the bench's own exchange read the artifact
     * TEXT — so a third unread mirror would be built ahead of a measured
     * need (D77). The trigger that would make one owed is the same one
     * `RX_DFA_TABLE`'s spec entry names. */
    pcrec_sb_stampf(c, v->up, "VM_FRAMELESS", "%d", v->has_push ? 0 : 1);
    /* [ENG-ISL] THE ALTERNATION-ISLAND STAMP — §6.3 family (b), VM route only,
     * UNCONDITIONAL on every VM artifact including a hybrid, `0` spelled as
     * readily as any other value. A fact readable by a macro's ABSENCE is the
     * discriminator [DD-13] had to go back and remove from two checks.
     *
     * AN ACTIVITY COUNT AND NOT A BOOLEAN, on `RX_ALTCLS_FACTORED`'s
     * precedent: the island is selected PER FLAT ALTERNATION, so a pattern
     * with two alternations can and does take it for one and decline the
     * other, and "did it" would lose which. `v->nislands` is written by
     * `vm_alt` in the same call that emits the trie, so this cannot report an
     * island the program does not contain.
     *
     * NO `rx_info` MIRROR, on `RX_DFA_TABLE`'s precedent and for its reason:
     * no consumer reads the fact at RUN time today, so a mirror would be built
     * ahead of a measured need (D77). */
    pcrec_sb_stampf(c, v->up, "VM_ALT_ISLANDS", "%lld", v->nislands);
    if (v->nislands > 0) v->cx->job->vm_islands = true;   /* `drop-islands`' input (K139) */
    /* [FORM-CHAR] STEP 1 — THE FOLD-FORM STAMP, §6.3 family (b), VM route
     * only, UNCONDITIONAL on every VM artifact including a hybrid, `0`
     * spelled as readily as any other value (the `_FAST_FRAMES`/[DD-13]
     * absence-discriminator rule, verbatim from the two stamps above).
     *
     * AN ACTIVITY COUNT AND NOT A BOOLEAN, on `RX_VM_ALT_ISLANDS`'
     * precedent: the form is selected PER POOL CLASS (`clsch[ci].row`), so
     * a pattern can and does mix fold-pair positions with bitmap classes,
     * and "did it" would lose which. The count is an aggregation of that
     * row over the pool — the SAME choice `vm_cls_test` and the
     * table-emission loop read — so it cannot report a fold the program does
     * not contain. The pool is FINAL here for `has_push`'s reason above: the
     * program was emitted into the scratch buffer before this line runs.
     *
     * NO `rx_info` MIRROR, on `RX_DFA_TABLE`'s precedent and for its reason:
     * no consumer reads the fact at RUN time today (D77). */
    pcrec_sb_stampf(c, v->up, "VM_CLS_FOLDS", "%d", vm_cls_fold_count(v));
    /* [OPT-LITSCAN] S2a THE LITERAL-RUN STAMP, §6.3 family (b), VM route
     * only, UNCONDITIONAL on every VM artifact including a hybrid, `0`
     * spelled as readily as any other value — the two stamps above, for
     * their reasons: an ACTIVITY COUNT of run compares written (spine runs
     * and island chains), counted by the sites that write them, so it cannot
     * report a compare the program does not contain; no `rx_info` mirror
     * (D77). `-fno-lit-run` holds it at 0. */
    pcrec_sb_stampf(c, v->up, "VM_LIT_RUNS", "%lld", v->nlitrun);
    /* [CLS-TREE] S4/S2 the distinct kit matchers this program emitted: one
     * per wide set (the pool `vm_wcls` fills in the same call that writes a
     * test) plus one per byte class whose final read is its kit matcher
     * (`clsrd`, the choice the matcher emission also reads), so the count
     * cannot report a matcher the artifact lacks; D81's VM-only activity
     * family, no `rx_info` mirror (D77). `-fno-cls-kit` holds it at 0. */
    pcrec_sb_stampf(c, v->up, "VM_CLS_KIT", "%d", v->nwcls + vm_cls_kit_count(v));
    /* [OPT-CLSPACK] the shared atom table's ATOM COUNT, 0 when the table
     * selection kept a bitmap per class (`vm_cls_tables`, the one reader of
     * the choice the table emission also reads, so the stamp cannot report a
     * table the artifact lacks); D81's VM-only activity family, no `rx_info`
     * mirror (D77). `-fno-cls-pack` holds it at 0. */
    pcrec_sb_stampf(c, v->up, "VM_CLS_ATOMS", "%d",
                    v->clstab.form == CLST_ATOM ? v->clstab.atoms.natoms : 0);
    /* [CC-DIFF] STEP 2 — THE ENTRY-SHAPE STAMPS, §6.3 family (b), and there
     * are TWO because a selection and the number it was made on are two
     * facts. `<PREFIX>_VM_ENTRY_SHAPE` names the rung the emitter TOOK — a
     * CLOSED TOKEN, `_ENGINE_SEL`'s shape, because a consumer cannot bucket
     * on prose and the value set is fixed at four. `<PREFIX>_VM_PROGRAM_BYTES`
     * is the quantity the size term compared, so an artifact says which side
     * of the knee it fell on WITHOUT its command line — the same reason
     * `_MAX_EMIT_CODE_BYTES` above stamps the effective cap rather than
     * assuming the default.
     *
     * WHY BOTH, and why the second is not decoration. The rung is chosen from
     * a threshold and a LEGALITY pair, so four different artifacts can take
     * `plain` for four different reasons: framed, forward-illegal-and-large,
     * tiered, or asked for. `RX_VM_FRAMELESS` distinguishes the first; the
     * byte count plus the stamped limit distinguish the rest. Without the
     * number a reader can see the outcome and cannot check it — the K35 shape
     * this file's stamps repeatedly exist to prevent.
     *
     * ONE DERIVATION: `shape` is the same int the attributes and the entry
     * emission below read, and the count is the same `job->vmsb.len` the
     * threshold compared, both read HERE rather than recomputed at the stamp.
     *
     * A SCALAR, not a mask, on `_VM_FRAMELESS`'s reason: the entry shape is a
     * whole-artifact fact with no per-`A_REP` axis to mix. No `rx_info`
     * mirror, on `RX_DFA_TABLE`'s precedent — no consumer reads either at RUN
     * time today (D77). */
    /* [REVW.4] wave 4: the rung's NAME comes from `src/core/tune.c`'s one
     * table, which `cli/main.c`'s `--vm-entry-shape` menu also reads. The
     * four-arm ladder that stood here was the second of three spellings. */
    /* [OPT-ANCHOR-VM] `<PREFIX>_VM_START` — WHERE A MATCH CAN BEGIN, a §6.3
     * family-(b) fact: on every VM artifact, whatever its value, because a
     * check reading a fact off a macro's ABSENCE is a shape this tree has
     * twice had to remove (`ccdiff1`'s `RX_DFA_UNIFORM_FOLDS` ruling).
     *
     * IT READS AGAINST `<PREFIX>_DFA_SCAN`, deliberately: the DFA's own
     * three-valued `start_max` is the same fact on the other engine, and the
     * two vocabularies are now one. `unanchored` covers both "nothing to
     * prove" and `--harness=no-vm-anchor-bound`, which is the no-trace rule a denied
     * axis follows everywhere in this tree.
     *
     * IT IS THE SABOTAGE ROW'S ONLY DETECTOR, and that is a property of the
     * mechanism rather than a gap in the checks: a bound that removes only
     * attempts the artifact would have run and FAILED cannot change an
     * answer, so no differential, no oracle and no corpus cell can see a
     * plant that emits the unbounded form. The stamp and the emitted bound
     * read one selection for exactly that reason: [START-TABLE] C5 BOUND's
     * row on the VM route (`vm_bound_row`), whose listed name IS this
     * vocabulary (`anchored`, `gstart`, `unanchored`, the `start_anchor`
     * fact's spelling on the two anchored rows). */
    pcrec_sb_stamp_str(c, v->up, "VM_START",
                       pcrec_cand_listed(vm_bound_row(v), CAND_ROUTE_VM));
    pcrec_sb_stamp_str(c, v->up, "VM_ENTRY_SHAPE", pcrec_vm_entry_shape_name(en->shape));
    pcrec_sb_stampf(c, v->up, "VM_PROGRAM_BYTES", "%lluULL",
              (unsigned long long)en->program_bytes);
    /* [D46] the RUNG STAMP: same PLACEMENT as RX_ENGINE/RX_ENGINE_WHY above
     * (a per-prefix, preprocessor-visible macro family, VM-artifacts-only
     * because it reports what the VM DID — §6.3's family (b), D81), but
     * a SUMMARY BITMASK rather than a scalar -- the rung is selected PER
     * QUANTIFIER BODY (vm_cursor_fits is consulted once per A_REP, at this
     * file's three real call sites), so a pattern with two quantified
     * bodies can and does mix rungs, and a scalar "the rung" would LIE on
     * that case. v->rungs is already final here: vm_emit's real walk (above,
     * in the scratch buffer) is the ONLY place vm_rung_mark() runs, so this
     * is the same per-quantifier selection the emitted C actually made, not
     * a second computation of it. The PER-QUANTIFIER detail (which A_REP
     * took which rung) is --emit-ir's RUNGS section, off the same
     * v->rungs-building VE_RUNG events; this macro is deliberately only the
     * summary a build-time #ifdef/grep can act on.
     *
     * [ABI-NS] (D60, 2026-08-18): the NAMED bit constants this OR'd value is
     * built from (PCREC_VM_RUNG_CURSOR/_FRAMES_BOUNDED/_FRAMES_UNBOUNDED/
     * _REVDET/_COUNTER) are pcrec-contract facts — which bit means which
     * rung is fixed and artifact-independent — and moved to the shared
     * PCREC_RX_ABI_H block (emit_dfa.c's emit_rx_abi_types), unprefixed and
     * emitted unconditionally on every artifact. Only the OR'd MASK below,
     * whose value genuinely varies per artifact, stays here per-prefix.
     * vm_rung_bit[] (this file) and the block's literal 0x1u/0x2u/... values
     * must agree — they are the same contract stated twice, and this file's
     * own array is what the mask below is built from.
     *
     * rx_info deliberately does NOT gain a member for this at [M4.5e]: the
     * struct's layout is the frozen M4 ABI (match_api_m4.md S5, D44.5's
     * "the layout below is FINAL" ruling), and adding a field is an abi-
     * version-bump event this close does not take on its own -- flagged for
     * the manager rather than done here. */
    pcrec_sb_stampf(c, v->up, "VM_RUNGS", "0x%xu", v->rungs);
    /* [ENG-BREP] the STRATEGY stamp, D46's observability half for the ladder's
     * first rung, in the same shape and the same place and for the same
     * reason: possessification is decided PER A_REP, so an artifact whose
     * quantifiers differ needs a mask.
     *
     * It also carries D47.3's do-or-die half. `--harness=no-possessify` denies the
     * rewrite, and the way a check knows the denial was honoured is that
     * PCREC_VM_STRAT_POSSESSIVE is absent from this value — not that the
     * flag was passed. A denied strategy appearing in a stamp is a hard test
     * failure, which is testable precisely because the stamp is built from
     * the same `vm_cuts()` answer the emitter acts on. [M6.4.2]: under
     * `--harness=no-possessify` a WRITTEN possessive still cuts — the flag denies the
     * REWRITE, never a construct the user spelled — so this bit is present on
     * such an artifact and its absence is the denial's own evidence only for
     * a pattern with no atomic construct in it.
     *
     * [ABI-NS] (D60): PCREC_VM_STRAT_POSSESSIVE/_BACKTRACKING are the same
     * class of pcrec-contract fact as the rung bits above, and moved to the
     * shared block the same way — see that comment. Only the OR'd MASK
     * below stays here. */
    pcrec_sb_stampf(c, v->up, "VM_STRATS", "0x%xu", v->strats);
    /* [ART-POSS-ARMS] the per-ARM half of the same evidence (§8.5): which
     * possessify arm a positive verdict needed (`PCREC_POSS_ARM_*`), 0 when
     * none did. `VM_STRATS`' POSSESSIVE bit cannot serve — it does not
     * flip per arm — and D47.3's do-or-die is asserted against this value:
     * a denied arm's bit is 0 on the ARTIFACT. */
    pcrec_sb_stampf(c, v->up, "VM_POSS_ARMS", "0x%xu", v->cx->poss_arms);
    /* [M4.6d] the PRUNE stamp: the same shape and the same place as the two
     * above, plus one thing neither of them needs — the CEILING FORM, which
     * is a property of the ARTIFACT rather than of a quantifier and is
     * therefore a string beside the mask rather than a bit inside it.
     *
     * D51 ruling 2 (c) makes disclosing it an obligation rather than a
     * courtesy. `--engine=vm` disables the DFA prefilter, so its artifacts
     * fall back to the subject-end ceiling and KEEP the trailing-suffix curve
     * §9.1 measures — the pruning is sound either way and merely less tight,
     * and the difference has to be visible in the stamp rather than
     * discovered by measuring two artifacts against each other.
     *
     * [ABI-NS] (D60): PCREC_VM_PRUNE_CLAMPED/_UNCLAMPED moved to the shared
     * block for the same reason as the rung/strategy bits above; only the
     * OR'd MASK below stays here. */
    pcrec_sb_stampf(c, v->up, "VM_PRUNES", "0x%xu", v->prunes);
    /* The CEILING the artifact actually uses, and "none" when it uses none —
     * which is the same word whether the analysis produced nothing or was
     * DENIED. That identity is deliberate and load-bearing: `--harness=no-length-prune`
     * has to leave no trace on a pattern that carries no bound, or the
     * byte-identity property that makes the denied build the differential's
     * ground truth is destroyed by the stamp announcing the denial. It is the
     * same rule emit_dfa.c's strategy-denial mask states for `rx_info.flags`,
     * one stamp over. Where a bound DOES exist the stamp names its form, which
     * is what ruling 2 (c) asks for; where none exists there is no form to
     * name. */
    pcrec_sb_stamp_str(c, v->up, "VM_PRUNE_CEILING",
                 v->nclamp == 0 ? "none"
                               : v->mrl_win ? "prefilter-window" : "subject-end");
    if (v->tracing) {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* TRACED ARTIFACT (--trace, DD-8/engine_m4.md S10): this matcher\n"
            " * prints every resume-frame push and pop, every capture write,\n"
            " * and its accept/fail to STDERR as it runs. It is a DEBUG build\n"
            " * and nothing else: it writes to stderr, it is not fast, and it\n"
            " * is never what a plain invocation produces. */\n");
        pcrec_sb_cmt_close(c);
        pcrec_emit_include_line(v->cx, c, "#include <stdio.h>\n");
        pcrec_sb_stampf(c, v->up, "TRACE", "1");
    }
    pcrec_sb_stampf(c, v->up, "NSLOTS", "%d", pl->nstate < 1 ? 1 : pl->nstate);

    /* [M6-READ] THE SLOT LEGEND, as macros resolving to the numbers they
     * replace. Requirement (5): these table numbers are IDENTITIES, not
     * indexes, and naming them is the single largest readability gain in a VM
     * artifact -- `RX_SET(2, ...)` becomes `RX_SET(RX_SLOT_GROUP1_START, ...)`.
     * Every name comes from vm_slot_name, i.e. from the layout arithmetic
     * itself, so it cannot disagree with where the emitter actually writes. */
    if (pl->nstate > 0) {
        pcrec_sb_putc(c, '\n');
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c, "/* SLOT LEGEND -- names for the numbered cells of the slot\n"
                   " * array. A capture group occupies a PAIR of slots, its start and\n"
                   " * its end. The whole-match pair is listed for completeness: the\n"
                   " * VM does not write it unless the pattern has a \\K, because the\n"
                   " * entry already knows where the attempt began. */\n");
        pcrec_sb_cmt_close(c);
        for (int sl = 0; sl < pl->nstate; sl++) {
            const char *nm = vm_slot_name(v, sl);
            if (!nm) continue;
            pcrec_sb_stampwf(c, v->up, nm, 24, "%d", sl);
        }
        pcrec_sb_putc(c, '\n');
    }
    /* [DD-14.FB] `<PREFIX>_RESUME_FRAMES`/`_TRAIL_FRAMES` USED TO BE EMITTED
     * HERE, in the `.c`. They now ride the caller-buffer surface
     * (`emit_buffers_surface`, src/gen/emit_dfa.c), which the prologue writes
     * into whichever file a consumer's declarations live in — the `.h` when
     * split, this `.c` when self-contained. The move is required, not
     * cosmetic: they are no longer only a record of what this artifact does,
     * they are arithmetic a caller must do before it can call
     * `<prefix>_search_in`, and a `.c`-private macro is unreadable to a
     * caller. Spec §10.4 states the move; §10.8 announces it as one of the
     * two things that change. */
    if (has_budget)
        pcrec_sb_stampf(c, v->up, "STEP_BUDGET", "%lldLL", budget);
    if (work_budget != PCREC_WORK_BUDGET_NONE)
        pcrec_sb_stampf(c, v->up, "WORK_BUDGET", "%lldLL", work_budget);
    /* [OPT-1] THE FAST TIER'S TWO CAPACITY STAMPS (docs/spec/match_api.md
     * §10.4, docs/design/two_tier_entry.md §6).
     *
     * VM-ONLY, and beside the budget macros rather than in the header's
     * §10.4 block, because they are §6.3(b) CAPACITY facts -- what this
     * artifact's VM DOES -- and not §10.4's caller-facing sizing arithmetic. A
     * caller needs `_RESUME_FRAMES` and `_RESUME_FRAME_SIZE` in order to CALL
     * an `_in` entry; nothing a caller does depends on where the un-suffixed
     * entry's own tier boundary sits. A DFA artifact has no resume stack and
     * so no tier, which is why no DFA byte moves at this change.
     *
     * THEY ARE EMITTED UNCONDITIONALLY ON A VM ARTIFACT, single-tier ones
     * included, and that is the point of them: `FAST_FRAMES == RESUME_FRAMES`
     * IS "this artifact has one tier", by whichever of the four routes --
     * `-fno-tiered-entry` or §3.1's three degenerate cases. A stamp that
     * appeared only on tiered artifacts would make the fact readable by a
     * macro's ABSENCE, which is precisely the discriminator [DD-13] had to go
     * back and fix in two checks. */
    pcrec_sb_stampf(c, v->up, "FAST_FRAMES", "%lld", pl->fast_frames);
    pcrec_sb_stampf(c, v->up, "FAST_TRAIL",  "%lld", pl->fast_trail);
    pcrec_sb_puts(c, "\n");
}

/* Writes the artifact's STORAGE LAYER: the resume-frame and trail-entry
 * element types, `<prefix>_run_state` and the two buffer structs, the
 * internal give-up sentinels, the counter/work charge macros, the two MRL
 * ceiling forms, the ceiling and `\G` parameter spellings, and the
 * `RX_PUSH`/`RX_TRAIL`/`RX_CUT`/`RX_CALL` macros the program body is written
 * in terms of.
 *
 * Everything here is a TYPE, a SENTINEL or a MACRO — declarations the
 * matcher body below expands, never a statement of the matcher itself. That
 * is the section's boundary: the moment a line emits code that runs, it
 * belongs to `vm_emit_search_body`.
 *
 * READS `pl` for the field tables `vm_layout` already sized (so the struct
 * and the `<PREFIX>_RESUME_FRAME_SIZE` macro cannot disagree — they are one
 * value read twice) and for `tiered`, which decides whether the fast-tier
 * storage struct exists at all.
 *
 * THE INVARIANT A CALLER MUST NOT BREAK: after `vm_emit_stamps`, because
 * every capacity these types are dimensioned by is a macro written there. */
static void vm_emit_storage(Vm *v, const VmPlan *pl)
{
    Ctx *cx = v->cx;
    Job *job = cx->job;
    StrBuf *c = &job->csb;

    const long long work_budget = pl->caps.work_budget;
    const bool      has_budget  = pl->caps.has_budget;

    /* ---- the two element types, then rx_run_state, §2.2 -------------------
     * All locals — no globals (TS-1: usable FROM threads, all-const tables,
     * no mutable state outside the caller's own frame) and no allocation
     * (PC-5/D38's COPY_MATCHED_SUBJECT = NEVER precedent).
     *
     * [DD-14.FB] THE TWO ARRAYS' ELEMENT TYPES ARE NAMED (§11 item 1) and the
     * run state holds POINTERS to them (§11 item 2). They stay `.c`-private:
     * §5.4 settles the descriptor as opaque `void *` rather than typed,
     * because `has_linked_calls` and `--trace` both move the frame's layout
     * and exporting it would pin, as ABI, something three axes already
     * change. What replaces the type safety is the arithmetic the header
     * publishes — `<PREFIX>_RESUME_FRAME_SIZE` and friends — and the
     * `_Static_assert`s below, which are what make a stamped size a compile
     * error when it is wrong rather than an overrun when it is used. */
    {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* One entry of the resume stack: \"if you get stuck, come back to\n"
            " * HERE\". PRIVATE TO THIS FILE -- the layout differs between\n"
            " * artifacts (a call-bearing one carries two more members), which is\n"
            " * why <prefix>_buffers takes void* and a CAPACITY rather than a\n"
            " * typed pointer. Use <PREFIX>_RESUME_FRAME_SIZE to size storage. */\n");
        pcrec_sb_cmt_close(c);
        pcrec_sb_puts(c, "typedef struct { ");
        vm_fields_join(c, pl->frame_fields, pl->nframe_fields);
        pcrec_sb_printf(c, " } %s_frame;\n", v->p);
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* One entry of the undo log: a slot's index and the value it held\n"
            " * before the write being logged. Same privacy, same reason. */\n");
        pcrec_sb_cmt_close(c);
        pcrec_sb_puts(c, "typedef struct { ");
        vm_fields_join(c, pl->trail_fields, pl->ntrail_fields);
        pcrec_sb_printf(c, " } %s_trail_entry;\n\n", v->p);

        /* THE STAMPED SIZES ARE CHECKED AGAINST THE REAL ONES, HERE, in the
         * artifact — see vm_layout's comment for why the numbers are stamped
         * literals at all. This is the one place the two can be compared, and
         * comparing them is what turns "pcrec was built for a different target
         * model" and "the emitter stamped the wrong struct" (sabotage row
         * S-FB6) from a caller-side buffer overrun into a build failure. */
        pcrec_sb_printf(c,
            "_Static_assert(sizeof(%s_frame) == %s_RESUME_FRAME_SIZE,\n"
            "    \"%s_RESUME_FRAME_SIZE disagrees with sizeof(%s_frame). The size is\"\n"
            "    \" stamped by pcrec for the compiler that ran it; recompile the pattern\"\n"
            "    \" with a pcrec built for this target.\");\n"
            "_Static_assert(sizeof(%s_trail_entry) == %s_TRAIL_FRAME_SIZE,\n"
            "    \"%s_TRAIL_FRAME_SIZE disagrees with sizeof(%s_trail_entry). Same cause,\"\n"
            "    \" same fix, as the assertion above.\");\n"
            "_Static_assert(_Alignof(%s_frame) <= %s_BUFFER_ALIGN\n"
            "               && _Alignof(%s_trail_entry) <= %s_BUFFER_ALIGN,\n"
            "    \"%s_BUFFER_ALIGN understates what this artifact's buffers require.\");\n\n",
            v->p, v->up, v->up, v->p,
            v->p, v->up, v->up, v->p,
            v->p, v->up, v->p, v->up, v->up);
    }

    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* Everything one match attempt can change, in one struct, so that no\n"
        " * state lives in globals and two attempts can never interfere.\n"
        " * Allocated by the caller on the stack; this file never allocates.\n"
        " *\n"
        " *   slot_values   the group boundaries recorded so far, by slot number\n"
        " *   resume_stack  alternatives not yet tried, most recent last; each\n"
        " *                 frame is \"if you get stuck, come back to HERE\"\n"
        " *   trail         an undo log of slot_values writes, so popping a\n"
        " *                 resume frame restores the groups exactly as they were\n"
        " *   *_cap         how many entries each of those two POINTS AT. The\n"
        " *                 storage is the stamped default on its entry's own\n"
        " *                 stack frame, or the caller's, and this struct is\n"
        " *                 the same either way -- which is what lets one\n"
        " *                 matching loop serve both entries.\n"
        " *   *_depth       how many entries of each are currently live\n"
        " */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "typedef struct {\n"
        "    ptrdiff_t slot_values[%s_NSLOTS];\n"
        "    %s_frame       *resume_stack;\n"
        "    size_t          resume_cap;\n"
        "    %s_trail_entry *trail;\n"
        "    size_t          trail_cap;\n"
        "    size_t resume_depth, trail_depth;%s\n",
        v->up, v->p, v->p,
        /* [DD-14 wave B+C] THE CALL RECORD IS THE RESUME FRAME (design §5.1),
         * and §5.2 is why it is a DERIVATION rather than a preference. The
         * obvious alternative — `const void *call_stack[N]` indexed by call
         * depth and POPPED at the return — has a bug that needs three events
         * to appear: A returns, its continuation calls B (overwriting A's
         * return label), B fails, the backtracker resumes inside A's callee,
         * and A's second return lands in B's continuation. The frame's depth
         * mark restores the DEPTH and cannot restore the CONTENTS. §5.9 BUILT
         * both and measured it: the array build is wrong on 3 of 50 cells, one
         * of them a FALSE MATCH, and agrees on the other 47 — which is what
         * localises the failure to the clobber sequence.
         *
         * A frame is never overwritten while it is live, so the structure
         * whose contents the backtracker already restores is the right home.
         *
         * `call_top` IS ON EVERY FRAME, NOT ONLY ON CALL FRAMES: it is what
         * the fail label restores, so an ORDINARY frame pushed inside a callee
         * has to carry which activation was current when it was pushed
         * (§5.5's drawn cell — the pop of an alternation frame is what lets the
         * SECOND `RX_RETURN` find the right label). It is a resume-stack INDEX
         * rather than a depth, so a nested activation's chain is a linked list
         * through frames that already exist.
         *
         * THERE IS NO `call_depth` AND NO `call_mark` (D71.1). The design's
         * §5.1 has three fields and a two-line fail label; the ruling keeps
         * the CODE `PCREC_ERR_RECURSE` as a reserved ABI fact and moves the
         * recursion-depth COUNTER to a [V-H] diagnostic generation axis, so
         * the default artifact's give-up for a deep call is
         * `PCREC_ERR_FRAMES` — calls consume ordinary frames, and the frame
         * capacity is the ceiling. Two fields, one line.
         *
         * EMITTED ONLY ON A CALL-BEARING ARTIFACT, which is what makes §9.1's
         * byte-identity claim structural: a call-free pattern's `rx_run_state`
         * is the one it has always had.
         *
         * [DD-14 wave G] AND THE GATE IS NOW `has_linked_calls`, NOT
         * `has_calls`. These three fields, `RX_CALL`, `RX_PUSH`'s extra line,
         * `CALL_TOP_NONE`, the two resets and the fail label's line are the
         * CALL LINKAGE's machinery, and a pattern all of whose calls SPLICE
         * has no linkage in it at all — no frame carries a return label
         * because no site pushes one. So a fully spliced artifact is
         * byte-identical to the hand-inlined pattern's in this half too,
         * which is `[DD-14.G]`'s bar reaching the VM path. The eight sites
         * move together; `has_calls` keeps its meaning ("this compile has a
         * call graph") and still gates `W`, the region pre-pass and the
         * nullability fixpoint.
         *
         * [DD-14.FB] `size_t`, not `unsigned`, for the same reason the two
         * depth counters above are — it is a resume-stack index and the
         * resume stack's capacity is now a caller-chosen `size_t`. */
        v->has_linked_calls ? "\n    size_t call_top;   /* the CURRENT activation's"
                      " frame index, or CALL_TOP_NONE */" : "");
    /* [VAR] THE RESOLVED EXPANSIONS, one `(pointer, length)` pair per DISTINCT
     * expansion this pattern spells — filled once per entry call by
     * `<prefix>_vars_resolve` and read by every `A_VAR` instruction at every
     * position after that. They live in the RUN STATE rather than in locals of
     * `<prefix>_match_anchored` because the resolution must be per CALL and
     * that function is called once per ATTEMPT POSITION; the run state is the
     * one object whose lifetime is exactly a call.
     *
     * KEYED BY EXPANSION, NOT BY NAME: `${v}` and `${v:-d}` name one variable
     * and have two answers (src/core/internal.h's `Ctx.var_exps`).
     *
     * EMITTED ONLY ON A VAR-BEARING ARTIFACT, which is what keeps every
     * artifact that existed before this module byte-identical in this half. */
    if (cx->n_var_exps > 0)
        pcrec_sb_printf(c,
            "    const unsigned char *var_value[%u];  /* resolved span, per"
            " expansion */\n"
            "    size_t var_length[%u];\n",
            cx->n_var_exps, cx->n_var_exps);
    if (has_budget) pcrec_sb_puts(c, "    long long steps_left;   /* backtracks remaining */\n");
    if (work_budget != PCREC_WORK_BUDGET_NONE)
        pcrec_sb_puts(c, "    long long work_left;    /* forward work units remaining */\n");
    /* [INLINE-C] 1b the callee-gave-up bit (inline_c.md §1.6 D8): set by a
     * callout site that propagates its callee's give-up, read by the tiered
     * entry so a callee's FRAMES does not replay the outer match. Only on an
     * artifact with a site, so every other artifact keeps its bytes. */
    if (v->cx->ncallouts > 0)
        pcrec_sb_puts(c, "    int callee_gave_up;     /* a callout's callee gave up */\n");
    /* [K134] where this run's trail checkpoints first compact: set by the
     * bind from the trail capacity, never on the fast tier
     * (vm_emit_trail_compact). Only on an artifact with a checkpoint. */
    if (v->ncheck)
        pcrec_sb_puts(c, "    size_t trail_gc_floor;  /* trail compaction floor; (size_t)-1 = never */\n");
    pcrec_sb_printf(c, "} %s_run_state;\n\n", v->p);

    /* [DD-14.FB] (§11 item 2) THE STAMPED DEFAULT STORAGE, now a type of its
     * own rather than two arrays inside the run state.
     *
     * WHY IT IS A SEPARATE STRUCT AND NOT TWO LOCALS. The three un-suffixed
     * entries each declare one of these and point their run state at it; the
     * three `_in` entries declare NOTHING and point their run state at the
     * caller's. That is the whole of design §5.5's "the default lives on the
     * C stack of the un-suffixed entry, unchanged from today" and of the 586x
     * frame difference §3 measures — an entry handed a caller's pointers has
     * no arrays to declare, and C has no way to declare a local
     * conditionally. Two locals would do as well; one struct says what it is
     * and gives the three entries one line each instead of two. */
    /* [OPT-1] THE OWNER OF THIS STRUCT MOVED ON A TIERED ARTIFACT, so the
     * comment does too. On a single-tier artifact the un-suffixed entry still
     * declares it and the text below is the one that shipped, byte for byte —
     * which is why the two spellings are separate strings rather than one
     * string with a substituted clause. */
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        pl->tiered
          ? "/* This artifact's own working storage, at the stamped default\n"
            " * capacities. [OPT-1]: declared by the three <prefix>_*_deep\n"
            " * statics below, NOT by the entries -- an entry runs on the small\n"
            " * <prefix>_fast_buffers and escalates here only on a FRAMES\n"
            " * give-up, so the pages of this struct are probed on the deep\n"
            " * path and not on every call. */\n"
          : "/* This artifact's own working storage, at the stamped default\n"
            " * capacities. Declared by each un-suffixed entry as an ordinary\n"
            " * local -- which is why those entries have large stack frames on a\n"
            " * pattern whose depth is unbounded, and why <prefix>_search_in with a\n"
            " * caller's buffer does not. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "typedef struct {\n"
        "    %s_frame       frames[%s_RESUME_FRAMES];\n"
        "    %s_trail_entry trail[%s_TRAIL_FRAMES];\n"
        "} %s_run_buffers;\n\n",
        v->p, v->up, v->p, v->up, v->p);

    /* [OPT-1] THE FAST TIER'S STORAGE AND ITS OBSERVABLE
     * (docs/design/two_tier_entry.md §2, §6).
     *
     * The struct is the same shape as `<prefix>_run_buffers` at the smaller
     * capacities, so `<prefix>_run_state_bind` binds either without knowing
     * which — the tiers are two callers of ONE run function, not two matchers.
     *
     * THE HOOK IS AN `extern` FUNCTION, NOT A COUNTER, and that is a contract
     * requirement rather than a taste: a mutable static in an emitted artifact
     * is a TS-1 failure (D19) and a breach of spec §5.3's "a generated matcher
     * holds no mutable state of its own", which binds under `-D` exactly as it
     * binds without one. The artifact declares the symbol and calls it; the
     * TEST defines and counts it. Without `-D<PREFIX>_TEST_TIER_HOOK` the
     * macro is `((void)0)` and no symbol is referenced, so the text checked by
     * tests/codegen/run_tiered_entry.sh IS the default artifact's text — which
     * is the property a `--trace`-style separate generation axis would have
     * given up. */
    if (pl->tiered) {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* The fast tier's storage: the same two arrays at the\n"
            " * page-budgeted capacities. Sized so that this struct plus the\n"
            " * run state stays inside one 4 KB guard page, which is what keeps\n"
            " * gcc's stack-clash probe off the entry's hot path. */\n");
        pcrec_sb_cmt_close(c);
        pcrec_sb_printf(c,
            "typedef struct {\n"
            "    %s_frame       frames[%s_FAST_FRAMES];\n"
            "    %s_trail_entry trail[%s_FAST_TRAIL];\n"
            "} %s_fast_buffers;\n\n",
            v->p, v->up, v->p, v->up, v->p);
        pcrec_sb_printf(c,
            "/* A TEST-ONLY observable for the tier boundary. Inert unless the\n"
            " * artifact is compiled with -D%s_TEST_TIER_HOOK, in which case\n"
            " * every escalation to the deep tier calls this function, which\n"
            " * the test program defines. Deliberately NOT a counter: this file\n"
            " * declares no mutable state of its own on any build. */\n"
            "#ifdef %s_TEST_TIER_HOOK\n"
            "extern void %s_tier_escalated(void);\n"
            "#define %s_TIER_NOTE() %s_tier_escalated()\n"
            "#else\n"
            "#define %s_TIER_NOTE() ((void)0)\n"
            "#endif\n\n",
            v->up, v->up, v->p, v->up, v->p, v->up);
    }

    /* The internal give-up sentinels. They share the search entry's public
     * PCREC_ERR_* values ([ABI-NS]/D60: unprefixed since those are
     * pcrec-contract facts, not per-artifact ones), but the sentinels
     * themselves are a different contract at a different layer (§4.4's
     * three layers: impl returns a private sentinel, the rx_matchfn export
     * collapses it to -1 per D38.4's frozen return space, and only
     * <prefix>_search — which D38 says nothing about — has room for the
     * honest code), so they get their own PER-PREFIX names. */
    /* `sentw` aligns the family's value column -- emitted bytes like any
     * other (coding_guide.md S3.1), and the reason `pcrec_sb_stampwf` carries a
     * width at all. It is the longest name in the family that still pads
     * (`_R_RECURSE`); `_R_INTERNAL` below is one byte longer and falls back
     * to the single separator space, which is what the hand-written formats
     * spelled and what printf's own field width reproduces. */
    const int sentw = 9;
    pcrec_sb_stampwf(c, v->up, "R_STEPS",  sentw, "%s", "((ptrdiff_t)PCREC_ERR_STEPS)");
    pcrec_sb_stampwf(c, v->up, "R_FRAMES", sentw, "%s", "((ptrdiff_t)PCREC_ERR_FRAMES)");
    pcrec_sb_stampwf(c, v->up, "R_WORK",   sentw, "%s", "((ptrdiff_t)PCREC_ERR_WORK)");
    /* [DD-14 wave A] %s_R_RECURSE joins its three siblings, sentinel only:
     * D71 item 1 reserves the CODE now and defers the recursion-depth
     * COUNTER to a future [V-H] diagnostic axis, so no arm in this file
     * returns %s_R_RECURSE yet -- it exists so the search entry's collapse
     * (below) and every consumer of the sentinel family already agree on
     * its name before module 'recursion' supplies a producer. */
    pcrec_sb_stampwf(c, v->up, "R_RECURSE", sentw, "%s", "((ptrdiff_t)PCREC_ERR_RECURSE)");
    /* [DD-14 wave A commit 2] %s_R_INTERNAL is NOT a give-up sentinel --
     * it names the below-the-floor abort code (PCREC_ERR_INTERNAL) through
     * the identical private-sentinel/public-code seam, because the seam's
     * reason (§4.4's three layers) is about WHERE a typed negative value
     * has room to travel, not about which side of the floor it lands on.
     * Two producers: `vm_look_behind`'s negative-arm end-check on a one-length
 * alternative, and D72's subroutine region-exit guard (vm_stmt.c). */
    pcrec_sb_stampwf(c, v->up, "R_INTERNAL", sentw, "%s", "((ptrdiff_t)PCREC_ERR_INTERNAL)");
    pcrec_sb_putc(c, '\n');
    /* [DD-14 wave B+C] "no subroutine call is active". Out of range for the
     * frame array on purpose, so a return with no live activation indexes
     * nothing — the region exit's own guard turns that into
     * `PCREC_ERR_INTERNAL` (D72) rather than K27's class in emitted code. */
    if (v->has_linked_calls) {
        pcrec_sb_stampf(c, v->up, "CALL_TOP_NONE", "%s", "((size_t)-1)");
        pcrec_sb_putc(c, '\n');
    }

    /* [ENG-BREP counter-K] THE WORK CHARGE (D47 SECOND ADDENDUM settlement 4).
     *
     * It TESTS as well as decrements, which is a decision with a cost and is
     * made deliberately: an untested decrement means a loop that SUCCEEDS can
     * overrun the bound by orders of magnitude and still return a match, which
     * is the exact DD-2 failure mode a bound exists to prevent. A budget
     * consulted only where it was already consulted is not a budget. The price
     * is that the emitter's former one-charge-site invariant is gone and a
     * give-up can now return from inside a loop body.
     *
     * The `> 0` guard is not defensive noise. It skips the whole operation for
     * the zero-work cut that is the common case, and it makes a hypothetically
     * inverted count (which would be a real bug elsewhere) unable to REFUND
     * budget, which is the one failure mode that would silently disarm the
     * bound rather than merely mis-size it. */
    if (work_budget != PCREC_WORK_BUDGET_NONE) {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* Charge forward work the backtracker never sees. A scan that\n"
            " * races over a megabyte costs no STEPS -- it never backtracks --\n"
            " * so without this meter a slow attempt would look costless. */\n");
        pcrec_sb_cmt_close(c);
        pcrec_sb_printf(c,
            "#define %s_CHARGE_WORK(n_) do {                                    \\\n"
            "        ptrdiff_t nw_ = (ptrdiff_t)(n_);                     \\\n"
            "        if (nw_ > 0) {                                       \\\n"
            "            run->work_left -= (long long)nw_;                       \\\n"
            "            if (run->work_left < 0) return %s_R_WORK;               \\\n"
            "        }                                                    \\\n"
            "    } while (0)\n\n",
            v->up, v->up);
    }

    /* [M4.6d] THE TWO MRL FORMS, as macros rather than inline expressions.
     * Two reasons, and the second is the one that matters: the emitted C is
     * smaller (the design measured +3.2% with the expressions written out at
     * every site), and a structural check has ONE token to look for when it
     * asks whether the optimization is present in an artifact.
     *
     * `<prefix>_ceil` is the match function's ceiling parameter (see its
     * definition below) and `p_` the position under test. `MRL_CAP` is
     * defined only where `MRL_SHORT` is false: it subtracts, so its result is
     * meaningful exactly where the guard has already established that the
     * subtraction does not underflow. Every call site pairs them.
     *
     * THE ROUNDING IS THE WHOLE OF `MRL_CAP`. `w_` is the cursor's stride, so
     * the integer division floors the cap onto `p_ + w_*k` — a position the
     * span loop can actually occupy. Without it the cap lands between two
     * iteration boundaries and poisons the entire retreat chain below it,
     * which R26 E1 measured as 5 of 8 subjects answered `nomatch` where both
     * pcrec-unpruned and python match. At `w_ == 1` the division is the
     * identity and gcc removes it. */
    if (v->nclamp > 0) {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* MINIMUM-REMAINING-LENGTH pruning. At each point the compiler\n"
            " * knows the fewest bytes any successful continuation must still\n"
            " * consume. If fewer than that remain before the window ends, this\n"
            " * position cannot lead to a match and the program fails now\n"
            " * instead of exploring from it. _CLAMP_SPAN is the same fact used\n"
            " * to SHORTEN a scan rather than abandon it, rounded down to a\n"
            " * whole number of iterations so the cursor stays on a position\n"
            " * the loop could actually have stopped at. */\n");
        pcrec_sb_cmt_close(c);
        pcrec_sb_printf(c,
            "#define %s_PRUNE_TOO_SHORT(p_, mr_) \\\n"
            "    ((%s_window_end) < (size_t)(mr_) || (%s_window_end) - (size_t)(mr_) < (p_))\n"
            "#define %s_PRUNE_CLAMP_SPAN(p_, mr_, w_) \\\n"
            "    ((p_) + (size_t)(w_) * (((%s_window_end) - (size_t)(mr_) - (p_)) / (size_t)(w_)))\n\n",
            v->up, v->p, v->p, v->up, v->p);
    }

    if (!v->tracing) {
        pcrec_sb_printf(c,
            "#define %s_TRAIL(slot_) do {                                  \\\n"
            "        if (run->trail_depth >= run->trail_cap) return %s_R_FRAMES;    \\\n"
            "        run->trail[run->trail_depth].slot_index = (unsigned)(slot_);               \\\n"
            "        run->trail[run->trail_depth].saved_value = slot_values[(slot_)];                       \\\n"
            "        run->trail_depth++;                                             \\\n"
            "    } while (0)\n"
            "#define %s_SET(slot_, v_) do {                                \\\n"
            "        %s_TRAIL(slot_); slot_values[(slot_)] = (v_);                 \\\n"
            "    } while (0)\n"
            "#define %s_PUSH(lbl_, p_) do {                                \\\n"
            "        if (run->resume_depth >= run->resume_cap) return %s_R_FRAMES;       \\\n"
            "        run->resume_stack[run->resume_depth].resume_label = (lbl_);                             \\\n"
            "        run->resume_stack[run->resume_depth].resume_position = (p_);                             \\\n"
            "        run->resume_stack[run->resume_depth].trail_mark = run->trail_depth;                          \\\n"
            "%s"
            "        run->resume_depth++;                                             \\\n"
            "    } while (0)\n"
            /* [ENG-BREP] the possessive CUT. No trail rewind, deliberately —
             * see vm_cut()'s comment: the frames are dead, the capture writes
             * they would have rewound are not. */
            "#define %s_CUT(slot_) do {                                   \\\n"
            "        run->resume_depth = (size_t)slot_values[(slot_)];                      \\\n"
            "    } while (0)\n\n",
            v->up, v->up, v->up, v->up, v->up, v->up,
            v->has_linked_calls ? "        run->resume_stack[run->resume_depth]"
                          ".call_top = run->call_top;                      \\\n"
                        : "",
            v->up);
    } else {
        /* The traced forms. Same mechanism, same order of operations, one
         * fprintf each — deliberately NOT a separate implementation: a traced
         * run that took a different path from the untraced one would be a
         * debugging tool that lies, which is worse than none. */
        pcrec_sb_printf(c,
            "#define %s_TRAIL(slot_) do {                                  \\\n"
            "        if (run->trail_depth >= run->trail_cap) return %s_R_FRAMES;    \\\n"
            "        run->trail[run->trail_depth].slot_index = (unsigned)(slot_);               \\\n"
            "        run->trail[run->trail_depth].saved_value = slot_values[(slot_)];                       \\\n"
            "        run->trail_depth++;                                             \\\n"
            "    } while (0)\n"
            "#define %s_SET(slot_, v_) do {                                \\\n"
            "        fprintf(stderr, \"[%s] set   slot_values[%%d] %%td -> %%td\\n\",  \\\n"
            "                (int)(slot_), slot_values[(slot_)], (ptrdiff_t)(v_));  \\\n"
            "        %s_TRAIL(slot_); slot_values[(slot_)] = (v_);                 \\\n"
            "    } while (0)\n"
            "#define %s_PUSH(id_, lbl_, p_) do {                           \\\n"
            "        if (run->resume_depth >= run->resume_cap) return %s_R_FRAMES;       \\\n"
            "        run->resume_stack[run->resume_depth].resume_label = (lbl_);                             \\\n"
            "        run->resume_stack[run->resume_depth].resume_position = (p_);                             \\\n"
            "        run->resume_stack[run->resume_depth].trail_mark = run->trail_depth;                          \\\n"
            "%s"
            "        run->resume_stack[run->resume_depth].id = (id_);                             \\\n"
            "        fprintf(stderr, \"[%s] push  #%%zu resume L%%d at scan_position %%zu"
                        " (trail %%zu)\\n\",                                 \\\n"
            "                run->resume_depth, (id_), (size_t)(p_), run->trail_depth);         \\\n"
            "        run->resume_depth++;                                             \\\n"
            "    } while (0)\n"
            "#define %s_CUT(slot_) do {                                   \\\n"
            "        fprintf(stderr, \"[%s] cut   %%zu -> %%td frame(subject)\\n\",   \\\n"
            "                run->resume_depth, slot_values[(slot_)]);                        \\\n"
            "        run->resume_depth = (size_t)slot_values[(slot_)];                      \\\n"
            "    } while (0)\n\n",
            v->up, v->up, v->up, v->p, v->up, v->up, v->up,
            v->has_linked_calls ? "        run->resume_stack[run->resume_depth]"
                          ".call_top = run->call_top;                      \\\n"
                        : "",
            v->p, v->up, v->p);
    }

    /* [DD-14 wave B+C] `RX_CALL` — `RX_PUSH` with a RETURN LABEL and one more
     * line (design §5.1). Emitted only on a call-bearing artifact.
     *
     * A CALL FRAME'S `resume_label` IS THE FAIL LABEL ITSELF, and that is not
     * a placeholder: when the frames inside a call are exhausted the call has
     * no alternatives of its own, so popping it must continue failing. Making
     * it `&&<prefix>_fail` means the fail label needs NO knowledge of frame
     * kinds and no branch — its one added line runs for every frame and is
     * correct for both. The cost is one extra backtrack step per abandoned
     * call, charged where the budget is already charged; §3.2 MEASURED PCRE2
     * doing TWICE the backtracks of an inlined control over 1..8 call sites,
     * which is the same order of overhead.
     *
     * THE FRAME IS NOT POPPED BY THE RETURN (§5.1), which is the whole point:
     * §3.2 measured the call BACKTRACKABLE, so the callee's choice points must
     * survive the return and so must the label they will come back through.
     *
     * ONE CAPACITY TEST, NOT TWO (D71.1). The design's §5.6 has a second
     * counter against `RX_CALL_DEPTH` answering `PCREC_ERR_RECURSE`; the
     * ruling keeps the CODE reserved and moves the COUNTER to a diagnostic
     * generation axis, so a deep call exhausts the ordinary frame capacity and
     * answers `PCREC_ERR_FRAMES`. "Rebuild with the diagnostic axis to learn
     * which bound" is the documented story. */
    if (v->has_linked_calls) {
        if (!v->tracing) {
            pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
            pcrec_sb_puts(c,
                "/* A subroutine call: a resume frame that also carries the\n"
                " * label to come back to. It is NOT popped by the return --\n"
                " * the callee's choice points stay live across it, so a later\n"
                " * failure can retreat back INTO the call. */\n");
            pcrec_sb_cmt_close(c);
            pcrec_sb_printf(c,
                "#define %s_CALL(ret_, p_) do {                               \\\n"
                "        if (run->resume_depth >= run->resume_cap) return %s_R_FRAMES; \\\n"
                "        run->resume_stack[run->resume_depth].resume_label = &&%s_fail;   \\\n"
                "        run->resume_stack[run->resume_depth].resume_position = (p_);     \\\n"
                "        run->resume_stack[run->resume_depth].trail_mark = run->trail_depth; \\\n"
                "        run->resume_stack[run->resume_depth].call_top = run->call_top;   \\\n"
                "        run->resume_stack[run->resume_depth].call_ret = (ret_);          \\\n"
                "        run->call_top = run->resume_depth;                               \\\n"
                "        run->resume_depth++;                                             \\\n"
                "    } while (0)\n\n",
                v->up, v->up, v->p);
        } else
            pcrec_sb_printf(c,
                "#define %s_CALL(ret_, p_) do {                               \\\n"
                "        if (run->resume_depth >= run->resume_cap) return %s_R_FRAMES; \\\n"
                "        run->resume_stack[run->resume_depth].resume_label = &&%s_fail;   \\\n"
                "        run->resume_stack[run->resume_depth].resume_position = (p_);     \\\n"
                "        run->resume_stack[run->resume_depth].trail_mark = run->trail_depth; \\\n"
                "        run->resume_stack[run->resume_depth].call_top = run->call_top;   \\\n"
                "        run->resume_stack[run->resume_depth].call_ret = (ret_);          \\\n"
                "        run->resume_stack[run->resume_depth].id = -1;                    \\\n"
                "        fprintf(stderr, \"[%s] call  #%%zu at scan_position %%zu"
                            " (trail %%zu)\\n\",                              \\\n"
                "                run->resume_depth, (size_t)(p_), run->trail_depth);      \\\n"
                "        run->call_top = run->resume_depth;                               \\\n"
                "        run->resume_depth++;                                             \\\n"
                "    } while (0)\n\n",
                v->up, v->up, v->p, v->p);
    }
}

/* Writes the MATCHER ITSELF: the per-search and per-attempt resets, the
 * storage wiring, the class bitmaps, the prefilter, `<prefix>_match_anchored`
 * with the program body spliced in from the scratch buffer, the fail label
 * and its pop-and-resume dispatch, the capture copy-out, and
 * `<prefix>_search` with its start-position guard, root-width check, MRL
 * ceiling and retry advance.
 *
 * This is where the section boundary above it pays: everything here emits
 * code that RUNS, expressed in the macros and types `vm_emit_storage` just
 * declared, so a reader following one runtime path never leaves this
 * function.
 *
 * PUBLISHES one fact: `v->emitted_prefilter`, which the listing reports.
 * READS the entry rung for the two attribute strings (`en->ai` on the thin
 * helpers, `en->ai_body` on the matcher — THIS is the function the size term
 * prices) and `v->has_push` for whether the fail label needs a dispatch at
 * all.
 *
 * THE INVARIANT A CALLER MUST NOT BREAK: after `vm_emit_storage`, and before
 * `vm_emit_entries`, whose six entries all delegate into what is written
 * here. */
/* Emit the assignment that gives expansion slot `slot` its resolved span,
 * given `raw_p`/`raw_len` already filled for every NAME.
 *
 * THE FIVE OPERATORS ARE FOUR SHAPES, because the COLON is not part of an
 * operator's identity (variables_common.md §2.2) — it only decides whether
 * EMPTY counts as unset, which is one extra conjunct in the test:
 *
 *     ${v}        the value; REFUSE the call when it is unset
 *     ${v-w}      the word when unset;            ${v:-w} also when empty
 *     ${v+w}      the word when SET;              ${v:+w} only when non-empty
 *     ${v:?w}     REFUSE the call, naming `w`, when unset or empty
 *
 * THE WORD IS A COMPILE-TIME LITERAL OR ONE NESTED SLOT, and nothing else —
 * see `vm_emit_vars_resolve`'s own header for the refusal that makes that
 * true and why the MVP draws the line there. */
static void vm_var_emit_eval(Vm *v, StrBuf *c, int slot, const VarExp *x,
                             int nameidx)
{
    /* `${v:+w}` is the one operator whose SET arm is the word and whose unset
     * arm is EMPTY rather than the value, so it is written out separately
     * rather than folded into the others with a flag. */
    const char *test = x->colon
        ? pcrec_sb_fragf(&v->cx->arena,
                         "raw_p[%d] == NULL || raw_len[%d] == 0", nameidx, nameidx)
        : pcrec_sb_fragf(&v->cx->arena, "raw_p[%d] == NULL", nameidx);

    switch (x->op) {
    case VXOP_NONE:
        pcrec_sb_printf(c,
            "    if (raw_p[%d] == NULL) return PCREC_ERR_UNSET_VAR;\n"
            "    run->var_value[%d]  = raw_p[%d];\n"
            "    run->var_length[%d] = raw_len[%d];\n",
            nameidx, slot, nameidx, slot, nameidx);
        return;
    case VXOP_REQUIRE:
        pcrec_sb_printf(c,
            "    if (%s) return PCREC_ERR_UNSET_VAR;\n"
            "    run->var_value[%d]  = raw_p[%d];\n"
            "    run->var_length[%d] = raw_len[%d];\n",
            test, slot, nameidx, slot, nameidx);
        return;
    case VXOP_DEFAULT:
    case VXOP_ALT:
        break;
    }

    /* The word's own span: a compile-time literal, or a nested slot. */
    const char *wp, *wl;
    if (x->nword == 1 && x->word[0].nest) {
        int ns = -1;
        for (unsigned i = 0; i < v->cx->n_var_exps; i++)
            if (v->cx->var_exps[i] == x->word[0].nest) { ns = (int)i; break; }
        if (ns < 0)
            pcrec_ctx_fail(v->cx, x->at,
                     "internal error: a nested ${...} expansion has no "
                     "resolved slot");
        wp = pcrec_sb_fragf(&v->cx->arena, "run->var_value[%d]", ns);
        wl = pcrec_sb_fragf(&v->cx->arena, "run->var_length[%d]", ns);
    } else {
        StrBuf lit = pcrec_sb_scratch(&v->cx->arena);
        size_t total = 0;
        for (size_t i = 0; i < x->nword; i++) {
            pcrec_sb_ctext(&lit, x->word[i].lit, x->word[i].litlen, PCREC_CTEXT_STRING);
            total += x->word[i].litlen;
        }
        wp = pcrec_sb_fragf(&v->cx->arena, "(const unsigned char *)\"%s\"",
                            lit.p ? lit.p : "");
        wl = pcrec_sb_fragf(&v->cx->arena, "%zu", total);
        pcrec_sb_free(&lit);
    }

    if (x->op == VXOP_DEFAULT)
        pcrec_sb_printf(c,
            "    if (%s) {\n"
            "        run->var_value[%d]  = %s;\n"
            "        run->var_length[%d] = %s;\n"
            "    } else {\n"
            "        run->var_value[%d]  = raw_p[%d];\n"
            "        run->var_length[%d] = raw_len[%d];\n"
            "    }\n",
            test, slot, wp, slot, wl, slot, nameidx, slot, nameidx);
    else
        pcrec_sb_printf(c,
            "    if (%s) {\n"
            "        run->var_value[%d]  = (const unsigned char *)\"\";\n"
            "        run->var_length[%d] = 0;\n"
            "    } else {\n"
            "        run->var_value[%d]  = %s;\n"
            "        run->var_length[%d] = %s;\n"
            "    }\n",
            test, slot, slot, slot, wp, slot, wl);
}

/* THE ONCE-PER-CALL VARIABLE RESOLUTION — the EXPANSION half of
 * `variables_common.md` §5, emitted as C because it needs the caller's
 * environment and that arrives at match time.
 *
 * WHAT IT DOES, in order. (1) Scan the caller's `rx_var[]` array ONCE per
 * NAME this artifact mentions — equal length then `memcmp`, FIRST MATCH WINS
 * on a duplicate, an unknown name IGNORED, an absent name UNSET. (2) Evaluate
 * each distinct EXPANSION in slot order, which is bottom-up by construction
 * (`pcrec_vars_resolve` interns a nested expansion before its container), so
 * a nested slot is always already resolved when the slot that reads it is
 * evaluated — no dependency analysis in the emitter and none in the artifact.
 * (3) Under a multi-byte encoding, validate every resolved span.
 *
 * WHY HERE AND NOT PER POSITION. D23 MEASURED a run-time fold indirection at
 * 26% on a pattern containing no letters, and that was a PER-POSITION
 * indirection. This is a per-CALL one over one to three short names, upstream
 * of the scan; the match loop itself reads a compile-time-indexed local.
 *
 * WHAT THE MVP REFUSES, stated here because the refusal is this function's
 * and not the grammar's: an operator WORD that MIXES literal text with a
 * nested `${...}`, or nests two of them. Such a word would have to be
 * CONCATENATED at run time into storage whose size is not known until the
 * call, and sizing that buffer is a question `variables_common.md` does not
 * rule and the MVP does not need — `${a:-${b}}`, the fallback chain §1.7
 * calls "the useful case and the only one with a real customer", is a single
 * nested expansion and is supported. The GRAMMAR accepts the mixed form
 * (src/core/varexp.c parses it, and the replacement-side consumer will be
 * able to render it, since it writes into an output buffer already); this
 * CONSUMER refuses it by name. Re-open condition: a caller who wants it, or
 * the replacement side landing and making the buffer question answered
 * anyway. */
static void vm_emit_vars_resolve(Vm *v, const VmEntry *en)
{
    Ctx *cx = v->cx;
    StrBuf *c = &cx->job->csb;

    if (cx->n_var_exps == 0) return;

    /* The refusal above, checked before a byte is emitted so it names the
     * expansion rather than failing somewhere in the middle of one. */
    for (unsigned i = 0; i < cx->n_var_exps; i++) {
        const VarExp *x = cx->var_exps[i];
        bool nested = false;
        for (size_t k = 0; k < x->nword; k++) if (x->word[k].nest) nested = true;
        if (nested && x->nword != 1)
            pcrec_ctx_fail(cx, x->at,
                     "a ${...} default that MIXES literal text with a nested "
                     "${...} (or nests two of them) is not supported in a "
                     "pattern: it would have to be assembled at match time. "
                     "Write the whole default as one nested reference "
                     "(${a:-${b}}) or as literal text");
    }

    /* The artifact's own NAME table. `rx_info.vars` points at this same
     * array, so the caller-facing table and the resolver's own are ONE
     * derivation rather than two that could disagree. */
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* The variable NAMES this pattern mentions, in first-mention order.\n"
        " * rx_info.vars points here, so a caller reading the table and this\n"
        " * artifact resolving against it see one list. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c, "static const char *const %s_var_names[%s_NVARS] = {\n",
                    v->p, v->up);
    for (unsigned i = 0; i < cx->n_vars; i++)
        pcrec_sb_printf(c, "    \"%s\",\n", cx->var_names[i]);
    pcrec_sb_puts(c, "};\n\n");

    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* Resolve this call's variables ONCE, before the match begins.\n"
        " * Returns 0, or PCREC_ERR_UNSET_VAR when a reference that requires a\n"
        " * value did not get one (or, under a multi-byte encoding, got one\n"
        " * that is not well formed). A refusal means NOTHING WAS ATTEMPTED\n"
        " * and caps is untouched -- PCREC_ERR_STARTPOS's class. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "static %sptrdiff_t %s_vars_resolve(const rx_ctx *ctx, %s_run_state *run)\n"
        "{\n"
        "    const unsigned char *raw_p[%s_NVARS];\n"
        "    size_t raw_len[%s_NVARS];\n"
        "    size_t i, k;\n"
        "\n"
        "    for (i = 0; i < %s_NVARS; i++) {\n"
        "        raw_p[i] = NULL; raw_len[i] = 0;\n"
        "        for (k = 0; k < ctx->nvars; k++) {\n"
        "            const rx_var *cv = &ctx->vars[k];\n"
        "            size_t nl;\n"
        "            if (cv->name == NULL) continue;\n"
        "            nl = strlen(%s_var_names[i]);\n"
        "            if (strlen(cv->name) != nl) continue;\n"
        "            if (memcmp(cv->name, %s_var_names[i], nl) != 0) continue;\n"
        "            raw_p[i] = cv->p; raw_len[i] = cv->len;\n"
        "            break;   /* FIRST match wins on a duplicate name */\n"
        "        }\n"
        "    }\n"
        /* [VAR] `(void)`, and it is NOT decoration. An expansion set may read
         * only the POINTERS — `${v+w}` tests `raw_p[i] == NULL` and answers
         * with the word or with nothing, never with the value — so `raw_len`
         * is written and never read, which `-Wunused-but-set-variable` under
         * the harness's own `-Werror` GENCFLAGS rejects. Found by the corpus
         * on its first run, K28's class exactly: a warning no ANSWER check
         * can see. Spelled for BOTH arrays rather than only the one that
         * failed, because the mirror shape (`${v:-w}` with an always-taken
         * word) makes `raw_p` write-only by the same argument, and the
         * emitted `_match_anchored` two screens down already carries this
         * idiom for its own three. */
        "    (void)raw_p; (void)raw_len;\n",
        en->ai, v->p, v->p, v->up, v->up, v->up, v->p, v->p);

    size_t name_probes = 0;
    for (unsigned i = 0; i < cx->n_var_exps; i++) {
        const VarExp *x = cx->var_exps[i];
        const size_t nameidx = pcrec_names_get(&cx->var_name_at, x->name,
                                               strlen(x->name), &name_probes);
        if (nameidx == SIZE_MAX)
            pcrec_ctx_fail(cx, x->at,
                     "internal error: a ${...} selector has no resolved name "
                     "slot");
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        /* The render carries the pattern's own ${...} word bytes; it is the
         * intern key, rendered once (Ctx.var_exp_keys). */
        const char *vr = cx->var_exp_keys[i];
        pcrec_sb_puts(c, "    /* ");
        pcrec_sb_ctext(c, (const unsigned char *)vr, strlen(vr), PCREC_CTEXT_COMMENT);
        pcrec_sb_puts(c, " */\n");
        pcrec_sb_cmt_close(c);
        vm_var_emit_eval(v, c, (int)i, x, (int)nameidx);
    }

    /* [VAR] THE WELL-FORMEDNESS REFUSAL (variables_common.md §2.1), and it is
     * HERE rather than in the seam entry because the seam's return space is
     * two-valued by sign and has no third value for "refuse" — which is the
     * D6 panel's MECH-M4. It runs over the RESOLVED span, so a default WORD's
     * own bytes are validated on exactly the same terms as a caller's value,
     * with no second mechanism and no compile-time special case.
     *
     * UNDER `byte` THERE IS NOTHING TO CHECK and nothing is emitted, which is
     * why this is a per-ENCODING question asked through the backend's own
     * guard text rather than an `if (encoding == utf8)` here — DD-12 (7). */
    /* The BIT was set in the plan phase (see its own comment there); this
     * asks the same question again only to decide whether to WRITE the calls,
     * which is the same split `pcrec_emit_req_byte_check` and its stamps
     * already have. */
    if (pcrec_enc_has_entry(pcrec_enc_by_id(cx->opt->encoding),
                            PCREC_ENCE_VAR_VALID)) {
        for (unsigned i = 0; i < cx->n_var_exps; i++) {
            pcrec_sb_puts(c, "    if (!");
            pcrec_entry_call_name(v->cx, c, PCREC_ENTRY_VAR_VALID);   /* the static twin, [FINDALL-NEXT] */
            pcrec_sb_printf(c,
                "(run->var_value[%u], run->var_length[%u]))\n"
                "        return PCREC_ERR_UNSET_VAR;\n", i, i);
        }
    }

    pcrec_sb_puts(c, "    return 0;\n}\n\n");
    pcrec_walk_trace("varsel", (int)cx->n_var_exps, (long long)name_probes);
}

/* The ONE LINE that turns `<prefix>_vars_resolve` on at a call site, or `""`
 * on a var-free artifact.
 *
 * THERE ARE THREE CALL SITES — `<prefix>_run`, `<prefix>_match` and
 * `<prefix>_match_caps` — and they are exactly the three places
 * `<prefix>_run_state_init` is called, which is not a coincidence: the run
 * state's lifetime IS a call, and the resolution must be per call. Spelling
 * the insert once here rather than three times is [DD-14.FB]'s own reason for
 * `<prefix>_run_state_bind` ("six copies of four assignments is exactly the
 * shape a one-site typo somebody's eye slides over").
 *
 * THE EMPTY DEFAULT IS A BYTE-IDENTITY CONTRACT, not an absence: a var-free
 * artifact emits nothing at all here, which is what makes every artifact that
 * existed before this module byte-identical apart from the shared ABI block's
 * own `abi` digit. */
static const char *vm_vars_resolve_insert(Vm *v, const char *ctxexpr)
{
    if (v->cx->n_var_exps == 0) return "";
    return pcrec_sb_fragf(&v->cx->arena,
        "    { ptrdiff_t vr = %s_vars_resolve(%s, run); if (vr) return %s; }\n",
        v->p, ctxexpr,
        /* `<prefix>_run` returns `int` and its two siblings `ptrdiff_t`; both
         * PROPAGATE the code rather than folding it into a plain no-match,
         * which is D49's rule and the shape the four give-up lines below
         * already take. */
        strcmp(ctxexpr, "&ctx") == 0 ? "(int)vr" : "vr");
}

/* [FINDALL-NEXT] `<prefix>_search_run`, the one static every search entry
 * calls: its caller-position prologue -- the range test (the body has none:
 * the iterator's step tests `lo > n` before every call), then the K50
 * boundary guard (site 1 of 3 on this engine) and the subject check -- over
 * the search loop `<prefix>__find`, which the find-all iterator runs at
 * every step with none of it (its first position is checked once, at bind).
 * The guard is HERE, at the one static every rung of the entry ladder passes
 * through, for [CC-DIFF] STEP 2's reason: the rungs delegate in opposite
 * directions, so guarding the six entries would be six copies of one test. */
static void vm_emit_search_run_prologue(Vm *v, const GenNames *g, const VmEntry *en)
{
    StrBuf *c = &v->cx->job->csb;
    /* the head, the range test and the guard are the text the loop carried
     * before the split, counted as before; the lines that are new are
     * scaffold (findall_iter.md §6.4) */
    pcrec_sb_printf(c,
        "static %sint %s_run(const unsigned char *subject, size_t subject_length,\n"
        "       size_t search_from, ptrdiff_t (*capture_spans)[2], %s_run_state *run%s)\n"
        "{\n",
        en->ai, g->searchfn, v->p, pcrec_vars_param_text(v->cx));
    pcrec_sb_puts(c, "    if (search_from > subject_length) return 0;\n");
    pcrec_emit_startpos_guard(v->cx, c, "    ", "search_from", "subject",
                              "subject_length", false);
    pcrec_sb_scaffold_open(c);
    pcrec_sb_printf(c,
        "    return %s__find(subject, subject_length, search_from, capture_spans, run%s);\n"
        "}\n\n", v->p, pcrec_vars_arg_text(v->cx));
    pcrec_sb_scaffold_close(c);
}

/* WHAT A VM-FREE SEARCH LEAVES UNCALLED. Every other VM artifact calls the
 * three helpers below from its search loop. A split has no loop, so where a
 * request keeps no match-here entry (a compound's part, `[EMIT-ENTRIES]`) each
 * of them may have no caller, and a static function nobody calls is a warning
 * in the caller's build. The iterator's guarded retry is an attempt of its own,
 * on its own copy of the body. */
static bool vm_retry_attempts(Ctx *cx)
{
    return pcrec_entry_emitted(cx, PCREC_ENTRY_NEXT) &&
           (pcrec_iter_retry_of(cx)->needs & PCREC_ITER_NEEDS_GUARDED) != 0;
}

/* `<prefix>_match_anchored`: not called, it is written `unused` (the request is
 * known only here, after the program and what it reads were settled). */
static bool vm_body_called(Ctx *cx)
{
    return !pcrec_fit_split(&cx->job->fit) ||
           pcrec_entry_emitted(cx, PCREC_ENTRY_MATCH_RUN) ||
           pcrec_entry_emitted(cx, PCREC_ENTRY_MATCH_CAPS_RUN);
}

/* `<prefix>_run_state_init`: not called, it is not written. */
static bool vm_makes_attempts(Ctx *cx)
{
    return vm_body_called(cx) || vm_retry_attempts(cx);
}

/* `<prefix>_report_captures`: not called, it is not written. */
static bool vm_reports_captures(Ctx *cx)
{
    return !pcrec_fit_split(&cx->job->fit) ||
           pcrec_entry_emitted(cx, PCREC_ENTRY_MATCH_CAPS_RUN) || vm_retry_attempts(cx);
}

/* [ENG-TDFA] U4d THE VM-FREE SEARCH: a split's search body, in the place and
 * under the name of the search loop (`<prefix>__find` where the iterator needs
 * it, else the `_run` static with the caller-position prologue). The DFA body
 * `prefn` answers whole: it runs every check of its own, writes the match and
 * its groups on success and nothing otherwise, and cannot give up. The run
 * state is taken because the entries and the iterator hand it over; nothing
 * reads it, so a caller's `_in` buffers are not touched.
 * (docs/design/dfa_engine/fixcap_design.md section 4.2). */
static void vm_emit_vm_free_search(Vm *v, const GenNames *g, const VmEntry *en,
                                   const char *prefn)
{
    Ctx *cx = v->cx;
    StrBuf *c = &cx->job->csb;
    const bool find = pcrec_entry_emitted(cx, PCREC_ENTRY_FIND);
    /* read off the machine, never off who finishes the search */
    if (!pcrec_scan_says(cx, SCAN_ASK_SPLIT_SEARCH))
        pcrec_ctx_fail(cx, 0, "internal error: a search with no VM behind it runs a scan "
                       "that accepts more than the pattern");
    pcrec_sb_printf(c,
        "static %sint %s%s(const unsigned char *subject, size_t subject_length,\n"
        "       size_t search_from, ptrdiff_t (*capture_spans)[2], %s_run_state *run%s)\n"
        "{\n",
        pcrec_attr_text(PCREC_ATTR_INLINE), find ? v->p : g->searchfn, find ? "__find" : "_run",
        v->p, pcrec_vars_param_text(cx));
    if (!find) {
        pcrec_sb_puts(c, "    if (search_from > subject_length) return 0;\n");
        pcrec_emit_startpos_guard(cx, c, "    ", "search_from", "subject",
                                  "subject_length", false);
    }
    pcrec_sb_printf(c,
        "    (void)run;\n"
        "    return %s(subject, subject_length, search_from, capture_spans);\n"
        "}\n\n", prefn);
    if (find) vm_emit_search_run_prologue(v, g, en);
}

/* Writes `<prefix>_trail_compact`, which shortens the trail by dropping the
 * entries no unwind can ever read back, with the checkpoint macro
 * `<PREFIX>_TRAIL_CHECK` that calls it and the floor function
 * `<prefix>_trail_gc_floor` that `<prefix>_run_state_bind` sets the run's
 * first trigger from (K134, D183).
 *
 * TRAIL-SEG (docs/design/backtracking_vm/engine_m4.md §2.4a). The live frames' `trail_mark`s
 * cut the trail into segments. An unwind to a live frame restores every
 * entry above its mark newest-first, so for each slot the OLDEST entry above
 * the mark is the value that survives; within one segment every later entry
 * for a slot the segment already holds is never the survivor of any unwind,
 * and dropping it changes no answer. A cut frame is not a boundary (RX_CUT
 * lowers `resume_depth` and leaves the trail, CUT-INV), so a cut merges its
 * segment into the surviving frame's, which is what makes the dropped entries
 * appear: a possessive loop's passes leave their writes in one segment.
 * Nothing is ever REWOUND here, no slot value changes, and CUT-INV holds.
 * Compacting only the segments above some frame is just as sound: the
 * entries and marks below it stay as they are.
 *
 * THE CALL SNAPSHOT STAYS WHERE THE RETURN READS IT. A linked call's return
 * reads `trail[resume_stack[call_top].trail_mark + j]` (`vm_region`). The
 * call frame is live while its activation is, its |W| parked entries are the
 * first entries of its segment and name distinct slots, so each is the
 * oldest for its slot and is kept; order is kept and the frame's mark moves
 * with them, so they stay at `mark + j`.
 *
 * WHERE IT RUNS: AT CHECKPOINTS, NEVER AT THE TRAIL WRITE. A compaction that
 * can run inside `<PREFIX>_TRAIL` makes every trail write a point where the
 * depth may change and rejoin, and gcc then reloads the depth and rebuilds
 * the address at every write (+5-13% instructions measured, lane trailgc).
 * The trail only grows without bound around a CYCLE of the program, so the
 * check goes on the edges that close cycles instead: `vm_goto` puts it on
 * every jump back to a label written earlier with a trail write written
 * since, and `vm_region` on every return (a return is the one backward edge
 * that is not a goto). Every cycle of the emitted program has an edge that
 * goes back in the text, and for each trail write on a cycle one such edge
 * jumps from at or after the write to at or before it, so it carries a
 * checkpoint: no cycle writes the trail without passing one. A resume
 * after a backtrack restores the depth the frame's push saw, so it adds no
 * growth of its own. Between two checkpoints a run therefore executes each
 * `<PREFIX>_SET` site at most once: `nset`, the site count, bounds what the
 * trail can grow between them (the MARGIN).
 *
 * THE TRIGGER. A checkpoint compacts when the depth is past the trigger, a
 * local of the matcher (a compare against a register; as a run-state field
 * read at every check it cost a load and ~1% more), started by the
 * `noinline` `<prefix>_trail_gc_start`. Each attempt starts it at the run's
 * FLOOR, `cap - margin` (at least `cap / 2`), so the next
 * stretch still fits after a compaction there. A compaction that keeps `w`
 * entries leaves the trigger at the floor if at least a quarter of the
 * capacity is left below it (`w + cap / 4 <= floor`), so the next
 * compaction waits for at least a quarter of the capacity in fresh writes.
 * Otherwise it returns never (`(size_t)-1`) and checkpoints stop compacting
 * for the attempt; the run then ends or reaches the trail write's own
 * `return <PREFIX>_R_FRAMES`, as it always could, and a stretch between
 * checkpoints longer than the room left ends the same way. That stop is
 * decided by one sample of a depth that rises and falls, so the trail
 * capacities a pattern answers at need not be one interval (review
 * 2026-10-29-r2 F2; a re-arming trigger `max(floor, w + cap / 4)` was
 * tried by lane trailgc3 and left holes too, while moving the specimen's
 * boundary off `4n + 17`).
 * No run gives up that the plain trail answered, and no answer changes:
 * every dropped entry is one no unwind reads. The FAST TIER's floor is
 * never (`(size_t)-1`, `fwd_own` in emit_comb.c): its FRAMES give-up
 * escalates to the deep tier, which re-runs the match from scratch, so a
 * compaction there only spends work before the same escalation (review
 * 2026-10-29-r2 F5: +15-20% instructions on short default-entry calls).
 *
 * THE WORK, BOUNDED BY THE WRITES THAT PAY FOR IT. One compaction reads the
 * trail from the start of the lowest segment it visits, clears the byte map
 * through the entries it keeps, and moves the marks of at most `cap` live
 * frames, the topmost (review 2026-10-29-r2 F1: walking every live frame
 * made `_in` with frames >> trail quadratic). That is at most 3 * cap entry
 * and frame visits, plus zeroing the NSLOTS-byte map. The first compaction
 * of an attempt runs past the floor, so the attempt (which starts at depth
 * 0) has made more than cap / 2 writes; each later one runs past the floor
 * again after a compaction that left it at least `w + cap / 4`, so more
 * than cap / 4 writes came since the last. For a
 * capacity of at least 4 that is at most 12 visits per trail write plus
 * 4 * NSLOTS / cap map bytes. The floor's `cap / 2` clamp is DERIVED from
 * this, not measured: it is what pays for the first compaction's frame walk.
 * The quarter is a CHOICE: any constant share is O(1) per write, and a
 * quarter below a floor that sits a margin lower keeps at least the reach
 * of lane trailgc's at-the-write form, which used a half (lane trailgc2's
 * nest-brace depths).
 *
 * Emitted only on an artifact with a checkpoint (`ncheck`, which is known
 * here: the program is already in the scratch buffer), so a program that
 * writes the trail on no cycle keeps its bytes. */
static void vm_emit_trail_compact(Vm *v)
{
    StrBuf *c = &v->cx->job->csb;
    if (!v->ncheck) return;
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* Where a run's checkpoints start compacting the trail: the capacity\n"
        " * less the most trail writes a run can make between two checkpoints\n"
        " * (one per write site), so compaction runs before the trail fills,\n"
        " * but never on a trail less than half full, so the writes that got\n"
        " * the trail there pay for the first compaction. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "static size_t %s_trail_gc_floor(size_t cap)\n"
        "{\n"
        "    const size_t margin = %lld;\n"
        "    return cap - (margin < cap / 2 ? margin : cap / 2);\n"
        "}\n\n",
        v->p, v->nset);
    /* `noinline` is MEASURED, not principled: with the trigger started from
     * a plain load of the run's floor, gcc 15 -O2 allocated the cscan
     * matcher's loops differently and the checkpoints cost +4.1%
     * instructions on a 19-byte cscan segment via `_in` against +0.9%
     * through this opaque call (lane trailgc3; lane trailgc2 measured the
     * same effect, 3.8% against 1.1-2.1%, with the floor inlined). */
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c, "/* The trigger an attempt's checkpoints start at: the run's floor. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "static %ssize_t %s_trail_gc_start(const %s_run_state *run)\n"
        "{\n"
        "    return run->trail_gc_floor;\n"
        "}\n\n",
        pcrec_attr_text(PCREC_ATTR_NOINLINE), v->p, v->p);
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* Make room on the trail. Between two live resume frames only the\n"
        " * OLDEST entry for each slot is ever restored (an unwind applies\n"
        " * them newest-first), so every later entry for the same slot there\n"
        " * is dropped and each frame's mark moves down with the entries.\n"
        " * Only the segments of the topmost `cap` frames are visited; the\n"
        " * ones below stay as they are. Order is kept, so a call frame's\n"
        " * parked values stay at trail_mark + j. Nothing is rewound and no\n"
        " * slot changes. Returns the next trigger: the floor again if a\n"
        " * quarter of the trail is left below it, so the work is at most 12\n"
        " * visits per trail write, else never for this attempt (a trail that\n"
        " * then fills gives up at the write as it always did). Called\n"
        " * only from the checkpoints on the program's loops and returns,\n"
        " * never from the trail write. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "static %ssize_t %s_trail_compact(%s_run_state *run)\n"
        "{\n"
        "    unsigned char seen[%s_NSLOTS] = { 0 };\n"
        "    const size_t cap = run->trail_cap, top = run->resume_depth;\n"
        "    size_t f = top > cap ? top - cap : 0, k;\n"
        "    size_t r = f > 0 ? run->resume_stack[f - 1].trail_mark : 0, w = r;\n"
        "    for (; f <= top; f++) {\n"
        "        const size_t end = f < top ? run->resume_stack[f].trail_mark\n"
        "                                   : run->trail_depth;\n"
        "        const size_t kept = w;\n"
        "        if (f > 0) run->resume_stack[f - 1].trail_mark = w;\n"
        "        for (; r < end; r++) {\n"
        "            const unsigned s = run->trail[r].slot_index;\n"
        "            if (seen[s]) continue;\n"
        "            seen[s] = 1;\n"
        "            run->trail[w++] = run->trail[r];\n"
        "        }\n"
        "        for (k = kept; k < w; k++) seen[run->trail[k].slot_index] = 0;\n"
        "    }\n"
        "    run->trail_depth = w;\n"
        "    return w + cap / 4 <= run->trail_gc_floor ? run->trail_gc_floor : (size_t)-1;\n"
        "}\n\n"
        "#define %s_TRAIL_CHECK() do {                              \\\n"
        "        if (run->trail_depth > %s_trail_gc_at)                 \\\n"
        "            %s_trail_gc_at = %s_trail_compact(run);             \\\n"
        "    } while (0)\n\n",
        pcrec_attr_text(PCREC_ATTR_COLD), v->p, v->p, v->up, v->up, v->p, v->p, v->p);
}

/* [K262] Does the search ask, before it returns a give-up, whether the rest
 * of the subject lacks something every match contains? Yes where BOTH hold:
 * an attempt can return a code below -1 (it pushes a frame, writes the trail,
 * charges work, or calls a callout), and the pattern has a needed byte or a
 * needed run. Everywhere else there is nothing to ask or nothing to ask it
 * of, and the artifact's text is what it was. Read after the program is
 * emitted (`v`'s four facts are the emitting primitives' own records). */
static bool vm_asks_absence(const Vm *v)
{
    if (!v->has_push && !v->emitted_set && v->nwork == 0 && v->cx->ncallouts == 0)
        return false;
    return pcrec_states_needed(v->cx);
}

/* [K262] Writes `<prefix>__gave_up`: the answer of a search whose attempt at
 * `from` returned `code`. A give-up becomes no match (0) where
 * `[from, n)` lacks a byte or the run every match contains; every other code,
 * a refusal below the floor included, is returned as it came.
 *
 * WHY `from`, THE ATTEMPT'S OWN START, PROVES IT. Every start before it was
 * tried and failed, or was ruled out by a scan that proves no match begins
 * there; a match from it on lies in `[from, n)` with all it contains. Two
 * facts of the statement say what "contains" covers: the set holds consumed
 * bytes only (never a lookaround's), and the run may begin in a lookbehind,
 * at most `-pcrec_run_omin` bytes before the match does, so its search begins
 * that far back. `\K` moves the reported start, not the attempt's.
 *
 * NO METHOD IS CHOSEN HERE, which is why it is no memfn site: the text runs
 * once a call, after a budget was spent, and tests every needed byte and the
 * whole stored run in one pass each: several bytes by marking what the rest of
 * the text holds (a loop per byte read the text once for each: review r384), a
 * single byte by a search that stops at its first occurrence; the run by one
 * bit a position. The pre-check in front of the scan, a speed choice, may test
 * fewer. The run's
 * exact positions are their bytes and every wider one an index into `set`
 * (256 up). */
_Static_assert(PCREC_MAX_REQ_RUN_SCAN <= 32,
               "the needed run has one bit a position in an `unsigned`");
static void vm_emit_gave_up(Vm *v, StrBuf *c)
{
    const ReqSet *set = pcrec_fact_req_set(v->cx);
    const ReqRun *run = pcrec_fact_req_whole_run(v->cx);
    const unsigned char *wide[PCREC_MAX_REQ_RUN_SCAN];
    int at[PCREC_MAX_REQ_RUN_SCAN], nwide = 0, nbyte = 0;
    const int len = run->whole_len >= 2 ? run->whole_len : 0;
    for (int i = 0; i < len; i++) {
        int t, k, w = 0;
        if (pcrec_req_cube(run->pos[i], &t, &k) && k == 0xFF) { at[i] = t; continue; }
        while (w < nwide && memcmp(wide[w], run->pos[i], 32)) w++;
        if (w == nwide) wide[nwide++] = run->pos[i];
        at[i] = 256 + w;
    }
    for (int b = 0; b < 256; b++) nbyte += (set->bits[b >> 3] >> (b & 7)) & 1;

    pcrec_sb_scaffold_open(c);
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* A search that would give up asks this first: every match contains\n"
        " * the bytes below, so where the rest of the subject lacks one the\n"
        " * answer is no match (0). Otherwise the code stands. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "static %sint %s__gave_up(const unsigned char *s, size_t n, size_t from, int code)\n"
        "{\n", pcrec_attr_text(PCREC_ATTR_COLD), v->p);
    if (nbyte) {
        const char *sep = "";
        pcrec_sb_puts(c, "    static const unsigned char need[] = { ");
        for (int b = 0; b < 256; b++)
            if ((set->bits[b >> 3] >> (b & 7)) & 1) {
                pcrec_sb_printf(c, "%s%d", sep, b);
                sep = ", ";
            }
        pcrec_sb_puts(c, " };\n");
    }
    if (len) {
        pcrec_sb_puts(c, "    static const unsigned short at[] = { ");
        for (int i = 0; i < len; i++) pcrec_sb_printf(c, "%s%d", i ? ", " : "", at[i]);
        pcrec_sb_puts(c, " };\n");
    }
    if (nwide) {
        pcrec_sb_printf(c, "    static const unsigned char set[%d][32] = {\n", nwide);
        for (int w = 0; w < nwide; w++) {
            pcrec_sb_puts(c, "        { ");
            for (int i = 0; i < 32; i++) pcrec_sb_printf(c, "%s%d", i ? "," : "", wide[w][i]);
            pcrec_sb_puts(c, " },\n");
        }
        pcrec_sb_puts(c, "    };\n");
    }
    pcrec_sb_puts(c,
        "    size_t i, k;\n");
    if (nbyte > 1) pcrec_sb_puts(c, "    unsigned char seen[256] = { 0 };\n");
    if (len) pcrec_sb_puts(c, "    unsigned mask[256] = { 0 }, held = 0;\n");
    pcrec_sb_puts(c, "    if (code < PCREC_ERR_FLOOR) return code;\n");
    if (nbyte > 1)
        pcrec_sb_puts(c,
            "    for (i = from; i < n; i++) seen[s[i]] = 1;\n"
            "    for (k = 0; k < sizeof need; k++)\n"
            "        if (!seen[need[k]]) return 0;\n");
    else if (nbyte)
        pcrec_sb_puts(c,
            "    for (k = 0; k < sizeof need; k++) {\n"
            "        for (i = from; i < n && s[i] != need[k]; i++) ;\n"
            "        if (i == n) return 0;\n"
            "    }\n");
    if (len) {
        const long long back = -pcrec_run_omin(run);
        const char *first = back > 0
            ? vm_rolef(v, "from > %lld ? from - %lld : 0", back, back) : "from";
        pcrec_sb_printf(c,
            "    for (k = 0; k < %d; k++)\n"
            "        for (i = 0; i < 256; i++)\n"
            "            if (%s) mask[i] |= 1u << k;\n"
            "    for (i = %s; i < n; i++) {\n"
            "        held = (held << 1 | 1) & mask[s[i]];   /* bit k: the run's first k + 1 end here */\n"
            "        if (held >> %d) return code;\n"
            "    }\n"
            "    return 0;\n"
            "}\n\n", len,
            nwide ? "at[k] < 256 ? i == at[k] : (set[at[k] - 256][i >> 3] >> (i & 7)) & 1"
                  : "i == at[k]", first, len - 1);
    } else
        pcrec_sb_puts(c, "    return code;\n}\n\n");
    pcrec_sb_scaffold_close(c);
}

/* [K262] Writes the search body's one exit for a code below -1, behind its
 * loop: ask `<prefix>__gave_up`. THE FAST TIER'S FRAMES IS NOT A GIVE-UP (its
 * entry runs the deep tier next, which may match), so it is handed back
 * unasked, or a search that ends normally would pay a read. The tier is known
 * by its two capacities, read here alone rather than from a flag every call
 * would store. A caller's own buffers of exactly those two sizes read as the
 * fast tier: that FRAMES stands, as it always did. */
static void vm_emit_gave_up_exit(Vm *v, const VmPlan *pl, StrBuf *c)
{
    pcrec_sb_scaffold_open(c);
    pcrec_sb_puts(c, "    if (result < -1) {\n");
    if (pl->tiered)
        pcrec_sb_printf(c,
            "        if (result == %s_R_FRAMES && run->resume_cap == %s_FAST_FRAMES\n"
            "            && run->trail_cap == %s_FAST_TRAIL%s) return PCREC_ERR_FRAMES;\n",
            v->up, v->up, v->up,
            v->cx->ncallouts > 0 ? " && !run->callee_gave_up" : "");
    pcrec_sb_printf(c,
        "        return %s__gave_up(subject, subject_length, attempt_position, (int)result);\n"
        "    }\n",
        v->p);
    pcrec_sb_scaffold_close(c);
}

static void vm_emit_search_body(Vm *v, const GenNames *g, const VmPlan *pl,
                                const VmEntry *en, const VmReseed *rs)
{
    Ctx *cx = v->cx;
    Job *job = cx->job;
    StrBuf *c = &job->csb;

    const long long work_budget = pl->caps.work_budget;
    const bool      has_budget  = pl->caps.has_budget;

    /* The per-search reset (§2.4): slot_values is initialised to UNSET ONCE per
     * SEARCH call, not per start position. On a failed attempt the trail
     * rewind to mark 0 restores every slot the attempt wrote back to UNSET by
     * construction, so the per-attempt reset is O(writes-since-attempt-start)
     * rather than O(NG) — which matters for the VM-only per-start loop, where
     * a naive memset per start position would be O(NG*n). */
    /* [DD-14.FB] (§11 items 2 and 4) THE ONE PLACE THE STORAGE IS WIRED.
     * All six entries -- three un-suffixed pointing at their own
     * `<prefix>_run_buffers` local, three `_in` pointing at the caller's --
     * go through this, so "which two pointers and which two capacities" is
     * written once. Six copies of four assignments is exactly the shape
     * sabotage row S-FB2 (frames capacity passed as the trail capacity)
     * needs in order to be a one-site typo somebody's eye slides over. */
    vm_emit_trail_compact(v);

    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* Point a run state at its working storage. Called BEFORE\n"
        " * <prefix>_run_state_init, which must not disturb these four\n"
        " * fields -- see its comment. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "static %svoid %s_run_state_bind(%s_run_state *run,\n"
        "                        void *frames, size_t nframes,\n"
        "                        void *trail, size_t ntrail)\n"
        "{\n"
        "    run->resume_stack = (%s_frame *)frames;\n"
        "    run->resume_cap   = nframes;\n"
        "    run->trail        = (%s_trail_entry *)trail;\n"
        "    run->trail_cap    = ntrail;\n",
        en->ai, v->p, v->p, v->p, v->p);
    /* [K134] the trail's compaction floor follows from the trail capacity
     * alone, so it is set where the capacity is (vm_emit_trail_compact); the
     * fast tier overrides it with never (`fwd_own`, emit_comb.c). */
    if (v->ncheck)
        pcrec_sb_printf(c, "    run->trail_gc_floor = %s_trail_gc_floor(ntrail);\n", v->p);
    pcrec_sb_puts(c, "}\n\n");

    if (vm_makes_attempts(cx)) {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* Start a fresh attempt: every group unset, nothing to undo, both\n"
            " * budgets full. THE FOUR STORAGE FIELDS ARE NOT TOUCHED HERE and\n"
            " * must never be: <prefix>_run_state_bind has already pointed them at\n"
            " * the caller's buffers or at this artifact's default, and this\n"
            " * function runs after it. Re-zeroing them would leave every buffered\n"
            " * call matching against a NULL stack or a capacity of 0\n"
            " * ([DD-14.FB] section 11 item 4, sabotage row S-FB3). */\n");
        pcrec_sb_cmt_close(c);
        pcrec_sb_printf(c,
            "static %svoid %s_run_state_init(%s_run_state *run)\n"
            "{\n"
            "    int i;\n"
            "    for (i = 0; i < %s_NSLOTS; i++) run->slot_values[i] = PCREC_UNSET;\n"
            "    run->resume_depth = 0; run->trail_depth = 0;\n",
            en->ai, v->p, v->p, v->up);
        /* [DD-14 wave B+C] §5.6 site 5a — NOT an `ERR_FLOOR` site but a MISSING
         * INITIALISER, and R34's LENS2-7 found it by noticing the design's own
         * prototype set the sentinel BY HAND in `main()`, which is exactly the
         * kind of scaffolding a prototype hides behind. Without it the very first
         * return of a search reads `resume_stack[garbage]`. */
        if (v->has_linked_calls)
            pcrec_sb_printf(c, "    run->call_top = %s_CALL_TOP_NONE;\n", v->up);
        if (has_budget) pcrec_sb_printf(c, "    run->steps_left = %s_STEP_BUDGET;\n", v->up);
        if (work_budget != PCREC_WORK_BUDGET_NONE)
            pcrec_sb_printf(c, "    run->work_left = %s_WORK_BUDGET;\n", v->up);
        if (v->cx->ncallouts > 0)
            pcrec_sb_puts(c, "    run->callee_gave_up = 0;\n");
        pcrec_sb_puts(c, "}\n\n");
    }

    /* [DD-14 wave B+C] §5.6 site 5b — the per-START-POSITION reset. It rewinds
     * the trail and zeroes `resume_depth` WITHOUT resetting the budgets,
     * deliberately (a bump-along must not buy itself a fresh allowance);
     * `call_top` joins the FIRST group, not the second, because an attempt at
     * the next start position must not inherit the previous attempt's
     * activation. */
    /* THE EMPTY DEFAULT IS A BYTE-IDENTITY CONTRACT, not an absence: an
     * artifact with no linked calls emits this insert as nothing at all, and
     * `""` is what makes that byte-identical. So this is a `const char *`
     * initialised to `""` and conditionally reassigned, never `pcrec_sb_fragf`
     * called unconditionally -- the shape lens10's charter marks JUDGED. */
    const char *reset_call_top =
        !v->has_linked_calls ? ""
        : vm_rolef(v, "    run->call_top = %s_CALL_TOP_NONE;\n", v->up);

    /* a split's search makes no attempt, so nothing moves on to the next */
    if (!pcrec_fit_split(&v->cx->job->fit)) {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* Roll the run state back to as-if-untouched WITHOUT resetting the\n"
            " * budgets, so retrying at the next starting position cannot buy\n"
            " * itself a fresh allowance. The four storage fields are untouched\n"
            " * here too, for the same reason and one step further along: a\n"
            " * bump-along to the next start position keeps the caller's buffers\n"
            " * exactly as it keeps the budgets ([DD-14.FB] section 11 item 5). */\n");
        pcrec_sb_cmt_close(c);
        pcrec_sb_printf(c,
            "static %svoid %s_reset_for_next_attempt(%s_run_state *run)\n"
            "{\n"
            "    while (run->trail_depth) { run->trail_depth--; run->slot_values[run->trail[run->trail_depth].slot_index] = run->trail[run->trail_depth].saved_value; }\n"
            "    run->resume_depth = 0;\n"
            "%s"
            "}\n\n",
            en->ai, v->p, v->p, reset_call_top);
    }

    /* ---- the class bitmaps ------------------------------------------------
     * File-scope `static const` (TS-1: all-const tables, no mutable globals),
     * named under --prefix like every other file-scope symbol this project
     * emits, and only for classes whose TEST reads one — `clsrd` is the one
     * choice both this loop and the program's reads were spelled from, so a
     * class that compiles to an inline compare (singleton, range,
     * [FORM-CHAR]'s fold pair) can never leave an unread table behind, and a
     * class whose test reads a table can never find it missing. */
    {
        bool any = false;
        const char *tab = NULL;
        /* [OPT-CLSPACK] the atom table instead of the bitmaps below, when
         * `vm_cls_tables` chose it: one shared byte->atom table, and one
         * `static inline` matcher per table-read class over it — the kit's
         * own form and emitters (clskit.c). */
        if (v->clstab.form == CLST_ATOM) {
            tab = pcrec_sb_fragf(&cx->arena, "%s_class_atoms", v->p);
            pcrec_clskit_emit_atom_table(c, tab, &v->clstab.atoms);
        }
        for (int i = 0; i < v->ncls; i++) {
            switch ((VmClsRead)v->clsrd[i]) {
            case VCR_INLINE:
                continue;
            case VCR_ATOM:
                pcrec_clskit_emit_atom(c, pcrec_sb_fragf(&cx->arena, "%s_class_atom%d", v->p, i),
                                       tab, &v->clstab.atoms, v->clsatom[i]);
                break;
            case VCR_KIT:
                /* [CLS-TREE] S2 the `byte-kit` row, size-leaning positions only */
                pcrec_clskit_emit_kit(c, &cx->arena,
                                      pcrec_sb_fragf(&cx->arena, "%s_class_kit%d", v->p, i),
                                      &v->clsch[i].kit, 0xFFu);
                break;
            case VCR_SITE:
                pcrec_sb_printf(c, "static const unsigned char %s_class_bitmap%d[32] = {", v->p, i);
                for (int j = 0; j < 32; j++) {
                    if (j % 8 == 0) pcrec_sb_puts(c, "\n   ");
                    pcrec_sb_printf(c, " %3d,", v->cls[i][j]);
                }
                pcrec_sb_puts(c, "\n};\n");
                break;
            }
            any = true;
        }
        if (any) pcrec_sb_puts(c, "\n");
    }

    /* ---- [CLS-TREE] S4 the decoder and the wide-class matchers ----------
     * The encoding's `static inline` entries (`inline_def`, enc.h) go here,
     * ahead of every engine body that calls them — the one-character decode
     * the kit test and the utf8 caseless span compare both call, the span
     * compares and the back-step ([LOSS-REVIEW] candidate 1) — and then
     * one `static inline` matcher per distinct wide set, its form the one
     * `vm_wcls` selected. `static inline` both, so an unused one costs a
     * build nothing and a used one inlines under -fPIC. */
    {
        pcrec_emit_residual_inline(cx, c);
        for (int i = 0; i < v->nwcls; i++) {
            const VmWcls *w = &v->wcls[i];
            const char *fn = pcrec_sb_fragf(&cx->arena, "%s_wcls%d", v->p, i);
            if (w->ch.form == CLSF_KIT)
                pcrec_clskit_emit_kit(c, &cx->arena, fn, &w->ch.kit, UINT_MAX);
            else
                pcrec_clskit_emit_whole(c, &cx->arena, fn, w->ch.form, w->iv, w->n);
        }
        if (v->nwcls) pcrec_sb_puts(c, "\n");
    }

    /* [VAR] THE ONCE-PER-CALL RESOLUTION (variables_common.md §3.2, §5's
     * EXPANSION half), emitted only on a var-bearing artifact. Below the
     * residual entries: it calls `<prefix>__var_valid`, a static twin
     * ([FINDALL-NEXT] F-1) with no declaration ahead of its definition. */
    vm_emit_vars_resolve(v, en);

    /* ---- the prefilter (§6.1, §4.7) ------------------------------------ */
    const char *prefn = NULL;
    if (job->fit.prefilter) {
        size_t sz = strlen(v->p) + sizeof("_prefilter");
        char *pf = pcrec_arena_alloc(&cx->arena, sz);
        snprintf(pf, sz, "%s_prefilter", v->p);
        prefn = pf;
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* The capture-erased forward+reverse DFA pair, emitted by the\n"
            " * SAME emitter the DFA-only artifact uses (src/gen/emit_dfa.c),\n"
            " * under a private name. It is not an over-approximation: D31\n"
            " * erases the group at parse time and A_CAP is invisible to the\n"
            " * NFA builder, so this IS the machine the capture-erased pattern\n"
            " * compiles to (engine_m4.md 6.1, STRUCTURAL). It hands the VM an\n"
            " * anchored window so the VM never scans the subject, which is not\n"
            " * an optimization but the guard on a measured cliff: bench case\n"
            " * (e) is 25.4 GB/subject on pcrec today against pcre2-interp's DNF>90s,\n"
            " * and adding two parentheses must not move pcrec onto the DNF\n"
            " * side. Prefilter-before-VM is therefore an ORDERING RULE (4.7),\n"
            " * not a tuning knob: a pattern whose prefilter can answer must\n"
            " * never reach the step budget. */\n");
        pcrec_sb_cmt_close(c);
        {
            /* [COMPOUND] E0c: the embedded search through its row's
             * `locate-then-finish` emitter (src/gen/emit_comb.c). */
            const PcrecEntryText t = { .body = prefn };
            pcrec_emit_split_prime(cx, c);
            if (job->finish) pcrec_emit_finish(cx, c);   /* its search fills by the walk */
            pcrec_emit_entry(cx, g, PCREC_ENTRY_PREFILTER, &t);
        }
        pcrec_sb_puts(c, "\n");
    }
    /* The one fact about the prefilter that outlives this section: the
     * LISTING reports whether one was emitted, and `job->fit.prefilter` is a
     * different question (which language it answers for — see the listing's
     * own `prefilter_collapsed` line). Published rather than re-derived, so
     * the two cannot drift. */
    v->emitted_prefilter = (prefn != NULL);

    /* ---- rx_match_anchored: the program ------------------------------------ */
    /* [M4.6d] THE MRL CEILING IS A PARAMETER, not a member of `<prefix>_work`
     * as k23_design.md §9.1's sketch had it. The design's obligation (a) is
     * that an entry which runs NO prefilter must default the ceiling to the
     * subject end "or the clamp reads a stale window" — and the way to
     * discharge an obligation of the form "every caller must remember to set
     * X" is to make forgetting a compile error. A parameter does that; a
     * struct member initialised at three call sites does not.
     *
     * It is emitted ONLY where the program contains an MRL bound, so an
     * artifact with no clamp keeps the signature it had before MRL existed
     * and stays byte-identical. */
    /* The matcher's whole span, the body spliced in, written by ONE call
     * (vm_stmt.h's frame), which reads every fact below and nothing else. */
    const VmFrame fr = {
        .ai_body = vm_body_called(cx) ? en->ai_body
                 : pcrec_sb_fragf(&cx->arena, "%s%s", pcrec_attr_text(PCREC_ATTR_UNUSED),
                                  en->ai_body),
        .mrl_param = v->nclamp > 0 ? pl->mrl_param : "",
        .gst_param = v->ngst > 0 ? pl->gst_param : "",
        .trail_gc = v->ncheck > 0,
        .span_cursor = (v->rungs & vm_rung_bit[VM_RUNG_CURSOR]) != 0,
        .lb_count    = v->nlblow_total > 0,
        .nrev_total = v->nrev_total,
        .nrevcaps = v->nrevcaps,
        .tracing = v->tracing,
        .kreset = v->nkreset > 0,
        .has_push = v->has_push,
        .has_budget = has_budget,
        .has_linked_calls = v->has_linked_calls,
        /* [FINDALL-NEXT] the guarded copy `<prefix>__match_notempty`, where
         * the retry table's winner needs it (findall_iter.md §3.3; the
         * frame's own header says why a copy and not a flag). */
        .guarded_copy = (pcrec_iter_retry_of(cx)->needs & PCREC_ITER_NEEDS_GUARDED) != 0,
    };
    pcrec_vm_stmt_frame(v->sb, c, &fr);
    pcrec_sb_printf(c, "#undef %s_TRAIL\n#undef %s_SET\n#undef %s_PUSH\n\n",
              v->up, v->up, v->up);

    /* ---- the caps copy-out (§3.4) --------------------------------------
     * The VM's working slots are LOCAL and the ENTRY copies the capture region
     * out on a completed match — one linear copy of 2*v->ncaps ptrdiff_t on the
     * success path only. Aliasing the caller's array directly was considered
     * and rejected: slot_values also holds guards and low-water marks, so aliasing
     * would split the trail's slot space across two base pointers to save a
     * copy whose size is the GROUP COUNT, not the subject length.
     *
     * On a completed match EVERY pair is written (subst C6): slots untouched
     * during the match still hold UNSET from the initialisation. On a failed
     * match the caller's array is UNTOUCHED, because nothing was copied. */
    /* [M6.2 wave E] THE `\K` RULE, and it is ONE LINE in exactly one place
     * (assertions_design.md §6.3 rule 1).
     *
     * `caps[0][0]` on a `\K` artifact must come FROM THE VM ALONE. The
     * prefilter's span start — the `start` argument below, which under the
     * hybrid is `win[0][0]`, i.e. the REVERSE PASS's answer — is the PRE-`\K`
     * start, and it is used for exactly one thing: bounding where the VM
     * begins. Writing it out would report the position matching began at,
     * where PCRE2 reports the position where the last crossed `\K` was.
     *
     * Both halves of the ternary are live and each has its cell. `a\Kb` on
     * "ab" crosses the `\K` and reports (1,2); `(?:a\K)?b` on "b" does not
     * cross it, the slot still holds the per-search PCREC_UNSET, and the
     * answer is the prefilter's own start — (0,1), which is right. So the
     * fallback is not a defensive default, it IS `\K`'s semantics for a path
     * that never passed one.
     *
     * `caps[0][1]` IS UNTOUCHED and must be: `\K` moves the reported START
     * and nothing else. `ab\K` on "ab" is PCRE2 (2,2) — a reported span of
     * length zero after consuming two bytes — which is the shape that makes
     * the match-here entries' return value a separate question (see them
     * below).
     *
     * A `\K`-FREE ARTIFACT TAKES THE PRE-WAVE ARM, character for character.
     * This is the only site that reads `v->nkreset` into a DEFAULT artifact,
     * which is what makes "wave E costs a `\K`-free pattern nothing" a claim
     * about one predicate rather than about a construction spanning four
     * files. `vm_render_listing` and the `--trace` ACCEPT line read it too;
     * a listing writes no artifact, and a traced artifact is a different
     * artifact by construction (the axis says so in its own text). */
    if (vm_reports_captures(cx)) {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* Copy the run's slot values out into the caller's caps array. The\n"
            " * whole-match pair is not written by the VM at all -- the entry knows\n"
            " * where the attempt began and how long it ran. Group g lives in the\n"
            " * slot PAIR (2g, 2g+1), which is why this indexes arithmetically. */\n");
        pcrec_sb_cmt_close(c);
        pcrec_sb_printf(c,
            "static %svoid %s_report_captures(const %s_run_state *run, ptrdiff_t (*capture_spans)[2],\n"
            "                        size_t match_start, ptrdiff_t match_length)\n"
            "{\n"
            "    int group;\n"
            "%s"
            "    capture_spans[0][1] = (ptrdiff_t)match_start + match_length;\n"
            "    for (group = 1; group < %s_NCAPS; group++) {\n"
            "        capture_spans[group][0] = run->slot_values[2 * group];\n"
            "        capture_spans[group][1] = run->slot_values[2 * group + 1];\n"
            "    }\n"
            "}\n\n",
            en->ai, v->p, v->p,
            v->nkreset > 0
              ? "    /* \\K: the reported start is where the winning path last\n"
                "     * crossed a \\K (slot 0, trailed), NOT where matching began.\n"
                "     * PCREC_UNSET means no \\K was crossed on this path. */\n"
                "    capture_spans[0][0] = run->slot_values[0] != PCREC_UNSET ? run->slot_values[0]\n"
                "                                         : (ptrdiff_t)match_start;\n"
              : "    capture_spans[0][0] = (ptrdiff_t)match_start;\n",
            v->up);
    }

    /* ---- <prefix>_search (§2.6) ----------------------------------------
     *
     * [DD-14.FB] THE SEARCH LOOP MOVED INTO A STATIC AND THE TWO ENTRIES
     * BECAME WAYS OF POINTING IT AT STORAGE (design §5.2). There is still
     * exactly ONE implementation of the search loop, as there is exactly one
     * implementation of the matching loop underneath it -- what the caller
     * chooses is where the run state's two arrays live, not which code runs.
     * The alternative the design's P-2 names, a second copy of the loop for
     * the `_in` entry, is the parallel mechanism Frank's standing direction
     * rules out and is not built.
     *
     * WHY THE STORAGE IS DECLARED IN THE WRAPPER AND NOT HERE: `<prefix>_search`
     * declares a `<prefix>_run_buffers` local, `<prefix>_search_in` declares
     * nothing, and that is the whole of the 586x stack-frame difference §3
     * measures. C cannot declare a local conditionally, so a single function
     * that decided at run time would carry the arrays either way. */
    if (pcrec_fit_split(&job->fit)) {
        vm_emit_vm_free_search(v, g, en, prefn);
        return;
    }
    /* [OPT-LITSCAN] S1 step 6 the run pre-check's search blocks, at file
     * scope above the one search loop whose pre-check below calls them
     * ([REQRUN-VM] already above the prefilter where its scan re-enters). */
    if (!pcrec_req_site_in_prefilter(v->cx)) pcrec_emit_req_run_blocks(v->cx, c);
    /* [MEMFN] R17-a the VM hat's FIND, defined here for both of its seeks. */
    pcrec_emit_vm_start_define(v->cx, c, v->p,
                               pcrec_sb_fragf(&v->cx->arena, "%s_run_pf", g->searchfn));
    if (vm_asks_absence(v)) vm_emit_gave_up(v, c);
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* The search loop. Called by both entries below with a run state\n"
        " * already pointed at its working storage. */\n");
    pcrec_sb_cmt_close(c);
    /* [FINDALL-NEXT] Where the iterator skips a caller-position prologue
     * (`PCREC_ENTRY_FIND` is emitted), THE LOOP IS `<prefix>__find`, the
     * search body without it, which the iterator's every step runs; the
     * `_run` static the entries call is that prologue over it, written
     * after the body (findall_iter.md §2.1). Its head is scaffold: the head
     * every length decision reads is the `_run` static's, which is the text
     * this function's head was. Elsewhere the loop is the `_run` static
     * itself, today's one function, and the iterator calls it. */
    const bool split = pcrec_entry_emitted(cx, PCREC_ENTRY_FIND);
    if (split) {
        pcrec_sb_scaffold_open(c);
        pcrec_sb_printf(c,
            "static %sint %s__find(const unsigned char *subject, size_t subject_length,\n"
            "       size_t search_from, ptrdiff_t (*capture_spans)[2], %s_run_state *run%s)\n"
            "{\n",
            en->ai, v->p, v->p, pcrec_vars_param_text(cx));
        pcrec_sb_scaffold_close(c);
    } else
        pcrec_sb_printf(c,
            "static %sint %s_run(const unsigned char *subject, size_t subject_length,\n"
            "       size_t search_from, ptrdiff_t (*capture_spans)[2], %s_run_state *run%s)\n"
            "{\n",
            en->ai, g->searchfn, v->p, pcrec_vars_param_text(cx));
    pcrec_sb_printf(c,
        "    rx_ctx ctx;\n"
        "    ptrdiff_t result;\n"
        "    size_t attempt_position;\n"
        "%s",
        v->nclamp > 0 ? "    size_t window_end;\n" : "");
    if (!split) {
        pcrec_sb_puts(c, "    if (search_from > subject_length) return 0;\n");
        pcrec_emit_startpos_guard(cx, c, "    ", "search_from", "subject",
                                  "subject_length", false);
    }

    /* [K50] The caller-startpos boundary guard, site 1 of 3 on this engine.
     * It goes AFTER the range test above by placement and does not depend on
     * being there — see `pcrec_emit_startpos_guard`'s own comment on why the
     * backend's text makes the ordering unforced. All three of this engine's
     * caller-facing bodies get it here rather than at the six public entries,
     * because the entry SHAPE is a four-rung ladder ([CC-DIFF] STEP 2) whose
     * rungs delegate in opposite directions: `plain`/`shared` run
     * `_in` -> un-suffixed and `forward`/`inline` run un-suffixed -> `_in`.
     * The `_run` statics are the one point every rung of that ladder passes
     * through, so guarding here is what makes the six entries agree by
     * construction instead of by six copies of one test. */
    /* [FINDALL-NEXT] (the guard itself is in the `_run` prologue, written
     * after this body: `vm_emit_search_run_prologue`.) */

    /* [VAR] K129: THE VARIABLES ARE RESOLVED HERE, right after the caller-
     * position guard and above every check that can answer `0` from a proof
     * (the end window, the necessary byte, the root width, the prefilter, the
     * start-set seek). A refusal is not an answer: `a${v}` with `v` unset
     * used to return 0 on "bbb" because the necessary-byte memchr ran first,
     * while `<prefix>_match` refused it -- the two entries must make the
     * same checks in the same order (match_api.md §3.2¶2). The ctx's own
     * `vars`/`nvars` first, because the resolve reads them. */
    if (v->cx->n_var_exps)
        pcrec_sb_puts(c, "    ctx.vars = vars; ctx.nvars = nvars;\n");
    pcrec_sb_puts(c, vm_vars_resolve_insert(v, "&ctx"));

    /* [OPT-ENDWIN] THE END-ANCHOR START WINDOW, the same clamp the DFA's own
     * search entries write, from the same the `end_window` fact and the same
     * emitter (`pcrec_emit_end_window_clamp`, src/gen/emit_dfa.c) — one text,
     * so the two routes cannot take the bound in two shapes.
     *
     * IT GOES HERE, ABOVE EVERYTHING THAT READS `search_from`, and that is
     * the placement the mechanism needs rather than a preference: the root
     * minimum-width test below, the prefilter's entry call and
     * `attempt_position`'s initialiser all read the parameter, and all three
     * are sound at the clamped value — the window is at least `maxw` wide, so
     * it cannot be narrower than the root minimum, and the prefilter answers
     * for whatever suffix it is handed. [OPT-ANCHOR-VM]'s own bound reads
     * `search_from` too and stays correct for the same reason: it says "stop
     * after this attempt", and which position that attempt began at does not
     * change the claim.
     *
     * The two mechanisms DECLINE DISJOINTLY on the one construct where they
     * would interact — `src/facts/endwin.c`'s decline (3) refuses any pattern
     * containing `\G`, precisely because `\G` is the assertion that reads
     * this parameter by name. */
    pcrec_emit_end_window_clamp(v->cx, c, "    ", "search_from", "subject_length");

    /* [FIND-MINW] WIDTH's row, read once for both of its texts: below the
     * ceiling (`min-width`) the minimum-width check the DFA fronts write,
     * here, ahead of the pre-check, because it is one comparison and the
     * pre-check scans; at the ceiling (`ceiling`) the stamped spelling
     * below. */
    const CandRow *width = vm_width_row(v);
    PCREC_CAND_TRACE_REC("WIDTH", "vm", pcrec_cand_tok(width), "root-minw");
    VM_CAND_HIT(v, CAND_SLOT_WIDTH, width, "root-minw");
    if (vm_general_min_width(width))
        pcrec_emit_min_width_check(c, "    ", "search_from", "subject_length",
                                   v->root_minw);

    /* [OPT-REQBYTE] THE NECESSARY-BYTE PRE-CHECK, the same text the DFA's
     * search entries write, from the same the `req_byte` fact and the same
     * emitter. AFTER the clamp for the clamp's own reason (a narrower window
     * is cheaper to scan and still contains every match), and ABOVE the root
     * minimum-width test and the prefilter entry below — both of which are
     * pure cost on a window this check has just proved holds no match.
     *
     * THIS ROUTE IS THE MECHANISM'S POINT. A VM artifact with
     * `<PREFIX>_VM_PREFILTER "none"` has no scan of any kind ahead of its
     * program, because the hybrid prefilter is declined outright for a
     * backreference or a linked call — so this is the only whole-window fact
     * such an artifact can act on, and three of `cycle1_analysis.md` M1's
     * five target rows are exactly those declines. */
    /* [K82] (B) where the pre-check's candidate is handed off, the FIRST
     * prefilter call starts at it; the VM's own `search_from`, which `\G`
     * reads, does not move, and every retry already calls the prefilter at
     * `attempt_position` (litscan_k82h.md Claim 2'). */
    const char *first = pcrec_emit_req_byte_check(v->cx, c, "    ", "search_from",
                                                  "subject", "subject_length");

    /* [DD-14.EMPTY] THE ROOT MINIMUM-WIDTH CHECK, AS THE CEILING'S STAMPED
     * SPELLING (the general [FIND-MINW] check is `pcrec_emit_min_width_check`;
     * this is its saturated case, which also stamps `VM_ROOT_MINW`): the
     * search entry answers NOMATCH BEFORE ANY FRAME IS PUSHED when the whole pattern's minimum
     * width cannot fit in what is left of the subject.
     *
     * WHAT IT FIXES. Design SS12 P-12 rules that a callee whose language is
     * EMPTY (`X = a? X b` has no base case) gets `minw = INFINITY` from
     * SS4.4b's fixpoint, that this is a LEGAL COMPILE, and that the MRL
     * prune reads it as "no position can match". Before this line the ruling
     * was only honoured where a QUANTIFIER happened to carry the bound:
     * `^(a?(?1)b)$` answered NOMATCH in O(1) because its `a?` emits an MRL
     * clamp, while its siblings `^((?1)a)$` and the indirect two-node cycle
     * held no quantifier at all and RAN UNTIL THE FRAME BUFFER GAVE UP. Same
     * ruling, same empty language, two different answers, and the thing that
     * decided which was whether the pattern happened to contain a `?`.
     *
     * IT IS THE GENERAL MRL BOUND APPLIED AT THE ROOT, NOT AN EMPTY-LANGUAGE
     * SPECIAL CASE, and the emitted comparison is the same one every clamp
     * inside the program makes: can the remaining subject hold what still
     * has to be consumed. That is why it is written as a WIDTH COMPARISON
     * rather than an unconditional `return 0`, and the distinction is not
     * cosmetic. `PCREC_MINW_MAX` is reached by TWO routes -- the call
     * fixpoint's genuine infinity, and `pcrec_sat_add`/`pcrec_sat_mul`
     * (src/opt/mrl.c) SATURATION on a pattern whose true minimum is merely
     * enormous -- and this function cannot tell them apart from the value
     * alone. An unconditional `return 0` would be a MISCOMPILE on the second route for
     * a subject of 2^40 bytes or more, which `size_t` can represent; the
     * width comparison is exactly right on both routes and needs no
     * distinction to be exactly right.
     *
     * WHY IT IS EMITTED CONDITIONALLY. Emitting it for EVERY artifact would
     * be a strictly more general optimisation and it would move bytes on
     * every pattern in the tree, which the four standing byte-identity gates
     * exist to forbid. The condition is a benefit gate, not a semantic one:
     * below the ceiling the check is a micro-optimisation the MRL clamps
     * already make inside the program, at the ceiling it is the difference
     * between an answer and a give-up. Widening it to every artifact is a
     * separate, gate-bearing change.
     *
     * MEASURED: of the 2,568 distinct `pattern` lines under tests/, exactly
     * four reach the ceiling -- `^((?1)a)$`, `^(a?(?1)b)$`, the indirect
     * cycle, and mrl.rxt's `^(?:(?<g>a(?&g)b)){0}(?&g)$` -- and every one of
     * them is call-bearing, so no call-free artifact gains a byte.
     * [START-TABLE] C5 the condition is the WIDTH row (H1 `ceiling`). */
    if (pcrec_cand_width(width)->ceiling)
        pcrec_sb_printf(c,
            "    /* The whole pattern's MINIMUM WIDTH is at the analysis\n"
            "     * ceiling (%s_VM_ROOT_MINW). Where the remaining subject\n"
            "     * cannot hold it the answer is NOMATCH before a single\n"
            "     * frame is pushed. Reaching the ceiling usually means the\n"
            "     * language is EMPTY (a recursion with no base case), in\n"
            "     * which case this fires for every subject; it can also\n"
            "     * mean the true minimum merely saturated the analysis,\n"
            "     * and the comparison is exactly right either way. */\n"
            "    if ((unsigned long long)(subject_length - search_from)\n"
            "            < %s_VM_ROOT_MINW) return 0;\n",
            v->up, v->up);

    /* [K49] THE RETRY ADVANCE, asked of the encoding rather than hard-coded.
     *
     * This loop is an EXTERNAL advance in shared emitter code — the one thing
     * `next_pos`' `engine_callable = false` rationale says does not exist
     * ("unanchoredness is the automaton's own self-loop, so there is no
     * external advance for an engine to route through"). It does exist, here,
     * and while it stepped one BYTE an unanchored search under a multi-byte
     * encoding could retry at an offset inside a character and — on a leading
     * NEGATIVE assertion, which succeeds exactly where its body has no path —
     * report a match there. K49's witness is `(?<!.)` over `CE B1 CE B2` at
     * startpos 2 reporting `(3,3)`, three being mid-character.
     *
     * The advance is the BACKEND's text, so there is no encoding test here and
     * must never be one (DD-12 (7)); under `byte` it is `attempt_position++;`
     * and this artifact is byte-identical to every one that came before.
     *
     * The buffer is 1 KB where its `retry_win` sibling uses 512: the utf8
     * advance measured 535 bytes once indented with its comment, which is
     * now its own `advance_doc` half ([K137]) in a buffer of its own. Overflow is a loud
     * internal error rather than a truncation, and it FIRED during this fix's
     * own bring-up at 512 — the guard is measured, not assumed. */
    char retry_adv[1024], retry_adv_doc[1024];
    if (!pcrec_enc_advance(pcrec_enc_by_id(v->cx->opt->encoding),
                           retry_adv, sizeof retry_adv, "        ",
                           "attempt_position", "subject", "subject_length")
        || !pcrec_enc_advance_doc(pcrec_enc_by_id(v->cx->opt->encoding),
                                  retry_adv_doc, sizeof retry_adv_doc, "        "))
        pcrec_ctx_fail(v->cx, 0,
                 "internal error: this encoding's unanchored retry advance is "
                 "missing or does not fit the emitter's buffer");

    /* The recompute, spelled once and used only where a bound reads it.
     * `""` again: an artifact with no clamp or no prefilter emits nothing
     * here and must stay byte-identical. */
    const char *retry_win = "";
    if (v->nclamp > 0 && prefn)
        /* H3 site 2 of 3 (the RETRY recompute). The recompute itself STAYS on a
         * cut-bearing artifact — it re-seeds `attempt_position` from the
         * prefilter, which is H2 and is sound, and D51 ruling 2 is why it
         * exists at all. Only the CEILING it also computed is dropped. */
        retry_win = vm_rolef(v,
                 "        {\n"
                 "            ptrdiff_t window[1][2];\n"
                 "            if (%s(subject, subject_length, attempt_position, window) != 1) return 0;\n"
                 "            attempt_position = (size_t)window[0][0];\n"
                 "%s"
                 "        }\n",
                 prefn,
                 v->mrl_win
                   ? "            window_end = (size_t)window[0][1] < subject_length ? (size_t)window[0][1] : subject_length;\n"
                   : "            window_end = subject_length;\n");

    /* [OPT-HYB-RESEED] THE RETRY'S SEED, as `vm_plan_reseed`'s row chose it.
     * A FIXED row keeps `retry_win` above, today's text byte for byte. An
     * ADAPTIVE row replaces it with the two-mode loop tail below, and its two
     * per-call locals are declared above the loop (`reseed_decl`): the state
     * is the CALL's, never the artifact's, so the matcher stays reentrant.
     *
     * THE TAIL. In step mode (`reseed_steps` nonzero) the loop steps as a
     * clamp-free hybrid always did. Otherwise it re-seeds exactly as
     * `retry_win` does and reads the gap the answer jumped. A short gap with
     * the block unarmed (`reseed_block` 0) arms it; a short gap with the
     * block armed starts a step block and doubles the next one up to the
     * cap; a long gap disarms. The block ends in one re-seed — its PROBE —
     * so a dense-then-sparse subject cannot stay stepping. Arming on the
     * first short gap rather than stepping on it is what keeps the
     * alternating pattern (a failing candidate pair, then a long gap) in
     * re-seed mode. The row's own columns name where a call starts
     * (`steps0`/`block0`, resolved in `vm_plan_reseed`).
     *
     * THE TEXT IS PRICED: every adaptive hybrid carries it, so it is two
     * locals and three short lines, and no helper — a search body has ONE
     * retry site, so an emitted function would be the same bytes plus a
     * signature (r1 panel chk F1, docs/dev/lanes/reseed_report.md §10).
     *
     * SOUND ON BOTH ARMS for the reasons each already was: stepping is
     * today's clamp-free retry, re-seeding is today's clamped one (D51 ruling
     * 2 — the prefilter answers for `[attempt_position, n)`, and L(P) is a
     * subset of L(erase(P))). An adaptive row is reached only past `exact`
     * and `clamped`, so the artifact has no clamp and no window to carry:
     * the attempts it runs are a subset of the ones today's step runs. */
    const char *retry_seed = retry_win;
    const char *reseed_decl = "";
    if (rs->row && pcrec_cand_reseed(rs->row)->action != CAND_RS_A_FIXED) {
        if (v->nclamp > 0)
            pcrec_ctx_fail(v->cx, 0, "internal error: an adaptive re-seed row "
                           "fired on a clamped hybrid, which the table keeps "
                           "on today's retry");
        reseed_decl = vm_rolef(v,
            "    unsigned reseed_steps = %u, reseed_block = %u;\n",
            rs->steps0, rs->block0);
        retry_seed = vm_rolef(v,
            "        if (reseed_steps) reseed_steps--;\n"
            "        else {\n"
            "            ptrdiff_t window[1][2];\n"
            "            if (%s(subject, subject_length, attempt_position, window) != 1) return 0;\n"
            "            if ((size_t)window[0][0] - attempt_position >= %u) reseed_block = 0;\n"
            "            else if (!reseed_block) reseed_block = %u;\n"
            "            else { reseed_steps = reseed_block; if (reseed_block < %u) reseed_block *= 2; }\n"
            "            attempt_position = (size_t)window[0][0];\n"
            "        }\n",
            prefn, rs->cal.gap, rs->cal.block, rs->cal.cap);
    }

    /* [M4.6d] THE MRL CEILING, and D51 ruling 2's three obligations, all
     * discharged in this one function.
     *
     * (a) NO-PREFILTER ENTRIES DEFAULT TO THE SUBJECT END. The `else` arm
     *     below, and `<prefix>_match`/`<prefix>_match_caps`, pass `n` /
     *     `ctx->len`. There is no path on which the ceiling is not passed,
     *     because it is a parameter.
     *
     * (b) THE START++ RETRY IS NOT ALLOWED TO GO STALE, and this is the
     *     obligation the ruling makes hard. The window is per-ATTEMPT: the
     *     prefilter's forward scan stops at a dead transition, so
     *     `win[0][1]` is the last accepting END BEFORE that break, and on a
     *     subject holding a second, later match it is therefore too SMALL —
     *     the UNSOUND direction, which deletes real matches rather than
     *     merely pruning less.
     *
     *     A STRUCTURAL argument that the retry cannot fire is available and
     *     is written down here because it is worth knowing, but it is NOT
     *     what makes this safe. The argument: the prefilter is the
     *     capture-ERASED machine (D31's erasure — A_CAP is invisible to the
     *     NFA builder, engine_m4.md §6.1), so it accepts exactly the
     *     pattern's language; it reported that `s[win[0][0], win[0][1])` is
     *     in that language; therefore a match anchored at `win[0][0]` exists
     *     and the VM, which searches that same language, finds one — so `r`
     *     is non-negative on the first pass and `start++` is never reached.
     *     That argument rests on span-equality between the two machines,
     *     which R21 SPLIT into "erasure STRUCTURAL, span-equality
     *     BELIEVED-WITH-GATE" after finding two live priority miscompiles
     *     (K17, K18) in exactly this territory. Resting an unsound-direction
     *     correctness property on a believed claim is what the ruling
     *     forbids, and 0-firings-in-99-trials is explicitly not a discharge.
     *
     *     So the window is RECOMPUTED, which is the ruling's other branch and
     *     costs nothing on a path the argument above says is dead. It is the
     *     SAME three lines as the entry call — deliberately, so there is one
     *     spelling of "ask the prefilter where the next match is" rather than
     *     two that could drift — and re-seeding `start` from the fresh window
     *     is both sound (the prefilter answers for `[start, n)`) and strictly
     *     faster than stepping one byte at a time.
     *
     * (c) WHICH FORM IS ACTIVE is stamped: `<PREFIX>_VM_PRUNE_CEILING`, above.
     *
     * (d) AND THE EMITTED COMMENT ON THE NO-CEILING ARM SAYS "cut-bearing" AND
     *     IS NOT GENERALIZED TO NAME THE LOOKAROUND CASE. [M6.6.2] wave E, and
     *     it is a RULING rather than an oversight. Generalizing it was tried
     *     and REVERTED: that string is emitted into every artifact this arm
     *     reaches, and 54 of those are ATOMIC-bearing and therefore
     *     LOOKAROUND-FREE, so widening it moved 37 bytes on 54 patterns that do
     *     not use the module — which `run_lookaround_identity.sh` caught as 54
     *     differing comparisons on the default and --no-captures axes with
     *     --engine=vm and -fno-prefilter GREEN. That is design §9.1's own
     *     predicted signature for a mis-edited `v->mrl_win`, arriving for a
     *     reason §9.1 did not predict: prose, not the predicate.
     *
     *     Making the string accurate per artifact would need a SECOND flag
     *     recording WHY the ceiling was dropped, and a second flag beside
     *     `v->mrl_win` is the two-sources-that-can-disagree defect the predicate
     *     exists to avoid. The accurate, both-cases description therefore lives
     *     where it costs no emitted bytes: `--emit-ir`'s PRUNING line and the
     *     `mrl_win` field comment at the top of this file.
     */
    /* [K82] where a DFA scan is in front (`prefn`) the handoff moves its first
     * call; [REQRUN-VM] with none, the attempt loop's own first start
     * (`handoff-attempts`), and `\G` keeps reading `search_from`. */
    if (prefn) {
        pcrec_sb_printf(c,
            "    {\n"
            "        ptrdiff_t window[1][2];\n"
            "        if (%s(subject, subject_length, %s, window) != 1) return 0;\n"
            "        attempt_position = (size_t)window[0][0];\n"
            "%s"
            "    }\n",
            prefn, first,
            v->nclamp == 0 ? ""
              /* H3 site 1 of 3 (the search ENTRY). */
              : v->mrl_win
              ? "        window_end = (size_t)window[0][1] < subject_length ? (size_t)window[0][1] : subject_length;\n"
              : "        window_end = subject_length;  /* cut-bearing artifact: the prefilter answers for the UNCUT language, so its span END is not a bound on this match's end */\n");
    } else {
        pcrec_sb_printf(c, "    attempt_position = %s;\n", first);
        if (v->nclamp > 0) pcrec_sb_puts(c, "    window_end = subject_length;\n");
    }
    /* [K73] The offset-0 start rule, on the FIRST ATTEMPT and not on the
     * caller's `search_from`: `\G` reads `search_from` by name below, and
     * libpcre2 answers `\G` false once the start has moved. After a
     * prefilter this is a no-op — the prefilter's own scan applied the rule
     * to the window it returned — so it is written once, after both arms. */
    pcrec_emit_start_zero(v->cx, c, "    ", "attempt_position", "subject",
                          "subject_length", PCREC_START0_SEEK);
    /* [START-SET] THE VM HAT's entry seek (startset.md §4.2's order): after
     * the range guard, K50, `rx_valid_upto` and the K65/K66 pre-check above,
     * after K73's offset-0 seek, and before the first attempt. It starts at
     * `attempt_position`: `search_from`, or [REQRUN-VM] the whole run's
     * bound where the handoff keeps it — both lower bounds on the first
     * match start, so the seek's own claim holds from either. Nothing on a
     * hybrid or where the row is `none`. */
    pcrec_emit_vm_start_seek(v->cx, c, v->p, "    ", true);

    /* [OPT-ANCHOR-VM] THE ATTEMPT LOOP'S START BOUND, the DFA's `start_max`
     * arriving on this engine. The `start_anchor` fact (src/facts/startanch.c) is
     * the SHARED predicate — an AST-level fact, because a VM-routed pattern
     * has no DFA to ask — and both non-`unanchored` values give the same
     * bound: run the attempt this search already began and stop.
     *
     * WHY ONE EXPRESSION SERVES BOTH. `anchored` means every match begins at
     * offset 0 and `gstart` means every match begins at `search_from`; in
     * both cases at most ONE start position can match, and the loop has
     * already tried it by the time this test is reached (the prefilter may
     * have seeded `attempt_position` PAST `search_from`, which only makes the
     * bound fire sooner and is sound for the same reason — the prefilter's
     * seed is a lower bound on the first match start, so a failure there on
     * an anchored pattern ends the search). The STAMP is what tells the two
     * apart, so no fact is lost by spelling one bound.
     *
     * THE DECLARATION IS CONDITIONAL AND THE UNANCHORED TEXT IS UNCHANGED:
     * an artifact with nothing to bound must be byte-identical to the one
     * before this mechanism, which is what makes `--harness=no-vm-anchor-bound`'s
     * sweep a real control rather than a comparison of two new shapes. */
    const char *att_max = "subject_length";
    /* [START-TABLE] C5 BOUND's row on the VM route decides; the bound's
     * declaration line is the row's (`u.bound.attempt_max`, one text for
     * B3 and B4), and the comment names the fact's value (the landmark). */
    const CandRow *bound = vm_bound_row(v);
    const CandBound *ub = pcrec_cand_bound(bound);
    PCREC_CAND_TRACE_REC("BOUND", "vm", pcrec_cand_tok(bound), "vm-bound");
    VM_CAND_HIT(v, CAND_SLOT_BOUND, bound, "vm-bound");
    if (ub->attempt_max) {
        att_max = "attempt_max";
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_printf(c,
            "    /* [OPT-ANCHOR-VM] this pattern is %s: at most one start\n"
            "     * position can match, so there is no second attempt. */\n",
            pcrec_start_anchor_name(pcrec_fact_start_anchor(v->cx)));
        pcrec_sb_cmt_close(c);
        pcrec_sb_puts(c, ub->attempt_max);
    } else if (vm_general_min_width(width)) {
        /* [FIND-MINW] no match starts with fewer than the minimum width
         * left, and the entry's check above proved that many past
         * `search_from`, so the bound does not wrap. */
        att_max = "attempt_max";
        pcrec_sb_printf(c, "    const size_t attempt_max = subject_length - %lluULL;\n",
                        (unsigned long long)v->root_minw);
    }

    /* HOW AN ATTEMPT'S CODE BELOW -1 ENDS THE SEARCH. [K262] Where the
     * artifact can ask whether the rest of the subject lacks a needed byte
     * (`vm_asks_absence`), the loop ends at any answer but "no match here" and
     * the code is looked at after it, so an attempt that fails meets ONE
     * compare. That spelling is measured: a jump out of the loop to a label
     * behind the body cost `(\w+) \1` 1.7 % (docs/dev/lanes/
     * k262late_report.md). Elsewhere each code is returned as it is. */
    const bool asks = vm_asks_absence(v);
    const char *ends = asks
        ? "        if (result != -1) break;\n"
        : vm_rolef(v,
        "        if (result == %s_R_STEPS)   return PCREC_ERR_STEPS;\n"
        "        if (result == %s_R_FRAMES)  return PCREC_ERR_FRAMES;\n"
        "        if (result == %s_R_WORK)    return PCREC_ERR_WORK;\n"
        /* [DD-14 wave A] the fourth PROPAGATION line, D49's whole point:
         * a give-up must reach the caller with its own code, never fold
         * into a plain no-match. No arm returns %s_R_RECURSE yet (D71
         * item 1 -- no producer this wave), so this line is dead code on
         * every artifact today and stays that way until module
         * 'recursion' lands one; it is added HERE, with its siblings,
         * rather than later, so the collapse is never missing a code the
         * ABI already reserves. */
        "        if (result == %s_R_RECURSE) return PCREC_ERR_RECURSE;\n"
        /* [DD-14 wave A commit 2] R_INTERNAL PROPAGATES too, exactly like
         * a give-up -- the search entry is a TOP-LEVEL entry, not a
         * composed call site, so F2's trap obligation does not apply
         * here; it applies to whichever future call site invokes this
         * artifact's rx_matchfn AS a callout. `vm_look_behind`'s
         * negative-arm end-check is the one live producer today. */
        "        if (result == %s_R_INTERNAL) return PCREC_ERR_INTERNAL;\n"
        /* [INLINE-C] 1b a callout site propagates its callee's other codes
         * (the return table's UTF and UNSET_VAR rows) out of the attempt;
         * they end the search as the callee's own entry would have. Only on
         * an artifact with a site, whose attempts can return one. */
        "%s"
        "        if (result >= 0) break;\n",
        v->up, v->up, v->up, v->up, v->up,
        v->cx->ncallouts > 0 ? "        if (result < -1) return (int)result;\n" : "");

    pcrec_sb_printf(c,
        "    %s_run_state_init(run);\n"
        "    ctx.subject = subject; ctx.len = subject_length; ctx.ncap = 0;\n"
        "    ctx.caps = NULL; ctx.user = NULL;\n"
        "%s"
        "    for (;;) {\n"
        "        ctx.pos = attempt_position;\n"
        "        result = %s_match_anchored(&ctx, run%s%s);\n"
        "%s"
        "        %s_reset_for_next_attempt(run);\n"
        "        if (attempt_position >= %s) return 0;\n",
        v->p,
        reseed_decl,
        v->p, v->nclamp > 0 ? ", window_end" : "",
        /* [M6.2 wave D] `startpos`, NOT `start`. `start` is the position this
         * ATTEMPT begins at and the loop below moves it; `\G` asks about the
         * position the SEARCH was asked to begin at, which is the parameter.
         * On a fully-`\G` pattern the two coincide only on the first pass,
         * which is exactly why every later pass must fail — and why passing
         * `start` here would make `\G` an unconditional truth and turn
         * `\Gfoo` into `foo`. */
        v->ngst > 0 ? ", search_from" : "",
        ends, v->p, att_max);
    /* [K137] the advance's prose through the comment gate, then its code. */
    if (retry_adv_doc[0]) {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c, retry_adv_doc);
        pcrec_sb_cmt_close(c);
    }
    pcrec_sb_printf(c, "%s%s", retry_adv, retry_seed);
    /* [REQRUN-VM] the re-entered handoff, after the encoding's own advance
     * and before the seek below: two lower bounds, each sound alone. */
    pcrec_emit_req_attempt_reentry(v->cx, c, "    ");
    /* [START-SET] THE VM HAT's retry seek, after the encoding's own advance
     * (K49's `retry_adv`): the next position whose byte can begin a match. */
    pcrec_emit_vm_start_seek(v->cx, c, v->p, "        ", false);
    pcrec_sb_puts(c, "    }\n");
    if (asks) vm_emit_gave_up_exit(v, pl, c);
    pcrec_sb_printf(c,
        "    if (capture_spans) %s_report_captures(run, capture_spans, attempt_position, result);\n"
        "    return 1;\n"
        "}\n\n",
        v->p);
    if (split) vm_emit_search_run_prologue(v, g, en);
}

/* [K50]/[UTF-VALID] The two ANCHORED `_run` bodies' caller-position
 * prologue: the startpos-guard axis's value, then the subject check, on
 * `ctx->pos` (src/gen/emit_dfa.c's `pcrec_emit_startpos_guard`). One
 * function for both bodies, so they cannot acquire different guards. */
static void vm_emit_match_guard(Vm *v, StrBuf *c)
{
    pcrec_emit_startpos_guard(v->cx, c, "    ", "ctx->pos", "ctx->subject",
                              "ctx->len", true);
}

/* The matcher call's trailing arguments: the MRL ceiling and the `\G`
 * start where the program has them (`<prefix>_match_anchored`'s head). */
static const char *vm_matcher_args(Vm *v, const char *len, const char *pos)
{
    return pcrec_sb_fragf(&v->cx->arena, "%s%s%s%s", v->nclamp > 0 ? ", " : "",
                          v->nclamp > 0 ? len : "", v->ngst > 0 ? ", " : "",
                          v->ngst > 0 ? pos : "");
}

/* THE ANCHORED ATTEMPT, the one text of the VM's three anchored callers
 * (`<prefix>_match_run`, `<prefix>_match_caps_run` and the find-all
 * iterator's retry `<prefix>__retry`): a fresh run state, then one attempt
 * of `matcher` at `ctx->pos` into `result`. Each caller writes its own
 * prologue (the caller-position checks and the variables, in that order,
 * K129) before it. The retry's matcher is the guarded copy (written by
 * `pcrec_vm_stmt_frame`), so the entries' text and code are the ones they were
 * before the iterator. */
static void vm_emit_anchored_attempt(Vm *v, StrBuf *c, const char *matcher)
{
    pcrec_sb_printf(c,
        "    %s_run_state_init(run);\n"
        "    result = %s(ctx, run%s);\n",
        v->p, matcher, vm_matcher_args(v, "ctx->len", "ctx->pos"));
}

/* The attempt's capture report into `caps` on a match, then its answer. */
static void vm_emit_attempt_report(Vm *v, StrBuf *c, const char *caps)
{
    pcrec_sb_printf(c,
        "    if (result < 0) return result;\n"
        "    if (%s) %s_report_captures(run, %s, ctx->pos, result);\n"
        "    return result;\n"
        "}\n\n", caps, v->p, caps);
}

/* `<prefix>_match`'s one implementation, `<prefix>_match_run`: the guard,
 * the offset-0 rule, the variables, one anchored attempt at `ctx->pos`. */
static void vm_emit_match_run(Vm *v, const GenNames *g, const VmEntry *en)
{
    StrBuf *c = &v->cx->job->csb;
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* F1's unconditional export, typed rx_matchfn.\n"
        " *\n"
        " * D49: THE GIVE-UP CODES ARE CARRIED HERE, not collapsed to -1. The\n"
        " * return space is >= 0 matched length, -1 no match, and a distinct\n"
        " * code in [PCREC_ERR_FLOOR, -2] for each way the engine can give up\n"
        " * (PCREC_ERR_STEPS, PCREC_ERR_FRAMES, PCREC_ERR_WORK, PCREC_ERR_RECURSE\n"
        " * -- [DD-14]: reserved, no producer yet, D71 item 1). Anything BELOW the floor\n"
        " * stays reserved for the future abort semantic and is what a callout\n"
        " * call site traps on.\n"
        " *\n"
        " * This SUPERSEDES D42.3, which collapsed every give-up to -1 because\n"
        " * D38.4 had reserved the whole < -1 space. Three things moved: pcrec is\n"
        " * pre-release, so a 'final' label reads as 'stable absent a reason';\n"
        " * the typedef is BIDIRECTIONAL, so under the collapse an\n"
        " * embedder-WRITTEN callout had no legal spelling for 'I gave up' at\n"
        " * all (anything below -1 traps the process); and the collapse let an\n"
        " * inner give-up read as a plain path failure, so an outer match could\n"
        " * report an ANSWER where a bound had actually blown. A caller that\n"
        " * only asks 'did it match' still writes `result < 0` and is unaffected. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "static %sptrdiff_t %s_run(const rx_ctx *ctx, %s_run_state *run)\n"
        "{\n"
        "    ptrdiff_t result;\n"
        "    if (ctx->pos > ctx->len) return -1;\n",
        en->ai, g->matchfn, v->p);
    vm_emit_match_guard(v, c);
    /* [VAR] `rx_matchfn`'s OWN signature is untouched: the environment
     * arrives on `rx_ctx` (Frank, 2026-09-23), so this entry reads
     * `ctx->vars` with no new parameter and stays an `rx_matchfn` byte for
     * byte. That is the whole reason the pair rides the ctx. Resolved right
     * after the guard and above the offset-0 rule's NOMATCH answer, in the
     * search entry's own order (K129). */
    pcrec_sb_puts(c, vm_vars_resolve_insert(v, "ctx"));
    /* [K73] The offset-0 start rule, NOMATCH form: a match-here entry cannot
     * report a match beginning anywhere but `ctx->pos`, and none begins at a
     * position that is not a character start. */
    pcrec_emit_start_zero(v->cx, c, "    ", "ctx->pos", "ctx->subject",
                          "ctx->len", PCREC_START0_NOMATCH);
    vm_emit_anchored_attempt(v, c, pcrec_sb_fragf(&v->cx->arena, "%s_match_anchored", v->p));
    /* [M6.2 wave D, R30 E8] The match-here entry's `startpos` IS
     * `ctx->pos` — it is threaded, not absent — so `\G` here is
     * `pos == ctx->pos`, trivially true at entry. That makes the two
     * entries AGREE EXACTLY for a fully-`\G` pattern, and legitimately
     * DISAGREE for a partial one (`\Gfoo|bar`): `<prefix>_search` may
     * find `bar` at a later offset where this entry's caller asked about
     * one position only. tests/assertions/run_gstart_diff.sh pins both
     * halves, scoped, because an unscoped "the entries agree" test would
     * be red on correct behaviour. */
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "    /* No translation and no clamp: the impl's return space IS this\n"
        "     * contract's -- >= 0, -1, or one of the R_ sentinels, which are\n"
        "     * the ERR_ codes (give-up or, [DD-14] wave A commit 2, the\n"
        "     * below-the-floor PCREC_ERR_INTERNAL -- this entry propagates\n"
        "     * it exactly like a give-up, for the same top-level-entry\n"
        "     * reason <prefix>_search does). A defensive floor test here\n"
        "     * would be dead code pretending to be a safeguard. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_puts(c,
        "    return result;\n"
        "}\n\n");
}

/* `<prefix>_match_caps`' one implementation, `<prefix>_match_caps_run`:
 * `<prefix>_match_run` plus the capture report on a match. */
static void vm_emit_match_caps_run(Vm *v, const GenNames *g, const VmEntry *en)
{
    StrBuf *c = &v->cx->job->csb;
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* The capture-delivering sibling. Same D49 return space as\n"
        " * <prefix>_match above -- it always had room for the codes (it is not\n"
        " * an rx_matchfn), and now the two agree instead of differing over a\n"
        " * reservation only one of them was bound by. capture_spans_out is UNTOUCHED on\n"
        " * every negative return, give-up included: a caller that gave up has\n"
        " * no captures, and A-8's untouched-wins rule does not bend for it. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "static %sptrdiff_t %s_run(const rx_ctx *ctx, ptrdiff_t (*capture_spans_out)[2],\n"
        "                        %s_run_state *run)\n"
        "{\n"
        "    ptrdiff_t result;\n"
        "    if (ctx->pos > ctx->len) return -1;\n",
        en->ai, g->matchcapsfn, v->p);
    vm_emit_match_guard(v, c);
    pcrec_sb_puts(c, vm_vars_resolve_insert(v, "ctx"));   /* K129: as _match */
    pcrec_emit_start_zero(v->cx, c, "    ", "ctx->pos", "ctx->subject",
                          "ctx->len", PCREC_START0_NOMATCH);
    vm_emit_anchored_attempt(v, c, pcrec_sb_fragf(&v->cx->arena, "%s_match_anchored", v->p));
    vm_emit_attempt_report(v, c, "capture_spans_out");
}

/* How an entry that binds its own storage binds it, on this artifact's entry
 * rung: forward through the empty descriptor (the frameless forward rungs),
 * the fast tier with a FRAMES escalation ([OPT-1]), or the stamped default.
 * The three un-suffixed entries and the find-all iterator read this one
 * answer. */
static PcrecFwdBind vm_own_binding(const VmEntry *en, const VmPlan *pl)
{
    return en->fwd_entries ? PCREC_FWD_EMPTY
         : pl->tiered ? PCREC_FWD_OWN_TIERED : PCREC_FWD_OWN;
}

/* Writes the artifact's SIX PUBLIC ENTRIES: `<prefix>_search` /
 * `<prefix>_match` / `<prefix>_match_caps` and the `_in` sibling of each,
 * the caller-buffer variant that binds the caller's own storage.
 *
 * Each pair is one shape with two bindings, and the DELEGATION RUNS `_in` ->
 * UN-SUFFIXED and never the reverse (spec §5.2). [COMPOUND] E0c: every
 * entry is written through its row's `forward` emitter (src/gen/emit_comb.c,
 * `fwd_own` for the un-suffixed half, so the tiered escalation is spelled
 * once for all three; `fwd_in` for the `_in` half); this function says which
 * binding the entry rung selects and in which order the six go.
 *
 * READS the entry rung: `en->fwd_entries` says whether the un-suffixed
 * entries forward through a NULL descriptor instead of binding a local,
 * `en->ai` carries the attribute, and `pl->tiered` says whether the
 * un-suffixed entry is a fast-tier run plus a FRAMES escalation rather than
 * a plain binder. `pl->frames_sentinel` is the private give-up code those
 * two anchored entries compare against.
 *
 * THE INVARIANT A CALLER MUST NOT BREAK: after `vm_emit_search_body`, whose
 * `<prefix>_match_anchored` and `<prefix>_search` every one of these six
 * delegates into. */
static void vm_emit_entries(Vm *v, const GenNames *g, const VmPlan *pl,
                            const VmEntry *en)
{
    Ctx *cx = v->cx;
    Job *job = cx->job;
    StrBuf *c = &job->csb;

    /* [DD-14.FB] THE TWO SEARCH ENTRIES (spec §10.2/§10.3).
     *
     * THE DELEGATION RUNS `_in` -> UN-SUFFIXED AND NEVER THE REVERSE, and
     * that direction is the design (§5.2), not an accident of writing order.
     * The instinct is to make the old entry the thin wrapper
     * (`<prefix>_search(...) { return <prefix>_search_in(..., NULL); }`), but
     * then `_search_in` owns the default storage, declares it on its own
     * frame unconditionally, and the caller who supplied buffers pays the
     * 128 KB anyway -- C has no way to declare a local conditionally.
     * Delegating this way gives both callers exactly what they asked for and
     * costs the NULL caller one tail call. Sabotage row S-FB5 is the
     * direction being dropped; the NULL-equivalence cells are its detector.
     *
     * `buf == NULL` IS DEFINED TO BE THE UN-SUFFIXED CALL, in those words
     * (spec §10.3) -- not "equivalent in observable behaviour" but the same
     * call, which is why it is implemented as one. */
    /* [OPT-1] The FRAMES spelling here is `PCREC_ERR_FRAMES`, not
     * `<PREFIX>_R_FRAMES`: this entry sits above `<prefix>_search_run`, which
     * has already collapsed the private sentinel to the public code (§4.4). */
    /* [CC-DIFF] STEP 2 — THE EMPTY DESCRIPTOR the forward rungs bind through.
     * ONE object for all three forwards, `static const` so it lives in
     * `.rodata` and no call stores it. It is emitted only where those rungs
     * were selected, so no other artifact gains a byte.
     *
     * ZEROED, AND WHY THAT IS SAFE HERE AND NOWHERE ELSE: `has_push` and
     * `emitted_set` are both false on this rung, so the artifact contains no
     * `<PREFIX>_PUSH` and no `<PREFIX>_TRAIL` — the only two sites that ever
     * read a capacity or write through either pointer. A capacity of zero is
     * therefore never consulted, rather than being consulted and happening to
     * pass. It is EMPTY and not NULL because a NULL descriptor means "use the
     * un-suffixed sibling's own storage", which would call straight back into
     * the entry that is forwarding. */
    if (en->fwd_entries) {
        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
        pcrec_sb_puts(c,
            "/* [CC-DIFF] the frameless forward's descriptor: this artifact\n"
            " * writes no resume frame and no trail entry, so the three\n"
            " * un-suffixed entries below bind nothing and forward. */\n");
        pcrec_sb_cmt_close(c);
        pcrec_sb_printf(c,
            "static const %s_buffers %s_no_buffers = { (void *)0, 0, (void *)0, 0 };\n\n",
            v->p, v->p);
    }

    /* [COMPOUND] E0c: the six entries are written through their rows'
     * `forward` emitter (src/gen/emit_comb.c): the un-suffixed three on this
     * artifact's entry rung, the `_in` three on the caller's descriptor. */
    const PcrecFwdBind own = vm_own_binding(en, pl);
    const PcrecFwd own_search = { own, "PCREC_ERR_FRAMES", v->ncheck > 0 };
    const PcrecFwd own_match = { own, pl->frames_sentinel, v->ncheck > 0 };
    const PcrecFwd caller = { PCREC_FWD_CALLER, NULL, false };
    const PcrecEntryText t_search = { .fwd = &own_search };
    const PcrecEntryText t_match = { .fwd = &own_match };
    const PcrecEntryText t_in = { .fwd = &caller };
    pcrec_emit_entry(cx, g, PCREC_ENTRY_SEARCH, &t_search);

    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* Same search, with the working storage the CALLER supplies. A NULL\n"
        " * descriptor is exactly the call above; a non-NULL one must name two\n"
        " * regions, both of them scratch, sized in FRAMES and ENTRIES rather\n"
        " * than bytes. A give-up still reports PCREC_ERR_FRAMES and does not\n"
        " * say whose buffer ran out; retrying with a larger one is defined. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_emit_entry(cx, g, PCREC_ENTRY_SEARCH_IN, &t_in);

    /* ---- <prefix>_match / <prefix>_match_caps (§3, §3.1, §4.4) --------- */
    /* [M6.2 wave E, R30 E8] `\K` AND THIS ENTRY: BOTH OF §6.3 RULE 3'S
     * REQUIREMENTS ARE ALREADY MET HERE, AND NOT BY ACCIDENT.
     *
     * §6.3 quotes the DFA artifact's `rx_match` — `rx_search` plus
     * `caps[0][0] != ctx->pos`, returning `caps[0][1] - caps[0][0]` — and
     * shows both lines breaking under `\K`: the filter compares against
     * the POST-`\K` start and rejects a genuine anchored match, and the
     * return is the POST-`\K` length where a D38 callout's advance needs
     * the CONSUMED one. The rule it derives is "filter on the pre-`\K`
     * start, return the consumed length".
     *
     * THIS ENTRY IS NOT THAT SHAPE, which is E8's other correction: the
     * two engines' match-here entries do not share one. This one calls
     * `<prefix>_match_impl` directly, so:
     *
     *   - THE FILTER IS STRUCTURAL. `match_anchored` starts at `ctx->pos` and
     *     never moves it; there is no retry loop and no start-equality
     *     test to get wrong. "Anchored at the requested position" is a
     *     property of the call, not a property checked afterwards, so
     *     there is nothing here for a post-`\K` start to be compared
     *     against. `a\Kb` at `ctx->pos == 0` returns 2, where the DFA
     *     entry's filter would return -1.
     *   - THE RETURN IS ALREADY THE CONSUMED LENGTH. `match_anchored` returns
     *     `pos - ctx->pos`, computed from positions, not from `caps`, so
     *     `\K` cannot reach it. `ab\K` at 0 returns 2 while its reported
     *     span is (2,2) — the case where the two numbers genuinely differ
     *     and a `caps`-derived return would be 0, which as a callout
     *     advance is an infinite loop.
     *
     * So wave E changes NOTHING in this function, and that is a claim
     * worth a test rather than a comment: `tests/assertions/kreset_
     * entries.c` drives this entry and `<prefix>_match_caps` beside
     * `<prefix>_search` on one `\K` artifact, and
     * `run_codegen_tests.sh`'s `[M6.2-KRESET]` block asserts the DFA
     * artifact's own entry is unchanged. A `\K` pattern never HAS a DFA
     * entry (it is VM-forced), which is why the second half has to be
     * checked on a `\K`-free artifact. */
    /* [K50] Sites 2 and 3: the two ANCHORED bodies. Their caller-supplied
     * position is `ctx->pos` rather than a `startpos` argument, which is
     * §2.6.1's third row — the one the design's table marked "NO" beside the
     * search entry's. ONE CALL, `vm_emit_match_guard`, writes it for both, so
     * the two anchored entries cannot acquire different guards; [UTF-VALID]
     * retired the rendered buffer this used to splice, because the entry
     * prologue (guard or alignment, then the subject check) is now several
     * statements written straight into the artifact. */

    if (pcrec_entry_emitted(cx, PCREC_ENTRY_MATCH_RUN))
        vm_emit_match_run(v, g, en);

    if (pcrec_entry_emitted(cx, PCREC_ENTRY_MATCH_CAPS_RUN))
        vm_emit_match_caps_run(v, g, en);

    /* [DD-14.FB] The four wrappers for the two anchored entries -- the same
     * shape, the same delegation direction and the same one-implementation
     * rule as the two search entries above. Emitted together rather than
     * beside their own `_run` bodies so the six entries' storage decisions
     * read as one block: three make one, three declare nothing.
     *
     * [OPT-1] "three declare a `<prefix>_run_buffers`" was the wording, and it
     * is now true of the DEEP statics rather than of the entries on a tiered
     * artifact -- which is why the storage decision is made in one place
     * (`fwd_own`, src/gen/emit_comb.c) and not restated at each of the three. */
    /* [OPT-1] `<PREFIX>_R_FRAMES`, not `PCREC_ERR_FRAMES`: these two sit
     * directly on `<prefix>_match_anchored` and still see the private
     * sentinel (§4.4's three layers). */
    pcrec_emit_entry(cx, g, PCREC_ENTRY_MATCH, &t_match);
    pcrec_emit_entry(cx, g, PCREC_ENTRY_MATCH_IN, &t_in);
    pcrec_emit_entry(cx, g, PCREC_ENTRY_MATCH_CAPS, &t_match);
    pcrec_emit_entry(cx, g, PCREC_ENTRY_MATCH_CAPS_IN, &t_in);
}

/* [FINDALL-NEXT] `<prefix>__retry`, the VM iterator's retry R
 * (findall_iter.md §3.3): THE ANCHORED ATTEMPT at `q` on the guarded
 * matcher, with a fresh meter of its own (one logical search, D165
 * addendum 4). Its prologue is the variables alone: `q` is a reported
 * match start, so in range and a character boundary, which the
 * caller-position checks would only re-establish. Returns the consumed
 * length with the captures in `capture_spans`, -1, or a code. */
static void vm_emit_retry(Vm *v)
{
    StrBuf *c = &v->cx->job->csb;
    pcrec_sb_printf(c,
        "static %sptrdiff_t %s__retry(const unsigned char *subject, size_t subject_length,\n"
        "                          size_t q, ptrdiff_t (*capture_spans)[2], %s_run_state *run%s)\n"
        "{\n"
        "    rx_ctx retry_ctx;\n"
        "    const rx_ctx *ctx = &retry_ctx;\n"
        "    ptrdiff_t result;\n"
        "    retry_ctx.subject = subject; retry_ctx.len = subject_length; retry_ctx.pos = q;\n"
        "    retry_ctx.ncap = 0; retry_ctx.caps = NULL; retry_ctx.user = NULL;\n",
        pcrec_attr_text(PCREC_ATTR_INLINE), v->p, v->p,
        pcrec_vars_param_text(v->cx));
    pcrec_sb_puts(c, v->cx->n_var_exps ? "    retry_ctx.vars = vars; retry_ctx.nvars = nvars;\n"
                                       : "    retry_ctx.vars = NULL; retry_ctx.nvars = 0;\n");
    pcrec_sb_puts(c, vm_vars_resolve_insert(v, "ctx"));
    vm_emit_anchored_attempt(v, c, pcrec_sb_fragf(&v->cx->arena, "%s__match_notempty", v->p));
    vm_emit_attempt_report(v, c, "capture_spans");
}

/* [FINDALL-NEXT] The VM artifact's iterator: the retry where the artifact can
 * report an empty span, then `iterate`'s entry, its own storage bound the
 * way `<prefix>_search` binds it (the entry rung's binding). */
static void vm_emit_iterator(Vm *v, const GenNames *g, const VmPlan *pl,
                             const VmEntry *en)
{
    Ctx *cx = v->cx;
    if (!pcrec_entry_emitted(cx, PCREC_ENTRY_NEXT)) return;
    const PcrecIterText it = {
        .vm = true,
        .retry = (pcrec_iter_retry_of(cx)->needs & PCREC_ITER_NEEDS_GUARDED) != 0,
        .vars = cx->n_var_exps > 0,
        .own = vm_own_binding(en, pl),
        .frames_code = "PCREC_ERR_FRAMES",
        .fast_no_compact = v->ncheck > 0,
        .dfa_spans = pcrec_fit_split(&cx->job->fit),
    };
    const PcrecEntryText t = { .iter = &it };
    if (it.retry) {
        pcrec_sb_scaffold_open(&cx->job->csb);
        vm_emit_retry(v);
        pcrec_sb_scaffold_close(&cx->job->csb);
    }
    pcrec_emit_entry(cx, g, PCREC_ENTRY_NEXT, &t);
}

/* Closes the artifact: the residual encoding helpers, `rx_info`, an optional
 * `main()` under `--emit-main`, the `--emit-ir` listing, and the two numbers
 * the size-term ladder in src/core/compile.c selects this attempt on.
 *
 * Everything it writes REPORTS what the phases above decided — `rx_info` and
 * the listing are handed the same `pl->caps`/`pl->bufs`/`v` the emission was
 * written from, never a second computation of them, which is what makes the
 * macros, the reflection struct and the listing unable to disagree.
 *
 * THE INVARIANT A CALLER MUST NOT BREAK: it is LAST. The listing is rendered
 * here because the event stream is only complete once every phase above has
 * run, and `job->vm_emitted_nodes` is the ladder's input, so a phase that ran after this one could move a
 * number the ladder had already compared. */
static void vm_emit_epilogue(Vm *v, const GenNames *g, const VmPlan *pl)
{
    Ctx *cx = v->cx;
    Job *job = cx->job;

    const long long bt_frames   = pl->caps.bt_frames;
    const long long trail_frames = pl->caps.trail_frames;
    const long long ceiling     = pl->caps.ceiling;
    const long long budget      = pl->caps.budget;
    const long long work_budget = pl->caps.work_budget;
    const bool      has_budget  = pl->caps.has_budget;

    pcrec_emit_memfn_mark(&job->csb);
    pcrec_emit_residual(cx);

    if (pcrec_entry_emitted(cx, PCREC_ENTRY_INFO))
        pcrec_emit_info(cx, g, 2, job->fit.why,
                        has_budget ? budget : -1, work_budget, bt_frames, ceiling,
                        &pl->bufs);
    pcrec_emit_artifact_end(cx, g);

    /* [M4.5c] The listing, rendered LAST — the event stream is complete by
     * now, and so are the stamp numbers it reports, which are the same
     * variables the artifact above was stamped from rather than a second
     * computation of them. */
    if (cx->want_ir) {
        VmStamp st;
        st.budget = budget;
        st.bt_frames = bt_frames;
        st.trail_frames = trail_frames;
        st.ceiling = ceiling;
        st.nstate = pl->nstate;
        st.nguard = v->nguard_total;
        st.nlow = v->nlow_total;
        st.nmark = v->nmark_total;
        st.ncaps = v->ncaps;
        st.has_budget = has_budget;
        st.prefilter = v->emitted_prefilter;
        /* [OPT-4] off `fit`, the one derivation (D81) -- `prefn` says a
         * prefilter was emitted, this says which language it recognises. */
        st.prefilter_collapsed = pcrec_scan_says(cx, SCAN_ASK_LISTING_LOOSENED);
        st.root_minw = v->root_minw;
        st.why = job->fit.why;
        vm_render_listing(v, &job->irsb, &st);
    }

    /* [ART-SIZE] Publish the emitted node count for the size term's ladder
     * (src/core/compile.c). It is `nlabel` — the same number `--emit-ir`'s
     * "program N labels" line prints a few lines above — so the ladder and
     * the listing can never disagree about how big a program this K
     * produced. The ladder selects `argmin` over exactly this.
     */
    job->vm_emitted_nodes = v->nlabel;
    job->vm_rungs = (unsigned)v->rungs;
}

/* Writes the complete VM-engine artifact for `root` into `job->csb` — and,
 * under `--emit-ir`, the listing into `job->irsb` — as nine phases in the
 * artifact's own order.
 *
 * THE PHASES, and the line between them: the first three DECIDE and emit
 * nothing (`vm_init` reads the facts that do not depend on emitting,
 * `vm_plan` counts the slots, emits the program into a SCRATCH buffer and
 * settles every capacity, `vm_plan_entry` picks the entry-chain rung), and
 * the last six WRITE and decide nothing. That split is what lets a stamp be
 * unable to disagree with the code it describes: every number the artifact
 * carries was settled before its first byte was written, and each of the six
 * writers reads it off `Vm`, `VmPlan` or `VmEntry` rather than re-deriving
 * it. Two of the three deciders also REFUSE — `PCREC_MAX_VM_NODES` and the
 * emitted-bytes cap are checked inside `vm_plan`, which is why a refusal
 * costs no output.
 *
 * WHY THE ANALYSIS IS HERE AND NOT IN `src/opt/`: `Vm` is file-private state
 * `internal.h` rules against exporting (see `src/gen/NOTES.md`), and the
 * three facts `vm_plan` discovers by emitting — the class pool, the cursor
 * local's presence and the emitted-node count — all have to appear in text
 * that PRECEDES the program, so a second analysis predicting them would be a
 * drift-prone second source.
 *
 * Takes `Ast *root`, not `const Ast *`, because `vm_plan` fills
 * `u.call.save`/`nsave` as it discovers the call regions it must save and
 * restore across. */
void pcrec_emit_vm(Ctx *cx, Ast *root)
{
    Vm v;
    GenNames g;
    VmPlan pl;
    VmEntry en;
    VmReseed rs;

    /* [COMPOUND] a one-attempt bound needs the DFA attempt loop (compound.md
     * §A.5); a VM search bounded that way is B6's, so here the compile DECLINES. */
    if (pcrec_emit_one_attempt(cx))
        pcrec_ctx_decline(cx, 0, "a one-attempt bound needs the DFA attempt "
                          "route, and this pattern takes the VM");
    vm_init(&v, cx, root, &g);
    vm_plan(&v, root, &pl);
    vm_plan_entry(&v, &pl, &en);
    /* [ENTRY-TABLE] E1 the entry rung's attribute on the three `_run`
     * bodies is OWNED (A1): every rung but PLAIN writes them always_inline
     * (`en.ai`, `vm_plan_entry`), and then a part they call is called from
     * their callers instead (`callers`, src/gen/part_layout.c). The matcher
     * body's own attribute (`en.ai_body`) is not folded: the one part a VM
     * artifact has, the hybrid's prefilter, is called from the search loop
     * alone (`_search_run`, or `<p>__find` where it splits, which carries
     * the same attribute), never from `_match_anchored`. */
    if (en.shape != PCREC_VM_ENTRY_PLAIN)
        cx->job->pl.owned_inline |= PCREC_ENTRY_BIT(PCREC_ENTRY_SEARCH_RUN) |
                                    PCREC_ENTRY_BIT(PCREC_ENTRY_FIND) |
                                    PCREC_ENTRY_BIT(PCREC_ENTRY_MATCH_RUN) |
                                    PCREC_ENTRY_BIT(PCREC_ENTRY_MATCH_CAPS_RUN);
    /* [OPT-CLSPACK] the pool is final: choose how its table-read classes
     * read a table, and re-spell the program if that is the atom table —
     * AFTER the entry rung is chosen on the program's length, so the table
     * form moves the table and its reads and nothing the size term decides. */
    vm_cls_tables(&v);
    vm_plan_reseed(&v, &rs);
    {
        /* [EMIT-ENTRIES] the entry chain's shape, stated before the
         * prologue's declarations: the entry rung (`en.fwd_entries`), the
         * hybrid's embedded search, the subject check, and the variables'
         * validity entry where the backend carries one (`vm_plan`'s mask).
         * Whether the retry re-enters the embedded search reads the two
         * facts the search body's `retry_win`/`retry_seed` read: the clamp
         * count and the re-seed row (the edge's rank, entries.c). A split
         * ([ENG-TDFA] U4d) has no attempt loop: its search calls it once. */
        PcrecEntryShape sh = {
            .vm = true,
            .fwd = en.fwd_entries,
            .hybrid = cx->job->fit.prefilter,
            .utf_check = pcrec_utf_check_on(cx),
            .vars = (cx->job->enc_mask & PCREC_ENCE_VAR_VALID) != 0,
            .prefilter_retry = cx->job->fit.prefilter &&
                !pcrec_fit_split(&cx->job->fit) &&
                (v.nclamp > 0 || (rs.row && pcrec_cand_reseed(rs.row)->action !=
                                            CAND_RS_A_FIXED)),
            .retry = pcrec_iter_retry_of(cx)->needs != 0,
            .find = pcrec_iter_requested(cx) && pcrec_startpos_prologue_on(cx),
        };
        pcrec_entry_shape(cx, &sh);
        /* A VM-free search's one-line body is always_inline on every rung,
         * PLAIN included (`vm_emit_vm_free_search`), so its callers are the
         * scan's (`callers`, src/gen/part_layout.c). */
        if (pcrec_fit_split(&cx->job->fit))
            cx->job->pl.owned_inline |=
                PCREC_ENTRY_BIT(sh.find ? PCREC_ENTRY_FIND : PCREC_ENTRY_SEARCH_RUN);
    }

    pcrec_emit_prologue(cx, &g, v.ncaps, &pl.bufs, v.nlitrun > 0);
    vm_emit_stamps(&v, &pl, &en, &rs);
    vm_emit_storage(&v, &pl);
    /* [INLINE-C] stage 2 each code segment's prototype and binding, before
     * the function whose call sites name them (inline_c.md §3.1). */
    pcrec_emit_code_protos(cx, &cx->job->csb);
    /* [OPT-REVEND] L0 a VM artifact with no DFA body asks LOCATE on the VM
     * route; a hybrid asked it from its inlined body (`pcrec_emit_dfa_engine`). */
    if (!pcrec_artifact_has_dfa_scan(cx)) pcrec_cand_locate_vm(cx);
    /* [OPT-REVEND] L2 stage 2 the VM entry asks FINISH for the hands it
     * finishes (its VM hat: the search entry and `_match`). */
    pcrec_cand_finish_vm(cx, v.mrl_win);
    vm_emit_search_body(&v, &g, &pl, &en, &rs);
    vm_emit_entries(&v, &g, &pl, &en);
    vm_emit_iterator(&v, &g, &pl, &en);
    vm_emit_epilogue(&v, &g, &pl);
#ifdef PCREC_CAND_TRACE
    pcrec_cand_path_trace(cx);   /* [OPT-REVEND] L0's `CANDPATH` record */
#endif
    if (v.ncls)
        pcrec_walk_trace("vmcls", v.ncls, (long long)v.cls_probes);
    if (v.nwcls)
        pcrec_walk_trace("vmwcls", v.nwcls, (long long)v.wcls_probes);
    if (v.ntabrd)
        pcrec_walk_trace("vmtabrd", v.ntabrd, (long long)v.tabrd_probes);
}

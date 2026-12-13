/* pcrec — PCRE-to-C regex compiler: public library API.
 * Compile a pattern to specialized C source; the generated code has no
 * dependency on this library. */
#ifndef PCREC_H
#define PCREC_H

#include <stddef.h>
#include <stdint.h>

/* [REL-1.4] (D115, 2026-09-21): `PCREC_VERSION` versions the TOOL — pcrec
 * itself and the generated-artifact contract as a whole — and is
 * INDEPENDENT of `abi` (`PCREC_ARTIFACT_ABI`, src/gen/emit_dfa.c), which
 * versions one artifact's emitted scaffolding and bumps far more often
 * than a release does (a 0.1.x point release can ship several abi bumps).
 * `pcrec --version` prints it; the emitted artifact's provenance line
 * stamps it beside the abi digit (docs/spec/match_api.md §6). Semver;
 * dropping the `-beta` suffix later is a one-line change. */
#define PCREC_VERSION "0.2.0-beta"

/* [M5-SEAM] (D58, 2026-08-18) THE ENCODING NAMESPACE. Exactly one encoding
 * per COMPILE CALL — a `pcrec_options` field, never process- or file-global,
 * so mixed encodings in one compilation unit or binary are supported by
 * construction (self-contained artifacts, distinct prefixes, each embedding
 * exactly one encoding's residual block; DD-12 (8)).
 *
 * `PCREC_ENC_BYTE` was spelled `PCREC_ENC_ASCII` before [M5-SEAM], and the
 * CLI spelled it `-e ascii`. RENAMED, not aliased (pre-v1, docs/spec/
 * match_api.md §0¶4's announced-boundary form): the semantics were always
 * "every byte is a character, 8-bit clean" — bytes >= 0x80 are ordinary
 * bytes with no case and no meaning, which is precisely NOT what "ASCII"
 * says — and D58 names the encoding `byte` in the ruling text itself. Two
 * names for one namespace member is [SR-10]'s motivating defect, so there
 * is no compatibility alias: `-e ascii` is now an unknown encoding. */
enum {
    PCREC_ENC_BYTE = 0,   /* byte semantics, 8-bit clean; the default */
    PCREC_ENC_UTF8 = 1    /* UTF-8; a character is 1-4 bytes ([M5.0] stage 2).
                             docs/spec/match_api.md §9.1 is the contract. */
};

/* [M4.4] (D43.2/D44.8): pcrec's own boolean options, one bit each in
 * pcrec_options.flags. `PCREC_CASELESS` parallels PCRE2_CASELESS (RULED
 * D44.8: not PCREC_CASE_INSENSITIVE) so a caller porting from PCRE2
 * recognises it on sight; `PCREC_EMIT_MAIN` and `PCREC_NO_CAPTURES` have no
 * PCRE2 equivalent. `PCREC_NO_CAPTURES` is RESERVED here (D42.1's
 * captures-default axis is M4.5-era) — no CLI flag or compile-time behavior
 * sets or reads it yet; the bit exists so a caller's code compiled against
 * this header does not need revisiting when M4.5 wires it.
 *
 * [M4.5b] PCREC_NO_CAPTURES is now LIVE (D42.1: captures are ON by default;
 * this bit recovers the pre-M4.5 pure-DFA artifact, <PREFIX>_NCAPS 1).
 *
 * [OPT-REQPOS] (2026-09-22) THE CONSTANTS ARE SPELLED `1ull << N`, not
 * `1u << N`, and the widening is a CONTRACT change rather than a tidy-up:
 * `PCREC_NO_REQ_RUN` below is bit 31, the LAST bit an `unsigned` constant can
 * name, and `1u << 32` is undefined behaviour — so the bit after it would
 * either be silently wrong or force this edit under whatever change happened
 * to need it. The storage never moved (`pcrec_options.flags` has been
 * `uint64_t` throughout) and no value changed; what moved is the SPELLING,
 * which two checks derive their bit tables from by grepping this header
 * (`tests/registry/axes_registry_check.sh`, `tests/axes/run_axes.sh` — both
 * hard-fail on deriving zero bits, by design). Doing it here, under an `abi`
 * bump that is already re-pinning three reader classes, is cheaper than doing
 * it alone later (`reqpos_2b.md` §5.3 / §8 question 4, Frank's ruling
 * 2026-09-22).
 *
 * [b2fix] (2026-09-23, Frank's directive) EVERY MEMBER IS NOW SPELLED
 * `PCREC_BIT(N)`, not a bare `1ull << N` — a respelling, not a value
 * change (`PCREC_BIT(N)` expands to exactly the `1ull << (N)` text above).
 * `PCREC_BIT` is PUBLIC (declared here, not in `src/core/internal.h`)
 * because the enumerators it builds are public. The two checks named
 * above derive their bit tables by grepping for this macro's call
 * shape now, not for the bare shift — see each script's own comment. */
#define PCREC_BIT(n) (1ull << (n))

enum {
    PCREC_CASELESS    = PCREC_BIT(0),  /* was pcrec_options.caseless */
    PCREC_EMIT_MAIN   = PCREC_BIT(1),  /* was pcrec_options.emit_main */
    PCREC_NO_CAPTURES = PCREC_BIT(2),  /* --no-captures (D42.1) */
    /* [M4.5c] (DD-8, engine_m4.md S10): emit an INSTRUMENTED matcher that
     * prints every resume-frame push/pop and capture write to stderr as it
     * runs. A GENERATION AXIS like every other option here (D18) — the
     * instrumentation is compiled in, not switched at run time — and never
     * the default: a traced artifact writes to stderr, which is not something
     * a shipped matcher should ever do. The artifact stamps that it is
     * traced, so no one has to guess. VM artifacts only; a DFA matcher has
     * no resume frames to trace. */
    PCREC_TRACE       = PCREC_BIT(3),
    /* [ENG-BREP] `-fno-possessify`: DENY the possessification rewrite
     * (docs/design/eng_brep_design.md §2, D47.3).
     *
     * A TESTING AND TUNING AXIS, not a user feature. Possessification changes
     * no answer — that is its entire claim — so the only reason to turn it off
     * is to CHECK that claim: the row's primary instrument is a
     * pcrec-vs-pcrec differential that compiles the same pattern twice, once
     * with the rewrite and once without, and compares spans, every capture
     * slot and the failure surface. A strategy that cannot be denied cannot be
     * differentially tested.
     *
     * DENY rather than FORCE, and D47.3 rules the difference load-bearing:
     * each quantifier walks its own ladder skipping the denied steps, so a
     * denial composes per-quantifier with no need to ADDRESS one quantifier
     * inside a pattern. It is the first member of a family — the rest of the
     * ladder's denials (`-fno-counter`, a rung selector, a value parameter for
     * K) arrive with the strategies they deny. */
    PCREC_NO_POSSESSIFY = PCREC_BIT(4),
    /* [ENG-BREP] `-fno-revdet`: DENY the REVERSE-DETERMINISTIC rung
     * (docs/design/backtracking_vm/engine_m4.md §2.5, D47.3), the second member of the family
     * the bit above opened.
     *
     * Same shape and same reasons. The rung changes no answer — a quantifier
     * emitted as one body copy plus a backward walk matches exactly what the
     * same quantifier replicated `n` times matches — so the only reason to turn
     * it off is to CHECK that claim, and the check is a pcrec-vs-pcrec
     * differential in which the DENIED build falls one rung to frames, i.e. to
     * literal replication, i.e. to the semantic ground truth
     * (eng_brep_design.md §5.1). A strategy that cannot be denied cannot be
     * differentially tested.
     *
     * DENY rather than FORCE, so it composes per quantifier with no need to
     * ADDRESS one quantifier inside a pattern: each walks its own ladder
     * skipping the denied rungs. Denying this one drops a qualifying
     * quantifier to frames; denying it does not, and must not, deny
     * possessification, which is an orthogonal modifier at every rung. */
    PCREC_NO_REVDET     = PCREC_BIT(5),
    /* [ENG-BREP] `-fno-counter`: DENY the COUNTER rung
     * (docs/design/counterk_impl/counterk_design.md), the THIRD member of the
     * family, and the one whose denial is load-bearing beyond testing.
     *
     * Same shape and same reasons as the two above. What is specific to it:
     * denying the rung drops a bounded repeat to VM_RUNG_FRAMES_BOUNDED, which
     * for a bounded repeat is LITERAL REPLICATION — N copies of the body, which
     * is exactly what ships today and is therefore the semantic GROUND TRUTH
     * the differential compares against (§8.1). So this flag is not merely how
     * the rung is tested; it is what makes the ground truth reachable at all,
     * the same role `-fno-revdet` plays one rung up.
     *
     * That ground truth has a KNOWN LIMIT, and it is this rung's own endgame:
     * above the replication cap there is no `-fno-counter` build to compare
     * against, because the cap is what refuses it. §8.1's differential is blind
     * there by construction, and §8.5 cell 1 covers that region by the oracle
     * sweep and by the strategy's own N-independence instead. */
    PCREC_NO_COUNTER    = PCREC_BIT(6),
    /* [M4.6d] `-fno-length-prune`: DENY MINIMUM-REMAINING-LENGTH pruning
     * (docs/design/backtracking_vm/k23_impl/k23_design.md, D51 ruling 1), the family's FOURTH
     * member and D46's controllability half for this optimization.
     *
     * Same shape and same reasons as the three above, with one difference
     * worth stating: MRL is not a RUNG, it is a bound emitted ON whichever
     * rung a quantifier already took, so denying it changes no rung, no slot
     * and no capacity — an artifact built with it is byte-for-byte the one
     * pcrec emitted before MRL existed. That is what makes the denial the
     * ground truth of the differential: the same corpus, the same subjects,
     * pruned against unpruned, byte-identical answers expected on every
     * capture slot (§7.4's pcrec-vs-pcrec instrument). */
    PCREC_NO_LENGTH_PRUNE = PCREC_BIT(7),
    /* [M4.6f] `-fno-prefilter`/`-fprefilter`: the D46 close-out for the
     * PREFILTER axis (docs/design/backtracking_vm/engine_m4.md §6.1/§4.7, D46/D47.3).
     *
     * A DIFFERENT SHAPE from the four bits above, and deliberately so.
     * Those deny a per-QUANTIFIER strategy, which is why D47.3 rules DENY
     * (not FORCE) the right spelling for them — each quantifier walks its
     * own ladder skipping a denied step, so "force possessify on THIS
     * quantifier" has no addressing problem to solve because there is
     * nothing to address. `fit.prefilter` (src/opt/select_engine.c) is not
     * per-quantifier; it is ONE verdict for the whole artifact, decided
     * jointly with `--engine`: auto+captures turns it on, `--engine=vm`
     * turns it off (R21 E-6) as a SIDE EFFECT of choosing the engine, with
     * no way to ask for the combination independently. D46's own
     * motivating scenario is exactly this coupling: a test built to pin
     * one axis silently moves on another. So this is a FORCE PAIR, not a
     * deny-only flag — both directions are independently reachable, which
     * is what decouples "which engine" from "does the hybrid prefilter
     * run ahead of it".
     *
     * DO-OR-DIE (D47.3's posture) rather than a silent downgrade:
     * `PCREC_FORCE_PREFILTER` on a pattern that compiles to the DFA engine
     * (no VM artifact exists to attach a prefilter to) REFUSES, the same
     * `--engine`-precedent shape as the DFA/VM engine conflicts in
     * src/opt/select_engine.c's own switch. `PCREC_NO_PREFILTER` is always
     * buildable — `--engine=vm` already ships that exact configuration
     * today — so it never refuses.
     *
     * Same masked-out-of-`rx_info.flags` treatment as the four bits above
     * and for the identical reason (src/gen/emit_dfa.c's emit_info_def):
     * the prefilter changes no answer, only how one is found (§6.1's
     * exactness claim), so two identically-behaving artifacts must not
     * differ in their reflection surface over a knob with no observable
     * effect. What the axis DOES is recorded in `<PREFIX>_VM_PREFILTER`
     * (src/gen/emit_vm.c), which reports what the emitter did rather than
     * what it was asked — the D46 half a denied-or-forced request can be
     * checked against. */
    PCREC_NO_PREFILTER    = PCREC_BIT(8),
    PCREC_FORCE_PREFILTER = PCREC_BIT(9),
    /* [OPT-ALTCLS] `-fno-altcls-merge`/`-fno-altcls-factor`: D46's
     * controllability half for the ALTERNATION->CLASS NORMALIZATION pass
     * (docs/dev/plan.md's [OPT-ALTCLS] row, src/opt/altcls.c).
     *
     * BACK TO D47.3's DENY-ONLY SHAPE, not `_PREFILTER`'s force pair — and
     * for the family's original reason, not the prefilter's exception to
     * it. Each mergeable/factorable alternation RUN in the pattern is its
     * own selection point, addressed independently the way each A_REP
     * walks its own possessify/revdet ladder; there is no single
     * artifact-wide verdict the way `fit.prefilter` is one, so FORCE has
     * no addressing problem to solve because (as with possessify/revdet)
     * there is nothing to force — a run that cannot merge/factor always
     * DECLINES, safely, the same as an A_REP that cannot possessify.
     *
     * [RUN-POS-SET] stages 1 and 2b re-specified both bits over the
     * ALTERNATION OWNER (src/opt/altnf.c; docs/spec/tuning.md §2.6-§2.7):
     * bit 10 denies its SIBLING MERGE (rule M) at both of its callers, the
     * altcls pass and the UTF-8 lowering's box merge; bit 11 denies its two
     * FACTORING rules (P, prefix; S, suffix) at the altcls caller. The
     * lowering's merges are not counted in `<PREFIX>_ALTCLS_MERGES` (the
     * program bytes and tables record them).
     *
     * TWO BITS, not one, because the merge and the factoring are
     * independently useful to pin: they are different rewrites with
     * different soundness arguments (the merge MOVES a branch past others
     * under the adjacency test; the factoring reorders nothing), and each
     * rewrites the lists the other creates, so denying one alone leaves the
     * other live. A differential that wants ONLY one held constant needs
     * both knobs separately reachable.
     *
     * Same masked-out-of-`rx_info.flags` treatment as the deny family
     * above and for the identical reason (src/gen/emit_dfa.c's
     * emit_info_def): the pass changes no answer, only the emitted shape,
     * so two identically-behaving artifacts must not differ in their
     * reflection surface over a knob with no observable effect. What the
     * pass DID is recorded in `<PREFIX>_ALTCLS_MERGES`/
     * `<PREFIX>_ALTCLS_FACTORED` (pcrec_emit_prologue, shared by both
     * emitters since this pass runs before either engine is built,
     * unlike the VM-only possessify/revdet stamps) — the D46 half a
     * denied request can be checked against. */
    PCREC_NO_ALTCLS_MERGE  = PCREC_BIT(10),
    PCREC_NO_ALTCLS_FACTOR = PCREC_BIT(11),
    /* [M6.4.2] `-fno-atomic-discharge`: DENY the FREE DISCHARGE
     * (docs/design/atomic_groups_design.md §5.3; src/opt/atomic.c).
     *
     * The discharge deletes an `A_ATOMIC` whose cut possessify's §2.2 verdict
     * proves is a NO-OP. Like every other member of this family it changes no
     * ANSWER — that is its entire claim — so the only reason to turn it off is
     * to CHECK that claim, with a pcrec-vs-pcrec differential that compiles the
     * same pattern twice and compares spans, every capture slot and the failure
     * surface. A rewrite that cannot be denied cannot be differentially tested.
     *
     * WHAT IT DENIES IS AN ENGINE, NOT A STRATEGY, and that is the one way it
     * differs from the five above. Every other `-fno-` here leaves the same
     * artifact kind and changes the machinery inside it; denying THIS one
     * leaves the `A_ATOMIC` in the tree, so SR-8's consultation sees a
     * DFA-excluding node and the pattern compiles to the VM where it would have
     * compiled to a pure DFA. `--engine=dfa -fno-atomic-discharge '[^"]*+"'`
     * therefore REFUSES, which is correct and is the flag doing its job.
     *
     * IT IS SEPARATE FROM `-fno-possessify` DELIBERATELY. The discharge is NOT
     * gated by that flag (src/opt/select_engine.c drives it unconditionally),
     * because an OPTIMISATION denial must not decide which engine a pattern
     * gets. Folding the two together would have made `-fno-possessify` do
     * exactly that. */
    PCREC_NO_ATOMIC_DISCHARGE = PCREC_BIT(12),
    /* [DD-14 wave G] `-fno-splice-calls`: DENY the SPLICE LINKAGE for every
     * subroutine call site (docs/design/subroutines_design.md §6.3, §9.2;
     * src/opt/callgraph.c's eligibility rule).
     *
     * WHAT IT DENIES. A call site whose callee is not in a cycle and whose
     * expansion fits the size budget is emitted INLINE, with its own exit;
     * every other site takes the CALL linkage into one shared emitted region.
     * This flag forces the LINKAGE everywhere, which is exactly the artifact
     * wave B+C shipped — so the denied build is the ground truth of §9.2's
     * SECOND CONTROL, the one control this module has that the lookaround
     * module did not: for every non-recursive call-bearing pattern the
     * SPLICE-linked and LINKAGE-linked artifacts are two DIFFERENT PROGRAMS
     * BUILT BY THIS COMPILER that must agree on every answer and every group
     * span. A rewrite that cannot be denied cannot be differentially tested.
     *
     * IT IS `PCREC_NO_ATOMIC_DISCHARGE`'s SHAPE, NOT `-fno-possessify`'s, and
     * the difference is the same one: this denial CHANGES WHICH ENGINE a
     * pattern gets. A spliced call has an exact finite lowering, so `nfa.c`
     * can build the machine and `select_engine` need not force the VM;
     * denying the splice leaves a LINKED call, which is structurally VM-only
     * (§8.1) and carries no prefilter (§8.2). So
     * `--engine=dfa -fno-splice-calls '(?:(?<g>a)){0}(?&g)'` REFUSES, which is
     * correct and is the flag doing its job — the atomic discharge's own
     * `--engine=dfa -fno-atomic-discharge '[^"]*+"'` precedent exactly.
     *
     * AND FOR THAT REASON IT DOES *NOT* JOIN `emit_info_def`'s
     * `strategy_denials` MASK (src/gen/emit_dfa.c). That mask is for knobs
     * with no observable effect; this one selects an engine, so `rx_info.flags`
     * records it exactly as it records `PCREC_NO_ATOMIC_DISCHARGE`. What the
     * emitter DID is reported separately by `<PREFIX>_VM_CALL_SPLICED` /
     * `<PREFIX>_VM_CALL_LINKED` (two counts, not one string — docs/spec/tuning.md §2.9)
     * (src/gen/emit_vm.c) — sites spliced vs sites linked — which is the D46
     * half a denied request is checked against. */
    PCREC_NO_SPLICE_CALLS = PCREC_BIT(13),
    /* [OPT-1] `-fno-tiered-entry`: DENY the TWO-TIER DEFAULT ENTRY
     * (docs/design/two_tier_entry.md, docs/spec/tuning.md §2.12), D46's
     * controllability half for the entry-shape axis.
     *
     * WHAT IT DENIES. An un-suffixed entry (`<prefix>_search`,
     * `<prefix>_match`, `<prefix>_match_caps`) normally runs the match on a
     * SMALL, page-budgeted on-stack buffer and, on `PCREC_ERR_FRAMES` only,
     * calls a `noinline` static that owns the full stamped default and re-runs
     * the match from scratch. That exists because gcc's stack-clash protection
     * probes every page of the entry's frame on EVERY call, which cost 233.8
     * vs 46.3 ns on a 16-byte subject ([OPT-1] STEP 1). This flag emits the
     * SINGLE-TIER shape instead — the entries exactly as they shipped before
     * [OPT-1] — which is both the bisect lever for the optimization and the
     * build an identity gate can compare the old entry against.
     *
     * DENY-ONLY, D47.3's default shape: there is one entry shape per artifact,
     * so there is nothing to ADDRESS and nothing to force.
     *
     * IT JOINS `emit_info_def`'s `strategy_denials` MASK
     * (src/gen/emit_dfa.c), unlike the two bits above it and for the mask's
     * own stated reason: the tier changes NO ANSWER — the deep tier is a
     * bit-for-bit replay of what the single-tier entry does, from scratch
     * (two_tier_entry.md §4) — so two artifacts that answer identically must
     * not differ in their reflection surface over it. What the emitter DID is
     * reported by `<PREFIX>_FAST_FRAMES`/`<PREFIX>_FAST_TRAIL`
     * (src/gen/emit_vm.c), which equal `_RESUME_FRAMES`/`_TRAIL_FRAMES`
     * exactly when the artifact has one tier — by this flag or by the three
     * degenerate cases §3.1 enumerates. That is the D46 half a denied request
     * is checked against. */
    PCREC_NO_TIERED_ENTRY = PCREC_BIT(14),
    /* [OPT-3] `-fno-premul-table`: DENY the PRE-MULTIPLIED DFA TRANSITION
     * TABLE (docs/design/dfa_engine/premultiplied_dfa_table.md, docs/spec/tuning.md
     * §2.13), D46's controllability half for the DFA scan's table-form axis.
     *
     * WHAT IT DENIES. A DFA scan's transition table normally holds
     * `next_state * classes` rather than `next_state`, so the emitted step is
     * `state = table[state + class]` and the loop's carried dependency chain is
     * `add, load` instead of `lea, lea, movslq, load`. [OPT-3] STEP 1 measured
     * that chain as the WHOLE of the scan's per-byte cost (10.7 cycles/byte,
     * latency-bound with ~2x spare issue width) and the premultiplied form as
     * 1.276x on the comparative bench's three throughput subjects. This flag
     * emits the INDEXED form instead — the tables and the loop exactly as they
     * shipped before [OPT-3] — which is both the bisect lever for the
     * optimization and the build an identity gate compares the new one
     * against.
     *
     * DENY-ONLY, `-fno-tiered-entry`'s shape: there is one table form per
     * machine and a generation-time rule picks it (the form is REFUSED above a
     * size bound, where the loop is memory-bound and the premultiplied accept
     * table's growth would buy nothing), so there is nothing to ADDRESS and
     * nothing to force.
     *
     * IT JOINS `emit_info_def`'s `strategy_denials` MASK (src/gen/emit_dfa.c),
     * for the mask's own reason: the table form changes NO ANSWER — it changes
     * the ENCODING of a state, not the machine, and the corpus plus the
     * bench's 91 subjects are compared span for span across both forms — so
     * two artifacts that answer identically must not differ in their
     * reflection surface over it. What the emitter DID is reported by
     * `<PREFIX>_DFA_TABLE`, which reads `"indexed"` under this flag and
     * `"premultiplied"`, `"mixed"` or `"none"` otherwise. That is the D46 half
     * a denied request is checked against. */
    PCREC_NO_PREMUL_TABLE = PCREC_BIT(15),

    /* [OPT-K] `-fno-offset-skip` — deny the OFFSET-k candidate-start skip.
     *
     * WHAT IT DENIES. A DFA artifact's forward scan filters candidate match
     * starts on the byte AT the candidate. This axis lets it filter on a SET
     * of (offset, byte-set) tests every match must satisfy — for
     * `\d{4}-\d{2}-…` a digit at offset 0 AND a `-` at offset 4 — derived
     * from the pattern's own prefix and chosen by a cost model over a byte
     * frequency prior (docs/design/offset_k_skip.md). The selectivity is the
     * CONJUNCTION: on log text `-` at offset 4 is structural and a digit at
     * offset 0 is in every line, and neither alone filters anything.
     *
     * ANSWER-IDENTITY-preserving, and the argument is one line: the skip
     * refuses only starts the stepped scan would refuse, because each test is
     * a NECESSARY condition of a match beginning there. So the denied build is
     * a valid ground truth, and it is more than that — it emits what the
     * compiler emitted before this axis existed, to the line, apart from the
     * one `<PREFIX>_DFA_PREFILTER_OFFSETS` stamp every `abi` 9 artifact
     * carries. That is what makes it the control the identity gate compares
     * against rather than a fourth variant.
     *
     * DENY-ONLY, `-fno-premul-table`'s shape and not `-fno-prefilter`'s force
     * pair: the compiler picks one k-set per artifact from its own cost model,
     * so there is nothing for a caller to ADDRESS and nothing to force. A
     * caller who wants a different k-set wants a different cost model, which
     * is D83's findings-file hook and not a flag.
     *
     * IT JOINS `emit_info_def`'s `strategy_denials` MASK (src/gen/emit_dfa.c)
     * for that mask's own reason: it changes no answer, so two artifacts that
     * behave identically must not differ in their reflection surface over it.
     * What the emitter DID is reported by `<PREFIX>_DFA_PREFILTER`
     * (`"offset-set"` / `"offset-set-bounded"`) and by
     * `<PREFIX>_DFA_PREFILTER_OFFSETS`, which names the chosen offsets.
     *
     * [OPT-LITSCAN] S1: it ALSO removes the run-pinned rows
     * (`"run-pinned"` / `"run-pinned-bounded"`, `PCREC_NO_RUN_PREFILTER`
     * below), which emit the same `<PREFIX>_ofsskip` block — so the denied
     * build is still the pre-`[OPT-K]` artifact. */
    PCREC_NO_OFFSET_SKIP = PCREC_BIT(16),

    /* [ENG-ABS] `-fno-anchored-dfa` — deny the UNWRAPPED anchored match-here
     * machine on a DFA artifact.
     *
     * WHAT IT DENIES. `<prefix>_match` and `<prefix>_match_caps` promise a
     * match at exactly `ctx->pos`. A DFA artifact used to reach that answer by
     * running its ordinary UNANCHORED search and rejecting any match whose
     * start is not `ctx->pos` — correct, but it pays a reverse pass it does
     * not need (the start is known) and a failing probe can skim the rest of
     * the subject hunting a later match the filter then discards. This axis
     * emits a THIRD machine instead: the same subset construction over the
     * same NFA, rooted at the pattern's own first state rather than at the
     * start-anywhere self-loop, run forward from `ctx->pos` with no reverse
     * pass and no candidate skip (docs/design/dfa_engine/anchored_match_unwrapped.md).
     *
     * ANSWER-IDENTITY-preserving, and the argument is §3.3 of that note: the
     * wrapped machine's state is the anchored machine's state followed by the
     * threads of later starts, D3's accept-pruning cuts every later start out
     * of the run the moment a `ctx->pos` thread accepts, and the reverse pass
     * is exactly what distinguishes the two — which is the work this form does
     * not have to do rather than work it skips.
     *
     * DENY-ONLY, `-fno-premul-table`'s shape: the compiler emits the form
     * wherever the machine fits its caps, so there is nothing for a caller to
     * ADDRESS and nothing to force. A pattern whose anchored machine overflows
     * the DFA caps falls back to the search-and-filter form, which is a
     * SELECTION OUTCOME and never a refusal.
     *
     * IT JOINS `emit_info_def`'s `strategy_denials` MASK (src/gen/emit_dfa.c)
     * for that mask's own reason: it changes no answer, so two artifacts that
     * behave identically must not differ in their reflection surface over it.
     * What the emitter DID is reported by `<PREFIX>_DFA_MATCH`, which reads
     * `"search-filter"` under this flag and `"unwrapped"` otherwise. */
    PCREC_NO_ANCHORED_DFA = PCREC_BIT(17),

    /* [ART-SIZE] DENY THE SIZE TERM'S K SELECTION (D84; docs/design/
     * artifact_size_term.md §7.2). Bit 17 is [ENG-ABS]'s.
     *
     * With this set the counter rung's K is PCREC_DEFAULT_UNROLL_K (or
     * `unroll_k`) unconditionally: the emitted-size threshold is not tested
     * and the unroll ladder is not evaluated, so the artifact is the one
     * today's compiler emits. `<PREFIX>_UNROLL_K_WHY` reads `"denied"`, which
     * is a DIFFERENT value from `"default"` on purpose — a check must be able
     * to tell "the term was denied" from "the term ran and the artifact was
     * below the threshold" (a distinction the first design's three-value
     * stamp could not express).
     *
     * IT DOES NOT REACH EITHER EMITTED-SIZE CAP, and that is a ruling rather
     * than an oversight (D84 ruling 1): a safety refusal a flag can turn off
     * is not a safety refusal, and D45's consequence 1 is a compiler-side
     * obligation. The caps are instead OVERRIDABLE UPWARD, raise-only, via
     * `max_emit_code_bytes`/`max_emit_bytes` below. So a denied build can
     * still be REFUSED for size — correctly: denying the term removes the
     * mechanism that would have made the artifact smaller, it does not make a
     * 2 MB artifact acceptable.
     *
     * Masked out of `rx_info.flags` like every strategy axis (K92, [FLAGBITS],
     * abi 65); it was one of the two bits (with 21) the old hand-kept mask
     * never listed. `<PREFIX>_UNROLL_K_WHY` "denied" records it. */
    PCREC_NO_SIZE_TERM = PCREC_BIT(18),

    /* [OPT-4] THE PREFILTER'S LANGUAGE (K39; docs/design/
     * prefilter_count_independence.md). Bit 18 is [ART-SIZE]'s.
     *
     * The VM hybrid's prefilter is a FILTER: what it owes the VM is a sound
     * REJECTION and a lower bound on the match start, never an exact language
     * — `src/ir/nfa.c` already answers for a strict superset whenever the
     * pattern carries an atomic group or a lookaround. WHERE THE COLLAPSE
     * ACTS, a counted repeat `X{m,n}` is lowered, FOR THE PREFILTER ONLY, as
     * `X{min(m,1),}` — a superset whose proof never mentions `n`, so the
     * prefilter's DFA (and the artifact) stops scaling with the count.
     *
     * There is no state-count threshold and no constant to name: this comment
     * cited `PCREC_PREFILTER_EXACT_NFA_STATES` until [REVW.5], and that
     * constant was DELETED at [OPT-4] (Frank's ruling B, 2026-08-29) with
     * deliberately nothing in its place (`src/core/limits.h` says so at its
     * former site). The collapse now acts only where the exact artifact
     * CANNOT SHIP — the `[SEL-1]` state-cap rung and the emitted-size-cap
     * rung of `compile_driver`'s ladder — never because a state count crossed
     * a knee. `docs/spec/tuning.md` §2.17 is the contract.
     *
     * `PCREC_NO_PREFILTER_COLLAPSE` recovers the exact prefilter, and with it
     * the sharper match start and the `"prefilter-window"` pruning ceiling
     * that a superset prefilter cannot carry — at the count-proportional size
     * this flag exists to let a caller choose. `PCREC_FORCE_PREFILTER_COLLAPSE`
     * drops the state budget instead, so the collapse applies to EVERY counted
     * repeat and the emitted size is count-independent rather than merely
     * count-bounded. Requesting both is refused.
     *
     * NEITHER FLAG CHANGES AN ANSWER. The prefilter axis is
     * answer-identity-preserving (D46), which is what makes the deny/force
     * pair a sweepable control rather than a semantic switch, and
     * `<PREFIX>_VM_PREFILTER_LANG` is where the artifact says which language
     * it was built from, and `<PREFIX>_VM_PREFILTER_LANG_WHY` beside it says
     * which of the five reasons produced that value — including the measured
     * NFA state count the budget was compared against, so a caller deciding
     * whether to pass either flag can see how close this pattern sits to the
     * knee without recompiling it. */
    PCREC_NO_PREFILTER_COLLAPSE    = PCREC_BIT(19),
    PCREC_FORCE_PREFILTER_COLLAPSE = PCREC_BIT(20),

    /* [OPT-5] THE DFA SCAN EDGE (docs/dev/opt5_step0_profile.md;
     * src/opt/scanedge.c). A region of a DFA whose states differ only in HOW
     * MANY bytes of one fixed class have been counted is one EDGE, emitted as
     * a bounded scan loop whose loop-carried register is the cursor — instead
     * of one data-dependent transition-table load per byte, which the profile
     * measured at ~6x the cost of the identical language on pcrec's own VM.
     *
     * IT IS THE FIRST DFA AXIS WHOSE DENIAL CHANGES THE MACHINE AND NOT ONLY
     * THE EMITTED LOOP: the run's interior states are DELETED (the scan edge
     * replaces them), so `[a-z]{0,16384}`'s forward machine is two states
     * rather than 16,385. Denying it restores both the states and the table
     * walk, which is what makes the denied build a byte-for-byte reference
     * for the answer-identity sweep. It changes no answer either way.
     *
     * Masked out of `rx_info.flags` like every strategy axis (K92, [FLAGBITS],
     * abi 65); the other bit (with 18) the old hand-kept mask never listed.
     * `<PREFIX>_DFA_SCAN_EDGE` records the decision. */
    PCREC_NO_SCAN_EDGE = PCREC_BIT(21),

    /* [OPT-5 STEP 2] `-fno-start-pinned` — deny the START-PINNED SEARCH on a
     * DFA artifact (docs/design/opt5_step2_twopass.md; docs/spec/tuning.md
     * §2.19). AXIS J: which form `<prefix>_search`'s post-loop block takes.
     *
     * WHAT IT DENIES. `<prefix>_search` runs two scans of the same bytes: a
     * forward one to find where the match ENDS and a backwards one to find
     * where it BEGAN. When the forward machine's start state accepts
     * UNCONDITIONALLY — at every position, under every position view, in every
     * class context — the backwards pass provably computes `search_from` on
     * every call: D3's accept-pruning cuts the start-anywhere self-loop out of
     * every accepting closure, so every accept the forward loop records belongs
     * to a thread that began at `search_from`. The whole reverse machine is
     * then dead text, and the artifact carries neither its tables, its accessor
     * block, its scan-edge membership tables nor its loop.
     *
     * ANSWER-IDENTITY-preserving, and the argument is that note's §3.2: the
     * denied build computes the same span with an INDEPENDENTLY BUILT
     * automaton (the reverse machine — the emitter's own note on the pair is
     * "the two machines are independent and need not agree"), which is what
     * makes `-fno-start-pinned` a genuine control for the sweep rather than a
     * build that shares its derivation with what it controls.
     *
     * DENY-ONLY, `-fno-anchored-dfa`'s shape: the compiler takes the pinned
     * form wherever the predicate holds, so there is nothing for a caller to
     * ADDRESS and nothing to force. A machine the predicate declines emits the
     * reverse pass, which is a SELECTION OUTCOME and never a refusal.
     *
     * IT JOINS `emit_info_def`'s `strategy_denials` MASK (src/gen/emit_dfa.c)
     * for that mask's own reason: it changes no answer, so two artifacts that
     * behave identically must not differ in their reflection surface over it —
     * and, concretely, so that an artifact the predicate DECLINES is byte-for-
     * byte the same under the flag as without it, which is what makes the
     * declined population a usable reference. What the emitter DID is reported
     * by `<PREFIX>_DFA_START` (`"pinned"` / `"reverse-pass"`; `"attempt-start"`
     * where no start is recovered) and mirrored at
     * run time by `rx_info.search_form`. */
    PCREC_NO_START_PINNED = PCREC_BIT(22),

    /* [ENG-ISL] STEP 1 `-fno-alt-island` — deny the VM's ALTERNATION ISLAND
     * (docs/design/alt_dispatch_study.md algorithm (e); docs/spec/tuning.md
     * §2.20). A VM-route axis: which SHAPE `src/gen/emit_vm.c` lowers a flat
     * alternation of literal branches into.
     *
     * WHAT IT DENIES. Today's `vm_alt` emits an N-way alternation as a CHAIN:
     * one resume frame per untried branch, the frame pushed at branch k
     * resuming branch k+1, and each branch its own byte chain — so matching
     * the LAST of 512 branches costs 511 push/fail/pop round trips on one
     * subject byte, and the bench measured branch ORDER costing the VM ×8.87
     * at width 256 and ×20.1 at 512 while the DFA artifact was byte-identical.
     * The island replaces that with a TRIE over the branches' literal bytes: a
     * byte compare per single-child node, a switch per fan-out node, and one
     * try site per end node. The walk is deterministic (every trie edge is one
     * BYTE, so sibling edges are disjoint), which is what makes the set of
     * alternation branches still live at any point in it a COMPILE-TIME
     * function of the node reached rather than a runtime mask.
     *
     * ANSWER-IDENTITY-preserving, and by construction rather than by
     * inspection: leftmost-first over an alternation of literals is
     * `min{ i : branch i matches here }` — a function of WHICH branches match
     * and never of match length or trie depth — and the branches still live at
     * a node are exactly the accepts on the path to it, tried in ASCENDING
     * ORIGINAL INDEX, which is the order `vm_alt`'s chain tries them in.
     * `(ab|abc)d` on "abcd" falls from `ab` to `abc` either way.
     *
     * DENY-ONLY, `-fno-altcls-factor`'s shape: the emitter takes the island
     * wherever every branch of a flat alternation is a bare literal byte run,
     * so there is nothing for a caller to ADDRESS and nothing to force. An
     * alternation the predicate declines — a class-leading or otherwise
     * non-literal branch, a branch carrying a capture, a backreference, a
     * lookaround or a quantifier, an empty branch — is emitted by `vm_alt`
     * unchanged, which is a SELECTION OUTCOME and never a refusal. A caseless
     * alternation declines for the same one reason: D23 folds a caseless
     * literal to a two-member CLASS at parse time, so its branches are
     * class-leading before the emitter ever sees them.
     *
     * What the emitter DID is reported by `<PREFIX>_VM_ALT_ISLANDS`, an
     * activity COUNT (docs/spec/match_api.md §6.3 family (b)). */
    PCREC_NO_ALT_ISLAND = PCREC_BIT(23),

    /* [FORM-CHAR] STEP 1 `-fno-cls-fold` — deny the ASCII-FOLD class test
     * (docs/dev/form_char_step0.md family A; docs/spec/tuning.md §2.22):
     * the fold rows of the class-form table (`src/gen/clskit.c` `ROWS`),
     * WHEREVER that table is read — a VM program's byte-class reads at every
     * position, and a DFA scan edge's run test at the size-leaning positions
     * (D139 item 3). At the default positions a scan edge's fold pair is a
     * table either way (D138 Q1).
     *
     * WHAT IT DENIES. D23 folds a caseless letter to a two-member CLASS at
     * parse time (`(?i)a` becomes {'A','a'}), so every VM test site for such
     * a position used to read a 32-byte bitmap. The FOLD shape recognizes
     * exactly an ASCII fold pair — two members differing only in bit 0x20,
     * both letters — and emits `(byte | 0x20) == lower` instead: gcc -O2
     * compiles that to one mask + one compare with NO LOAD (the same code it
     * emits for the two-compare OR spelling), the per-site bitmap table
     * disappears, and a caseless literal chain keeps its chain shape at
     * measurably smaller .text and zero table .rodata (form_char_step0.md
     * §2: -38% .text on the six-site witness, family A's speed question
     * CLOSED by compiler evidence, not by a stopwatch).
     *
     * ANSWER-IDENTITY-preserving by construction: `(b | 0x20) == (lo|0x20)`
     * holds for exactly the two bytes {lo, lo|0x20} — the set's own two
     * members — so the fold test and the bitmap read are the same predicate.
     *
     * DENY-ONLY, `-fno-alt-island`'s shape: the table takes the fold
     * wherever the class IS a fold pair, so there is nothing for a caller to
     * ADDRESS and nothing to force. A class the shape declines (any
     * non-fold-pair set) keeps its singleton/range/bitmap form unchanged —
     * a selection outcome, never a refusal.
     *
     * It joins `emit_info_def`'s `strategy_denials` mask for that mask's own
     * reason: the axis changes no answer, so an artifact with no fold pair
     * is byte-for-byte the same under the flag, which is what makes the
     * denied population a usable reference. What the emitter DID is reported
     * by `<PREFIX>_VM_CLS_FOLDS`, an activity COUNT (docs/spec/match_api.md
     * §6.3 family (b)). */
    PCREC_NO_CLS_FOLD = PCREC_BIT(24),

    /* [K50] `-fno-startpos-guard` — deny the emitted entries' CALLER-STARTPOS
     * BOUNDARY GUARD (docs/spec/match_api.md §9.2; docs/spec/tuning.md §2.23;
     * docs/dev/known_issues.md K50).
     *
     * **THIS IS THE FIRST MEMBER OF THIS ENUM THAT CHANGES AN ANSWER, AND
     * EVERYTHING ODD ABOUT IT FOLLOWS FROM THAT.** Every other `-fno-` flag
     * here is answer-identity-preserving by construction — it picks a
     * different emitted SHAPE for the same language, which is why they are all
     * masked out of `rx_info.flags` and why `make test-axes` can sweep them
     * against the default and demand identity. This one selects between two
     * SEMANTICS for one input class, so it is NOT masked out (a caller must be
     * able to read which contract the artifact carries) and the answer-identity
     * sweep carries a DOCUMENTED, FLOORED divergence class for it.
     *
     * WHAT THE GUARD DOES. Under an encoding with multi-byte characters the
     * emitted entries refuse a `startpos` that is not a character boundary,
     * returning `PCREC_ERR_STARTPOS`. That is the DEFAULT, and it is what
     * libpcre2 10.46 does under `PCRE2_UTF` — measured uniform over 10
     * patterns x 2 mid-character offsets, `PCRE2_ERROR_BADUTFOFFSET`
     * (docs/design/utf8_measurements/out/startbnd.txt §2), which is what makes
     * an O(1) entry test the right shape rather than a guess.
     *
     * WHAT DENYING IT BUYS. `docs/design/utf8_design.md` §2.6.1.1 RULED a
     * defined permissive answer for a mid-character `startpos` — the
     * automaton's own, which for a leading negative assertion differs from
     * both PCRE2 UTF modes in the SUCCEEDING direction (`(?<!.)` at offset 1
     * of `CE B1 CE B2` answers `(1,1)`). That ruling is not withdrawn; it
     * moves behind this flag, with its oracle-validated cells moved to the
     * denied arm rather than deleted.
     *
     * NEITHER ARM ROUNDS THE CALLER'S `startpos`. The default refuses it and
     * the denied arm honours it exactly; silently advancing to the next
     * boundary is a THIRD semantics this flag does not offer, because a
     * caller who gets an answer for a position it did not ask about cannot
     * tell that from an answer for the one it did. [UTF-VALID] (D132 item 2,
     * D133) added that third semantics as its OWN, explicitly-requested value
     * of this axis — `PCREC_FORCE_STARTPOS_ALIGN`, below — for a caller who
     * split a valid buffer on arbitrary bytes and asks for exactly that.
     *
     * IT DENIES NOTHING ON A `byte` ARTIFACT, and that is a property rather
     * than an exemption: every position is a character boundary there, so no
     * guard is emitted under either setting and the two builds are
     * byte-identical. The flag is accepted and inert, exactly as
     * `-fno-cls-fold` is inert on a pattern with no fold pair.
     *
     * THE ENGINE'S OWN POSITIONS ARE NOT AFFECTED BY IT IN EITHER DIRECTION.
     * K50's fix makes the unanchored search's candidate starts the encoding's
     * boundaries unconditionally — that is a correctness fix and has no
     * flag — and this axis governs only where the CALLER may point the entry.
     * A build that denied both would be the K50 bug, and there is no way to
     * ask for it. */
    PCREC_NO_STARTPOS_GUARD = PCREC_BIT(25),

    /* [EMIT-VERB] `-fno-comments` / `-fcomments` — the emitted artifact's
     * HUMAN COMMENTARY (D112; docs/spec/tuning.md §2.24).
     *
     * **THIS IS THE FIRST MEMBER OF THIS ENUM THAT IS A FORCE PAIR BECAUSE
     * ITS AXIS IS OFF BY DEFAULT**, and that is the only thing unusual about
     * it. Every other pair here (`PCREC_*_PREFILTER`,
     * `PCREC_*_PREFILTER_COLLAPSE`) forces ON an axis the compiler would
     * otherwise decide for itself; this one restores text a default build
     * does not write. The deny bit exists all the same, and is not
     * redundant: a `config` block or a `--source` target can turn comments
     * ON, and a command line has to be able to turn them back off (D93's
     * file-wins precedence, and the explicit-CLI exception `cli/main.c`
     * already carries for `--engine=`). Deny WINS over force, so
     * `-fcomments -fno-comments` is comment-free, the same precedence every
     * other pair in this enum has.
     *
     * WHAT IT GOVERNS. The artifact's `/ * ... * /` prose — the orientation
     * block, the per-table legends, the per-label role comments, the
     * paragraph above each entry point. It does NOT govern:
     *   - STAMPS. `<PREFIX>_ENGINE`, `RX_TUNE` and every other reflection
     *     macro is a `#define`, not a comment, and is emitted under every
     *     setting (D112 item 3). What a build DID is always readable.
     *   - the `rx_info` struct, `.pattern`, `.engine_why` — data, not prose.
     *   - `--emit-ir`'s listing, which is a debug SURFACE rather than an
     *     artifact (docs/spec/ir_listing.md); it is not emitted C at all.
     *
     * WHAT IT CANNOT DO, and it is a structural property rather than a
     * promise: it cannot rescue or refuse a pattern. `PCREC_MAX_EMIT_BYTES`
     * is measured over the comment-EXCLUDED artifact (src/core/limits.def's
     * own row; src/core/compile.c's "TOTAL is the artifact minus its
     * comments"), so the refusal set is identical under both settings —
     * K59's size-lever hazard is absent here by construction, not by
     * calibration.
     *
     * AND IT IS NOT A PERFORMANCE AXIS. The C compiler discards comments, so
     * the OBJECT file is byte-identical under both settings (measured
     * corpus-wide, docs/dev/lanes/emitverb_report.md §3a). [ART-SIZE]
     * measured comment bytes correlating with `.o` size at r=0.43 against
     * program+tables at r=0.99. The win is SOURCE size and readability, for
     * an embedder shipping generated C in their own repository; it must
     * never be sold as anything else (D112 item 3).
     *
     * Both bits are masked out of `rx_info.flags` for the mask's own reason
     * (src/gen/emit_dfa.c): the axis changes no answer, and an artifact must
     * not move a non-comment byte over a knob that only removes comments —
     * which is also what makes the object-file identity above checkable. */
    PCREC_NO_COMMENTS   = PCREC_BIT(26),
    PCREC_FORCE_COMMENTS = PCREC_BIT(27),

    /* [OPT-ANCHOR-VM] DENY THE VM'S ATTEMPT-LOOP START BOUND.
     *
     * A VM-routed pattern whose every match must begin at offset 0 (`^`,
     * `\A`) or at the caller's own startpos (`\G`) can only match at ONE
     * start position, so the search loop's remaining attempts are provably
     * dead. The DFA emitter has bounded its attempt loop on exactly this fact
     * since [M6.2] wave D; the VM's loop had no bound at all, which is a
     * measured 52,122x on `bracket-array-define` at 1 MiB
     * (docs/dev/optloop/cycle1_analysis.md M2).
     *
     * ANSWER-IDENTITY-PRESERVING, and in the strongest sense this file has:
     * the removed attempts are attempts the artifact would have RUN AND
     * FAILED, so the denial changes run TIME and nothing else. That is also
     * why its sabotage row is a STAMP row — a plant that emits the unbounded
     * form is invisible to every answer-level check in the tree.
     *
     * `<PREFIX>_VM_START` reports the derived value on every VM artifact
     * (`anchored` / `gstart` / `unanchored`), so a denied build is legible
     * as `unanchored` exactly like a pattern with nothing to bound.
     *
     * Masked out of `rx_info.flags` (`strategy_denials`) for the mask's own
     * reason: it changes no answer. [K68] (FIXED, docs/dev/known_issues.md):
     * this bit shipped OUTSIDE the mask from [OPTLOOP.1.impl] BATCH 1 until
     * this fix, moving five bytes of `rx_info.flags` on every artifact —
     * including ones it cannot act on — the same defect the
     * `-fno-prefilter-collapse` comment (src/gen/emit_dfa.c) measured on bit
     * 19. */
    PCREC_NO_VM_ANCHOR_BOUND = PCREC_BIT(28),

    /* [OPT-ENDWIN] DENY THE END-ANCHOR START WINDOW.
     *
     * A pattern whose every alternative ends in `$`/`\Z`/`\z` (outside
     * multiline) and whose maximum width is finite can only be matched by a
     * string that ENDS at the subject's end, so it can only START within
     * `maxw + eps` bytes of it. A search may therefore begin its scan there
     * rather than at the caller's `search_from`, which turns a linear walk of
     * the whole subject into a constant-size one: `abc$` on 1 MiB measured
     * 1,401x behind rust and collapses to a flat 30 ns under the hand-twin
     * (docs/dev/optloop/cycle1_analysis.md M4, cycle1_profile.md M4).
     *
     * ANSWER-IDENTITY-PRESERVING, but UNLIKE its two batch siblings it is the
     * kind of mechanism that CAN delete a match if it is wrong: a window one
     * byte too narrow drops a legal `$`-before-final-newline match. That is
     * why its sabotage row plants exactly that and is detectable by ordinary
     * `.rxt` cases, and why the analysis declines rather than guesses on
     * every construct it cannot price (an unbounded width, a multi-byte
     * encoding, `\G`, a multiline `$`).
     *
     * `<PREFIX>_END_WINDOW` reports the derived bound on every artifact, so a
     * denied build is legible as `"none"` exactly like a pattern with nothing
     * to prove.
     *
     * Masked out of `rx_info.flags` (`strategy_denials`) for the mask's own
     * reason: it changes no answer. [K68] (FIXED, docs/dev/known_issues.md):
     * this bit shipped OUTSIDE the mask from [OPTLOOP.1.impl] BATCH 1 until
     * this fix, moving five bytes of `rx_info.flags` on every artifact —
     * including ones it cannot act on — the same defect the
     * `-fno-prefilter-collapse` comment (src/gen/emit_dfa.c) measured on bit
     * 19. */
    PCREC_NO_END_WINDOW = PCREC_BIT(29),

    /* [OPT-REQBYTE] DENY THE REQUIRED-BYTE WHOLE-WINDOW PRE-CHECK.
     *
     * Where every successful attempt of a pattern must consume some literal
     * byte (under `\K` it can lie before the reported start), a search
     * over a window that does not contain that byte can answer NOMATCH in one
     * `memchr`-class pass instead of running an attempt at every start
     * position. PCRE2 records the same fact as
     * `PCRE2_INFO_LASTCODETYPE`/`LASTCODEUNIT` and 25 of `capability@0.1`'s
     * 64 patterns have one; pcrec computed nothing like it, which is the
     * largest single weighted gap that subbench measured
     * (docs/dev/optloop/cycle1_analysis.md M1 -- five throughput rows at
     * 0.93-9.74 ns/byte against a 0.017 floor).
     *
     * IT EXTENDS THE PREFILTER PRIMITIVE, keyed on a NECESSARY byte instead
     * of a CANDIDATE START and hoisted one level out, which is what lets it
     * serve the VM route -- where the hybrid prefilter is declined outright
     * for a backreference or a linked call, and where three of those five
     * rows live.
     *
     * ANSWER-IDENTITY-PRESERVING in its batch siblings' strongest sense: the
     * check returns NOMATCH only where every attempt would have failed, so
     * denying it changes run time alone. It is nevertheless the one of the
     * three with an answer-level SABOTAGE, because the natural corruption
     * (inverting the `memchr` sense) is not in the sound direction and turns
     * matching subjects into NOMATCH.
     *
     * `<PREFIX>_REQ_BYTE` reports the byte, or `"none"`.
     *
     * [OPT-FREQPICK] (2026-09-22) WHICH member of the necessary set the check
     * tests is a VALUE under this bit and not a second axis: the rarest under
     * the byte-rate the compile's analysis declares (the shipped default's
     * static prior, `-e byte` only; [FINDINGS] B1), with PCRE2's rightmost
     * rule surviving as the tiebreak and as the whole answer where no byte-rate
     * applies. Every member is a byte every
     * match must contain, so the choice moves a speed and can never move an
     * answer; `--unroll=K` and `--vm-entry-shape=N` are the same shape, a
     * value parameter with no deny bit of its own.
     *
     * Masked out of `rx_info.flags` (`strategy_denials`) for the mask's own
     * reason: it changes no answer. [K68] (FIXED, docs/dev/known_issues.md):
     * this bit shipped OUTSIDE the mask from [OPTLOOP.1.impl] BATCH 1 until
     * this fix, moving five bytes of `rx_info.flags` on every artifact —
     * including ones it cannot act on — the same defect the
     * `-fno-prefilter-collapse` comment (src/gen/emit_dfa.c) measured on bit
     * 19. */
    PCREC_NO_REQ_BYTE = PCREC_BIT(30)
};

/* [b2fix] (2026-09-23): `PCREC_NO_REQ_RUN` is a `#define`, NOT an enum
 * member like every bit above it, and that is forced rather than
 * stylistic. `PCREC_BIT(31)` is 2^31, which EXCEEDS `INT_MAX` and so sits
 * outside the range ISO C (before C23) allows an ENUMERATOR to hold —
 * `gcc-16 -Wpedantic` confirms it directly ("ISO C restricts enumerator
 * values to range of 'int' before C23"), a warning `make strict` does not
 * enable (this project's build discipline has no `-Wpedantic` gate
 * anywhere) but a downstream embedder's stricter build might. Pulling
 * this one bit out of the enum also returns the REST of the flags enum to
 * plain `int` range, so bits 0-30 above need no GNU widening extension at
 * all — `make strict CC=gcc-16` (`-Werror -Wshadow`) is clean either way,
 * measured both before and after this split.
 *
 * THE SAME TRAP AWAITS EVERY FUTURE BIT ABOVE 30: any bit from here to 63
 * numerically exceeds `INT_MAX` and must be a `#define`, never an enum
 * member, the day it is added — named here so nobody has to re-derive it
 * from a pedantic build failure. `PCREC_ENGINE_DFA`/`PCREC_ENGINE_VM`
 * below are the tree's existing `#define` precedent, for an unrelated
 * reason (an artifact's own `#define` of the identical name) — this is a
 * second, independent reason to reach the same spelling.
 *
 * [D77] THE SUCCESSOR BEYOND 64 BITS, when the count approaches this
 * word's width, is a word-array bitset behind the same `PCREC_BIT`-family
 * macro shape, not sixty-four individually-numbered `#define`s — that is
 * the trigger to build it, written down rather than guessed at. */

/* [OPT-REQPOS] tier 2b DENY THE REQUIRED-RUN WHOLE-WINDOW PRE-CHECK.
 *
 * The bit above tests ONE byte every successful attempt must consume; this one is the
 * same fact at word grain — the longest run of CONTIGUOUS bytes every
 * match must contain — and today's one-byte check is its `L = 1` case
 * exactly. Where a run exists the emitted pre-check scans for the run's
 * rarest member and compares the run at each hit, so a window containing
 * the byte but not the RUN answers NOMATCH in one `memchr`-class pass
 * instead of running the attempt loop. Measured population: 27.3% of
 * `capability@0.1`'s patterns and 18.6% of pcrec's own `.rxt` corpus, with
 * five bench patterns whose necessary BYTE is present in the throughput
 * subject and whose RUN is absent (docs/design/literal_scan/reqpos_2b.md §1).
 *
 * A SEPARATE BIT FROM `PCREC_NO_REQ_BYTE`, and the asymmetry is
 * deliberate: this one adds emitted code, adds a stamp and has its own
 * cost profile (one constant-length `memcmp` per scan hit, which on a
 * subject where the run is as common as its rarest byte buys nothing), so
 * D119 rule 5 makes it a mechanism and mechanisms get bits. Denying
 * `PCREC_NO_REQ_BYTE` denies this too — there is no run check without a
 * byte to scan for — while denying this alone leaves the one-byte check
 * standing, byte-identical.
 *
 * ANSWER-IDENTITY-PRESERVING in its siblings' strongest sense: the check
 * returns NOMATCH only where every attempt would have failed. It is
 * nevertheless answer-DETECTABLE under corruption in both of its natural
 * forms — an inverted compare and a run one byte longer than the analysis
 * proved each delete matches — which is why both are sabotage rows.
 *
 * `<PREFIX>_REQ_RUN` reports the run's bytes as lowercase hex followed by
 * `@` and the scanned member's index (`2e746172@0` for `.tar`), or
 * `"none"`. */
#define PCREC_NO_REQ_RUN PCREC_BIT(31)

/* [OPT-LITSCAN] S1 `-fno-run-prefilter` — DENY THE RUN-PINNED PREFILTER ROWS.
 *
 * Where the necessary run `PCREC_NO_REQ_RUN` describes sits at a FIXED
 * offset from the attempt's start (the offset-k walk proves each of its bytes
 * there) and the DFA's candidate-start scan already scans the run's own scan
 * member at that offset, the prefilter tests the WHOLE run on each candidate
 * — one constant-length compare in its `<PREFIX>_ofsskip` block — instead of
 * leaving the run to a separate whole-window pre-check that scans the same
 * byte a second time. The pre-check is then dominated and not emitted
 * (`<PREFIX>_REQ_WHY "dominated"`). `<PREFIX>_DFA_PREFILTER` reads
 * `"run-pinned"` or `"run-pinned-bounded"` on such an artifact
 * (docs/design/literal_scan/litscan_s1.md).
 *
 * ANSWER-IDENTITY-PRESERVING: every refusal is a byte the walk proves every
 * match carries at that offset, so the skip refuses only starts the stepped
 * scan would refuse. Denied, the artifact is the one this compiler emitted
 * before the rows existed: the prefilter falls back to `memchr[-bounded]` or
 * `offset-set[-bounded]` and the run pre-check returns.
 *
 * THE ROWS CARRY TWO DENY BITS, this one and `PCREC_NO_OFFSET_SKIP`, and
 * either removes them: they emit the `<PREFIX>_ofsskip` block, so they are
 * members of the offset-skip family, and `-fno-offset-skip` keeps its promise
 * of the pre-`[OPT-K]` artifact only if it removes them too.
 *
 * Masked out of `rx_info.flags` (`strategy_denials`) for the mask's own
 * reason: it changes no answer. Bit 32, so a `#define` (see the note above
 * `PCREC_NO_REQ_RUN`): the first bit past the `unsigned` range, and the
 * reason every deny field and parameter that carries a bit became
 * `uint64_t` before it landed. */
#define PCREC_NO_RUN_PREFILTER PCREC_BIT(32)

/* [OPT-LITSCAN] S2a the VM's LITERAL RUN compare (docs/spec/tuning.md
 * §2.31). A VM program consumes two or more consecutive one-byte literals,
 * and an alternation island's single-child trie chain, as ONE bounds check
 * and one constant-length `memcmp`. Denied, every literal is its own per-byte
 * compare, the program this compiler emitted before abi 41. It accepts
 * exactly the same bytes either way, so it changes no answer and is masked
 * out of `rx_info.flags`; `<PREFIX>_VM_LIT_RUNS` counts what the emitter
 * did. Deny-only (D122 addendum 2: every form choice of the literal-compare
 * kit is a row with its own deny flag). A `#define` for bit 32's reason. */
#define PCREC_NO_LIT_RUN PCREC_BIT(33)

/* [UCP] `--ucp`: PCRE2_UCP's semantics (docs/design/ucp_design.md §1, D130
 * Q1). `\d \s \w` and the POSIX classes read Unicode properties (under
 * `byte`, the Latin-1 code points the byte universe holds, with the Latin-1
 * case fold). A SEMANTIC axis, not a tuning one — it changes answers, so it is
 * NOT masked out of `rx_info.flags` and no dial position may set it. The
 * in-pattern spelling `(*UCP)` means the same thing. Opt-in: `-e utf8` alone
 * reads `\w` as ASCII, which is PCRE2_UTF's own default. A `#define` for
 * bit 32's reason. */
#define PCREC_UCP PCREC_BIT(34)

/* [UCP] U2 T3's `ctx-node` row (docs/design/ucp_design.md §0.1, §2.2;
 * docs/spec/tuning.md §2.32): a lookaround whose body's language is a set of
 * single byte-expressible characters becomes ONE context node, which the DFA
 * carries on its class axis and the VM tests as one guarded byte read.
 * Denied, such a lookaround takes the lowering table's next row: the checker
 * product on the DFA where its body qualifies (tuning.md §2.32 row 2, the
 * default since [CHECKERS] U3), else the VM sub-match; with
 * PCREC_NO_LONG_LOOKAROUND_DFA too, every lookaround keeps its VM sub-match
 * lowering, the program this compiler emitted before abi 46. It accepts exactly the same subjects either
 * way (the answer-identity axis), so it is masked out of `rx_info.flags`.
 * `\b`/`\B` build the node directly and are not affected. Deny-only. A
 * `#define` for bit 32's reason. */
#define PCREC_NO_CTX_NODE PCREC_BIT(35)

/* [CLS-TREE] S4/S2 the CLASS-MATCHER KIT (docs/spec/tuning.md §2.33; D129
 * Q2's one kit-level deny). A VM program tests a wide class — one whose
 * members encode deeper than one code unit — by decoding ONE character and
 * running a class-matcher function the `--tune` position selects. Denied,
 * every wide class on the VM is the byte alternation this compiler emitted
 * before abi 48. It also denies the class-form table's `byte-kit` row
 * wherever that table is read (a VM byte class, a DFA scan edge's run test,
 * at the size-leaning positions; D139 item 3), which then reads a table, and
 * the shared atom table below (a kit form): with it denied every table-read
 * byte class keeps its own bitmap. It accepts exactly the same subjects
 * either way, so it is masked out of `rx_info.flags`;
 * `<PREFIX>_VM_CLS_KIT` counts the matchers the emitter wrote. Deny-only.
 * A `#define` for bit 32's reason. */
#define PCREC_NO_CLS_KIT PCREC_BIT(36)

/* [OPT-CLSPACK] the SHARED ATOM TABLE for the VM's table-read byte classes
 * (docs/spec/tuning.md §2.34; D131 item 6). A VM artifact with at least 11
 * byte classes that read a table, whose byte partition has at most 64
 * atoms, emits ONE 256-byte byte->atom table and a 64-bit mask per class in
 * place of a 32-byte bitmap per class. Denied (by this bit, or by
 * `PCREC_NO_CLS_KIT`, which denies the whole kit), every such class keeps its
 * own bitmap. It accepts exactly the same subjects either way, so it is
 * masked out of `rx_info.flags`. Deny-only. A `#define` for bit 32's
 * reason. */
#define PCREC_NO_CLS_PACK PCREC_BIT(38)
/* [OPT-HYB-RESEED] the VM hybrid's ADAPTIVE retry re-seed
 * (docs/spec/tuning.md §2.35, docs/design/dfa_engine/hyb_reseed.md). When the hybrid's
 * prefilter answers for a LARGER language than the pattern's (a lookaround or
 * a cut erased, or the count collapse), an attempt can fail at a prefilter
 * answer; the retry then either steps one character or asks the prefilter
 * again, chosen per call from the gaps the prefilter's own answers measure.
 * Denied, the retry is the one this compiler emitted before `abi` 49 (step
 * where no MRL clamp exists, re-seed where one does); a clamped hybrid keeps
 * that retry either way. Both arms attempt only positions no match can be
 * skipped past, so it changes no match, no-match or span; an adaptive retry
 * runs a subset of the old retry's attempts, so a budget give-up can become
 * an answer and never the reverse (tuning.md §2.35). Masked out of
 * `rx_info.flags`; `<PREFIX>_VM_RESEED` names the row that fired. Deny-only.
 * A `#define` for bit 32's reason. */
#define PCREC_NO_HYB_RESEED PCREC_BIT(37)

/* [UTF-VALID] `-futf-check` — the opt-in SUBJECT UTF-8 VALIDITY CHECK
 * (docs/design/utf_valid_design.md, ruled D133; docs/spec/tuning.md §2.36;
 * docs/spec/match_api.md §3.1.2).
 *
 * THE SECOND CONTRACT AXIS, after `PCREC_NO_STARTPOS_GUARD`: it selects which
 * answer a call gives, not which shape finds it, so it is NOT masked out of
 * `rx_info.flags` and `make test-axes` excludes it from the identity sweep BY
 * NAME, with its own oracle arm. OFF by default, `-fcomments`' shape: the
 * force bit turns it on and there is no deny bit, because nothing turns it on
 * that a command line would need to turn back off.
 *
 * WHAT IT DOES. Before any attempt, after the K50 guard, every entry that
 * takes a subject refuses the call with `PCREC_ERR_UTF` (-9) when an
 * ill-formed UTF-8 sequence begins in `[startpos − LB, n)` — PCRE2's own
 * PCRE2_UTF contract, with LB its `max_lookbehind` fact. The offset is
 * `<prefix>_valid_upto(s, n, startpos)`, which every artifact carries
 * whatever this bit says. `-futf-check=extent` is RESERVED (utf_valid_design.md
 * §2.2) and refused until it is built.
 *
 * INERT under an encoding whose every byte string is valid (`byte`): no check
 * is emitted, the stamp reads "inert", and the bit is masked out of
 * `rx_info.flags` there, `-fno-startpos-guard`'s precedent. A `#define` for
 * bit 32's reason. */
#define PCREC_FORCE_UTF_CHECK PCREC_BIT(39)
/* [UTF-VALID] `-fstartpos-guard=align` — the START ALIGNMENT (D132 item 2,
 * ruled D133; utf_valid_design.md §10; docs/spec/tuning.md §2.23): the THIRD
 * value of the startpos-guard axis above. Where the default REFUSES a
 * caller's mid-character `startpos` with `PCREC_ERR_STARTPOS`, this value
 * SKIPS forward over continuation bytes to the next character start, once, at
 * entry — for a caller holding a MISALIGNED POINTER into valid text. A
 * search runs as if that aligned position had been passed; an anchored
 * match-here entry answers -1 (no match begins mid-character). Offset 0 is
 * never moved, exactly as it is never refused. Under `-futf-check` the check
 * then runs from the ALIGNED position with no carve-out. A contract value:
 * not masked out of `rx_info.flags` except under `byte`, where it is inert.
 * Refused together with `-fno-startpos-guard`, which names a different
 * answer for the same input. A `#define` for bit 32's reason. */
#define PCREC_FORCE_STARTPOS_ALIGN PCREC_BIT(40)
/* [PF-DROP] (D135) `--size-cap=refuse`: refuse an artifact over an emitted-size
 * cap rather than ship a SLOWER one that fits. Every rung of the size-cap
 * ladder (docs/spec/limits.md §8) is classified degrading or not, and this
 * bit denies every degrading rung at once — the prefilter collapse, the
 * anchored-machine and premultiplied-table drops, the prefilter drop and the
 * unroll ladder's cap rescue — leaving each rung's own deny flag in place.
 * NOT an optimization axis: it selects no shape, it narrows what pcrec
 * ACCEPTS, the way a limit does. A pattern that fits is byte-identical with
 * or without it, so it is masked out of `rx_info.flags`. A `#define` for
 * bit 32's reason. */
#define PCREC_SIZE_CAP_REFUSE PCREC_BIT(41)
/* [OPT-VEDGE] `-fno-view-edge` — deny the VIEW-TOLERANT SCAN EDGE
 * (src/opt/scanedge.c; docs/spec/tuning.md §2.37). The scan edge
 * (`PCREC_NO_SCAN_EDGE`) refused any counted chain that touched a `\z`
 * position view, so the `(?:[a-z]{0,n})\z` whole-subject form kept one
 * table step per byte on both of its passes. This axis admits two such
 * chains: on a machine whose walk ENDS at the subject's end (the forward
 * search and the anchored match-here machine), a member carrying only an
 * END view, whose accept the scan's own `pos == n` exit evaluates; and on
 * any machine, a chain whose HEAD is another state's view target, which is
 * trimmed to start one link later instead of being refused. Denied, the
 * pass is the pre-row one, byte for byte. It changes no answer either way,
 * so it is masked out of `rx_info.flags`. A `#define` for bit 32's reason. */
#define PCREC_NO_VIEW_EDGE PCREC_BIT(42)
/* [OPT-LITSCAN] S4 the run compare's OVERLAP row (docs/spec/tuning.md §2.38,
 * docs/design/literal_scan/litscan_s4.md §1.3). An exact literal-run compare of length 3,
 * 5-7 or 9-15 — where gcc's constant `memcmp` decomposes into 2-4
 * non-overlapping pieces — is written as two overlapping natural-width word
 * compares. Denied, every run compare is the constant-length `memcmp` this
 * compiler emitted before abi 58, byte for byte apart from the
 * `<PREFIX>_RUN_WORDS` stamp line. It reads exactly the same bytes either way,
 * so it changes no answer and is masked out of `rx_info.flags`;
 * `<PREFIX>_RUN_WORDS` counts what the emitter did. Deny-only (D122 addendum
 * 2 (4)). A `#define` for bit 32's reason. */
#define PCREC_NO_RUN_OVERLAP PCREC_BIT(43)
/* [OPT-LITSCAN] S4 C3 `-fno-req-run-fold` — deny the CASELESS NECESSARY RUN
 * (docs/spec/tuning.md §2.39, docs/design/literal_scan/litscan_s4.md §2.3). The
 * necessary-run analysis admits, beside a single byte, a position whose byte
 * set is one two-member cube (a caseless letter `[Ss]`, `[jk]`, an
 * alternation's one-bit hull), ranks every run by the information its
 * positions carry, and the run pre-check compares such a run masked, scanning
 * a two-member position as two streams. Denied, the analysis is the pre-row
 * one: single bytes only, ranked by length, byte for byte the facts and
 * program this compiler emitted before abi 59 apart from the stamp lines. A
 * FACT-LEVEL deny (D126 Q3): `req_whole_run`/`req_run` lose their masked
 * form for every consumer. It changes no answer either way, so it is masked
 * out of `rx_info.flags`; `<PREFIX>_REQ_RUN`'s `/mask` suffix records what
 * the analysis found. A `#define` for bit 32's reason. */
#define PCREC_NO_REQ_RUN_FOLD PCREC_BIT(44)
/* [K82] bit 45, RETIRED as an axis ([MEMFN] R17-b' B3b; docs/spec/tuning.md
 * §2.40): RESERVED, and an ALIAS of the memfn kit's deny
 * `--memfn=no-pres-set-lead` (Q-R17P-19). The pre-check's `set-leads` shape is the kit's PRES row P4: where
 * a necessary run's pre-check is emitted and a byte of the necessary SET is
 * rarer than the run's scan member under the active byte-rate (under none, a
 * byte against a two-member pair), the artifact tests that byte's `memchr`
 * first and the run after it. Setting this bit is EXACTLY that deny: the
 * compile rewrites it into `pcrec_options.memfn` (`no-pres-set-lead`
 * appended) and clears it, so the artifact is the deny's byte for byte and
 * `rx_info.flags` carries neither. Denied, the run pre-check alone, the
 * abi-59 program; `<PREFIX>_REQ_WHY` reads `emitted` either way. A `#define`
 * for bit 32's reason. */
#define PCREC_NO_REQ_SET_LEAD PCREC_BIT(45)

/* [K82] (B) the run pre-check's HANDOFF (docs/spec/tuning.md §2.41). Where a
 * necessary run's pre-check is emitted in front of a DFA scan (a DFA body, or
 * the VM hybrid's first prefilter call) and the run sits at most K bytes
 * after any match's start, the body begins its scan at the pre-check's first
 * hit minus K instead of at the startpos, where no match can begin earlier.
 * Denied, the pre-check only discards (the abi-60 program). It changes no
 * answer and no give-up either way, so it is masked out of `rx_info.flags`;
 * `<PREFIX>_REQ_HANDOFF` records K, or "none". A `#define` for bit 32's
 * reason. */
#define PCREC_NO_REQ_HANDOFF PCREC_BIT(46)

/* [START-SET] the candidate table's start-set rows (docs/spec/tuning.md
 * §2.42, D148). The VM HAT: a prefilter-less VM attempt loop whose
 * pattern cannot match empty seeks the next byte that can begin a match
 * (the `start_set` fact) before its first attempt and after each failed
 * one, instead of attempting at every position. It removes only attempts
 * that fail, so no answer moves; a step, work or capacity give-up the
 * skipped attempts would have hit can become the answer (docs/spec/
 * match_api.md §3.1). And the DFA HAT: a seeded DFA scan's start-state
 * skip tests the start set instead of the start state's wider escape set,
 * re-seeding where it moved. Masked out of `rx_info.flags`;
 * `<PREFIX>_VM_START_SCAN` and `<PREFIX>_DFA_PREFILTER` record the rows.
 * Deny only (D148 Q3).
 * A `#define` for bit 32's reason. */
#define PCREC_NO_START_SET PCREC_BIT(47)

/* [MEMFN] pcrec's ONE axis for the search-code kit (memfn/CLAUDE.md "ONE SIMD
 * switch", D147 addenda 6-7; docs/spec/tuning.md is the knob's home, this
 * comment is its contract). `-fno-memfn-simd`/`-fmemfn-simd` is the pair;
 * the axis is OFF BY DEFAULT until the SIMD hold lifts, so `PCREC_NO_MEMFN_SIMD`
 * only states the default and `PCREC_FORCE_MEMFN_SIMD` asks for the
 * hardware-optimized forms the kit may render (an artifact that MAY NOT
 * EXECUTE ELSEWHERE). The force bit (with `memfn_simd`, the CPU list)
 * selects the compile's CPU target; pcrec states that target to the kit on
 * every art and the artifact carries the kit's guard and region for it
 * (docs/spec/match_api.md §6.3.10¶14-¶15).
 * Both bits are masked out of `rx_info.flags` by `emit_info_def`'s
 * `strategy_denials` mask (src/gen/emit_dfa.c; docs/spec/tuning.md §2's
 * `rx_info.flags` rule: every axes.def bit, force bits included, unless
 * named kept), for the mask's own reason: the artifact must not move a
 * byte over a switch that selects only what the kit renders.
 * A `#define` pair for bit 32's reason. */
#define PCREC_NO_MEMFN_SIMD PCREC_BIT(48)
#define PCREC_FORCE_MEMFN_SIMD PCREC_BIT(49)

/* [ART-POSS-ARMS] the two possessify ARMS (docs/spec/tuning.md §2.44/§2.45,
 * docs/design/poss_arms.md §9). Each widens which quantifiers the VM's
 * possessification (and the free discharge, which asks the same verdict)
 * proves possessive-equivalent; neither changes an answer, both can move
 * emitted program text, and `<PREFIX>_VM_POSS_ARMS` records which arm a
 * verdict needed (a denied arm's bit is 0).
 *
 * `-fno-poss-ctx-follow` denies ARM A, a context gate (`\b`, `\B`, a
 * one-character lookaround) in a quantifier's follow. It is
 * ENGINE-SELECTING and KEPT in `rx_info.flags`: denying it can keep an
 * atomic group or possessive suffix in the tree (`\w++\b`), which moves
 * `RX_ENGINE` to "vm", and `--engine=dfa` plus the denial REFUSES.
 *
 * `-fno-poss-bref-first` denies ARM B, a backreference's FIRST read from
 * its groups. It is answer-identity-preserving and MASKED: a backreference
 * is VM-only, so the arm can never move `RX_ENGINE` (the tripwire
 * `reject_engine_dfa_bref_nocaptures`, tests/reject/, guards that premise).
 * Deny only. A `#define` pair for bit 32's reason. */
#define PCREC_NO_POSS_CTX_FOLLOW PCREC_BIT(50)
#define PCREC_NO_POSS_BREF_FIRST PCREC_BIT(51)

/* [OPT-REVEND] `-fno-rev-end` -- deny the REVERSE-FROM-END locator
 * (docs/spec/tuning.md §2.46): for a pattern every match of which ends at the
 * subject's end, or just before a final newline (`$`, `\Z`, `\z` outside
 * multiline), the search walks the artifact's own reverse machine back from
 * those ends instead of scanning the subject forward; `<PREFIX>_DFA_SCAN`
 * reads `"rev-end"` where it applies. Answer-identical, so the bit joins the
 * derived strategy mask (masked out of `rx_info.flags`). Deny only. A
 * `#define` for bit 32's reason. */
#define PCREC_NO_REV_END PCREC_BIT(52)

/* [START-LANDING] `-fno-start-width` and `-fno-start-landing` -- deny the two
 * start-recovery rows that answer without the reverse pass
 * (docs/spec/tuning.md §2.19): `end-minus-width` (every match has one byte
 * width W, so the start is the end minus W) and `landing` (the start is where
 * the forward scan's prefilter last landed); `<PREFIX>_DFA_START` reads
 * `"end-minus-width"` / `"landing"` where they apply. Each removes its row and
 * the walk falls to the next; where both apply, only the two together reach
 * the reverse pass. Answer-identical, so both bits join the derived strategy
 * mask (masked out of `rx_info.flags`). Deny only. `#define`s for bit 32's
 * reason. */
#define PCREC_NO_START_WIDTH   PCREC_BIT(53)
#define PCREC_NO_START_LANDING PCREC_BIT(54)

/* [D164 B3] `-fno-rev-end-onewalk` -- deny the ONE-WALK forms of the `rev-end`
 * locator (docs/spec/tuning.md §2.50; docs/design/endmark.md §R.1): `one-seed`
 * (one seed chosen by the subject's last byte, where no match can end by
 * consuming a final newline), `tagged` (the match-end mark lowered in every
 * machine, one walk whose accept carries the mark distance) and `two-seed`
 * without tie code. Denied, a `$`/`\Z` artifact keeps the two-seed walk with
 * its tie code. Answer-identical, so the bit joins the derived strategy mask
 * (masked out of `rx_info.flags`). Deny only. A `#define` for bit 32's
 * reason. Bit 55 is the kit's (`-fno-kit-size-drop`, R17-b). */
#define PCREC_NO_REV_END_ONEWALK PCREC_BIT(56)

/* [LANDWALK] `-fno-landmark-walk` -- deny the LANDMARK WALK locator
 * (docs/spec/tuning.md §2.54): for a one-branch pattern with a required
 * byte class L whose bytes the pattern's prefix P before it can never
 * consume, the search finds each occurrence of L and walks the artifact's
 * own reverse machine of P·L back from it to the leftmost start, then runs
 * the anchored machine once from there, instead of stepping the forward
 * machine over every byte; `<PREFIX>_DFA_SCAN` reads `"landmark-walk"` where
 * it applies. Answer-identical, so the bit joins the derived strategy mask
 * (masked out of `rx_info.flags`); a PUBLIC deny because the walk can be
 * slower where L is dense (one walk and one anchored run per occurrence).
 * Deny only. A `#define` for bit 32's reason. */
#define PCREC_NO_LANDMARK_WALK PCREC_BIT(57)

/* [CHECKERS] U3 (D206) `-fno-long-lookaround-dfa` -- deny the DFA's checker
 * product for a LONG lookaround (docs/spec/tuning.md §2.57): row 2 of the
 * lookaround lowering table (§2.32), a lookaround row 2 admits and row 1
 * (the context node) does not take: a body that is not a set of single
 * one-byte characters (longer, nullable, or non-ASCII under `-e utf8`), or
 * any admitted body when `-fno-ctx-node` denies row 1. Denied, such a
 * lookaround keeps its VM sub-match, as before the checker product. It
 * accepts exactly the same subjects either way, so it is masked out of
 * `rx_info.flags`. Row 1 is not affected. Deny only. A `#define` for bit
 * 32's reason. */
#define PCREC_NO_LONG_LOOKAROUND_DFA PCREC_BIT(58)

/* [ENG-BREP] the counter rung's UNROLL FACTOR, K (counterk_design.md §4.1;
 * eng_brep_design.md §4.5's "K must not become a per-pattern heuristic in v1",
 * held strictly by D47's ADDENDUM). ONE per-artifact constant: every
 * quantifier in a pattern unrolls by the same K, with no per-quantifier
 * variation of any kind. The downward clamp that would have varied it moved
 * whole to plan row [ENG-CLAMP].
 *
 * A TUNING AXIS, and the value parameter of the deny flag above. K = 0 means
 * the built-in default (PCREC_DEFAULT_UNROLL_K, D47.2). */
enum {
    PCREC_UNROLL_K_DEFAULT = 0
};

/* [CC-DIFF] STEP 2 — the four rungs of `pcrec_options.vm_entry_shape`, in the
 * dial's own direction (min size .. max speed). The field's own comment below
 * carries the derivation, the legality rule and the measurement; these are
 * only its spelling. AUTO (0) is the default and lets the size term choose. */
enum {
    PCREC_VM_ENTRY_AUTO    = 0,
    PCREC_VM_ENTRY_PLAIN   = 1,  /* one body, six framed entries          */
    PCREC_VM_ENTRY_SHARED  = 2,  /* one body, three forwards, no frames   */
    PCREC_VM_ENTRY_FORWARD = 3,  /* three bodies, three forwards          */
    PCREC_VM_ENTRY_INLINE  = 4   /* six bodies — [CC-DIFF] STEP 1(a)      */
};

/* [OPT-DIAL] the five positions of `pcrec_options.tune`, in the dial's own
 * direction (min size .. max speed). The field's own comment below carries
 * what the dial IS and what it may not do; these are only its spelling, and
 * the NUMBERS are the surface — the alias tokens below are what the stamp
 * carries and what a `.rxt` `config` block may write. */
enum {
    PCREC_TUNE_MIN_SIZE  = -2,   /* "min-size"  */
    PCREC_TUNE_SIZE      = -1,   /* "size"      */
    PCREC_TUNE_BALANCED  =  0,   /* "balanced" — today's defaults, byte for byte */
    PCREC_TUNE_SPEED     =  1,   /* "speed"     */
    PCREC_TUNE_MAX_SPEED =  2    /* "max-speed" */
};

/* [ENTRY-TABLE] E1 — the spellings of the three PART-LAYOUT controls
 * (`pcrec_options.part_layout`, `.part_inline_rank`, `.part_residual`; the
 * fields' own comments below say what they decide; docs/spec/tuning.md
 * §2.51-§2.53 is the contract). A PART is a static function an artifact's
 * entries call (the VM hybrid's embedded search, a compound's parts); its
 * layout is whether each caller gets a copy (`inline`) or calls one
 * out-of-line body (`shared`). Every value answers identically.
 *
 * The four part CLASSES, each a 2-bit slot of `part_layout`. `find` and `wrap`
 * have no subject yet (the iterator and the wrappers' static twins are not
 * built): a value for either is accepted and lays out nothing. */
enum {
    PCREC_PART_PREFILTER = 0,   /* "prefilter": the VM hybrid's embedded DFA search */
    PCREC_PART_COMPOUND  = 1,   /* "compound": a compound artifact's parts */
    PCREC_PART_FIND      = 2,   /* "find": the iterator's parts */
    PCREC_PART_WRAP      = 3,   /* "wrap": static twins of wrappers and residuals */
    PCREC_PART_NCLASS    = 4
};
/* A class value, and the residual's: 0 is UNSET (the dial's preset decides,
 * and with no preset value the control is inert), never a layout. */
enum {
    PCREC_PART_UNSET  = 0,
    PCREC_PART_AUTO   = 1,      /* "auto": the owner's default layout */
    PCREC_PART_SHARED = 2,      /* "shared": one out-of-line body, noipa
                                   (noinline where the compiler has none) */
    PCREC_PART_INLINE = 3       /* "inline": always_inline into each caller */
};
/* The rank threshold: a part whose hottest call site ranks at or above it is
 * inlined. The ranks are properties of the call site (docs/spec/tuning.md
 * §2.52): R3 inside a per-attempt loop, R2 once per call, R1 on a subset of
 * calls, R0 on an error or fallback path. */
enum {
    PCREC_PART_RANK_UNSET    = 0,
    PCREC_PART_RANK_NONE     = 1,   /* "none": inline nothing by rank */
    PCREC_PART_RANK_R3       = 2,
    PCREC_PART_RANK_R2       = 3,
    PCREC_PART_RANK_R1       = 4,
    PCREC_PART_RANK_R0       = 5,
    PCREC_PART_RANK_MEASURED = 6    /* "measured": the measurement set's threshold */
};
/* Read and write one class's slot of `pcrec_options.part_layout`. */
#define PCREC_PART_LAYOUT_GET(word, cls) \
    ((int)(((word) >> (2u * (unsigned)(cls))) & 3u))
#define PCREC_PART_LAYOUT_SET(word, cls, v)                                   \
    ((word) = (uint32_t)(((word) & ~(3u << (2u * (unsigned)(cls)))) |        \
                         (((uint32_t)(v) & 3u) << (2u * (unsigned)(cls)))))

/* [M4.5b] (docs/design/backtracking_vm/engine_m4.md §5.6): the per-pattern engine override.
 * AUTO is APPROACH §2's "automatic per pattern"; the other two are diagnostic
 * (reproduce a bug, measure the hybrid against VM-only) and REFUSE cleanly
 * rather than falling back silently. PCREC_ENGINE_VM additionally DISABLES
 * the DFA prefilter (D44/R21 E-6), which is what makes it an independent
 * second derivation of the match span rather than an echo of the DFA's. */
enum {
    PCREC_ENGINE_AUTO = 0
};

/* [ABI-NS] (D60 addendum, 2026-08-18): PCREC_ENGINE_DFA/PCREC_ENGINE_VM are
 * `#define`d here, NOT `enum` members like PCREC_ENGINE_AUTO above, and that
 * is a forced choice, not a style pick. Every generated artifact ALSO emits
 * `#define PCREC_ENGINE_DFA 1` / `#define PCREC_ENGINE_VM 2` (its
 * PCREC_RX_ABI_H block, src/gen/emit_dfa.c) naming `rx_info.engine`'s
 * contract, byte-identical to the two lines below on purpose — an artifact
 * must stay self-contained (no dependency on pcrec.h, top-level CLAUDE.md),
 * so it cannot simply reference this header's spelling. A consumer TU that
 * includes BOTH this header and a generated artifact's header therefore sees
 * the SAME name declared twice; two identical `#define`s of one name are a
 * silent no-op redefinition (measured: no diagnostic under
 * `-Wall -Wextra -Werror`), regardless of which file is included first. An
 * `enum` member here would NOT be safe the same way: `#define PCREC_ENGINE_DFA
 * 1` from an artifact's header, included BEFORE this one, textually rewrites
 * this file's own `PCREC_ENGINE_DFA = 1,` enumerator to `1 = 1,` -- a hard
 * compile error, verified directly. Keep these two byte-identical to
 * emit_dfa.c's emission if either side's spelling ever needs to change. */
#define PCREC_ENGINE_DFA 1
#define PCREC_ENGINE_VM  2

/* [M4.5b] `step_budget`'s sentinels (engine_m4.md §4.6). The default is a
 * BRING-UP PLACEHOLDER: D12 rules that budgets come from measured medians and
 * [M4.6] is where the measurement happens. */
enum {
    PCREC_STEP_BUDGET_DEFAULT = 0,   /* emit the compiled-in default (500,000,000, D51; docs/spec/limits.md) */
    PCREC_STEP_BUDGET_NONE    = -1   /* --fno-step-budget: emit no counter */
};

/* [ENG-BREP counter-K] `work_budget`'s sentinels, the same shape as the pair
 * above (D47 SECOND ADDENDUM settlement 4; default ruled at D49). The THIRD
 * bound: per-iteration forward work the fail label never sees — frames
 * discarded at a cut, and iterations of a frameless scan. A step is still one
 * backtrack resumption and this counter never touches it.
 *
 * There is deliberately NO `--fno-work-budget`: v1 rides ONE existence gate,
 * so `--fno-step-budget` suppresses both counters (D49's manager-accepted
 * conventions). That keeps tests/vm/run_vm_tests.sh's no-counter pin true as
 * written, and splitting the gate later is purely additive. `_NONE` exists
 * anyway because it is what that single gate SETS this field to. */
enum {
    PCREC_WORK_BUDGET_DEFAULT = 0,   /* emit the compiled-in default (1,000,000,000, D49; docs/spec/limits.md) */
    PCREC_WORK_BUDGET_NONE    = -1   /* no work counter (rides --fno-step-budget) */
};

typedef struct {
    const char *prefix;      /* C identifier prefix for generated symbols; default "rx" */
    int         encoding;    /* PCREC_ENC_* */
    uint64_t    flags;       /* PCREC_CASELESS | PCREC_EMIT_MAIN | ... (D43.2/D44.8,
                                 [M4.4]: BREAKS the prior separate `caseless`/`emit_main`
                                 int fields into bits of one word — one representation of
                                 each boolean fact end to end, CLI parse through this field
                                 through the generated rx_info.flags, §5 match_api_m4.md).
                                 PCREC_CASELESS: match case-insensitively (ASCII letters
                                 only — Unicode folding is module 'utf8', M5). Compiled
                                 AWAY into the automaton's byte classes: the generated code
                                 carries no flag, no branch and no case conversion, and its
                                 entry point has the same signature either way (D18). That
                                 zero-cost claim is scoped to the ASCII tier's constructs:
                                 backreferences under (?i) (module 'backrefs', and the M4 VM
                                 before them) compare captured SUBJECT text at run time and
                                 are where it gets re-examined (D23).
                                 PCREC_EMIT_MAIN: append a standalone main() to the .c. */
    const char *header_name; /* name used in the generated #include "...";
                                NULL = self-contained .c (declarations inlined,
                                h_src not produced) */
    int         engine;      /* [M4.5b] PCREC_ENGINE_* (default AUTO) */
    int64_t     step_budget; /* [M4.5b] backtrack resumptions the emitted VM
                                 will spend before returning <PREFIX>_ERR_STEPS;
                                 PCREC_STEP_BUDGET_DEFAULT / _NONE. A GENERATION
                                 AXIS, not a runtime parameter (D18) — and the
                                 only shape the frozen rx_matchfn signature
                                 leaves open (engine_m4.md §4.6). Ignored on a
                                 DFA artifact, which cannot backtrack. */
    int64_t     work_budget; /* [ENG-BREP counter-K] work units the emitted VM
                                 will spend on forward work the fail label does
                                 not see before returning <PREFIX>_ERR_WORK;
                                 PCREC_WORK_BUDGET_DEFAULT / _NONE. A GENERATION
                                 AXIS like step_budget, and a SEPARATE counter
                                 from it (D47 SECOND ADDENDUM settlement 4):
                                 one unit per frame discarded at a cut, one per
                                 frameless scan iteration. Ignored on a DFA
                                 artifact, which does neither. */
    int         unroll_k;    /* [ENG-BREP] the counter rung's unroll factor K:
                                 one emitted body copy per K iterations.
                                 PCREC_UNROLL_K_DEFAULT (0) = the built-in
                                 PCREC_DEFAULT_UNROLL_K. A TUNING AXIS; one
                                 value per artifact, never per quantifier
                                 (D47 ADDENDUM). Ignored on a DFA artifact and
                                 wherever the counter rung is not selected. */
    /* [CC-DIFF] STEP 2 — THE VM ENTRY SHAPE, AS AN ORDINAL RUNG.
     *
     * WHAT IT SELECTS. A VM artifact's six entries (`<prefix>_search`,
     * `_search_in`, `_match`, `_match_in`, `_match_caps`, `_match_caps_in`)
     * sit on three thin `_run` helpers which sit on one matcher body,
     * `<prefix>_match_anchored`. STEP 1(a) put `always_inline` on every one
     * of those helpers on a FRAMELESS artifact, which deletes the entry's
     * 152-byte frame, its stack-protector canary and its out-of-line call —
     * measured 0.611 on `dig-upto-16` — and, because six entries each honour
     * it, replicates the matcher body SIX TIMES. On a small program that
     * SHRINKS the artifact (.text 1,561 -> 1,417 B). On an [ENG-ISL] island
     * of width 256 it costs x6.5 `.text` and x6.6 gcc for 16% of run time
     * (docs/dev/lanes/isl1_report.md §12.2). The copy count is therefore a
     * DIAL, not a fact, and this is its per-artifact control.
     *
     * THE RUNGS, ordered min-size .. max-speed, which is the direction
     * [OPT-DIAL]'s dial runs in:
     *
     *   1 PLAIN     no attribute anywhere — the pre-[CC-DIFF] shape. One
     *               matcher body, six entries, each with its frame, canary
     *               and call.
     *   2 SHARED    the matcher body `noinline` (ONE copy, called), the thin
     *               helpers inlined, and the three un-suffixed entries
     *               emitted as plain FORWARDS to their `_in` siblings
     *               through a static empty descriptor — no local whose
     *               address escapes, so no frame and no canary.
     *   3 FORWARD   the same forwards, matcher inlined: THREE copies, in the
     *               three `_in` entries.
     *   4 INLINE    what [CC-DIFF] STEP 1(a) shipped: SIX copies.
     *
     * 0 = AUTOMATIC, and automatic is what every caller that predates this
     * field gets: the emitter picks the rung from the artifact itself, by the
     * size term `VM_INLINE_CHAIN_MAX_BYTES` — spelled without a `PCREC_`
     * prefix, because it is `emit_vm.c`'s own home row in
     * `src/core/limits.def` and not a caller-visible name ([REVW.5]: this
     * comment invented the prefix, so a caller who grepped for it found
     * nothing). Its VALUE is readable through `pcrec_limits_tsv` below, like
     * every other row; there is no lever for it other than this field.
     *
     * WHERE A RUNG IS NOT LEGAL IT IS NOT TAKEN, and that is a SELECTION
     * OUTCOME, never a refusal — the same rule `-fno-altcls-factor` and the
     * island axis follow. Rungs 2-4 need a FRAMELESS artifact (gcc refuses
     * `always_inline` on a function containing a computed goto, and a framed
     * artifact's storage is live, so inlining deletes nothing and only
     * inflates the entry — STEP 0 measured 1.032 there). Rungs 2 and 3 need
     * more than that: the forward binds a NULL descriptor, so they are taken
     * only where the artifact provably never WRITES the working storage —
     * no `<PREFIX>_PUSH`, no linked call, and no `<PREFIX>_SET` (the trail is real
     * storage even on a frameless artifact: `(abc)(def)` is frameless and
     * saves two capture slots). A request the artifact cannot honour falls
     * back to the highest rung it can, and every rung ANSWERS IDENTICALLY.
     *
     * NOT A BIT of `flags`: it is an ORDINAL, like `unroll_k`, and it is
     * documented at docs/spec/tuning.md §2.21 with the measurement that
     * placed the size term. */
    int         vm_entry_shape;
    int         frame_capacity; /* [M4.5b] <PREFIX>_BT_FRAMES, the resume-stack
                                 capacity (engine_m4.md §4.5's SECOND bound);
                                 0 = let the compiler size it (exactly, where
                                 the pattern's dynamic depth is statically
                                 bounded; the default otherwise). */
    /* [ART-SIZE] THE TWO EMITTED-SIZE CAPS' RAISE-ONLY OVERRIDES (D84 ruling
     * 1; src/core/limits.h carries the defaults and the derivations).
     * 0 = the built-in PCREC_MAX_VM_EMIT_CODE_BYTES / PCREC_MAX_EMIT_BYTES.
     *
     * RAISE-ONLY: a value BELOW the built-in default is refused as a
     * malformed option rather than honoured. A lower cap is not a use case
     * this row has a measurement for, and — the reason that matters — a
     * raise-only flag cannot be used to MANUFACTURE a refusal, so no caller
     * can turn these into a way to make someone else's build fail.
     *
     * The effective values are STAMPED on every artifact
     * (`<PREFIX>_MAX_EMIT_CODE_BYTES`, `<PREFIX>_MAX_EMIT_BYTES`), because a
     * selection fact is unconditional (D81) and a reader of an artifact
     * should be able to see which limits it was built under.
     *
     * WHERE A REAL BUILD SETS THESE is the pattern-source file's `config`
     * block (D84 addendum 3, dd13_format/usecases_and_outline.md §2 wave 3):
     * per target, declared beside the pattern, applied to everything built
     * with that config, and visible to whoever reads the file next. The CLI
     * flags serve the single-pattern case and the test harness. */
    uint64_t    max_emit_code_bytes;
    uint64_t    max_emit_bytes;

    /* [LIM-2] N1 GENERALIZES THE SAME RAISE-ONLY SHAPE onto four more caps,
     * all of them COMPILE budgets (what the compiler itself spends analyzing
     * a pattern) rather than the pair above's SIZE caps (what the emitted
     * artifact costs a caller). Same rule as `max_emit_code_bytes`/
     * `max_emit_bytes`: 0 means "the built-in default"
     * (`PCREC_MAX_NFA_STATES` / `PCREC_MAX_DFA_STATES_GOTO` /
     * `PCREC_MAX_SUBSET_ELEMS` / `PCREC_MAX_AUTO_DFA_ELEMS`,
     * src/core/limits.def), and a value BELOW that default is refused as a
     * malformed option rather than honoured, by `pcrec_compile` and the CLI
     * alike (RAISE-ONLY: one declaration per lever, src/core/raise_only.def,
     * read by the accessor, the library's refusal and the CLI's table). `PCREC_MAX_DFA_STATES_TABLE` is DELIBERATELY
     * ABSENT from this list: its consumer is the table-engine's EMITTED cell
     * type, a C `short`/`unsigned short` (src/gen/emit_dfa.c), so the cap is
     * a structural fact about what the ARTIFACT can represent rather than a
     * tunable compiler analysis budget, and raising the CHECK past what the
     * emitted format can hold would be a lever whose numerator lies. See
     * docs/spec/limits.md §3.3/§3.6 and docs/dev/lanes/n1budget_report.md
     * for the survey and the derivation of `PCREC_MAX_AUTO_DFA_ELEMS`'s
     * default. */
    uint64_t    max_nfa_states;
    uint64_t    max_dfa_states_goto;
    uint64_t    max_subset_elems;
    /* [LIM-2] N1's own new cap: the AUTO route's DFA-attempt work budget, in
     * K7's already-counted subset-element unit (`Ctx.subset_elems`). Applies
     * ONLY under `--engine=auto` (the default); an explicit `--engine=dfa`
     * request is unaffected and pays the full `max_subset_elems`/
     * `PCREC_MAX_SUBSET_ELEMS` cap above -- the caller asked for the DFA
     * engine specifically and accepts its full cost. Over budget under auto,
     * the DFA attempt is abandoned and the compile falls back to the VM
     * through the SAME `dfa_overflowed` umbrella a hard `PCREC_MAX_SUBSET_
     * ELEMS` refusal uses (SEL-1) -- today's engine selections do not move,
     * because the default sits above every corpus/bench artifact's measured
     * spend (docs/dev/lanes/n1budget_report.md). */
    uint64_t    max_auto_dfa_elems;

    /* [OPT-4] AN ADVISORY SIZE WARNING, and the word advisory is the whole
     * design (Frank, 2026-08-29). When an ACCEPTED artifact's total emitted
     * bytes exceed this, pcrec writes ONE line to stderr naming the size, this
     * limit, and the stamps that explain it — and then returns the artifact.
     * It never refuses, never changes what is emitted, and is not an
     * optimization axis: nothing selects on it and no artifact records it.
     *
     * WHY A WARNING AND NOT A LOWER CAP. The caps above are raise-only
     * precisely so no caller can manufacture someone else's refusal; a
     * lowerable cap would undo that. A warning gives the same early notice
     * with none of the authority — the build still succeeds, so a config that
     * sets it can never break a downstream consumer.
     *
     * 0 DISABLES IT. The default is `PCREC_DEFAULT_WARN_EMIT_BYTES`
     * (250,000 total bytes), chosen well under
     * `PCREC_MAX_EMIT_BYTES` so the line arrives while a pattern can still be
     * changed rather than at the moment it is refused. Unlike the caps this is
     * NOT raise-only: lowering it is exactly what a project that wants tighter
     * notice should do, and lowering a warning cannot fail anyone's build. */
    uint64_t    warn_emit_bytes;

    /* [DD-13b.W1.2] THE ARTIFACT'S NAME — what `rx_info.name` reports.
     *
     * A `.rxt` source's pattern BLOCK may carry a `name`, and a `target`
     * names one; the artifact built from it should be able to say which
     * definition it IS, independently of the symbol prefix a build happened
     * to choose. `prefix` answers "what are my symbols called"; this answers
     * "what am I".
     *
     * NULL MEANS "use `prefix`", and that is the whole of the rule Frank
     * ruled at format_design §6.3: NO ARTIFACT EVER CARRIES A NULL NAME.
     * Every invocation that predates this field — every CLI compile without
     * `--source`, every library caller — therefore stamps its own prefix and
     * needs no edit, and the emitter has no NULL case to get wrong.
     *
     * It is a NAME, not a symbol: it is emitted as a string literal and no
     * generated identifier is derived from it, so it is unconstrained by C
     * identifier syntax. `.rxt`'s own `name` grammar (docs/spec/rxt_format.md)
     * is stricter, and that is that format's rule rather than this field's. */
    const char *name;

    /* [OPT-DIAL] THE SPEED-VS-SIZE DIAL — an ORDINAL in −2..+2, 0 the
     * default middle (docs/design/opt_dial_design.md, D103; the contract is
     * docs/spec/tuning.md §5).
     *
     * A dial position is a claim about the CALLER's preference, never about
     * the pattern. It does not decide anything per pattern: it sets the
     * PARAMETERS that existing per-pattern mechanisms then spend (the
     * `[ART-SIZE]` ladder still chooses K per pattern; the dial moves its
     * materiality bar and the threshold above which it runs at all).
     *
     * **THE POLICY TABLE IS PINNED** (D103 point 1): a position's switch set
     * changes only by an explicit ruled diff to `docs/spec/tuning.md` §5,
     * never because a measurement lands, so the same `--tune=N` compiles to
     * the same switch set across releases. `src/core/tune.c` is its one home.
     *
     * **POSITION 0 IS A STRUCTURAL NO-OP.** Every cell of its row is the
     * em-dash sentinel, so an artifact built at `balanced` is byte-identical
     * to one built with no flag at all — which is an acceptance cell
     * (`tests/codegen/run_tune_dial.sh`), not a promise.
     *
     * **EXPLICIT PER-SWITCH FLAGS BEAT THE DIAL WHERE A SPELLING EXISTS**
     * (Frank, 2026-09-16, ruling on §7.2a option 3). Three of the axes the
     * dial moves are DENY-ONLY with no force twin and two have no CLI
     * spelling at all, so the property is narrowed in the spec to exactly
     * that clause rather than quietly restated in full.
     *
     * ANSWER-PRESERVING BY ITS OWN ACCEPTANCE CRITERION: every position
     * answers identically over the whole corpus, and no position may move
     * the REFUSAL SET in either direction. That is why there is no
     * `rx_info` mirror — nothing at run time behaves differently because of
     * it, so a mirror would be a field no consumer can act on. The artifact
     * records the request in the compile-time stamp `<PREFIX>_TUNE`. */
    int         tune;
    /* [REL-1.11] (2026-09-21) THE ENABLED FEATURE-MODULE SET, the library's
     * own promotion of the CLI's `--features` lever (D20's "promote a
     * library channel later if a real caller wants one" — this is that).
     * Same spec vocabulary `--features` accepts: a comma-separated list of
     * module names exactly as `pcrec --list-syntax`'s `module` column
     * spells them, the frozen named set `"std1"` (D37), `"all"`, or
     * `"none"`. An unknown name is refused BY NAME (the `--flavour` rule),
     * surfaced through `pcrec_error` exactly as any other compile-time
     * refusal — the CLI's own `--features: <text>` stderr line quotes this
     * SAME wording, just prefixed.
     *
     * NULL MEANS "MAKE NO REQUEST" — deliberately NOT the CLI's own bare-
     * invocation default (`std1`). A caller who links this library
     * directly and never sets this field gets today's unchanged raw
     * default (no module gated on), which is what every existing
     * `pcrec_compile()` caller in this tree already assumes; asking for
     * the CLI's own bare-invocation behaviour is one explicit line
     * (`opt.features = pcrec_default_features;`, `src/parse/enabled.c`
     * declares it, or the literal `"std1"`). The CLI itself always
     * resolves and assigns a concrete value here before compiling — it
     * never leaves this field NULL — so a bare `pcrec` invocation is
     * unaffected by this rule either way.
     *
     * PER-CALL, NOT PROCESS-GLOBAL (D19): applying this field does not
     * touch any shared state, so two concurrent `pcrec_compile()` calls
     * asking for different sets cannot race — see `Ctx.enabled_features`'s
     * own comment (src/core/internal.h) for the mechanism. This is a
     * NARROWER promise than `--features` at the CLI, which ALSO installs
     * a process-global the CLI's own query surfaces
     * (`--probe-ask`/`--count-groups`/`--list-source`) still read; this
     * field affects only the one `pcrec_compile()` call it is passed to. */
    const char *features;

    /* [FINDINGS] B2 (docs/spec/findings.md, design §5.3): THE ANALYSIS a
     * compile reads its subject-aware rates from — a BUNDLE NAME, resolved
     * through three stops in order: the bundles in `analysis_source` (S1),
     * then the file `DIR/<name>.rxt` for each DIR of `analysis_dirs` in
     * order (S2), then the analyses built into this library (S3). The chain
     * then follows each bundle's `include`, and always ends in the built-in
     * `default`. NULL MEANS NONE: the chain is `default` alone, which is
     * byte-identical to a compile that predates these fields.
     *
     * An analysis changes SPEED, never an answer or a give-up: every rate a
     * compile reads chooses among choices already proven sound. A name that
     * resolves nowhere, a malformed bundle, or an include cycle REFUSES the
     * compile through `pcrec_error`, naming the stops searched.
     *
     * Names are lowercase (`[a-z][a-z0-9_-]*`). `analysis_dirs` is a
     * NULL-terminated list, NULL for none. `analysis_source` is `.rxt` TEXT
     * (`analysis_source_len` bytes) parsed in the no-filesystem mode: a
     * `lib "..."` or `include "..."` line in it is refused, so the buffer
     * opens no file. Each field is independent of the others; a caller with
     * no filesystem passes `analysis_source` and/or relies on the built-in
     * analyses.
     *
     * The chosen bundle is disclosed: its NAME is stamped into every
     * artifact built under it (`<PREFIX>_FINDINGS`, `rx_info.findings`). */
    const char        *analysis;
    const char *const *analysis_dirs;
    const char        *analysis_source;
    size_t             analysis_source_len;

    /* [MEMFN] RQ-1 THE KIT'S OPTION STRING (`--memfn=`; docs/design/memfn/
     * integration.md §R4.4.1): ONE opaque, comma-separated string, e.g.
     * "no-NAME" to deny a kit row. pcrec never splits or looks up an option
     * in it: it is validated once per compile by the kit's own parser
     * (`mf_opts_check`, whose refusal text pcrec shows unchanged) and copied
     * into every delegated site. NULL or "" means none. An option that
     * belongs to the SIMD layer is accepted and INERT under
     * `-fno-memfn-simd` (the default). It is not a flag bit and does not
     * move `rx_info.flags`. */
    const char        *memfn;

    /* [ENTRY-TABLE] E1 THE PART-LAYOUT CONTROLS (docs/spec/tuning.md
     * §2.51-§2.53; the spellings are the enums above). Each decides how the
     * artifact's PARTS are linked into their callers, never what they
     * compute, so every value answers identically. Each resolves on its own:
     * the value set here, else the `--tune` position's preset (every preset
     * cell is empty today), else unset; with all three unset, or every set
     * one `auto`/`none`, the artifact is byte-identical to one built without
     * them.
     *
     * `part_layout`: one 2-bit slot per class (`PCREC_PART_LAYOUT_GET`/
     * `_SET`), each `PCREC_PART_UNSET`/`_AUTO`/`_SHARED`/`_INLINE`.
     * `part_inline_rank`: `PCREC_PART_RANK_*`, the threshold for parts whose
     * class value is unset. `part_residual`: `PCREC_PART_UNSET`/`_AUTO`/
     * `_SHARED`/`_INLINE`, the layout of every part neither decided. A part
     * a layout cannot apply to (it cannot be copied, or it has one caller)
     * keeps its default layout, with no attribute added, and is reported
     * in `<PREFIX>_PART_LAYOUT` (`/held`), never refused. A value outside
     * its enum refuses the compile. */
    uint32_t           part_layout;
    int                part_inline_rank;
    int                part_residual;

    /* [MEASURE-SET] M0 (docs/spec/measures.md, docs/design/measure_sets.md
     * §3): THE MEASUREMENT SET a compile reads its machine-side costs from —
     * a NAME (`myset`), a NAME@REV (`myset@1`), or a FILE (any
     * value that is not a legal name, by spelling alone: `./x`, `x.tsv`). A
     * NAME is resolved over `DIR/<name>.measures.tsv` for each DIR of
     * `measures_dirs` in order (NULL-terminated, NULL for none), then the
     * sets built into this library. NULL MEANS THE BUILD'S DEFAULT: the
     * latest committed set.
     *
     * A set changes SPEED, never an answer or a give-up. A set that does not
     * resolve, does not parse, or reuses a committed set's id with other
     * values REFUSES the compile through `pcrec_error`. A set some reader
     * consulted is disclosed in the artifact (`<PREFIX>_MEASURES`,
     * `rx_info.measures`); one nobody consulted leaves both "". */
    const char        *measures;
    const char *const *measures_dirs;

    /* [INLINE-C] stage 2 (docs/spec/match_api.md §11.9, §8.2): THE CODE
     * GRANT — a comma-separated list of the embedded-code languages this
     * call may compile (`"c"`), or NULL (the default) for none. Embedded
     * code in a pattern (``(?C`c: ...`)``) is module
     * `code-<lang>`, and THIS MEMBER IS ITS ONLY LIBRARY DOOR: `features`
     * cannot enable it (its `"all"` does not contain it, and naming it is
     * refused), so a pattern string never becomes code without the caller's
     * say-so. The CLI's `--allow-code=LANGS` sets it. An unknown language
     * is refused through `pcrec_error`. Per call, like `features`. */
    const char        *allow_code;

    /* [XARCH-DEV] P1 THE CPU TARGET LIST of `-fmemfn-simd=LIST`: NULL (the
     * default) means none was given. With `PCREC_FORCE_MEMFN_SIMD` set, NULL
     * is the host family's default list and a LIST is exactly those targets
     * (a family token in it means that family's default list); a LIST
     * without the force bit, or with `PCREC_NO_MEMFN_SIMD`, is refused. The
     * tokens are the kit's, parsed by the kit before any pass runs; an
     * unknown one refuses the compile with the kit's text. One target per
     * list for now (docs/spec/tuning.md §2.43), and it is the artifact's. The
     * CLI sets it from `-fmemfn-simd=LIST`; the flag is renamed at
     * [IFACE-PUSH]. */
    const char        *memfn_simd;

    /* [COVER-CAP] stage 2 THE WINDOW SEARCH'S WIDTH: the widest fixed-width
     * match the window search reports with no matching engine (the artifact
     * stamped `<PREFIX>_DFA_SCAN "cover"`); a wider one runs the engine, with
     * the same answers. 0 = the built-in PCREC_DEFAULT_WINDOW_SEARCH_WIDTH
     * (`pcrec_limits_tsv`); otherwise 1 .. PCREC_ANCHORED_MAX_STATES - 1,
     * and a value outside that is a malformed option (`pcrec_compile`
     * returns -1), never clamped. Settable both ways, not raise-only. A
     * compound part compiles with its parent's value. Answers are the same
     * but cost is not: on a subject dense with near misses a search costs
     * O(n*k) at width k, against the engine's O(n), so a wide width over
     * untrusted subjects accepts that worst case. docs/spec/limits.md
     * §3.12, docs/spec/tuning.md §2.56. */
    int         window_search_width;

    /* [CHECKERS] U3 (D206) THE LOOKAROUND DFA's SIZE DIAL: the cells budget
     * (`PCREC_MAX_LOOKAROUND_DFA_CELLS`, 16,384) a compile whose lookaround
     * the DFA hosts (docs/spec/tuning.md §2.32 row 2) may spend on its
     * machines before that lookaround is DECLINED to the artifact the
     * compiler would have built without it (`<PREFIX>_ENGINE_SEL
     * "declined-lookaround-dfa"`). The same raise-only rule as the caps
     * `max_emit_code_bytes` .. `max_auto_dfa_elems` (0 = the built-in,
     * below it refused): lowering it could only turn more such compiles
     * into today's artifact, or into a refusal under `--engine=dfa`, which
     * is a refusal no caller should be able to manufacture for someone
     * else (D206 addendum `size-dial-direction`). Appended (lib/CLAUDE.md: no offset
     * moves). docs/spec/limits.md §3.3.4a. */
    uint64_t    max_lookaround_dfa_cells;
} pcrec_options;

/* [M4.4] (subst note §9 Q8, D42.4): which input string pcrec_error.pos
 * indexes into. pcrec_compile()'s error path always sets
 * PCREC_ERR_INPUT_PATTERN today — it has no other input yet; the
 * substitution-template compiler ([M4-SUBST], not yet built) is the first
 * producer of PCREC_ERR_INPUT_TEMPLATE. */
typedef enum {
    PCREC_ERR_INPUT_PATTERN  = 0,
    PCREC_ERR_INPUT_TEMPLATE = 1
} pcrec_err_input;

typedef struct {
    char            msg[256];  /* human-readable diagnostic */
    size_t          pos;       /* byte offset into the input named by `input`,
                                   when applicable */
    pcrec_err_input input;     /* which input string `pos` indexes into */
} pcrec_error;

typedef struct {
    char *c_src;      /* malloc'd; free with pcrec_output_free */
    char *h_src;      /* malloc'd or NULL when options.header_name == NULL */
} pcrec_output;

void pcrec_default_options(pcrec_options *opt);

/* Returns 0 on success (out filled), -1 on failure (err filled if non-NULL). */
int pcrec_compile(const char *pattern, const pcrec_options *opt,
                  pcrec_output *out, pcrec_error *err);

/* Generated searcher contract, RESHAPED at [M4.4] (D44.2, docs/design/backtracking_vm/
 * match_api_m4.md §1.0) — the prior `<prefix>_span` out-struct form is
 * RETIRED, with no compatibility alias, in favor of a caps-array parameter
 * that is already the FINAL shape (<PREFIX>_NCAPS simply grows from 1 upward at
 * [M4.5] with no further signature change):
 *
 *   int <prefix>_search(const unsigned char *s, size_t n, size_t startpos,
 *                        ptrdiff_t (*caps)[2]);
 *
 * Searches s[startpos..n) and returns 1 on a match, 0 on no match, or a
 * NEGATIVE typed give-up code when the engine ran out of budget: the
 * artifact's `<PREFIX>_ERR_STEPS`/`_FRAMES`/`_WORK`/`_RECURSE`, all inside
 * [`<PREFIX>_ERR_FLOOR`, -2] (D49; the same code space `<prefix>_match`
 * and `<prefix>_match_caps` return, docs/spec/match_api.md §4).
 * [DD-14 wave A, D71 item 1] `_RECURSE` is RESERVED, no producer today —
 * the recursion-depth counter is a future diagnostic-generation axis, not
 * part of the default artifact.
 * The return is therefore NOT two-valued: `if (<prefix>_search(...))` treats a give-up
 * as a match, and a caller that must not do that tests `== 1` (or `> 0`)
 * for "matched" and `< 0` for "gave up". Values strictly below the floor
 * are reserved for a future abort semantic.
 * [DD-14 wave A commit 2, D71 item 1] `<PREFIX>_ERR_INTERNAL`, below the
 * floor, is that semantic's first producer: it means the artifact caught
 * its OWN analysis/emission inconsistency, never a resource give-up
 * (module 'lookaround''s negative-polarity lookbehind end-check is the
 * one producer today). This entry PROPAGATES it exactly like a give-up
 * rather than trapping on it — trapping is what a COMPOSED call site
 * (one `rx_matchfn` invoking another) must do, not a top-level entry.
 * `caps` may be NULL (existence-only search, today's entire caller
 * population). On a match, if caps != NULL, <PREFIX>_NCAPS pairs are written as
 * half-open [start, end) byte offsets; caps[0] IS the whole-match span (no
 * second name for it). On no match — and on a give-up, which is a failure
 * for this rule too — caps (if non-NULL) is left UNTOUCHED; the int return
 * value alone communicates the outcome. startpos > n returns 0. `^` anchors
 * to absolute offset 0 regardless of startpos. s may be NULL only when
 * n == 0, and the matcher never reads s[n]. <PREFIX>_NCAPS is 1 on any
 * DFA-compiled artifact (which is every artifact built `--no-captures`);
 * <PREFIX>_NCAPS > 1 implies the VM engine ([M4.5], where captures became the
 * default).
 *
 * Every generated matcher also exports, unconditionally: `<prefix>_match`
 * (the `rx_matchfn`-typed match-here entry, anchored at `ctx->pos`, no
 * search loop, no capture output — a length, -1, or a give-up code from
 * the same space as above), `<prefix>_match_caps`
 * (the anchored capture-DELIVERING sibling: same anchoring and same return
 * space, plus a `caps_out` parameter),
 * — and, since [DD-14.FB] (2026-08-25, D71 item 2) — the three
 * CALLER-BUFFER siblings `<prefix>_search_in`, `<prefix>_match_in` and
 * `<prefix>_match_caps_in`, each its un-suffixed twin plus a final
 * `const <prefix>_buffers *`. That descriptor carries `{frames, nframes,
 * trail, ntrail}` — two regions of caller storage and their CAPACITIES,
 * counted in frames and trail entries rather than bytes — and a NULL
 * descriptor is DEFINED to be exactly the un-suffixed call. It exists
 * because a generated matcher never allocates, so the two arrays a
 * backtracking match needs otherwise live on the entry's own stack frame:
 * MEASURED, the default storage's frame is 131,232 bytes on a call-bearing
 * artifact (the deep tier `<prefix>_search` escalates to) where
 * `<prefix>_search_in`'s is 144. The header also stamps
 * `<PREFIX>_RESUME_FRAMES`/`_TRAIL_FRAMES` (the DEFAULT capacities, not
 * limits), `<PREFIX>_RESUME_FRAME_SIZE`/`_TRAIL_FRAME_SIZE` and
 * `<PREFIX>_BUFFER_ALIGN`, which is the arithmetic a caller needs to turn
 * a reservation into a capacity. All of it is emitted on EVERY artifact,
 * both engines — present and inert on a DFA artifact, whose `_in` entries
 * take a descriptor and ignore it — so a call site does not stop compiling
 * when a pattern selects the other engine. docs/spec/match_api.md §10.
 * `extern const struct rx_info <prefix>_info` (a static
 * reflection structure: option flags, encoding, pattern text, group counts,
 * selected engine, budgets, and — since [DD-13c] — the two SELECTION FACTS
 * `scan`/`prefilter`, the runtime mirrors of the `<PREFIX>_DFA_SCAN` /
 * `<PREFIX>_DFA_PREFILTER` macros for a consumer with no header to read them
 * from; docs/spec/match_api.md §6 states the rule, including what each reads
 * on a VM artifact that is not a §6.1 hybrid), and — since [M5-SEAM] (D58) —
 * `size_t <prefix>_next_pos(const unsigned char *s, size_t n, size_t pos)`,
 * the ENCODING RESIDUAL: the next CHARACTER boundary strictly after `pos`,
 * every position >= n counting as a boundary. It is the ONE place an
 * artifact's byte-vs-character distinction lives, and it is what a find-all
 * loop advances through after a ZERO-LENGTH match (docs/spec/match_api.md
 * §3.1 writes that loop out and §3.1.1 states this entry's contract). Under
 * the byte encoding its body is `pos + 1`; a UTF-8-compiled artifact
 * supplies a boundary-aware body under this same signature, so a caller's
 * loop is written once. Do NOT inline the `+ 1` back: that is the one edit
 * that makes a byte-compiled caller wrong against another encoding's
 * artifact. The fixed-literal ABI types these entries
 * share (`rx_ctx`, `rx_matchfn`, `rx_callout_ref`, `rx_renderfn`,
 * `rx_group_entry`, `struct rx_info`) are declared in the generated .c/.h,
 * not here — they are PER-ARTIFACT-EMITTED, not part of pcrec's own library
 * surface, exactly like `<prefix>_search` itself. The CONTRACT for all of
 * this — every entry point, the give-up codes, capture semantics, the
 * reflection surface — is docs/spec/match_api.md, which is authoritative;
 * docs/design/backtracking_vm/match_api_m4.md is the design record behind it.
 *
 * The one-shot search form above is the WHOLE generated search contract
 * today. The streaming interface APPROACH.md §6 specifies (<prefix>_stream_init/
 * feed/end) is not emitted yet: it arrives with milestone M3, whose design gate
 * (docs/dev/plan.md, M3.0) owns reconciling that contract with the two-pass
 * engine before any streaming code is written. */

void pcrec_output_free(pcrec_output *out);

/* [REVW.5] (lens 9's P4) THE NUMERIC-LIMITS SURFACE — the one programmatic
 * route to a built-in default this header cites.
 *
 * WHY IT IS HERE. The six `max_*` members of `pcrec_options` are RAISE-ONLY:
 * a value below the built-in default is refused. A caller that wants to raise
 * a cap therefore has to know what the default IS, and before this
 * declaration its only route was to trigger the refusal deliberately and
 * parse English out of `pcrec_error.msg` — the whole table was compiled in,
 * exported from the archive, reachable from the CLI as `--list-limits`, and
 * undeclared here.
 *
 * WHAT IT RETURNS. One `malloc`'d NUL-terminated string in the TSV wire
 * format `docs/spec/table_contract.md` specifies: `#`-comment lines, the last
 * of which is the header `#name<TAB>value<TAB>unit<TAB>kind<TAB>override<TAB>anchor<TAB>desc`,
 * then one row per limit. `override` is the column that answers "can I move
 * this": `flag` (a CLI flag or a `pcrec_options` field moves it per compile),
 * `-D` (only pcrec's own build does), `none` (fixed). NULL on allocation
 * failure. **The caller frees it with `free`** — not with
 * `pcrec_output_free`, which is `pcrec_output`'s own destructor and not a
 * general one.
 *
 * WHY A TABLE AND NOT `#define`s. `src/core/limits.def` is the ruled single
 * home for a numeric limit (D90). Emitting the values here as macros too
 * would be a SECOND spelling of every number, free to drift from the first;
 * this function reads the one table at run time, so a limit that changes
 * cannot disagree with itself. The contract is `docs/spec/limits.md`. */
char *pcrec_limits_tsv(void);
/* [XARCH-DEV] P1 `--list-cpu-targets`: the CPU families and targets
 * `-fmemfn-simd=` accepts, TSV (docs/spec/cli.md §2.16), every cell the
 * kit's own text. Free with free(). */
char *pcrec_cpu_targets_tsv(void);

#endif /* PCREC_H */

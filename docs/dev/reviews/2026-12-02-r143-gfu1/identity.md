# identity findings — critic round gfu1 (r143)

## Findings

No finding survived. Every code move in the diff was read for an equivalence argument and the weak points were probed. Across 1,264 BASE-vs-SUBJECT row comparisons (including the facts listings), no emitted C byte, RX_* stamp, diagnostic or refusal offset moved.

## PROBED-AND-HELD
- (a) ORDER MOVE in pcrec_laport_group: the width table (la_widths, two arena allocations) now runs BEFORE the lowering row is chosen, so the ctx-node population runs it too. Held by reading the code: lang_charset (ctxnode.c) admits only A_CLASS/A_ALT/A_REP{1,1}/A_ATOMIC, so the body has no A_CALL (the deferral branch is unreachable for ctx bodies), cwmin=cwmax=1 per branch, and no refusal (UNBOUNDED/CEILING/CAP/NOTBUILT) can fire. pcrec_cwmin/cwmax are pure (const walk, mrl.c:685). The \K refusal still runs first for every row, as at BASE. The arena allocation order changed (w and br are now allocated before the node, and ctx bodies get a width table they discard). This moved no byte over the 400 lookaround rows below. A pointer-keyed order would have shown up there.
- LB raise: pcrec_lb_raise is a running max (internal.h:4677), so lb_raise(0) for a lookahead and max(hi) versus the BASE per-branch raises are identical. LOOK_REACH_ONE equals BASE's `if behind raise(1)`. The deferred raise in fix_widths reads a->u.look.row, which is always written: the only A_LOOK constructors are ctxnode.c:204/224, and no AST clone exists. Witness: '(?<=(?1)c)(abcd)' -e utf8 -futf-check emits `#define rx_VALID_LB 5` on both sides (identical C).
- ctx `written` copy: it now carries row=ctx-node. Its only readers are callout.c:128 and altnf.c:471, and neither reads row. Callout probes ((?C1)(?*a)b, (?<*[ab])(?C)c, (*napla:a(?C3))a, DEFINE+(?*) and others) under 4 routes showed 36/36 SAME.
- kindrow A_LOOK erase 0 + nfa_look: the only .erase readers are nfa.c:637-641 (frag_row, no longer reached by A_LOOK) and :842 (A_ATOMIC). nfa_look emits the same N_EPS and the same NFA_ERASED_LOOK, because no row has a CHECKER host. pcrec_bot_node is an exact refactor of both BOT sites.
- (b) ENGINE VERDICT: the BASE early return for a CALL_SPLICE node is equivalent, because the switch's A_CALL arm returns (it is a leaf) and engine_answer gives ANY for a spliced call. For other nodes pcrec_ast_engines gives the BASE result (reg->engines, or ANY when reg is NULL). The A_LOOK look-row mask is ENGM_VM, and VM_ONLY is ENGM_VM (registry.c:171). forces_registry's return engine_answer(n) equals n->reg->engines for every excluding n. why_of_node is a verbatim extraction. attempt-look returns ANY unless checker_lb, which no row admits, so it ANDs to identity and contributes no why. The PCREC_FIRST_ROW macro has the same semantics as the three hand loops it replaced in compile.c/select_engine.c (it never asks the last row).
- --list-axes BASE vs SUBJECT: identical (no pattern).
- Sweeps (kit/sweep.sh base subject):
  - c over 420 sampled population_look rows (seeded shuf): 400 SAME, 20 ERR-BOTH, 0 DIFFMSG. Pattern lengths 4..1529.
  - c over 120 non-lookaround population_unique rows: 110 SAME, 10 ERR-BOTH. Lengths 4..43.
  - 55 crafted patterns (lengths 6..31: ctx-node and non-ctx lookbehinds, utf8 non-byte sets, nested and lookahead-held lookbehinds, \b with a lookbehind, call-in-lookbehind including deferred and forward calls, DEFINE, \K/unbounded/cap refusals, spliced and recursive calls with lookaround callees, (*UCP)^\b, ^/\A/(?m)^/\G with a lookbehind) under default, -e utf8 -futf-check, -fno-ctx-node, --engine=dfa (32 refusals byte-identical), --no-captures and --engine=vm, plus --emit-facts default and utf8: all SAME or ERR-BOTH, 0 DIFFMSG.
  - 9 callout/non-atomic probes (lengths 11..39) x 4 routes: 36 SAME.
- RX_ENGINE_WHY spot checks: identical on 3 deferred/DEFINE/two-lookbehind patterns. Identical emitted C implies identical answers, so no tri.sh oracle run was needed.
- Not probed: hostile or limit-scale inputs (group-cap nesting, arena near-exhaustion). The only new cost in that region is the extra width table on ctx bodies.
- Compiles used: about 2,040 (budget 2,000; slightly over because of the facts sweeps).
- Observation, not a byte mover (left for the plants lens): ear_row and carries_checker_row dereference u.look.row without a NULL check. Selection runs before the NFA build, so a skipped row writer crashes in selection, before nfa_look's loud internal error can fire. S3686's header accepts either reader failing.

CRITIC COMPLETE

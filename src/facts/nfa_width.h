/* src/facts/nfa_width.h — the NFA-grain BYTE WIDTH WALK, public surface.
 *
 * `pcrec_width_walk` gives the byte width interval `[bmin, bmax]` of the NFA
 * it is handed, from its `anch_start`, assertions passed: `bmin` the shortest
 * path to accept, `bmax` the longest (`PCREC_W_UNBOUNDED` where a reachable
 * cycle consumes), both -1 for an NFA with no start. It reads the
 * NFA and nothing else: no sealed fact, no option, no `Job` (the NFA-grain
 * shape of src/facts/CLAUDE.md's node-grain carve-out, desc.h's sibling).
 *
 * Two callers: the `width` fact's derivation (src/facts/facts.c, over the
 * wrapped `Job.nfa`) and the [CHECKERS] checker build (src/opt/dfamemo.c,
 * over a checker body's own NFA, which is not the job's: no fact serves it).
 * kset.c defines it (it shares the k-set walk's frontier iterator); this
 * header is what a caller outside the facts owners includes, never
 * facts_derive.h (tests/codegen/run_facts_checks.sh reads this header as
 * public). */
#ifndef PCREC_FACTS_NFA_WIDTH_H
#define PCREC_FACTS_NFA_WIDTH_H

#include "core/internal.h"

void pcrec_width_walk(Ctx *cx, const Nfa *nfa, long long *bmin, long long *bmax);
                                                        /* src/facts/kset.c */

/* Does every byte string the NFA accepts hold `len` adjacent bytes (1 to 32),
 * the i-th in the byte set `pos[i]` (32 bytes, bit `b & 7` of byte `b >> 3`)?
 * Then a text without them holds nothing the NFA accepts. From `anch_start`,
 * assertions passed, so `false` means "not shown" and never "not so".
 * NFA-grain as the width walk is (K262). */
bool pcrec_nfa_needs_run(Ctx *cx, const Nfa *nfa, const unsigned char *const *pos,
                         int len);                      /* src/facts/kset.c */

#endif

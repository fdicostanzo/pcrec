/* src/facts/desc.h — [RUN-POS-SET] the fixed-width PIECE DESCRIPTION
 * (docs/design/alt_normal_form.md §3.4-§3.5, stage 2p).
 *
 * A node-grain pure function over a subtree, built bottom-up by its callers
 * through ARM COMBINATORS (unit, zero, pos, cat, alt, none): a small set of WIDTH
 * GROUPS, each a sequence of position SETS over the caller's alphabet. The
 * soundness statement: every match of the subtree is, at contiguous
 * offsets, a string of ONE group's position product (a group is a superset
 * of the strings of its width). The callers walk; the module never does, so
 * one walk serves the run and the description alike (FIX-4: the combinator
 * interface, not a whole-subtree call). Two callers: the run walk (byte
 * level, src/facts/req.c) and the alternation owner (code-point level,
 * src/opt/altnf.c, the adjacency head below); since span_arms L1 the run
 * walk also reads the head (a lookahead's item) and the description read
 * from its end (a lookbehind's item).
 *
 * Not a sealed-fact derivation: it reads no fact and no option, only the
 * positions its caller hands it (src/facts/CLAUDE.md's node-grain carve-out).
 * The alphabet is a PARAMETER (`PdAlpha`): a position is an opaque set its
 * alphabet's two operations know. The byte alphabet (`pcrec_pd_bytes`, a
 * 256-bit set) is the run walk's, defined here beside the per-kind rule. */
#ifndef PCREC_FACTS_DESC_H
#define PCREC_FACTS_DESC_H

#include "core/internal.h"

/* A position set's two operations: the union, and equality. `join` may
 * return either argument where the union equals it (no allocation). */
typedef struct {
    const void *(*join)(Ctx *cx, const void *a, const void *b);
    bool (*same)(const void *a, const void *b);
} PdAlpha;

/* The caller's bounds and alphabet: at most `max_groups` width groups (over
 * it the description is dropped, `PD_OVER`), at most `max_pos` positions
 * stored per group (the LAST ones; a suffix of a piece is still a piece). */
typedef struct {
    const PdAlpha *alpha;
    int max_groups;
    int max_pos;
} PdCfg;

/* `PdGroup`/`PdDesc`, the value types, are facts.h's (the record holds
 * one: `PatFacts.req_pieces`). */
PdDesc pcrec_pd_unit(void);
PdDesc pcrec_pd_zero(void);
PdDesc pcrec_pd_none(void);
PdDesc pcrec_pd_pos(Ctx *cx, const void *pos);
PdDesc pcrec_pd_cat(Ctx *cx, const PdCfg *c, PdDesc l, PdDesc r);
PdDesc pcrec_pd_alt(Ctx *cx, const PdCfg *c, PdDesc l, PdDesc r);
PdDesc pcrec_pd_pow(Ctx *cx, const PdCfg *c, PdDesc d, int k);

/* THE BYTE ALPHABET: a position is a 256-bit set, 32 bytes, bit `b & 7` of
 * byte `b >> 3` for byte `b` (the run walk's layout). Its `join` returns an
 * argument where the union equals it. */
extern const PdAlpha pcrec_pd_bytes;

/* THE DESCRIPTION'S PER-KIND RULE (flipcand_design.md H1 "THE LOOKBEHIND
 * DESCRIPTIONS AND RM-7" (1)), the mirror of the head's `pcrec_ph_node`
 * below: node `a`'s piece description, given its body's description `body`
 * (NULL for a leaf) and, for a leaf that consumes one symbol, the caller's
 * position `pos` (NULL = no position here: a wall). `A_EMPTY` is the unit,
 * every other zero-width kind `zero`, a group or atomic group its body, a
 * repeat by its decision below, a backreference, variable, call or
 * consuming callout a wall. The caller walks: it folds a CAT or ALT spine
 * itself with `pcrec_pd_cat`/`pcrec_pd_alt`, so those kinds never reach it. */
PdDesc pcrec_pd_node(Ctx *cx, const PdCfg *c, const Ast *a, const PdDesc *body,
                     const void *pos);

/* The rule's REPEAT decision for `X{m,n}` of body description `body`: the
 * unit where the body is described and every group has width 0, its `m`
 * copies where `m == n`, else none (not fixed-width). One answer, so a walker
 * that also selects by it (the run walk's T2 row 1) asks it ONCE per repeat
 * and writes `pcrec_pd_of_rep` of that answer. */
typedef enum { PD_REP_UNIT, PD_REP_POW, PD_REP_NONE } PdRepForm;
PdRepForm pcrec_pd_rep_form(const Ast *a, PdDesc body);
PdDesc pcrec_pd_of_rep(Ctx *cx, const PdCfg *c, const Ast *a, PdRepForm f,
                       PdDesc body);

/* THE ADJACENCY HEAD, the module's second column (§3.5 r7 FIX-2; stage 2b,
 * the owner's, code-point level). Its rule at a zero-width node is the RUN's
 * opposite (read THROUGH, where the run cuts), so it is its own value and
 * never a field of `PdDesc`.
 *   h, pos   the positions every match consumes FIRST, at offsets 0..h-1 (at
 *            most `max_pos`, the first ones)
 *   closed   the subtree is fixed-width and `pos` covers all of it, so a
 *            following subtree's head continues it
 *   minw     the least it consumes, in the alphabet's symbols (FIX-3: the
 *   maxw     module's own widths); `maxw` is read only when `bounded`
 *   writes   it may write a capture or `\K`, a lookaround's body included;
 *            UNKNOWN counts as writes (§3.5 WRITES)
 * Arms: unit (EMPTY, and a zero-width node read through), pos (a class),
 * wall (no head: a repeat, FIX-1, or a node the head cannot read), cat, alt. */
typedef struct {
    int          h;
    bool         closed;
    bool         bounded;
    bool         writes;
    long long    minw, maxw;
    const void **pos;
} PdHead;

PdHead pcrec_ph_unit(void);
PdHead pcrec_ph_pos(Ctx *cx, const void *pos);
PdHead pcrec_ph_wall(long long minw, bool bounded, long long maxw, bool writes);
PdHead pcrec_ph_cat(Ctx *cx, const PdCfg *c, PdHead l, PdHead r);
PdHead pcrec_ph_alt(Ctx *cx, const PdCfg *c, PdHead l, PdHead r);

/* The head's PER-KIND RULE (D-10, register row 27): one rule, read by every
 * head walker (today the alternation owner; the run walk's lookahead item
 * from span_arms L1). `PhLeafPos` is the caller's alphabet: the position a
 * one-symbol leaf stands for, or NULL where it is no position (a wall). The
 * caller walks, folding CAT/ALT spines with `pcrec_ph_cat`/`pcrec_ph_alt`. */
typedef const void *(*PhLeafPos)(void *env, const Ast *a);
PdHead pcrec_ph_node(Ctx *cx, const Ast *a, const PdHead *body,
                     PhLeafPos pos, void *env);

/* THE DESCRIPTION READ FROM ITS END (span_arms §14.3 D-10, the BEHIND half
 * of the lookaround item): the positions EVERY match of the described
 * subtree consumes LAST, nearest its end first (`pos[0]` is the last
 * position), as a head. Each width group read backwards IS a head of the
 * reversed string, and `pcrec_ph_alt` unites them over the offsets every
 * group reaches. A dropped description has none (`h` 0). */
PdHead pcrec_pd_tail_head(Ctx *cx, const PdCfg *c, PdDesc d);

#endif

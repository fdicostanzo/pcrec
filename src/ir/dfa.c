/* Priority subset construction (leftmost-first, see docs/dev/decisions.md D3).
 *
 * A DFA state is a priority-ordered list of N_CLASS NFA states. With
 * `prune` on (forward machines), epsilon closure walks split edges in
 * preference order and stops the instant ACCEPT is reached — lower-priority
 * threads are pruned and the state is marked accepting. With `prune` off
 * (the D7 reverse machine), ACCEPT is recorded but closure continues: the
 * reverse scan must keep every thread alive to find the EARLIEST accepting
 * position (the match start), so priority pruning would be wrong there.
 *
 * `$` is handled by EOL-variant states (R1 S-C1/S-C2): every pre-set is
 * closed twice, once with EOL assertions blocked and once passable; when the
 * views differ, the EOL view is interned as its own state (`eolvar`) and the
 * generated code switches to it exactly at EOL positions.
 *
 * [M6.2 wave A] `\z` adds a THIRD view on the same machinery — `end_ok`,
 * true only at `pos == n`, where `$`/`\Z` are true at `n` AND before a final
 * newline. See make_state for the three-way canonicalization rule; it is the
 * one place in this file where getting the REFERENCE wrong (base instead of
 * the EOL view) costs byte-identity on every `$`-bearing pattern in the
 * corpus rather than costing correctness, which is exactly the kind of defect
 * a test suite full of correctness checks does not see.
 *
 * [M6.2 wave B] `\b`/`\B` add a fourth axis, and it is NOT a position view:
 * their truth depends on the two BYTES around the position, so the state
 * identity gains "the byte already consumed was a word character" and each
 * state gains a second closure for "the byte about to be consumed is one"
 * (`DState.up[UPC_WORD]`, `DState.wlist` in wave B's spelling). The class map
 * is refined by the word set so that bit is
 * constant inside a class, and the transition row for a class is then built
 * from the closure that class's word-ness selects — which is what keeps the
 * emitted hot path a single table read. See eqclasses, the Clo comment and
 * make_state.
 *
 * [M6.2 wave C] `(?m)` adds NO new machinery — it adds a second PROPERTY to
 * the two axes wave B built, which is why this file's diff for it is small.
 * `(?m)$` is true where the byte to the RIGHT is a newline, the axis `\b`'s
 * right-hand side already uses; `(?m)^` is true where the byte to the LEFT is
 * one, the axis `\b`'s left-hand side already uses. So the class axis stops
 * being a bool ("is a word character") and becomes the three-valued `UPC_*`
 * partition of the alphabet (see DState in core/internal.h), and the state
 * identity carries the same three values on the consumed side.
 *
 * THE ONE PLACE DIRECTION APPEARS is make_state's `reverse` mapping. `\b`'s
 * test is symmetric in its two operands, so wave B needed no notion of which
 * side was which; `(?m)$` is not symmetric — forward the byte it reads is the
 * one about to be CONSUMED, reverse it is the one already consumed — so the
 * closure names its two operands by SIDE (`left_*` / `right_*`) and exactly
 * one function maps a machine's consumed/upcoming pair onto them.
 *
 * `-DPCREC_NO_WORDCTX` compiles that axis out (no refinement, no second
 * closure, one interior start state, and the emitter reproduces the pre-wave
 * text). Same shape and same single consumer as the knob below:
 * tests/codegen/run_wordctx_identity.sh. Never defined in a shipped build;
 * under it a `\b` pattern compiles to something WRONG, which is exactly why
 * that script's control population must differ. Since [DD-11.5] it cuts
 * EVERY A_CTX set, `(?m)^`/`(?m)$`'s newline set included, so the script's
 * population is "no context-node spelling" (ctx_span.md §4.5.4, A2). A
 * second knob cut the newline set alone while it had its own contributor
 * row; it retired with that row.
 *
 * **[M6.2 REPAIR SLICE, 2026-08-19] THE KNOBS MOVED, and where a
 * knob SITS is the whole of what it is worth.** They used to PIN THE FLAG —
 * `#ifndef` around `case N_WORDB: has_word = true;` in `pcrec_build_dfa`'s
 * NFA scan — which is inside the code sabotages S71 and S76 edit. Those two
 * rows delete the flag's CONSUMER (`if (has_word) ncls = refine_by(...)`), so
 * the refinement then ran in the subject build AND in the reference build
 * (both compiled from the same sabotaged sources) and the difference
 * CANCELLED. MEASURED by this slice: with the knob anywhere but the action,
 * S71 leaves 1186/1186 `\b`-free artifacts BYTE-IDENTICAL; with it wrapping
 * the action, 1178 of 1186 differ. Each knob is now (a) a `#ifndef` around
 * the refinement ACTION in `eqclasses`, which no edit to that action's own
 * gate can cancel, and (b) a pin placed AFTER the scan loop and in front of
 * the flag's three consumers, so an edit to how the flag is COMPUTED cannot
 * cancel it either. Wave D reached the same conclusion one construct over and
 * put `-DPCREC_NO_GSTART` at the EMITTER. `\G` needed no analysis half
 * because it refines no alphabet and interns no state the emitter cannot
 * neutralize; `\b`, `(?m)` and `\z` all change the DFA ITSELF, and no
 * emitter branch can un-refine a partition.
 *
 * **[UCP] U2 MOVED THEM ONCE MORE, TO THE SAME KIND OF PLACE.** The flags are
 * gone — the class axis is the context-set LIST (see "the context-set list
 * and its atoms" below) — and the knob now sits in `ctx_entry_live`, which
 * the list's two CONSUMERS (the refinement and the atom vectors) ask. The
 * list's FILLING is where S71 now plants (it puts the word set on every
 * machine's list), and a knob there would cancel it exactly as before.
 * Because the atoms themselves now exclude a knobbed-out set, the EMITTER
 * needs no half for `\b`/`(?m)` any more: `upc_of_class` can no longer
 * answer a context the analysis did not build.
 *
 * `-DPCREC_NO_ENDVAR` compiles the third view's INTERNING out (the closure
 * still runs; `endvar` stays -1, so `dfa_has_endvar` is false and the emitter
 * reproduces the pre-wave text). **It was ALREADY at the action** — the
 * `#ifndef` wraps make_state's interning block, which is where S69's edit
 * lives — so the repair slice moved nothing here and only added the emitter
 * half; S69 is DETECTED on its gate for its documented reason. It exists for
 * exactly one consumer,
 * tests/codegen/run_endvar_identity.sh, which builds a reference compiler
 * with it and diffs emitted C over the whole corpus — the same shape
 * `-DPCREC_NO_TRIE` has served since M2.8, and for the same reason: a
 * byte-identity claim wants a reference build, not a pinned historical
 * commit. It is never defined in a shipped build.
 *
 * Byte equivalence classes are computed per machine so transition tables are
 * ncls-wide instead of 256-wide. All scratch memory is arena-owned so
 * pcrec_ctx_fail/longjmp cannot leak (R1 R-3a). */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
/* [K50] the encoding's character-start set: the gate's class (nfa.c) and
 * the class axis's fourth value (dfa.c) both come from the backend row. */
#include "enc/enc.h"

/* ---- byte equivalence classes ---- */

/* Refine the running partition by one byte set. Split out of eqclasses at
 * [M6.2 wave B] because the word set refines it too, and two hand copies of a
 * partition refinement is exactly the drift this project keeps recording. */
static int refine_by(Dfa *d, int ncls, const uint8_t *bits)
{
    int remap[256][2];
    for (int j = 0; j < ncls; j++) remap[j][0] = remap[j][1] = -1;
    int next = 0;
    for (int c = 0; c < 256; c++) {
        int in = cls_has(bits, (unsigned)c) ? 1 : 0;
        int *slot = &remap[d->clsmap[c]][in];
        if (*slot < 0) *slot = next++;
        d->clsmap[c] = (uint8_t)*slot;
    }
    return next;
}

/* ---- [UCP] U2 the context-set list and its atoms (ucp_design.md §2.4) ----
 *
 * THE CONTRIBUTOR TABLE. Which NFA states put which set on the machine's
 * context list, as DATA, walked in row order — so the list's ORDER is a
 * property of the table and not of a code path: every A_CTX set (NFA order,
 * deduplicated by set equality), then the encoding's non-start set.
 *
 * [DD-11.5] THE NEWLINE ROW IS GONE. `(?m)^`/`(?m)$` are A_CTX rows of the
 * one truth table, so their newline set enters through the `ctx` row in NFA
 * order like every other context set (ctx_span.md §4.4 table B). That moves
 * the list ORDER of a machine with a `(?m)` node before another A_CTX set —
 * its atoms renumber and its per-atom tables permute, answer-identically
 * (§4.5.3, the measured list-order movers) — and nothing else. With two
 * rows left no set can be read by both (no byte-expressible A_CTX set equals
 * utf8's non-start set), so an entry records the ONE row that put it there
 * and the old shared-entry mask is gone.
 *
 * Not a selection (nothing is chosen among alternatives; every applicable row
 * contributes), but a table for the same reason a selection is one: the rows
 * are listable, and a new context-reading node kind is one row rather than a
 * new flag threaded through three consumers the way `has_word`/`has_nl`/
 * `startcls` were. */
enum { CTXROW_CTX = 0, CTXROW_NOSTART = 1 };

typedef struct {
    const char *name;
    const char *desc;
    /* Does NFA state `st` read a set this row contributes? */
    bool (*reads)(const NState *st);
    /* The set it reads, for this machine's encoding `e` (may be NULL: the
     * node reads nothing this backend restricts). */
    bool (*set)(const NState *st, const PcrecEnc *e, uint8_t out[32]);
} CtxContrib;

/* A row that reads no membership (`\A`'s SUBJECT_START, `\z`'s SUBJECT_END:
 * an absent side only) contributes no set, or every machine carrying one
 * would gain an atom for a set nothing reads. */
static bool cr_ctx_reads(const NState *st)
{ return st->k == N_CTX && ctxfn_reads_membership(st->ctxfn); }
static bool cr_ctx_set(const NState *st, const PcrecEnc *e, uint8_t out[32])
{ (void)e; memcpy(out, st->cls, 32); return true; }
static bool cr_ns_reads(const NState *st) { return st->k == N_CSTART; }
/* The NON-start set, i.e. `start_cls`'s complement, so that "absent" (the
 * empty vector) reads as a character boundary — the right answer for the gate
 * and the one wave C's UPC_PLAIN gave it. */
static bool cr_ns_set(const NState *st, const PcrecEnc *e, uint8_t out[32])
{
    (void)st;
    if (!e || !e->start_cls) return false;
    for (int k = 0; k < 32; k++) out[k] = (uint8_t)~e->start_cls[k];
    return true;
}

static const CtxContrib ctx_rows[] = {
    [CTXROW_CTX]     = { "ctx", "an A_CTX set (\\b/\\B's word set, a one-character lookaround's set, (?m)^/(?m)$'s newline set)",
                         cr_ctx_reads, cr_ctx_set },
    [CTXROW_NOSTART] = { "nostart", "bytes this encoding may not begin a character at (K50's gate)",
                         cr_ns_reads, cr_ns_set },
};
enum { CTXROW_N = (int)(sizeof ctx_rows / sizeof ctx_rows[0]) };

/* [UCP] U3 the non-ASCII part of code-point set `iv`/`n`: the index of its
 * first interval reaching 0x80 (in `*from`), and that interval's low end
 * clamped to 0x80 (`*lo0`). The part is empty when `*from == n`. */
static void nonascii_part(const PcrecCpRange *iv, int n, int *from,
                          unsigned *lo0)
{
    int i = 0;
    while (i < n && iv[i].hi < 0x80u) i++;
    *from = i;
    *lo0 = i < n && iv[i].lo < 0x80u ? 0x80u : (i < n ? iv[i].lo : 0);
}

/* [UCP] U3 do two code-point sets have the same non-ASCII members? */
static bool nonascii_same(const PcrecCpRange *a, int na,
                          const PcrecCpRange *b, int nb)
{
    int fa, fb;
    unsigned la, lb;
    nonascii_part(a, na, &fa, &la);
    nonascii_part(b, nb, &fb, &lb);
    if (na - fa != nb - fb) return false;
    if (fa == na) return true;
    if (la != lb || a[fa].hi != b[fb].hi) return false;
    for (int k = 1; k < na - fa; k++)
        if (a[fa + k].lo != b[fb + k].lo || a[fa + k].hi != b[fb + k].hi)
            return false;
    return true;
}

/* Is list entry `cs` the set (`bits`, `iv`/`niv`) contributed by row `r`?
 * Byte-level machines compare the byte image alone (iv NULL on both sides),
 * exactly as before U3; an island machine also compares the non-ASCII
 * members and never merges two rows' sets. */
static bool ctx_same(const PcrecCtxSet *cs, const uint8_t bits[32],
                     const PcrecCpRange *iv, int niv, int r)
{
    return cs->row == r && memcmp(cs->bits, bits, 32) == 0 &&
           nonascii_same(cs->iv, cs->niv, iv, niv);
}

/* The way out a DFA over-limit refusal names: the VM, except for a
 * character-stepped machine, which the VM cannot read yet (`Ctx.island_route`
 * offers no [SEL-1] retry either): there the ASCII word set, `(?aW)`, which
 * is byte-expressible. */
static const char *dfa_way_out(const Dfa *d)
{
    return d->island ? "restrict the word set with (?aW)" : "try --engine=vm";
}

/* The machine has too many sets or atoms (`what` names which): DECLINE it
 * exactly as a state-cap overflow does — recorded for [SEL-1]'s auto retry
 * (which routes the pattern to the VM), reported rather than refused on an
 * optional machine, refused otherwise. Never a truncated list or partition. */
static void ctx_decline(Ctx *cx, Dfa *d, const char *what, int limit)
{
    cx->dfa_overflowed = true;
    snprintf(cx->dfa_overflow_why, sizeof cx->dfa_overflow_why,
             "dfa overflowed: >%d %s", limit, what);
    if (d->optional) { d->overflowed = true; return; }
    pcrec_build_trace_refused(cx);
    pcrec_ctx_fail(cx, 0, "pattern too complex for the DFA engine (more than %d "
                   "%s on one machine; %s)", limit, what, dfa_way_out(d));
}

/* Fill `d->ctx[]` from the contributor table and write each N_CTX state's
 * list index into `cbit[]` (-1 elsewhere). Returns false if the machine was
 * declined (optional machines only; a mandatory one does not return). */
static bool ctx_collect(Ctx *cx, Nfa *nfa, Dfa *d, int8_t *cbit)
{
    const PcrecEnc *e = pcrec_enc_by_id(cx->opt->encoding);
    d->nctx = 0;
    for (int i = 0; i < nfa->n; i++) cbit[i] = -1;
    for (int r = 0; r < CTXROW_N; r++) {
        for (int i = 0; i < nfa->n; i++) {
            const NState *st = &nfa->st[i];
            uint8_t bits[32];
            if (!ctx_rows[r].reads(st) || !ctx_rows[r].set(st, e, bits))
                continue;
            /* [UCP] U3 an island machine's sets are their ASCII byte image
             * plus their code points: every byte >= 0x80 is the one
             * non-ASCII class, so no set may split it, and a non-ASCII
             * character's membership is its atom's, read off `iv`. */
            const PcrecCpRange *iv = NULL;
            int niv = 0;
            if (nfa->island) {
                memset(bits + 16, 0, 16);
                if (r == CTXROW_CTX) { iv = st->wiv; niv = st->wn; }
            }
            int k = 0;
            while (k < d->nctx &&
                   !ctx_same(&d->ctx[k], bits, iv, niv,
                             nfa->island ? r : d->ctx[k].row)) k++;
            if (k == d->nctx) {
                if (d->nctx == PCREC_MAX_CTX_SETS) {
                    ctx_decline(cx, d, "context sets", PCREC_MAX_CTX_SETS);
                    return false;
                }
                PcrecCtxSet *cs = &d->ctx[d->nctx++];
                cs->name = ctx_rows[r].name;
                cs->desc = ctx_rows[r].desc;
                cs->row  = r;
                memcpy(cs->bits, bits, 32);
                cs->iv   = iv;
                cs->niv  = niv;
            }
            /* Two rows never share an entry (the table's header says why);
             * if they did, the knob and the gate's index would each read
             * only one of them. */
            if (d->ctx[k].row != r)
                pcrec_ctx_fail(cx, 0, "internal error: two context-list rows "
                               "contributed the same set");
            if (r == CTXROW_CTX) cbit[i] = (int8_t)k;
        }
    }
    return true;
}

/* The contributor rows a reference knob removes. Empty in every shipped
 * build. THE REFERENCE KNOB LIVES HERE, AT THE ACTION ([M6.2] repair slice's
 * rule, carried over): `-DPCREC_NO_WORDCTX` removes every A_CTX set from the
 * refinement AND from the atom vectors — the two consumers — so an edit to
 * how the LIST is filled (where sabotage S71 plants) cannot cancel in the
 * knob-built reference. tests/codegen/run_wordctx_identity.sh. */
static unsigned ctx_rows_knobbed(void)
{
    unsigned knobbed = 0;
#ifdef PCREC_NO_WORDCTX
    knobbed |= 1u << CTXROW_CTX;
#endif
    return knobbed;
}

/* Does list entry `k` take part in the class axis? True unless a reference
 * knob removed the row that contributed it. */
static bool ctx_entry_live(const Dfa *d, int k)
{
    return !(ctx_rows_knobbed() & (1u << d->ctx[k].row));
}

/* The byte-equivalence partition, refined by every N_CLASS set and then by
 * every live context set — so each class has ONE atom and `upc_of_class` is
 * exact rather than a sample. The class NUMBERING is by lowest member byte
 * whatever the refinement order (refine_by renumbers in byte order), so
 * adding the context sets as a loop rather than three gated lines moves no
 * class id.
 *
 * Wave B measured the word set's refinement at +0/+1/+2 classes over the
 * corpus: a pattern's class map already separates the bytes it names, so only
 * the catch-all of bytes it never mentions can straddle a context set. */
static void eqclasses(Nfa *nfa, Dfa *d)
{
    memset(d->clsmap, 0, 256);
    int ncls = 1;

    for (int i = 0; i < nfa->n; i++) {
        if (nfa->st[i].k != N_CLASS && nfa->st[i].k != N_WCHAR) continue;
        ncls = refine_by(d, ncls, nfa->st[i].cls);
    }
    for (int k = 0; k < d->nctx; k++)
        if (ctx_entry_live(d, k)) ncls = refine_by(d, ncls, d->ctx[k].bits);
    /* [UCP] U3 an island machine's every byte >= 0x80 is ONE class, the
     * island's entry column: no set above split it (each is ASCII-only). */
    if (d->island) {
        uint8_t hi[32];
        memset(hi, 0, 16);
        memset(hi + 16, 0xff, 16);
        ncls = refine_by(d, ncls, hi);
        d->isl_na = d->clsmap[0x80];
    }
    d->ncls = ncls;
    for (int c = 255; c >= 0; c--) d->rep[d->clsmap[c]] = (uint8_t)c;
}

/* Membership vector of byte `b` over the live context list. */
static uint32_t ctx_vec_of_byte(const Dfa *d, unsigned b)
{
    uint32_t v = 0;
    for (int k = 0; k < d->nctx; k++)
        if (ctx_entry_live(d, k) && cls_has(d->ctx[k].bits, b)) v |= 1u << k;
    return v;
}

/* THE ATOMS: the realized membership vectors, plus the empty vector (the
 * absent side's), sorted ascending, and each class's atom. Returns false if
 * the machine was declined for too many atoms (optional machines only). */
static bool ctx_atoms(Ctx *cx, Dfa *d, const uint32_t *chrv)
{
    uint32_t seen[257 + PCREC_MAX_CHAR_STEP_ATOMS];
    int n = 0;
    seen[n++] = 0;
    for (int c = 0; c < d->ncls; c++) {
        uint32_t v = ctx_vec_of_byte(d, d->rep[c]);
        int k = 0;
        while (k < n && seen[k] != v) k++;
        if (k == n) seen[n++] = v;
    }
    /* [UCP] U3 an island machine's character atoms realize context vectors
     * of their own (a non-ASCII word character under UCP `\b`). */
    for (int a = 0; d->island && a < d->nchr; a++) {
        int k = 0;
        while (k < n && seen[k] != chrv[a]) k++;
        if (k == n) seen[n++] = chrv[a];
    }
    if (n > PCREC_MAX_CTX_ATOMS) {
        ctx_decline(cx, d, "context atoms", PCREC_MAX_CTX_ATOMS);
        return false;
    }
    for (int a = 1; a < n; a++)          /* insertion sort: n <= 16 */
        for (int b = a; b > 0 && seen[b - 1] > seen[b]; b--) {
            uint32_t t = seen[b]; seen[b] = seen[b - 1]; seen[b - 1] = t;
        }
    d->natoms = n;
    for (int a = 0; a < n; a++) d->atomvec[a] = seen[a];
    for (int c = 0; c < d->ncls; c++) {
        uint32_t v = ctx_vec_of_byte(d, d->rep[c]);
        int a = 0;
        while (d->atomvec[a] != v) a++;
        d->catom[c] = (uint8_t)a;
    }
    for (int c = 0; d->island && c < d->nchr; c++) {
        int a = 0;
        while (d->atomvec[a] != chrv[c]) a++;
        d->chrctx[c] = (uint8_t)a;
    }
    /* clsctx: some live entry is an A_CTX set (not the gate's). */
    d->clsctx = false;
    for (int k = 0; k < d->nctx; k++)
        if (ctx_entry_live(d, k) && d->ctx[k].row == CTXROW_CTX)
            d->clsctx = true;
    return true;
}

/* ---- [UCP] U3 the island's character atoms (ucp_design.md §3.1, §3.4) ----
 *
 * A character-stepped machine reads a non-ASCII character as ONE symbol:
 * which of the machine's non-ASCII sets it is in. The ATOMS are those
 * membership vectors that some code point realizes (the non-ASCII universe
 * cut at every set boundary, surrogates excluded, since a decoder never
 * yields one), plus the two ⊥ atoms of the ill-formed-byte rule (§3.5): in
 * no set, not a word character, split by whether the byte is one this
 * encoding may start a character at — the one fact K50's gate reads. */

/* An island set index's two non-index values: the set has no non-ASCII
 * member (`ISL_SET_NONE`), or holds every one (`ISL_SET_ALL`: every
 * character is in it, so it splits no atom and takes no membership bit or
 * `PCREC_MAX_CHAR_STEP_SETS` slot -- the unanchored wrap's loop set, `.`'s
 * non-ASCII part; review r4 ucpu3 ADMIT-3). */
enum { ISL_SET_NONE = -1, ISL_SET_ALL = -2 };

/* Does set `iv`/`n` hold every non-ASCII code point (surrogates aside,
 * which no decoded character is)? */
static bool nonascii_all(const PcrecCpRange *iv, int n)
{
    unsigned next = 0x80u;
    for (int i = 0; i < n; i++) {
        if (iv[i].hi < next) continue;
        if (iv[i].lo > next && !(next == 0xD800u && iv[i].lo <= 0xE000u))
            return false;
        next = iv[i].hi + 1u;
    }
    return next >= 0x110000u;
}

/* The index of the island set with `iv`/`n`'s non-ASCII members, added if
 * new; `ISL_SET_NONE`/`ISL_SET_ALL` (above), or -1 (after a decline) when
 * there is no room. */
static int isl_set_index(Ctx *cx, Dfa *d, const PcrecCpRange *iv, int n)
{
    int from;
    unsigned lo0;
    nonascii_part(iv, n, &from, &lo0);
    if (from == n) return ISL_SET_NONE;
    if (nonascii_all(iv, n)) return ISL_SET_ALL;
    for (int j = 0; j < d->niset; j++)
        if (nonascii_same(d->iset[j].iv, d->iset[j].n, iv, n)) return j;
    if (d->niset == PCREC_MAX_CHAR_STEP_SETS) {
        ctx_decline(cx, d, "non-ASCII character sets", PCREC_MAX_CHAR_STEP_SETS);
        return -1;
    }
    d->iset[d->niset].iv = iv;
    d->iset[d->niset].n  = n;
    return d->niset++;
}

/* Is code point `c` in set `iv`/`n` (sorted, disjoint intervals)? */
static bool cp_in(const PcrecCpRange *iv, int n, unsigned c)
{
    int lo = 0, hi = n - 1;
    while (lo <= hi) {
        int m = (lo + hi) / 2;
        if (c < iv[m].lo) hi = m - 1;
        else if (c > iv[m].hi) lo = m + 1;
        else return true;
    }
    return false;
}

/* Ascending order for the boundary sort. */
static int cmp_unsigned(const void *a, const void *b)
{
    unsigned x = *(const unsigned *)a, y = *(const unsigned *)b;
    return x < y ? -1 : x > y;
}

/* Fill the island sets (`wsi[i]`: NFA state i's set index, -1 if none),
 * the character atoms and each atom's CONTEXT vector over the live context
 * list (`chrv`, the input `ctx_atoms` adds to the context atoms). Returns
 * false if the machine was declined (optional machines only). */
static bool island_atoms(Ctx *cx, Nfa *nfa, Dfa *d, int8_t *wsi,
                         uint32_t *chrv)
{
    int8_t ctxsi[PCREC_MAX_CTX_SETS];
    d->niset = 0;
    for (int i = 0; i < nfa->n; i++) {
        wsi[i] = ISL_SET_NONE;
        if (nfa->st[i].k == N_WCHAR)
            wsi[i] = (int8_t)isl_set_index(cx, d, nfa->st[i].wiv, nfa->st[i].wn);
        if (d->overflowed) return false;
    }
    for (int k = 0; k < d->nctx; k++) {
        ctxsi[k] = ISL_SET_NONE;
        if (ctx_entry_live(d, k) && d->ctx[k].row == CTXROW_CTX)
            ctxsi[k] = (int8_t)isl_set_index(cx, d, d->ctx[k].iv, d->ctx[k].niv);
        if (d->overflowed) return false;
    }

    /* The cut points: every set boundary, the surrogate gap's two ends and
     * the universe's; between two consecutive cuts every code point has one
     * membership vector. */
    int nb = 4;
    for (int j = 0; j < d->niset; j++) nb += 2 * d->iset[j].n;
    unsigned *cut = pcrec_arena_alloc(&cx->arena, (size_t)nb * sizeof(unsigned));
    int m = 0;
    cut[m++] = 0x80u; cut[m++] = 0xD800u; cut[m++] = 0xE000u; cut[m++] = 0x110000u;
    for (int j = 0; j < d->niset; j++)
        for (int t = 0; t < d->iset[j].n; t++) {
            unsigned lo = d->iset[j].iv[t].lo, hi1 = d->iset[j].iv[t].hi + 1u;
            if (lo > 0x80u && lo < 0x110000u) cut[m++] = lo;
            if (hi1 > 0x80u && hi1 < 0x110000u) cut[m++] = hi1;
        }
    qsort(cut, (size_t)m, sizeof *cut, cmp_unsigned);

    /* The SEGMENTS, kept for the emitter: `seg_lo[t]` the first code point
     * of segment t, `seg_atom[t]` its atom, so a decoded character's atom is
     * one search over `seg_lo`. The surrogate gap is a segment no decoded
     * character reaches; it carries ⊥S's index. */
    unsigned *slo = pcrec_arena_alloc(&cx->arena, (size_t)m * sizeof *slo);
    uint8_t *sat = pcrec_arena_alloc(&cx->arena, (size_t)m);
    int nseg = 0;
    d->nchr = 0;
    for (int t = 0; t + 1 < m; t++) {
        unsigned c = cut[t];
        if (c == cut[t + 1]) continue;
        slo[nseg] = c;
        sat[nseg++] = 0xFFu;
        if (c >= 0xD800u && c < 0xE000u) continue;
        uint32_t v = 0;
        for (int j = 0; j < d->niset; j++)
            if (cp_in(d->iset[j].iv, d->iset[j].n, c)) v |= 1u << j;
        int a = 0;
        while (a < d->nchr && d->chrvec[a] != v) a++;
        sat[nseg - 1] = (uint8_t)a;
        if (a < d->nchr) continue;
        if (d->nchr + 2 >= PCREC_MAX_CHAR_STEP_ATOMS) {
            ctx_decline(cx, d, "non-ASCII character atoms", PCREC_MAX_CHAR_STEP_ATOMS);
            return false;
        }
        d->chrvec[d->nchr++] = v;
    }
    d->chr_bots = d->nchr++;
    d->chr_botn = d->nchr++;
    for (int t = 0; t < nseg; t++)
        if (sat[t] == 0xFFu) sat[t] = (uint8_t)d->chr_bots;
    d->nseg = nseg;
    d->seg_lo = slo;
    d->seg_atom = sat;
    d->chrvec[d->chr_bots] = d->chrvec[d->chr_botn] = 0;

    /* Each atom's context vector: a valid character's is its membership in
     * each context set's island set; ⊥ is in no context set, and ⊥ of a byte
     * that may not start a character is in the non-start set. */
    for (int a = 0; a < d->nchr; a++) {
        bool bot = a == d->chr_bots || a == d->chr_botn;
        uint32_t v = 0;
        for (int k = 0; k < d->nctx; k++) {
            if (!ctx_entry_live(d, k)) continue;
            if (d->ctx[k].row == CTXROW_NOSTART) {
                if (a == d->chr_botn) v |= 1u << k;
            } else if (!bot && (ctxsi[k] == ISL_SET_ALL ||
                                (ctxsi[k] >= 0 && (d->chrvec[a] >> ctxsi[k] & 1u)))) {
                v |= 1u << k;
            }
        }
        chrv[a] = v;
    }
    return true;
}

/* Does NFA state `st` (island set `si`) consume character atom `a`? */
static bool isl_consumes(const Dfa *d, const NState *st, int si, int a)
{
    if (st->k != N_WCHAR) return false;
    if (a == d->chr_bots || a == d->chr_botn) return st->bot != 0;
    return si == ISL_SET_ALL || (si >= 0 && (d->chrvec[a] >> si & 1u));
}

/* ---- epsilon closure ---- */

/* Closure visit marks. Stamping with a monotone generation makes a closure
 * cost O(states actually visited) instead of O(|NFA|): the pre-M2.8 code
 * memset both mark arrays on every call, and closure() runs once per
 * (DFA state x byte class) x2, so total work was Theta(|DFA|*ncls*|NFA|) --
 * the quadratic behind R2-A4's "200 -> 25.6 ms, 1000 -> 239 ms". */
typedef struct {
    uint32_t *mark;   /* [0,n) = seen */
    uint32_t  gen;
    int       n;
} Marks;

/* Advances the closure's generation stamp, resetting the mark array only on
 * the rare uint32 wrap -- O(1) amortized, per the comment above's O(states
 * visited) argument. */
static void marks_next(Marks *mk)
{
    if (++mk->gen == 0) {   /* wrap: stale stamps could alias, so clear */
        memset(mk->mark, 0, (size_t)mk->n * sizeof(uint32_t));
        mk->gen = 1;
    }
}

/* ---- K18: the open-loop context, and the memo keyed on it ---------------
 *
 * PCRE's empty-iteration rule is a property of the WALK'S OWN PATH: arriving
 * by epsilon at a loop entry the path is already inside means the iteration
 * in progress consumed nothing, which ENDS the loop, so the walk follows the
 * loop's EXIT edge at that priority position. The pre-K18 closure asked a
 * DIFFERENT question -- "has any path in this closure touched this state" --
 * and the two coincide only when a closure's walk is a single path. It is a
 * DFS over a branching epsilon graph, so they do not: K1 and K17 repaired the
 * arrivals that LAND on a loop entry, and K18 was the arrival that has to
 * reach one THROUGH an already-seen ordinary epsilon state, which the global
 * memo killed one hop short. Read docs/dev/known_issues.md K17 and K18
 * together, and docs/design/k18_memo_design.md §1 for the traced example.
 *
 * The repair keys the memo on (state, OPEN-LOOP CONTEXT) and re-states the
 * redirect as "this loop is OPEN on my path". BOTH halves are needed and
 * neither is sufficient: the context key alone does not terminate, and the
 * open-path redirect alone reproduces the shipped compiler's wrong answers
 * cell for cell (note §1.4, measured both ways).
 *
 * A context is an INTERNED CHAIN, and it is the open-loop stack's ONLY
 * representation: ctx 0 is the empty stack, every other ctx is (parent ctx,
 * loop-entry state). Two consequences the design note calls load-bearing:
 *
 *  - the SET is the invariant ("is this loop open on the path that reached
 *    it?"); the ORDERED chain is the implementation, chosen because the
 *    redirect must truncate to the re-arrived loop's POSITION. They coincide
 *    exactly while loop nesting is proper, which it is today -- and
 *    DFA_INVARIANT below is the standing check on that coincidence, the only
 *    thing that would notice a future construct breaking it (note §2a,
 *    R23 S13).
 *  - the chain is IMMUTABLE, so a walk carries its whole open-loop stack in
 *    one int, and so does a deferred branch. The design's hardest prototype
 *    bug (R23 S3: a redirect crossing a frame boundary rewrote an ANCESTOR
 *    frame's open-loop entries and silently lost redirects) is not
 *    EXPRESSIBLE here: there is no entry to overwrite. */

/* Invariant checks that stay in the SHIPPED build. Each is a premise of a
 * TERMINATION argument (note §3) rather than a performance hint, and all
 * three are O(open-loop depth) or better, which the corpus measures at
 * <= 4 for the two that scale with it.
 *
 * K61 (2026-09-20): this used to be `abort()`, "this file's existing idiom
 * for a condition that cannot happen (tab_grow, intern)" -- STALE since K7
 * moved this file's allocation failures off that idiom and onto
 * `pcrec_ctx_nomem`/`pcrec_ctx_fail`, precisely so a library caller is never
 * killed. A DFA_INVARIANT failure means a future construct broke one of
 * this file's own load-bearing assumptions (proper loop nesting, or the
 * seen/emit generation lockstep) -- never a hostile PATTERN -- but "cannot
 * happen" is not a license to abort() a caller's process either: it takes
 * the SAME `pcrec_ctx_fail` exit every other "pattern too complex"/"cannot
 * happen" site in this compiler uses, so detection is unchanged (still
 * fuzzable, still corpus-catchable) and the caller now survives with an
 * ordinary -1-with-diagnostic return instead of a core dump
 * (docs/spec/match_api.md §8.1's caller-survives promise). */
#define DFA_INVARIANT(cx, cond, msg) \
    do { if (!(cond)) pcrec_ctx_fail((cx), 0, "internal error: %s", (msg)); } while (0)

typedef struct {
    int parent;   /* enclosing context; -1 marks the reserved empty id 0 */
    int loop;     /* the loop-entry state this context opens */
    int depth;    /* chain length; ctx 0 has depth 0 */
} LCtx;

typedef struct {
    Arena  *ar;
    LCtx   *v;
    int     n, cap;
    int    *tab;      /* open-addressed (parent,loop) -> id, -1 = empty */
    size_t  tabcap;
} LCtxTab;

/* Geometric regrow out of the ARENA rather than realloc(). Every table in
 * this section is a local of pcrec_build_dfa and intern() can pcrec_ctx_fail (i.e.
 * longjmp) straight past it, so heap ownership here would leak on the error
 * path -- the rule this file's header states as R1 R-3a. Growth is geometric,
 * so the abandoned copies total less than one live table. */
static void *arena_regrow(Arena *ar, void *old, size_t oldsz, size_t newsz)
{
    void *p = pcrec_arena_alloc(ar, newsz);
    if (oldsz) memcpy(p, old, oldsz);
    return p;
}

/* The home slot of 64-bit key `k` in a power-of-two table of `cap` slots:
 * the splitmix64 output finalizer (its published constants), so EVERY key
 * bit reaches the low bits the mask keeps.
 *
 * [OPT-CLOSURE-CTX] It replaced `(k * FNV_PRIME) >> 20`, and that was K67's
 * 466 ns per memo visit. Both keys here pack two small ints as
 * `(hi << 32) | lo`, and a multiply only carries bits UPWARD: `hi` reached
 * only product bits 32 and up (no table under 4,096 slots saw it at all),
 * and FNV's sparse prime left
 * `lo`'s contribution to bits 20.. near zero for any `lo` under ~2^20. So
 * every (state, ctx) key of a closure landed in a handful of home slots and
 * linear probing walked the cluster — `(?:\p{L}?)+ -e utf8` 26.9 s, 0.49 s
 * with this. A membership table, so no answer or emitted byte depends on it. */
static inline size_t hash_slot(uint64_t k, size_t cap)
{
    k ^= k >> 30;
    k *= 0xbf58476d1ce4e5b9ull;
    k ^= k >> 27;
    k *= 0x94d049bb133111ebull;
    k ^= k >> 31;
    return (size_t)k & (cap - 1);
}

/* Open-addressed hash slot for (parent,loop) in `t`'s table (hash_slot,
 * linear probing) -- the slot to read for lookup or write
 * for insertion. */
static size_t lctx_slot(const LCtxTab *t, int parent, int loop)
{
    uint64_t k = ((uint64_t)(uint32_t)parent << 32) | (uint32_t)loop;
    size_t i = hash_slot(k, t->tabcap);
    while (t->tab[i] >= 0 &&
           !(t->v[t->tab[i]].parent == parent && t->v[t->tab[i]].loop == loop))
        i = (i + 1) & (t->tabcap - 1);
    return i;
}

/* Doubles `t`'s table (from 256) and re-inserts every interned context (id 0,
 * the empty stack, is never a key). */
static void lctx_rehash(LCtxTab *t)
{
    t->tabcap = t->tabcap ? t->tabcap * 2 : 256;
    t->tab = pcrec_arena_alloc(t->ar, t->tabcap * sizeof(int));
    for (size_t i = 0; i < t->tabcap; i++) t->tab[i] = -1;
    for (int i = 1; i < t->n; i++)   /* id 0 is the empty stack: never a key */
        t->tab[lctx_slot(t, t->v[i].parent, t->v[i].loop)] = i;
}

/* The context reached by opening `loop` on top of `parent`. Interning makes
 * context equality one integer comparison, which is what lets the memo key be
 * two ints wide. */
static int lctx_intern(LCtxTab *t, int parent, int loop)
{
    if (t->n == 0) {                 /* reserve id 0 for the empty stack */
        t->cap = 64;
        t->v = pcrec_arena_alloc(t->ar, (size_t)t->cap * sizeof(LCtx));
        t->v[0].parent = -1;
        t->v[0].loop = -1;
        t->v[0].depth = 0;
        t->n = 1;
    }
    if (t->tabcap == 0 || (size_t)(t->n + 1) * 2 >= t->tabcap) lctx_rehash(t);
    size_t slot = lctx_slot(t, parent, loop);
    if (t->tab[slot] >= 0) return t->tab[slot];
    if (t->n == t->cap) {
        int ncap = t->cap * 2;
        t->v = arena_regrow(t->ar, t->v, (size_t)t->cap * sizeof(LCtx),
                            (size_t)ncap * sizeof(LCtx));
        t->cap = ncap;
    }
    t->v[t->n].parent = parent;
    t->v[t->n].loop = loop;
    t->v[t->n].depth = t->v[parent].depth + 1;
    t->tab[slot] = t->n;
    return t->n++;
}

/* The nearest enclosing context that opened `s`, or -1. Walking the parent
 * chain IS the open-loop stack scan, and it visits entries innermost-first --
 * the order the redirect's truncate-to-this-loop's-position needs. */
static int lctx_find(const LCtxTab *t, int ctx, int s)
{
    while (ctx > 0) {
        if (t->v[ctx].loop == s) return ctx;
        ctx = t->v[ctx].parent;
    }
    return -1;
}

/* The (state, ctx) memo for NON-EMPTY contexts, generation-stamped so a
 * closure resets in O(1) exactly as the per-state mark array does. Contexts
 * are a property of the NFA's loop nesting, so the tables are per-DFA-build:
 * re-found on every closure, not rebuilt. */
typedef struct {
    Arena    *ar;
    uint64_t *key;    /* (state << 32) | ctx */
    uint32_t *gen;
    size_t    cap;
    size_t    used;   /* live entries THIS generation */
    uint32_t  g;
} PMemo;

/* Advances the (state,ctx) memo's generation, resetting `used` and clearing
 * the stamp array only on the rare uint32 wrap -- lctx's own O(1)-amortized
 * reset shape, one table over. */
static void pmemo_next(PMemo *m)
{
    m->used = 0;
    if (++m->g == 0) {          /* wrap: stale stamps could alias, so clear */
        if (m->cap) memset(m->gen, 0, m->cap * sizeof(uint32_t));
        m->g = 1;
    }
}

/* Open-addressed hash slot for key `k` in the current generation of `m`
 * (hash_slot, linear probing within this generation's live entries). */
static size_t pmemo_slot(const PMemo *m, uint64_t k)
{
    size_t i = hash_slot(k, m->cap);
    while (m->gen[i] == m->g && m->key[i] != k) i = (i + 1) & (m->cap - 1);
    return i;
}

/* The table MUST grow. A fixed-capacity open-addressed table whose live set
 * outgrows it does not merely slow down, it does not terminate: every slot
 * carries the current generation and none matches the key, so the probe never
 * finds a free one. The design lane's first prototype had exactly that bug and
 * it presented as a compile that ran forever at 17 nested nullable stars while
 * 16 finished instantly -- a cliff sharp enough to read as an algorithmic
 * explosion when it was a full hash table (note §7). */
static void pmemo_grow(PMemo *m)
{
    PMemo nm = *m;
    nm.cap = m->cap ? m->cap * 2 : 256;
    nm.key = pcrec_arena_alloc(m->ar, nm.cap * sizeof(uint64_t));
    nm.gen = pcrec_arena_alloc(m->ar, nm.cap * sizeof(uint32_t));  /* zeroed != g */
    for (size_t i = 0; i < m->cap; i++) {
        if (m->gen[i] != m->g) continue;
        size_t j = pmemo_slot(&nm, m->key[i]);
        nm.gen[j] = m->g;
        nm.key[j] = m->key[i];
    }
    *m = nm;
}

/* true if newly inserted, i.e. this (state, ctx) has not been expanded in
 * this closure. Allocated on first use: a pattern that never opens a loop
 * (353 of the corpus's 555, note §2a) never touches this table at all. */
static bool pmemo_add(PMemo *m, int s, int ctx)
{
    uint64_t k = ((uint64_t)(uint32_t)s << 32) | (uint32_t)ctx;
    if (m->cap == 0) pmemo_grow(m);
    size_t i = pmemo_slot(m, k);
    if (m->gen[i] == m->g) return false;
    if ((m->used + 1) * 2 >= m->cap) {
        pmemo_grow(m);
        i = pmemo_slot(m, k);
    }
    m->gen[i] = m->g;
    m->key[i] = k;
    m->used++;
    return true;
}

/* A DEFERRED BRANCH: the split edge the walk has not taken yet, with the
 * open-loop context it must resume under. This stack IS the recursion the
 * pre-K18 closure did with C frames, made explicit -- see clo_walk. */
typedef struct {
    int s;      /* NFA state to resume at */
    int ctx;    /* the context that branch runs in */
    int push;   /* loop entry to open on resume, or -1 */
} Cont;

typedef struct {
    Arena *ar;
    Cont  *v;
    size_t n, cap;
} ContStack;

/* Pushes a deferred branch (resume state, open-loop context, and the loop
 * entry to open on resume) onto `k`, growing the arena-backed stack (doubling
 * from 128) as needed -- the explicit stack standing in for the pre-K18
 * closure's C recursion (see clo_walk). */
static void cont_push(ContStack *k, int s, int ctx, int push)
{
    if (k->n == k->cap) {
        size_t ncap = k->cap ? k->cap * 2 : 128;
        k->v = arena_regrow(k->ar, k->v, k->cap * sizeof(Cont),
                            ncap * sizeof(Cont));
        k->cap = ncap;
    }
    k->v[k->n].s = s;
    k->v[k->n].ctx = ctx;
    k->v[k->n].push = push;
    k->n++;
}

/* ---- [OPT-CLOSURE-CTX] which loops can ever be RE-ARRIVED at -------------
 *
 * A context for loop L changes the walk in exactly one place: the redirect,
 * which fires when the walk arrives at L while L is open. Every open context
 * was opened at L's entry by THIS walk, and everything since is epsilon edges,
 * so an arrival with L open is an epsilon CYCLE through L's entry. A loop
 * whose entry lies on no epsilon cycle — its body always consumes, `\p{L}+`,
 * `[a-z]*` — can never redirect, and opening a context for it only splits the
 * memo: every state below it is walked once per context instead of once, all
 * through the hash memo instead of the stamp array (K67: 55.0M slow visits
 * against 4.7M fast on `\p{L}+ -e utf8`'s reverse machine, 99% of the pass).
 *
 * NOT opening it is exact, not an approximation, and the argument is short.
 * Project every context by deleting its acyclic loops. Opens of cyclic loops,
 * redirects and truncations all commute with the projection (the acyclic
 * entries never redirect, and a truncation below one drops it in both walks),
 * so the walk that never opens an acyclic loop is the original walk with
 * (s, c1) and (s, c2) MERGED wherever c1 and c2 project alike. A merged
 * second arrival would re-walk a subtree isomorphic to the first, so it can
 * add no state and no accept — and it cannot even add them EARLIER, since that
 * needs the second arrival inside the first's still-open subtree: an epsilon
 * path from s back to s that removes or adds acyclic loop N. Adding N means
 * passing N's entry; removing it means leaving N's body (a redirect below N
 * sits outside it) and, proper nesting, re-entering through N's entry to get
 * back to s — either way N's entry is on a cycle. So the thread list, its
 * order and `accept` are unchanged; the machines are byte-identical, which
 * scripts/cls_identity.py and scripts/emit_sweep.py measure.
 *
 * The edges are the closure's own: every kind the closure can continue
 * through, each assertion counted as passable (an over-approximation, which
 * can only keep a context the walk did not need — the pre-change behaviour).
 * Returns the i-th epsilon successor of `st`, or -2 when there is none left. */
static int eps_edge(const NState *st, int i)
{
    switch (st->k) {
    case N_CLASS:
    case N_WCHAR:
    case N_ACCEPT:  return -2;
    case N_SPLIT:   return i == 0 ? st->t1 : i == 1 ? st->t2 : -2;
    case N_EPS:
    case N_EOL:
    case N_CTX:
    case N_GSTART:
    case N_CSTART:
    /* [GRAPH-FORM] U2 a checker row consumes nothing: an epsilon here, and
     * counted passable like every assertion (the over-approximation above). */
    case N_CHK:     return i == 0 ? st->t1 : -2;
    }
    return -2;
}

/* One flag per NFA state: 1 iff the state lies on an epsilon cycle (its
 * strongly connected component over eps_edge has more than one member, or a
 * self-edge). Tarjan's algorithm with an explicit frame stack — never C
 * recursion, whose depth would be the pattern's length (K20). O(states). */
static uint8_t *eps_cyclic(Arena *ar, const Nfa *nfa)
{
    int n = nfa->n;
    size_t sz = (size_t)(n ? n : 1);
    uint8_t *cyc = pcrec_arena_alloc(ar, sz);
    int *idx = pcrec_arena_alloc(ar, sz * sizeof(int));   /* 0 = unvisited */
    int *low = pcrec_arena_alloc(ar, sz * sizeof(int));
    int *scc = pcrec_arena_alloc(ar, sz * sizeof(int));   /* Tarjan's stack */
    int *fs  = pcrec_arena_alloc(ar, sz * sizeof(int));   /* frame: state */
    int *fe  = pcrec_arena_alloc(ar, sz * sizeof(int));   /* frame: next edge */
    uint8_t *on = pcrec_arena_alloc(ar, sz);
    int counter = 0, nscc = 0;

    for (int r = 0; r < n; r++) {
        if (idx[r]) continue;
        int top = 0;
        fs[top] = r; fe[top] = 0; top++;
        idx[r] = low[r] = ++counter; scc[nscc++] = r; on[r] = 1;
        while (top > 0) {
            int v = fs[top - 1];
            int w = eps_edge(&nfa->st[v], fe[top - 1]++);
            if (w != -2) {
                if (w < 0) continue;
                if (w == v) { cyc[v] = 1; continue; }
                if (!idx[w]) {
                    fs[top] = w; fe[top] = 0; top++;
                    idx[w] = low[w] = ++counter; scc[nscc++] = w; on[w] = 1;
                } else if (on[w] && idx[w] < low[v]) {
                    low[v] = idx[w];
                }
                continue;
            }
            top--;
            if (top > 0 && low[v] < low[fs[top - 1]]) low[fs[top - 1]] = low[v];
            if (low[v] != idx[v]) continue;
            int first = nscc;
            do { first--; on[scc[first]] = 0; } while (scc[first] != v);
            if (nscc - first > 1)
                for (int i = first; i < nscc; i++) cyc[scc[i]] = 1;
            nscc = first;
        }
    }
    return cyc;
}

/* Per-COMPILE closure scratch. THREAD SCOPING (note §5 item 11, TS-3): this
 * is an automatic local of pcrec_build_dfa (see its declaration) and every
 * buffer it holds comes from that compile's own arena, so two concurrent
 * pcrec_compile() calls share nothing here BY CONSTRUCTION. There is no
 * file-scope state in this file. Keep it that way: a cache across compiles is
 * the obvious temptation and it would need TS-3 run before it lands. */
typedef struct {
    Ctx      *cx;     /* K61: the owning compile, for DFA_INVARIANT's refusal */
    Marks     seen;   /* ctx-0 memo: the pre-K18 per-state stamp array */
    Marks     emit;   /* global per-state dedup for the emitted thread list */
    PMemo     memo;   /* (state, ctx) memo, ctx != 0 only */
    LCtxTab   ctxs;
    ContStack ks;
    /* [UCP] U2 the machine's context-list facts the closure's arms read. */
    const int8_t *cbit;
    int       ns_bit;
    const uint8_t *lcyc;   /* [OPT-CLOSURE-CTX] per state: on an eps cycle */
} CloScratch;

typedef struct {
    Ctx      *cx;     /* K61: the owning compile, for DFA_INVARIANT's refusal */
    Nfa      *nfa;
    LCtxTab  *ctxs;
    PMemo    *memo;
    ContStack *ks;
    uint32_t *seen0;   /* the empty-context fast path's stamp array */
    uint32_t *emitted; /* global per-state dedup for `out` */
    uint32_t  gen;     /* one generation for both arrays; see closure() */
    int      *out;
    int       nout;
    /* D164 B3 the ACCEPT VALUE: bit `dist` of every N_ACCEPT reached (bit 0
     * on every machine built without the mark, so 0/1 there), and `first`,
     * the distance of the first one reached in priority order, -1 for none. */
    uint8_t   accept;
    int       first;
    bool      eol_ok;
    /* [M6.2 wave A] is this position the subject's end (`pos == n`) — the
     * THIRD position view, on top of `eol_ok`; `\z` (SUBJECT_END) and every
     * other absent-next row read it as `right_abs`. The invariant the caller
     * owes is `end_ok => eol_ok`: every position at which `\z` holds is one
     * at which `$`/`\Z` holds too, so a closure with end_ok set and eol_ok
     * clear describes no position the machine can be in. make_state is the
     * only caller and it never spells that combination. */
    bool      end_ok;
    /* [M6.2 wave D] may a `\G` (N_GSTART) assertion pass here — "this
     * position is the `startpos` the match call was given"
     * (assertions_design.md §4.2). A THIRD position bit, and the one that is
     * not a fact about the SUBJECT at all: `bot_ok`/`eol_ok`/`end_ok` are
     * decided by where the position sits in `s[0, n)`, while this one is
     * decided by an argument (`bot_ok` reaches the closure only as
     * `left_abs`). That difference is invisible here — the closure
     * asks the same yes/no question — and appears in `pcrec_build_dfa`, which
     * closes the start pre-set once with it set and once clear so the
     * EMITTER can choose between the two at runtime.
     *
     * NO INVARIANT TIES IT TO ANY OTHER BIT, unlike `end_ok => eol_ok`. All
     * four combinations describe reachable positions: `startpos == 0` on an
     * empty subject is (bot, eol, end, gst) = (T,T,T,T), and a `startpos` in
     * the interior is (F,F,F,T). */
    bool      gst_ok;
    /* [M6.2 wave B, renamed by SIDE in wave C, ATOMS since [UCP] U2] THE TWO
     * BYTES AROUND THIS POSITION, described in SUBJECT ORDER rather than in
     * walk order, as their context ATOM VECTORS (bit k = "in `Dfa.ctx[k]`"):
     *
     *   `left`  — the byte at `pos - 1`, i.e. `s[pos-1]`;
     *   `right` — the byte at `pos`, i.e. `s[pos]`.
     *
     * Out of subject on either side is the EMPTY vector: in no set. That is
     * the truth for every reader — out-of-subject is non-word (`\b` at 0 and
     * n), not a newline (`(?m)^` at 0 and `(?m)$` at n are true for POSITION
     * reasons, carried by `bot_ok`/`end_ok`), not in any lookaround's set, and
     * NOT in the non-start set, i.e. a character boundary.
     *
     * Naming them by SIDE puts the whole of the direction question in
     * make_state's one mapping (`sides_of`) and leaves every assertion arm
     * below reading like the assertion's own definition. */
    uint32_t  left;
    uint32_t  right;
    /* [DD-11.5] THE ABSENT SIDES: there is no character at all on that side
     * of the position (ctx_span.md §4.2.3). Set per direction by `sides_of`,
     * and read ONLY by a truth-table row that reads absent on that side
     * (`ctxfn_reads_absent_*`): every other row reads `left`/`right`, whose
     * empty vector already says "not in any set". */
    bool      left_abs;
    bool      right_abs;
    const int8_t *cbit;   /* per NFA state: its A_CTX set's list index, or -1 */
    int       ns_bit;     /* list index of the non-start set, or -1 */
    bool      prune;
    /* [OPT-CLOSURE-CTX] per NFA state, eps_cyclic's flag: only a loop entry
     * with it set ever opens a context (see eps_edge). */
    const uint8_t *lcyc;
} Clo;

/* Bit `k` of a context atom vector, 0 when the machine has no such entry. */
static inline int ctx_bit(uint32_t vec, int k)
{
    return k >= 0 ? (int)((vec >> k) & 1u) : 0;
}

/* Open loop `s` on top of `ctx`.
 *
 * §3 SETUP (ii), the termination argument's load-bearing premise, enforced
 * here: THE SET OF CONTEXTS IS FINITE, because a context is an open-loop
 * stack, the stack contains no repeats, and there are finitely many loop
 * states. "No repeats" is not a property of the NFA -- it is a property of
 * the WALK, and it holds only because a re-arrival at an already-open loop
 * REDIRECTS instead of pushing (clo_walk's first block). The invariant below
 * is that premise as a check rather than a parenthesis: with the open-set
 * test removed, the design's own half-prototype pushed a fresh copy of the
 * loop at every fresh context and did not terminate even with the stack
 * oversized 20,000x (R23 S5). It is NOT covered by the stack-top invariant at
 * the redirect, and vice versa: on the design lane's broken prototype the
 * stack-top check fired 358 times in 4,369 patterns while this one stayed
 * silent, and §3's proof rests on the one that stayed silent (R23 S9/S10). */
static int clo_open(Clo *cl, int ctx, int s)
{
    DFA_INVARIANT(cl->cx, lctx_find(cl->ctxs, ctx, s) < 0,
                  "DFA closure tried to open an already-open loop "
                  "(open-loop-context no-repeats premise violated)");
    return lctx_intern(cl->ctxs, ctx, s);
}

/* Walk the epsilon graph from `s` in preference order, emitting N_CLASS
 * states as a priority-ordered thread list.
 *
 * NO RECURSION AT ALL, which is a change from the pre-K18 closure and a
 * deliberate one (note §5 item 12, the rewrite lane's decision). That closure
 * recursed only on a split's PREFERRED branch, Theta(loop-nesting depth)
 * frames, because tail-position edges had already been made iterative (M2.8:
 * at -O0 gcc did not turn the t2 chain into a jump, and a 200000-branch
 * alternation segfaulted where 100000 survived). Keying the memo on the
 * context makes the SAME state descend once per context rather than once, and
 * the context count is itself ~d^2/2 -- MEASURED at 31,377 frames on 250
 * nested nullable stars, the deepest the parser accepts, against the old
 * closure's 253. That needs ~7 MB of the default 8 MB stack, and overflows
 * under AddressSanitizer at nesting depth 210.
 *
 * So the preferred-branch recursion becomes an explicit LIFO of deferred
 * branches, popped when a path dies. It is the same DFS in the same preorder
 * -- pushing t2 before descending t1 means everything t1 defers sits above
 * t2 and is popped first -- so the thread list is identical, which is checked
 * by emitted-source diff rather than argued. What changes is that C-stack
 * depth no longer depends on the pattern at all, the Theta(d^2) frames become
 * 12 bytes each of arena, and pcrec_compile() on a caller's thread stops
 * caring how big that thread's stack is (TS-3).
 *
 * Carrying `ctx` in the deferred branch is also what discharges the design's
 * hardest obligation for free: a redirect truncates the open-loop stack to a
 * depth that may be BELOW the point the deferred branch was created at, and
 * in a frame-based implementation the continuation then pushes over the
 * ancestor's entries and the ancestor's redirect scan reads the wrong loops
 * (R23 S3 -- a silently MISSED empty-iteration redirect, verbatim the defect
 * this code exists to repair). Here the branch's context is an immutable
 * interned chain that nothing can rewrite. */
static void clo_walk(Clo *cl, int s)
{
    int ctx = 0;   /* the empty open-loop stack */

    for (;;) {
        /* Descend the current path until it dies. */
        while (s >= 0) {
            const NState *st = &cl->nfa->st[s];

            /* PCRE's empty-iteration rule, as a property of the PATH: this
             * loop entry is already OPEN on the walk that reached it, so the
             * iteration in progress consumed nothing. End the loop HERE, at
             * this priority position, ahead of the body's lower-priority
             * consuming alternatives -- without it the exit/ACCEPT is only
             * reached after them and loses priority (R2-S1, K1).
             *
             * NOT A ONE-SHOT (K17): the rule is a property of the ARRIVAL,
             * not of the loop, so a second epsilon arrival at the same open
             * loop ends it exactly like the first. And not a `seen` test
             * (K18): "seen anywhere in this closure" is the same predicate
             * only when the closure's walk is a single path.
             *
             * The truncation is what bounds the walk (note §3): a redirect
             * pops the loop AND everything above it, so the open-loop depth
             * strictly decreases at every redirect, and an infinite walk
             * would have to be an infinite suffix of redirects. */
            if (st->loop && ctx != 0 && cl->lcyc[s]) {
                int at = lctx_find(cl->ctxs, ctx, s);
                if (at >= 0) {
                    /* THE OPEN LOOP IS THE STACK TOP. Correctness only asks
                     * for SET membership, and this code only relies on set
                     * membership -- but the chain that implements the set
                     * also carries an ORDER, and the two coincide only while
                     * loop nesting is proper. A construct that broke proper
                     * nesting would over-distinguish contexts (a cost bug)
                     * and truncate to the wrong position (a correctness bug),
                     * and this is the only thing that would notice. It is
                     * also the assertion the design note asked for on
                     * evidence that could not have failed: it read 0 across
                     * the lane's own corpora and fired on 358 of the panel's
                     * 4,369 patterns (R23 S10). */
                    DFA_INVARIANT(cl->cx, at == ctx,
                                  "DFA closure found an open loop that is "
                                  "not the walk's open-loop-context stack "
                                  "top (loop nesting is not proper)");
                    ctx = cl->ctxs->v[at].parent;
                    s = st->exit_is_t2 ? st->t2 : st->t1;
                    continue;
                }
            }

            /* The memo. An empty open-loop stack makes (state, 0) and `state`
             * the same key, so the pre-K18 per-state stamp array is an EXACT
             * representation of the memo there, and one store instead of a
             * hash probe. That fast path is not an optimisation to taste: on
             * a fuzz-found pattern the design's prototype did byte-identical
             * work to the shipped compiler and still took 7x as long, all of
             * it one hash probe replacing one array access 15.7 million times
             * (note §2a). Nearly all traffic is here -- 353 of 555 corpus
             * patterns never leave ctx 0. */
            if (ctx == 0) {
                if (cl->seen0[s] == cl->gen) break;
                cl->seen0[s] = cl->gen;
            } else if (!pmemo_add(cl->memo, s, ctx)) {
                break;
            }

            switch (st->k) {
            case N_CLASS:
            case N_WCHAR:   /* [UCP] U3 a character edge is a thread too */
                /* A GLOBAL per-state dedup, deliberately not per-context: a
                 * thread's future depends only on its NFA state, so the first
                 * (highest-priority) occurrence is the only one that can
                 * matter. It is also what keeps `out` within its nfa->n
                 * scratch, which a context-split walk would otherwise
                 * overrun. */
                if (cl->emitted[s] != cl->gen) {
                    cl->emitted[s] = cl->gen;
                    cl->out[cl->nout++] = s;
                }
                break;
            case N_ACCEPT:
                cl->accept |= (uint8_t)(1u << st->dist);
                if (cl->first < 0) cl->first = st->dist;
                /* With prune on, lower-priority threads are cut: nothing
                 * deferred can matter any more. This is the ONLY place accept
                 * becomes true, and closure() will not start another walk, so
                 * dropping the deferred branches here is the whole of the
                 * pre-K18 "if (prune && accept) return" unwinding. */
                if (cl->prune) { cl->ks->n = 0; return; }
                break;
            case N_EPS:
                s = st->t1;
                continue;
            case N_SPLIT:
                if (!st->loop) {
                    cont_push(cl->ks, st->t2, ctx, -1);
                    s = st->t1;
                    continue;
                }
                if (st->exit_is_t2) {
                    /* Greedy: t1 is the BODY, so it runs with the loop open;
                     * t2 leaves the loop and resumes at this context. A loop
                     * no epsilon path re-enters opens nothing: it can never
                     * redirect (see eps_edge). */
                    cont_push(cl->ks, st->t2, ctx, -1);
                    if (cl->lcyc[s]) ctx = clo_open(cl, ctx, s);
                    s = st->t1;
                    continue;
                }
                /* Lazy: t1 is the EXIT and runs at this context; t2 is the
                 * body, so the deferred branch opens the loop when it
                 * RESUMES rather than now. That ordering is deliberate: a
                 * walk that never gets back to the body -- because the exit
                 * branch reached ACCEPT and pruning cut everything below it
                 * -- never mints the body's context at all. */
                cont_push(cl->ks, st->t2, ctx, cl->lcyc[s] ? s : -1);
                s = st->t1;
                continue;
            case N_EOL:
                if (!cl->eol_ok) break;
                s = st->t1;
                continue;
            /* [M6.2 wave D] `\G`. One bit, no byte, no interaction with any
             * other assertion — the cheapest arm in this switch, which is
             * §4's whole point: pcrec's `<prefix>_search(s, n, startpos, ...)`
             * already takes the parameter PCRE2 threads through
             * `pcre2_match`'s `start_offset`, so "first matching position" is
             * a value the machine is handed rather than one it must derive. */
            case N_GSTART:
                if (!cl->gst_ok) break;
                s = st->t1;
                continue;
            /* [UCP] U2 A_CTX — `\b`, `\B`, every recognized one-character
             * lookaround and, since [DD-11.5], `(?m)^`/`(?m)$` (P2c) and
             * `^`/`\A`/`\z` (P2d): the node's row of the one truth table
             * (src/core/ctxfn.def) applied to each side's value. No
             * per-spelling arm, which is the point: the function is data. The
             * `(?m)` and subject rows read the ABSENT sides (`bot_ok`/`end_ok`,
             * through `sides_of`) where the retired multiline, N_BOT and N_END
             * kinds' arms read them by name; a subject row reads no set, so
             * its `cbit` is -1 and only its absent side decides. The
             * asymmetry the multiline arms carried — PCRE2's `(?m)^` does NOT hold after a newline
             * that ends the string (`(?m)^` on "a\n" matches at 0 only,
             * `(?m)$` at 1 and 2; U11b; PCRE2_ALT_CIRCUMFLEX is the option
             * that turns it on) — is MLINE_BOL's `in`/`absent` cell. */
            case N_CTX: {
                /* [DD-11.5] each side is three-valued (ctxfn.def): absent
                 * (2) ONLY where the row reads absent on that side, which no
                 * four-cell row does, so those compute today's bit exactly
                 * ([r4rc R1]: an ungated absent would read `out` for `\b` at
                 * the `pos == n` view under every atom and intern an endvar). */
                int k = cl->cbit[s];
                unsigned p = (cl->left_abs && ctxfn_reads_absent_prev(st->ctxfn))
                             ? 2u : (unsigned)ctx_bit(cl->left, k);
                unsigned q = (cl->right_abs && ctxfn_reads_absent_next(st->ctxfn))
                             ? 2u : (unsigned)ctx_bit(cl->right, k);
                if (!ctxfn_cell(st->ctxfn, p, q)) break;
                s = st->t1;
                continue;
            }
            /* [K50] "this position is a character boundary of the artifact's
             * encoding" — `(?m)$`'s shape (MLINE_EOL), with the encoding's
             * start set in place of the newline set. `end_ok` is the "or the
             * end of the subject" half: there is no byte at `n` to ask about,
             * and `n` is a boundary. */
            case N_CSTART:
                if (!cl->end_ok && ctx_bit(cl->right, cl->ns_bit)) break;
                s = st->t1;
                continue;
            /* [GRAPH-FORM] U2 a checker row (graph_form.md §3.4's N_CHK
             * table). No build reaches this closure with one yet: an N_CHK
             * is lowered only for a row hosted as checker components under
             * a PRODUCT record, and no such row is admitted until the
             * closure's payload and the checker builder land. Loud, never a
             * silent pass (which would erase the condition: a superset). */
            case N_CHK:
                DFA_INVARIANT(cl->cx, false,
                              "a checker node (N_CHK) reached a DFA closure "
                              "with no checker mechanism");
                break;
            }
            break;   /* the path ends here */
        }

        /* Resume the highest-priority branch this walk deferred. */
        if (cl->ks->n == 0) return;
        Cont k = cl->ks->v[--cl->ks->n];
        s = k.s;
        ctx = k.ctx;
        if (k.push >= 0) ctx = clo_open(cl, ctx, k.push);
    }
}

/* The two neighbouring bytes' context ATOM VECTORS, in subject order, and
 * whether each side has no character at all, travelling as one value (see
 * Clo.left/right/left_abs/right_abs). */
typedef struct {
    uint32_t left, right;
    bool     left_abs, right_abs;
} Sides;

/* Computes the epsilon closure of pre[0..npre) under class-view flags
 * (bot/eol/end/gst_ok, neighbouring-byte `sd`), writing the closed
 * N_CLASS/N_CSTART states into `out`/`*nout` and whether the closure accepts
 * into `*accept`; `prune` stops early once an accepting path is found. Resets
 * the closure's own scratch generations (marks_next x2, kept in lockstep --
 * see the comment above -- and pmemo_next) and the deferred-branch stack at
 * the top of every call. */
static void closure(Nfa *nfa, const int *pre, int npre, bool eol_ok,
                    bool end_ok, bool gst_ok, Sides sd, bool prune,
                    CloScratch *sc, int *out, int *nout, uint8_t *accept, int *first)
{
    marks_next(&sc->seen);
    /* The two stamp arrays advance in LOCKSTEP, which is what lets one `gen`
     * serve both. The 2^32 wrap is safe by inspection and will stay that way:
     * marks_next clears on wrap, both are cleared together, and nothing
     * reaches 2^32 closures in a compile -- a closure runs once per (DFA
     * state x byte class) x2 against DFA caps of 32,000 states. The invariant
     * is checked rather than commented because a future third array added to
     * only one side is exactly how this would break (note §5 item 13). */
    marks_next(&sc->emit);
    DFA_INVARIANT(sc->cx, sc->seen.gen == sc->emit.gen,
                  "DFA closure's seen/emit stamp generations diverged "
                  "(the two scratch arrays fell out of lockstep)");
    pmemo_next(&sc->memo);
    sc->ks.n = 0;

    Clo cl = { sc->cx, nfa, &sc->ctxs, &sc->memo, &sc->ks,
               sc->seen.mark, sc->emit.mark, sc->seen.gen,
               out, 0, 0, -1, eol_ok, end_ok, gst_ok,
               sd.left, sd.right, sd.left_abs, sd.right_abs,
               sc->cbit, sc->ns_bit, prune,
               sc->lcyc };
    for (int i = 0; i < npre; i++) {
        if (prune && cl.accept) break;
        clo_walk(&cl, pre[i]);
    }
    *nout = cl.nout;
    *accept = cl.accept;
    *first = cl.first;
}

/* ---- state interning ---- */

/* [M6.2 wave B, one loop instead of two copies in wave C] EVERY class view
 * joins the key. Note this changes no state NUMBERING and therefore no
 * emitted byte on a machine without a class axis: a new state's index is
 * `d->n++`, i.e. insertion order, and the hash only picks which probe
 * sequence finds it. The per-view salt keeps the same list appearing in two
 * different views from cancelling. */
static uint32_t dhash(const DView *up, int natoms, int eolvar, int endvar)
{
    uint32_t h = fnv1a_32_init();
    for (int u = 0; u < natoms; u++) {
        for (int i = 0; i < up[u].nlist; i++)
            h = fnv1a_32_mix(h, (uint32_t)up[u].list[i]);
        /* per-view salt, not part of FNV-1a — kept open-coded, internal.h's
         * fnv1a_32_mix header says why. */
        h = fnv1a_32_mix(h, (uint32_t)up[u].accept + 0x9e37u + (uint32_t)u * 0x2545u);
    }
    h = fnv1a_32_mix(h, (uint32_t)(eolvar + 2));
    h = fnv1a_32_mix(h, (uint32_t)(endvar + 2));
    return h;
}

/* Inserts DFA state `idx` into the intern table at its dhash slot (open
 * addressing, linear probing). */
static void tab_insert(Dfa *d, int idx)
{
    uint32_t h = dhash(d->st[idx].up, d->natoms, d->st[idx].eolvar, d->st[idx].endvar);
    size_t i = h & (d->tabcap - 1);
    while (d->tab[i] >= 0) i = (i + 1) & (d->tabcap - 1);
    d->tab[i] = idx;
}

/* Doubles the intern table (from 256), reinserting every existing state via
 * tab_insert; a malloc failure diagnoses through pcrec_ctx_nomem (the old
 * table is already freed and NULL, so cleanup double-frees nothing). */
static void tab_grow(Ctx *cx, Dfa *d)
{
    size_t newcap = d->tabcap ? d->tabcap * 2 : 256;
    free(d->tab);
    d->tab = malloc(newcap * sizeof(int));
    /* [M4.7b/K7] d->tab is already NULL here, so the Job's own cleanup frees
     * nothing twice; d->tabcap is stale but nothing reads it after a longjmp. */
    if (!d->tab) { d->tabcap = 0; pcrec_ctx_nomem(cx); }
    for (size_t i = 0; i < newcap; i++) d->tab[i] = -1;
    d->tabcap = newcap;
    for (int s = 0; s < d->n; s++) tab_insert(d, s);
}

/* Are two class views the same closure? The accept VALUES are compared, not
 * their truth (D164 B3, endmark.md §R.3): on a tagged machine the value is
 * the distance set, and two views with different sets are different states.
 * Every untagged accept is 0/1, so there the value compare IS the truth
 * compare. */
static bool view_same(const DView *a, const DView *b)
{
    return a->nlist == b->nlist && a->accept == b->accept &&
           (a->nlist == 0 ||
            memcmp(a->list, b->list, (size_t)a->nlist * sizeof(int)) == 0);
}

/* Intern a closed state (every view's list must already be a closure result).
 *
 * [M6.2 wave B] THE CLASS VIEWS ARE PART OF THE IDENTITY, not decoration hung
 * off it. That is what makes "the previous byte's class-axis context is part
 * of the state" true without a field to carry it: two pre-sets reached under
 * different contexts produce different closures wherever the context is live,
 * so they land here as different keys; where it is not live they produce the
 * same closures and MERGE, which is the whole reason §3.5's measured ratio is
 * 1.11x median rather than the theoretical 2x.
 *
 * [M6.2 wave C] The two hand-written view slots became a loop over the atoms,
 * and the sharing rule generalized with it: a view whose closure equals an
 * EARLIER view's shares that view's storage, so a machine with no class axis
 * still allocates exactly one list per state and charges K7's budget exactly
 * once, as it did before either wave. */
static int intern(Ctx *cx, Dfa *d, const DView *up, int eolvar, int endvar)
{
    if (d->tabcap == 0 || (size_t)d->n * 2 >= d->tabcap) tab_grow(cx, d);
    uint32_t h = dhash(up, d->natoms, eolvar, endvar);
    size_t i = h & (d->tabcap - 1);
    while (d->tab[i] >= 0) {
        DState *s = &d->st[d->tab[i]];
        if (s->eolvar == eolvar && s->endvar == endvar) {
            int u = 0;
            while (u < d->natoms && view_same(&s->up[u], &up[u])) u++;
            if (u == d->natoms) return d->tab[i];
        }
        i = (i + 1) & (d->tabcap - 1);
    }

    if (d->n >= d->maxstates) {
        /* [SEL-1] Recorded BEFORE the fail, unconditionally — the retry
         * decision (src/core/compile.c) reads it only under `--engine=auto`
         * with neither force flag, but computing it always costs nothing
         * (one snprintf on an already-refusing path) and keeps this site
         * free of any awareness of WHO is asking, which is what "no
         * try/catch-shaped clause at the pcrec_ctx_fail site" means in practice:
         * the diagnostic below is unchanged, and this is a plain field
         * write, not a branch on the caller's mode. */
        cx->dfa_overflowed = true;
        snprintf(cx->dfa_overflow_why, sizeof cx->dfa_overflow_why,
                 "dfa overflowed: >%d states", d->maxstates);
        /* [ENG-ABS] AN OPTIONAL MACHINE REPORTS RATHER THAN REFUSES, and this
         * is the one line that makes the anchored MATCH-HERE form's cap
         * overflow a SELECTION OUTCOME instead of a diagnostic
         * (docs/design/anchored_match_unwrapped.md §5.2). It sits AFTER
         * [SEL-1]'s record and BEFORE the `pcrec_ctx_fail`, so both are unchanged
         * character for character on every mandatory machine — which is what
         * keeps `--engine=auto`'s retry contract untouched. The driver that
         * asked for an optional machine is the one that knows
         * `Ctx.dfa_overflowed` does not mean what it says here; it saves and
         * restores that record around the build (src/core/compile.c). */
        if (d->optional) { d->overflowed = true; return PCREC_DFA_DEAD; }
        pcrec_build_trace_refused(cx);
        pcrec_ctx_fail(cx, 0, "pattern too complex for the DFA engine (>%d states; "
                 "%s)", d->maxstates, dfa_way_out(d));
    }
    /* Which views need storage of their own, and which alias an earlier one.
     * Computed BEFORE anything is spent so the K7 charge below counts exactly
     * the lists this state will really own. */
    int owner[PCREC_MAX_CTX_ATOMS];
    for (int u = 0; u < d->natoms; u++) {
        owner[u] = u;
        for (int v = 0; v < u; v++)
            if (view_same(&up[v], &up[u])) { owner[u] = v; break; }
    }
    /* [M4.7b/K7] The PREDICTIVE half of the cap, charged per interned state
     * BEFORE its lists are copied. The state-count cap above bounds `d->n`;
     * the memory this construction actually spends is sum(nlist), and the two
     * come apart by a whole factor on exactly the shape K7 reports. See
     * PCREC_MAX_SUBSET_ELEMS.
     *
     * A view that is a SECOND list is charged too — K7's bound is on what the
     * construction spends, and a wave that multiplied the lists without
     * multiplying the charge would have widened the cap it never touched.
     * Zero extra on every machine with no class axis, where all three views
     * are one list. */
    for (int u = 0; u < d->natoms; u++)
        if (owner[u] == u) cx->subset_elems += up[u].nlist;
    /* [LIM-2] N1: raise-only per-compile overrides (0 = the built-in
     * default) for BOTH the hard cap below and the new AUTO-only work
     * budget right after it — the same shape the two ART-SIZE emit-byte
     * caps use, generalized through cli/main.c's `raise_only_limits[]`. */
    const long long max_subset_elems = cx->opt->max_subset_elems
                                      ? (long long)cx->opt->max_subset_elems
                                      : PCREC_MAX_SUBSET_ELEMS;
    /* [LIM-2] N1 THE WORK-BUDGET FALLBACK. Same charge (`cx->subset_elems`),
     * same site, a SMALLER threshold that applies ONLY to a MANDATORY
     * machine (`!d->optional` — an optional machine's overflow already never
     * refuses, so this budget can only ever cost it nothing) built under
     * `--engine=auto` (`cx->opt->engine == PCREC_ENGINE_AUTO` — an explicit
     * `--engine=dfa` request pays the full cap below in full: the caller
     * asked for the DFA engine specifically and accepts its cost). Checked
     * BEFORE the hard cap so an auto compile that is going to fall back to
     * the VM anyway does so at the CHEAPER threshold rather than grinding on
     * toward the more expensive one first. Default sized (docs/dev/lanes/
     * n1budget_report.md) above every corpus/bench artifact's measured
     * spend, so this is a fallback for construction the CURRENT corpus never
     * reaches, not a lowered cap on what compiles today. */
    if (!d->optional && cx->opt->engine == PCREC_ENGINE_AUTO) {
        const long long max_auto_dfa_elems = cx->opt->max_auto_dfa_elems
                                            ? (long long)cx->opt->max_auto_dfa_elems
                                            : PCREC_MAX_AUTO_DFA_ELEMS;
        if (cx->subset_elems > max_auto_dfa_elems) {
            /* [SEL-1] Same recording shape as every other overflow site in
             * this function: unconditional, read only by compile_driver's
             * one-shot auto-mode retry (`forces_dfa_overflow`). */
            cx->dfa_overflowed = true;
            cx->dfa_overflow_is_budget = true;
            snprintf(cx->dfa_overflow_why, sizeof cx->dfa_overflow_why,
                     "dfa overflowed: subset construction exceeds %lld "
                     "elements (N1 auto budget)", max_auto_dfa_elems);
            pcrec_build_trace_refused(cx);
            pcrec_ctx_fail(cx, 0, "auto-route DFA attempt exceeds the work budget "
                     "(%lld state-set elements; raise with "
                     "--max-auto-dfa-elems, or use --engine=dfa for the "
                     "full %lld-element cap)",
                     max_auto_dfa_elems, max_subset_elems);
        }
    }
    if (cx->subset_elems > max_subset_elems) {
        /* [SEL-1] Same shape as the state-count site above: recorded
         * unconditionally, read only by an auto-mode retry. */
        cx->dfa_overflowed = true;
        snprintf(cx->dfa_overflow_why, sizeof cx->dfa_overflow_why,
                 "dfa overflowed: subset construction exceeds %lld "
                 "state-set elements (K7)", max_subset_elems);
        /* [ENG-ABS] Same one line as the state-count site above, for the same
         * reason and with the same placement. Note that `cx->subset_elems` is
         * a per-COMPILE budget and is NOT rolled back by the optional build's
         * caller: the memory really was spent, and K7's bound is a claim about
         * what the construction spends. Building the MANDATORY machines FIRST
         * is what keeps this from refusing a pattern that compiles today. */
        if (d->optional) { d->overflowed = true; return PCREC_DFA_DEAD; }
        pcrec_build_trace_refused(cx);
        pcrec_ctx_fail(cx, 0, "pattern too complex for the DFA engine (subset "
                 "construction exceeds %lld state-set elements; "
                 "%s, or raise with --max-subset-elems)",
                 max_subset_elems, dfa_way_out(d));
    }
    if (d->n == d->cap) {
        int ncap = d->cap ? d->cap * 2 : 64;
        /* [M4.7b/K7] realloc into a TEMPORARY: on failure d->st still points at
         * the live array the Job owns and job_cleanup will free it. */
        DState *nst = realloc(d->st, (size_t)ncap * sizeof(DState));
        if (!nst) pcrec_ctx_nomem(cx);
        d->st = nst;
        d->cap = ncap;
    }
    DState *s = &d->st[d->n];
    /* [OPT-5] ZERO THE STATE FIRST, and this line is a bug fix rather than
     * tidiness. `d->st` is REALLOC'd (this function's own growth above), so a
     * new state's storage is whatever the allocator last held — and every
     * field below is assigned, which is why that has never mattered. It
     * stopped being true the moment a field arrived that a state may
     * legitimately NOT have: `scan_span`/`scan_set`/`scan_next` are written
     * only by src/opt/scanedge.c, on the few states that carry a scan edge,
     * and garbage in `scan_span` reads as "this state has one" everywhere
     * else. MEASURED as a SEGFAULT in the pass's own remap on
     * `foo[a-z]{0,8}bar` before this line existed. Zeroing here makes "the
     * default is the absent case" true for this constructor the way it
     * already is for `src/opt/minimize.c`'s `calloc`'d rebuild — so the next
     * optional field costs nobody a second diagnosis. */
    memset(s, 0, sizeof *s);
    s->up = pcrec_arena_alloc(&cx->arena, (size_t)d->natoms * sizeof(DView));
    for (int u = 0; u < d->natoms; u++) {
        int n = up[u].nlist;
        s->up[u].nlist  = n;
        s->up[u].accept = up[u].accept;
        if (owner[u] != u) {
            s->up[u].list = s->up[owner[u]].list;
        } else {
            s->up[u].list =
                pcrec_arena_alloc(&cx->arena, (size_t)(n ? n : 1) * sizeof(int));
            if (n) memcpy(s->up[u].list, up[u].list, (size_t)n * sizeof(int));
        }
    }
    s->eolvar = eolvar;
    s->endvar = endvar;
    /* [UCP] U3 an island machine's row carries one more cell per character
     * atom after its byte classes (`Dfa.island`). */
    const int ncell = d->ncls + (d->island ? d->nchr : 0);
    s->tr = pcrec_arena_alloc(&cx->arena, (size_t)ncell * sizeof(int));
    for (int c = 0; c < ncell; c++) s->tr[c] = -2; /* unfilled */
    d->tab[i] = d->n;
    return d->n++;
}

/* Per-MACHINE facts, hoisted once by pcrec_build_dfa rather than recomputed
 * per state. `reverse` is the ONLY place in this file that knows a machine has
 * a direction, and it exists because `(?m)$` reads ONE of the two neighbouring
 * bytes where `\b` reads both symmetrically — see sides_of.
 *
 * `reverse` is passed in rather than derived from `prune`. The two coincide
 * today (D7: the reverse machine is the non-pruning one) and deriving one from
 * the other would be a coincidence load-bearing for correctness. */
typedef struct {
    bool prune;
    bool reverse;
    bool noacc;               /* [FINDALL-NEXT] a start state that never accepts */
    bool has_end;             /* a `pos == n`-only view must be computed */
    bool has_gst;             /* [wave D] a `\G` start family must be closed */
    int  natoms;              /* [UCP] U2 context atoms, each closed on its own */
    const uint32_t *atomvec;  /* each atom's membership vector */
} Mach;

/* Map a machine's (consumed, upcoming) context-atom pair onto the SUBJECT-
 * ORDER pair the closure reads. The forward machine consumes leftward-to-
 * rightward, so the byte it has consumed is at `pos - 1`; the reverse machine
 * consumes rightward-to-leftward, so the byte it has consumed is at `pos` and
 * the one it is about to consume is at `pos - 1`. That single swap is the
 * whole of direction in the subset construction.
 *
 * "No byte on this side" — start of subject forward, end of subject reverse —
 * arrives here as atom 0, the EMPTY vector: in no context set, which is
 * exactly the out-of-subject rule every reader wants (Clo.left/right).
 *
 * [DD-11.5] THE ABSENT SIDES are direction too ([r4 A1]): forward, the left
 * is absent at the start (`bot_ok`) and the right at the end (`end_ok`);
 * reverse, the right is absent at the end, and the left never is — the
 * reverse walk's left edge is its TERMINATION boundary, decided by the
 * emitter's boundary accept (assertions_design.md §3.8.3.1), never by a
 * closure. Only a row that reads absent prev can see the difference, and
 * every such row routes the pattern to ENG_ATTEMPT, which has no reverse
 * machine (`pcrec_nfa_has_bot`). */
static Sides sides_of(const Mach *m, int cons_atom, int up_atom,
                      bool bot_ok, bool end_ok)
{
    int lft = m->reverse ? up_atom   : cons_atom;
    int rgt = m->reverse ? cons_atom : up_atom;
    Sides sd;
    sd.left  = m->atomvec[lft];
    sd.right = m->atomvec[rgt];
    sd.left_abs  = m->reverse ? false : bot_ok;
    sd.right_abs = end_ok;
    return sd;
}

/* Build (and intern) the DFA state for pre-closure set `pre`; -1 = dead.
 *
 * THREE POSITION VIEWS SINCE [M6.2] WAVE A, and the canonicalization rule
 * below is the whole of it (assertions_design.md §3.3, as CORRECTED by R30
 * E3 — the first draft got this wrong by one sentence and the correction is
 * the reason tests/codegen/run_endvar_identity.sh exists):
 *
 *     base = closure(eol_ok=F, end_ok=F)   the interior view
 *     eolv = closure(eol_ok=T, end_ok=F)   where `$`/`\Z` pass
 *     endv = closure(eol_ok=T, end_ok=T)   where `\z` passes too (pos == n)
 *
 *     eolvar = interned iff eolv != base   ; -1 means "same as base"
 *     endvar = interned iff endv != eolv   ; -1 means "SAME AS THE EOL VIEW"
 *
 * `endvar` is canonicalized against the EOL VIEW, not against the base, and
 * that is the load-bearing line. Compare it against the base instead and
 * every eol-differing state of every `$`-bearing pattern interns a live
 * endvar identical in content to its eolvar — so a `\z`-free pattern's tables
 * change, its artifact stops being byte-identical to the pre-wave one, and
 * the zero-regression property this convention buys is gone.
 *
 * WITH THE RULE AS WRITTEN THE PROPERTY HOLDS BY CONSTRUCTION, not by a flag:
 * a pattern with no `\z` has no SUBJECT_END row, so `end_ok` gates nothing, so
 * `endv == eolv` at every state, so `endvar` is -1 everywhere, so
 * `dfa_has_endvar` is false and the emitter emits today's text. No `has_z`
 * conditional is needed anywhere.
 *
 * TIMES THE CLASS AXIS ([M6.2] wave B, three-valued since wave C): each of
 * those position views is closed once per LIVE class-axis context, so the
 * worst case is nine closures and the pre-wave corpus is still two. The
 * guards are what make that true and each is PROVABLE rather than prudent:
 *
 *  - `has_end` off: `end_ok` gates nothing (no absent-next row), so the
 *    third position view equals the second at every pre-set, element for
 *    element. Running it anyway costs a third of the subset construction's
 *    closure work on every pattern in the corpus, which is what
 *    tests/resource/'s CPU budget caught on `[a-z]{0,30000}` (57.6 s against
 *    a 45 s cap) the first time this landed without the guard.
 *  - one closure per context ATOM, and a machine has only the atoms its
 *    context list realizes ([UCP] U2): with no context set at all there is
 *    exactly one atom and the class axis costs nothing — no closure, no arena
 *    and no `subset_elems` — which is the whole content of the byte-identity
 *    claim tests/codegen/run_wordctx_identity.sh gates. */
static int make_state(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m,
                      const int *pre, int npre, bool bot_ok, bool gst_ok,
                      int cons_atom, CloScratch *sc, int *scratch)
{
    enum { V_BASE = 0, V_EOL = 1, V_END = 2, V_N = 3 };
    DView vw[V_N][PCREC_MAX_CTX_ATOMS];

    for (int v = 0; v < V_N; v++) {
        for (int u = 0; u < m->natoms; u++) {
            if (v == V_END && !m->has_end) {
                vw[v][u] = vw[V_EOL][u];
                continue;
            }
            uint8_t acc;
            int nout, first;
            int *buf = scratch + (size_t)(v * m->natoms + u) * nfa->n;
            /* end_ok implies eol_ok — the Clo.end_ok invariant. `gst_ok` is
             * orthogonal to the position views and rides through unchanged:
             * `\G` and `\z` can both hold at once (an empty subject searched
             * from 0), so it is a caller's parameter and not a fourth view. */
            closure(nfa, pre, npre, v >= V_EOL, v >= V_END, gst_ok,
                    sides_of(m, cons_atom, u, bot_ok, v >= V_END), m->prune, sc,
                    buf, &nout, &acc, &first);
            vw[v][u].list   = buf;
            vw[v][u].nlist  = nout;
            vw[v][u].accept = m->noacc ? 0 : acc;
            /* D164 B3 `mark_prio`'s probe (endmark.md §R.1.4): at a pre-set's
             * END closure (`pos == n`, no byte to the right) holding two or
             * more distances, the one priority reaches first. */
            if (d->prio_probe && v == V_END && u == UPC_PLAIN && (acc & (acc - 1)))
                d->prio_seen |= (uint8_t)(1u << first);
        }
    }

    bool live = false;
    for (int v = 0; v < V_N && !live; v++)
        for (int u = 0; u < m->natoms && !live; u++)
            live = vw[v][u].accept || vw[v][u].nlist > 0;
    if (!live) return -1;

    /* A position view differs when ANY of its class-axis closures differs —
     * the §3.6.2 composition read as an interning rule. Comparing only the
     * UPC_PLAIN half would merge a state whose `$` view differs from its base
     * view solely in what a word byte (or a newline) may then do, and the
     * merge would be silent. */
    int eolvar = -1, endvar = -1;
    {
        int u = 0;
        while (u < m->natoms && view_same(&vw[V_BASE][u], &vw[V_EOL][u])) u++;
        if (u < m->natoms) eolvar = intern(cx, d, vw[V_EOL], -1, -1);
    }
#ifndef PCREC_NO_ENDVAR
    {
        int u = 0;
        while (u < m->natoms && view_same(&vw[V_EOL][u], &vw[V_END][u])) u++;
        if (u < m->natoms) endvar = intern(cx, d, vw[V_END], -1, -1);
    }
#endif

    return intern(cx, d, vw[V_BASE], eolvar, endvar);
}

/* [UCP] U3 state `si`'s character cells (ucp_design.md §3.3). Each
 * character atom is a symbol exactly as a byte class is: the source closure
 * is the one its context atom selects, the threads that consume it advance,
 * and the target is closed under that context one position later —
 * make_state's own construction, over atoms. The non-ASCII byte cell
 * `tr[isl_na]` is never stepped: the walk decodes every byte >= 0x80, so it
 * is DEAD. Classifying it per state (T5's DEAD/SELF/entry row, which would
 * let a state step a character's bytes through itself) is the T5 fast
 * path's, a listed follow-up with no reader yet (D77; review r4 ucpu3
 * EMIT-3). */
static void island_cells(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m, int si,
                         const int8_t *wsi, int *pre, CloScratch *sc,
                         int *scratch)
{
    for (int a = 0; a < d->nchr; a++) {
        if (d->st[si].tr[d->ncls + a] != -2) continue;
        int cu = d->chrctx[a];
        const int *src = d->st[si].up[cu].list;
        int nsrc = d->st[si].up[cu].nlist, npre = 0;
        for (int j = 0; j < nsrc; j++) {
            int ns = src[j];
            if (isl_consumes(d, &nfa->st[ns], wsi[ns], a))
                pre[npre++] = nfa->st[ns].t1;
        }
        int tgt = make_state(cx, nfa, d, m, pre, npre, false, false, cu,
                             sc, scratch);
        d->st[si].tr[d->ncls + a] = tgt;
    }
    d->st[si].tr[d->isl_na] = PCREC_DFA_DEAD;
}

/* Priority subset construction over `nfa`, rooted at `root` — `nfa->start`
 * for the ordinary unanchored machine, `nfa->anch_start` for the anchored
 * MATCH-HERE machine (`[ENG-ABS]`) — writing the interned states into `d`.
 * `prune` accept-prunes lower-priority threads (on for every forward
 * machine, off for the reverse machine, which must keep every thread to
 * find the earliest start); `reverse` selects which side of a `(?m)$`-style
 * assertion each closure reads. `optional` means an overflow RECORDS on
 * `d->overflowed` and returns `PCREC_DFA_DEAD` instead of `pcrec_ctx_fail`ing — a
 * selection outcome for a machine nothing needs, never a diagnostic, per
 * `[SEL-1]`. Resets `d`'s per-machine fields unconditionally at entry: one
 * `Dfa` is reused across a compile's several builds.
 *
 * [OPT-RETRY-REUSE] A PURE FUNCTION OF A NAMED KEY, and the compile relies on
 * it: every caller goes through `pcrec_build_min_dfa` (src/opt/dfamemo.c),
 * which reuses a machine across retry attempts when the NFA's states, these
 * parameters, `cx->opt`'s encoding/engine/two element budgets and the prior
 * `cx->subset_elems` all match. Reading any OTHER input here — another option
 * field, any `Ctx` state — must add it to that key in the same change. */
void pcrec_build_dfa(Ctx *cx, Nfa *nfa, Dfa *d, bool prune, bool reverse,
                     int maxstates, int root, bool optional)
{
    /* [ENG-ABS] `optional` is placed on the MACHINE before anything can
     * overflow, because `intern` is where it is read and `intern` is reachable
     * from the very first `make_state` below. */
    d->optional = optional;
    d->overflowed = false;
    d->prio_seen = 0;
    /* D164 B3 a machine is TAGGED when an accept reports a mark distance
     * (`NState.dist`): only the end mark's pair construction writes one. */
    d->tagged = false;
    for (int i = 0; i < nfa->n; i++)
        if (nfa->st[i].k == N_ACCEPT && nfa->st[i].dist) d->tagged = true;
    /* Hoisted once per machine, like `has_end` below and for the same reason:
     * the closure needs to know which position views are live before the
     * first state is built. */
    bool has_end = false, has_gst = false;
    for (int i = 0; i < nfa->n; i++) {
        switch (nfa->st[i].k) {
        /* [K50] The gate makes the `pos == n` view live for `(?m)$`'s own
         * reason: "or the end of the subject" is wave A's `end_ok`, and a
         * machine that could not see `pos == n` would refuse the empty match
         * at the end of every subject. */
        case N_CSTART: has_end = true; break;
        /* [DD-11.5] a context row that reads "no next character" makes the
         * `pos == n` view live: `\z` needs it (SUBJECT_END, the retired N_END
         * kind's reason), `(?m)$` needs it (`end_ok` IS its "or end of
         * subject" half), and `(?m)^` asks for it at the cost of one closure
         * on a construct already routed to ENG_ATTEMPT, as the retired
         * multiline `^` kind did. A four-cell row reads none. */
        case N_CTX:
            if (ctxfn_reads_absent_next(nfa->st[i].ctxfn)) has_end = true;
            /* No reverse machine may meet a row that reads "no previous
             * character": `pcrec_nfa_has_bot` routes every such pattern to
             * ENG_ATTEMPT, which builds none, and `sides_of` never sets a
             * reverse `left_abs` (ctx_span.md §4.2.3, R1's consequence). */
            DFA_INVARIANT(cx, !reverse || !ctxfn_reads_absent_prev(nfa->st[i].ctxfn),
                          "a reverse DFA met a context row that reads an absent "
                          "previous character (the ENG_ATTEMPT routing of "
                          "pcrec_nfa_has_bot was bypassed)");
            break;
        /* [M6.2 wave D] `\G` refines NO alphabet and asks for NO position
         * view — it reads no byte and its truth at `pos` has nothing to do
         * with where `pos` sits in the subject. All it wants is the second
         * family of START states below. */
        case N_GSTART: has_gst = true; break;
        /* [GRAPH-FORM] U2 stage A: no build lowers a checker node yet, so
         * one here is a skipped stage, LOUD at the build's entry, before
         * `eps_cyclic` (whose N_CHK arm is an epsilon, the answer once the
         * mechanism lands) or any closure (whose arm is loud too). */
        case N_CHK:
            DFA_INVARIANT(cx, false, "a DFA build met a checker node (N_CHK) "
                          "before the checker mechanism landed");
            break;
        default: break;
        }
    }

    /* [UCP] U2 THE CLASS AXIS: the context-set list (the contributor table
     * above: every A_CTX set, the newline set of `(?m)^/$`, the encoding's
     * non-start set for K50's gate), then the alphabet refined by it, then the
     * atoms. It replaces wave B/C's `has_word`/`has_nl` flags and K50's
     * `startcls` — three hand-threaded facts with three consumers each — and
     * the fixed four-value partition they fed. */
    int8_t *cbit = pcrec_arena_alloc(&cx->arena, (size_t)(nfa->n ? nfa->n : 1));
    /* [UCP] U3 T4 row 1 (ucp_design.md §0.1): an island NFA builds a
     * character-stepped machine — the fact is the NFA's, recorded by its
     * builder, so no caller can pair an island NFA with a byte machine. */
    d->island = nfa->island;
    d->nchr = 0;
    d->niset = 0;
    int8_t *wsi = pcrec_arena_alloc(&cx->arena, (size_t)(nfa->n ? nfa->n : 1));
    uint32_t chrv[PCREC_MAX_CHAR_STEP_ATOMS];
    if (!ctx_collect(cx, nfa, d, cbit)) return;
    eqclasses(nfa, d);
    if (d->island && !island_atoms(cx, nfa, d, wsi, chrv)) return;
    if (!ctx_atoms(cx, d, chrv)) return;
    /* R1 A-3: the binding constraint for table machines is total emitted
     * table entries (gcc time is flat in data size), not state count alone */
    const int ncell = d->ncls + (d->island ? d->nchr : 0);
    d->maxstates = maxstates;
    if (d->maxstates > PCREC_MAX_TABLE_ENTRIES / ncell)
        d->maxstates = PCREC_MAX_TABLE_ENTRIES / ncell;

    /* Per-compile closure scratch: an automatic local, every buffer from this
     * compile's arena, nothing shared between compiles (see CloScratch).
     * Arena memory is zeroed, so generation 1 starts clean and the context
     * and memo tables start empty and allocate on first use. */
    CloScratch sc;
    memset(&sc, 0, sizeof sc);
    sc.cx = cx;   /* K61: DFA_INVARIANT's refusal needs it */
    sc.seen.mark = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(uint32_t));
    sc.seen.n = nfa->n;
    sc.emit.mark = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(uint32_t));
    sc.emit.n = nfa->n;
    sc.memo.ar = sc.ctxs.ar = sc.ks.ar = &cx->arena;
    sc.lcyc = eps_cyclic(&cx->arena, nfa);

    /* [M6.2 wave A] THREE closure buffers, not two — make_state computes
     * base / eol / end views.
     * [M6.2 wave B] SIX: each of those three had a word-view twin.
     * [M6.2 wave C] NINE: the class axis is three-valued. Allocated for the
     * worst case and INDEXED by (view, class-context); the guards in
     * make_state decide how many are actually written. */
    int *scratch = pcrec_arena_alloc(&cx->arena,
                               (size_t)nfa->n * 3 * d->natoms * sizeof(int));
    int *pre = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));

    Mach m = { .prune = prune, .reverse = reverse, .noacc = false,
               .has_end = has_end, .has_gst = has_gst,
               .natoms = d->natoms, .atomvec = d->atomvec };
    /* [FINDALL-NEXT] I0 the notempty root's START closures: unpruned, so
     * every thread below an empty accept survives, and never accepting, so
     * the empty matches at the start are gone (Dfa.notempty). */
    Mach ne = m;
    ne.prune = false;
    ne.noacc = true;
    const Mach *sm = d->notempty ? &ne : &m;
    sc.cbit = cbit;
    sc.ns_bit = -1;
    const unsigned readable = d->nctx ? ~ctx_rows_knobbed() : 0u;
    for (int k = 0; k < d->nctx; k++)
        if (ctx_entry_live(d, k) && d->ctx[k].row == CTXROW_NOSTART)
            sc.ns_bit = k;
    if (!(readable & (1u << CTXROW_CTX)))   /* a knob cuts the A_CTX readers */
        for (int i = 0; i < nfa->n; i++) cbit[i] = -1;

    /* [ENG-ABS] `root` IS A PARAMETER. It was `nfa->start` here, which is the
     * state `pcrec_nfa_wrap_unanchored` installs — the start-anywhere self-loop. The
     * anchored MATCH-HERE machine is this same construction rooted at
     * `nfa->anch_start` instead, i.e. the pattern's own first state, which the
     * wrap deliberately leaves addressable (src/ir/nfa.c). Nothing else in
     * this file knows the difference: no `anchored` clause, no second closure,
     * no special case — docs/design/anchored_match_unwrapped.md §2. */
    /* THE START STATES, and mechanism 4 is why there is more than one
     * (assertions_design.md §3.8). `s0` is the boundary context: there is no
     * byte on the far side at all — neither a word character nor a newline —
     * so it needs no twins. `s1u[]` are the interior contexts, chosen at
     * runtime from the seed byte's class: `s[startpos-1]` for the forward
     * machine, `s[end]` for the reverse one. Without them a search at
     * `startpos > 0` evaluates a leading `\b` as if the window were the whole
     * subject, which §3.8.1 measures diverging from libpcre2 on 5 of 10
     * cells; [M6.2 wave C] adds `(?m)^`'s own use of the same dispatch, where
     * the seed byte is INSIDE the window at every attempt but the first. */
    /* [M6.2 wave D] `s0` is closed with `\G` TRUE, and that is a derivation
     * rather than a convention: an attempt loop runs `start` from `startpos`
     * upward, so `start == 0` implies `startpos == 0` implies
     * `start == startpos`. §4.2's table has no `(start == 0, \G false)` row
     * for exactly that reason — it is the one combination that is
     * unreachable, and closing `s0` with the bit clear would silently delete
     * `\G\A`-shaped matches at offset 0. */
    d->s0 = make_state(cx, nfa, d, sm, &root, 1, true, true, UPC_PLAIN,
                       &sc, scratch);
    d->s1u[UPC_PLAIN] =
        make_state(cx, nfa, d, sm, &root, 1, false, d->notempty, UPC_PLAIN,
                   &sc, scratch);
    for (int u = UPC_PLAIN + 1; u < m.natoms; u++)
        d->s1u[u] = make_state(cx, nfa, d, sm, &root, 1, false, d->notempty, u,
                               &sc, scratch);
    /* [M6.2 wave D] `\G`'s interior family, closed only when the machine has
     * a `\G` to gate — the same pay-only-when-it-differs guard `has_end` is
     * written with, and for the sharper of the two
     * reasons. Without the guard these calls would compute closures identical
     * to `s1u[]`'s and intern to the same ids (so no state numbering and no
     * emitted byte would move), but they would still cost up to three extra
     * closures and their `subset_elems` charge on EVERY pattern in the
     * corpus. `has_end`'s own guard is here because exactly that cost put a
     * `[a-z]{0,30000}` compile over tests/resource/'s CPU budget once.
     *
     * THIS WAVE'S REFERENCE KNOB IS NOT HERE, and its absence is deliberate:
     * `-DPCREC_NO_GSTART` lives at the three EMITTER decision points in
     * `src/gen/emit_dfa.c` instead. The three knobs above sit in this file
     * because the thing they turn off is a construction in this file — but a
     * knob that shares a source with the code a sabotage edits CANCELS that
     * sabotage in both builds, which this wave measured on wave B's own row
     * (see `emit_attempt`'s comment and tests/mech/sabotages/S71's
     * annotation). Putting the knob where the emitted TEXT is chosen makes
     * the reference build structurally the pre-wave emitter, which no edit to
     * the analysis can undo. */
    for (int u = 0; u < m.natoms; u++)
        d->s1g[u] = m.has_gst && !d->notempty
            ? make_state(cx, nfa, d, sm, &root, 1, false, true, u,
                         &sc, scratch)
            : d->s1u[u];
    for (int u = m.natoms; u < PCREC_MAX_CTX_ATOMS; u++)
        d->s1u[u] = d->s1g[u] = -1;   /* no such atom: never read */

    /* worklist: any state (including EOL variants) with an unfilled row */
    for (int si = 0; si < d->n; si++) {
        /* [ENG-ABS] An OPTIONAL machine that hit a cap stops HERE. Without
         * this the loop would still terminate — `d->n` stops growing once
         * `intern` starts returning `PCREC_DFA_DEAD` — but it would walk out
         * every remaining row of a machine nothing will emit. */
        if (d->overflowed) return;
        for (int c = 0; c < d->ncls; c++) {
            if (d->st[si].tr[c] != -2) continue;
            /* [UCP] U3 the non-ASCII byte column is never stepped
             * (island_cells below fills it). */
            if (d->island && c == d->isl_na) continue;
            uint8_t b = d->rep[c];
            /* [M6.2 wave B] The class decides BOTH halves of the context, and
             * this is the line that makes the class views free on the hot
             * path:
             *
             *  - which of the source state's closures may consume `b` — the
             *    one closed for `b`'s own class-axis context, because that IS
             *    the byte those threads are about to consume; and
             *  - the context the TARGET is closed under, which is the same
             *    fact one position later.
             *
             * Both are compile-time facts of the class, so the emitted
             * transition is the pre-wave single table read. */
            int cu = upc_of_class(d, c);
            /* Read the source list ONCE, here, and never across the
             * make_state below — that call can realloc `d->st` out from under
             * a held pointer, which is what the pre-wave code's re-read at
             * every access was guarding against. */
            const int *src = d->st[si].up[cu].list;
            int nsrc = d->st[si].up[cu].nlist;
            int npre = 0;
            for (int j = 0; j < nsrc; j++) {
                int ns = src[j];
                if (cls_has(nfa->st[ns].cls, b)) pre[npre++] = nfa->st[ns].t1;
            }
            /* [M6.2 wave D] `gst_ok` is FALSE at every successor and there is
             * no case to consider: one transition means one byte consumed,
             * so `pos > startpos` unconditionally. That single `false` is
             * what makes mid-pattern `\G` (`a\Gb`) fall out correctly with no
             * special case anywhere — the branch simply dies in the closure
             * (§4.2's last paragraph, and `a\Gb` is measured never-matching
             * against libpcre2 at every startpos this wave swept). */
            int tgt = make_state(cx, nfa, d, &m, pre, npre, false, false, cu,
                                 &sc, scratch);
            d->st[si].tr[c] = tgt;
        }
        if (d->island) island_cells(cx, nfa, d, &m, si, wsi, pre, &sc, scratch);
    }
    /* D164 B3 (endmark.md §R.3): an untagged machine's accept values are the
     * set {0} or nothing, which is what lets the value compares stand for the
     * truth compares on every artifact without the mark. */
    if (!d->tagged)
        for (int si = 0; si < d->n; si++)
            for (int u = 0; u < d->natoms; u++)
                DFA_INVARIANT(cx, d->st[si].up[u].accept <= 1,
                              "an untagged DFA state carries an accept value "
                              "above 1 (endmark.md R.3)");
}

/* [NEVER-MATCH] True when no state of `d` accepts in any view: nothing the
 * machine reads can end in a match. The end and eol views are states of `d`
 * too, so their accepts are covered; `d->n == 0` (no live state at all) is
 * the vacuous case. The empty engine's test on the attempt route and the
 * forward half of `pcrec_dfa_pair_matches_nothing` ([PFFIX], pffix_report.md). */
bool pcrec_dfa_accepts_nowhere(const Dfa *d)
{
    for (int s = 0; s < d->n; s++)
        for (int u = 0; u < d->natoms; u++)
            if (d->st[s].up[u].accept) return false;
    return true;
}

/* [NEVER-MATCH] True when the unanchored pair (forward `fd`, reverse `rd`)
 * proves the pattern matches nothing: no live forward start, no forward
 * accept, or every reverse start dead. The reverse machine needs EVERY start
 * dead, not `s0` alone: `s0` is "no character to the right of the match", and
 * a pattern ending in a lookahead that needs one (`z(?=a)`) has a dead `s0`
 * and live seeds ([UCP] U2). One derivation for the empty LOCATE row on the
 * unanchored route (`unanch_start`, src/gen/emit_dfa.c) and the
 * `never_matches` fact (src/facts/kset.c). */
bool pcrec_dfa_pair_matches_nothing(const Dfa *fd, const Dfa *rd)
{
    if (fd->s0 < 0 || pcrec_dfa_accepts_nowhere(fd)) return true;
    if (rd->s0 >= 0) return false;
    for (int u = 0; u < rd->natoms; u++)
        if (rd->s1u[u] >= 0) return false;
    return true;
}

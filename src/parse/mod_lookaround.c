/* mod_lookaround.c — module `lookaround` ([M6.6.2]): the ONE group port all
 * six registry rows dispatch through.
 *
 * Design: docs/design/lookaround_design.md, panel-approved at R33
 * (docs/dev/reviews/2026-08-23-r33-lookaround-design.md). §8.1 is this file's
 * charter; §2.5, §2.6 and §2.7 are the three rules it enforces.
 *
 * WHAT A LOOKAROUND IS, in one sentence (design §0.2): a SUB-MATCH whose
 * result is a VERDICT and whose POSITION is discarded. Everything this file
 * does follows from that — the node consumes nothing (the width analyses
 * all answer 0, and `pcrec_nullable` answers true), it is not a
 * capturing construct (`cx->ncap` is untouched here; groups INSIDE the body
 * capture exactly as they would anywhere else, measured: `(?=(a))a` on "a" is
 * (0,1) with g1=(0,1)), and the lowering is `vm_atomic`'s shape plus a saved
 * cursor (src/gen/emit_vm.c's `vm_look`).
 *
 * ONE PORT FOR SIX ROWS, and design §8.1's reason is the one that matters: the
 * six constructs differ ONLY in the three `Ast.u.look` flags this function
 * sets, so a second port function would be a SECOND PLACE the `<`-tail split
 * is decided. The dispatch below is a single table keyed on the row's own
 * `sel`/`tail` — the same two fields the registry arbitrated on to get here —
 * so the port cannot disagree with the row that elected it.
 *
 * THE WAVE B+C SPLIT IS GONE, AND WAVE D IS WHAT SPENT IT (design §8.3, R33
 * V-3). D65 derives a row's `built` column from the PORT's `ExtResult` at
 * `WANT_RESULT` (src/dump/syntax_dump.c) and never runs the emitter, so the
 * column flips for exactly the rows whose tail this function ACCEPTS. Wave
 * B+C recognised the three LOOKAHEAD tails (`=`, `!`, `*` at the `(?`
 * doorway) and DECLINED the three `<` tails with the enabled-but-unbuilt
 * diagnostic — the honest answer while `vm_look` had no back-step. Wave D
 * landed `PCREC_ENCE_BACK_STEP` (src/enc/enc_byte.c) and §3.4's emitted
 * shape, so THE DECLINE AND ITS `built` COLUMN ARE DELETED: all six rows read
 * `built`, and the table below has no `built` field left to disagree about.
 * Nothing else in this file changed for the lookbehind, because
 * `Ast.u.look.behind` was always set from the table — what wave D added here
 * is §2.5's WIDTH RULE, and nothing else.
 *
 * §2.5's WIDTH RULE, WHICH IS THIS FILE's THIRD AND LAST CHECK. (Since
 * [VLOOKBEHIND] stages 1-2 a branch may VARY up to the 255 cap and the
 * widths are the entries `pcrec_lbw_lo`/`_hi`/`_hs`; `la_widths`' header is
 * the rule today. The fixed-width text below is wave D's.) A lookbehind
 * body's every TOP-LEVEL BRANCH must have a FIXED width in CHARACTERS —
 * its least and greatest widths equal, both finite ([M5.0] stage 2:
 * 10.46 measures lookbehind length in characters, utf8_design.md §5.6, and
 * the seam's `back_step` walks characters). Widths may DIFFER between branches —
 * `(?<=a|bc)x` ships and is a python `re` ERROR (design §7 G1) — and a body
 * with any variable-width branch is refused HERE, with a pattern offset,
 * rather than discovered by the emitter.
 *
 * WHY TOP-LEVEL BRANCHES AND NOT THE WHOLE BODY, because the asymmetry is the
 * single most likely thing in this module to be read as a defect: §2.4
 * MEASURED that PCRE2 tries a lookbehind's top-level branches in WRITTEN
 * order and, WITHIN one branch, tries the step-back LENGTH longest-first. A
 * branch of one fixed width has one length, so the loop that would order them
 * has one iteration and written order is the whole answer. That is why
 * `(?<=a|bc)x` (two branches, widths 1 and 2) ships and `(?<=(a|bc))x` (ONE
 * branch of width 1..2) is refused: the second needs the longest-first loop
 * this module does not build. §2.5's three reasons for chartering that loop
 * rather than shipping it are in the design.
 *
 * WHY THE DECLINE WAS AN `EXT_REFUSAL` AND NOT AN `EXT_NOT_MINE`, kept
 * because §2.5's refusal is answered the same way: the `(?` doorway CANNOT
 * decline (internal.h's ExtResult comment — its catch-all is REJECTED, so
 * `EXT_NOT_MINE` from it is a registry defect the wall reports).
 *
 * `\K` IS REFUSED INSIDE A LOOKAROUND (§2.7), PERMANENTLY. libpcre2 10.46
 * refuses it in all four polarities with err 199, whose own text names
 * `PCRE2_EXTRA_ALLOW_LOOKAROUND_BSK`; pcrec matches the DEFAULT and does not
 * implement the option (adopting any `EXTRA_*` bit is a D38 ruling event).
 * Frank ruled the reopening closed on 2026-08-23: "it's considered bad mojo
 * and weird". THE CHECK IS NEEDED RATHER THAN FREE — `\K` is module
 * `assertions` and already ships, so without it `(?=a\K)b` would compile
 * today's `\K` inside tomorrow's lookaround and quietly move the reported
 * match start. `la_has_kreset` below is RECURSIVE THROUGH NESTED GROUPS AND
 * NESTED LOOKAROUNDS and stops AT the assertion's `)` (R33 C1-7): §2.7's
 * eleven refused cells include `(?=(a\K))x`, `(?=a(?:\K))x` and
 * `(?=(?:(?=\K)))x` — the three an immediate-children check would miss — and
 * its four COMPILING cells (`(?=a)\Kb`, `a(?=b)\Kc`, `(?<=a)\Kb`, `a\Kb`) are
 * what a check latching on "a lookaround was seen" would wrongly break. Both
 * sets are `tests/lookaround/refused.rxt`'s and sabotage row S128's.
 *
 * A LOOKAHEAD STILL WRITES `widths = NULL` AND `nbranch = 0`, and that is the
 * ANSWER rather than a placeholder: a lookahead has no width rule at all —
 * any body is legal, measured in both oracles — so there is nothing to
 * tabulate. The two fields are one fact and are written together.
 */

#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
#include "parse/parse_mods.h"

/* THE ROW TABLE — the six constructs, and the only place the three flags are
 * decided. Keyed on the row's own `sel` and `tail`, the two fields
 * `pcrec_registry_arbitrate` already matched to elect the row, so this table
 * cannot elect a different construct than the registry did.
 *
 * THE `built` COLUMN IS GONE AT WAVE D. It existed for exactly one wave and
 * carried exactly one fact — that `vm_look` had no back-step yet — and with
 * `PCREC_ENCE_BACK_STEP` landed there is nothing left for it to say. All six
 * rows are built, so D65 reads `built` for all six. */
typedef struct {
    int         sel;
    const char *tail;       /* NULL for a tail-less row */
    bool        behind;
    bool        neg;
    bool        atomic;
} LaRow;

static const LaRow la_rows[] = {
    /* sel  tail  behind  neg   atomic */
    { '=',  NULL, false, false, true  },
    { '!',  NULL, false, true,  true  },
    /* `(?*X)` is PCRE2's NON-ATOMIC positive lookahead — the `(?` spelling of
     * `(*napla:...)`, proven behaviourally rather than by its name (§2.2, on
     * "abab"): `(?*(a|ab))\1$` is (2,4) where `(?=(a|ab))\1$` is NOMATCH. */
    { '*',  NULL, false, false, false },
    /* THE THREE `<` TAILS. `(?<` is three constructs and a name, split by tail
     * at SR-9; every other tail byte is the named-group row and never reaches
     * this port. Wave D built them: what distinguishes them here is still one
     * bool, because the direction changes the LOWERING (§3.4) and not the
     * parse — plus §2.5's width rule, which `la_widths` below enforces. */
    { '<',  "=",  true,  false, true  },
    { '<',  "!",  true,  true,  true  },
    { '<',  "*",  true,  false, false },
};

/* Resolves `rw` to its LaRow (behind/neg/atomic flags): follows one
 * alias-to-primary hop when `rw->family` is set (an alpha `(*name` spelling),
 * otherwise matches `rw->sel`/`rw->tail` against the fixed `la_rows` table.
 * Returns NULL for an inconsistent registry row (registry_check.c's own job to
 * prevent). */
static const LaRow *la_kind(const RegRow *rw)
{
    /* [M6.6.2 wave F] AN ALIAS ROW RESOLVES TO ITS PRIMARY FIRST, and this is
     * THE ONE PLACE an alpha spelling is turned into a construct.
     *
     * The twelve `(*` alpha rows (registry.c's `VERB_LA`) carry their
     * primary's own `syntax` in `family` — D71 item 3's field, whose value IS
     * the family's canonical spelling. So an alias does not get flags of its
     * own to be wrong about: it names a ROW, that row's `sel`/`tail` select
     * the LaRow below, and `la_rows` stays the only table where `behind`,
     * `neg` and `atomic` are decided. Twelve more LaRow entries would have
     * been twelve more chances for `(*nla:` to come out positive.
     *
     * ONE LEVEL, NOT A CHAIN: a primary has `family == NULL` by construction
     * (it IS its family's canonical spelling), so the recursive call below
     * cannot re-enter this branch. A row whose `family` names another ALIAS
     * — or names nothing at all — falls out as NULL and reaches the caller's
     * `BAD_ROW`, which is the honest answer for a registry that has been
     * edited into an inconsistent state. `tests/registry/registry_check.c`
     * fails such a row long before a user could reach it. */
    if (rw->family) {
        size_t n;
        const RegRow *rows = pcrec_registry(RK_GROUP, &n);
        for (size_t i = 0; i < n; i++)
            if (!rows[i].family && rows[i].syntax &&
                strcmp(rows[i].syntax, rw->family) == 0)
                return la_kind(&rows[i]);
        return NULL;
    }

    for (size_t i = 0; i < sizeof la_rows / sizeof la_rows[0]; i++) {
        const LaRow *k = &la_rows[i];
        if (k->sel != rw->sel) continue;
        if ((k->tail == NULL) != (rw->tail == NULL)) continue;
        if (k->tail && strcmp(k->tail, rw->tail) != 0) continue;
        return k;
    }
    return NULL;
}

/* §2.7's scope, as a walk. TRUE when an `A_KRESET` occurs ANYWHERE in this
 * subtree — through nested groups, quantifiers, atomic groups and nested
 * lookarounds alike.
 *
 * A nested lookaround's own body is reached by its own port first (the inner
 * `(?=\K)` of `(?=(?:(?=\K)))x` refuses before this walk ever runs), so the
 * `A_LOOK` arm below is belt-and-braces rather than the mechanism — but it is
 * the arm a reader would expect to find, and leaving it out would make the
 * three-cell claim above depend on parse ORDER rather than on this predicate.
 *
 * BOTH SPINES ARE WALKED ITERATIVELY (D10/DD-10): a flat concatenation is as
 * long as the pattern, and this project has paid for that lesson three times.
 * There is NO `default:` — mrl.c:18-24's rule — so a node kind added later is
 * a compile error here rather than a silent "no `\K` in that". */
static bool la_has_kreset(const Ast *a)
{
    for (;;) {
        switch (a->k) {
        case A_KRESET:
            return true;
        case A_CLASS: case A_EMPTY: case A_EOL:
        case A_CTX: case A_GSTART: case A_BREF:
        case A_VAR:
        case A_CALLOUT:
            return false;
        /* [DD-14] ANSWERS `false`, AND THE ARM CARRIES AN OBLIGATION FOR THE
         * WAVE THAT BUILDS THE PRODUCER. Read it before touching this line.
         *
         * NOT IN subroutines_design.md §4.4a's TABLE: this site did not exist
         * when that census was taken at eacac76 — it is `lookaround`'s own,
         * added after — so its verdict is decided here rather than inherited.
         *
         * WHY IT CANNOT ANSWER ANYTHING ELSE TODAY. This predicate runs
         * INSIDE THE PARSE HOOK, at the moment the lookaround body is parsed,
         * to raise §2.7's refusal with a pattern OFFSET. A call's
         * `u.call.body` is filled by the END-OF-PARSE resolution pass
         * (subroutines_design.md §4.2) — later — and a FORWARD call names a
         * group that has not been parsed yet at all. So at the instant this
         * walk runs, `.body` is NULL and there is no callee to inspect: the
         * question "does the callee contain a `\K`" is not merely forbidden
         * here by §4.4's back-edge rule, it is UNANSWERABLE here.
         *
         * **WAVE B+C DISCHARGED IT WITH THE THIRD ANSWER, AND `false` IS
         * THEREFORE THE PERMANENTLY CORRECT ONE.** This comment used to say
         * the wave with the producer must either re-run the check after
         * resolution over the call graph, refuse a call inside a lookaround
         * body, or MEASURE what 10.46 does. It measured, and **PCRE2's RULE
         * IS LEXICAL**: `(?=(a\Kb))x` is error 199, and `(?=(?1))(a\Kb)` —
         * where the `\K` is reached THROUGH A CALL — COMPILES and matches
         * (1,2) on "ab". The first two answers would have refused patterns
         * 10.46 accepts.
         *
         * AND pcrec ALREADY REPRODUCES IT, which is what makes "answer
         * `false` and stop" a measurement rather than a shrug: the lane built
         * the post-graph check, measured the oracle, deleted the check and
         * re-measured — 7 of 7 cells agreeing, INCLUDING the isolating
         * `^(?:((?:a)\Kb)){0}(?=(?1))ab$`, where the `\K` is reachable ONLY
         * through the call inside the lookahead. The reason is structural:
         * design §5.3a excludes slots 0 and 1 from `W` BY CONSTRUCTION so a
         * `\K` survives the RETURN, and `vm_look` restores the CURSOR from
         * `SLOT_LOOK_POS` rather than slot 0 so it survives the ASSERTION.
         * `\K` is a PATH FACT at both boundaries.
         *
         * The measurement and the cells are recorded at
         * `src/opt/callgraph.c`'s own `\K` note and in
         * `tests/recursion/kreset.rxt`. */
        case A_CALL:
            return false;
        case A_CAP: case A_REP: case A_ATOMIC: case A_LOOK:
        case A_WCLASS:   /* [CLS-TREE] S3: never at parse time; its child */
            a = a->l;
            continue;
        case A_CAT: case A_ALT: {
            const AKind k = a->k;
            const Ast *t = a;
            for (; t->k == k; t = t->l)
                if (la_has_kreset(t->r)) return true;
            a = t;
            continue;
        }
        case A_BOOL:
            PCREC_FILTER_EACH(f, a)
                if (la_has_kreset(f->body)) return true;
            a = a->l;
            continue;
        }
        return false;
    }
}

/* [LIM-1] (D90): this module's limits, generated from src/core/limits.def,
 * the single derivation `pcrec --list-limits` dumps. */
#define PCREC_LIMIT_MOD_LOOKAROUND(name, value, unit, kind, override, anchor, desc, default_name) \
    enum { name = (value) };
#include "core/limits.def"
#undef PCREC_LIMIT_MOD_LOOKAROUND

/* §2.5's WIDTH RULE, as a table ([VLOOKBEHIND] stage 1, vlookbehind.md
 * §5.2; stage 2, §6.2.2 orders 4-8). Fills `out[0..nbr-1]` with each
 * TOP-LEVEL branch's [lo, hi] range IN WRITTEN ORDER and returns LBW_OK, or
 * returns the first rule a branch breaks with that branch's offending figure
 * in `*bad`.
 *
 * WRITTEN ORDER IS THE WHOLE POINT AND IT IS THE REVERSE OF THE WALK (§2.4
 * level 1). `p_alt_info` builds a flat alternation LEFT-NESTED — `a|b|c` is
 * `A_ALT(A_ALT(a, b), c)` — so descending the `->l` spine yields the branches
 * BACKWARDS through `->r`, with the FIRST branch left over as the innermost
 * `->l`. `pcrec_lookbehind_branches` undoes that, which is what makes
 * `out[0]` the branch PCRE2 tries first. Get this backwards and
 * `(?<=(a)|(aa))c` on "aac" reports the wrong group — the cell §2.4 measured.
 *
 * IT IS NOT A SECOND BRANCH-SPLITTING RULE. `nbr` comes from `AltInfo`
 * (PARSE-1), computed by the LOOP THAT DROVE THE PARSE, and the split asserts
 * it rather than re-deriving it (D24).
 *
 * THE VALUES are the lookbehind entries' (src/opt/mrl.c): `lo`, `hi` and the
 * bound `hs`, with the group table `tab` (NULL for a lookbehind
 * settled at parse, which holds no reference and no call) and the clamped
 * arithmetic, so a finite length is never read as unbounded. A
 * backreference reads its group's row and a call its target's: libpcre2
 * bounds a backreference by its group and accepts `(a)(?<=\1)x`.
 *
 * THE RULE IS PCRE2's, MEASURED AGAINST libpcre2 10.46, IN CHARACTERS (bytes
 * under `byte`), and every refusal it makes PCRE2 makes too but one:
 *   4. every branch must be BOUNDED, read on `hs` and tested FIRST, whatever
 *      the branch's `hi` (err 125; `(?<=a+|${v})x` refuses here). A `{0}`
 *      section is width 0 in `hs` too, so `(?<=(?:a+){0}x)y` is width 1 and
 *      compiles where libpcre2 refuses it (the owner's ruling 2026-12-02,
 *      "zero-count-accept: width"; pattern_language.md §7.4);
 *   5. a branch whose `hi` is unbounded and `hs` finite — its length
 *      depends on a match-time length (a variable, a consuming callout,
 *      directly or through a backreference or a call) — is MARKED and
 *      reported at 8, after every branch has passed 4-7, so a branch that is
 *      unbounded on its own still gets err 125's sentence (`(?<=a+|${v})x`).
 *      Its table entry stays the arena's [0, 0], which 7 never refuses;
 *   6. every branch's maximum is at most LA_LOOKBEHIND_BRANCH_MAX, fixed or
 *      varying (err 187);
 *   7. once ANY branch varies, every branch's maximum is at most
 *      LA_LOOKBEHIND_VAR_MAX (err 200, PCRE2's default max_varlookbehind);
 *   8. a marked branch: NOT BUILT, pcrec's capability (pcrec-only syntax).
 * 4-6 are checked per branch LAST-WRITTEN FIRST (the walk's historical
 * order, so a refusal reports the branch it always reported), then 7, then
 * 8. Orders 1-3 (duplicate name, branch reset, re-entry) are the judging
 * walk's, below; this table is asked after them.
 *
 * BOTH ENDS MUST BE EXACT, and that is a change from the fixed-only rule,
 * where a loose minimum could only refuse. Now an under-estimated `lo` (or an
 * over-estimated `hi`) makes a one-length branch VARY: it switches the cap on
 * for every branch and moves the branch to the candidate loop. The end-check
 * stays emitted on both polarities as the run-time evidence; S136 plants a
 * stored pair that is wrong at both ends.
 *
 * A NESTED LOOKAROUND INSIDE A BRANCH CONTRIBUTES 0 AT BOTH ENDS (§3.1(d),
 * wave A's arms), so `(?<=a(?=b))x` stays one-length 1 — it is what both
 * analyses already answer for A_LOOK. */
typedef enum {
    LBW_OK, LBW_UNBOUNDED, LBW_CEILING, LBW_CAP, LBW_NOTBUILT,
    LBW_DUPNAME, LBW_BRESET, LBW_REENTRY
} LbVerdict;
static LbVerdict la_widths(Ctx *cx, const PcrecGroupTab *tab, const Ast *body,
                           int nbr, LookWidth *out, long long *bad)
{
    const Ast **br = pcrec_arena_alloc(&cx->arena, (size_t)nbr * sizeof *br);
    pcrec_lookbehind_branches(cx, body, nbr, br);

    bool varies = false, notbuilt = false;
    for (int i = nbr - 1; i >= 0; i--) {
        if (pcrec_lbw_hs(br[i], tab) >= PCREC_W_UNBOUNDED) {
            *bad = PCREC_W_UNBOUNDED;
            return LBW_UNBOUNDED;
        }
        const long long hi = pcrec_lbw_hi(br[i], tab);
        if (hi >= PCREC_W_UNBOUNDED) {
            notbuilt = true;    /* order 5: reported at 8 */
            continue;
        }
        *bad = hi;
        if (hi > LA_LOOKBEHIND_BRANCH_MAX) return LBW_CEILING;
        out[i].lo = (int)pcrec_lbw_lo(br[i], tab);
        out[i].hi = (int)hi;
        varies |= out[i].lo < out[i].hi;
    }
    if (varies)
        for (int i = nbr - 1; i >= 0; i--)
            if (out[i].hi > LA_LOOKBEHIND_VAR_MAX) {
                *bad = out[i].hi;
                return LBW_CAP;
            }
    return notbuilt ? LBW_NOTBUILT : LBW_OK;
}

/* K123: the top-level branch split, `internal.h`'s declaration states the
 * contract. A spine SHORTER than `nbr - 1` is an internal error, not a
 * pattern error, so it aborts the compile by name rather than being folded
 * into §2.5's capability refusal — a caller told "your lookbehind is
 * variable-length" about a compiler bug has been told something false.
 * There is deliberately no "longer" error: an `A_ALT` left over after
 * `nbr - 1` peels is a GROUP's alternation in the first branch
 * (`(?<=(?:a|bc)|d)x`), which is legal, and treating it as spine was K123's
 * internal error on every such pattern. */
void pcrec_lookbehind_branches(Ctx *cx, const Ast *body, int nbr,
                               const Ast **out)
{
    const Ast *a = body;
    for (int i = nbr - 1; i >= 1; i--) {
        if (a->k != A_ALT)
            pcrec_ctx_fail(cx, 0, "internal error: a lookbehind body's alternation "
                            "spine is shorter than its reported branch count");
        out[i] = a->r;
        a = a->l;
    }
    out[0] = a;
}

/* [DD-14.LB] §2.5's REFUSAL SENTENCE — ONE HOME, TWO TIMINGS.
 *
 * The width rule is asked at parse (a lookbehind with no reference and no
 * call, judged at its OUTERMOST lookbehind's close) and at
 * `pcrec_postresolve` (every other), and the two asks must produce the SAME
 * BYTES: they are one rule. The two paths RAISE it differently — the hook is
 * inside a doorway and owes an `ExtResult`, the pass is not and calls
 * `pcrec_ctx_fail` — so what is shared is the text.
 *
 * IT IS BYTE-IDENTICAL BY CONSTRUCTION AND NOT BY TRANSCRIPTION: the doorway
 * epilogue is `pcrec_ctx_fail(cx, r->at, "%s", r->msg)` (src/parse/ext.c), so
 * `REFUSE(at, "%s", buf)` here and `pcrec_ctx_fail(cx, at, "%s", buf)` there
 * render the same string at the same offset through the same formatter.
 * `buf` is LA_MSG_MAX (256) bytes because `pcrec_ext_msgf` still cuts there.
 * It cannot truncate: the longest arm is rule 0's, under 180 bytes, and the
 * figures are at most the ceiling's 5 digits (the ceiling's clamp prints
 * "more than", not a figure).
 *
 * EVERY ARM BUT ONE IS A REFUSAL PCRE2 MAKES TOO (its err 125, 187 or 200;
 * pattern_language.md §2.4's shape 7), worded by what is refused (D26's
 * functional tier), and none names a raise flag. The one that is not,
 * LBW_NOTBUILT, is shape 5: pcrec's capability, stated as one, and worded by
 * LENGTH ([VLOOKBEHIND] stage 2, §6.2.4: `(${v})(?<=\1)x`'s body is `\1`,
 * which contains no variable). [VLOOKBEHIND] stage 2 adds three arms: the
 * duplicate name (order 1), the latent branch reset (order 2) and the
 * re-entry (order 3, K127's call arm included), each a bounded length, so
 * "unbounded" would be a false fact there (F8).
 *
 * THE CEILING'S FIGURE is the true length below the clamp. At the clamp
 * (`PCREC_W_UNBOUNDED - 1`, a finite length past 2^40) it prints "more than
 * 65535" rather than a number the clamp made up.
 *
 * [LIM-1] (D90): generated from src/core/limits.def, the single derivation
 * `pcrec --list-limits` dumps. */
static void la_width_refusal(char *buf, size_t n, LbVerdict why, long long bad)
{
    switch (why) {
    case LBW_UNBOUNDED:
        snprintf(buf, n, "every alternative of a lookbehind must have a "
                         "bounded length (this one is unbounded)");
        return;
    case LBW_CEILING:
        if (bad >= PCREC_W_UNBOUNDED - 1)
            snprintf(buf, n, "every alternative of a lookbehind must match at "
                             "most %d characters (this one has more than %d)",
                     LA_LOOKBEHIND_BRANCH_MAX, LA_LOOKBEHIND_BRANCH_MAX);
        else
            snprintf(buf, n, "every alternative of a lookbehind must match at "
                             "most %d characters (this one has %lld)",
                     LA_LOOKBEHIND_BRANCH_MAX, bad);
        return;
    case LBW_CAP:
        snprintf(buf, n, "every alternative of a lookbehind must match at "
                         "most %d characters once any alternative's length "
                         "varies (this one can match up to %lld)",
                 LA_LOOKBEHIND_VAR_MAX, bad);
        return;
    case LBW_NOTBUILT:
        snprintf(buf, n, "a lookbehind whose length depends on a variable or a "
                         "consuming callout, directly or through a "
                         "backreference or a call, is not implemented (its "
                         "length is known only when matching)");
        return;
    case LBW_DUPNAME:
        snprintf(buf, n, "a lookbehind may not contain a backreference by a "
                         "duplicated group name");
        return;
    case LBW_BRESET:
        snprintf(buf, n, "a lookbehind may not contain a backreference in a "
                         "pattern that uses (?|");
        return;
    case LBW_REENTRY:
        snprintf(buf, n, "a lookbehind's length may not depend on a group that "
                         "contains it");
        return;
    case LBW_OK:
        break;
    }
    snprintf(buf, n, "internal error: no lookbehind width refusal to report");
}

/* [DD-14.LB] `_pending` IS THE `widths == NULL` STATE READ OUT LOUD: a
 * lookbehind not yet JUDGED. It is a function rather than an open-coded test
 * at the pass because the encoding of "pending" is this module's business.
 * It answers false for a LOOKAHEAD without looking at `widths` at all — a
 * lookahead's NULL is the ANSWER (there is no width rule for one), not a
 * deferral. */
bool pcrec_lookaround_width_pending(const Ast *a)
{
    return a->k == A_LOOK && a->u.look.behind && a->u.look.widths == NULL;
}

/* ---- [VLOOKBEHIND] stage 2 THE JUDGING WALK (vlookbehind.md §6.2.2) ------
 *
 * WHICH lookbehind is reported, in libpcre2's order: a refused pattern
 * reports the FIRST fault in WRITTEN order (the manager's RDY-1 ruling).
 * The walk decides WHETHER and WHICH; the rule table decides WHY
 * (`lb_sentence`). Item widths come from the group table and the lookbehind
 * entries; the walk adds them into running sums and derives no width of its
 * own. ONE function's machinery, called at both timings: the parse hook (no
 * table — a subtree settled at parse holds no reference and no call, so
 * there is no edge, no path and no mark) and `pcrec_postresolve` (the table,
 * the region roots and the CLEAN mark).
 *
 * Walking L: L's branches first-written-first, each branch's items in
 * written order, descending into groups. At each item, in this order:
 *   - a lookbehind M met there, not yet judged, is walked NOW, on the
 *     current path, and blamed for its own faults (M nested in L, inside a
 *     lookahead at any depth, or inside a group entered below). A lookahead
 *     is SEARCHED for lookbehinds (DEFINE bodies inside it included) and
 *     nothing else in it is entered;
 *   - a reference or call whose target encloses the item, or is ON THE PATH
 *     (the groups entered by reference or call in the walks now open), is a
 *     fault of the innermost lookbehind being walked;
 *   - a reference or call to any other group: if the group's region root is
 *     CLEAN it is not entered; otherwise the walk enters its body and adds
 *     the group to the path;
 *   - a repeat of maximum 0 (a DEFINITION-ONLY node included) is not
 *     entered: its section is width 0 and vanishes from L's length (the
 *     owner's ruling 2026-12-02, "zero-count-accept: width"), so nothing
 *     in it is a reference, a call, a re-entry or a ceiling term of L.
 *     A plain `{0}` body is SEARCHED for lookbehinds, as a lookahead is,
 *     so a lookbehind written there is still judged in written order; a
 *     DEFINITION-ONLY body, there or in L itself, is not (its lookbehinds
 *     are judged last, on their own: `lj_judge_pending`);
 *   - then the item's own checks: its `hs` unbounded; a reference by a
 *     duplicated name (checked before entering); and the branch's running
 *     `hi` past 65535, checked only while the sum is finite (libpcre2's
 *     per-`{0}` ceiling is a stated divergence, §0 G1: pcrec never sums a
 *     `{0}` body).
 * After L's branches come L's cap and rule 0 (the width table). Running sums
 * are per branch, at every level.
 *
 * THE CLEAN MARK (r124 COMPLEXITY-1, r127 SOUNDNESS-2/3): one bit per group
 * NODE (the region root for a reference or call, the written `A_CAP` for
 * inline descent), set when its body walk RETURNS (never at entry: the
 * inline-open group reached by reference must be re-entered, SV21's
 * witness `(?<=(x(?<=\2)))(b\1)y`), shared by every lookbehind of the pass.
 * A CLEAN node is not walked again; its item still takes its checks and adds
 * its TABLE maximum to the enclosing sum. Soundness is §6.2.2's argument:
 * a returned walk met no stop, everything reachable from a CLEAN node is
 * CLEAN, so a later arrival would meet no stop either.
 *
 * THE WALK'S DEPENDENTS: V1's saturation of the followed column
 * (src/opt/callgraph.c, `cg_loop`) holds only while this walk's edge set
 * contains the column's (D1) and every deferred lookbehind is walked (D2).
 *
 * FULLY ITERATIVE on an arena frame stack, UNCAPPED (r127 COST-3): the path
 * is as deep as the group count, which nothing bounds, and a refusal at a
 * depth would be one libpcre2 does not make. Cost: each group body is walked
 * at most once per compile (plus once in the one walk that stops), each
 * lookbehind once; O((Dlook + Dgroup)·N + R + C) items, Dlook the lookahead
 * factor and Dgroup the inline-group nesting inside the lookbehind: an
 * un-referenced inline group's item check (`lj_check`'s `pcrec_lbw_hs`/`_hi`)
 * re-walks the group's subtree, so an item at group depth k is walked 1 + 2k
 * times. Dgroup is bounded by the parser's nesting limit (249); r146
 * COMPLEXITY-5 measured about 3.5x the depth-1 cost at the cap. Carrying the
 * child sums up instead would remove it; not needed today. */

typedef enum { JF_LOOK, JF_ALT, JF_SEQ, JF_SEARCH } JfKind;

/* One frame of the walk. LOOK: a lookbehind being walked (`v` its top-level
 * branches); ALT: a node's alternatives (`v`; one entry for a node that is
 * not an alternation); SEQ: one branch's items, written order, with its
 * running sum; SEARCH: a lookahead's subtree, `v` the explicit node stack. */
typedef struct {
    JfKind       k;
    const Ast  **v;
    int          n, i, cap;
    long long    sum;
    bool         finite;   /* the running sum is still checked */
    Ast         *blame;    /* the innermost lookbehind being walked */
    int          mark;     /* node id marked CLEAN at pop, or -1 */
    int          path;     /* node id leaving the path at pop, or -1 */
    const Ast   *item;     /* the item in the SEQ below checked at pop, or NULL */
    bool         skipdef;  /* SEARCH of a `{0}` body: its DEFINE bodies are skipped */
} JFrame;

typedef enum { JS_NONE, JS_FAULT, JS_REENTRY } JStop;

struct LbJudge {
    Ctx                 *cx;
    const PcrecGroupTab *tab;
    /* The O(N) numbering, postresolve only (`n == 0` at parse): node ids in
     * pre-order, so `id(x) <= id(y) < end[id(x)]` is "x's subtree holds y". */
    int           n;
    const Ast   **hkey;
    int          *hval;
    size_t        hmask;
    int          *end;
    unsigned char *clean;
    unsigned char *onpath;
    JFrame       *fr;
    int           nfr, capfr;
    bool          uncounted;   /* the driver's last pass: raise nothing */
};

/* Counts lookbehind node `a` (an A_LOOK with its width table, or an A_CTX
 * born of a lookbehind) toward `Ctx.lb_max`, in characters, through the
 * lowering row's column (checkers.md §2.1). K168's rule, whose one home is
 * `Ctx.lb_max`'s comment: a node the walk does not reach is not counted, and
 * neither is one reached only from the pending driver's last pass. */
static void lj_count(const struct LbJudge *j, const Ast *a)
{
    if (j->uncounted) return;
    if (a->k == A_LOOK)
        pcrec_lb_raise(j->cx, pcrec_look_reach_chars(j->cx, a));
    else if (a->k == A_CTX && a->u.ctx.lookbehind)
        pcrec_lb_raise(j->cx, 1);
}

/* The hash slot of node `p`. */
static size_t lj_slot(const struct LbJudge *j, const Ast *p)
{
    uint64_t h = (uint64_t)(uintptr_t)p;
    h ^= h >> 17;
    h *= 0x9E3779B97F4A7C15ull;
    return (size_t)(h >> 20) & j->hmask;
}

/* Node `p`'s id, or -1 (no numbering, or a node outside the final tree). */
static int lj_id(const struct LbJudge *j, const Ast *p)
{
    if (!j->n) return -1;
    for (size_t s = lj_slot(j, p); j->hkey[s]; s = (s + 1) & j->hmask)
        if (j->hkey[s] == p) return j->hval[s];
    return -1;
}

/* Does node id `outer`'s subtree hold node id `inner`? */
static bool lj_contains(const struct LbJudge *j, int outer, int inner)
{
    return outer >= 0 && inner >= 0 && outer <= inner && inner < j->end[outer];
}

/* A growable arena array of node pointers (the numbering's and the search's
 * explicit stacks). */
static void lj_vpush(Ctx *cx, const Ast ***v, int *n, int *cap, const Ast *a)
{
    if (*n == *cap) {
        int nc = *cap ? 2 * *cap : 16;
        const Ast **nv = pcrec_arena_alloc(&cx->arena, (size_t)nc * sizeof *nv);
        if (*n) memcpy(nv, *v, (size_t)*n * sizeof *nv);
        *v = nv;
        *cap = nc;
    }
    (*v)[(*n)++] = a;
}

/* Pushes the children of `a` the numbering and the lookahead search descend
 * into, last first, so they pop in written order: none for a leaf (and for a
 * call: `u.call.body` is the back edge), the body for a single-child kind,
 * both for a spine node, every operand for an `&`. */
static void lj_push_kids(Ctx *cx, const Ast ***v, int *n, int *cap, const Ast *a)
{
    switch (a->k) {
    case A_CLASS: case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART:
    case A_KRESET: case A_BREF: case A_VAR: case A_CALLOUT: case A_CALL:
        return;
    case A_CAP: case A_REP: case A_ATOMIC: case A_LOOK: case A_WCLASS:
        lj_vpush(cx, v, n, cap, a->l);
        return;
    case A_CAT: case A_ALT:
        lj_vpush(cx, v, n, cap, a->r);
        lj_vpush(cx, v, n, cap, a->l);
        return;
    case A_BOOL:
        for (int i = a->u.span->n - 1; i >= 0; i--)
            lj_vpush(cx, v, n, cap, a->u.span->f[i].body);
        lj_vpush(cx, v, n, cap, a->l);
        return;
    }
    /* No `default:` — coding_guide §1.3. */
}

/* Numbers the final tree in pre-order and fills the subtree ends, on an
 * explicit stack: an entry whose low bit is clear is a node to number, one
 * whose low bit is set closes the id stored beside it. O(N). */
static void lj_number(struct LbJudge *j, const Ast *root)
{
    Ctx *cx = j->cx;
    /* Count first, so the table is sized once. */
    const Ast **stk = NULL;
    int ns = 0, cs = 0, count = 0;
    lj_vpush(cx, &stk, &ns, &cs, root);
    while (ns) {
        const Ast *a = stk[--ns];
        count++;
        lj_push_kids(cx, &stk, &ns, &cs, a);
    }
    size_t hc = 16;
    while (hc < 2 * (size_t)count) hc <<= 1;
    j->hmask = hc - 1;
    j->hkey  = pcrec_arena_alloc(&cx->arena, hc * sizeof *j->hkey);
    j->hval  = pcrec_arena_alloc(&cx->arena, hc * sizeof *j->hval);
    j->end   = pcrec_arena_alloc(&cx->arena, (size_t)count * sizeof *j->end);
    j->clean = pcrec_arena_alloc(&cx->arena, (size_t)count);
    j->onpath = pcrec_arena_alloc(&cx->arena, (size_t)count);
    j->n = count;

    /* The second pass: ids at entry, ends at exit. An exit is pushed as a
     * NULL node followed by the id it closes, kept in a parallel int stack. */
    int *ids = pcrec_arena_alloc(&cx->arena, (size_t)count * sizeof *ids);
    int ni = 0, next = 0;
    ns = 0;
    lj_vpush(cx, &stk, &ns, &cs, root);
    while (ns) {
        const Ast *a = stk[--ns];
        if (!a) {
            const int id = ids[--ni];
            j->end[id] = next;
            continue;
        }
        const int id = next++;
        size_t s = lj_slot(j, a);
        while (j->hkey[s]) s = (s + 1) & j->hmask;
        j->hkey[s] = a;
        j->hval[s] = id;
        ids[ni++] = id;
        lj_vpush(cx, &stk, &ns, &cs, NULL);
        lj_push_kids(cx, &stk, &ns, &cs, a);
    }
}

/* Pushes a frame (the stack grows in the arena; a frame pointer held across
 * a push is stale) and returns it zeroed but for the defaults. */
static JFrame *lj_push(struct LbJudge *j, JfKind k, Ast *blame)
{
    if (j->nfr == j->capfr) {
        int nc = j->capfr ? 2 * j->capfr : 32;
        JFrame *nf = pcrec_arena_alloc(&j->cx->arena, (size_t)nc * sizeof *nf);
        if (j->nfr) memcpy(nf, j->fr, (size_t)j->nfr * sizeof *nf);
        j->fr = nf;
        j->capfr = nc;
    }
    JFrame *f = &j->fr[j->nfr++];
    memset(f, 0, sizeof *f);
    f->k = k;
    f->blame = blame;
    f->finite = true;
    f->mark = -1;
    f->path = -1;
    return f;
}

/* Pushes the ALT frame over `node`'s alternatives (one entry when `node` is
 * not an alternation): a group body, a repeat's body, an atomic body. */
static JFrame *lj_push_alt(struct LbJudge *j, const Ast *node, Ast *blame)
{
    JFrame *f = lj_push(j, JF_ALT, blame);
    f->n = pcrec_spine_flatten(j->cx, node, A_ALT, (Ast ***)&f->v);
    return f;
}

/* Pushes the LOOK frame that walks lookbehind `m`, blamed for its own
 * faults. */
static void lj_push_look(struct LbJudge *j, Ast *m)
{
    const int nbr = m->u.look.nbranch;
    if (nbr < 1)
        pcrec_ctx_fail(j->cx, 0, "internal error: a lookbehind carries no branch "
                        "count");
    JFrame *f = lj_push(j, JF_LOOK, m);
    f->v = pcrec_arena_alloc(&j->cx->arena, (size_t)nbr * sizeof *f->v);
    pcrec_lookbehind_branches(j->cx, m->l, nbr, f->v);
    f->n = nbr;
}

/* ORDER 1's predicate: does a reference by a duplicated name lie on the
 * width path of `x`'s body or of any group it reaches (lookaround bodies and
 * definition-only bodies are off the path)? A worklist over group numbers;
 * asked only on a refusal. */
static bool lj_dupname(struct LbJudge *j, const Ast *x)
{
    Ctx *cx = j->cx;
    const PcrecGroupTab *tab = j->tab;
    unsigned char *seen = pcrec_arena_alloc(&cx->arena,
                                            (size_t)pcrec_group_count(tab) + 1);
    const Ast **stk = NULL;
    int ns = 0, cs = 0;
    lj_vpush(cx, &stk, &ns, &cs, x->l);
    while (ns) {
        const Ast *a = stk[--ns];
        switch (a->k) {
        case A_BREF:
            if (a->u.bref.nrefs > 1) return true;
            for (int i = 0; i < a->u.bref.nrefs; i++) {
                const int g = a->u.bref.refs[i];
                const Ast *r = pcrec_group_root(tab, g);
                if (r && g > 0 && !seen[g]) { seen[g] = 1; lj_vpush(cx, &stk, &ns, &cs, r); }
            }
            continue;
        case A_CALL: {
            const int g = a->u.call.target;
            const Ast *r = pcrec_group_root(tab, g);
            if (r && !seen[g]) { seen[g] = 1; lj_vpush(cx, &stk, &ns, &cs, r); }
            continue;
        }
        case A_LOOK:
            continue;
        case A_REP:
            if (a->u.rep.rmax == 0) continue;   /* width 0: off the path */
            break;
        case A_CLASS: case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART:
        case A_KRESET: case A_VAR: case A_CALLOUT: case A_CAP: case A_BOOL: case A_ATOMIC:
        case A_CAT: case A_ALT:
            break;
        case A_WCLASS:      /* its byte child is walked below, like any kid */
            break;
        }
        lj_push_kids(cx, &stk, &ns, &cs, a);
    }
    return false;
}

/* ORDER 3's predicate, for a re-entry stop on target node `target`: does
 * the target or a group on the path contain the blamed lookbehind `x`?
 * Otherwise the groups form a width cycle and `x` maps to order 4. */
static bool lj_reentry_holds(const struct LbJudge *j, int target, const Ast *x)
{
    const int xi = lj_id(j, x);
    if (lj_contains(j, target, xi)) return true;
    for (int k = 0; k < j->nfr; k++)
        if (lj_contains(j, j->fr[k].path, xi)) return true;
    return false;
}

/* ORDER 2's predicate, LATENT: does a backreference on `x`'s width path sit
 * in a pattern that uses `(?|`? Every `(?|` is refused by module
 * `branch-reset` today, so this row has no producer and answers false; its
 * cells and its predicate wait for that module (vlookbehind.md §6.2.2 row 2,
 * pattern_language.md §8.1). Named and in the table so that module's day is
 * one predicate, not a selector edit. */
static bool lj_breset(struct LbJudge *j, Ast *x, JStop stop, int target)
{
    (void)j; (void)x; (void)stop; (void)target;
    return false;
}

/* ORDER 1's row: `lj_dupname` in the table's predicate shape. */
static bool lj_row_dupname(struct LbJudge *j, Ast *x, JStop stop, int target)
{
    (void)stop; (void)target;
    return lj_dupname(j, x);
}

/* ORDER 3's row: a re-entry stop whose target or path holds `x`. */
static bool lj_row_reentry(struct LbJudge *j, Ast *x, JStop stop, int target)
{
    return stop == JS_REENTRY && lj_reentry_holds(j, target, x);
}

/* THE RULE TABLE, rows 1-3 in §6.2.2's order, walked first-match by
 * `lb_sentence`; rows 4-8 are the width table (`la_widths`), asked when no
 * row here holds. A new verdict is a new row. */
typedef bool (*LbRowPred)(struct LbJudge *j, Ast *x, JStop stop, int target);
static const struct {
    const char *name;
    LbRowPred   holds;
    LbVerdict   why;
} lb_rows[] = {
    { "duplicate name", lj_row_dupname, LBW_DUPNAME },
    { "branch reset",   lj_breset,      LBW_BRESET  },
    { "re-entry",       lj_row_reentry, LBW_REENTRY },
};

/* The sentence for refusing lookbehind `x` after a stop of kind `stop`
 * (JS_NONE: its walk ended and the width table refused): the first row of
 * `lb_rows` that holds, else the width table's verdict (orders 4-8, with the
 * table). A stop no row covers is an INTERNAL ERROR, never a silent pass.
 * Writes the sentence into `buf`. */
static void lb_sentence(struct LbJudge *j, Ast *x, JStop stop, int target,
                        char *buf, size_t n)
{
    long long bad = 0;
    for (size_t r = 0; r < sizeof lb_rows / sizeof *lb_rows; r++)
        if (lb_rows[r].holds(j, x, stop, target)) {
            la_width_refusal(buf, n, lb_rows[r].why, bad);
            return;
        }
    LookWidth *w = pcrec_arena_alloc(&j->cx->arena,
                                     (size_t)x->u.look.nbranch * sizeof *w);
    const LbVerdict why = la_widths(j->cx, j->tab, x->l, x->u.look.nbranch, w, &bad);
    if (why == LBW_OK)
        pcrec_ctx_fail(j->cx, x->u.look.at, "internal error: a lookbehind's "
                        "walk stopped with no rule to report");
    la_width_refusal(buf, n, why, bad);
}

/* A refusal: lookbehind `x`, at its own offset, with `buf`'s sentence. */
typedef struct { Ast *x; char *msg; } LbRefusal;

/* Stops the walk on lookbehind `x`: the refusal record. */
static LbRefusal lj_stop(struct LbJudge *j, Ast *x, JStop stop, int target)
{
    char *buf = pcrec_arena_alloc(&j->cx->arena, LA_MSG_MAX);
    lb_sentence(j, x, stop, target, buf, LA_MSG_MAX);
    LbRefusal r = { x, buf };
    return r;
}

/* The item's own checks in its branch frame `f` (the SEQ on top of the
 * stack): its `hs` unbounded, then the running `hi` past the ceiling while
 * the sum is finite. Returns true on a
 * stop. NOT A PURE PREDICATE: it also TAKES the item into `f` (adds its
 * `hi` to the running sum, or clears `finite` on an unbounded `hi`), so each
 * item is passed exactly once; its three callers (`lj_pop`, `lj_edge`'s
 * CLEAN arm, the leaf arm of `lj_walk`) each own one item. */
static bool lj_check(struct LbJudge *j, JFrame *f, const Ast *item)
{
    if (pcrec_lbw_hs(item, j->tab) >= PCREC_W_UNBOUNDED) return true;
    if (!f->finite) return false;
    const long long hi = pcrec_lbw_hi(item, j->tab);
    if (hi >= PCREC_W_UNBOUNDED) { f->finite = false; return false; }
    f->sum = pcrec_wclamp_add(f->sum, hi);
    return f->sum > LA_LOOKBEHIND_BRANCH_MAX;
}

/* Pops the top frame: its node leaves the path and/or becomes CLEAN, and its
 * item (if any) takes its checks in the SEQ below. Returns true on a stop. */
static bool lj_pop(struct LbJudge *j)
{
    JFrame f = j->fr[--j->nfr];
    if (f.mark >= 0) j->clean[f.mark] = 1;
    if (f.path >= 0) j->onpath[f.path] = 0;
    if (!f.item) return false;
    return lj_check(j, &j->fr[j->nfr - 1], f.item);
}

/* A reference or call `item` to group `g`, met in the SEQ on top (blamed
 * `blame`). Returns JS_REENTRY (with `*target`)
 * on the enclosure or path stop, JS_FAULT on its own checks' stop, JS_NONE
 * otherwise (the group skipped as CLEAN, or entered). */
static JStop lj_edge(struct LbJudge *j, const Ast *item, int g, Ast *blame,
                     int *target)
{
    const Ast *root = pcrec_group_root(j->tab, g);
    const int rid = lj_id(j, root);
    if (!root || rid < 0)
        pcrec_ctx_fail(j->cx, blame->u.look.at, "internal error: a lookbehind "
                        "reaches group %d, which has no region in the final tree", g);
    if (lj_contains(j, rid, lj_id(j, item)) || j->onpath[rid]) {
        *target = rid;
        return JS_REENTRY;
    }
    if (j->clean[rid])
        return lj_check(j, &j->fr[j->nfr - 1], item) ? JS_FAULT : JS_NONE;
    j->onpath[rid] = 1;
    JFrame *f = lj_push_alt(j, g == 0 ? root : root->l, blame);
    f->mark = rid;
    f->path = rid;
    f->item = item;
    return JS_NONE;
}

/* WALKS lookbehind `l` (and every lookbehind it meets) and judges each:
 * fills `u.look.widths` and raises LB on a pass. Returns the refusal (`x`
 * NULL on a pass). The block above is the contract. */
static LbRefusal lj_walk(struct LbJudge *j, Ast *l)
{
    const LbRefusal pass = { NULL, NULL };
    const int base = j->nfr;
    lj_push_look(j, l);
    while (j->nfr > base) {
        JFrame *f = &j->fr[j->nfr - 1];
        switch (f->k) {
        case JF_LOOK:
            if (f->i < f->n) {
                const Ast *br = f->v[f->i++];
                Ast *blame = f->blame;
                JFrame *s = lj_push(j, JF_SEQ, blame);
                s->n = pcrec_spine_flatten(j->cx, br, A_CAT, (Ast ***)&s->v);
                continue;
            } else {
                /* Its branches walked with no stop: the width table judges
                 * it (orders 4-8). */
                Ast *x = f->blame;
                const int nbr = x->u.look.nbranch;
                LookWidth *w = pcrec_arena_alloc(&j->cx->arena, (size_t)nbr * sizeof *w);
                long long bad = 0;
                if (la_widths(j->cx, j->tab, x->l, nbr, w, &bad) != LBW_OK)
                    return lj_stop(j, x, JS_NONE, -1);
                x->u.look.widths = w;
                lj_count(j, x);
                j->nfr--;
                continue;
            }
        case JF_ALT:
            if (f->i < f->n) {
                const Ast *br = f->v[f->i++];
                Ast *blame = f->blame;
                JFrame *s = lj_push(j, JF_SEQ, blame);
                s->n = pcrec_spine_flatten(j->cx, br, A_CAT, (Ast ***)&s->v);
                continue;
            }
            if (lj_pop(j)) return lj_stop(j, j->fr[j->nfr - 1].blame, JS_FAULT, -1);
            continue;
        case JF_SEARCH: {
            if (!f->n) { j->nfr--; continue; }
            const Ast *a = f->v[--f->n];
            if (a->k == A_LOOK && a->u.look.behind) {
                if (pcrec_lookaround_width_pending(a)) lj_push_look(j, (Ast *)a);
                continue;
            }
            if (f->skipdef && a->k == A_REP && a->u.rep.defonly) continue;
            if (f->skipdef && a->k == A_LOOK) {   /* a lookahead: all of it */
                JFrame *s = lj_push(j, JF_SEARCH, f->blame);
                lj_vpush(j->cx, &s->v, &s->n, &s->cap, a->l);
                continue;
            }
            lj_count(j, a);
            lj_push_kids(j->cx, &f->v, &f->n, &f->cap, a);
            continue;
        }
        case JF_SEQ:
            break;
        }
        /* JF_SEQ: the next item, or the branch is done. */
        if (f->i >= f->n) {
            if (lj_pop(j)) return lj_stop(j, j->fr[j->nfr - 1].blame, JS_FAULT, -1);
            continue;
        }
        const Ast *it = f->v[f->i++];
        Ast *blame = f->blame;
        switch (it->k) {
        case A_CAT: case A_ALT: case A_ATOMIC:
            lj_push_alt(j, it->k == A_ATOMIC ? it->l : it, blame)->item = it;
            continue;
        case A_CAP: {
            const int id = lj_id(j, it);
            if (id >= 0 && j->clean[id]) break;
            JFrame *g = lj_push_alt(j, it->l, blame);
            g->item = it;
            g->mark = id;
            continue;
        }
        case A_REP:
            if (it->u.rep.rmax != 0) {
                lj_push_alt(j, it->l, blame)->item = it;
                continue;
            }
            /* Width 0 (the header): the item takes its checks now (it
             * adds 0), then a plain `{0}` body is searched for lookbehinds
             * as a lookahead is. A DEFINITION-ONLY body is not. */
            if (lj_check(j, &j->fr[j->nfr - 1], it)) return lj_stop(j, blame, JS_FAULT, -1);
            if (!it->u.rep.defonly) {
                JFrame *s = lj_push(j, JF_SEARCH, blame);
                s->skipdef = true;
                lj_vpush(j->cx, &s->v, &s->n, &s->cap, it->l);
            }
            continue;
        case A_LOOK:
            if (!it->u.look.behind) {
                JFrame *s = lj_push(j, JF_SEARCH, blame);
                lj_vpush(j->cx, &s->v, &s->n, &s->cap, it->l);
            } else if (pcrec_lookaround_width_pending(it)) {
                lj_push_look(j, (Ast *)it);
            }
            continue;
        case A_BREF: {
            if (it->u.bref.nrefs > 1) return lj_stop(j, blame, JS_FAULT, -1);
            int target = -1;
            const JStop st = lj_edge(j, it, it->u.bref.refs[0], blame, &target);
            if (st != JS_NONE) return lj_stop(j, blame, st, target);
            continue;
        }
        case A_CALL: {
            int target = -1;
            const JStop st = lj_edge(j, it, it->u.call.target, blame, &target);
            if (st != JS_NONE) return lj_stop(j, blame, st, target);
            continue;
        }
        case A_CTX:
            lj_count(j, it);
            break;
        case A_CLASS: case A_EMPTY: case A_EOL: case A_GSTART:
        case A_KRESET: case A_VAR: case A_CALLOUT:
            break;
        case A_WCLASS:      /* one character; its width is the item's check below */
            break;
        /* [CHECKERS] U7b the text is the left operand's; a filter is searched
         * for lookbehinds of its own, as a lookahead's body is. */
        case A_BOOL: {
            lj_push_alt(j, it->l, blame)->item = it;
            JFrame *s = lj_push(j, JF_SEARCH, blame);
            PCREC_FILTER_EACH(e, it) lj_vpush(j->cx, &s->v, &s->n, &s->cap, e->body);
            continue;
        }
        }
        /* A leaf or a CLEAN group: the item's checks. */
        if (lj_check(j, &j->fr[j->nfr - 1], it)) return lj_stop(j, blame, JS_FAULT, -1);
    }
    return pass;
}

/* A judge with no table, no numbering and no mark: the parse hook's (a
 * subtree settled at parse holds no reference and no call, so there is no
 * edge, no path and nothing to mark). */
static struct LbJudge *lj_parse_judge(Ctx *cx)
{
    struct LbJudge *j = pcrec_arena_alloc(&cx->arena, sizeof *j);
    memset(j, 0, sizeof *j);
    j->cx = cx;
    return j;
}

/* One pending lookbehind and its place in the visit, the sort's tie-break. */
typedef struct { const Ast *a; int seq; } LjPendItem;

/* The pending lookbehinds of a subtree, in VISIT order. */
typedef struct { Ctx *cx; LjPendItem *v; int n, cap; } LjPend;

/* pcrec_ast_visit callback: appends a pending lookbehind (growing the arena
 * array by doubling). */
static void lj_pend(void *ud, const Ast *a)
{
    LjPend *p = ud;
    if (!pcrec_lookaround_width_pending(a)) return;
    if (p->n == p->cap) {
        int nc = p->cap ? 2 * p->cap : 16;
        LjPendItem *nv = pcrec_arena_alloc(&p->cx->arena, (size_t)nc * sizeof *nv);
        if (p->n) memcpy(nv, p->v, (size_t)p->n * sizeof *nv);
        p->v = nv;
        p->cap = nc;
    }
    p->v[p->n].a = a;
    p->v[p->n].seq = p->n;
    p->n++;
}

/* qsort order: ascending `u.look.at`, visit order between equal offsets (so
 * the sort is the stable one the insertion it replaced was). */
static int lj_pend_cmp(const void *x, const void *y)
{
    const LjPendItem *a = x, *b = y;
    if (a->a->u.look.at != b->a->u.look.at)
        return a->a->u.look.at < b->a->u.look.at ? -1 : 1;
    return (a->seq > b->seq) - (a->seq < b->seq);
}

/* THE PENDING DRIVER, ONE FOR BOTH TIMINGS (r146 COMPLEXITY-6 + STRUCTURE-6):
 * judges every lookbehind still pending in `sub`'s subtree (`sub` included)
 * in ASCENDING `u.look.at`, libpcre2's written order, skipping one an
 * earlier walk of the list already judged (met on the way), and returns the
 * first refusal (`x` NULL on a pass). `final` false is the parse hook's ask
 * (of an outermost lookbehind: no table, no numbering; `sub` itself has the
 * lowest offset, so it is walked first; a nested one its walk does not reach
 * stays pending); true is `pcrec_postresolve`'s (the
 * group table, the final tree numbered once, the CLEAN mark shared by the
 * pass).
 * TWO PASSES (K168): the outermost lookbehinds, whose walks count toward
 * `Ctx.lb_max`; then, at postresolve only, the nested ones no walk reached
 * (each in a DEFINE body inside a lookbehind), judged but not counted. They
 * go last because libpcre2 does not check them (U26), so a fault it does
 * report comes first.
 * ALLOCATES NOTHING when nothing is pending, which is what keeps a pattern
 * that records nothing byte-identical. COST: the nodes are collected in visit
 * order and sorted once, O(L log L) in L pending lookbehinds; the visit
 * reaches a flat spine's elements RIGHT TO LEFT, so an insertion into
 * ascending order shifted the whole prefix each time (quadratic: r146
 * measured 65% of a 32,000-lookbehind compile there). */
static LbRefusal lj_judge_pending(Ctx *cx, Ast *sub, bool final)
{
    LbRefusal r = { NULL, NULL };
    LjPend p = { cx, NULL, 0, 0 };
    pcrec_ast_visit(sub, lj_pend, &p);
    if (!p.n) return r;
    qsort(p.v, (size_t)p.n, sizeof *p.v, lj_pend_cmp);
    struct LbJudge *j = lj_parse_judge(cx);
    if (final) {
        j->tab = pcrec_group_table(cx);
        lj_number(j, sub);
    }
    for (int pass = 0; pass <= (int)final; pass++) {
        j->uncounted = pass == 1;
        for (int i = 0; i < p.n; i++) {
            const Ast *a = p.v[i].a;
            if (!pcrec_lookaround_width_pending(a)) continue;
            if (pass == 0 && a->u.look.nested) continue;
            r = lj_walk(j, (Ast *)a);
            if (r.x) return r;
        }
    }
    return r;
}

/* Judges every deferred lookbehind of the final tree at `pcrec_postresolve`
 * with the group table, or refuses at the offset of the innermost
 * lookbehind being walked. */
void pcrec_lookaround_judge_pending(Ctx *cx, Ast *root)
{
    const LbRefusal r = lj_judge_pending(cx, root, true);
    if (r.x) pcrec_ctx_fail(cx, r.x->u.look.at, "%s", r.msg);
}

/* Does `root`'s tree hold a deferred lookbehind (one `pcrec_postresolve`
 * would judge)? pcrec_ast_visit callback setting a flag. */
static void lj_any(void *ud, const Ast *a)
{
    if (pcrec_lookaround_width_pending(a)) *(bool *)ud = true;
}

/* The describe route's early-stop ask (compile_driver's DESCRIBE STOP):
 * does the tree hold a lookbehind still waiting for `pcrec_postresolve`?
 * O(N). */
bool pcrec_lookaround_any_pending(const Ast *root)
{
    bool any = false;
    pcrec_ast_visit(root, lj_any, &any);
    return any;
}

/* ONE group port for all six lookaround registry rows (three lookaheads,
 * three `(?<`-tailed lookbehinds) and, since wave F, the twelve `(*` alpha
 * spellings that resolve to them through `family`. `la_kind(rw)` decides
 * which of `Ast.u.look`'s three flags to set — the single place the
 * `(?<`-tail split happens, so no second port can decide it differently.
 * Saves/restores the scoped inline-option state around the body exactly as
 * a plain group does, refuses a body carrying `\K` (§2.7, permanent per
 * Frank's ruling), and records every lookbehind for its width rule: an
 * OUTERMOST one whose body holds no reference and no call is judged at its
 * close; every other waits for `pcrec_postresolve`, which judges it with the
 * group table ([VLOOKBEHIND] stage 2). */
ExtResult pcrec_laport_group(Ctx *cx, const RegRow *rw, ExtWant want,
                             size_t at, size_t from)
{
    const char *p = cx->pat;
    const size_t n = cx->patlen;

    /* The doorway's contract (ExtWant, internal.h): the cursor moves only
     * under WANT_RESULT, and this port is only ever called there — the gate
     * demotes a disabled module's ask to WANT_VERDICT, which ext.c answers
     * with the module refusal before any port runs. `want` is still READ, by
     * the REFUSE macro below, which stamps it as `answered_at`. */
    /* `r` NAMES THE DISPATCHING ROW, which is the convention internal.h's
     * refusal macros state (`UNBUILT` read it; wave D deleted that call and
     * the name is kept because `la_kind` reads the same row the registry
     * arbitrated on to get here). */
    const RegRow *r = rw;
    const LaRow *k = la_kind(r);
    if (!k) BAD_ROW(at, "a module 'lookaround' row");

    /* NO `built` CHECK HERE ANY MORE — wave D deleted it with the column it
     * fed (see this file's header). All six rows are built, so every one of
     * them reaches the body parse below. */

    /* A body-carrying group, so the SCOPED inline-option state is saved and
     * restored around the body exactly as `p_group_body`'s plain-`(` tail and
     * mod_atomic_groups.c's port do — measured behaviour, not a choice:
     * `(?i)` set inside a group is restored at the immediately-enclosing `)`.
     * It is NOT a capturing group (PCRE2 gives a lookaround no number), so
     * `cx->ncap` is untouched. */
    ParseMods saved_mods = *cx->mods;
    size_t    saved_pos  = cx->pos;
    cx->pos = from;

    /* [VLOOKBEHIND] stage 2: the parser is inside one more lookbehind body
     * (`Ctx.lb_open`), so a lookbehind closing in it is NOT outermost and
     * waits for its outermost's walk (§6.2.2 step 5). */
    if (k->behind) cx->lb_open++;
    AltInfo info;
    Ast *body = pcrec_parse_body(cx, &info);
    if (k->behind) cx->lb_open--;

    if (cx->pos >= n || p[cx->pos] != ')') {
        *cx->mods = saved_mods;
        cx->pos = saved_pos;
        REFUSE(at, PCREC_MISSING_CLOSE_PAREN_MSG);
    }
    size_t end = cx->pos + 1;
    *cx->mods = saved_mods;
    cx->pos = saved_pos;

    /* §2.7, and the offset is the ASSERTION's rather than the `\K`'s because
     * `Ast` carries no position of any kind (PARSE-1's own note). D26 puts the
     * wording in tier 3 and the OFFSET convention in tier 2: pointing at the
     * construct pcrec is refusing is that convention. */
    if (la_has_kreset(body))
        REFUSE(at, "\\K is not allowed inside a lookaround");

    /* An EMPTY body needs nothing special — `pcrec_parse_body` returns an
     * A_EMPTY and §3's shapes swallow it, which is why `(?=)` and `(?!)` ship
     * (§2.6, measured in both oracles: `a(?=)b` is (0,2), `a(?!)b` is NOMATCH,
     * `(?:(?!))|a` is (0,1)). The cells are in the corpus because "legal" is
     * the surprising answer, not because the code has an arm for them. */

    /* THE WIDTH TABLE (§2.5/§3.1(c)), and it is the LOOKBEHIND's alone. A
     * LOOKAHEAD has no width rule — any body is legal, measured in both
     * oracles — so NULL/0 is the ANSWER there and not a placeholder; the two
     * values are one fact. A lookbehind's table is settled by the JUDGING
     * WALK, never by the lowering row: the row action receives the pending
     * table and no refusal channel crosses into ctxnode.c ([CHECKERS] U1,
     * checkers.md §2.1); the walk's refusal is raised by this port (`REFUSE`,
     * an `ExtResult`) or by `pcrec_postresolve`. A body the `ctx-node` row
     * admits is one character per branch, so it never refuses.
     *
     * REFUSED AT THE ASSERTION's OWN OFFSET, and `at` rather than the
     * offending branch's start for the reason §2.7's `\K` refusal gives:
     * `Ast` carries no position of any kind (PARSE-1's note), so the position
     * this port can honestly name is the construct it is refusing. D26 puts
     * the OFFSET convention in tier 2 and the WORDING in tier 3.
     *
     * EVERY WIDTH REFUSAL BUT ONE IS ONE PCRE2 MAKES TOO (unbounded, the
     * 65535 ceiling, the 255 cap once a branch varies, and stage 2's
     * duplicate-name and re-entry verdicts); the one, a length that depends
     * on a variable or a consuming callout (directly or through a
     * backreference or a call), is pcrec's capability (shape 5,
     * `la_widths`' order 8). A backreference inside is ACCEPTED since
     * [VLOOKBEHIND] stage 2. All are worded by what is refused, never as
     * "requires module 'lookaround'":
     * the module is enabled, and saying "enable the module" to a caller who
     * already has would be an actionable-sounding lie (D33's distinction). */
    /* [VLOOKBEHIND] stage 2 THE TWO TIMINGS (§6.2.2 step 5, §6.2.4).
     * Every lookbehind is RECORDED here (`widths` NULL = pending, `nbranch`
     * and `at` set) and JUDGED later by the judging walk:
     *   - an OUTERMOST lookbehind (inside no other lookbehind's body,
     *     lookaheads included) whose subtree holds no reference and no call
     *     is judged NOW, at its close, with no table: its walk judges the
     *     lookbehinds nested in it in written order, so a nested refusal is
     *     HELD until here and `(?<=b+(?<=c+))x` reports @0, libpcre2's
     *     offset, not @6;
     *   - every other waits for `pcrec_postresolve`, which judges it with the
     *     group table once the graph exists: a body with a reference or a
     *     call cannot be measured HERE (a call's callee is not bound and a
     *     forward one not even parsed; a reference's width is its group's
     *     row), and a nested one is judged in its outermost's walk.
     * THE DEFERRAL PREDICATE IS THIS MODULE's OWN, `pcrec_has_call ||
     * pcrec_has_bref`, NOT a widened `pcrec_has_call` (possessify reads that
     * one). It asks a SUBTREE, so it cannot read the sealed root bit
     * instead. It OVER-DEFERS, KNOWINGLY AND HARMLESSLY: a reference or call
     * inside a NESTED lookahead (`(?<=a(?=\1))`) contributes 0, so the hook
     * could have answered; the deferred ask returns the identical table, and
     * a narrower predicate would be a third place this module decides what
     * contributes width.
     *
     * The lowering row runs on the PENDING table (`widths` NULL): the
     * `ctx-node` row's reach is one character whatever the table (it raises
     * that 1 itself), and the `lookaround` row raises nothing, so the judging
     * walk's raise through the row's column (`lj_walk`) is every other
     * lookbehind's one contribution to LB ([CHECKERS] U1, checkers.md
     * §2.1: one column, two timings). */
    const int nbranch = k->behind ? info.nbr : 0;

    /* `not_repeatable` stays the arena's false (K124): a lookaround is a
     * repeatable item whatever its body — `(?=(?i))*` COMPILES in libpcre2
     * 10.46, as `((?i))*` and `(?>(?i))*` do — so the body's flag is not
     * copied up. */

    /* [CHECKERS] U1 THE LOWERING ROW BUILDS THE NODE (src/parse/ctxnode.c,
     * checkers.md §2.1): the first admitting row's action, an A_CTX
     * (`ctx-node`: a body whose LANGUAGE is a set of single byte-expressible
     * characters, which both engines implement directly) or the A_LOOK
     * carrying its row, stamped with the row this port was dispatched on
     * (`rw`, SR-8/D67: STAMP EVERY NODE THE PORT BUILDS; it builds one);
     * the ctx-node row also raises its width-independent reach. The `\K`
     * refusal above runs first for every row. */
    const PcrecLookIn in = { body, k->behind, k->neg, k->atomic, at, rw,
                             nbranch };
    Ast *a = pcrec_look_lower(cx, &in);

    /* The parse-time timing of the judging walk, on the node the row built
     * (an A_CTX is one character per branch and is never judged). */
    if (a->k == A_LOOK && k->behind && cx->lb_open == 0
        && !pcrec_has_call(body) && !pcrec_has_bref(body)) {
        const LbRefusal rf = lj_judge_pending(cx, a, false);
        if (rf.x) REFUSE(rf.x->u.look.at, "%s", rf.msg);
    }

    ExtResult res = { .what = EXT_NODE, .at = at, .msg = "",
                      .answered_at = want };
    res.node = a;
    res.end = end;
    return res;
}

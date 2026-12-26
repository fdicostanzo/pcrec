/* [OPT-ANCHOR-VM] THE START ANCHOR: at which positions can a match BEGIN?
 *
 * One AST-level walk, whose first reading is taken by BOTH emitters, answering the question the
 * DFA emitter has answered from its own machine since [M6.2] wave D:
 *
 *   PCREC_SANCH_BOT      every match begins at absolute offset 0   (`^`, `\A`)
 *   PCREC_SANCH_GSTART   every match begins at the caller's startpos  (`\G`)
 *   PCREC_SANCH_NONE     nothing is known; a match may begin anywhere
 *
 * Its second reading (`pcrec_start_anchor_all`) drops the position and keeps
 * "some start anchor on every path": the split's admission asks it, after
 * the DFA was chosen. It reads a spliced call's body (ruling R-3, lane caretrm).
 *
 * WHY IT IS AN AST WALK AND NOT A SECOND READ OF THE DFA.
 * `pcrec_dfa_interior_dead(d)` (src/ir/dfa.c) and emit_dfa.c's `dfa_gstart_dead(d)` derive
 * exactly this fact from the subset construction's interior start states, and
 * that derivation is unavailable to the engine that needs it most: a VM-routed
 * pattern has no DFA to ask (`(?R)`, a backreference and an atomic group each
 * route to the VM and each declines the hybrid prefilter outright). So the
 * fact moves one layer UP, to the tree both engines are built from, and the
 * DFA's pair becomes a CONFIRMATION of this answer rather than a second source
 * of truth — `emit_attempt` asserts the implication below rather than deriving
 * the bound twice. That is implement-then-replace, not a parallel mechanism
 * (memory `pcrec-general-mechanisms-not-special-cases`).
 *
 * THE IMPLICATION IS ONE-DIRECTIONAL, AND SAYING SO IS THE WHOLE OF THE
 * AGREEMENT RULE. `PCREC_SANCH_BOT` MUST imply the DFA's `anchored`: if every
 * match begins at 0, no interior start state can be live. The converse is
 * FALSE and must not be asserted — the subset construction also prunes
 * branches this walk cannot see (an unsatisfiable alternative, a class the
 * lowering emptied), so a machine can be anchored where the tree is not. The
 * DFA keeps its own, tighter answer for its own loop; the assertion catches
 * only the direction that would be a miscompile.
 *
 * THE SAFE DIRECTION IS `PCREC_SANCH_NONE`. Every arm below that cannot decide
 * answers "nothing is known", which costs an unbounded attempt loop and never
 * a lost match. `A_BREF` takes it deliberately, and `A_CALL` in the first reading: a call's
 * body is reachable through `u.call.body`, but following it is `callgraph.c`'s
 * cycle problem and the prize is one emitted bound — D77 says wait for a
 * measured need.
 *
 * THE SWITCH IS EXHAUSTIVE WITH NO DEFAULT ARM, `src/opt/mrl.c:38-46`'s rule:
 * a node kind added after this file is written must be a COMPILE ERROR here
 * under `-Wswitch` (`make strict`), because an anchor analysis that silently
 * inherits a default arm's answer is a lost match with no diagnostic.
 *
 * A `(?m)^` holds after every newline, so it constrains nothing about the
 * subject's start and this walk must answer NONE for it. Since [DD-11.5] it
 * is an A_CTX row (the parser's choice of node), and so since [DD-11.5] P2e is
 * a plain `^`: they are two ROWS, and the A_CTX arm below answers SA_BOT only
 * for the row whose CLASS is the start pin — so no arm here can mistake one
 * for the other, which was D62 control 3's hazard.
 *
 * WHERE THE FIRST READING IS CALLED: by the pattern-facts record (`src/facts/facts.c`), on
 * the `start_anchor` fact's first ask, over the LOWERED tree the E2 seal
 * recorded after `pcrec_lower_enc`. Diagnosis and measurement:
 * `docs/dev/optloop/cycle1_analysis.md` M2, `cycle1_profile.md` M2. */

#include "core/internal.h"
#include "facts/facts_derive.h"

/* The facts this walk can learn, as a set. `^` and `\G` constrain different
 * positions and a pattern can carry both (`\A\G`), neither being a refinement
 * of the other. SA_ANY, "some start anchor", is set beside either, so it
 * alone survives an alternation whose branches hold different ones. */
#define SA_BOT    0x1u
#define SA_GSTART 0x2u
#define SA_ANY    0x4u

/* Which of the SA_* facts does EVERY match of `a` satisfy at its own start?
 *
 * Read the returned bits as a conjunction: a set bit is a fact that holds on
 * every path, an unset bit is "not known", never "known false". The empty set
 * is therefore always a legal answer and is what every undecidable arm gives.
 *
 * Both spines are walked ITERATIVELY for `src/opt/mrl.c`'s reason — a
 * left-leaning concatenation or alternation is as long as the pattern, not as
 * deep as its nesting — and the recursion that remains descends one paren
 * level per frame. `calls`: read a call's body. Only a SPLICED call is read,
 * which no cycle holds (src/opt/callgraph.c), so the walk ends. */
static unsigned sa_walk(const Ast *a, bool calls)
{
    unsigned acc = 0;

    for (;;) {
        switch (a->k) {
        case A_CAT:
            /* THE LEADING FACTOR DECIDES, and a factor that ALWAYS consumes
             * nothing hands the question to its right sibling. `pcrec_cwmax(l)
             * == 0` is the exact test for "always zero-width" — not
             * `pcrec_minw(l) == 0`, which is "zero-width on SOME path" and
             * would let `(?:x|)^y` claim `^`'s anchor on the path that
             * consumed the `x`. The asymmetry is the whole correctness
             * argument for this arm.
             *
             * So the walk continues at the LEFTMOST factor that can consume
             * (the rightmost factor when none can), and every factor to its
             * left is zero-width and contributes its own facts. Found in one
             * pass over the spine, asking `pcrec_cwmax` of each factor once:
             * asking it of each left PREFIX was quadratic in the pattern's
             * length (K130); a prefix is zero-width exactly when each of its
             * factors is, since no factor's width is negative. */
            {
                const Ast *next = NULL, *last = NULL;
                PCREC_SPINE_EACH(f, a, A_CAT) {
                    if (!last) last = f;
                    if (pcrec_cwmax(f) != 0) next = f;
                }
                if (!next) next = last;
                bool left = false;
                PCREC_SPINE_EACH(f, a, A_CAT) {
                    if (left) acc |= sa_walk(f, calls);
                    else left = f == next;
                }
                a = next;
                continue;
            }
        case A_CAP:
        case A_BOOL: case A_ATOMIC:
        /* [CLS-TREE] S3: TRANSPARENT to its byte child, which is exactly
         * what sat in this slot before the kind existed, so the walk
         * continues as it did then. */
        case A_WCLASS:
            /* Transparent: a group's matches are its body's matches, so they
             * begin where its body's begin. The atomic cut removes MATCHES and
             * never moves a start. */
            a = a->l;
            continue;
        case A_ALT: {
            /* INTERSECTION, because the claim is "every match", and a match of
             * the alternation is a match of one branch. A fact must hold on
             * both to hold on the alternation. */
            unsigned m = ~0u;
            PCREC_SPINE_EACH(b, a, A_ALT) m &= sa_walk(b, calls);
            return acc | m;
        }
        case A_REP:
            /* `rmin == 0` admits the empty iteration, which asserts nothing
             * about where the match begins, so the body's facts do not carry.
             * At `rmin >= 1` the first iteration begins where the repeat
             * begins and its facts do. */
            if (a->u.rep.rmin >= 1) { a = a->l; continue; }
            return acc;
        case A_CTX:
            /* [DD-11.5] P2e `^`/`\A` is the start PIN, a context row; every
             * other row (the end pin `\z`, `\b`, a lookaround, a `(?m)`
             * anchor) constrains where the match ends or what surrounds a
             * position, not where it began. */
            switch (pcrec_ctx_class(a)) {
            case CTX_PIN_START:
                return acc | SA_BOT | SA_ANY;
            case CTX_PIN_END:
            case CTX_CONTEXT:
                return acc;
            }
            return acc;   /* unreachable: -Wswitch makes a new class a build error */
        case A_GSTART:
            return acc | SA_GSTART | SA_ANY;
        /* Consumes a byte, so it says nothing about the position it begins at. */
        case A_CLASS:
        /* Zero-width and position-blind at the START: each constrains where the
         * match ENDS or what surrounds a position, not where it began.
         * `A_LOOK`'s body is not descended into — a lookBEHIND does bound the
         * start from BELOW, which is a different fact than any of this
         * walk's and has no consumer. */
        case A_EMPTY:
        case A_EOL:
        case A_KRESET:
        case A_LOOK:
        /* A deliberate decline — see the header. */
        case A_BREF:
        case A_VAR:
        case A_CALLOUT:
            return acc;
        case A_CALL:
            if (!calls || a->u.call.link != CALL_SPLICE || !a->u.call.body) return acc;
            a = a->u.call.body;
            continue;
        }
    }
}

/* The artifact-level answer: `PCREC_SANCH_BOT` / `_GSTART` / `_NONE`.
 *
 * `BOT` OUTRANKS `GSTART` where both hold (`\A\G`), because it is the stronger
 * claim — start 0 is one position, start `search_from` is one position the
 * caller chooses — and because the emitted bound is the same either way. The
 * STAMP is what distinguishes them, so a consumer can still tell which. */
int pcrec_start_anchor(const Ast *root)
{
    unsigned s = sa_walk(root, false);
    if (s & SA_BOT)    return PCREC_SANCH_BOT;
    if (s & SA_GSTART) return PCREC_SANCH_GSTART;
    return PCREC_SANCH_NONE;
}

/* `pcrec_start_anchor_all` (startanch.h). */
bool pcrec_start_anchor_all(const Ast *root)
{
    return (sa_walk(root, true) & SA_ANY) != 0;
}

/* The three values' one spelling, shared by `<PREFIX>_VM_START` and by
 * `--list-axes`' own rows, so a stamp and a registry row cannot drift. */
const char *pcrec_start_anchor_name(int sanch)
{
    switch (sanch) {
    case PCREC_SANCH_BOT:    return "anchored";
    case PCREC_SANCH_GSTART: return "gstart";
    default:                 return "unanchored";
    }
}

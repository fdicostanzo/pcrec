/* src/facts/facts.h — THE PATTERN-FACTS RECORD's CONSUMER header
 * ([PATFACTS], D120/D126; docs/design/patfacts/design.md §2, §4.2.1).
 *
 * A consumer of a pattern fact reads it through this header and nothing
 * else: value types, accessors and renderers — never a derivation. The
 * derivations are declared in `facts_derive.h`, which only this directory and
 * the OWNER files `facts.def` names may include; `tests/codegen/
 * run_facts_checks.sh` enforces that from the include graph and the link
 * symbols (design §4.2.3).
 *
 * THE RECORD IS LAZY AND MEMOIZED (design §2, ruled Q2). A fact is derived on
 * its first ask, cached for the rest of the compile ATTEMPT, and reset with
 * the attempt's `Job` (one `calloc` per attempt, so the retry ladder resets it
 * for free). Every accessor does four things, in order: the EPOCH GUARD (a
 * fact asked before its seal is an internal-error refusal), the MEMO, the
 * DENY (a fact-level `-fno-` stores the fact's empty value without deriving —
 * "nothing to find" for EVERY consumer, design §7.1, ruled Q3), and the
 * DERIVATION, called once.
 *
 * ASK ORDER CANNOT CHANGE AN ANSWER: each derivation is a pure function of
 * the tree sealed at its epoch and `cx->opt`. That is what lets a DFA-only
 * artifact skip the VM's facts, and it is what `--emit-facts`' force loop
 * (after the artifact is complete, design §11.4) relies on.
 *
 * Self-contained on purpose: `core/internal.h` includes it mid-file for
 * `Job.pf`, and it needs nothing of that header but the `Ctx` name. */
#ifndef PCREC_FACTS_H
#define PCREC_FACTS_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "core/limits.h"

typedef struct Ctx Ctx;
struct Ast;

/* ---- the facts' value types -------------------------------------------- */

/* AN OFFSET BOUND WITH ITS STATE: none (nothing is stated), bounded (the
 * signed value `v`) or unbounded (no static bound; `v` keeps the analysis'
 * saturated `PCREC_W_UNBOUNDED`-or-above number, so a reader that prints it
 * prints today's bytes). Named for the offset-bound family
 * (docs/design/span_arms.md §14.3 D-7, CONFORM-12); its one member today is
 * the landmark's K (`req_landmark_maxoff`, the handoff's K). A reader asks
 * the state through the two predicates below, never through the value: `v`
 * of a `PF_OFF_NONE` bound means nothing. */
typedef enum { PF_OFF_NONE, PF_OFF_BOUNDED, PF_OFF_UNBOUNDED } PfBoundState;
typedef struct {
    PfBoundState st;
    long long    v;
} PfBound;

/* The bound that states nothing. */
static inline PfBound pcrec_bound_none(void)
{
    return (PfBound){ .st = PF_OFF_NONE, .v = 0 };
}
/* The stated bound of an analysis offset `off` of EITHER SIGN: unbounded at
 * or above `PCREC_W_UNBOUNDED` (the saturated reading is the safe one), else
 * bounded. A negative `off` is BOUNDED (span_arms §14.3 D-7: since L3 a run
 * that begins inside a lookbehind has K < 0), never mapped to none. The tree
 * spells "a bound that may be none or unbounded" three ways: `PfBound` here,
 * `WidthIv` (`bmin == bmax == -1` none, `bmax == PCREC_W_UNBOUNDED`
 * unbounded) and `Ast.u.call.cwmax` + `cwmax_known`, with `EndMark.width`'s
 * -1 a weaker fourth (no unbounded state) and the group table's FOLLOWED
 * column (`PcrecGroupTab.lo`/`hi`/`hs`, [VLOOKBEHIND] stage 2) a fifth: no
 * none state, `PCREC_W_UNBOUNDED` unbounded, and a FINITE value clamped at
 * `PCREC_W_UNBOUNDED - 1` so it is never read as unbounded
 * ([BOUND-ENCODINGS]). */
PfBound pcrec_bound_of(long long off);
/* Is anything stated? */
static inline bool pcrec_bound_stated(PfBound b) { return b.st != PF_OFF_NONE; }
/* Is it stated AND bounded (a value a reader may compute with)? */
static inline bool pcrec_bound_bounded(PfBound b) { return b.st == PF_OFF_BOUNDED; }
/* Is the bound stated and NEGATIVE (a run that begins before the attempt
 * start, span_arms L3)? The one spelling of that question (review r65 N). */
static inline bool pcrec_bound_negative(PfBound b) { return pcrec_bound_bounded(b) && b.v < 0; }

/* [OPT-REQPOS] tier 2b — THE NECESSARY LITERAL RUN: `whole_len` contiguous
 * positions every match of the pattern must contain, as the analysis stored
 * it (at most `PCREC_MAX_REQ_RUN_SCAN` positions), with `whole_maxoff` the
 * core walk's bound on where position 0 lies inside any match ([K82];
 * `PCREC_W_UNBOUNDED` where no static bound exists).
 *
 * [RUN-POS-SET] stage 3 (D187): position `i` is the BYTE SET `pos[i]` (32
 * bytes, bit `b` of byte `b >> 3`; arena-owned, NULL past `whole_len`): every
 * match carries one of its members there, and an exact byte is a one-member
 * set. A position may be a joint SUPERSET (`cat|dog` states `{c,d}{a,o}{t,g}`):
 * each position holds, never "the run is one of the matches' strings". A
 * reader that wants a cube rebuilds it from the set (D187 addendum 1); the
 * accessors below are the readers' one spelling of membership.
 *
 * `whole_len == 0` is the decline and is the safe direction, exactly as
 * `req_byte`'s -1 is. It is never 1 — a one-byte run is `[OPT-REQBYTE]`'s
 * own `L = 1` case and is carried by the `req_byte` fact alone.
 *
 * Since R-38 K38-2 nothing is CUT: the window `bytes`/`mask`/`at` and its
 * `maxoff` retired with `PCREC_MAX_REQ_RUN_EMIT` (docs/design/memfn/
 * span_runs_sheet.md §2.1, §4.3), and the derived `req_run` row (`len`,
 * `idx`) retired into this fact (§6 Q7, review 2026-11-11 r1 k382 F5): the
 * pre-check ships the whole run, a deny that removes it removes this fact
 * (`-fno-req-run`, `-fno-req-byte`), and pcrec's own pick over it is
 * `req_byte`'s derivation's (src/facts/req.c `pcrec_req_pick`); the kit
 * chooses what the pre-check verifies. */
typedef struct {
    const unsigned char *pos[PCREC_MAX_REQ_RUN_SCAN];
    int whole_len;   /* 0 exactly when the analysis found no run */
    /* [K82] THE RUN's position 0's MAXIMUM BYTE OFFSET FROM THE ATTEMPT
     * START (`req_whole_run`), SIGNED since span_arms L3: every successful
     * attempt at `p` holds the run at some `q` in `[p + omin, p +
     * whole_maxoff]`, `omin = pcrec_run_omin(run)` (invariant F,
     * litscan_k82h.md §1.3; a run TOP's BACK row chose begins inside a
     * lookbehind, `omin = whole_maxoff = -B`, so `q = p - B` exactly), which
     * is what lets a search begin its scan `whole_maxoff` bytes before the
     * pre-check's first hit (after it, at K < 0). Since R-38 K38-2 it is K
     * wherever a run is the landmark. */
    long long whole_maxoff;
    /* span_arms L3, L2 (§14.3 D-5) THE CONSUMED EXTENT: the positions
     * `[cons_lo, cons_hi)` of the run every match CONSUMES; the rest lie
     * inside a lookbehind, before the attempt start, or inside a lookahead,
     * past the match end. `[0, whole_len)` for every run but one a TOP row
     * (BACK, AHEAD) chose, and possibly EMPTY there (`(?<=foo)`, `(?=abc)`).
     * Read through `pcrec_run_cons` only: `req_byte`'s pick and the run pin
     * lie inside it (D-6); the kit may scan any run position (D191.2). */
    int cons_lo, cons_hi;
} ReqRun;

/* The run's consumed extent `[*lo, *hi)` (`ReqRun.cons_lo`/`cons_hi`),
 * empty where `*lo == *hi`; a pick over it is `pcrec_run_scan_index`, which
 * answers -1 for the empty one. */
static inline void pcrec_run_cons(const ReqRun *r, int *lo, int *hi)
{
    *lo = r->cons_lo;
    *hi = r->cons_hi;
}

/* The run's LEAST offset of its position 0 from the attempt start, the sound
 * UNDER-ESTIMATE pcrec states (span_arms §14.3 D-7, review r51 CONFORM-8):
 * `min(0, whole_maxoff)`, so a run that begins inside a lookbehind states
 * `-B` and every other run 0. Not the true interval (`x.?bcd` states 0 where
 * the true least offset is 1; [PRES-OMIN-TRUE]). */
static inline long long pcrec_run_omin(const ReqRun *r)
{
    return r->whole_maxoff < 0 ? r->whole_maxoff : 0;
}

/* A run position's INFORMATION, `8 - ceil(log2 |S|)` over its member set
 * `pos` (8 for an exact byte, 7 for a pair, 0 past 128 members): the run's
 * ranking unit and its floor's (src/facts/req.c). */
int pcrec_req_info(const unsigned char *pos);
/* A run position's covering CUBE `(t, k)` over its member set `pos`: `t` the
 * AND of the members, `k` the bits they all agree on (a reader's private
 * spelling, D187 addendum 1). True where the set IS the cube's members. */
bool pcrec_req_cube(const unsigned char *pos, int *t, int *k);

/* THE RUN POSITION pcrec's own pick tests over the stretch `run->pos[lo..hi)`
 * (a run index in `[lo, hi)`), -1 where the stretch is empty: the one pick
 * the `req_byte` fact (src/facts/req.c `pcrec_req_pick`, over the consumed
 * extent) and the trace build's set-leads shadow (over the whole run) ask
 * (span_arms §14.3 D-6, RM-4). */
int pcrec_run_scan_index(const uint32_t *rate, const ReqRun *run, int lo, int hi,
                         int price);

/* Is byte `b` a member of the run's position `i`? */
static inline bool pcrec_run_has(const ReqRun *r, int i, int b)
{
    return (r->pos[i][b >> 3] >> (b & 7)) & 1;
}

/* The run's position `i`'s one member, or -1 where it has more than one. */
static inline int pcrec_run_byte(const ReqRun *r, int i)
{
    int m = -1;
    for (int b = 0; b < 256; b++) {
        if (!pcrec_run_has(r, i, b)) continue;
        if (m >= 0) return -1;
        m = b;
    }
    return m;
}

/* [RUN-POS-SET] stage 2p THE PIECE DESCRIPTION's value types (its combinators
 * are src/facts/desc.h's, docs/design/alt_normal_form.md §3.4-§3.5). */
/* One width group. `pos[0..n)` are the group's LAST `n` positions, so the
 * first stored one sits at offset `w - n` inside the piece. `exact`: the
 * group's strings ARE its positions' product (never on a truncated group). */
typedef struct {
    long long w;
    int n;
    bool exact;
    const void **pos;
} PdGroup;

/* Why a subtree has no description. */
enum { PD_DESCRIBED, PD_WALL, PD_OVER };

/* `ng` groups in ascending width, or `ng < 0` (no description; `why` says
 * which). */
typedef struct {
    int ng;
    int why;
    PdGroup *g;
} PdDesc;

/* [FLIP-LOSSES] unit 4 THE LOOKBEHIND DESCRIPTIONS (src/facts/landctx.c;
 * flipcand_design.md H1 "THE LOOKBEHIND DESCRIPTIONS AND RM-7" (2)): one item
 * per POSITIVE lookbehind, in pre-order. PLACEMENT, first match: unplaced
 * under a negative lookaround (any depth); under a zero-admitting repeat;
 * and the two STAGED (b)1 omissions (review r258 F2; placing them is
 * [LC-PLACE-STAGED]): inside another lookaround's body, and under a repeat
 * of varying copy count whose body is width 0; else placed with its BRANCH
 * PATH (the enclosing alternations' whole-tree pre-order key and branch, both
 * from 1, outermost first). A placed item states its body's width groups
 * (`desc`, `dwhy` LBD_DESCRIBED) or why none. */
typedef enum {
    LB_PLACED, LB_UNDER_NEGATIVE, LB_UNDER_OPTIONAL, LB_IN_LOOKAROUND, LB_ZERO_WIDTH_REPEAT
} LbPlace;
enum { LBD_DESCRIBED, LBD_NOT_FIXED, LBD_OVER, LBD_NOT_ONE_BYTE };
typedef struct { int alt, branch; } LbPathStep;
typedef struct {
    const struct Ast *node;
    unsigned char     place;     /* LbPlace */
    unsigned char     dwhy;      /* LBD_* (a placed item) */
    int               npath;
    const LbPathStep *path;
    PdDesc            desc;
} LbItem;
typedef struct {
    int           n;
    const LbItem *it;
    long long     maxw;          /* the widest placed group, bytes */
} LbDescs;

/* [FLIP-LOSSES] unit 4 THE LANDMARK CONTEXT (src/facts/landctx.c;
 * flipcand_design.md H1 "THE FACT"): per presence entry, the byte sets every
 * match has at offsets -1..-w before the entry's hit. `set[i]` is offset
 * -(i + 1)'s; `exact` bit i marks it EXACT (D168: a union position is not),
 * which is said of the text with its assertions and `&` filters left out: in
 * `(?!b)[ab]X` and `(?:[ab]&~b)X` the marked set still holds the `b` no match
 * has there. So the mark says how the set was made, never that each byte of it
 * can occur ([CHECKERS] U7d; r298 F13: no reader but the kit's trace);
 * `cut` the positions past PCREC_LC_MAX_BACK the statement drops. */
#define PCREC_LC_MAX_BACK 8
/* THE BOUNDS' cap on an entry's enumerated alignments (H1 "THE BOUNDS"):
 * UNMEASURED (D149), allowlisted in tests/registry/limits_check.sh. */
#define PCREC_LC_MAX_ALIGN_UNMEASURED 16
typedef enum {
    LC_UNSTATED = 0,  /* no entry / not derived */
    LC_STATED,        /* w >= 1 positions */
    LC_EMPTY,         /* no position constrains -1 (a wall, a free branch, no P(e)) */
    LC_NOT_KNEG,      /* LC IS NOT STATED (i): a run beginning before the match */
    LC_NOT_CAP,       /* (ii): over the alignment cap */
    LC_NOT_GAP,       /* (iii): a gap alignment, unit (b)1 */
    LC_NEVER          /* every alignment impossible */
} LcState;
typedef struct {
    unsigned char st;            /* LcState */
    unsigned char w, exact, cut;
    unsigned char set[PCREC_LC_MAX_BACK][32];
} LcEntry;
typedef struct {
    const LcEntry *member[256];  /* per necessary member byte, NULL elsewhere */
    const LcEntry *run;          /* the run's, NULL where no run shipped */
} LandCtx;

/* [K65] THE WHOLE NECESSARY SET, as a 256-bit membership table: every byte
 * every match of the pattern must contain, of which the `req_byte` fact is the
 * one member the pick chose. Empty exactly when `req_byte` is -1.
 *
 * It is carried past the analysis because one route needs more than the pick.
 * On a VM artifact with no DFA scan in front, the pre-check is the only
 * linear NO-MATCH PROOF the call has, and a proof resting on one member makes
 * the answer on a hostile subject (NOMATCH or a step give-up) depend on which
 * member a SPEED rule chose (K65). Testing every member makes it depend on the
 * set alone, which is a fact about the pattern. */
typedef struct {
    unsigned char bits[32];
    /* The walk's THREADED RIGHTMOST member — PCRE2's LASTCODEUNIT rule, the
     * tiebreak the derived pick falls back on (and its whole answer under
     * every encoding but `byte`) — or -1 exactly when `bits` is empty. A set
     * has no order, so it is carried beside the bits rather than recovered
     * from them ([PATFACTS] step 3.0: the core/derived split). */
    int rightmost;
    /* [REQ-HANDOFF-L1] per MEMBER, the largest byte offset from the attempt
     * start at which some guaranteed occurrence of it begins, or
     * `PCREC_W_UNBOUNDED` (the walk's `RbSet.off`, published by the core
     * fact `req_set_maxoff`, not by `req_set`, whose text a stamp renders).
     * Unread for a non-member. Invariant F at one byte: every successful
     * attempt at `p` holds member `b` at some `q` in `[p, p + maxoff[b]]`. */
    long long maxoff[256];
} ReqSet;

/* [OPT-ANCHOR-VM] THE START ANCHOR — at which positions can a match BEGIN?
 * ONE predicate, read by both emitters (src/facts/startanch.c's header carries
 * the whole account, including why the DFA's own interior-dead pair
 * becomes a CONFIRMATION of this answer rather than a second source of it,
 * and why the implication runs in only one direction). `_NONE` is the safe
 * answer and every undecidable arm gives it. */
enum {
    PCREC_SANCH_NONE = 0,   /* a match may begin anywhere */
    PCREC_SANCH_GSTART,     /* every match begins at the caller's startpos */
    PCREC_SANCH_BOT         /* every match begins at absolute offset 0 */
};
/* The stamp/emitted-token spelling of the three values, so `<PREFIX>_VM_START`
 * and `--list-axes`' own row cannot drift from the enum. */
const char *pcrec_start_anchor_name(int sanch);      /* src/facts/startanch.c */

/* [OPT-REVEND] L1 THE END PIN — where can a match END? The view half of
 * `end_window` (src/facts/endwin.c's header): every match ends at the
 * subject's end (`\z`), or at it or one byte before a final newline (`$`,
 * `\Z`), with no width and no encoding conjunct. Declines `\G` anywhere and
 * a multiline `$`; a trailing zero-width factor (a lookaround included) is
 * transparent, which is sound for a seeded walk because a seed where no match
 * ends accepts nothing there (a DEAD seed is skipped, revend.md §3.7). Ordered
 * weakest first, `ew_walk`'s order. */
enum {
    PCREC_EPIN_NONE = 0,    /* not end-pinned (or `\G`, or a multiline `$`) */
    PCREC_EPIN_EOL,         /* every match ends at n, or at n-1 before a final '\n' */
    PCREC_EPIN_Z            /* every match ends at n */
};

/* [START-SET] THE START SET (fact `start_set`, E2 core; D148,
 * docs/design/startset.md §3): a SUPERSET of the bytes the first consumed byte
 * of a non-empty match can be, on the lowered tree, with every zero-width node
 * erased (src/facts/startset.c carries the argument). `nullable` is the ERASED
 * language's: where it is set no byte test is a necessary condition and
 * `bits` must not be read as one. Bit `b` of `bits` is `bits[b >> 3] >>
 * (b & 7)`, `pcrec_cls_bits`' layout. The empty value (no fact) is every
 * byte, nullable — "nothing known". */
typedef struct {
    unsigned char bits[32];
    bool          nullable;
} StartSet;

/* [OPT-K] ONE OFFSET OF THE K-SET WALK: the bytes every match carries `k`
 * bytes after its own start, as the pattern's NFA proves them
 * (src/facts/kset.c's header carries the soundness argument). */
typedef struct {
    int      k;          /* the offset, in bytes from the candidate start */
    uint8_t  set[256];   /* the bytes a match may carry there */
    int      count;      /* how many */
    int      byte;       /* the single value when count == 1 */
} PrefixK;

/* THE K-SET WALK (fact `kset_walk`, E3): offsets 0..nwalk-1, consecutive
 * from 0, each a proper subset of the alphabet. `nwalk == 0` is the empty
 * value — no offset says anything — and is what an unsealed route reads. */
typedef struct {
    int      nwalk;
    PrefixK  k[PCREC_PREFIX_K_MAX];
} KsetWalk;

/* [OPT-LITSCAN] S1 THE RUN PIN (fact `run_pin`, E3 derived): an EXACT
 * stretch of the necessary run (`req_whole_run`'s `whole[at .. at+len)`)
 * sits at offset `o` of EVERY match — the walk's `k[o + i]` is the singleton
 * `bytes[at + i]` for every i < len. On an exact run the stretch is the whole
 * window (`at == 0`, `len == whole_len`, `idx` pcrec's pick); on a
 * masked one ([OPT-LITSCAN] S4 C3, litscan_s4.md §2.3.5) it is the maximal
 * exact stretch around the window's rarest exact position `at + idx`, so a
 * pin is a fact about EXACT positions only. A pure NFA+window fact: it may
 * be true where the forward scan carries no offset-0 prefilter, so EVERY
 * READER OWES THE KIND GATE (design §4.5) — read it only where the
 * prefilter kind is not `DFA_PF_NONE`. `pinned == false` is the empty value
 * (no run, a denied run, no pin, an unsealed route). */
typedef struct {
    bool     pinned;
    int      o;          /* meaningful only when pinned, as are the three below */
    int      at, len;    /* the stretch inside the window */
    int      idx;        /* the scanned position inside the stretch */
} RunPin;

/* [START-LANDING] THE ONE-CHARACTER FACT (fact `land_char`, E3 core,
 * docs/design/start_landing.md §2.4): `holds` where every one-character path
 * from the pattern's anchored start ends dead or unconditionally accepting,
 * with no assertion before it and no empty match; `wide` where a first byte
 * lies above the encoding's `onebyte_max`, so the character at a landing may
 * span bytes and §2.5's guard is owed. The empty value is `{ false, false }`. */
typedef struct {
    bool holds;
    bool wide;
} LandChar;

/* D164 B3 THE END MARK's TAILS (fact `end_mark`, E2 derived,
 * docs/design/endmark.md §1.1, §R.2): the path-final non-multiline `$`/`\Z`
 * nodes of the lowered tree (`tail[0..ntails)`, arena), which the NFA builder
 * lowers to the tail `T` under the mark when asked (`NfaLower`'s tails); and
 * `complete`, true where lowering them leaves every match ending at `\z`
 * (every `eol` pin is a tail), the precondition of the one-walk `tagged`
 * form. Declined (empty: no tails) where the pin is not `eol`, or where the
 * pattern calls a subroutine (L3: a call site re-enters a body with another
 * continuation). */
typedef struct {
    int                ntails;
    bool               complete;
    const struct Ast **tail;
    /* The tail `T` itself (`pcrec_eol_tail`: `\Z`'s definitions row, §R.2.4),
     * NULL where the row gives no usable tail; its width `L` in bytes (the
     * distance domain 0..L); and its first byte where its first-byte set is
     * exactly one byte, else -1. */
    const struct Ast  *body;
    int                width;
    int                byte;
} EndMark;

/* [START-LANDING] THE BYTE WIDTH INTERVAL (fact `width`, E3 core, §3.1):
 * every match is between `bmin` and `bmax` bytes long; `bmax` is
 * `PCREC_W_UNBOUNDED` where no bound exists, and `bmin` is -1 (the empty
 * value, with `bmax` -1) where nothing is known. A fixed width is
 * `bmin == bmax`. */
typedef struct {
    long long bmin, bmax;
} WidthIv;

/* [NEVER-MATCH] THE NEVER-MATCH PROOF (fact `never_matches`, E5 core): which
 * proof shows the pattern matches nothing, or none. `MACHINE`: the machines
 * this compile built admit no match (`pcrec_dfa_accepts_nowhere` on the
 * attempt route, `pcrec_dfa_pair_matches_nothing` on the unanchored one), the
 * empty LOCATE row's own test. Best-guess: `NO` means no proof, never "it
 * matches". NOT a proof: the VM's root minimum width at its ceiling
 * (`RX_VM_ROOT_MINW`), which a recursion with no base case and a merely
 * saturated finite minimum share (nevermatch_report.md). */
typedef enum { PF_NEVER_NO = 0, PF_NEVER_MACHINE } PfNever;

/* [CHOICE-TIES] DOES THE SEARCH MACHINE NEED WHAT THE PATTERN NEEDS (fact
 * `search_needs`, E5): `YES` where every text the forward machine's NFA accepts
 * holds the necessary run and every byte of the necessary set. `NO` is "not
 * shown". `NONE`: neither is stated, no forward scan, or a character-stepped
 * machine, of which the byte walk cannot be asked. */
typedef enum { PF_NEEDS_NONE = 0, PF_NEEDS_NO, PF_NEEDS_YES } PfNeeds;

/* [ENG-TDFA] THE GROUP OFFSETS (fact `group_offsets`, E1 core;
 * docs/design/dfa_engine/fixcap_design.md section 2, src/facts/groups.c):
 * per declared group, whether emitted code can set it and, where it can,
 * where each of its two BOUNDARIES lies against a DECLARED ANCHOR (section
 * 2.1a). The anchor table, one row per anchor, `S`/`E` its spelling and
 * `+`/`-` the direction of its constant: `match-start` S (the matched text's
 * first byte, `S+k`) and `match-end` E (`E-k`). Section 2.1a's third row,
 * `boundary (h, start|end)` (another group's boundary or an internal cut), is
 * DECLARED there and produced by nobody at stage 1: it joins this table with
 * the finish stage that produces it (D77). The zero is `unresolved`. */
#define PF_GO_ANCHOR_ROWS(X)                                                  \
    X(MATCH_START, 'S', '+')                                                  \
    X(MATCH_END,   'E', '-')
typedef enum {
    PF_GO_UNRESOLVED = 0,
#define PF_GO_ANCHOR_ID_(n, sp, dir) PF_GO_AT_##n,
    PF_GO_ANCHOR_ROWS(PF_GO_ANCHOR_ID_)
#undef PF_GO_ANCHOR_ID_
} PfGoAnchor;

/* One boundary: `at (anchor, k)`, or `unresolved` (anchor 0, `k` 0). */
typedef struct {
    unsigned char anchor;    /* PfGoAnchor */
    long long     k;         /* >= 0 */
} PfGoBound;

/* A group's VALUE (section 2.1's first-match table): `dead` (no emitted code
 * can set it; reported UNSET), `fixed` (both boundaries at a consumed anchor
 * on every accepting path), `tracked` (anything else; `reason` says which
 * row of the table answered). */
typedef enum { PF_GV_DEAD = 0, PF_GV_FIXED, PF_GV_TRACKED } PfGoValue;

/* A `tracked` group's REASON, one row per reason in the order the per-group
 * table in src/facts/groups.c meets them: the two PATH reasons, then
 * `repeated`, then the rest. That is the RULED order (review r240 F1;
 * fixcap_design.md's rev 3 addendum), not section 2.1's original list,
 * which put `width` and `repeated` before `lookaround`: a lookaround body's
 * boundaries are never fixed, so under that list no group could ever list
 * `lookaround`. The listing spells each as the name beside it. */
#define PF_GO_REASON_ROWS(X)                                                  \
    X(DELIVERED,   "read:delivered") /* a reached call's deliver slot  */   \
    X(UNSET_PATH,  "unset-path")     /* alternation / optional repeat above */ \
    X(LOOKAROUND,  "lookaround")     /* inside an assertion body */           \
    X(REPEATED,    "repeated")       /* more than one live occurrence */      \
    X(WIDTH,       "width")          /* a boundary neither S- nor E-fixed */  \
    X(READ,        "read")           /* a backreference reads it */           \
    X(START_RESET, "start-reset")    /* the pattern holds `\K` */            \
    X(CALLOUT,     "callout")        /* the pattern holds a callout */
typedef enum {
    PF_GR_NONE = 0,
#define PF_GO_REASON_ID_(n, s) PF_GR_##n,
    PF_GO_REASON_ROWS(PF_GO_REASON_ID_)
#undef PF_GO_REASON_ID_
    PF_GR_N
} PfGoReason;

/* One group's record. A `tracked` group keeps the boundaries the walk
 * resolved (section 2.1a: a declined pattern still carries them); a `dead`
 * one has none. */
typedef struct {
    unsigned char value;     /* PfGoValue */
    unsigned char reason;    /* PfGoReason, PF_GR_NONE unless tracked */
    PfGoBound     start, end;
} PfGroupOffset;

/* The record: `g[1..ngroups]` (`g[0]` unused, so a group's number is its
 * index), arena-owned for the compile. `ngroups` is `Ctx.ncap`, every
 * declared group and delivered slot. */
typedef struct {
    int                  ngroups;
    const PfGroupOffset *g;
} GroupOffsets;

/* THE KIND MASK's bits (fact `kinds`, E1): which construct kinds the pattern
 * contains, each the root answer of the node predicate named beside it
 * (src/facts/kinds.c). A bit exists only where a pass asks it at the root.
 * ONE ROW PER BIT, in bit order: the bit's name and its `kinds` member name.
 * The enum below and the renderer's name table (src/facts/facts.c) are both
 * generated from these rows, so a bit cannot be added without its name (a
 * name table pinned by a static assert to the then-last member let the
 * `callout` bit through unnamed: review 2026-10-26 r2 SLOT-3). */
#define PF_KIND_ROWS(X)                                                      \
    X(BREF,            "bref")             /* pcrec_has_bref */              \
    X(LINKED_CALL,     "linked_call")      /* pcrec_has_linked_call */       \
    X(VAR,             "var")              /* pcrec_has_var */               \
    X(ATOMIC,          "atomic")           /* pcrec_has_atomic */            \
    X(LOOK,            "lookaround")       /* pcrec_has_lookaround */        \
    X(LIVE_CAPTURE,    "live_capture")     /* pcrec_group_offsets_live */    \
    X(COLLAPSIBLE_REP, "collapsible_rep")  /* pcrec_has_collapsible_rep */   \
    X(CALLOUT,         "callout")          /* pcrec_has_callout */

/* The bit positions, in row order (an ordinal enum). */
enum {
#define PF_KIND_POS_(n, s) PF_KIND_POS_##n,
    PF_KIND_ROWS(PF_KIND_POS_)
#undef PF_KIND_POS_
    PF_KIND_NBITS
};
enum {
#define PF_KIND_BIT_(n, s) PF_KIND_##n = 1u << PF_KIND_POS_##n,
    PF_KIND_ROWS(PF_KIND_BIT_)
#undef PF_KIND_BIT_
};

/* ---- the record --------------------------------------------------------- */

/* The seals (design §3). A fact may be asked only after its epoch's seal. E1
 * is sealed by `compile_driver` right after `pcrec_callgraph_build`, on the
 * STRUCTURAL tree, and its facts are FORCED there rather than derived on
 * first ask, because `pcrec_lower_enc` later rewrites that tree in place. E2
 * is sealed right after `pcrec_lower_enc`, the last tree rewrite. E3 (the
 * wrapped NFA) is sealed per BRANCH, on `ENG_UNANCH` alone. E4 (the forward
 * machine is built, or the attempt builds none) and E5 (every machine is
 * final) are sealed on EVERY route, so an ask before one of them is always
 * the internal error. The seals are a SET (`PatFacts.sealed`), not a rising
 * number: `ENG_ATTEMPT` seals E4 and never E3. */
typedef enum { PF_E0 = 0, PF_E1_STRUCT, PF_E2_LOWERED, PF_E3_MACHINE,
               PF_E4_FORWARD, PF_E5_FINAL } PfEpoch;

/* `facts.def`'s `kind` column (design §4.1): a CORE fact is a walk of the
 * sealed IR reading no prior and no other fact's choice; a DERIVED fact is a
 * function of core facts (and, from [FINDINGS] B1, the byte-rate). */
typedef enum { PF_CORE = 0, PF_DERIVED } PfKind;

/* One id per `facts.def` row, in row order. */
typedef enum {
#define PF_FACT(ID, name, epoch, kind, deny, owner, depends, xdeny) PF_##ID,
#include "facts/facts.def"
    PF_NFACTS
} PfFactId;

/* The necessary-run walk's RESTORED ARMS (src/facts/walk_arms.def; span_arms
 * §3.7): one bit per row, `PCREC_WALK_ARM(EMPTY)`. Set only by the harness
 * lever; a fact derived under one lists `harness:<name>` (`PfWhy.arms`). */
enum {
#define WALK_ARM(ID, name, facts) PCREC_WALK_ARM_BIT_##ID,
#include "facts/walk_arms.def"
    PCREC_WALK_ARM_N
};
#define PCREC_WALK_ARM(ID) (1u << PCREC_WALK_ARM_BIT_##ID)

/* Reads `list`, arm names joined by `+` (`empty`, `empty+rep`), into the arm
 * bits `*arms`; returns the first unknown name's offset in `list`, or -1 when
 * every name is a row. The `--harness=restore=` spelling's one parser. */
int pcrec_walk_arms_parse(const char *list, unsigned *arms);

/* The arm bits `arms` as their names joined by `+`, in table order, as
 * text in `a` (the `harness:` token's body). */
const char *pcrec_walk_arms_text(Arena *a, unsigned arms);

/* A fact's STATUS — `--emit-facts`' closed `status` vocabulary
 * (docs/spec/facts_listing.md). `PF_ST_UNASKED` never reaches the listing: the
 * force loop asks every fact whose epoch was sealed. */
typedef enum {
    PF_ST_UNASKED = 0,
    PF_ST_DERIVED, /* the derivation ran; its answer may be an empty value */
    PF_ST_DENIED,     /* a fact deny stored the empty value; `why.deny` names it */
    PF_ST_DECLINED,   /* the derivation ran and declined with a stated reason */
    PF_ST_ABSENT      /* never derivable on this route, or forcing it failed */
} PfStatus;

/* WHY a fact has its value, STORED when the value is stored and never
 * reconstructed from the value (design §11.3 item 3). */
typedef enum {
    PF_WHY_NONE = 0,         /* a plain derivation */
    PF_WHY_DENY,             /* `deny` holds the one flag bit that denied it */
    /* `end_window`'s four structural declines (src/facts/endwin.c's header):
     * an encoding with non-boundary positions; no end anchor on every path;
     * a `\G` anywhere; an unbounded maximum width. */
    PF_WHY_ENC_MULTIBYTE,
    PF_WHY_NOT_END_ANCHORED,
    PF_WHY_GSTART,
    PF_WHY_UNBOUNDED,
    /* Which RATE RULE a derived pick answered by (design §6.3): the shipped
     * byte-frequency prior, or the prior's NONE answer (the rightmost member)
     * under an encoding it is not keyed to. */
    PF_WHY_RATE_BUILTIN,
    PF_WHY_RATE_NONE,
    PF_WHY_FORCE_FAILED,     /* the listing's forced ask failed (§11.4) */
    /* An E3 fact on a route that never sealed E3 (design §3, r1 A3): a
     * forward NFA exists but `ENG_ATTEMPT` never wraps it, or no forward NFA
     * was built at all (a VM route with no DFA scan). Status `absent`. */
    PF_WHY_ATTEMPT_UNWRAPPED,
    PF_WHY_NO_FORWARD_NFA,
    /* [START-LANDING] `land_char`'s declines (src/facts/kset.c): Λ.1 the
     * pattern matches empty, an assertion reads the start edge, or nothing
     * consumes from the start; Λ.3 a whole character leaves a thread alive
     * and not accepting, or an assertion stands before the accept. */
    PF_WHY_NULLABLE,
    PF_WHY_ASSERT_AT_START,
    PF_WHY_DEAD_START,
    PF_WHY_ALIVE_NOT_ACCEPT,
    PF_WHY_ASSERT_AFTER,
    /* D164 B3 `end_mark`'s L3 decline: a subroutine call re-enters a body with
     * another continuation, so no node is path-final for every caller. */
    PF_WHY_CALL,
    /* [RUN-POS-SET] stage 2p `req_pieces`' declines (src/facts/desc.h): no
     * description (a wall: a variable width, a cut, a repeat), over the
     * group bound, or ONE group (the single run's business, not a piece
     * set). */
    PF_WHY_PIECES_WALL,
    PF_WHY_PIECES_OVER,
    PF_WHY_PIECES_ONE,
    /* [UCP] U3 a byte walk over an ISLAND NFA (`Nfa.lower.island`): its character
     * edges consume one to four bytes, so no byte position is stated. */
    PF_WHY_ISLAND,
    /* span_arms L1 (§14.3 D-9): `req_whole_run`'s walk proved no attempt can
     * match (the never family's root bit). Status `derived`; listed `dead`,
     * ahead of every other token (facts_listing.md §4.1.3¶1). */
    PF_WHY_DEAD,
    /* [FLIP-LOSSES] unit 4 `lookbehind_descs`' decline: the pattern has no
     * positive lookbehind (facts_listing.md §4.1.2). */
    PF_WHY_NO_LOOKBEHIND
} PfWhyCode;

typedef struct {
    unsigned char status;    /* PfStatus */
    unsigned char code;      /* PfWhyCode */
    uint64_t      deny;      /* the flag bit, when code == PF_WHY_DENY */
    /* The RESTORED walk arms the value was derived under (`PCREC_WALK_ARM`
     * bits; span_arms §3.7): nonzero only under the harness lever. It names
     * the listing's `why` ahead of `code` (facts_listing.md §4.1.3¶4a) and
     * leaves `status` to `code`. Last, so a positional `PfWhy` stays as it
     * was. */
    unsigned char arms;
    /* [FLAG-DEMOTE] the internal key that denied the fact (NULL: none, or a
     * public bit did: `deny`). Last, for `arms`' reason. */
    PcrecXKey     xdeny;
} PfWhy;

typedef struct {
    uint32_t have;           /* one bit per fact: asked and cached */
    uint32_t used;           /* one bit per fact: asked by a PASS (§11.4) */
    /* The depth of the QUIET walks open now (emit_dfa.c's check walks: a
     * world that was not built marks nothing): a pass's ask inside one sets
     * no `used` bit. A window value, so the recovery frame's `facts-quiet`
     * row unwinds it (src/core/frame.c); `used` itself accumulates and is no
     * row. */
    unsigned quiet;
    unsigned sealed;         /* one bit per PfEpoch, set ONLY by compile_driver's seals */
    const struct Ast *root;  /* the tree sealed at the latest epoch */
    /* E1 structural, forced at `pcrec_facts_seal_e1`: the `PF_KIND_*` mask,
     * and whether the empty string is in the language. Neither has a deny. */
    unsigned  kinds;
    bool      nullable;
    /* [K237] E1 structural, forced at the seal: the empty string is matched
     * at some position whose next byte is not ASCII, i.e. possibly inside a
     * character. No deny. */
    bool      nullable_before_high;
    /* [NULLABLE-ANCH] E1 structural, forced at the seal: the set of anchor
     * masks the empty paths carry (src/facts/widths.c), nonzero exactly where
     * `nullable`. No deny. Read as `empty_admits` (`pcrec_fact_empty_admits`). */
    unsigned  empty_masks;
    /* [FINDALL-NEXT] I0 E1 structural, forced at the seal: the minimum
     * REPORTED width is 0 (src/facts/widths.c). No deny. Read by the find-all
     * iterator, whose NOTEMPTY_ATSTART retry is emitted exactly where it
     * holds (`pcrec_fact_reports_empty`). */
    bool      reports_empty;
    /* [ENG-TDFA] E1 structural, forced at the seal: the per-group offsets
     * (src/facts/groups.c), re-derived on the lowered tree at the E2 seal.
     * No deny. Its first reader is the kind mask's `live_capture` bit
     * (some group is not dead, fixcap_design.md section 2.3). */
    GroupOffsets group_offsets;
    /* [OPT-ANCHOR-VM] E2 core: `PCREC_SANCH_*`; `PCREC_SANCH_NONE` under
     * `--harness=no-vm-anchor-bound`, deliberately indistinguishable from "nothing to
     * bound". The VM bounds its attempt loop on it; the DFA asserts its own,
     * independently derived answer agrees in the sound direction. */
    int       start_anchor;
    /* [START-SET] E2 core: the start set; no deny of its own (the hats' row
     * deny, `-fno-start-set`, never empties the fact). */
    StartSet  start_set;
    /* [OPT-REVEND] L1 E2 core: `PCREC_EPIN_*`, the end anchor every match
     * satisfies; no deny of its own (the reader rows carry theirs). */
    int       end_pin;
    /* [OPT-ENDWIN] E2 core: the end-anchor start window in BYTES, or -1 where
     * the analysis declines; -1 under `--harness=no-end-window`. Both emitters. Since
     * [OPT-REVEND] L1 a READER of `end_pin` (the width and the encoding over
     * the pin), so the two cannot drift. */
    long long end_window;
    /* D164 B3 E2 derived: the end mark's tails and whether lowering them
     * completes the pin (`EndMark`). No deny of its own: the reader row's
     * deny (`--harness=no-rev-end-onewalk`) never empties the fact. */
    EndMark   end_mark;
    /* [K65] E2 core: the whole necessary set; empty under `-fno-req-byte`. */
    ReqSet    req_set;
    /* [OPT-REQPOS] E2 core `whole` + derived window (`bytes`/`len`/`idx`/
     * `at`): `len == 0` under `-fno-req-run` and under `-fno-req-byte`, which
     * denies the run with it — there is no run check without a byte to
     * `memchr`. One struct, two facts: `req_whole_run` and `req_run`. */
    ReqRun    req_run;
    /* PRIVATE to src/facts/facts.c, no fact and no reader outside it: what
     * the one walk (`pf_derive_req_walk`) leaves for the choice of
     * `req_whole_run` (`pf_choose_req_run`), which is made later, where the
     * machine is known. The two whole candidates by `RB_TOP_*`, each with the
     * listing floor applied; `RbTops.keeps`; the root's never bit; the
     * walk's restored arms; and whether the walk has run. */
    ReqRun    req_top[2];
    bool      req_keeps, req_never, req_walked;
    unsigned  req_restored;
    /* [RUN-POS-SET] stage 2p E2 core: the req walk's byte-level piece
     * description of the whole pattern (`req_pieces`); inert, no reader
     * but `--emit-facts`. Empty (`ng < 0`) under `-fno-req-run`/`-byte`. */
    PdDesc    req_pieces;
    /* [OPT-REQBYTE] E2 derived: the byte the emitted `memchr` tests (the
     * run's scan member where a run shipped, the set's pick otherwise), or
     * -1; -1 under `-fno-req-byte`. */
    int       req_byte;
    /* [REQ-HANDOFF-L1] E2 derived: the landmark's K
     * (`pcrec_fact_req_landmark_maxoff`), none where there is no landmark. */
    PfBound   req_landmark_maxoff;
    /* [FLIP-LOSSES] unit 4 E2 core: the positive lookbehinds' placements and
     * descriptions (`lookbehind_descs`); no deny; one reader, LC's
     * derivation, along its DEPENDS-ON edge. */
    LbDescs   lookbehind_descs;
    /* [FLIP-LOSSES] unit 4 E2 derived: THE LANDMARK CONTEXT per presence
     * entry (`landmark_ctx`); empty under `--harness=no-landmark-ctx`. Read
     * by `req_pres_spans` through the NON-PASS
     * `pcrec_fact_landmark_ctx_stated`. */
    LandCtx   landmark_ctx;
    /* [OPT-K] E3 core, sealed on the `ENG_UNANCH` branch only: the k-set walk
     * over the wrapped forward NFA from its anchored start. The offset-skip
     * window statement (src/gen/emit_dfa.c `window_reply_ask`) states it to the
     * kit, whose window family makes the selection (memfn/src/window.c,
     * A-model/C-model; prefix_k.c retired at D172 S2 commit 6); no deny —
     * each USE has its row deny (`-fno-offset-skip`, `-fno-run-prefilter`). */
    KsetWalk  kset_walk;
    /* [OPT-LITSCAN] S1 E3 derived: the run's window pinned on the walk. No
     * deny of its own; a denied run (`len == 0`) pins nothing. */
    RunPin    run_pin;
    /* [START-LANDING] E3 core, sealed on the `ENG_UNANCH` branch only: the
     * one-character fact and the byte width interval over the wrapped NFA.
     * No deny of their own: each reader row (`landing`, `end-minus-width`)
     * carries its row deny. */
    LandChar  land_char;
    WidthIv   width;
    /* [NEVER-MATCH] E5 core: `PfNever`. No deny. */
    PfNever   never_matches;
    /* [CHOICE-TIES] E5 derived: `PfNeeds`. No deny of its own. */
    PfNeeds   search_needs;
    PfWhy     why[PF_NFACTS];
    /* The restored arms of every fact asked since the current derivation
     * began (`pf_ask` ORs each asked fact's `PfWhy.arms` in): what that
     * derivation's own `arms` becomes, so a derived fact inherits the token
     * along its DEPENDS-ON edges. */
    unsigned  arms_seen;
} PatFacts;

/* ---- the seals -------------------------------------------------------- */

/* Seals E1 over `root`, the STRUCTURAL tree, and derives both E1 facts on it
 * there and then. Called once per attempt, by `compile_driver`, after
 * `pcrec_callgraph_build`. */
void pcrec_facts_seal_e1(Ctx *cx, const struct Ast *root);

/* Seals E2 over `root`, the LOWERED tree: first re-derives the E1 facts on it
 * and refuses the compile (an internal error) if either disagrees with the
 * value sealed at E1 — the lowering-invariance cross-check (design §3) —
 * then records the tree and seals the epoch. Called once per attempt, by
 * `compile_driver`, after `pcrec_lower_enc`. */
void pcrec_facts_seal_e2(Ctx *cx, const struct Ast *root);

/* Seals E3 — the WRAPPED forward NFA, `Job.nfa` — and nothing else. Called
 * by `compile_driver` inside the `ENG_UNANCH` arm only, right after
 * `pcrec_nfa_wrap_unanchored` (design §3): the count-collapse ladder may
 * rebuild the machine before that point, and `ENG_ATTEMPT` never wraps it.
 * On every other route an E3 fact is not an error: its accessor returns the
 * empty value, status `absent`, with the route's decline reason. */
void pcrec_facts_seal_e3(Ctx *cx);

/* Seals E4: the forward machine `Job.dfa` is built, or this attempt builds no
 * machine. Called by `compile_driver` on each of the three routes. What it
 * proves is that the forward machine was BUILT once, not that it is final:
 * the anchored and tagged machines may not exist yet, and
 * `revend_choose_form` may later swap `Job.dfa`. */
void pcrec_facts_seal_e4(Ctx *cx);

/* Seals E5: every machine this attempt builds is final (none built is final
 * too). Called once, after the machine builds of every route. */
void pcrec_facts_seal_e5(Ctx *cx);
/* Has the attempt sealed E5? For an asker outside this module whose answer is
 * read off a finished machine (`pcrec_scan_says`, SPAN and NEEDS). */
bool pcrec_facts_final(const Ctx *cx);

/* ---- the accessors ------------------------------------------------------ */

unsigned       pcrec_fact_kinds(Ctx *cx);        /* E1: the PF_KIND_* mask */
bool           pcrec_fact_nullable(Ctx *cx);     /* E1 */
bool           pcrec_fact_nullable_before_high(Ctx *cx); /* E1 */
/* E1: some empty match is not confined to a subject that is empty up to a
 * final newline — an empty path lacks a non-multiline start or end anchor.
 * False where the pattern is not nullable. */
bool           pcrec_fact_empty_admits(Ctx *cx);
/* E1: the minimum reported width is 0 -- some match's REPORTED span can be
 * empty (a nullable pattern, or one whose `\K` can sit at the end). */
bool           pcrec_fact_reports_empty(Ctx *cx);
/* E1 [ENG-TDFA]: the per-group offsets record (fixcap_design.md section 2).
 * Read by the `captures` row and the captures refusals (select_engine.c) and
 * by the DFA's group fill (emit_dfa.c); the kind mask reads it along its
 * DEPENDS-ON edge. */
const GroupOffsets *pcrec_fact_group_offsets(Ctx *cx);
/* No group is `tracked`: every slot is unset or a constant from the match's
 * start or end (src/facts/groups.c; fixcap_design.md section 2.1, RESOLVED). */
bool     pcrec_group_offsets_resolved(const GroupOffsets *go);

int            pcrec_fact_start_anchor(Ctx *cx);
const StartSet *pcrec_fact_start_set(Ctx *cx);   /* E2 */
int            pcrec_fact_end_pin(Ctx *cx);        /* E2: PCREC_EPIN_* */
long long      pcrec_fact_end_window(Ctx *cx);
const EndMark *pcrec_fact_end_mark(Ctx *cx);      /* E2 */
const ReqSet  *pcrec_fact_req_set(Ctx *cx);
/* `PatFacts.req_run`, the `req_whole_run` fact: the necessary run uncut
 * (the derived `req_run` row and its window retired into it, review
 * 2026-11-11 r1 k382 F5; span_runs_sheet.md §4.3, §6 Q7). */
const ReqRun  *pcrec_fact_req_whole_run(Ctx *cx);
/* [MEMFN] R17-b' B3a THE PRESENCE STATEMENT's two reads (r17b_prime.md §4.1,
 * PR-5): the same facts and derivation as `pcrec_fact_req_set` and
 * `pcrec_fact_req_whole_run`, NOT a pass's ask, so `--emit-facts`' `used`
 * column stays today's (Q-WR-12, ruled: `req_set` is asked only where today
 * asks; the column flips with B3b's row move). Their one reader is
 * `req_pres_spans` (src/gen/emit_dfa.c), which STATES the unpicked spans to
 * the kit; no selection and no rendering reads what it states before B3b. */
const ReqSet  *pcrec_fact_req_set_stated(Ctx *cx);
const ReqRun  *pcrec_fact_req_whole_run_stated(Ctx *cx);
/* The same non-pass read of `req_byte`, for the trace build's pick shadow
 * (`req_pick_shadow`): a check, not a pass, so the trace build's `used`
 * column is the default build's. */
int            pcrec_fact_req_byte_stated(Ctx *cx);
/* The same non-pass read of `run_pin`, for the window statement's run R
 * (D172 S2 commit 2, src/gen/emit_dfa.c `pf_window_of`): R's offsets are
 * stated beside the old fields and read by no pass before commit 4, so
 * `used` stays today's. Its reader owes the kind gate, as the pass read's. */
const RunPin  *pcrec_fact_run_pin_stated(Ctx *cx);
int            pcrec_fact_req_byte(Ctx *cx);
/* Does the pattern state a needed byte, or a needed run of two bytes or more?
 * The non-pass reads: the test itself, where one is emitted, asks for them. */
bool           pcrec_states_needed(Ctx *cx);
/* E2 core: `ReqSet.maxoff` ([REQ-HANDOFF-L1]); the set it annotates. */
const ReqSet  *pcrec_fact_req_set_maxoff(Ctx *cx);
/* E2 derived ([REQ-HANDOFF-L1]): THE LANDMARK's K — the pre-check gate's
 * needle, whatever its length — the run window's `maxoff` where a run
 * shipped, else the `req_byte` member's; none where the gate has no needle,
 * unbounded where the offset has no static bound. */
PfBound        pcrec_fact_req_landmark_maxoff(Ctx *cx);
/* [FLIP-LOSSES] unit 4 THE LANDMARK CONTEXT, the NON-PASS read (facts.h's
 * B3a pattern: a statement to the kit, never a pass's ask, so `used` stays
 * `no`); its one reader is `req_pres_spans` (src/gen/emit_dfa.c) and the
 * trace build's MFPRES record. */
const LandCtx *pcrec_fact_landmark_ctx_stated(Ctx *cx);
const KsetWalk *pcrec_fact_kset_walk(Ctx *cx);   /* E3 */
const RunPin   *pcrec_fact_run_pin(Ctx *cx);     /* E3; its reader owes the kind gate */
const LandChar *pcrec_fact_land_char(Ctx *cx);   /* E3 [START-LANDING] */
const WidthIv  *pcrec_fact_width(Ctx *cx);       /* E3 [START-LANDING] */
#ifdef PCREC_CAND_TRACE
/* The trace build's HULL CONTAINMENT control on the cover's exact stretch
 * (docs/design/kit_notes/cover_cap.md §3.6 Q2): fails the compile, naming the offset
 * and byte, where some `sets[d]`, `d < min(n, the hull's depth)`, holds a
 * byte outside the k-set walk's hull over `Job.nfa` at `d`. The hull is
 * recomputed (a pure walk, no fact asked), so the `used` column is the
 * default build's. */
void pcrec_facts_hull_check(Ctx *cx, const uint8_t (*sets)[32], int n);
#endif
/* E5 [NEVER-MATCH]: the proof that the
 * pattern matches nothing, `PF_NEVER_NO` where there is none. */
PfNever         pcrec_fact_never_matches(Ctx *cx);

/* E5: the machine's half of "does the scan refuse every text without the needed
 * text" (src/gen/scan_asks.def, NEEDS), the non-pass read. */
PfNeeds         pcrec_fact_search_needs_stated(Ctx *cx);

/* ---- the listing's force loop (design §11.4, ruled Q10) ----------------
 *
 * `pcrec_facts_force_all` asks every fact no pass asked — the SAME accessor
 * and derivation, never a recomputation beside it — marking them `used no`.
 * `compile_driver` calls it only AFTER the artifact and every stamp exist,
 * so a forced ask cannot move the artifact, and never past a seal the route
 * did not write. Each ask runs in its own FAIL recovery frame (r163 R-7): a
 * forced ask that fails becomes that one fact's `absent`
 * (`decline:force-failed`) row and the loop moves on. */
void pcrec_facts_force_all(Ctx *cx);

/* ---- the renderers (design §11.3 item 4, §11.5; ruled Q9) -------------
 *
 * Fact `f`'s value as TEXT, through its ONE renderer — the spelling the
 * artifact's fact-valued stamps (`<PREFIX>_REQ_BYTE`, `_REQ_RUN`,
 * `_END_WINDOW`, `_VM_START`) carry and `--emit-facts` prints, so a stamp and
 * the listing cannot disagree: there is one spelling of each value. Arena
 * text, valid for the compile.
 *
 * `pcrec_fact_stamp` ASKS `f` as a pass and renders it — the stamp sites'
 * one call. `pcrec_fact_render` reads the memo only and asks nothing: it is
 * the listing's, which must never change what the passes asked. */
const char *pcrec_fact_stamp(Ctx *cx, PfFactId f);
/* `<PREFIX>_REQ_RUN`'s text: the whole run (`req_whole_run`, asked as
 * `pcrec_fact_stamp` asks) with `@member`, the run position the artifact's
 * search reads (the first-match table in src/gen/emit_dfa.c `req_run_at`),
 * no `@` where `member` is -1. The listing carries no `@` (the `req_run`
 * row and its `@idx` retired, review 2026-11-11 r1 k382 F5), so `@` has the
 * one meaning. `<PREFIX>_REQ_BYTE` is `pcrec_fact_stamp(cx, PF_REQ_BYTE)`:
 * the fact, rendered by its one arm (F10). */
const char *pcrec_fact_stamp_req_run(Ctx *cx, int member);
const char *pcrec_fact_render(Ctx *cx, PfFactId f);

#endif /* PCREC_FACTS_H */

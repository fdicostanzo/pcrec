/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window.h — THE WINDOW FAMILY's private header (window_split.md;
 * included by the window_*.c files only), and the family (D172;
 * docs/design/memfn/window_site.md rev 3.3 §2, §3).
 *
 * WHAT IT IS. One row family over a WINDOW SITE's facts (memfn.h "THE WINDOW
 * SITE": spans with start, sets, core and verify; one or two alternatives,
 * each with its ENTRY; table offers; the floor; the frame): the route of
 * EVERY site stating them (WF_STATES), on every art.
 *
 *   phase 1 (DECISION, no text; mf_wdecide)
 *     A  the STOP per alternative (rows A-empty A-parked A-model A-mass
 *        A-floor), then the choice over alternatives (rows M-one MARGIN
 *        M-parked): one least-cost choice over (alternative, stop)
 *     C  the VERIFY PLAN of the chosen (alternative, stop): steps C-meet,
 *        C-yes / C-model / C-none, C-pin, C-stop, C-run, C-table / C-own,
 *        C-asc
 *   phase 2 (TEXT, in the frame pcrec states; mf_define)
 *     E  T-FRAME, the frame (Table E, legacy rows first, order kept;
 *        span_pick 1e): E-func, E-stmt (the plan translated into the site
 *        today's row renders, selected by the composer's walk as ever, so its
 *        text is that row's), E-find (D172 S3: the family's own
 *        find-then-verify text, window_find.c), E-generic (the family's floor, window_floor.c)
 *     B  how the stop is found and where the loop resumes: T-FIND, the
 *        finder's FIND slot (finder.c fd_rows[]: D-hors first, then D1 D1c
 *        D1w PAIR R7w; span_pick 1e joined Table D's D-hors to it, and
 *        `c + 1` is every other row's resume) and the offset-skip
 *        function's BODY/PREFIX slots (ofsskip.c), reached through the row E
 *        hands the plan to (no parallel table, see E). On E-find's own text
 *        the FIND slot is asked about the stop itself (fd_find, the one
 *        walk: its set, its offset, D-hors's window, the site's kind and
 *        options, under E-find's renderable set) and the deciding row's
 *        PICK is rendered by THE RENDERER TABLES (plan_frame.md §2.6: the
 *        fused row B-fn, else the search row
 *        B-pair, B-memchr, B-walk-table, B-walk or B-hors, with Table S's
 *        stream row and the check row; the text a (frame row, method row,
 *        renderer row) triple; a WALK's find is then named by the
 *        FUNCTION SLOT's row, walk-fn, as the use of a file-scope macro
 *        whose body is that find, walk_vector.md §0, §3.4)
 *   floor: a byte loop over the plan under the core rule (window_site.md §2
 *   "floor: generic"), with ONE hoisted core bound per candidate and the
 *   THREE-WAY guard outside it.
 *
 * Every table is a `kit_table` on the one walk (kit_walk; Tables A, M, E, the
 * span form table wfS, and T-FIND's fd_rows) or a declared row list read in order (C, TIE, and B's
 * renderers, keyed on the FIND slot's pick); every cost row reads ONE cost
 * table, plan_cost.def (HORS_MIN in finder.c's D-hors facts).
 * The decision reads no frame fact; a FRAMED phase-1 ask's frame part
 * (mf_wdecide DEFINE/EMIT, plan_frame.md 3.0b) does, through the plan function.
 *
 * THE TIE TABLE (window_site.md §2.1) is `wf_ties[]`: every tie rule of the
 * family lives there and every comparison that can tie reads its row.
 *
 * A PARKED ALTERNATIVE'S verify-NO spans (the pinned run R, stated only under
 * §1.1's pin fact) are sound only if the matcher is re-seeded at the
 * candidate. So the family READS them (their sets, their cores) only where
 * its plan sets RE-SEED (C-pin, or the floor row testing every span); C-meet's
 * intersection at a position is taken over the spans the plan may read
 * (`rd_set`, `rd_core`). Otherwise testing a verify-YES position C-meet
 * merged with R would filter parked candidates by R without the re-seed
 * (docs/dev/lanes/wsc1_report.md, finding F-1).
 */
#ifndef MF_WINDOW_H
#define MF_WINDOW_H

#include "kit.h"
/* ---- THE COST TABLE (plan_cost.def, window_site.md §3.3; kit.h's KIT_COST_ enum) ---- */

#define COST(name) ((unsigned long long)KIT_COST_##name)
#define PPM ((unsigned long long)MF_PPM_FULL)
/* ---- THE DECISION's working state ----------------------------------------- */

#define WF_LO   (-MF_MAX_BACK)          /* the least offset a position may take  */
#define WF_NPOS MF_WPLAN_MAX            /* the CEILING on positions (offset -
                                           WF_LO): a guard only; the working
                                           state is sized by each alternative's
                                           stated EXTENT (wf_extent), allocated
                                           per decision (r45_reply.md, the
                                           kit's own working state)            */

/* One OFFSET of an alternative after C-meet: the intersection of every
 * covering span's set (`set`, `core`) and of the verify-YES ones (`yset`,
 * `ycore`, `yes`); then its CANDIDATE facts (`cands`). */
typedef struct {
    uint8_t  present, yes, core, ycore, one_pos, multi;
    uint8_t  stop_ok;           /* a STOP candidate: core, and not the full
                                   set (C-bound: a full set is the bound)    */
    uint8_t  stretch;           /* inside a stated run stretch (the TIE
                                   table's T_MASS_STRETCH row, else T_MASS_SET) */
    uint32_t cost;              /* what a search for the meet costs
                                   (kit_find_cost at the site's price)       */
    uint8_t  set[32], yset[32];
} wf_pos;

/* A WALKED offset (window_site.md §1.1: its OWN one-position span, at an
 * offset != 0), a candidate of A-model and C-model, read as STATED (its own
 * set, not the meet: prefix_k's input) in LISTED (walk-index) order. */
typedef struct {
    int32_t  off;
    uint32_t mass;              /* its own set's mass, KIT_MASS_CAP          */
    unsigned members;           /* its own set's member count                */
    uint8_t  scan;              /* it may be the STOP (`scan_ok`)            */
} wf_walk;

typedef struct {
    const mf_walt *alt;
    wf_pos  *p;                 /* npos positions, offset - WF_LO: the
                                   alternative's extent (wf_extent)          */
    unsigned npos;
    /* THE CANDIDATE LIST (`cands`, span_pick.md §The shape step 2): the
       positions above, the walked offsets, F0, and what Table A's rows ask
       of them */
    unsigned nwalk;
    wf_walk  walk[MF_WMAX_SPAN];
    int      f0;                /* F0's span index, -1: none                 */
    uint32_t f0_mass;           /* F0's own position-0 mass, KIT_MASS_CAP    */
    unsigned f0_members;        /* F0's own set's member count               */
    uint8_t  any_empty;         /* an empty meet inside a core (A-empty)     */
    uint8_t  any_stop;          /* a STOP candidate (A-mass's domain)        */
    uint8_t  any_scan;          /* a walked offset that may be the stop      */
    int      run;               /* R: THE span of >= 2 positions, each one
                                   member or a cube (wf_check refuses a second,
                                   so no list order decides it), else -1      */
    size_t   arow;              /* Table A's chosen row                       */
    int      has_stop;
    int32_t  stop;
    int      priced;            /* `cost` set: A-parked's base, A-model's best */
    unsigned long long cost;
    unsigned npick;             /* C-model's verify-NO picks (offsets)        */
    int32_t  pick[2];
} wf_alt;

typedef struct {
    const mf_art   *art;
    const mf_site  *s;
    const uint32_t *rate;
    unsigned        na;
    wf_alt          a[MF_WMAX_ALT];
    int             ch;         /* the chosen alternative                     */
    /* the plan (Table C) */
    int             reseed, pinned;
    int             run_stated, run_len;
    int32_t         member, run_lo;
    unsigned        np, pcap;       /* the plan's entries; poff/pterm hold pcap */
    int32_t        *poff;
    uint16_t       *pterm;     /* mf_wreply.plan_term's width (review r27 MEM-1) */
    char            path[16];
} wf_dec;
/* The walk's input: the decision and the alternative weighed. */
typedef struct { wf_dec *d; unsigned ai; } wf_x;
/* ---- the family's row contracts ------------------------------------------
 *
 * The family's rows read the window fields (fields.def's last section) and
 * the frame; every other field is irrelevant to them (the family never reads
 * an old field), so they serve every class of each. A field added to
 * fields.def without a line here would DECLINE every family row wherever a
 * site states it: loud in G2's window family. */
#define WF_SERVES_FRAME \
    [FLD_form] = MF_ANY, [FLD_handoff] = MF_ANY,
#define WF_SERVES_REST \
    [FLD_op] = MF_ANY, \
    [FLD_reverse] = MF_ANY, [FLD_empty] = MF_ANY, [FLD_end_back] = MF_ANY, \
    [FLD_pred] = MF_ANY, [FLD_preds] = MF_ANY, [FLD_ret_pred] = MF_ANY, \
    [FLD_guard_by_caller] = MF_ANY, [FLD_on_miss_leaves] = MF_ANY, \
    [FLD_count_by_caller] = MF_ANY, [FLD_span_hi] = MF_ANY, [FLD_denies] = MF_ANY, \
    [FLD_policy] = MF_ANY, [FLD_target] = MF_ANY, [FLD_fn_ref] = MF_ANY, [FLD_table_ref] = MF_ANY, \
    [FLD_fold_kind] = MF_ANY, [FLD_stride] = MF_ANY, [FLD_decl_point] = MF_ANY, \
    [FLD_body] = MF_ANY, [FLD_site_kind] = MF_ANY, \
    [FLD_layer] = MF_ANY, [FLD_need] = MF_ANY, [FLD_s] = MF_ANY, [FLD_n] = MF_ANY, \
    [FLD_lo] = MF_ANY, [FLD_floor] = MF_ANY, [FLD_result] = MF_ANY, \
    [FLD_result_decl] = MF_ANY, [FLD_miss] = MF_ANY, [FLD_on_miss] = MF_ANY, \
    [FLD_step] = MF_ANY, [FLD_more] = MF_ANY, [FLD_peek] = MF_ANY, [FLD_count] = MF_ANY, \
    [FLD_count_start] = MF_ANY, [FLD_on_cand] = MF_ANY, [FLD_on_cand_reach] = MF_ANY, \
    [FLD_member] = MF_ANY, [FLD_table_name] = MF_ANY, [FLD_fn_name] = MF_ANY, \
    [FLD_note] = MF_ANY, [FLD_note_tag] = MF_ANY, [FLD_indent] = MF_ANY, \
    [FLD_comment_tier] = MF_ANY, [FLD_ref] = MF_ANY, [FLD_reflen] = MF_ANY, \
    [FLD_fold] = MF_ANY, [FLD_start] = MF_ANY, \
    [FLD_cursor] = MF_ANY, [FLD_run] = MF_ANY, [FLD_run_len] = MF_ANY,
#define WF_SERVES_LEGACY WF_SERVES_FRAME WF_SERVES_REST [FLD_moved] = MF_ANY,
#define WF_SERVES_WINDOW \
    [FLD_alts] = MF_ANY, [FLD_span_start] = MF_ANY, [FLD_verify] = MF_ANY, \
    [FLD_toffer] = MF_ANY, [FLD_wfloor] = MF_ANY,
/* What a span row serves (window_span.c's rows), and V's level rows, which
 * serve the same so a level row cannot decline where the span row was chosen
 * (window_vform.c; walk_vector.md §3.2 H2, r396 AGG-1). */
#define WF_SERVES_SPAN WF_SERVES_LEGACY WF_SERVES_WINDOW [FLD_entry] = MF_ANY, [FLD_core] = MF_ANY,

#define NU(u) u, (unsigned)(sizeof u / sizeof u[0])
static const gate_use use_nothing[] = { { MF_ANY, MF_ANY, MF_PH_DEFINE, 0, GATE_ALWAYS } };
/* One ONE-CLASS STRETCH of a plan (kind 2 of THE SPAN FORMS) and the form
 * THE SPAN FORM TABLE gave it: entries `i` .. `i + k - 1`, which a loop over
 * the stretch at head 0 would test (wf_loop_len), the CHOSEN ROW `row` (its
 * index in wf_spanrows[]: the use renders the stretch by that row's render
 * column, review r72 SLOT-7) and the row's inline head `h` (INT32_MAX is I,
 * every entry a lone test; 0 is L; else H(h)), and `j`, the stretch's index
 * among the site's V stretches (its `vs<j>` name; 0 for every other row). */
struct wf_stretch {
    unsigned i, k;
    unsigned row;
    int32_t  h;
    unsigned j;
};

struct wf_plan {
    unsigned n;                         /* tested positions: the stop and the plan */
    /* n entries each (at most the decision's plan and its stop), allocated
       per plan by plan_of: the kit's working state is sized by the extent */
    int32_t  *off;
    uint8_t (*set)[32];
    uint8_t  *core;
    uint32_t *table;                    /* C-table's offer, 0: C-own            */
    int32_t  *key;                      /* find_groups' compare key per entry   */
    int      ncore;                     /* the hoisted bound: core positions'   */
    int32_t  clo, chi;                  /* least and largest offset             */
    int      hy_set;                    /* THE EMPTY RANGE: the largest offset  */
    int32_t  hy;                        /* >= 0 of a verify-YES core position   */
    uint8_t  wfloor;
    uint8_t  reads_table;
    /* the family row rendering it (wf_floor_arm, or E-find's wf_find_arm),
       its libc and include bounds (the text's own, wf_plan_class), and on
       E-find (D172 S3, wf_find_prepare): */
    const struct arm *row;
    uint8_t  libc;
    uint32_t includes;
    int      stop_ix;                   /* the stop's index in off[]            */
    uint8_t  stop_alone;                /* C-stop dropped it: B finds it, the
                                           test does not repeat it             */
    fd_form  pick;                      /* B: the FIND slot's pick, its row,  */
    const char *brow;
    /* what the define renders (the plan function, wf_plan_site): the
       frame's skeleton row, and its search (or the fused row rendering the
       triple whole), stream and check renderer rows (plan_frame.md §2.6) */
    const struct ren_skel_row   *skel;
    const struct ren_search_row *srch;
    const struct ren_fused_row  *fused;
    const struct ren_fn_row     *fnslot; /* the FUNCTION SLOT's row wrapping
                                           srch's find (walk-fn), or NULL: the
                                           find is written inline (window_ren.c
                                           ren_fn[], walk_vector.md §3.4.3)   */
    const struct ren_fn_row     *loopslot; /* THE LOOP SLOT's row over the
                                           function slot's walk (walk-loop,
                                           R-67): the whole candidate loop
                                           written as the use of
                                           `<UP>_MF<h>_WL`, or NULL: today's
                                           loop (window_ren.c ren_loop[],
                                           walk_loop.md §3)                */
    const struct ren_stream_row *strm;
    const struct ren_check_row  *chk;
    const mf_site *fsite;               /* B-fn: the plan as the offset-skip
                                           function's site and predicate       */
    int8_t   *grp;                      /* C-run's compare: a run term of
                                           `runs`, -1 a lone position          */
    uint8_t  text_first;                /* C-text: the test's run compares go
                                           before its other positions (0: the
                                           floor, or `no-text-first`)          */
    unsigned nrun;
    mf_pred *runs;                      /* the run compares' terms (runcmp.c),
                                           built at define only                */
    int32_t  hl;                        /* B-hors (D-hors's renderer): its
                                           probe offset and the shift table
                                           sh[] over its window                */
    int      hix;                       /* ... and the probed offset's entry in
                                           off[] (-1: none), stored once by
                                           b_hors_prepare for its head and its
                                           skip (review r72 SLOT-2)            */
    uint8_t  sh[256];
    int      skip;                      /* the entry E-find's search proved
                                           (its search row's `skip` column,
                                           wf_find_prepare), which the test
                                           drops; -1: none (the floor, B-fn) */
    unsigned nstr;                      /* THE STRETCH LIST, stored once at
                                           plan time (wf_stretches) and read  */
    struct wf_stretch *str;             /* by the define and the use, in
                                           entry order                       */
};
enum { WF_SPAN_HEAD = 64 };
#define WF_LOOP_ID "span-loop"
/* A legacy RUN term's positions: DERIVED, MF_MAX_TERM. legacy_ok admits at
 * most MF_MAX_TERM non-full plan positions and a grouped stretch holds only
 * spelled (so non-full) positions (run_bytes refuses any other), so no
 * stretch translate() writes is longer; the legacy rows keep this bound
 * whatever MF_WSPAN_POS is (r45_reply.md rev 4 §1). */
#define WF_LEGACY_POS MF_MAX_TERM
typedef struct {
    mf_site  site;
    uint8_t  run[MF_MAX_TERM][WF_LEGACY_POS];
    uint8_t  mask[MF_MAX_TERM][WF_LEGACY_POS];
} wf_legacy;
/* E-find's id: its Table E row's deny, its arm's name, its refusals. (D-hors's
 * deny, `window-skip`, is its T-FIND row's, finder.c.) */
#define WF_FIND_ID "window-search"

/* E-find's setup (wf_find_decide), computed ONCE per selection before Table
 * E walks, read by its predicate and its prepare: T-FIND and B's renderer
 * row over the plan's stop. */
typedef struct {
    int         holds;      /* E-find renders this plan                      */
    int         refused;    /* T-FIND refused its pick (Table S's ST-many):
                               E-find holds, and refuses the define          */
    int32_t     wlo, whi;   /* D-hors's window                               */
    fd_form     pick;       /* T-FIND's pick (the refused one too) and its
                               deciding row (or the refusal's name)          */
    const char *brow;
    const struct ren_search_row *srch;  /* its search renderer row, or       */
    const struct ren_fused_row  *fused; /* the fused row rendering it whole  */
    const struct ren_fn_row     *fnslot; /* the function slot's row over srch,
                                           or NULL (wf_plan.fnslot's source) */
    const struct ren_fn_row     *loopslot; /* the loop slot's row over it, or
                                           NULL (wf_plan.loopslot's source) */
    wf_legacy  *fn;         /* B-fn: the plan as the function's predicate    */
} wf_fx;
typedef struct wf_rc wf_rc;      /* the renderer's context (E-FIND's TEXT, below) */

/* THE V ROWS' BOUNDS, k (block_span.md §12): MEASURED by job 710 (rule
 * 6351bff3901e3955, Zen 4) and CANDIDATE until card C6 runs on every bench
 * box that runs V (D155 item 2). The window row's lower bound 16 is ALSO
 * the safety floor: below it no 16-byte block fits the stretch (§4.2), so a
 * re-measure may raise it, never lower it. */
enum { WF_VWIN_LO = 16, WF_VWIN_HI = 1000, WF_VSCAN_LO = 24, WF_VSCAN_HI = 64,
      WF_VBLK_MIN = 16 };
#define WF_SPAN_VECTOR_ID "span-vector"
typedef struct ren_skel_row {
    ren_key     k;
    int       (*expr)(wf_rc *rc, mf_sink *o, int want_value);  /* the statement expression */
    const char *order;
} ren_skel_row;
typedef struct ren_search_row {
    ren_key     k;
    uint8_t     libc;           /* its text calls memchr                     */
    const char *path;           /* the path id's suffix                      */
    void      (*prepare)(struct wf_plan *w, const wf_fx *fx);           /* or NULL */
    void      (*state)(wf_rc *rc, kb *b);                               /* or NULL */
    int       (*find)(wf_rc *rc, kb *b, const char *p, int32_t d);      /* or NULL */
    int       (*head)(wf_rc *rc, kb *b, const char *bound);
    const arm  *arm;            /* E-stmt: the composer's arm (NULL: E-find) */
    const char *basis;
    int       (*skip)(const struct wf_plan *w);  /* E-find: the entry its head
                                   proves, which the test drops (-1: none) */
    int       (*define)(mf_art *art, const wf_rc *rc, mf_sink *out);    /* or NULL:
                                   its file-scope text (B-walk-table's table) */
} ren_search_row;
typedef struct ren_stream_row {
    ren_key     k;
    uint8_t     libc;
    void      (*prepare)(struct wf_plan *w, const wf_fx *fx);           /* or NULL */
    void      (*state)(wf_rc *rc, kb *b);                               /* or NULL */
    void      (*next)(const wf_rc *rc, kb *b);                          /* or NULL */
    int       (*define)(mf_art *art, const wf_rc *rc, mf_sink *out);    /* or NULL */
    const char *basis;
} ren_stream_row;
typedef struct ren_check_row {
    ren_key     k;
    uint8_t     libc_runs;      /* its text calls libc iff the plan has a run
                                   compare (runcmp.c: the memcmp row, the
                                   words' memcpy loads)                     */
    int       (*test)(wf_rc *rc, kb *t, kb *cond, mf_sink *o);  /* or NULL */
    const char *basis;
} ren_check_row;
typedef struct ren_fused_row {
    ren_key     k;
    fd_form     search;         /* its declared search                       */
    uint8_t     stream;         /* its declared stream                       */
    uint8_t     libc;
    int       (*expr)(wf_rc *rc, mf_sink *o);
    int       (*define)(mf_art *art, uint32_t handle, const mf_hooks *h, const wf_rc *rc,
                        mf_sink *out);
    const char *basis;
} ren_fused_row;
/* THE FUNCTION SLOT's row (walk_vector.md §3.2 H3, §3.4.3; window_ren.c
 * ren_fn[], a kit_table walked AFTER the search row is chosen): it names the
 * chosen search row's find as one file-scope step (rev 4: a macro). `find`
 * writes the step's use in place of the search row's find, `define` the
 * step (after the search row's own file-scope text). Its libc, head and
 * skip are the search row's. THE LOOP SLOT's rows (ren_loop[], R-67,
 * walk_loop.md §2, §3; walked after the function slot) take the same type:
 * `find` writes the use of the loop macro in place of the whole candidate
 * loop, `define` the loop's file-scope text after the walk macro's. */
typedef struct ren_fn_row {
    const char *id;             /* the trace's row and FDROUTE's `fn=`       */
    const char *opt;            /* its options.def deny (`no-<opt>`)         */
    const gate_contract *ct;
    int       (*holds)(const void *x);
    int       (*find)(wf_rc *rc, kb *b);
    int       (*define)(mf_art *art, wf_rc *rc, mf_sink *out);
    const char *basis;
} ren_fn_row;
struct wf_rc {
    mf_art               *art;
    const struct wf_plan *w;
    const mf_hooks       *h;
    const char           *S, *N, *LO, *FL, *C, *F, *MISS;
    const char           *Q, *B, *SH;   /* E-find's: the memchr's result, the
                                           probed byte, the shift table      */
    const char           *K, *ST;       /* B-walk-table's own cursor and its
                                           stop table (R-62)                 */
    const char           *HA, *HB, *WA, *WB, *E; /* B-pair's two frontiers,
                                           their look-ahead widths and a
                                           look-ahead's end (kit.h ofs_pair) */
    const char           *FN;           /* B-fn's offset-skip function       */
    const char           *J;            /* a span loop's offset (wf_loop)     */
    const char           *VS;           /* a V stretch's selector, less its j  */
    const char           *WV;           /* the walk macro `<UP>_MF<h>_WV` (walk-fn) */
    const char           *WVF;          /* the walk function's stem `<H>wv`: its
                                           selector, `__body` and level helpers
                                           (walk-fn under a vector level, U3) */
    const char           *WT, *WL;      /* the loop slot's (walk-loop, R-67): the
                                           window test's macro and the loop's */
    const char           *P, *L;        /* ... and its gcc arm's pointer over the
                                           candidate and that pointer's limit */
    unsigned              wv_on, wv_lv; /* 1 and its level where wv_define wrote
                                           bracket B (walk-fn under a vector
                                           level): the loop slot then writes its
                                           one-arm WL pair (R-69 PLACE CLAUSE) */
    const mf_site        *site;         /* the site (its --memfn= words: the
                                           V level rows' denies, kit_walk)   */
    uint32_t              handle;       /* its handle (the V walk's trace)    */
    unsigned              used;     /* PARAM_* the text reads                  */
};

/* ---- THE FAMILY's NAMES: one section per defining file, each a name another
 * family file uses (window_split.md §4; C15: every one through MF_NS). ---- */

/* window_cands.c */
#define cands MF_NS(cands)
#define rd_core MF_NS(rd_core)
#define rd_set MF_NS(rd_set)
#define run_role MF_NS(run_role)
#define pinned_yes MF_NS(pinned_yes)
#define wf_extent MF_NS(wf_extent)
void cands(const mf_walt *alt, const uint32_t *rate, int price, wf_alt *m, wf_pos *store);
int rd_core(const wf_dec *d, const wf_pos *p);
const uint8_t *rd_set(const wf_dec *d, const wf_pos *p);
int run_role(const mf_wspan *sp);
int pinned_yes(const mf_wspan *sp);
unsigned wf_extent(const mf_walt *alt);

/* window_stop.c */
#define wf_a_choose MF_NS(wf_a_choose)
#define wf_a_path MF_NS(wf_a_path)
#define wf_a_is_model MF_NS(wf_a_is_model)
void wf_a_choose(const mf_art *art, const mf_site *s, int quiet, wf_dec *d, unsigned ai);
const char *wf_a_path(size_t arow);
int wf_a_is_model(size_t arow);

/* window_margin.c */
#define wf_m_choose MF_NS(wf_m_choose)
void wf_m_choose(wf_dec *d, const gate_in *in, const gate_tctx *tc);

/* window_verify.c */
#define c_plan MF_NS(c_plan)
#define in_plan MF_NS(in_plan)
#define member_opts MF_NS(member_opts)
#define sets_at MF_NS(sets_at)
void c_plan(wf_dec *d);
int in_plan(const wf_dec *d, int32_t off);
kit_run_opts member_opts(const wf_dec *d, const mf_wspan *r);
const uint8_t *sets_at(const void *src, unsigned j, uint8_t buf[32]);

/* window_decide.c */
#define decide MF_NS(decide)
#define reply_of MF_NS(reply_of)
#define rows_hold MF_NS(rows_hold)
int decide(const mf_art *art, const mf_site *s, int quiet, mf_arena *al, wf_dec *d);
void reply_of(const wf_dec *d, mf_wreply *out, const mf_rows *rows);
int rows_hold(const wf_dec *d, const mf_rows *rows, int framed);

/* window_plan.c */
#define offer_at MF_NS(offer_at)
#define plan_of MF_NS(plan_of)
uint32_t offer_at(const mf_walt *al, int32_t off, const uint8_t set[32]);
int plan_of(const wf_dec *d, const mf_hooks *def, mf_arena *al, struct wf_plan *w);

/* window_legacy.c */
#define legacy_ok MF_NS(legacy_ok)
#define run_bytes MF_NS(run_bytes)
#define run_rank MF_NS(run_rank)
#define translate MF_NS(translate)
int legacy_ok(const wf_dec *d, const struct wf_plan *w, unsigned *eb);
int run_bytes(const mf_art *art, kit_pos_at *at, const void *src, unsigned from,
                     unsigned to, uint8_t *run, uint8_t *mask, int *exact);
int run_rank(const mf_art *art, kit_run_opts o, const uint32_t *rate,
                    const uint8_t *sets, unsigned n, mf_pred *p);
void translate(const wf_dec *d, const struct wf_plan *w, unsigned eb, wf_legacy *L);

/* window_frame.c */
#define wf_plan_site MF_NS(wf_plan_site)
int wf_plan_site(const mf_art *art, mf_arena *al, const mf_site *s,
                        const mf_hooks *def, unsigned gphases, int quiet, wf_dec *d,
                        struct wf_plan *w, wf_legacy *L, wf_fx *fx, size_t *erow,
                        const char **why);

/* window_ren.c */
#define wf_arm_pick MF_NS(wf_arm_pick)
#define wf_find_decide MF_NS(wf_find_decide)
#define wf_ren_pieces MF_NS(wf_ren_pieces)
#define wf_ren_check MF_NS(wf_ren_check)
#define wf_legacy_stream MF_NS(wf_legacy_stream)
fd_form wf_arm_pick(const arm *a);
int wf_find_decide(const mf_art *art, mf_arena *al, const wf_dec *d,
                          const struct wf_plan *w, const mf_hooks *def, int quiet, wf_fx *fx);
const char *wf_ren_pieces(struct wf_plan *w, wf_frame_row f, const ren_fused_row *fu, fd_form search);
const char *wf_ren_check(void);
unsigned wf_legacy_stream(wf_frame_row f);

/* window_span.c */
#define wf_stretches MF_NS(wf_stretches)
#define wf_span_render MF_NS(wf_span_render)
#define wf_span_define MF_NS(wf_span_define)
#define wf_span_check MF_NS(wf_span_check)
int wf_stretches(mf_arena *al, const wf_dec *d, struct wf_plan *w, unsigned gphases,
                        int quiet);
int wf_span_render(wf_rc *rc, kb *t, const struct wf_stretch *st);
int wf_span_define(wf_rc *rc, const struct wf_stretch *st, mf_sink *out);
const char *wf_span_check(void);

/* window_efind.c */
#define b_hors_prepare MF_NS(b_hors_prepare)
#define hors_window MF_NS(hors_window)
#define s_shift_prepare MF_NS(s_shift_prepare)
#define pieces_libc MF_NS(pieces_libc)
#define wf_find_prepare MF_NS(wf_find_prepare)
void b_hors_prepare(struct wf_plan *w, const wf_fx *fx);
int hors_window(const wf_dec *d, int32_t *lo, int32_t *hi);
void s_shift_prepare(struct wf_plan *w, const wf_fx *fx);
uint8_t pieces_libc(const struct wf_plan *w);
int wf_find_prepare(mf_arena *al, const wf_dec *d, struct wf_plan *w,
                           const wf_fx *fx, int build, unsigned gphases);

/* window_text.c */
#define resume_next MF_NS(resume_next)
#define wf_bound MF_NS(wf_bound)
#define wf_cand MF_NS(wf_cand)
#define wf_close MF_NS(wf_close)
#define wf_frame MF_NS(wf_frame)
#define wf_lower MF_NS(wf_lower)
#define wf_member MF_NS(wf_member)
#define wf_member_of MF_NS(wf_member_of)
#define wf_need MF_NS(wf_need)
#define wf_open MF_NS(wf_open)
#define wf_pos_test MF_NS(wf_pos_test)
#define wf_put MF_NS(wf_put)
#define wf_rc_init MF_NS(wf_rc_init)
#define wf_span_h MF_NS(wf_span_h)
void resume_next(const wf_rc *rc, kb *b);
void wf_bound(const wf_rc *rc, kb *cond);
void wf_cand(const wf_rc *rc, kb *e);
void wf_close(const wf_rc *rc, kb *e, int want_value);
int wf_frame(wf_rc *rc, const mf_site *s, const char *who,
                    int (*expr)(wf_rc *rc, mf_sink *o, int want_value), mf_sink *o);
int wf_lower(wf_rc *rc, kb *t);
int wf_member(wf_rc *rc, kb *b, unsigned i);
int wf_member_of(wf_rc *rc, kb *b, unsigned i, const char *bx);
int wf_need(mf_art *art, const mf_hooks *h, const site_rec *r);
void wf_open(const wf_rc *rc, kb *e, int s, int fl);
int wf_pos_test(wf_rc *rc, kb *t, unsigned i);
int wf_put(mf_art *art, mf_sink *o, kb *b);
void wf_rc_init(wf_rc *rc, mf_art *art, uint32_t handle, const mf_hooks *h);
int wf_span_h(wf_rc *rc, kb *t, const struct wf_stretch *st);

/* window_test.c */
#define c_find_test MF_NS(c_find_test)
#define c_floor_test MF_NS(c_floor_test)
#define wf_test_is_true MF_NS(wf_test_is_true)
int c_find_test(wf_rc *rc, kb *t, kb *cond, mf_sink *o);
int c_floor_test(wf_rc *rc, kb *t, kb *cond, mf_sink *o);
int wf_test_is_true(const struct wf_plan *w);

/* window_floor.c */
#define wf_floor_ct MF_NS(wf_floor_ct)
#define wf_floor_expr MF_NS(wf_floor_expr)
extern const gate_contract wf_floor_ct;
int wf_floor_expr(wf_rc *rc, mf_sink *o, int want_value);

/* window_find.c */
#define b_fn_define MF_NS(b_fn_define)
#define b_pair_state MF_NS(b_pair_state)
#define d_hors_define MF_NS(d_hors_define)
#define d_hors_head MF_NS(d_hors_head)
#define d_hors_next MF_NS(d_hors_next)
#define find_head MF_NS(find_head)
#define hors_skip MF_NS(hors_skip)
#define stop_skip MF_NS(stop_skip)
#define wf_b_memchr MF_NS(wf_b_memchr)
#define wf_b_pair MF_NS(wf_b_pair)
#define wf_b_walk MF_NS(wf_b_walk)
#define wf_b_walk_table MF_NS(wf_b_walk_table)
#define b_walk_table_define MF_NS(b_walk_table_define)
#define wf_family_applies MF_NS(wf_family_applies)
#define wf_find_ct MF_NS(wf_find_ct)
#define wf_find_expr MF_NS(wf_find_expr)
#define wf_find_fn MF_NS(wf_find_fn)
#define wf_fn_call MF_NS(wf_fn_call)
#define wf_fn_define MF_NS(wf_fn_define)
#define wf_fn_ct MF_NS(wf_fn_ct)
#define wf_loop_call MF_NS(wf_loop_call)
#define wf_loop_define MF_NS(wf_loop_define)
#define wf_loop_ct MF_NS(wf_loop_ct)
int b_fn_define(mf_art *art, uint32_t handle, const mf_hooks *h, const wf_rc *rc,
                       mf_sink *out);
void b_pair_state(wf_rc *rc, kb *b);
int d_hors_define(mf_art *art, const wf_rc *rc, mf_sink *out);
int d_hors_head(wf_rc *rc, kb *b, const char *bound);
void d_hors_next(const wf_rc *rc, kb *b);
int find_head(wf_rc *rc, kb *b, const char *bound);
int hors_skip(const struct wf_plan *w);
int stop_skip(const struct wf_plan *w);
int wf_b_memchr(wf_rc *rc, kb *b, const char *p, int32_t d);
int wf_b_pair(wf_rc *rc, kb *b, const char *p, int32_t d);
int wf_b_walk(wf_rc *rc, kb *b, const char *p, int32_t d);
int wf_b_walk_table(wf_rc *rc, kb *b, const char *p, int32_t d);
int b_walk_table_define(mf_art *art, const wf_rc *rc, mf_sink *out);
int wf_family_applies(const mf_site *s, const mf_hooks *def);
extern const gate_contract wf_find_ct;
int wf_find_expr(wf_rc *rc, mf_sink *o, int want_value);
int wf_find_fn(wf_rc *rc, mf_sink *o);
/* THE WALK FORM's level rows' walk input (walk_vector.md §3.2 H2 "The
 * typed input", R-64 U3; window_find.c wv_table): `lv` first (the site, the
 * slot row it sits over, `walk-fn`, and the define sink's brackets), the
 * site's rc (its names, offset and stop set), and the stop set's facts the
 * rows' COVERS tests read: its distinct members (k <= 3 kept), its maximal
 * ranges (true count; at most WF_WV_RMAX kept) and its 256-bit bitmap. */
enum { WF_WV_EQ = 3, WF_WV_RMAX = 4 };
typedef struct wf_wvin {
    mf_lvin      lv;
    wf_rc       *rc;
    long long    d;
    unsigned     k, nr;
    uint8_t      m[WF_WV_EQ];
    uint8_t      lo[WF_WV_RMAX], hi[WF_WV_RMAX];
    uint8_t      bm[32];
} wf_wvin;
int wf_fn_call(wf_rc *rc, kb *b);
int wf_fn_define(mf_art *art, wf_rc *rc, mf_sink *out);
extern const gate_contract wf_fn_ct;
int wf_loop_call(wf_rc *rc, kb *b);
int wf_loop_define(mf_art *art, wf_rc *rc, mf_sink *out);
extern const gate_contract wf_loop_ct;

/* window_vform.c */
#define wf_span_v MF_NS(wf_span_v)
#define wf_span_v_define MF_NS(wf_span_v_define)
int wf_span_v(wf_rc *rc, kb *t, const struct wf_stretch *st);
int wf_span_v_define(wf_rc *rc, const struct wf_stretch *st, mf_sink *out);
/* the membership writers the walk form's level bodies share with V (H5) */
#define vs_nib_ops    MF_NS(vs_nib_ops)
#define vs_tbl_ops    MF_NS(vs_tbl_ops)
extern const kit_ops vs_nib_ops, vs_tbl_ops;   /* their op lists, published (r424 EMIT-1) */
#define vs_nib_member MF_NS(vs_nib_member)
#define vs_tbl_member MF_NS(vs_tbl_member)
#define vs_tbl_setup  MF_NS(vs_tbl_setup)
int vs_nib_member(mf_sink *o, mf_art *art, const char *const *c, unsigned b,
                  const uint8_t bm[32], const char *ind, const char *addr, const char **m);
int vs_tbl_member(mf_sink *o, mf_art *art, const char *const *c, const char *tn,
                  const char *bn, const char *ind, const char *addr, const char **m);
void vs_tbl_setup(kb *t, const char *const *c, const char *mn, const uint8_t bm[32]);

/* window_floor.c, window_find.c: the two family arms (Table E's E-generic and
 * E-find rows); no kit file outside the family names them (W13). */
#define wf_floor_arm    MF_NS(wf_floor_arm)
#define wf_find_arm     MF_NS(wf_find_arm)
extern const arm wf_floor_arm;
extern const arm wf_find_arm;

#endif

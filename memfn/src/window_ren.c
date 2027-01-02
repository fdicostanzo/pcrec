/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_ren.c — THE TRIPLE's renderer tables (plan_frame.md §2.5): skeleton, search, stream, check, fused, the support table and Table S, with their searchers (ren_find and the kit.h entries).
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- THE TRIPLE: search, candidate stream, check (plan_frame.md §2.5) -----
 *
 * A site's find-then-verify plan is three pieces, each answered by its own
 * FACT table, and composed:
 *   SEARCH  where the next candidate is: T-FIND's pick (fd_find, the one
 *           walk, finder.c), or a fused row's declared search;
 *   STREAM  how the text moves past a candidate the check rejects (kit.h's
 *           WF_ST_*): THE SUPPORT TABLE (which streams each built search
 *           feeds) and TABLE S (ONE rule over them and the frame's streams);
 *   CHECK   whether a candidate matches: T-VERIFY's plan (Table C).
 * Their C spellings are THE RENDERER TABLES, Table B split (§2.6): the
 * frame's SKELETON row writes the loop, its SEARCH, STREAM and CHECK rows
 * the pieces, inline but for the one the FUNCTION SLOT names (ren_fn[]: a
 * WALK's find, written as the use of a file-scope macro whose body is that
 * find, walk_vector.md §0, §3.4), and a FUSED row renders a whole triple as one piece
 * (B-fn, the offset-skip function). Every renderer table is a plain
 * first-match array read through ONE accessor, ren_find (no REACH record:
 * byte identity and the sabotage rows show their reach), but the function
 * slot, a kit_table on the kit's one walk (its stated exception, below). No
 * pair of pieces is special-cased. */

/* A renderer row opens with its ren_key (kit.h). The three key spaces are
 * disjoint bits: a pick's (REN_PICK, bits 1..FF_MFIND: FF_UNSTATED, a
 * refusal's pick, keys nothing), a stream's (WF_ST_*, on stream rows) and
 * REN_FRAME, a bit no pick or stream takes. */
#define REN_FRAME   (1u << 31)          /* a row keyed by its frame alone      */
#define REN_PICK(f) (1u << (f))         /* a search's key: its T-FIND pick     */
#define REN_ROWS(t) (t), sizeof (t) / sizeof *(t), sizeof *(t)
_Static_assert(FF__COUNT <= 31 && WF_ST_SHIFT < REN_FRAME, "the renderer key spaces are disjoint");

/* The key a lookup by T-FIND pick `f` asks: none for FF_UNSTATED (a refusal
 * leaves it), so no row renders a refused decision. */
static uint32_t ren_pick(fd_form f)
{
    return f == FF_UNSTATED ? 0 : REN_PICK(f);
}

/* THE ONE ACCESSOR of every renderer table (§2.4): the first of
 * the `n` rows at `rows` (each `size` bytes, opening with its ren_key) on
 * frame `f` that serves `key` and whose predicate holds over `x`; NULL where
 * none does (the frame has no row for the piece: its caller refuses).
 * The stated exceptions beside it (W11, r98 R26): wf_legacy_stream reads ONE
 * named row by index and wf_arm_pick matches by arm identity, not by key;
 * neither can go through it and stay byte-identical. And ren_fn[], the
 * function slot (walk_vector.md §3.4.3, r396 AGG-4 (a)), is a kit_table
 * walked by kit_walk, as wfS is, so its deny, gate and trace are the walk's:
 * a slot over a chosen row, not a first-match row by key. */
static const void *ren_find(const void *rows, size_t n, size_t size, wf_frame_row f, uint32_t key,
                            const void *x)
{
    for (size_t i = 0; i < n; i++) {
        const ren_key *k = (const void *)((const char *)rows + i * size);
        if (k->frame == f && (k->keys & key) && (!k->holds || k->holds(x))) return k;
    }
    return NULL;
}

/* The pieces' C spellings (E-FIND's TEXT is window_find.c, the floor's window_floor.c). */

/* The selection's context an E-find renderer row's predicate reads over
 * the PLAN: the decision, the plan, the define's hooks, and B-fn's
 * translation. */
typedef struct {
    const wf_dec         *d;
    const struct wf_plan *w;
    const mf_hooks       *def;
    wf_legacy            *fn;       /* B-fn's translation, where it holds    */
} wf_bx;

/* THE ONE CONTEXT every predicate of the search and fused tables reads
 * (walk_table.md "How the frame's rows come to take a predicate"): the site,
 * and the plan's context `b`, NULL where only the site is known (the
 * renderable set, wf_renders, asks before any plan exists). A predicate over
 * the plan answers 0 without one; the row with the same keys word and none
 * below it (wf_ren_check) then renders the pick, so the two askers agree on
 * whether it is renderable. */
typedef struct {
    const mf_site *s;
    const wf_bx   *b;
} ren_x;

/* B-fn, over a PAIR pick (its key): the plan IS the offset-skip function's
 * predicate (legacy_ok with no range end beyond the terms; one RUN term
 * holding the stop's cube, ofs_fn_serves: the function's BODY walk takes
 * it), AND that walk takes fn-pair: the FIND slot's pick and the BODY
 * slot's agree, so B-fn never renders another method under PAIR's name
 * (where they would not, B-pair renders the pick). Then fn-pair renders
 * it, the SIMD rows over fn-pair with it (D155: a SIMD-on artifact adds
 * only guarded rungs over the SIMD-off text, so PAIR's SIMD-off text is the
 * function's at every layer). */
static int b_fn_holds(const void *x)
{
    const wf_bx *b = ((const ren_x *)x)->b;
    unsigned eb;
    if (!b) return 0;
    if (!legacy_ok(b->d, b->w, &eb) || eb) return 0;
    translate(b->d, b->w, 0, b->fn);
    const mf_pred *p = &b->fn->site.pred;
    int k, lo, hi;
    fd_form body;
    if (p->plan_hint == MF_NO_PRED) return 0;
    ofs_fn_scan(p, &k, &lo, &hi);
    return hi >= 0 && ofs_fn_serves(b->d->art, &b->fn->site, b->def, p, &body) &&
           body == FF_PAIR;
}

/* THE SKELETON ROWS (§2.6.0): the loop's SHAPE is the frame's, one row per
 * composing frame, each stating its text order and, where it differs, its
 * render order. E-stmt has none: its PF arm's
 * text is a search, and the loop is the caller's. A fused row keeps its own
 * text whole inside E-find's expression. */
enum { RK_FIND, RK_GENERIC, RK_N };
static const ren_skel_row ren_skel[] = {
    [RK_FIND]    = { { E_FIND, REN_FRAME, "E-find", NULL }, wf_find_expr,
                     "text and render: open; cand; the search's, then the stream's loop state; RAISE; "
                     "for (;;) { HEAD if TEST { F = 1; break; } NEXT; } close" },
    [RK_GENERIC] = { { E_GENERIC, REN_FRAME, "E-generic", NULL }, wf_floor_expr,
                     "text: open; cand; for (; BOUND; NEXT) if TEST { F = 1; break; } close; render: "
                     "the CHECK first (its test writes the bound and sets the hooks open reads), then "
                     "open, cand, the for header, NEXT" },
};
_Static_assert(sizeof ren_skel / sizeof *ren_skel == RK_N, "every skeleton row is declared");

/* THE SEARCH RENDERER TABLE (§2.4, §2.6.1), keyed (T-FRAME row, pick): each
 * row renders the pick it names. A pick no row names (an unbuilt form: V1,
 * W64, A3, NONE; on E-stmt PAIR and HORS) has no search text on that frame,
 * and the frame's RENDERABLE SET (wf_renders, T-FIND's gate) lacks it.
 * Columns by frame: an E-find row states `libc` (its text calls memchr),
 * `path`, `prepare`, its LOOP STATE (written before the frame's RAISE) and
 * its `find` and HEAD (the loop's head: the find and the bound, or D-hors's
 * bound and probe), its `skip` (the entry the head proves, a plan fact
 * wf_find_prepare stores) and its `define` (its file-scope text, or NULL);
 * a predicate over the plan only where a row with the same keys word and
 * none lies below it (wf_tables_check, which also refuses a head or skip hole): so
 * B-walk-table, first of WALK's two rows, renders WALK where its predicate
 * holds and B-walk everywhere else. An E-stmt row is
 * the composer's (compose.c select_arm): it states only its ARM, which
 * renders the pick and states its own libc and includes (its contract),
 * keyed also by the site's `end_back` (its predicate, over the site); its id
 * is FDROUTE's `ren=`. A RUN span 0 takes the composer's walk with no
 * deciding row. Register row 38 (docs/dev/guide/architecture.md: `ren_fused`
 * replaced by the table it second-guesses) FIRED with B-walk-table, the
 * next row added to these tables, and is DEFERRED to R-64 U3's design,
 * which disposes of it (review r397 STRUCT-1). */
static int stmt_end0_holds(const void *x) { return !((const ren_x *)x)->s->end_back; }
static int stmt_end1_holds(const void *x) { return !!((const ren_x *)x)->s->end_back; }

/* B-walk-table's floor: the written compares of the stop's test
 * (kit_set_cmps) at and above which the table form renders the walk.
 * MEASURED (D149): the loopmend rule (loopmend_rule.md,
 * amendment 1), gcc 15.2 on Zen 4 deciding, its verdict LAND AT 6 of
 * 2026-12-27 (loopmend_evidence/x86_verdict.txt), clang there and gcc and
 * clang on the Mac (arm64) with no veto; regime: throughput and short calls,
 * stops rare to one byte in two. 3 to 5 keep B-walk's text. */
enum { WF_WALK_TABLE_CMPS = 6 };

/* B-walk-table (R-62): the plan's stop has no offered table (an offer keeps
 * B-walk's C-table text), its test writes WF_WALK_TABLE_CMPS compares or
 * more, and `byte-table` is not denied. 0 over the site alone. */
static int walk_table_holds(const void *x)
{
    const wf_bx *b = ((const ren_x *)x)->b;
    if (!b) return 0;
    const struct wf_plan *w = b->w;
    return !w->table[w->stop_ix] && kit_set_cmps(w->set[w->stop_ix]) >= WF_WALK_TABLE_CMPS &&
           !kit_opt_denied(((const ren_x *)x)->s->opts, "byte-table");
}
enum { RB_PAIR, RB_MEMCHR, RB_WALK_TABLE, RB_WALK, RB_HORS, RB_ST_MEMCHR, RB_ST_MEMCHR_B, RB_ST_BACK, RB_ST_WALK,
       RB_ST_WALK_B, RB_N };
static const ren_search_row ren_search[] = {
    [RB_PAIR]   = { { E_FIND, REN_PICK(FF_PAIR), "B-pair", NULL }, 1, "", NULL, b_pair_state,
                    wf_b_pair, find_head, NULL,
                    "PAIR elsewhere (any two bytes, a cube outside a run term included): "
                    "fn-pair's two memchr streams (ofs_pair_text) at the stop's offset", stop_skip },
    [RB_MEMCHR] = { { E_FIND, REN_PICK(FF_LIBC) | REN_PICK(FF_LIBC_BACK), "B-memchr", NULL }, 1, "",
                    NULL, NULL, wf_b_memchr, find_head, NULL,
                    "LIBC (D1) or LIBC_BACK (D1c): memchr for the stop's byte, a stop below "
                    "the candidate raising C first", stop_skip },
    [RB_WALK_TABLE] = { { E_FIND, REN_PICK(FF_WALK), "B-walk-table", walk_table_holds }, 0, "", NULL,
                    NULL, wf_b_walk_table, find_head, NULL,
                    "WALK where the stop has no offered table and its test writes 6 compares or more "
                    "(WF_WALK_TABLE_CMPS): B-walk on its own cursor over a 256-byte table of the "
                    "stop's set at file scope. MEASURED: the loopmend rule's verdict LAND AT 6, "
                    "2026-12-27 (R-62)", stop_skip, b_walk_table_define },
    [RB_WALK]   = { { E_FIND, REN_PICK(FF_WALK), "B-walk", NULL }, 0, "", NULL, NULL,
                    wf_b_walk, find_head, NULL,
                    "WALK (R7w, D1w): C advanced while the stop's byte is outside its set "
                    "(C-table or C-own)", stop_skip },
    [RB_HORS]   = { { E_FIND, REN_PICK(FF_HORS), "B-hors", NULL }, 0, "+hors", b_hors_prepare, NULL,
                    NULL, d_hors_head, NULL,
                    "HORS (D-hors): no find; the bound, then the probe of the window's last "
                    "position (its miss resumes by the stream's text)", hors_skip },
    [RB_ST_MEMCHR]   = { .k = { E_STMT, REN_PICK(FF_LIBC), "pf_memchr", stmt_end0_holds },
                         .arm = &pf_memchr_arm, .basis = "LIBC: the memchr row" },
    [RB_ST_MEMCHR_B] = { .k = { E_STMT, REN_PICK(FF_LIBC), "pf_memchr_bounded", stmt_end1_holds },
                         .arm = &pf_memchr_bounded_arm, .basis = "LIBC, end_back 1: the bounded memchr row" },
    [RB_ST_BACK]     = { .k = { E_STMT, REN_PICK(FF_LIBC_BACK), "pf_memchr_back", NULL },
                         .arm = &pf_memchr_back_arm, .basis = "LIBC_BACK: the memchr below the candidate" },
    [RB_ST_WALK]     = { .k = { E_STMT, REN_PICK(FF_WALK), "pf_walk", stmt_end0_holds },
                         .arm = &pf_walk_arm, .basis = "WALK: the walk" },
    [RB_ST_WALK_B]   = { .k = { E_STMT, REN_PICK(FF_WALK), "pf_walk_bounded", stmt_end1_holds },
                         .arm = &pf_walk_bounded_arm, .basis = "WALK, end_back 1: the bounded walk" },
};
_Static_assert(sizeof ren_search / sizeof *ren_search == RB_N, "every search renderer row is declared");

/* THE STREAM RENDERER TABLE (§2.6.2), keyed (T-FRAME row, stream), ONE row
 * per (frame, stream) (E-find's and E-generic's S-restart are two rows
 * sharing one text). NEXT is the resume after a rejection; S-caller has
 * none (the caller's loop restarts), and is read as E-stmt's stream by
 * Table S (and by 3.0b's reply, plan_frame.md §4.1). The loop-state slot is
 * empty on every row today (a MASK row's `m` will use it, §2.5.5). */
enum { RS_FIND_RESTART, RS_GENERIC_RESTART, RS_SHIFT, RS_CALLER, RS_N };
static const ren_stream_row ren_stream[] = {
    [RS_FIND_RESTART]    = { { E_FIND, WF_ST_RESTART, "S-restart", NULL }, 0, NULL, NULL, resume_next, NULL, "C + 1" },
    [RS_GENERIC_RESTART] = { { E_GENERIC, WF_ST_RESTART, "S-restart", NULL }, 0, NULL, NULL, resume_next, NULL, "C + 1, in the for header" },
    [RS_SHIFT]           = { { E_FIND, WF_ST_SHIFT, "S-shift", NULL }, 0, s_shift_prepare, NULL, d_hors_next,
                             d_hors_define,
                             "C += SH[B], at the rejection and inside the search head's probe miss; "
                             "the 256-byte table at file scope" },
    [RS_CALLER]          = { { E_STMT, WF_ST_RESTART, "S-caller", NULL }, 0, NULL, NULL, NULL, NULL,
                             "no text: the caller's NEXT loop restarts at c + 1" },
};
_Static_assert(sizeof ren_stream / sizeof *ren_stream == RS_N, "every stream renderer row is declared");

/* THE CHECK RENDERER ROWS (§2.6.2): one per composing frame (E-find,
 * E-generic), keyed by frame alone (a second check spelling, vrun's
 * mask-trimmed compare, is its second row when it is re-expressed). E-stmt
 * has none: pcrec checks, and nothing renders or reads a check there. Both
 * rows' `libc_runs` are read by the pieces' libc union (pieces_libc). */
enum { RC_FIND, RC_FLOOR, RC_N };
static const ren_check_row ren_check[] = {
    [RC_FIND]   = { { E_FIND, REN_FRAME, "C-find", NULL }, 1, c_find_test,
                    "wf_test_to less the position the search proved (C-stop's, or the probe's)" },
    [RC_FLOOR]  = { { E_GENERIC, REN_FRAME, "C-floor", NULL }, 0, c_floor_test,
                    "wf_test, which also writes the bound into the for header" },
};
_Static_assert(sizeof ren_check / sizeof *ren_check == RC_N, "every check renderer row is declared");

/* THE FUSED ROWS (§2.6.3): a renderer of the WHOLE triple as one piece,
 * matched FIRST, with its declared search and stream (the facts it
 * implements; Table S holds the stream to the search's support). Its key is
 * REN_PICK of its declared search (wf_tables_check), the one statement of
 * the pick its predicate serves. B-fn's reconciliation with fn_rows' BODY is
 * KEPT (span_pick §The tables, T-FRAME). B-fn is reachable only because
 * B-pair's (E-find, PAIR) search row makes PAIR renderable on E-find. */
enum { RF_FN, RF_N };
static const ren_fused_row ren_fused[] = {
    [RF_FN] = { { E_FIND, REN_PICK(FF_PAIR), "B-fn", b_fn_holds }, FF_PAIR, WF_ST_RESTART, 1,
                wf_find_fn, b_fn_define,
                "PAIR, the plan the offset-skip function's predicate: fn_rows[] BODY "
                "fn-pair and its PREFIX SIMD rows (vrun) under -fmemfn-simd" },
};
_Static_assert(sizeof ren_fused / sizeof *ren_fused == RF_N, "every fused row is declared");

/* THE SUPPORT TABLE (§2.5.2): which streams each BUILT search feeds, each
 * row's basis naming the SOURCE of its cell. Its pin is
 * tests/memfn/stream_support.tsv (rows_check.py §S, against `arm_fixtures
 * --streams`' print of this table; a RULING row's quote is read from an
 * allowed ledger file); the LIBC rows' pin cells are the line "libc memchr
 * supplies only one-shot", a line of the kit's notice that D190
 * (docs/dev/decisions.md) files among the owner's decision, written by the
 * kit and not the owner's words. The unbuilt picks (V1, W64, A3, NONE) have
 * no row: they feed no stream, so no frame renders them. */
static const wf_support_row wf_support[] = {
    { "LIBC",      FF_LIBC,      WF_ST_RESTART,
      "RULING (D190, kit-stated line): \"libc memchr supplies only one-shot\" (the kit's "
      "notice, memfn/docs/responses.md, lane/memfn-k1107 067aca4df)" },
    { "LIBC_BACK", FF_LIBC_BACK, WF_ST_RESTART,
      "RULING TEXT, the same (memchr below the candidate, pf_memchr_back)" },
    { "WALK",      FF_WALK,      WF_ST_RESTART,
      "DERIVED: a byte loop stops at one position (B-walk's and the PF walks' text resumes "
      "C++ and declares no mask)" },
    { "PAIR",      FF_PAIR,      WF_ST_RESTART,
      "DERIVED: the frontiers are the search's own state, declared before the loop and "
      "kept across restarts; the restart is still c + 1" },
    { "HORS",      FF_HORS,      WF_ST_SHIFT,
      "DERIVED: the shift table over the window is its stream (_sh[256] iff HORS)" },
    { "floor",     WF_NO_SEARCH, WF_ST_RESTART,
      "DERIVED: the floor tests each position in turn (wf_floor_expr's C++)" },
};

/* The support table (kit.h). */
const wf_support_row *wf_support_rows(size_t *n)
{
    *n = sizeof wf_support / sizeof *wf_support;
    return wf_support;
}

/* TABLE S, the stream pick (§2.5.3): ONE rule over S = support(search)
 * INTERSECT streams(frame), first match on S's size. It reads no
 * measurement and no price. Every built search feeds one stream, so ST-one
 * answers every built (search, frame), today's selection reproduced (HORS
 * -> SHIFT on E-find; every other pick, and the floor -> RESTART). ST-none:
 * the pick is not renderable on the frame. ST-many is REFUSED until a row
 * with evidence exists (D186: which stream is a choice change; trigger: the
 * first search with two streams on one frame). A refusing row's `why` is
 * its refusal's ONE text, on every frame that raises it. */
static int st_one_holds(unsigned n)  { return n == 1; }
static int st_none_holds(unsigned n) { return n == 0; }
static int st_many_holds(unsigned n) { return n >= 2; }
enum { ST_ONE, ST_NONE, ST_MANY, ST_N };
static const struct {
    const char *row;
    int (*holds)(unsigned n);
    const char *why;            /* its refusal, or NULL: it renders          */
} wf_srows[] = {
    [ST_ONE]  = { "ST-one",  st_one_holds, NULL },
    [ST_NONE] = { "ST-none", st_none_holds,
                  "Table S answers ST-none for its search: the frame renders no stream the "
                  "search feeds" },
    [ST_MANY] = { "ST-many", st_many_holds,
                  "Table S answers ST-many for its search: two streams or more, REFUSED until a "
                  "row with evidence exists (D186)" },
};
_Static_assert(sizeof wf_srows / sizeof *wf_srows == ST_N, "every Table S row is declared");

/* Table S's row for `search` on frame `f`, and in *stream S, the streams
 * both admit: the frame's are its stream renderer rows' (fused row `fu`'s
 * declared stream where one renders the triple whole). */
static size_t table_s(fd_form search, wf_frame_row f, const ren_fused_row *fu, uint8_t *stream)
{
    uint8_t sup = 0, fs = fu ? fu->stream : 0;
    for (size_t i = 0; i < sizeof wf_support / sizeof *wf_support; i++)
        if (wf_support[i].pick == search) { sup = wf_support[i].streams; break; }
    for (unsigned b = WF_ST_RESTART; !fu && b <= WF_ST_SHIFT; b <<= 1)
        if (ren_find(REN_ROWS(ren_stream), f, b, NULL)) fs |= (uint8_t)b;
    *stream = sup & fs;
    size_t r = 0;
    while (r < ST_N && !wf_srows[r].holds((unsigned)__builtin_popcount(*stream))) r++;
    return r;
}

/* THE RENDERABLE SET (kit.h; §2.4): frame `f` renders `pick` for site `s`
 * iff a search renderer row there names it (the predicate of an E-stmt row
 * reads the site; an E-find row has none) and Table S answers ST-one;
 * MANY where it answers ST-many. */
wf_renderable wf_renders(wf_frame_row f, fd_form pick, const mf_site *s)
{
    uint8_t st;
    const ren_x x = { s, NULL };
    if (!ren_find(REN_ROWS(ren_search), f, ren_pick(pick), &x)) return WF_RENDERS_NOT;
    size_t r = table_s(pick, f, NULL, &st);
    return r == ST_ONE ? WF_RENDERS_ONE : r == ST_MANY ? WF_RENDERS_MANY : WF_RENDERS_NOT;
}

/* Table S's ST-many refusal text (kit.h). */
const char *wf_stream_refusal(void)
{
    return wf_srows[ST_MANY].why;
}

/* The composer's search renderer row for `pick` (kit.h): its E-stmt row. */
const ren_key *wf_stmt_row(const mf_site *s, fd_form pick)
{
    const ren_x x = { s, NULL };
    const ren_search_row *r = ren_find(REN_ROWS(ren_search), E_STMT, ren_pick(pick), &x);
    return r ? &r->k : NULL;
}

/* The arm of search renderer row `k` (kit.h; `k` opens its row). */
const arm *wf_ren_arm(const ren_key *k)
{
    return ((const ren_search_row *)(const void *)k)->arm;
}


/* THE COMPOSING FRAME's PIECES (§2.5.4) for frame `f` into `w`: its
 * skeleton row; where Table S answers ST-one for `search` (fused row `fu`
 * none), its stream and check rows. Table S's refusal text, or NULL. */
const char *wf_ren_pieces(struct wf_plan *w, wf_frame_row f, const ren_fused_row *fu,
                          fd_form search)
{
    uint8_t st;
    size_t sr = table_s(search, f, fu, &st);
    w->skel = ren_find(REN_ROWS(ren_skel), f, REN_FRAME, NULL);
    if (sr == ST_ONE && !fu) {
        w->strm = ren_find(REN_ROWS(ren_stream), f, st, NULL);
        w->chk = ren_find(REN_ROWS(ren_check), f, REN_FRAME, NULL);
    }
    return wf_srows[sr].why;
}

/* 1 iff a row below search row `i` has its frame, the same keys word
 * (equal, not merely overlapping as ren_find matches: the stricter test
 * fails closed) and no predicate: the row that renders the pick wherever
 * i's predicate fails. */
static int unconditioned_below(size_t i)
{
    for (size_t j = i + 1; j < RB_N; j++)
        if (ren_search[j].k.frame == ren_search[i].k.frame &&
            ren_search[j].k.keys == ren_search[i].k.keys && !ren_search[j].k.holds)
            return 1;
    return 0;
}

/* THE RENDERER TABLES' SELF-CHECK (wf_tables_check's part, items 2 and 3):
 * the first refusal, or NULL. */
const char *wf_ren_check(void)
{
    for (size_t i = 0; i < RB_N; i++) {
        const ren_search_row *r = &ren_search[i];
        if (r->k.frame != E_FIND) continue;
        if (r->k.holds && !unconditioned_below(i))
            return "an E-find search renderer row with a predicate has no row with its keys and none below it";
        if (!r->head || !r->skip) return "an E-find search renderer row has no head or skip";
    }
    for (size_t i = 0; i < RF_N; i++)
        if (ren_fused[i].k.keys != REN_PICK(ren_fused[i].search))
            return "a fused row's key is not its declared search's pick";
    return NULL;
}

/* THE FUNCTION SLOT (walk_vector.md §3.2 H3, §3.4.3; R-64 unit U2, rev 4's
 * U2'): walked once by kit_walk AFTER the search row is chosen (FUNC's
 * BODY-then-PREFIX order), it names that row's find as one file-scope step,
 * by default the macro `<UP>_MF<h>_WV` whose body is the find (§0), at
 * every layer. ONE row today, walk-fn, its deny `walk-vector`
 * (options.def). It holds where the setup's FIND is a WALK on E-find that a
 * search row renders (no fused row), the define's hooks exist and the stop
 * reads no host-offered table (fn_walk_holds, r411 SLOT-1): the fact
 * the WALK search rows' own key states (E_FIND, REN_PICK(FF_WALK)), read
 * where it is held, so there is no column on the search rows (r396 AGG-3).
 * An empty slot (denied, or
 * no walk) leaves the find inline, today's text. The slot is WALK-shaped:
 * its step reads S, N and C and leaves the new C (§3.7 row 61). */
typedef struct {
    const wf_fx           *fx;
    const struct wf_plan  *w;
    const mf_hooks        *def;
} fn_x;

/* walk-fn's predicate: the setup's pick is WALK, the define's hooks exist,
 * and the stop's test reads no host-OFFERED table. The last conjunct is the
 * scope rule (r411 SLOT-1, kept for walk_vector.md §0.5's layer-free
 * reason): under a vector level the step is a function at file scope, and
 * the host's offered table may be declared inside the matcher (pcrec's are),
 * so a walk over one stays inline, today's text, at every layer. The last
 * three conjuncts restate the search row's own key and hold by construction
 * at the one call (it runs only on a search row, asked on E_FIND); they are
 * kept so the row states its whole fact (r415 F18: the slot's header no
 * longer says the predicate never re-asks). */
static int fn_walk_holds(const void *x)
{
    const fn_x *f = x;
    const wf_fx *fx = f->fx;
    return f->def && fx->pick == FF_WALK && !f->w->table[f->w->stop_ix] &&
           !fx->fused && fx->srch && fx->srch->k.frame == E_FIND;
}
enum { RN_WALK, RN_N };
static const ren_fn_row ren_fn[] = {
    [RN_WALK] = { "walk-fn", "walk-vector", &wf_fn_ct, fn_walk_holds, wf_fn_call, wf_fn_define,
                  "WALK on E-find (B-walk-table or B-walk): the find as the use of `<UP>_MF<h>_WV`, "
                  "a file-scope macro whose body is the search row's find" },
};
_Static_assert(sizeof ren_fn / sizeof *ren_fn == RN_N, "every function slot row is declared");

/* The function slot's accessors (kit_table): row i's contract, predicate
 * and deny. */
static const gate_contract *rn_ct(size_t i)
{
    return ren_fn[i].ct;
}

static int rn_holds(size_t i, const void *x)
{
    return ren_fn[i].holds(x);
}

static const char *rn_opt(size_t i)
{
    return ren_fn[i].opt;
}

static const kit_table wf_fntable = { "wfn", RN_N, rn_ct, NULL, NULL, rn_holds, rn_opt };

/* THE LOOP SLOT (R-67, docs/design/memfn/walk_loop.md rev 2 §2, §3; build
 * go D249): walked once by kit_walk AFTER the function slot, it names the
 * WHOLE candidate loop (walk, bound, test and resume) as the use of one
 * file-scope macro `<UP>_MF<h>_WL(S, N, C, F)`, defined twice by one `#if`
 * in its own define (window_find.c wf_loop_define): the gcc arm one loop over
 * the candidate, every other compiler today's loop through the walk macro.
 * ONE row, walk-loop, its deny `walk-loop` (options.def, caller-facing).
 * Its predicate reads the site's FACTS alone (D252, R-D252b: no row, column
 * or condition here names a compiler; the `#if` is the form's macro's): the
 * function slot holds walk-fn over B-walk (never B-walk-table, LOOP-7), the
 * stop's test writes 1 to WF_WALK_LOOP_CMPS compares, the stream is the
 * plain resume, and the site is of class z: the window's bound is `C < N`
 * (w, its largest core offset, is 0) and the stop is at the candidate (its
 * offset d is 0). R-69 version 2 (lane r69z1): the frozen timing (job 114,
 * docs/dev/lanes/r69btime_rule.md on lane/memfn-r69bt) judged the two
 * classes apart; c.z (w = d = 0) HOLDS, c.wd (w > d) FAILS, and a failed
 * class keeps today's text. So a site with w > 0 (and so any d > 0) takes
 * no row here. An empty slot (denied, or a fact fails) leaves today's loop,
 * byte for byte. */

/* The loop slot's compare band: 1 to 4 written compares (kit_set_cmps).
 * loopwhy's frozen second rule's band (docs/dev/lanes/loopwhy_rule.md) and
 * R-67's; five compares FAILED loopwhy's first rule and stay today's text,
 * six and more are B-walk-table's (walk_loop.md §3). */
enum { WF_WALK_LOOP_CMPS = 4 };

static int loop_walk_holds(const void *x)
{
    const fn_x *f = x;
    const wf_fx *fx = f->fx;
    const struct wf_plan *w = f->w;
    uint8_t st;
    const unsigned k = kit_set_cmps(w->set[w->stop_ix]);
    return fx->fnslot == &ren_fn[RN_WALK] && fx->srch == &ren_search[RB_WALK] && k >= 1 &&
           k <= WF_WALK_LOOP_CMPS && table_s(fx->pick, E_FIND, NULL, &st) == ST_ONE &&
           st == WF_ST_RESTART && w->ncore && w->chi == 0 && w->off[w->stop_ix] == 0;
}
enum { RL_WALK, RL_N };
static const ren_fn_row ren_loop[] = {
    [RL_WALK] = { "walk-loop", "walk-loop", &wf_loop_ct, loop_walk_holds, wf_loop_call,
                  wf_loop_define,
                  "B-walk under walk-fn, 1 to 4 compares, the plain resume, the window's bound at the "
                  "candidate (w = 0) and the stop there (d = 0): the loop as the use of "
                  "`<UP>_MF<h>_WL`, whose define holds the one loop over the candidate and today's "
                  "loop, chosen by its own `#if` (today's loop alone where the test is `(1)`)" },
};
_Static_assert(sizeof ren_loop / sizeof *ren_loop == RL_N, "every loop slot row is declared");

static const gate_contract *rl_ct(size_t i)
{
    return ren_loop[i].ct;
}

static int rl_holds(size_t i, const void *x)
{
    return ren_loop[i].holds(x);
}

static const char *rl_opt(size_t i)
{
    return ren_loop[i].opt;
}

static const kit_table wf_looptable = { "wfl", RL_N, rl_ct, NULL, NULL, rl_holds, rl_opt };

/* E-FIND's SETUP: T-FIND (fd_find, the one walk, with the stop's facts and
 * D-hors's window), then the renderer row that renders its pick on E-find:
 * a fused row first (B-fn), else the search renderer table's row, then the
 * function slot's row over it (wf_fntable) and the loop slot's over that
 * (wf_looptable, R-67), each traced unless `quiet`, into
 * `fx`. `quiet` 0 is the define's record of the selection E-find made (the
 * walk traced and counted); the setup itself runs quietly, before Table E
 * walks. B-fn's translation comes from allocator `al`. 0, or -1 out of
 * memory. */
int wf_find_decide(const mf_art *art, mf_arena *al, const wf_dec *d,
                          const struct wf_plan *w, const mf_hooks *def, int quiet, wf_fx *fx)
{
    const wf_alt *m = &d->a[d->ch];
    wf_legacy *fn = fx->fn;
    memset(fx, 0, sizeof *fx);
    fx->fn = fn;
    /* a full-set stop (A-parked's k0 of every byte) is no find: C-bound's
       case, the floor's */
    if (!m->has_stop || w->stop_ix < 0 || kit_pos_full(w->set[w->stop_ix])) return 0;
    const mf_site *s = d->s;
    wf_facts f = { s, m->alt };
    fd_stop st = { .set = w->set[w->stop_ix], .off = w->off[w->stop_ix], .rate = d->rate,
                   .wf = &f };
    st.hw = (uint8_t)hors_window(d, &st.wlo, &st.whi);
    int fa = fd_find(art, s, def, &st, E_FIND, quiet, &fx->pick, &fx->brow);
    /* a refusal (Table S's ST-many: an E-find ask states its need) keeps
       E-find's row, which refuses the define if Table E answers E-find
       (wf_plan_site), never a move to the floor */
    if (fa == FD_REFUSED) fx->refused = 1;
    if (fa != FD_DECIDED) return 0;
    fx->wlo = st.wlo;
    fx->whi = st.whi;
    if (fx->pick == FF_PAIR && !fx->fn) {
        fx->fn = al->alloc(al->u, sizeof *fx->fn);
        if (!fx->fn) return -1;
    }
    wf_bx bx = { d, w, def, fx->fn };
    const ren_x x = { s, &bx };
    fx->fused = ren_find(REN_ROWS(ren_fused), E_FIND, ren_pick(fx->pick), &x);
    if (!fx->fused) fx->srch = ren_find(REN_ROWS(ren_search), E_FIND, ren_pick(fx->pick), &x);
    fx->holds = fx->fused || fx->srch;
    if (fx->srch) {
        gate_in in = { .s = s, .h = def, .wf = &f };
        gate_tctx tc = { art, "wfn", art->nsites + 1, MF_PH_DEFINE, &in, 1, quiet, 0, NULL };
        gate_verdict why = { 0, 0 };
        const fn_x fxx = { fx, w, def };
        size_t i = kit_walk(&wf_fntable, 0, &in, MF_PH_DEFINE, 0, &fxx, &tc, &why);
        fx->fnslot = i < RN_N ? &ren_fn[i] : NULL;
        if (fx->fnslot) {
            gate_tctx tl = { art, "wfl", art->nsites + 1, MF_PH_DEFINE, &in, 1, quiet, 0, NULL };
            gate_verdict lwhy = { 0, 0 };
            size_t j = kit_walk(&wf_looptable, 0, &in, MF_PH_DEFINE, 0, &fxx, &tl, &lwhy);
            fx->loopslot = j < RL_N ? &ren_loop[j] : NULL;
        }
    }
    return 0;
}


/* The pick E-stmt's search renderer table names for composer arm `a` (its
 * PF arms; each arm renders one pick), FF_UNSTATED for any other arm: the
 * map from arm to pick both halves of the agreement read. */
fd_form wf_arm_pick(const arm *a)
{
    for (size_t i = 0; i < RB_N; i++)
        if (ren_search[i].k.frame == E_STMT && ren_search[i].arm == a)
            return (fd_form)__builtin_ctz(ren_search[i].k.keys);
    return FF_UNSTATED;
}

/* The declared stream of a legacy frame's renderer, by index (NOT through
 * ren_find: the framed ask reads one named row per frame, W11): E-func's
 * offset-skip function is B-fn's fused row, E-stmt's PF arm the caller's
 * stream row. */
unsigned wf_legacy_stream(wf_frame_row f)
{
    return f == E_FUNC ? ren_fused[RF_FN].stream : ren_stream[RS_CALLER].k.keys;
}

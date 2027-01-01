/* src/gen/memfn_sites.h — pcrec's side of the memfn kit's sites ([MEMFN]
 * R4c; docs/design/memfn/integration.md §14, §15): the DELEG_SITES table,
 * the in-emitter deny map, the attempt's kit state, the adapters the kit
 * writes through (a sink over a StrBuf, the arena), the site builders'
 * common pieces and pcrec's doors into the kit. The builders themselves
 * stay beside the decisions they read (src/gen/emit_dfa.c, emit_vm.c): this
 * file describes nothing on its own.
 *
 * The one pcrec header that includes the kit's (memfn/include/memfn.h, the
 * kit's only public header); included by the emitters that describe a site.
 */
#ifndef PCREC_GEN_MEMFN_SITES_H
#define PCREC_GEN_MEMFN_SITES_H

#include "core/internal.h"
#include "enc/enc.h"
#include "../memfn/include/memfn.h"

/* ---- DELEG_SITES ---------------------------------------------------------- */

typedef enum { DELEG_SCAN, DELEG_LOOP } DelegBudget;    /* D91 budgets 1 and 2 */
#define DELEG_H(h) (1u << (h))

typedef enum {
#define DELEG_SITE(id, op, handoffs, kinds, budget, use_ceiling, entry) DELEG_##id,
#include "gen/memfn_sites.def"
#undef DELEG_SITE
    DELEG_NSITES
} DelegSite;

/* [MEMFN] R17-b' B3a the presence verdict a row's instances take as their
 * ENTRY use (memfn_sites.def's `entry` column); 0 is no statement. */
typedef enum { DELEG_ENTRY_UNSTATED = 0, DELEG_ENTRY_NONE, DELEG_ENTRY_SELF,
               DELEG_ENTRY_PRE } DelegEntry;

typedef struct {
    const char *id;
    mf_op       op;
    uint32_t    handoffs;   /* DELEG_H bits */
    uint32_t    kinds;      /* MF_TK_* */
    DelegBudget budget;
    uint8_t     use_ceiling;
    DelegEntry  entry;
} DelegRow;

extern const DelegRow pcrec_deleg_sites[DELEG_NSITES];

/* ---- the attempt's kit state, and the adapters --------------------------- */

/* The attempt's mf_art, begun on first ask (one per Job attempt, so the
 * size ladder's re-emission starts clean), its CPU target stated at once
 * (`mf_art_target`, before any define or emit). */
mf_art *pcrec_memfn_art(Ctx *cx);
/* Storage for one ask's counted lists (MF_SITE_ABI 30, memfn.h `mf_rows`),
 * from `cx`'s arena: the minimum `mf_rows_need` names for `s`, or, at
 * PCREC_ROWS_PROOF_CEILING, the whole proof range (the cover ask: every kit
 * over-read then lands where the proof comparison reads it, r45_reply.md
 * §1). Only the `part` the ask reads is allocated (mf_ask reads the proof,
 * mf_wdecide the plan lists; review r27 SEAM-2); the other's cap is 0. Each
 * ask takes its own: two asks given one storage overwrite each other. */
typedef enum {
    PCREC_ROWS_PROOF,                   /* mf_ask: the proof rows, at the minimum */
    PCREC_ROWS_PROOF_CEILING,           /* mf_ask: the whole proof range          */
    PCREC_ROWS_PLAN,                    /* mf_wdecide: plan, plan_term, plan_test */
} PcrecRowsPart;
mf_rows *pcrec_memfn_rows(Ctx *cx, const mf_site *s, PcrecRowsPart part);

/* [XARCH-DEV] U3 the compile's one CPU target as `pcrec_memfn_target_derive`
 * put it on the Ctx (src/gen/memfn_targets.c): the kit's row, and its
 * `<PREFIX>_TARGETS` value `family:members` (the kit's tokens). */
struct PcrecCpuTarget {
    const mf_target *row;
    const char      *stamp;
};
/* The derived row: the ONE value every art, the artifact's guard and region
 * and `<PREFIX>_TARGETS` read. */
const mf_target *pcrec_memfn_target(Ctx *cx);
/* `<PREFIX>_TARGETS`' value for it. */
const char *pcrec_memfn_targets_stamp(Ctx *cx);
/* The SIMD-off compile's value for it, which length decisions count (K264). */
const char *pcrec_memfn_targets_stamp_off(Ctx *cx);
/* The kit's family guard (at file scope ahead of every `#include`), the
 * target's region open (before the artifact's first function) and its close
 * (after the last). Guarded bytes (no length decision reads them); nothing on a
 * part, nothing for the portable target. */
void pcrec_emit_target_guard(Ctx *cx, StrBuf *c);
/* The target headers' mark (ahead of the region open, every artifact but a
 * part) and its text, which the finishing pass splices over it. */
#define PCREC_TARGET_HEADERS_MARK "\x01H\n"
void pcrec_emit_target_headers_mark(Ctx *cx, StrBuf *c);
const char *pcrec_memfn_target_headers(Ctx *cx, const char *ahead, size_t nahead,
                                       const char *held);
bool pcrec_memfn_target_has_region(Ctx *cx);
/* An `#include` line inside the region, behind its held mark: the finishing
 * pass takes both out and places the header at file scope ahead of it. */
#define PCREC_HELD_HEADER_MARK "\x01h\n"
void pcrec_emit_include_line(Ctx *cx, StrBuf *c, const char *line);
void pcrec_emit_target_open(Ctx *cx, StrBuf *c);
void pcrec_emit_target_close(Ctx *cx, StrBuf *c);

/* A sink over one StrBuf. The comment gate stays pcrec's WRITE-TIME mute
 * (sb.c): `cmt_open` enters a NONESSENTIAL region, writes the comment's
 * opener and answers OPEN, so a muted comment's bytes are still counted
 * (`cmt_dropped`, which the size term reads) exactly as pcrec's own are;
 * `cmt_close` writes the closer and a newline and leaves the region. The
 * opener and closer are column-0 block-comment delimiters with one space
 * inside each, the shape of every kit comment (§15.1; M1b's helper
 * comment). `cstr` is pcrec_sb_ctext, string frame (a string literal's body, the run
 * compare's constants); `legend_byte` is the DFA emitter's
 * (`pcrec_emit_legend_byte`); `comment_byte`, `stamp` and `stamp_int` are
 * not offered here (the stamps' sink is memfn_stamps.c's); `simd_open` and
 * `simd_close` are RQ-3's bracket counters below (wired since R-13). */
typedef struct {
    mf_sink s;
    StrBuf *sb;
    int level;      /* the open SIMD bracket's level, `simd_open`'s argument */
} PcrecMfSink;
void pcrec_memfn_sink(PcrecMfSink *ps, StrBuf *sb);
/* [MEMFN] RQ-3 pcrec's half of the kit's two DESIGNED sink ops
 * (docs/design/memfn/integration.md §R4.9.2.4; D155 addendum 2):
 * `simd_open(u, level)` and `simd_close(u)` bracket every byte the kit writes
 * under a CPU-level guard, and pcrec counts the bracketed bytes into the
 * buffer's guarded record (pcrec_sb_simd_open/_close), which every length
 * decision subtracts, and the SIMD-off line a bracketed selector call stands
 * for into its replaced-piece record (K264). pcrec_memfn_sink wires them into `mf_sink`'s two
 * members (born in SIMD batch 1's MF_SITE_ABI 10 bump, R-13). `level` is the
 * kit's levels.def index: pcrec reads that level's stamp through it. */
void pcrec_memfn_sink_simd_open(void *u, int level);
void pcrec_memfn_sink_simd_close(void *u);
#ifdef PCREC_SIMD_WITNESS
/* RQ-3's test-only synthetic guarded block (memfn_sites.c). */
void pcrec_memfn_simd_witness(StrBuf *sb);
#endif
/* The StrBuf behind a sink pcrec_memfn_sink made; an internal error for any
 * other sink (a hook that writes must write where the kit asked it to). */
StrBuf *pcrec_memfn_sink_sb(Ctx *cx, mf_sink *c);

/* What every pcrec hook reads (`mf_hooks.u`): the compile, the site it
 * serves, the builder's own record of it, and the use point's indent. */
typedef struct {
    Ctx           *cx;
    const mf_site *site;
    const void    *own;
    const char    *indent;
} PcrecMfU;

/* ---- the in-emitter deny map (§14.10) ------------------------------------ */

/* The kit's MF_D_* denies for the attempt's denials `dn` (the ONE map table,
 * RULED Q-M1b-1): every site's `denies` and the attempt art's. */
uint64_t pcrec_memfn_denies(PcrecDenies dn);
/* The reverse: pcrec's public bits and internal keys for MF_D_* bits `mf`
 * (`--list-axes`). */
PcrecDenies pcrec_memfn_deny_pair(uint64_t mf);

/* ---- building a site ------------------------------------------------------ */

/* A zeroed site for DELEG_SITES row `id`, in the arena: its abi, its policy
 * (MF_P_INLOOP from the row's budget and nowhere else: the CPU target is the
 * art's, `mf_art_target`), `opts` the compile's --memfn= string. */
mf_site *pcrec_memfn_site(Ctx *cx, DelegSite id);
/* `n` zeroed predicates in the arena. */
mf_pred *pcrec_memfn_preds(Ctx *cx, int n);
/* Fills `t` as a SET term of the one byte `b` at `off`. */
void pcrec_memfn_term_byte(mf_term *t, int off, int b, mf_need need);
/* A SET term at `off` over the bitmap `bits` (bit b of byte b>>3), `table_ref`
 * 0, density unknown: [FLIP-LOSSES] unit 4's context terms. */
void pcrec_memfn_term_bits(mf_term *t, int off, const uint8_t bits[32], mf_need need);
/* Fills `t` as a SET term over `set` (one byte per member, nonzero = in),
 * reached through pcrec's table `table_ref` where it holds more than one. */
void pcrec_memfn_term_set(mf_term *t, int off, const uint8_t set[256],
                          uint32_t table_ref, mf_need need);
/* Fills `t` as a RUN term: `len` bytes `run`, masked by `mask` (NULL where
 * exact), at `off`. */
void pcrec_memfn_term_run(mf_term *t, int off, const unsigned char *run,
                          const unsigned char *mask, int len, mf_need need);

/* ---- the WINDOW statement (D172 S2 commit 2; R-29's fact table) ----------
 *
 * The facts a FIND site of the window family states BESIDE its old fields
 * (window_site.md rev 3.2 §1): one or two alternatives, each its ENTRY and
 * its spans (start, one set per position, a contiguous core, verify), the
 * table offers, and the floor. Facts only (D157): no rank, no pick, no plan;
 * the kit decides from them and from the byte-rate it already holds: since
 * S2 commit 6 the window family decides every art's window sites from them
 * alone. */
/* `n` zeroed alternatives in the arena. */
mf_walt *pcrec_memfn_walts(Ctx *cx, int n);
/* Gives alternative `a` its ENTRY and `n` zeroed spans in the arena, which
 * the caller fills in order (the walked offsets in walk-index order, §1.1's
 * obligation); returns them. */
mf_wspan *pcrec_memfn_walt_spans(Ctx *cx, mf_walt *a, mf_entry entry, int n);
/* pcrec's own bounds on every window statement OTHER than the cover (the
 * pre-check's run, the prefilter's walked offsets and run, the FIND seek):
 * at most PCREC_WSTMT_POS positions per span, every stated offset below
 * PCREC_WSTMT_REACH. They are the kit's pre-R-45 bounds (32 positions,
 * reach 64), kept by pcrec when the kit's own bounds rose to 4095/4096 for
 * the cover (R-45, the manager's other-sites-at-32 ruling, 2026-11-16).
 * Construction keeps every such statement inside them, and each writer
 * asserts the construction bound it states from against them at build time
 * (`req_pres_spans`, `pf_window_of` in emit_dfa.c); the run-time check
 * (`window_bounds_check`) reads only the kit's bounds and takes no site
 * kind. Raising one of these is a kit-visible change of what pcrec states. */
#define PCREC_WSTMT_POS   32
#define PCREC_WSTMT_REACH 64
_Static_assert(PCREC_WSTMT_POS <= MF_WSPAN_POS && PCREC_WSTMT_REACH <= MF_WREACH,
               "pcrec's non-cover window statement bounds lie inside the kit's");
/* The kit's BINDING bounds for a non-cover span (review r32 F3): a presence
 * run's span ranks and terms every position, so its length is held to the
 * ranking (MF_RANK_MAX) and the term list (MF_MAX_TERM); 4095 above cannot
 * bind. A kit that lowers either fails pcrec's build here, never a compile. */
_Static_assert(PCREC_WSTMT_POS <= MF_RANK_MAX && PCREC_WSTMT_POS <= MF_MAX_TERM,
               "pcrec's non-cover window statement bound exceeds the kit's ranking "
               "(MF_RANK_MAX) or term (MF_MAX_TERM) bound");
/* Fills span `w`: `len` positions from `start`, verify `v`, its core every
 * position (narrow it with pcrec_memfn_wspan_core); every set empty until a
 * position setter below fills it. The span's per-position lists (`len`
 * sets and table offers) are allocated here from `cx`'s arena: the host
 * owns them (MF_SITE_ABI 30). */
void pcrec_memfn_wspan(Ctx *cx, mf_wspan *w, int start, int len, mf_verify v);
/* Narrows span `w`'s core to positions [lo, lo + len) (len 0: the empty
 * core, the absence-satisfies case). */
void pcrec_memfn_wspan_core(mf_wspan *w, int lo, int len);
/* Position `j` of span `w`: the bytes of a 256-entry table (nonzero = in),
 * of a 32-byte bitset, every byte, or the cube {x : (x & mask) == byte}; a
 * nonzero `offer` is pcrec's table for that set, named by the site's
 * `table_name` hook. A `j` outside the span's `len` fails the compile as
 * pcrec's internal error (the host storage holds exactly `len`). */
void pcrec_memfn_wpos_table(Ctx *cx, mf_wspan *w, int j, const uint8_t set[256], uint32_t offer);
void pcrec_memfn_wpos_bits(Ctx *cx, mf_wspan *w, int j, const uint8_t bits[32]);
void pcrec_memfn_wpos_any(Ctx *cx, mf_wspan *w, int j);
void pcrec_memfn_wpos_cube(Ctx *cx, mf_wspan *w, int j, unsigned byte, unsigned mask);
/* States alternatives `alts[0..n)` and floor `fl` on site `s`, checking
 * pcrec's own bounds against the kit's shape bounds (MF_WMAX_ALT,
 * MF_WMAX_SPAN, MF_WSPAN_POS, [-MF_MAX_BACK, MF_WREACH)) loudly: a statement
 * past one is pcrec's defect, never truncated. A window site states its
 * frame and these facts ONLY (D172 S2 commit 6, R-29's fact table): its
 * `pred` carries no term, need, plan, ranking or class, and the site no
 * `end_back` (the kit's renderer interface, memfn.h; the kit refuses them). */
void pcrec_memfn_window_stated(Ctx *cx, mf_site *s, const mf_walt *alts, int n,
                               mf_wfloor fl);
/* The same statement on a pre-check's FUNC part `p` (a `preds[]` entry), the
 * part being one candidate definition of its own (the kit manager's wsc3
 * ruling 3: window facts PER PART), with the same bound checks. */
void pcrec_memfn_part_window_stated(Ctx *cx, mf_pred *p, const mf_walt *alts, int n,
                                    mf_wfloor fl);
/* THE KIND of presence entry `p` (an `mf_site.pspans[]` entry pcrec states):
 * the RUN, stated in set form (one window alternative, no term), or a
 * one-byte MEMBER. pcrec's one read of an entry's kind (the kit keeps its
 * own recognizer, memfn/src/presence.c): pcrec's run finder (emit_dfa.c
 * `req_pres_run`) and the MFPRES trace record classify through it, never by
 * the entry's layout. The layout itself (the run is the span stating nalt 1
 * and nterm 0, LAST in pspans) is memfn.h's statement at `mf_site.pspans`;
 * a change on either side turns up in one grep of those two. */
typedef enum { PCREC_PRES_MEMBER, PCREC_PRES_RUN } PcrecPresKind;
PcrecPresKind pcrec_memfn_pres_kind(const mf_pred *p);

/* The kit's define, use and call for DELEG_SITES row `id`; each fails the
 * compile with the kit's refusal text (pcrec_ctx_fail's internal-error
 * tier). Define checks the site against its row first (C10). */
uint32_t pcrec_memfn_define(Ctx *cx, DelegSite id, const mf_site *s,
                            const mf_hooks *h, StrBuf *file);
void pcrec_memfn_use(Ctx *cx, uint32_t handle, const mf_hooks *h, StrBuf *body);
/* [MEMFN] R17-a the kit's mf_locals (site `handle`'s storage point, at `h`'s
 * indent, binding `h`'s `s`/`n`) and mf_defined (what its define chose). */
void pcrec_memfn_locals(Ctx *cx, uint32_t handle, const mf_hooks *h, StrBuf *body);
void pcrec_memfn_defined(Ctx *cx, uint32_t handle, mf_result *out);
#ifdef PCREC_CAND_TRACE
/* [MEMFN] R17-b' B3b the presence routed-record, one `MFROUTED PRE` line
 * per span the kit's routed PRES rows decided (memfn_sites.c). */
void pcrec_memfn_pres_routed(const mf_site *s, const mf_class *cls);
#endif
void pcrec_memfn_call(Ctx *cx, uint32_t handle, const mf_hooks *h, StrBuf *body);
/* The kit's mf_emit for a site whose one part is an EXPR in a body (the
 * VMRUN door, M1b): checked against row `id` first (C10), no file-scope part
 * (a row that would write one fails loudly). */
void pcrec_memfn_emit(Ctx *cx, DelegSite id, const mf_site *s,
                      const mf_hooks *h, StrBuf *body);
/* ---- THE FIND: one FIND / STMT / ASSIGN site ([START-SET], [MEMFN] R4g, M4) */

/* [START-SET] (D148; docs/design/startset.md §5, "One spelling") THE FIND:
 * the one statement that moves a scan position to the next candidate of a
 * one-term byte set (one member or several; the text the kit writes for each
 * is the kit's, not stated here). Its callers are the DFA prefilter forms
 * (`pf_emit_memchr*`, `pf_emit_bcls*`, `pf_emit_first_*_bounded`,
 * src/gen/emit_dfa.c), the VM attempt loop's seek (`pf_vm_emit_first_class`)
 * and, since [MEMFN] M4, the attempt engine's `(?m)^` skip (`emit_attempt`), so none spells its own
 * search. It DESCRIBES the statement as one kit site (integration.md §15.7)
 * under the DELEG_SITES row its caller names (`site`: PF, or MLINE) and the
 * kit writes it; it decides nothing. The statement is the search and the
 * position store; the guards around it, and what a miss does, are the
 * caller's (`on_miss`, the bounded clamp, the guard after a walk). */
/* [MEMFN] R17-b' B1 THE ACTIVATION'S ORIGIN (R-19's START hook; r17b_prime.md
 * §2.1 [rev3 A1]): the text every function holding a delegated start-search
 * site names its activation's start by, its `size_t search_from` parameter
 * (the DFA `_search` body and its rev-end relocate, which reassigns it
 * before the scan; the VM `_search_run`; the hybrid's static `_prefilter`;
 * ENG_ATTEMPT's body; the pre-check's three use points). Stated on every
 * such site (`PcrecFind.start`, the pre-check's define); the pre-check's use
 * asserts its position IS this text, so the stated fact cannot drift from
 * the emitted one unseen. */
#define PCREC_MF_ORIGIN "search_from"

typedef enum {
    PCREC_FIND_NO_TABLE = 0,    /* no table offered: MLINE's context stop,
                                 * its one `byte` (every PF site offers its
                                 * table at every count, PR-1)                */
    PCREC_FIND_CAN_BEGIN,       /* `<p>_can_begin_match` (byte-class rows)    */
    PCREC_FIND_START_BYTES,     /* `<p>_start_bytes` (the DFA hat's table)    */
    PCREC_FIND_START_SET,       /* `<p>_start_set` (the VM hat's table)       */
    PCREC_FIND_LANDMARK,        /* `<p>_landmark_bytes` ([LANDWALK]'s LMHIT)  */
    PCREC_FIND_NTABLE
} PcrecFindTable;
typedef struct {
    Ctx        *cx;       /* the compile (the kit's door, the arena)          */
    DelegSite   site;     /* the DELEG_SITES row the statement is (PF, MLINE);
                           * stated by every caller, never defaulted          */
    const char *p;        /* the artifact prefix: the table is `<p>_<tag>`    */
    PcrecFindTable table; /* the membership table OFFERED (R17-b' B2, PR-1:
                           * the candidate set is a SET term at every count,
                           * one member included, and the kit decides whether
                           * its form reads the table); PCREC_FIND_NO_TABLE
                           * only for MLINE, whose stop is one context byte */
    const uint8_t *set;   /* the table's contents, 256 bytes, nonzero = in    */
    int         byte;     /* PCREC_FIND_NO_TABLE: the one byte                */
    int         offset;   /* the term's offset from the candidate: 0 (the
                           * candidate's own byte), or -1 (its predecessor:
                           * MLINE, the memchr form only). A caller sending
                           * -1 has PROVEN `pos <= len` and `subject` non-NULL
                           * in its own text (the kit's AT_N, Q-R7-2) and
                           * leaves the site on a miss                       */
    const char *floor;    /* the lower read limit's text (the term reads no
                           * byte below it), or NULL for none: MLINE's is
                           * `pos`, so the search starts at `pos`            */
    const char *pos;      /* the position variable */
    const char *subject;  /* the subject array */
    const char *len;      /* the subject length */
    int         holdback; /* 0: the scan may reach `len`; 1: it stops at
                           * `len - 1` (D11's bound) */
    const char *on_miss;  /* an UNBOUNDED site's statement where no candidate
                           * is left in [pos, len) (it must leave the site):
                           * the kit writes the test around it (R17-b' B2,
                           * PR-2, KW-3); NULL on a bounded site, whose miss
                           * is `len - 1`                                    */
    const char *stem;     /* [MEMFN] R17-a the storage stem (W5): the
                           * holding function's name plus `_pf`, on a set
                           * FIND defined above that function (the DFA set
                           * rows, the VM hat), which then also offers its
                           * declaration point (W4); NULL on a FIND emitted
                           * in one call (the byte forms, MLINE)            */
    const char *start;    /* [MEMFN] R17-b' B1 the activation's origin text
                           * (R-19's START hook, PCREC_MF_ORIGIN), stated by
                           * every builder: NULL is refused (find_site)      */
    uint8_t     kind;     /* [MEMFN] R17-b' B2 the consumer kind (PR-3,
                           * mf_site_kind), stated by every builder: 0 is
                           * refused (find_site)                             */
    const char *moved;    /* [MEMFN] R17-b' B2 the statement run where the
                           * candidate moved off `pos` (PR-2: the DFA hat's
                           * re-seed), NULL for none                         */
    const mf_walt *walts; /* D172 S2 commit 2 the window statement's
                           * alternatives where the builder holds the forward
                           * scan's start analysis (the DFA prefilter, PARKED
                           * and RESEED: emit_dfa.c `pf_window_of`), `nwalt`
                           * of them; NULL elsewhere, where find_site states
                           * the term's own one alternative                  */
    int         nwalt;
    bool        stream;   /* [MEMFN] R-70 the hit stream (mf_site.hit_stream,
                           * MF_SITE_ABI 32): the caller's text runs this
                           * site again from `pos` + 1 after a hit it does
                           * not take. The landmark walk's LMHIT site only
                           * (emit_dfa.c lm_find_of)                         */
} PcrecFind;
/* The memchr form's statement declares `const void *q`, the hit or NULL, in
 * the caller's block; nothing after it reads `q`. */
void pcrec_emit_find(StrBuf *c, const char *ind, const PcrecFind *f);

/* ---- an in-loop ADVANCE site ([MEMFN] R4h, M3) ---------------------------- */

/* What an in-loop skip's builder read off its decision (STAY, EDGE, VMSPAN,
 * VMSTRIDE; integration.md §15.7, §14.3): every hook is pcrec's TEXT, and
 * each `member[i]` is pcrec's own class test of position i (T4, rule 6),
 * which the kit pastes opaque. `stride` is W, the positions one step reads
 * (1 for STAY/EDGE/VMSPAN, the body's width for VMSTRIDE): STATED by every
 * builder, never presumed (Q-R10-12; 0 is refused). `set` holds W byte sets
 * of 256 bytes each, position i's at `set + 256 * i` (nonzero = in),
 * descriptive only; `member` holds W texts. `subject` is the subject's
 * text, which the kit reads only at W > 1 (its own byte at offset i is
 * subject[cursor + i], RULED Q-R10-4), NULL where nothing states it.
 * `count` names the caller's counter (declared and read by pcrec's text, so
 * count_by_caller is 1 where it is named) or is NULL for none; `span` is its
 * cap in ITERATIONS (RULED Q-R10-5), MF_SPAN_UNBOUNDED for none. */
typedef struct {
    int                stride;
    const uint8_t     *set;
    const char *const *member;
    bool               reverse;
    const char        *subject, *more, *peek, *step, *cursor, *count;
    long               count_start;
    uint64_t           span;
    const char        *indent;
} PcrecAdvance;
/* The site and hooks for ADVANCE `a` under DELEG_SITES row `id`: STMT /
 * SKIP / ADVANCE over `a->stride` SET terms, term i at offset i (one at 0
 * for every row but VMSTRIDE), `empty` NOP (the range IS `more`, Q-G2-5),
 * the cursor read afterwards as a position. The caller renders it through
 * the door (`pcrec_memfn_emit`); the kit writes
 * `while ((more)[ && count < <span>ULL] && (m0)[ && (m1) ...]) { step; [count++;] }`
 * at `a->indent`. A stride outside 1..MF_MAX_TERM fails the compile. */
mf_site *pcrec_memfn_advance_site(Ctx *cx, DelegSite id, const PcrecAdvance *a,
                                  mf_hooks *h);

/* ---- the encoding seam's span compare (N7, [MEMFN] M7) ------------------- */

/* The site and hooks for the compare loop of the residual entry whose
 * backend site-data row is `es` (src/enc/enc.h PcrecEncSite; D58 addendum
 * 2): STMT / MISMATCH / ON_DIFF over one REQUIRED REF term, `empty` NOP (an
 * empty reference is EQUAL), on_miss the backend's `on_diff` (it leaves),
 * the fold FACT and TEXT from the row (the text's `$` rendered with the
 * artifact's prefix), every operand the entry's own parameter name
 * (PCREC_ENC_SPAN_*). The caller renders it through the door
 * (`pcrec_memfn_emit`). */
mf_site *pcrec_memfn_span_site(Ctx *cx, const PcrecEncSite *es, mf_hooks *h);

/* The word-load helpers the attempt's text has used and not declared, at the
 * file-scope point `file`'s end (pcrec's prologue, §14.8): the kit's
 * mf_flush_helpers through a sink over `file`. */
void pcrec_memfn_flush_helpers(Ctx *cx, StrBuf *file);

/* C10 PER INSTANCE (§14.5 [rev4.6]): a site's `use` is POSITION exactly
 * where pcrec's text reads its result as a position (`read`). */
void pcrec_memfn_check_use(Ctx *cx, const mf_site *s, bool read);

/* ---- the end of an attempt ------------------------------------------------ */

/* Ends the attempt's kit state: every defined site used, and every header
 * the kit's text needs declared by pcrec's prologue (§14.8). */
void pcrec_memfn_art_end(Ctx *cx, mf_art *art);

#endif /* PCREC_GEN_MEMFN_SITES_H */

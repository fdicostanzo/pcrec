/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text; no third-party source
 *   (memfn/PROVENANCE.md).
 *
 * memfn/src/presence.c — THE FIVE-PICK PORTS (R17-b' B3a, lane b3a; KW-8;
 * docs/design/memfn/r17b_prime.md rev 3 §1.4, §3.1 row B3a, §4.1).
 *
 * WHAT IT IS. The kit's ports of the host's five priced presence picks, over
 * the presence spans a site STATES (mf_site.pspans, PR-5: every member of the
 * necessary set its own one-byte span, the whole run one span) and the
 * compile's analysis object (the frequency kind `byte-rate`, read at ANY
 * provenance, D162 ruling 2: these are the total default reproducing today):
 *   P3  the set's pick (the rarest member; a tie to the member LAST in
 *       pattern order, then to the larger byte); the run's scan and its
 *       verified extent are THE RUN DECISION's (kit_run_decide, below),
 *       answered on the class (mf_class.run) since R-38 K38-2, no port;
 *   P4  set-leads (the set's pick STRICTLY cheaper to search for than the
 *       run's scan member, kit_find_cost);
 *   P2  G1 (the start search's proof stands for the leading check: identity,
 *       the run verified, or a no-commoner stop byte);
 *   and the FIFTH, the landmark admission, which is not a kit row (framing
 *   (a) leaves the origin pcrec's, D167 Q-R17P-11) and is computed here as
 *   the shadow's evidence only.
 * Each is VERBATIM: the same arithmetic over the same facts, so the host's
 * trace build can hold every answer equal to its own pick on every site
 * (r17b_prime.md §8.1 B3a). The NONE answers (no table in the frequency
 * kind) are each question kind's own, as the host spells them (findings
 * design §6.1): MASS is cardinality (the uniform rate's mass), PICK ties go
 * where a uniform cost sends them, COMPARE answers "no".
 *
 * WHAT IT DOES SINCE B3b: THE PRES ROWS READ IT. `kit_pres_picks` is the
 * ports' arithmetic; the routed PRES slot (finder.c `fd_pres`: PL, P2, P3, P4)
 * reads it over the site's own statement (its spans and `pres_proof`), so
 * the links mf_ask and mf_defined answer, and the parts the host lays out
 * from them, are these picks. mf_pres_ports stays the pure query of B3a:
 * the host's trace build compares each answer with its own pick (the KW-8
 * census, re-run at B3b on the kit-sourced proof).
 */
#include <string.h>

#include "kit.h"

/* ---- the frequency kind ---------------------------------------------------- */

/* The byte-rate table the compile's analysis object carries (ppm per byte,
 * uint32_t[256]), or NULL where it carries none (no object, the kind absent,
 * or present with no payload). */
const uint32_t *kit_byte_rate(const mf_art *art)
{
    const mf_analysis *an = art->an;
    for (uint16_t i = 0; an && an->kinds && i < an->nkinds; i++)
        if (an->kinds[i].tag && !strcmp(an->kinds[i].tag, "byte-rate"))
            return an->kinds[i].present == MF_KIND_PRESENT
                 ? (const uint32_t *)an->kinds[i].payload : NULL;
    return NULL;
}

/* ---- the spans ---------------------------------------------------------------- */


static int one_byte(const mf_term *t)
{
    return kit_pos_first(t->set);
}

/* The presence-member row's key of a one-byte member span: its pattern order
 * above its byte, an UNKNOWN order as 0, below every known one (a stated
 * order is 1..256, kit_presence_check). */
static int32_t kit_tie_member_key(unsigned member_order, int byte)
{
    unsigned o = member_order == MF_ORDER_UNKNOWN ? 0 : member_order;
    return (int32_t)(o << 8 | (unsigned)byte);
}

/* A member span's key under the TIE table's presence-member row. */
static int32_t member_key(const mf_pred *p)
{
    return kit_tie_member_key(p->member_order, one_byte(kit_pres_member_term(p)));
}

const uint8_t *kit_wspan_at(const void *src, unsigned j, uint8_t buf[32])
{
    (void)buf;
    return ((const mf_wspan *)src)->set[j];
}

/* THE RUN RECOGNIZER (kit.h): the run is the LAST presence span, stating
 * `nalt` 1 and `nterm` 0 (kit_presence_check refuses one anywhere else). */
int kit_pres_run(const mf_site *s)
{
    if (!s->npspan || !s->pspans) return -1;
    const mf_pred *p = &s->pspans[s->npspan - 1];
    return p->nalt == 1 && p->nterm == 0 ? (int)s->npspan - 1 : -1;
}

mf_wspan kit_pres_run_span(const mf_site *s, int run)
{
    kit_ctx c;
    kit_pres_ctx(s, (unsigned)run, &c);
    mf_wspan v = s->pspans[run].alts[0].spans[0];
    /* REFUSE-SAFE (review r256 F1(b)): a context longer than the span (a
       bypassed refusal) has NO VIEW, `len` 0 and no storage, never a wrapped
       length or a `set` past the host's `len` entries */
    if (c.w > v.len) {
        memset(&v, 0, sizeof v);
        return v;
    }
    v.start = 0;
    v.len = (uint16_t)(v.len - c.w);
    v.core_lo = 0;
    v.core_len = v.len;
    v.set += c.w;
    if (v.table_ref) v.table_ref += c.w;
    return v;
}

/* kit.h. `nterm` 0 is the run's layout, never a member's: read as term 0 so
   a misdirected call reads the entry's storage, never before it. KEPT at
   R-55 LC-1a (r255 F10): it fails CLOSED, not open. The composer routes
   every `nterm` 0 entry to the run's rules (kit_presence_check), so no
   admitted member reaches the branch; a misdirected call on the run reads its
   zeroed term[0], an EMPTY set, which no member reader can take for a byte
   (kit_pos_first -1, kit_pos_count 0). */
const mf_term *kit_pres_member_term(const mf_pred *p)
{
    return &p->term[p->nterm ? p->nterm - 1 : 0];
}

/* kit.h. The context's length is the entry's layout: a member's terms
   before its own (nterm - 1), the run's positions before 0 (-start); its
   EXACT marks are `ctx_exact` (MF_SITE_ABI 31). NO CLAMP (r255 F10): the
   composer refuses a context deeper than MF_MAX_BACK, and a run whose own
   length L = `len` + `start` is below 2, before any reader asks, on every
   entry point (compose.c kit_presence_check: site_check, window_route ahead
   of the parts' preparation, mf_pres_ports; review r256 F1), so `w` is the
   STATED length and kit_pres_run_span steps over exactly it. Were the
   refusal ever bypassed: a context deeper than MF_MAX_BACK, or a run's
   longer than its span (`w` > `len`), keeps the stated `w` and fills no set
   (every `set[j]` NULL), so a reader of the context faults loudly rather
   than read a context as the run's (rev 0's clamp) or past the host's
   storage; kit_pres_run_span then steps over `w` where `w` <= `len` (the
   run's own positions stay right) and returns NO VIEW (`len` 0, no `set`)
   where `w` > `len`, never a wrapped length. */
_Static_assert(MF_MAX_BACK <= 8, "mf_pred.ctx_exact is 8 bits, one per context position: "
               "MF_MAX_BACK over 8 has no spelling (`ctx_exact >> w` would drop marks)");
void kit_pres_ctx(const mf_site *s, unsigned i, kit_ctx *out)
{
    const mf_pred *p = &s->pspans[i];
    const mf_wspan *sp = (int)i == kit_pres_run(s) ? &p->alts[0].spans[0] : NULL;
    memset(out, 0, sizeof *out);
    if (sp) out->w = sp->start < 0 ? (unsigned)-(int64_t)sp->start : 0u;
    else out->w = p->nterm ? p->nterm - 1u : 0u;
    if (out->w > MF_MAX_BACK || (sp && out->w > sp->len)) return;
    out->exact = p->ctx_exact;
    for (unsigned j = 0; j < out->w; j++) out->set[j] = sp ? sp->set[j] : p->term[j].set;
}

/* kit.h. pres_layout_check's own head loop, moved (R-55 LC-0): the LAST
   verified order-0 non-run entry, of which fd_pres writes at most one. */
int kit_pres_head(const mf_site *s, const mf_class *cls)
{
    int run = kit_pres_run(s), head = -1;
    for (unsigned i = 0; i < s->npspan; i++)
        if ((int)i != run && cls->pres[i].verify && cls->pres[i].order == 0) head = (int)i;
    return head;
}

/* kit.h. pcrec names the landmark through `ret_pred` only under a handoff
   (emit_dfa.c: the run part where the run is tested, else byte part 0). */
int kit_pres_landmark(const mf_site *s, const mf_class *cls)
{
    if (!s->npspan || s->handoff != MF_H_ASSIGN || s->ret_pred == MF_NO_PRED ||
        s->ret_pred >= s->npred)
        return -1;
    if (s->preds[s->ret_pred].fn_ref) return kit_pres_run(s);
    return s->ret_pred == 0 ? kit_pres_head(s, cls) : -1;
}

const char *kit_run_floor(mf_art *art, const char *lo, const mf_site *s, const char *who)
{
    int run = kit_pres_run(s);
    int32_t omin = run >= 0 ? s->pspans[run].omin : 0;
    if (omin >= 0) return lo;
    unsigned long long back = (unsigned long long)-(long long)omin;
    kb f;
    kb_init(&f, art->a);
    kb_printf(&f, "(%s >= %llu ? %s - %llu : 0)", lo, back, lo, back);
    if (f.oom) { kit_fail(art, "%s: out of memory", who); return NULL; }
    return f.p;
}

/* ---- THE RUN DECISION (R-38 K38-1, K38-2; span_runs_sheet.md rev 1.3 §2.3, §5)
 *
 * ONE function decides a run's scan position and the stretch its check
 * verifies; every reader asks it: the routed PRES slot's run reply
 * (finder.c fd_pres, mf_class.run, the mode its row's route names, U3), and
 * through the reply P4, P2 and the twin's mass (here); the window family's
 * member of a run (window_verify.c run_member, either verify fact); translate's
 * RQ-2 ranking (window_legacy.c run_rank, asked once per ranked position with the previous
 * answer handed back as `after`) and Table A's in-run stop (window_stop.c
 * a_mass_choose, K38-2a). The scan is the run member (kit_run_member, ties
 * per `o.tie`); the stretch is the MODE's, a declared first-match table
 * (`run_modes[]`, below; memory pcrec-decisions-as-first-match-tables),
 * each row's rule the incumbent's, reproduced.
 * `after` non-NULL: the next position the order ranks after it (the stretch
 * is then the whole run's); no candidate left, `has_scan` 0. */

/* P3's window: the least window mass among the MF_PRES_WINDOW-position
 * windows holding the scan, ties per T_WINDOW (the leftmost). */
static void stretch_window(const uint32_t *rate, kit_pos_at *at, const void *src, unsigned n,
                           kit_run_reply *r)
{
    int lo_s = r->scan - (MF_PRES_WINDOW - 1), hi_s = r->scan;
    if (lo_s < 0) lo_s = 0;
    if (hi_s > (int)n - MF_PRES_WINDOW) hi_s = (int)n - MF_PRES_WINDOW;
    kit_pick bw = KIT_PICK_NONE;
    for (int w = lo_s; w <= hi_s; w++) {
        uint8_t win[MF_PRES_WINDOW][32];
        for (unsigned j = 0; j < MF_PRES_WINDOW; j++) {
            const uint8_t *q = at(src, (unsigned)w + j, win[j]);
            if (q != win[j]) memcpy(win[j], q, 32);
        }
        uint32_t wm = kit_mass(rate, win[0], MF_PRES_WINDOW, KIT_MASS_SUM);
        if (kit_pick_takes(&bw, wm, T_WINDOW, w)) bw = (kit_pick){ w, w, wm };
    }
    r->ver_lo = (uint16_t)bw.pos;
    r->ver_len = MF_PRES_WINDOW;
}


/* The maximal stretch of exact (one-member) positions around the scan
 * (the window site's verify-NO run, today's run-pinned compare). */
static void stretch_exact(const uint32_t *rate, kit_pos_at *at, const void *src, unsigned n,
                          kit_run_reply *r)
{
    (void)rate;
    uint8_t buf[32];
    unsigned lo = r->scan, hi = (unsigned)r->scan + 1;
    while (lo > 0 && kit_pos_count(at(src, lo - 1, buf)) == 1) lo--;
    while (hi < n && kit_pos_count(at(src, hi, buf)) == 1) hi++;
    r->ver_lo = (uint16_t)lo;
    r->ver_len = (uint16_t)(hi - lo);
}

/* THE MODE TABLE, first match on (mode, the run's length): each row's
 * candidates (`cand`, kit.h kit_cand: EXACT one-member positions only;
 * FINDABLE the positions the kit's finds read, one member or a cube, part_d
 * §2.4 item 1, the identity on every run stated before R-38 Part D) and
 * stretch (NULL: the whole run). */
static const struct {
    kit_run_stretch st;
    unsigned        longer_than;    /* the row applies to runs longer than this */
    kit_cand        cand;
    void          (*stretch)(const uint32_t *, kit_pos_at *, const void *, unsigned,
                             kit_run_reply *);
} run_modes[] = {
    { KIT_RUN_WINDOW,       MF_PRES_WINDOW, KIT_CAND_FINDABLE, stretch_window },
    { KIT_RUN_WINDOW,       0,              KIT_CAND_FINDABLE, NULL },   /* fits one window: whole */
    { KIT_RUN_WHOLE,        0,              KIT_CAND_FINDABLE, NULL },
    { KIT_RUN_EXACT_AROUND, 0,              KIT_CAND_EXACT,    stretch_exact },
};

/* THE DENY's CLIP (`run-verify-wide`, part_d.md §5.1 D2): the stretch cut
 * to the maximal FINDABLE stretch holding the scan (positions with a (T, K)
 * spelling, kit_pos_spelled), the identity where every position is one. */
static void clip_findable(kit_pos_at *at, const void *src, unsigned n, kit_run_reply *r)
{
    uint8_t buf[32];
    unsigned lo = r->scan, hi = (unsigned)r->scan + 1;
    while (lo > 0 && kit_pos_spelled(at(src, lo - 1, buf))) lo--;
    while (hi < n && kit_pos_spelled(at(src, hi, buf))) hi++;
    unsigned vlo = r->ver_lo > lo ? r->ver_lo : lo;
    unsigned vhi = (unsigned)r->ver_lo + r->ver_len < hi ? (unsigned)r->ver_lo + r->ver_len : hi;
    r->ver_lo = (uint16_t)vlo;
    r->ver_len = (uint16_t)(vhi - vlo);
}

kit_run_reply kit_run_decide(const uint32_t *rate, kit_run_opts o, kit_pos_at *at,
                             const void *src, unsigned n, const kit_run_reply *after)
{
    unsigned m = 0;
    while (m + 1 < sizeof run_modes / sizeof run_modes[0] &&
           !(run_modes[m].st == o.st && n > run_modes[m].longer_than))
        m++;
    kit_member prev = { -1, 0 };
    if (after) {
        uint8_t buf[32];
        prev = (kit_member){ after->scan, kit_find_cost(rate, at(src, after->scan, buf), o.price) };
    }
    kit_member sc = kit_run_member(rate, at, src, n, run_modes[m].cand, after ? &prev : NULL, o.tie, o.price);
    kit_run_reply r = KIT_RUN_NONE;
    if (sc.pos < 0) return r;
    r.has_scan = 1;
    r.scan = (uint16_t)sc.pos;
    r.ver_len = (uint16_t)n;
    if (!after && run_modes[m].stretch) run_modes[m].stretch(rate, at, src, n, &r);
    if (!after && o.clip) clip_findable(at, src, n, &r);
    return r;
}

/* THE DECISION's OPTIONS on an art: the stretch its reader renders, and the
 * tie its ties read, the TIE table's stretch row (the higher position) or,
 * under the test-only lever `run-tie-left` (mf_lever, K38-2a; C4's reaching
 * regime, span_runs_sheet.md §2.4), T_RUN_LEFT (the lower position). The
 * lever moves every reader of the decision on the art together (scan,
 * stretch, the twin's mass, the ranking, the in-run stop) and nothing else. */
kit_run_opts kit_run_opts_of(const mf_art *art, const mf_site *s, kit_run_stretch st)
{
    int left = art && (art->levers & KIT_LEVER_RUN_LEFT);
    int clip = kit_opt_denied(s->opts, "run-verify-wide");
    return (kit_run_opts){ st, left ? T_RUN_LEFT : T_MASS_STRETCH, clip, kit_find_price(s) };
}

/* ---- the ports ---------------------------------------------------------------- */

int mf_pres_ports(const mf_art *art, const mf_site *s, const mf_pres_proof *proof,
                  const uint8_t *start_set, mf_pres_picks *out)
{
    const char *why;
    mf_run_reply ext;
    out->set_pick = -1;
    out->set_leads = out->dominated = out->landmark = -1;
    if (s->abi != MF_SITE_ABI || s->op != MF_OP_ALL_PRESENT || kit_presence_check(s) ||
        fd_pres_run(art, s, &ext, &why))
        return -1;
    kit_pres_picks(art, s, proof, start_set, &ext, out, NULL);
    return 0;
}

void kit_pres_picks(const mf_art *art, const mf_site *s, const mf_pres_proof *proof,
                    const uint8_t *start_set, const mf_run_reply *ext, mf_pres_picks *out,
                    int *run_noscan)
{
    out->set_pick = -1;
    out->set_leads = out->dominated = out->landmark = -1;
    if (run_noscan) *run_noscan = 0;
    if (!s->npspan) return;
    const uint32_t *rate = kit_byte_rate(art);
    int run = kit_pres_run(s);
    mf_wspan rv;
    const mf_wspan *rs = NULL;
    if (run >= 0) {
        rv = kit_pres_run_span(s, run);
        rs = &rv;
    }
    kit_pick bs = KIT_PICK_NONE;

    /* P3: the set's pick */
    for (unsigned i = 0; i < s->npspan; i++) {
        const mf_pred *p = &s->pspans[i];
        if ((int)i == run) continue;
        uint32_t m = kit_mass(rate, kit_pres_member_term(p)->set, 1, KIT_MASS_SUM);
        if (kit_pick_takes(&bs, m, T_PRES_MEMBER, member_key(p)))
            bs = (kit_pick){ (int)i, member_key(p), m };
    }
    int best = bs.pos;
    out->set_pick = (int16_t)best;
    int q = best >= 0 ? one_byte(kit_pres_member_term(&s->pspans[best])) : -1;

    /* the run's scan, the run decision's (the scan is every mode's member:
       the stretch alone reads the route). `rsc`: a run WITH a scan; a run
       with no position the kit finds (part_d.md §2.4 items 2, 4) is read as
       absent by P4 and P2, and its fact is handed back (`run_noscan`) */
    kit_run_reply rr = KIT_RUN_NONE;
    uint32_t scan_cost = 0;
    int price = kit_find_price(s);
    if (rs) {
        rr = kit_run_decide(rate, kit_run_opts_of(art, s, KIT_RUN_WHOLE), kit_wspan_at, rs,
                            rs->len, NULL);
        if (rr.has_scan) scan_cost = kit_find_cost(rate, rs->set[rr.scan], price);
        else if (run_noscan) *run_noscan = 1;
    }
    int rsc = rs && rr.has_scan;

    /* P4: set-leads, the set's pick against the run's scan member */
    if (rsc && q >= 0)
        out->set_leads = kit_find_cost(rate, kit_pres_member_term(&s->pspans[best])->set, price) <
                         scan_cost;

    /* P2 (G1): the proof against the leading check (an exact scan position's
       byte, else the set's pick); a run with no scan is RUN-LESS here (the
       set's pick leads, the proof's `run` not required: part_d.md §2.4
       item 2 [r2pd P3]) */
    {
        int lead = rsc && kit_pos_count(rs->set[rr.scan]) == 1 ? kit_pos_first(rs->set[rr.scan]) : q;
        int dom;
        if (!proof || proof->byte < 0) dom = 0;
        else if (rsc && !proof->run) dom = 0;
        else if (proof->byte == lead) dom = 1;
        else if (rsc) dom = 0;
        else if (!proof->stop) dom = 0;
        else dom = rate && lead >= 0 && rate[proof->byte] <= rate[lead];
        out->dominated = (int8_t)dom;
    }

    /* the FIFTH: the landmark admission, where the site ASSIGNs its landmark,
       at max(K, 0) (a landmark at or before the attempt start costs no step
       back; span_runs_sheet.md §3.2); a run's hit mass over the reply's
       VERIFIED EXTENT (`ext`, the define's own decision). Where the run is
       not tested (a declined run: `ext` verifies nothing) the landmark is
       the head member, so the mass is the set pick's (part_d.md §2.4 item
       5 [r1pd F1]); a scan-less tested run keeps the run branch (its part
       ships). THE UNBOUNDED K (R-41): a stated MF_HEAD_MAX_UNBOUNDED declines,
       whatever the mass, a never-hit landmark (h 0) included */
    if (s->handoff == MF_H_ASSIGN && ext) {
        unsigned long long h = 1000000u, m = 1000000u;
        unsigned long long k = s->head_max > 0 ? (unsigned long long)s->head_max : 0;
        if (!rs || !ext->ver_len) { /* the set's pick alone (none picked: the empty set, 0) */
            h = q >= 0 ? kit_mass(rate, kit_pres_member_term(&s->pspans[best])->set, 1,
                                 KIT_MASS_CAP) : 0;
        } else {
            for (unsigned j = ext->ver_lo; j < (unsigned)ext->ver_lo + ext->ver_len; j++)
                h = (h * kit_mass(rate, rs->set[j], 1, KIT_MASS_CAP) + 999999u) / 1000000u;
        }
        if (start_set) m = kit_mass(rate, start_set, 1, KIT_MASS_CAP);
        if (s->head_max == MF_HEAD_MAX_UNBOUNDED) out->landmark = 0;
        else if (h == 0) out->landmark = 1;
        else if (k * h >= 1000000u) out->landmark = 0;
        else out->landmark = (int8_t)((1000000u - k * h) * m > 1000000u * h);
    }
}

/* ---- THE CHOICE TABLE `pc` (R-55 LC-1b) -------------------------------------
 *
 * landctx_design.md rev 3.1, "The landmark, the order and the decision" and
 * "The CHOICE table `pc`": does the landmark's render check the context its
 * entry states? A first-match table of two rows walked by kit_walk, asked
 * ONCE per site of THE ASK POPULATION (rule P1, the asker's precondition:
 * kit_pc_asks), at the define, at the first point where its last input is
 * fixed (precheck.c's define for the member landmark; the FUNC's decide half
 * for the run landmark; the define's close where the render row is not a
 * landmark row). Its input is fixed BEFORE it: the render row (the arms
 * walk's), the FUNC's BODY row and rungs. THE FIREWALL: no answer of it
 * crosses up (mf_class, the picks, the links, the rendered parts' terms are
 * all decided without it); it changes WHICH HIT the landmark keeps. The
 * rules, each a reason PCTX names (`why`):
 *   P2 (deny)   PC1's options.def row, `--memfn=no-pres-ctx` (the walk's
 *               deny test, kit_walk);
 *   P3 (render) the render row keeps the landmark: precheck_assign_byte
 *               (part 0) or precheck_assign (the FUNC part), the two arms
 *               (by pointer) whose use assigns the landmark's hit; anything
 *               else, the generic row above all, renders `preds` only;
 *   P4 (body, rung) at a run landmark, a BODY row whose candidate is its
 *               own checked scan's (ofsskip.c's `checks_cand` flag, read by
 *               contract: fn_body_checks) AND no rung: a SIMD rung's
 *               helpers and fn-mfind check nothing, so every level returns
 *               the same candidate. A member landmark has no BODY (none
 *               passes).
 * PC1 holds iff P2-P4 hold; PC2 always holds. No narrowing form (D212).
 * pc1_why is P3-P4's one home: PC1's predicate is "it names no reason", and
 * a PC2 record's `why` is the walk's deny (P2, kit_row_denied) or else it. */

enum { PC_ROW_CHECK, PC_ROW_SKIP };     /* pc_rows[]'s order */

typedef struct {
    const arm           *render;    /* the render row (the site's arm) */
    const gate_contract *body;      /* the FUNC's BODY row's, NULL: none */
    unsigned             rungs;
} pc_in;

/* The first of P3, P4 that fails, as its PCTX `why`, or KIT_PCW_NONE. */
static int pc1_why(const pc_in *x)
{
    if (x->render != &precheck_assign_byte_arm && x->render != &precheck_assign_arm)
        return KIT_PCW_RENDER;
    if (x->body && !fn_body_checks(x->body)) return KIT_PCW_BODY;
    if (x->rungs) return KIT_PCW_RUNG;
    return KIT_PCW_NONE;
}

static int pc1_holds(const void *v)
{
    return pc1_why(v) == KIT_PCW_NONE;
}

static int pc2_holds(const void *v)
{
    (void)v;
    return 1;
}

/* The rows' contracts: the decision reads no site field beyond what the
 * render row's own contract already declined on (THE FLOOR's one home is the
 * render rows' `[FLD_floor] = 0` cells, P3 by construction), so each row
 * serves every class of every field. PC1's `uses` are the hooks its member
 * render reads at the use (landmark: s, n, lo, result); the run render reads
 * none beyond its FUNC's. */
#define PC_SERVES \
    [FLD_form] = MF_ANY, [FLD_op] = MF_ANY, [FLD_handoff] = MF_ANY, \
    [FLD_reverse] = MF_ANY, [FLD_empty] = MF_ANY, [FLD_end_back] = MF_ANY, \
    [FLD_pred] = MF_ANY, [FLD_preds] = MF_ANY, [FLD_ret_pred] = MF_ANY, \
    [FLD_guard_by_caller] = MF_ANY, [FLD_on_miss_leaves] = MF_ANY, \
    [FLD_count_by_caller] = MF_ANY, [FLD_span_hi] = MF_ANY, [FLD_denies] = MF_ANY, \
    [FLD_policy] = MF_ANY, [FLD_target] = MF_ANY, [FLD_fn_ref] = MF_ANY, \
    [FLD_table_ref] = MF_ANY, [FLD_fold_kind] = MF_ANY, [FLD_stride] = MF_ANY, \
    [FLD_decl_point] = MF_ANY, [FLD_body] = MF_ANY, [FLD_site_kind] = MF_ANY, \
    [FLD_layer] = MF_ANY, [FLD_need] = MF_ANY, \
    [FLD_s] = MF_ANY, [FLD_n] = MF_ANY, [FLD_lo] = MF_ANY, [FLD_floor] = MF_ANY, \
    [FLD_result] = MF_ANY, [FLD_result_decl] = MF_ANY, [FLD_miss] = MF_ANY, \
    [FLD_on_miss] = MF_ANY, [FLD_step] = MF_ANY, [FLD_more] = MF_ANY, \
    [FLD_peek] = MF_ANY, [FLD_count] = MF_ANY, [FLD_count_start] = MF_ANY, \
    [FLD_on_cand] = MF_ANY, [FLD_on_cand_reach] = MF_ANY, [FLD_member] = MF_ANY, \
    [FLD_table_name] = MF_ANY, [FLD_fn_name] = MF_ANY, [FLD_note] = MF_ANY, \
    [FLD_note_tag] = MF_ANY, [FLD_indent] = MF_ANY, [FLD_comment_tier] = MF_ANY, \
    [FLD_ref] = MF_ANY, [FLD_reflen] = MF_ANY, [FLD_fold] = MF_ANY, \
    [FLD_start] = MF_ANY, [FLD_moved] = MF_ANY, [FLD_cursor] = MF_ANY, \
    [FLD_run] = MF_ANY, [FLD_run_len] = MF_ANY, [FLD_alts] = MF_ANY, \
    [FLD_entry] = MF_ANY, [FLD_span_start] = MF_ANY, [FLD_core] = MF_ANY, \
    [FLD_verify] = MF_ANY, [FLD_toffer] = MF_ANY, [FLD_wfloor] = MF_ANY,

static const gate_use pc1_uses[] = {
    /* precheck.c landmark: the loop reads s, n, lo and assigns result */
    { CM(STMT), CM(ASSIGN), MF_PH_USE, FM(s) | FM(n) | FM(lo) | FM(result), GATE_ALWAYS },
};

static const gate_contract pc1_ct = {
    "pc", "PC1", pc1_uses, sizeof pc1_uses / sizeof pc1_uses[0], { PC_SERVES }
};
static const gate_contract pc2_ct = { "pc", "PC2", NULL, 0, { PC_SERVES } };
#undef PC_SERVES

static const struct {
    const gate_contract *ct;
    int (*holds)(const void *x);
    const char *opt;            /* options.def row, denied by `no-<opt>` */
} pc_rows[] = {
    [PC_ROW_CHECK] = { &pc1_ct, pc1_holds, "pres-ctx" },    /* ctx-check */
    [PC_ROW_SKIP]  = { &pc2_ct, pc2_holds, NULL },          /* ctx-skip, the total default */
};
#define NPC (sizeof pc_rows / sizeof pc_rows[0])

static const gate_contract *pc_ct(size_t i) { return pc_rows[i].ct; }
static int pc_row_holds(size_t i, const void *x) { return pc_rows[i].holds(x); }
static const char *pc_opt(size_t i) { return pc_rows[i].opt; }
static const kit_table pc_table = { "pc", NPC, pc_ct, NULL, NULL, pc_row_holds, pc_opt };

const gate_contract *pc_row_contract(size_t i)
{
    return i < NPC ? pc_rows[i].ct : NULL;
}

/* kit.h. THE ASK POPULATION (rule P1): a landmark entry (`ret_pred` names
   one, kit_pres_landmark) stating a context (w >= 1). */
int kit_pc_asks(const mf_site *s, const mf_class *cls)
{
    int lm = kit_pres_landmark(s, cls);
    if (lm < 0) return 0;
    kit_ctx c;
    kit_pres_ctx(s, (unsigned)lm, &c);
    return c.w >= 1;
}

/* kit.h. */
int kit_pc_ask(mf_art *art, uint32_t handle, int lm, const struct arm *render,
               const gate_contract *body, unsigned rungs)
{
    site_rec *r = &art->sites[handle - 1];
    const mf_site *s = &r->site;
    if (r->pc.decided)
        return kit_fail(art, "presence: the `pc` table asked twice for one site");
    if (lm < 0 || (unsigned)lm >= s->npspan)
        return kit_fail(art, "presence: the `pc` table asked with no landmark entry");
    kit_ctx c;
    kit_pres_ctx(s, (unsigned)lm, &c);
    if (c.w < 1 || c.w > MF_MAX_BACK)
        return kit_fail(art, "presence: the `pc` table asked with no stated context");
    pc_in x = { render, body, rungs };
    gate_in in = { .s = s, .art = art };
    gate_tctx tc = { art, "pc", handle, MF_PH_DEFINE, &in, 0, 0, 0, NULL };
    gate_verdict why = { 0, 0 };
    size_t i = kit_walk(&pc_table, 0, &in, MF_PH_DEFINE, art->denies, &x, &tc, &why);
    if (i >= NPC) return kit_fail(art, "presence: no `pc` row serves the site");
    r->pc.decided = 1;
    r->pc.row = i == PC_ROW_CHECK ? KIT_PC1 : KIT_PC2;
    r->pc.entry = (uint8_t)lm;
    r->pc.rungs = (uint8_t)rungs;
    for (size_t k = 0; kit_arm_contract(k); k++)
        if (kit_arm_contract(k) == render->ct) r->pc.render = (uint8_t)(k + 1);
    for (size_t k = 0; body && fn_row_contract(k); k++)
        if (fn_row_contract(k) == body) r->pc.body = (uint8_t)(k + 1);
    if (r->pc.row == KIT_PC2) {
        r->pc.why = kit_row_denied(&pc_table, PC_ROW_CHECK, &in, art->denies) ? KIT_PCW_DENY
                                                                              : pc1_why(&x);
        return 0;
    }
    /* PC1: the context, copied once into the art's arena; the renders read
       the copy, never host storage at the use */
    kit_ctx *cp = art->a->alloc(art->a->u, sizeof *cp);
    if (!cp) return kit_fail(art, "presence: out of memory");
    *cp = c;
    for (unsigned j = 0; j < c.w; j++) {
        uint8_t *set = art->a->alloc(art->a->u, 32);
        if (!set) return kit_fail(art, "presence: out of memory");
        memcpy(set, c.set[j], 32);
        cp->set[j] = set;
    }
    r->pc.ctx = cp;
    r->pc.checked = (uint8_t)((1u << c.w) - 1u);
    r->pc.why = KIT_PCW_NONE;
    return 0;
}

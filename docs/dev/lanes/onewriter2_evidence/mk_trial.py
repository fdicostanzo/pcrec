"""onewriter2: makes trial.diff from this tree's emit_finish.c and emit_dfa.c, finish.inc, walker.inc and state_code.[ch].   mk_trial.py
The group step is ALWAYS written by the shared writer; the walker by OW_FORM: unset today's text, S the new text, N the same with the search body kept out of line."""
import difflib, os
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); R = lambda f: open(f).read(); out = []
def edit(path, subs, cut=()):
    a = t = R(W + '/' + path)
    for x, y in cut: i = t.index(x); t = t[:i] + t[t.index(y, i):]
    for x, y in subs: assert t.count(x) == 1, (path, t.count(x), x); t = t.replace(x, y)
    out.extend(difflib.unified_diff(a.splitlines(1), t.splitlines(1), 'a/' + path, 'b/' + path))
def new(path, text): L = text.splitlines(1); out.extend(['--- /dev/null\n', '+++ b/%s\n' % path, '@@ -0,0 +1,%d @@\n' % len(L)] + ['+' + l for l in L])
edit('src/gen/emit_finish.c', [
    ('#include "gen/clskit.h"\n', '#include "gen/state_code.h"\n'),
    ('/* Refuses the pattern where the walk\'s text alone', R(H + '/finish.inc') + '\n/* Refuses the pattern where the walk\'s text alone'),
    (': plus(w, reg(w, c[PCREC_MV_SRC]), c[PCREC_MV_K]);', ': plus(w, w->m->reg[c[PCREC_MV_SRC]], c[PCREC_MV_K]);'),
    ('    StrBuf defs = pcrec_sb_scratch(&cx->arena), b = pcrec_sb_scratch(&cx->arena);\n    int *queue = pcrec_scope_malloc(&sc, (size_t)d->n * sizeof(int));\n    uint8_t *queued = pcrec_scope_calloc(&sc, (size_t)d->n, 1);\n',
     '    StrBuf defs = pcrec_sb_scratch(&cx->arena), b = pcrec_sb_scratch(&cx->arena);\n'),
    ('    int *out = pcrec_scope_malloc(&sc, (size_t)(f->regs.nreading + 1) * sizeof(int));\n    uint8_t *said = pcrec_scope_calloc(&sc, (size_t)f->regs.nreading + 1, 1);\n', ''),
    ('''    Fin w = { .cx = cx, .sc = &sc, .d = d, .f = f, .p = cx->opt->prefix,
              .defs = &defs, .b = &b, .queue = queue, .queued = queued,
              .used = used, .out = out, .said = said };
    list_bytes(&w);
    find_used(&w, first, last);
''', '''    Fin w = { .cx = cx, .sc = &sc, .d = d, .f = f, .p = cx->opt->prefix, .b = &b, .used = used };
    find_used(&w, first, last);
    /* the lists without the registers that nobody reads */
    const PcrecMarkRegs *r = &f->regs;
    int *op = pcrec_scope_malloc(&sc, (size_t)(r->opoff[r->nlist] + 1) * sizeof(int)), *off = pcrec_scope_malloc(&sc, (size_t)(r->nlist + 1) * sizeof(int)), nop = 0;
    for (int l = 0; l < r->nlist; l++) {
        off[l] = nop;
        for (int i = r->opoff[l]; i < r->opoff[l + 1]; i += PCREC_MO_CELLS)
            if (used[r->op[i]]) { memcpy(op + nop, r->op + i, PCREC_MO_CELLS * sizeof(int)); nop += PCREC_MO_CELLS; }
    }
    off[r->nlist] = nop;
    const char **reg = pcrec_arena_alloc(&cx->arena, (size_t)(r->nreg + 1) * sizeof *reg);
    for (int i = 0; i <= r->nreg; i++) reg[i] = pcrec_sb_fragf(&cx->arena, "r%d", i);
    CodeOut out = { .defs = &defs, .b = &b };
    CodeMachine m = { .cx = cx, .nstate = d->n, .nreading = r->nreading, .cls = d->clsmap, .ncls = d->ncls, .op = op, .opoff = off, .reg = reg, .end = "match_end", .text_end = "subject_length",
                      .match_start = "match_start", .fail = "lost", .done = "lost", .stem = pcrec_sb_fragf(&cx->arena, "%s__groups", w.p), .unit_c = getenv("OW_FORM") != NULL, .state = state_record, .who = &w };
    w.m = &m;
    struct CodeW *cw = pcrec_code_open(&m, &sc, &out);
'''),
    ('        write_start(&w, 1, "        ");\n', '        start_record(&w, cw, 1, "        ");\n'),
    ('''    write_start(&w, first, "    ");
    for (int i = 0; i < w.nqueue; i++) {
        write_state(&w, w.queue[i]);
        stop_if_too_long(&w);
    }
    for (int i = 0; i < w.nout; i++) write_reading(&w, w.out[i]);
    stop_if_too_long(&w);
    if (w.lost) pcrec''', '''    start_record(&w, cw, first, "    ");
    while (pcrec_code_next(cw)) stop_if_too_long(&w);
    for (int i = 0; i < out.nreading; i++) write_reading(&w, out.reading[i]);
    stop_if_too_long(&w);
    if (out.failed) pcrec'''),
    ('#include <string.h>\n', '#include <stdlib.h>\n#include <string.h>\n')],
    cut=[('/* The steps out of a state that go', '/* Refuses the pattern where the walk\'s text alone')])
edit('src/gen/emit_dfa.c', [
    ('#include "gen/clskit.h"\n', '#include "gen/clskit.h"\n#include "gen/state_code.h"\n#include "opt/mark_regs.h"\n') if '#include "gen/clskit.h"\n' in R(W + '/src/gen/emit_dfa.c') else ('#include <string.h>\n', '#include <string.h>\n#include "gen/state_code.h"\n#include "opt/mark_regs.h"\n'),
    ("/* Emits the ENG_ATTEMPT engine's whole search function `fn`", R(H + '/walker.inc') + "\n/* Emits the ENG_ATTEMPT engine's whole search function `fn`"),
    ('    return !cx->job->comp_shell && cand_route_of(cx) == CAND_ROUTE_ATTEMPT;\n',
     '    const char *ow = getenv("OW_FORM"); if (ow && *ow == \'S\') return false;\n    return !cx->job->comp_shell && cand_route_of(cx) == CAND_ROUTE_ATTEMPT;\n'),
    # N: the hybrid's prefilter out of line too, as gcc leaves today's
    ('    pcrec_part_head_mark(cx, c, ent);\n    /* [U3 3d-C]', '    { const char *ow = getenv("OW_FORM"); if (ow && *ow == \'N\' && ent == PCREC_ENTRY_PREFILTER && cand_route_of(cx) == CAND_ROUTE_ATTEMPT) pcrec_sb_puts(c, "__attribute__((noinline)) "); }\n    pcrec_part_head_mark(cx, c, ent);\n    /* [U3 3d-C]'),
    ("    const char *first = attempt_entry(cx, fn, ent);\n\n    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);\n    pcrec_sb_puts(c, \"    /* ---- STATE", '''    const char *ow_f = getenv("OW_FORM"); const bool ow = ow_f && *ow_f;
    if (ow) {
        StrBuf defs = pcrec_sb_scratch(&cx->arena), st = pcrec_sb_scratch(&cx->arena), b = pcrec_sb_scratch(&cx->arena);
        bool g = pcrec_dfa_needs_gseed(d), gt = g && pcrec_dfa_gseed_varies(d);
#ifdef PCREC_NO_GSTART
        g = gt = false;
#endif
        CandSel sel = { .cx = cx, .d = d, .us = NULL, .forward = true, .st = -1, .route = CAND_ROUTE_ATTEMPT };
        walk_write(cx, d, &defs, &st, &b, pcrec_dfa_needs_seed(d), g, gt, cand_select(CAND_SLOT_BOUND, &sel, pcrec_cx_denies(cx))->u.bound.one);
        pcrec_tbl_emit(cx, c);
        if (defs.len) pcrec_sb_puts(c, defs.p);
        ow_text.start = st.p; ow_text.b = b.p;
    }
    const char *first = attempt_entry(cx, fn, ent);

    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c, "    /* ---- STATE'''),
    ('               "     * row, so a step is a computed goto.\\n"\n', '               "     * row, so a step is a jump.\\n"\n'),
    ('    emit_u8_table(c, p, "byte_class", d->clsmap, 256);\n\n    /* [M6.2 wave B] this engine', '    if (!ow) emit_u8_table(c, p, "byte_class", d->clsmap, 256);\n\n    /* [M6.2 wave B] this engine'),
    ('    if (acc2) {\n        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);\n        pcrec_sb_puts(c, "    /* 1 where a match may end', '    if (acc2 && !ow) {\n        pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);\n        pcrec_sb_puts(c, "    /* 1 where a match may end'),
    ('    if (d->n > 0 && !pcrec_entry_is_body(cx, ent)) cx->job->pl.uncopyable', '    if (!ow && d->n > 0 && !pcrec_entry_is_body(cx, ent)) cx->job->pl.uncopyable'),
    ('    for (int i = 0; i < d->n; i++) {\n        pcrec_sb_printf(c, "    static const void *const %s_targets_%d', '    for (int i = 0; i < (ow ? 0 : d->n); i++) {\n        pcrec_sb_printf(c, "    static const void *const %s_targets_%d'),
    ('    if (seed) {\n        pcrec_sb_printf(c, "    static const void', '    if (seed && !ow) {\n        pcrec_sb_printf(c, "    static const void'),
    ('    if (gtbl) {\n        pcrec_sb_printf(c, "    static const void', '    if (gtbl && !ow) {\n        pcrec_sb_printf(c, "    static const void'),
    ('    pcrec_sb_printf(c, "    for (start = %s; start <= start_max; start++) {\\n", first);\n', '''    const bool ow_one = ow && a_bot && ow_drop != '7';
    if (ow_one) pcrec_sb_printf(c, "    start = %s;\\n    if (start <= start_max) do {\\n", first);
    else pcrec_sb_printf(c, "    for (start = %s; start <= start_max; start++) {\\n", first);
'''),
    ('    pcrec_sb_puts(c, "        size_t scan_position = start;\\n"\n               "        size_t last_accept_position = (size_t)-1;\\n");\n', '''    if (ow) { pcrec_sb_puts(c, "        size_t at = start, last = (size_t)-1;\\n        const size_t end = subject_length;\\n        (void)subject; (void)end;\\n"); if (ow_text.start) pcrec_sb_puts(c, ow_text.start); if (ow_text.b) pcrec_sb_puts(c, ow_text.b); }
    else pcrec_sb_puts(c, "        size_t scan_position = start;\\n"
               "        size_t last_accept_position = (size_t)-1;\\n");
'''),
    ('    if (gseed) {\n        pcrec_sb_puts(c, "        goto *((start == 0) ? ");', '    if (ow) ;\n    else if (gseed) {\n        pcrec_sb_puts(c, "        goto *((start == 0) ? ");'),
    ('    for (int i = 0; i < d->n; i++) {\n        const DState *st = &d->st[i];\n        /* labels marked unused: EOL', '    for (int i = 0; i < (ow ? 0 : d->n); i++) {\n        const DState *st = &d->st[i];\n        /* labels marked unused: EOL'),
    ('''    pcrec_sb_printf(c, "%s_dead: __attribute__((unused));\\n", p);
    pcrec_sb_printf(c, "%s_done:\\n", p);
    pcrec_sb_puts(c, "        if (__builtin_expect(last_accept_position != (size_t)-1, 0)) {\\n");
    emit_search_success(cx, c, "start", "last_accept_position", "            ");
    pcrec_sb_puts(c, "        }\\n"
               "    }\\n"
''', '''    if (ow && ow_drop == 'b') pcrec_sb_puts(c, "        goto done;\\nnone:\\n        last = (size_t)-1;\\n");
    if (ow) pcrec_sb_puts(c, "done:\\n        if (__builtin_expect(last != (size_t)-1, 0)) {\\n");
    else {
    pcrec_sb_printf(c, "%s_dead: __attribute__((unused));\\n", p);
    pcrec_sb_printf(c, "%s_done:\\n", p);
    pcrec_sb_puts(c, "        if (__builtin_expect(last_accept_position != (size_t)-1, 0)) {\\n");
    }
    emit_search_success(cx, c, "start", ow ? "last" : "last_accept_position", "            ");
    pcrec_sb_puts(c, ow_one ? "        }\\n    } while (0);\\n" : "        }\\n"
               "    }\\n");
    pcrec_sb_puts(c,
''')])
new('src/gen/state_code.h', R(H + '/state_code.h')); new('src/gen/state_code.c', R(H + '/state_code.c'))
open(H + '/trial.diff', 'w').writelines(out)

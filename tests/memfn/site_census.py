"""C17's dynamic half: the corpus-pass census ([MEMFN], integration.md
§R4.3.4 rule 2; R4c, Q3).

RULE 2: a site reaches the kit (`mf_define` / `mf_emit`) with no `delegated`
manifest row. The site is identified by the pcrec FUNCTION that makes the call
(a manifest row names its emitters and companions; after a step's REPLACE the
emitters column names the pcrec site builders, Q4), and the calls are COUNTED
over a corpus compile pass:

  1. static discovery (`find_callers`): every `mf_define(` / `mf_emit(` call
     under src/, attributed to its enclosing function. This is the key the
     rev-3 text got wrong (`mf_emit_site(` names nothing in the API);
  2. a TRACED build (`build_traced`): the caller files are recompiled with a
     shim that logs (kind, file, function) before forwarding to the kit, then
     relinked over a copy of build/libpcrec.a. The shim is this check's own
     (never src/'s), so pcrec grows no tracing hook;
  3. the corpus pass (`corpus_patterns`, `run_corpus`): the patterns of the
     tests' .rxt files, deterministically sampled, compiled by the traced
     binary; the trace file gives the sites rendered per compile;
  4. the verdict (`verdict`): every function seen calling the kit must be
     named by a `delegated` row (an unlisted site), and every `delegated`
     row must be REACHED by at least one call over the corpus (a delegation
     nothing renders is a vacuous row; K35's reach).

PCREC'S DOORS (R4c FIX): pcrec's builders do not call `mf_define` directly;
they call a pcrec function that checks the description against
DELEG_SITES (C10), makes the sink and forwards (`pcrec_memfn_define`, and
since M1b `pcrec_memfn_emit` for the VMRUN site's one-call EXPR;
src/gen/memfn_sites.c). A door is plumbing every site shares, so it is not
a site: the SITE is the door's caller. `DOORS` names each door and the
header that declares it (the shim must see the prototype before it wraps
the name). The door is held to account both ways: statically, a listed
door that no longer calls the kit is stale (red), and a door's callers are
held to the same row rule as direct kit callers; dynamically, per compile,
the kit calls made INSIDE doors must equal the door calls traced at their
callers (`door accounting`), so a door call the shim missed, or a kit call
a door made on nobody's behalf, is red rather than unattributed.

THE KIND (R17-b' B2, [rev3 A8]): each trace record carries two more fields,
`site` (the DELEG_SITES row id of a door call; `-` for a kit call) and
`site_kind` (the mf_site_kind NAME the caller stated in the mf_site it passed
the door; `-` for a kit call). `door_kinds` folds the door records into
{DELEG row id: {kinds stated over the pass}}, which site_manifest_check.py's
rule 5 compares with the manifest's `kinds` column. The shim is this check's
own (the names come from memfn.h's enum, read at build time), so pcrec grows
no tracing line.

UNREACHED, LOUDLY: with no caller under src/ and no `delegated` row the half
has nothing to count; the caller prints that, and it is never a pass.
The mechanism is exercised on a SYNTHETIC caller every run (`selftest`), so
"UNREACHED" says "no pcrec site yet", never "the census machinery is broken".
"""

import os
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c17_lex import _name_from_header  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib"))
import list_files  # noqa: E402  (D209 item 4: the EXACT population pins, tests/lib/populations.tsv)

CALL_RX = re.compile(r'\bmf_(define|emit)\s*\(')
# pcrec's doors over mf_define: name -> the header that declares it (see the
# module docstring). A door is renamed or added in the same change as this.
DOORS = {'pcrec_memfn_define': 'gen/memfn_sites.h',
         'pcrec_memfn_emit': 'gen/memfn_sites.h'}       # M1b: VMRUN
DOOR_RX = re.compile(r'\b(' + '|'.join(DOORS) + r')\s*\(')
CORPUS_CAP = 300            # compiles per pass
# Fixed witnesses appended to the strided sample: the sample's stride alignment
# moves with ANY corpus edit above a pattern (l1tri2, 2026-11-19: one added
# block dropped the only DFA_HAT-stating pattern from the 300), so a kind the
# manifest lists must not depend on where the stride lands. Each row names the
# kind it guarantees.
CORPUS_WITNESSES = (
    r'\b(?:true|false|null)\b',   # PF/DFA_HAT: the start-set DFA hat (tests/startset [dfa-wit])
    r'(?m)^item',                   # MLINE/DFA_ATTEMPT: multiline line-start find (tests/litscan/handoff.rxt)
    r'\w+@\w+',                    # LMHIT/DFA_SCAN: the landmark walk's hits (dropped by the three patterns PAIR adds)
)
CORPUS_FLOOR = 100          # K35: a pass that compiled fewer is not a census
# THE PASS'S CONFIGURATIONS, one row each, every corpus pattern compiled under
# each. The traced binary is the test harness's build (cli/main.c with
# -DPCREC_HARNESS, which with no lever compiles exactly as build/pcrec), so a
# site routed only by a harness lever is reached through its row here rather
# than read as unreached ([KIT-VERIFY] Z2: the `cover` REPORT site, routed by
# --harness=kit-proof alone, kit_proof.md §7). A new routed site adds a row.
PASS_CONFIGS = (
    ('default', []),
    ('kit-proof', ['--harness=kit-proof']),
)


def strip_c(text):
    def blank(m):
        return re.sub(r'[^\n]', ' ', m.group(0))
    return re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'',
                  blank, text, flags=re.S)


def callers_in_text(text, rx=CALL_RX):
    """{enclosing definition: number of calls matching `rx`} (default: the
    kit's mf_define/mf_emit). A door's own definition header is not a call:
    only matches inside a function body count."""
    code = strip_c(text)
    out, depth, head, name = {}, 0, 0, None
    events = sorted([(m.start(), 'call') for m in rx.finditer(code)] +
                    [(i, c) for i, c in enumerate(code) if c in '{};'])
    for at, what in events:
        if what == '{':
            if depth == 0:
                name = _name_from_header(re.sub(r'^\s*#[^\n]*', '', code[head:at], flags=re.M))
            depth += 1
        elif what == '}':
            depth = max(0, depth - 1)
            if depth == 0:
                head, name = at + 1, None
        elif what == ';':
            if depth == 0:
                head = at + 1
        elif depth > 0:
            key = name if name else '<file scope>'
            out[key] = out.get(key, 0) + 1
    return out


def find_callers(root, rx=CALL_RX):
    """{relative file: {function: calls}} for every C file under src/."""
    res = {}
    nwalked = 0
    for dp, _dns, fns in os.walk(os.path.join(root, 'src')):
        for fn in sorted(fns):
            if not fn.endswith('.c'):
                continue
            nwalked += 1
            path = os.path.join(dp, fn)
            with open(path, encoding='utf-8', errors='replace') as fh:
                c = callers_in_text(fh.read(), rx)
            if c:
                res[os.path.relpath(path, root)] = c
    list_files.pin('src_c', nwalked)    # every src/ .c file read, EXACT (a lost or new file: re-pin in the same change)
    return res


def find_door_callers(root):
    """{relative file: {function: door calls}}: the sites behind pcrec's
    doors."""
    return find_callers(root, DOOR_RX)


# a trace record: kind, file, func, site, site_kind (the last two `-` unless a door call)
SHIM_H = r'''/* C17 census trace shim (generated by tests/memfn/site_census.py) */
#include <stddef.h>
void c17_trace(const char *kind, const char *file, const char *func,
               const char *site, const char *site_kind);
#undef mf_define
#undef mf_emit
#define mf_define(...) (c17_trace("define", __FILE__, __func__, "-", "-"), MF_NS(define)(__VA_ARGS__))
#define mf_emit(...)   (c17_trace("emit",   __FILE__, __func__, "-", "-"), MF_NS(emit)(__VA_ARGS__))
'''

def door_shim(doors):
    """The door half of the shim, for a file that CALLS the doors and defines
    none: each door's header first (its prototype must not be wrapped), then
    a self-referential macro that logs the caller and forwards."""
    out = ['/* C17 census door shim (generated by tests/memfn/site_census.py) */']
    for d in doors:
        out.append('#include "%s"' % DOORS[d])
    out.append('const char *c17_kind_name(unsigned k);')
    out.append('void c17_trace(const char *kind, const char *file, const char *func, '
               'const char *site, const char *site_kind);')
    # both doors take (cx, id, s, ...): log the row id and the kind `s` states,
    # evaluating each argument once
    for d in doors:
        out.append('#define %s(cx_, id_, s_, ...) ({ __auto_type c17_cx = (cx_); '
                   '__auto_type c17_id = (id_); const mf_site *c17_s = (s_); '
                   'c17_trace("door", __FILE__, __func__, pcrec_deleg_sites[c17_id].id, '
                   'c17_kind_name(c17_s->site_kind)); '
                   '%s(c17_cx, c17_id, c17_s, __VA_ARGS__); })' % (d, d))
    return '\n'.join(out) + '\n'


def shim_c(kinds):
    """The shim's C: the trace writer and the kind-name table, from the
    mf_site_kind names `kinds` (memfn.h's enum, read by the caller)."""
    cases = ''.join('    case MF_SK_%s: return "%s";\n' % (k, k) for k in sorted(kinds))
    return ('''#include <stdio.h>
#include <stdlib.h>
#include "memfn.h"
const char *c17_kind_name(unsigned k)
{
    switch (k) {
''' + cases + '''    default: return "?";
    }
}
void c17_trace(const char *kind, const char *file, const char *func,
               const char *site, const char *site_kind)
{
    const char *p = getenv("C17_TRACE_FILE");
    FILE *f = p ? fopen(p, "a") : NULL;
    if (!f) return;
    fprintf(f, "%s\\t%s\\t%s\\t%s\\t%s\\n", kind, file, func, site, site_kind);
    fclose(f);
}
''')


def mf_site_kinds(root):
    """The consumer-kind vocabulary: memfn.h's mf_site_kind enum (MF_SK_*
    without the prefix), read from the header, not from the manifest."""
    with open(os.path.join(root, 'memfn', 'include', 'memfn.h'), encoding='utf-8') as fh:
        return set(re.findall(r'\bMF_SK_([A-Z_]+)\b', fh.read()))


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def build_traced(root, cc, files, tmp, door_files=()):
    """Recompile `files` (kit callers) and `door_files` (door callers) with
    the shim over a copy of build/libpcrec.a and link cli/main.c as the test
    harness (PASS_CONFIGS); returns
    (binary, None) or (None, why). A door caller that also DEFINES a door
    cannot be traced this way and is refused."""
    lib = os.path.join(root, 'build/libpcrec.a')
    if not os.path.isfile(lib):
        return None, 'build/libpcrec.a is absent: run `make` first'
    hdr = os.path.join(tmp, 'c17_shim.h')
    with open(hdr, 'w') as fh:
        fh.write(SHIM_H)
    shim_src = os.path.join(tmp, 'c17_shim.c')
    with open(shim_src, 'w') as fh:
        fh.write(shim_c(mf_site_kinds(root)))
    kit_h = os.path.join(root, 'memfn/include/memfn.h')
    inc = ['-I' + os.path.join(root, 'lib'), '-I' + os.path.join(root, 'src')]
    members = run(['ar', 't', lib]).stdout.split()
    objs = [os.path.join(tmp, 'c17_shim.o')]
    r = run([cc, '-O1', '-std=gnu11', '-I' + os.path.join(root, 'memfn/include'), '-c', '-o',
             objs[0], shim_src])
    if r.returncode:
        return None, 'shim does not compile: ' + r.stderr[:200]
    dhdr = os.path.join(tmp, 'c17_door_shim.h')
    with open(dhdr, 'w') as fh:
        fh.write(door_shim(sorted(DOORS)))
    olds = []
    for f in sorted(set(files) | set(door_files)):
        base = os.path.splitext(os.path.basename(f))[0] + '.o'
        if members.count(base) != 1:
            return None, 'archive member %s is not unique (%d)' % (base, members.count(base))
        extra = []
        if f in door_files:
            with open(os.path.join(root, f), encoding='utf-8', errors='replace') as fh:
                code = strip_c(fh.read())
            if re.search(r'^[^\s#][^;{]*\b(' + '|'.join(DOORS) + r')\s*\([^;]*\{', code, re.M):
                return None, '%s both defines and calls a door: cannot trace its callers' % f
            extra = ['-include', dhdr]
        o = os.path.join(tmp, 'tr_' + base)
        r = run([cc, '-O1', '-std=gnu11'] + inc + ['-include', kit_h, '-include', hdr] + extra +
                ['-c', '-o', o, os.path.join(root, f)])
        if r.returncode:
            return None, '%s does not compile with the shim: %s' % (f, r.stderr[:300])
        shutil.copy(o, os.path.join(tmp, base))
        olds.append(base)
        objs.append(os.path.join(tmp, base))
    tlib = os.path.join(tmp, 'libtraced.a')
    shutil.copy(lib, tlib)
    if run(['ar', 'd', tlib] + olds).returncode:
        return None, 'ar d failed'
    if run(['ar', 'rs', tlib] + objs).returncode:
        return None, 'ar r failed'
    exe = os.path.join(tmp, 'pcrec_traced')
    r = run([cc, '-O1', '-std=gnu11', '-DPCREC_HARNESS'] + inc + ['-o', exe, os.path.join(root, 'cli/main.c'), tlib])
    if r.returncode:
        return None, 'traced link failed: ' + r.stderr[:300]
    return exe, None


def corpus_patterns(root):
    """Deterministic sample of the .rxt corpus's `pattern` lines."""
    pats = []
    for dp, dns, fns in os.walk(os.path.join(root, 'tests')):
        dns[:] = sorted(d for d in dns if d != 'memfn')
        for fn in sorted(fns):
            if fn.endswith('.rxt'):
                with open(os.path.join(dp, fn), encoding='utf-8', errors='replace') as fh:
                    for line in fh:
                        if line.startswith('pattern '):
                            pats.append(line[8:].rstrip('\n'))
    seen, uniq = set(), []
    for p in pats:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    step = max(1, len(uniq) // CORPUS_CAP)
    out = uniq[::step][:CORPUS_CAP]
    return out + [w for w in CORPUS_WITNESSES if w not in out]


def run_corpus(exe, pats, tmp):
    """Compile every pattern under every PASS_CONFIGS row; returns (compiles ok,
    [per-compile trace rows], [per-compile config class: `harness` when the row
    carries a --harness= lever, else `shipped`])."""
    trace = os.path.join(tmp, 'trace.tsv')
    out = os.path.join(tmp, 'out.c')
    per, tags, okc = [], [], 0
    for p, (_, lever) in ((p, c) for p in pats for c in PASS_CONFIGS):
        if os.path.exists(trace):
            os.remove(trace)
        env = dict(os.environ, C17_TRACE_FILE=trace)
        try:
            r = subprocess.run([exe] + lever + ['--features', 'all', '-p', 'rx', '-o', out,
                                                '--pattern', p],
                               capture_output=True, env=env, timeout=30)
        except subprocess.TimeoutExpired:
            continue
        if r.returncode != 0:
            continue
        okc += 1
        rows = []
        if os.path.exists(trace):
            with open(trace) as fh:
                rows = [l.rstrip('\n').split('\t') for l in fh if l.strip()]
        per.append(rows)
        tags.append(config_class(lever))
    return okc, per, tags


def config_class(lever):
    """`harness` for a PASS_CONFIGS row that passes a --harness= lever (a build
    only the test harness makes), `shipped` for every other row. Derived from
    the lever's spelling, so a row cannot be declared shipped while routing one."""
    return 'harness' if any(a.startswith('--harness=') for a in lever) else 'shipped'


def verdict(per, deleg, doors=DOORS, preview=None, tags=None):
    """per: per-compile [(kind, file, func)]; deleg: {row id: set of functions}.
    A `door` row names a site (its caller); a define/emit row made INSIDE a
    door is the door's forwarding, counted against the door rows of the same
    compile (door accounting), never a site. Returns (problems, stats).

    `preview` ({row id: set of functions}, with `tags`, the per-compile
    config_class list) is the manifest's `preview` rows: sites whose door is
    reached ONLY through the harness lever. They are listed sites like
    `delegated` ones (an unlisted-site rule), but a preview row must be reached
    over a `harness` compile and over NO `shipped` one (rule 4's preview
    clause: the second half is the honesty check, a default build must not
    reach a site the manifest calls unshipped)."""
    preview = preview or {}
    probs = []
    seen = {}
    bad_acct = 0
    for rows in per:
        inside = sum(1 for k, _f, fn, *_ in rows if k != 'door' and fn in doors)
        through = sum(1 for k, _f, _fn, *_ in rows if k == 'door')
        if inside != through:
            bad_acct += 1
        for k, _f, fn, *_ in rows:
            if k != 'door' and fn in doors:
                continue
            seen[fn] = seen.get(fn, 0) + 1
    if bad_acct:
        probs.append('rule 2 (door accounting): in %d compile(s) the kit calls made inside '
                     'pcrec\'s doors (%s) differ from the door calls traced at their callers: '
                     'a door call the shim missed, or a door reaching the kit on no site\'s '
                     'behalf' % (bad_acct, ','.join(sorted(doors))))
    listed = set().union(*deleg.values(), *preview.values()) if (deleg or preview) else set()
    for fn in sorted(seen):
        if fn not in listed:
            probs.append('rule 2: %s reached the kit %d time(s) over the corpus pass with no '
                         '`delegated` row naming it (an unlisted site)' % (fn, seen[fn]))
    for row in sorted(deleg):
        if not (deleg[row] & set(seen)):
            probs.append('rule 2 (reach): `delegated` row %s was never rendered over the corpus '
                         'pass (none of %s called the kit): a delegation nothing renders is '
                         'vacuous, or the corpus lacks its witness'
                         % (row, ','.join(sorted(deleg[row]))))
    pstats = {}
    for row in sorted(preview):
        fns = preview[row]
        both = fns & set().union(*deleg.values()) if deleg else set()
        if both:
            probs.append('rule 4 (preview): row %s names %s, which a `delegated` row names too: its '
                         'harness and shipped renders cannot be told apart'
                         % (row, ','.join(sorted(both))))
        hits = {'harness': 0, 'shipped': 0}
        for rows, tag in zip(per, tags or ['shipped'] * len(per)):
            if any((k == 'door' or fn not in doors) and fn in fns for k, _f, fn, *_ in rows):
                hits[tag] += 1
        pstats[row] = hits
        if hits['shipped']:
            probs.append('rule 4 (preview): `preview` row %s was rendered by %d SHIPPED-config '
                         'compile(s): a default build reaches a site the manifest says only the '
                         'harness lever routes (flip it to `delegated`, or fix the routing)'
                         % (row, hits['shipped']))
        if not hits['harness']:
            probs.append('rule 4 (preview): `preview` row %s was rendered by no harness-config '
                         'compile (none of %s called the kit): the preview is vacuous, or '
                         'PASS_CONFIGS lacks the row that routes it'
                         % (row, ','.join(sorted(fns))))
    calls = [sum(1 for k, _f, fn, *_ in r if k == 'door' or fn not in doors) for r in per]
    stats = {'preview': pstats, 'compiles': len(per), 'calls': sum(calls), 'max': max(calls) if calls else 0,
             'withsite': sum(1 for c in calls if c), 'seen': seen}
    return probs, stats


def door_kinds(per):
    """{DELEG row id: set of mf_site_kind names stated at its door calls over
    the pass}. UNSTATED is not a kind (a builder that states none): it is
    dropped here, by an explicit rule, and a row whose calls all state none
    maps to the empty set."""
    out = {}
    for rows in per:
        for k, _f, _fn, site, sk in (r[:5] for r in rows if len(r) >= 5):
            if k != 'door':
                continue
            ks = out.setdefault(site, set())
            if sk != 'UNSTATED':
                ks.add(sk)
    return out


def selftest(cc):
    """The mechanism on a SYNTHETIC caller: [(ok, message)]."""
    res = []
    # (a) call discovery, with decoys that must not count
    src = ('/* mf_define( in a comment */\n'
           'static const char *s = "mf_emit(";\n'
           'static void builder(mf_art *a) { mf_define(a); { mf_emit(a); } }\n'
           'int other(void) { return 0; }\n')
    got = callers_in_text(src)
    res.append((got == {'builder': 2}, 'selftest: call discovery attributes 2 calls to `builder`, '
                'ignores a comment and a string (got %r)' % got))
    # (b) verdict logic on synthetic traces
    t = [[('define', 'f.c', 'fake_builder', '-', '-')], [], [('emit', 'f.c', 'fake_builder', '-', '-')]]
    p, st = verdict(t, {'ROW': {'fake_builder'}})
    res.append((not p and st['calls'] == 2 and st['withsite'] == 2,
                'selftest: a listed and reached site passes, 2 calls over 3 compiles'))
    p, _ = verdict(t, {'ROW': {'other_fn'}})
    res.append((len(p) == 2, 'selftest: an unlisted caller AND an unreached delegated row each '
                'fail (%d problems)' % len(p)))
    # (b') the door path: a site behind a door is its caller; the door is not
    d = [[('door', 'f.c', 'fake_builder', 'ROW', 'DFA_SCAN'), ('define', 'g.c', 'fake_door', '-', '-')]]
    p, st = verdict(d, {'ROW': {'fake_builder'}}, {'fake_door': 'g.h'})
    p2, _ = verdict([[('define', 'g.c', 'fake_door', '-', '-')]], {'ROW': {'fake_builder'}},
                    {'fake_door': 'g.h'})
    res.append((not p and st['seen'] == {'fake_builder': 1} and len(p2) == 2,
                'selftest: a site behind a door is attributed to the door\'s caller, and a '
                'door call with no traced caller fails door accounting (%d problems)' % len(p2)))
    # (b-preview) preview rows: harness-only passes; a shipped render, or no
    # harness render, each fails (rule 4's preview clause)
    pv = [[('define', 'f.c', 'pv_builder', '-', '-')], [], [('define', 'f.c', 'pv_builder', '-', '-')]]
    p, st = verdict(pv, {}, preview={'PV': {'pv_builder'}}, tags=['harness', 'shipped', 'harness'])
    p2, _ = verdict(pv, {}, preview={'PV': {'pv_builder'}}, tags=['harness', 'shipped', 'shipped'])
    p3, _ = verdict(pv, {}, preview={'PV': {'pv_builder'}}, tags=['shipped', 'shipped', 'shipped'])
    p4, _ = verdict([[], pv[0]], {}, preview={'PV': {'pv_builder'}}, tags=['shipped', 'shipped'])
    res.append((not p and st['preview'] == {'PV': {'harness': 2, 'shipped': 0}}
                and len(p2) == 1 and 'SHIPPED' in p2[0] and len(p3) == 2
                and len(p4) == 2 and config_class(['--harness=kit-proof']) == 'harness'
                and config_class([]) == 'shipped',
                'selftest: a preview row passes on harness renders only; a shipped-config render '
                'fails it, and so does a preview rendered by no harness compile'))
    # (b-kinds) the kind fold: UNSTATED is no kind; a kind per row, over compiles
    dk = door_kinds([[('door', 'f.c', 'b', 'PF', 'DFA_SCAN'), ('door', 'f.c', 'b', 'PF', 'UNSTATED'),
                      ('door', 'f.c', 'c', 'EDGE', 'UNSTATED'), ('define', 'g.c', 'd', '-', '-')],
                     [('door', 'f.c', 'b', 'PF', 'HYB_PF')]])
    res.append((dk == {'PF': {'DFA_SCAN', 'HYB_PF'}, 'EDGE': set()},
                'selftest: door_kinds folds the door records into kinds per row, drops UNSTATED '
                'and kit records (got %r)' % dk))
    # (c) the shim, end to end, on a synthetic caller
    if shutil.which(cc) is None:
        res.append((False, 'selftest: compiler %r not found' % cc))
        return res
    tmp = tempfile.mkdtemp(prefix='c17census.', dir=os.environ.get('TMPDIR'))
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        kit_h = os.path.join(here, '../../memfn/include/memfn.h')
        with open(os.path.join(tmp, 'c17_shim.h'), 'w') as fh:
            fh.write(SHIM_H)
        with open(os.path.join(tmp, 'c17_shim.c'), 'w') as fh:
            fh.write(shim_c(mf_site_kinds(os.path.join(here, '../..'))))
        with open(os.path.join(tmp, 'stub.c'), 'w') as fh:
            fh.write('#include "memfn.h"\n'
                     'int mf_define(mf_art *a, const mf_site *s, const mf_hooks *d, mf_sink *f, '
                     'uint32_t *h) { (void)a; (void)s; (void)d; (void)f; (void)h; return 0; }\n'
                     'int mf_emit(mf_art *a, const mf_site *s, const mf_hooks *d, mf_sink *b, '
                     'mf_sink *f, mf_result *r) { (void)a; (void)s; (void)d; (void)b; (void)f; '
                     '(void)r; return 0; }\n')
        with open(os.path.join(tmp, 'fake.c'), 'w') as fh:
            fh.write('#include "memfn.h"\n'
                     'static void fake_builder(mf_art *a) { uint32_t h; mf_define(a, 0, 0, 0, &h); }\n'
                     'static void fake_emitter(mf_art *a) { mf_emit(a, 0, 0, 0, 0, 0); }\n'
                     'int main(void) { fake_builder(0); fake_emitter(0); return 0; }\n')
        # a synthetic DOOR caller: states DFA_HAT at row EDGE, and a second with UNSTATED
        with open(os.path.join(tmp, 'door_stub.c'), 'w') as fh:
            fh.write('#include "gen/memfn_sites.h"\n'
                     'const DelegRow pcrec_deleg_sites[DELEG_NSITES] = {\n'
                     '#define DELEG_SITE(id, op, handoffs, kinds, budget, use_ceiling, entry) '
                     '[DELEG_##id] = { #id },\n'
                     '#include "gen/memfn_sites.def"\n'
                     '#undef DELEG_SITE\n};\n'
                     'uint32_t pcrec_memfn_define(Ctx *cx, DelegSite id, const mf_site *s, '
                     'const mf_hooks *h, StrBuf *file) { (void)cx; (void)id; (void)s; (void)h; '
                     '(void)file; return 7; }\n'
                     'void pcrec_memfn_emit(Ctx *cx, DelegSite id, const mf_site *s, '
                     'const mf_hooks *h, StrBuf *body) { (void)cx; (void)id; (void)s; (void)h; '
                     '(void)body; }\n')
        with open(os.path.join(tmp, 'door_caller.c'), 'w') as fh:
            fh.write('#include <stdlib.h>\n#include "gen/memfn_sites.h"\n'
                     'static void fake_door_site(Ctx *cx) { mf_site s = { .site_kind = MF_SK_DFA_HAT }; '
                     'mf_site u = { 0 }; if (pcrec_memfn_define(cx, DELEG_EDGE, &s, 0, 0) != 7) '
                     'abort(); pcrec_memfn_emit(cx, DELEG_PF, &u, 0, 0); }\n'
                     'void door_main(void) { fake_door_site(0); }\n')
        exe = os.path.join(tmp, 'fake')
        inc = ['-I' + os.path.join(here, '../../memfn/include')]
        # the stub defines the REAL symbol names (through MF_NS), so it is compiled
        # WITHOUT the shim's macros
        stub_o = os.path.join(tmp, 'stub.o')
        r1 = run([cc, '-std=gnu11', '-c'] + inc + ['-o', stub_o, os.path.join(tmp, 'stub.c')])
        r2 = run([cc, '-std=gnu11', '-O0'] + inc + ['-include', os.path.abspath(kit_h), '-include',
                  os.path.join(tmp, 'c17_shim.h'), '-o', exe, os.path.join(tmp, 'fake.c'),
                  os.path.join(tmp, 'c17_shim.c'), stub_o])
        tr = os.path.join(tmp, 'trace.tsv')
        sinc = ['-I' + os.path.join(here, '../../src'), '-I' + os.path.join(here, '../../lib')]
        with open(os.path.join(tmp, 'door_shim.h'), 'w') as fh:
            fh.write(door_shim(sorted(DOORS)))
        r4 = run([cc, '-std=gnu11', '-O0', '-include', os.path.abspath(kit_h)] + inc + sinc +
                 ['-include', os.path.join(tmp, 'door_shim.h'), '-c', '-o',
                  os.path.join(tmp, 'door_caller.o'), os.path.join(tmp, 'door_caller.c')])
        r5 = run([cc, '-std=gnu11', '-O0', '-include', os.path.abspath(kit_h)] + inc + sinc +
                 ['-c', '-o', os.path.join(tmp, 'door_stub.o'), os.path.join(tmp, 'door_stub.c')])
        if r4.returncode == 0 and r5.returncode == 0:
            r2 = run([cc, '-std=gnu11', '-O0'] + inc + ['-include', os.path.abspath(kit_h),
                      '-include', os.path.join(tmp, 'c17_shim.h'), '-Dmain=fake_main', '-o',
                      os.path.join(tmp, 'fake.o'), '-c', os.path.join(tmp, 'fake.c')])
            drv = os.path.join(tmp, 'drv.c')
            with open(drv, 'w') as fh:
                fh.write('int fake_main(void); void door_main(void);\n'
                         'int main(void) { door_main(); return fake_main(); }\n')
            r2b = run([cc, '-std=gnu11', '-O0', '-o', exe, drv, os.path.join(tmp, 'fake.o'),
                       os.path.join(tmp, 'door_caller.o'), os.path.join(tmp, 'door_stub.o'),
                       os.path.join(tmp, 'c17_shim.c'), stub_o] + inc)
            if r2.returncode == 0 and r2b.returncode != 0:
                r2 = r2b
        else:
            r2 = r4 if r4.returncode else r5
        r3 = run([exe], env=dict(os.environ, C17_TRACE_FILE=tr)) if r2.returncode == 0 else None
        rows = []
        if r3 is not None and os.path.exists(tr):
            with open(tr) as fh:
                rows = [l.rstrip('\n').split('\t') for l in fh if l.strip()]
        want = [('door', 'fake_door_site', 'EDGE', 'DFA_HAT'),
                ('door', 'fake_door_site', 'PF', 'UNSTATED'),
                ('define', 'fake_builder', '-', '-'), ('emit', 'fake_emitter', '-', '-')]
        have = [(r[0], r[2], r[3], r[4]) for r in rows if len(r) == 5]
        res.append((r1.returncode == 0 and r2.returncode == 0 and have == want,
                    'selftest: the shim logs a synthetic door caller\'s row and stated kind, and a '
                    'synthetic caller\'s define and emit, by function '
                    '(%s)' % (have if have else (r1.stderr + r2.stderr)[:400])))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return res

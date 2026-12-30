#!/usr/bin/env python3
"""u2p_census.py -- R-64 U2' (the walk MACRO by default): THE TWO PROOFS of docs/design/memfn/walk_vector.md rev 4.1 §0.4,
the unit's done-when. No timing (§0.4: the default's machine code is today's, so D233 has no loss to explain).

  python3 -I u2p_census.py --pcrec NEW_PCREC --out DIR --u2-census TSV[.gz] --u2-old DIR --floor N --floor-source TEXT
          [--u2-new DIR] [--pop tests/memfn/timing/u2time_pop.tsv] [--cc gcc-16 --cc clang] [--levels 2,3]
          [--u2-bin U2NOW_PCREC] [--sha SHA] [--no-bench] [--jobs J]

THE ARMS, per row (u2time's committed population, 606 rows, plus every pcrec-bench pattern readable from this tree,
`bench/*/patterns/*.rx`, read-only), each written by ONE pcrec binary under the same basename so the only difference is
the code (emit_sweep's -o trap):
  OLD   DIR/o/<id>.c   `--memfn=no-walk-vector`, the deny (the parent's bytes, by the wrap identity check);
  NEW   DIR/n/<id>.c   the default: the walk macro `#define <UP>_MF<h>_WV(<H>s, <H>n, <H>c) T` and its use;
  FUNC  DIR/f/<id>.c   THE CONTROL THAT DOES MOVE: NEW's own file (the n/<id>.c this run wrote, never a second path,
                       r414 W2) plus §0.5 (b) with no level: after the macro line, `<H>wv__body` (always_inline,
                       unused; its statement the macro's use, then `return <H>c;`), the selector `<H>wv` (one call of
                       `__body`), then `#undef <UP>_MF<h>_WV` and `#define <UP>_MF<h>_WV(..) <H>c = <H>wv(..);`. A
                       NEW with no macro line (a slot mix-up handing NEW the OLD text) gives no FUNC: not compared.
PROOF 1, TOKENS: `CC -E -P` of OLD and NEW, split into C tokens, is the same stream, through every --cc's preprocessor,
  on every row where both compile (movers and non-movers alike). A token difference is a STOP.
PROOF 2, MACHINE CODE, per CELL (box, compiler, -O level), each judged alone: `CC -O<l> -w -shared -fPIC` of each arm,
  `objdump -d --no-show-raw-insn`, the instruction addresses cut AND the branch-target operand cut (`0x34
  <_rx__search+0x34>` -> `<_rx__search>`, r414 W3), the file-name line dropped; the same cut for all three arms.
  A row is COMPARED in a cell iff (before any object) NEW holds `_WV(` and OLD does not, the default-against-deny diff
  is the literal declared shape (tests/memfn/wrap_shape_check.py wv_shape: no problems), and OLD, NEW and FUNC all
  build. Every other row is LISTED with its reason.
  VERDICT per cell (§0.4 with its rev-4.1 erratum; the kit manager's lane rulings R-2/R-3 of r64u2p):
   0. no row has ONE arm refused (state `one-arm-refused`: the default refuses where the deny compiles, or the
      reverse; else STOP, the ids printed: a default that refuses must not hide under the floor, r415 F10);
   1. compared >= --floor (K35; below: VOID, an unread deny or a census building both arms from one file), and
      --floor >= the population's OWN walk count, the rows whose NEW holds `_WV(` (below: VOID, a floor taken too
      low); the floor's source (--floor-source) is printed in verdict.txt, never taken on trust (r415 F10);
   2. NEW movers == 0 (else STOP: the row's pattern, cell and diff go back to main, D240 add. 1);
   3. FUNC movers >= the REFERENCE's mover count in that cell (else VOID);
   4. FUNC's mover SET == the reference's, joined by row id (else VOID, the ids on either side printed).
  THE REFERENCE is U2NOW (--u2-bin): U2's own kit writer (794c3c778..2ec23723d on memfn/src) applied to this tree's
  base and built; its default artifact per row, over the compared rows whose U2NOW deny equals OLD byte for byte. That
  is U2's reading re-taken at today's tree. U2NOW's deny is written as DIR/v/<id>.c, the SAME basename as OLD's,
  since pcrec's size diagnostics count the output basename (r415 F11); rows whose U2NOW deny differs are counted. VACUITY GUARD: 3 and 4 are VOID, not PASS, when the reference moves 0 rows
  in the cell or reads fewer rows than the floor. With no --u2-bin, the design-literal reading decides (below).
  THE DESIGN-LITERAL READING, information only when U2NOW is given (`INFO-LITERAL`): rows whose OLD text differs from
  the OLD text U2's census compiled (--u2-old's <id>.c), or with no U2 reading, are excluded and U2's census set is
  compared after the exclusion; the line names the exclusion count and says why it is vacuous when it is.
  `INFO-DRIFT`: U2NOW's mover set against U2's original census set by id, no exclusion (rows only in each).
  The FUNC control's own check (§0.4 "the control's own check"): FUNC's gcc-family preprocessed tokens against U2's
  NEW texts (--u2-new) and against U2NOW's NEW, counted.
THE VERDICT LINE, per cell: `VERDICT PASS|VOID|STOP at <sha>: <box> <compiler> O<l> compared N >= FLOOR; NEW movers 0;
  reference U2NOW read R; FUNC movers M >= U2NOW's K; FUNC set == U2NOW's; bench B patterns`, <sha> the caller's
  --sha (pcrec --version names no commit). Output: DIR/rows.tsv, DIR/tokens.tsv, DIR/census.tsv, DIR/verdict.txt (its
  last lines the verdict and INFO lines, then `CENSUS COMPLETE PASS|NOT-PASS cells C at <sha>`, C the VERDICT lines).
  Exit 0 iff every cell is PASS and the token proof holds; 1 otherwise. A setup failure raises (a traceback, rc 1)
  and writes no verdict.txt: the job reads its absence, never rc alone (r415 F19).
THE TOKEN LINE counts every row both arms compile, but only the COMPARED rows carry the proof: a listed row's two
  texts are byte-identical, so its tokens are equal by construction (the line says how many, r415 F12).
Reuses u2time_lib.py (lane u2time's population and readers, kept as written).
"""
import argparse, gzip, os, platform, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
E = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(E + '/../../..')
sys.path.insert(0, E); sys.path.insert(0, ROOT + '/tests/memfn'); sys.path.insert(0, ROOT + '/tests/lib')
import u2time_lib as L                     # noqa: E402
import pcrec_tmproot                       # noqa: E402,F401  (TMPDIR under the pcrec temp root, never /tmp)
from wrap_shape_check import wv_shape      # noqa: E402  (the declared shape, spelled from the design)

ADDR = re.compile(r'^\s*[0-9a-f]+:\s*')
BTGT = re.compile(r'\b(?:0x)?[0-9a-f]+ <([^>+]+)(?:\+0x[0-9a-f]+)?>')
DEF = re.compile(r'^#define (\w+_MF\d+_WV)\(((\w+_mf\d+_)s), (\3n), (\3c)\) [^\n]*\n', re.M)
TOK = re.compile(r'''\s*(?:([A-Za-z_]\w*)|(\.?\d(?:[eEpP][+-]|[\w.])*)|("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|'''
                 r'''(<<=|>>=|\.\.\.|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^!=<>]=|##|[^\s]))''')


def label(cc):
    v = subprocess.run([cc, '--version'], capture_output=True, text=True).stdout.split('\n')[0]
    dv = subprocess.run([cc, '-dumpversion'], capture_output=True, text=True).stdout.strip()
    if 'clang' in v:
        return 'clang-' + dv
    n = subprocess.run([cc, '-dumpfullversion'], capture_output=True, text=True)
    return 'gcc-' + (n.stdout.strip() if n.returncode == 0 and n.stdout.strip() else dv)


def func_text(new):
    """NEW's text -> FUNC's (§0.5 (b) with no level rendered), or None where NEW has no macro line."""
    m = DEF.search(new)
    if not m:
        return None
    up, S, h, N, C = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
    fn = h + 'wv'; params = f'{S}, {N}, {C}'; sig = f'(const unsigned char *{S}, size_t {N}, size_t {C})'
    pair = (f'static inline __attribute__((always_inline, unused)) size_t {fn}__body{sig}\n'
            f'{{\n    {up}({params}) \n    return {C};\n}}\n\n'
            f'static inline __attribute__((always_inline)) size_t {fn}{sig}\n'
            f'{{\n    return {fn}__body({params});\n}}\n\n'
            f'#undef {up}\n#define {up}({params}) {C} = {fn}({params});\n')
    return new[:m.end()] + pair + new[m.end():]


def tokens(path, cc):
    r = subprocess.run([cc, '-E', '-P', '-w', '-I', os.path.dirname(path), path], capture_output=True, text=True,
                       encoding='latin-1', timeout=300)
    if r.returncode:
        return None
    return [m.group(0).strip() for m in TOK.finditer(r.stdout) if m.group(0).strip()]


def dis(so):
    t = subprocess.run(['objdump', '-d', '--no-show-raw-insn', so], capture_output=True, text=True,
                       errors='replace', timeout=300).stdout
    return [BTGT.sub(r'<\1>', ADDR.sub('', l)) for l in t.split('\n')
            if l.strip() and 'file format' not in l and not l.startswith(so) and not l.startswith('/')]


# THE OUTPUT-PATH TRAP (found by this lane, 2026-12-29): a Mach-O dylib records its -o path as its install name in
# the load commands, so arms written as <id>.OLD.so / <id>.FUNC.so (lengths 3 and 4) moved clang's data layout by 8
# bytes whenever the path crossed a padding boundary: FUNC "moved" in one run directory and not in another, from the
# same source. Every arm is written as <cell>/<one letter>/<id>.so (equal length), and on Darwin with one constant
# install name, so the objects differ only by their code.
DARWIN_LD = ['-Wl,-install_name,@rpath/u2p.so'] if platform.system() == 'Darwin' else []


def build(cc, lev, src, out):
    return subprocess.run([cc, '-O' + lev, '-w', '-shared', '-fPIC', *DARWIN_LD, '-o', out, src], capture_output=True,
                          timeout=600).returncode


def u2_reading(path):
    """U2's census TSV -> {(compiler, 'O<l>'): {id: code_moved}}"""
    op = gzip.open if path.endswith('.gz') else open
    out = {}
    with op(path, 'rt', encoding='latin-1') as f:
        hdr = None
        for line in f:
            c = line.rstrip('\n').split('\t')
            if hdr is None:
                hdr = c; continue
            r = dict(zip(hdr, c))
            out.setdefault((r['compiler'], r['level']), {})[r['id']] = r['code_moved']
    return out


def main():
    ap = argparse.ArgumentParser(description='R-64 U2\'s two proofs (walk_vector.md §0.4)')
    ap.add_argument('--pcrec', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--pop', default=E + '/u2time_pop.tsv')
    ap.add_argument('--u2-census', required=True); ap.add_argument('--u2-old', required=True)
    ap.add_argument('--u2-new', default='')
    ap.add_argument('--u2-bin', default='',
                    help="U2's own kit (the walk FUNCTION, lane/memfn-r64u2's code) built at THIS tree's base: "
                         "a fourth arm U2NOW, its default, whose mover set per cell is U2's reading re-taken "
                         "(the r64u2p ruling `census-exclusion-vacuous`)")
    ap.add_argument('--floor', type=int, required=True)
    ap.add_argument('--floor-source', required=True,
                    help="where --floor comes from, printed in verdict.txt (e.g. U2's census's compared count)")
    ap.add_argument('--cc', action='append'); ap.add_argument('--levels', default='2,3')
    ap.add_argument('--no-bench', action='store_true'); ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--sha', default='')
    a = ap.parse_args()
    ccs = a.cc or ['gcc', 'clang']; LEV = a.levels.split(','); O = a.out
    for d in ('o', 'n', 'f', 'u', 'v', 'so', 'tmp'):
        os.makedirs(f'{O}/{d}', exist_ok=True)
    os.environ['TMPDIR'] = O + '/tmp'
    ver = subprocess.run([a.pcrec, '--version'], capture_output=True, text=True).stdout
    sm = re.search(r'\b([0-9a-f]{9,40})\b', ver)
    sha = a.sha or (sm.group(1) if sm else '?')
    rows = L.read_pop(a.pop)
    broot, B = ('(not read: --no-bench)', []) if a.no_bench else L.bench_rows(ROOT)
    rows += [dict(id='b%04d' % k, src='bench', args='-', pattern_esc=L.esc(p)) for k, (_, p) in enumerate(B)]
    box = '%s-%s' % (platform.system(), platform.machine())
    u2 = u2_reading(a.u2_census)
    labels = []
    for cc in ccs:
        lb = label(cc)
        if lb in [x for _, x in labels]:
            print(f'u2p_census: {cc} is {lb} again: skipped'); continue
        labels.append((cc, lb))

    def arms(r):
        i = r['id']; pat = L.unesc(r['pattern_esc']); o, n, f = f'{O}/o/{i}.c', f'{O}/n/{i}.c', f'{O}/f/{i}.c'
        ro = L.compile_c(a.pcrec, r['args'], pat, o, ['--memfn=no-walk-vector'])[0]
        # R-67 U1: NEW is the walk macro ALONE, the loop macro denied (its own proof is r67_census.py); at a tree with
        # no walk-loop row the deny is an unknown option and NEW refuses, which this census reports as one-arm-refused
        rn = L.compile_c(a.pcrec, r['args'], pat, n, ['--memfn=no-walk-loop'])[0]
        if ro or rn:
            return dict(id=i, src=r['src'], state='refused' if ro and rn else 'one-arm-refused')
        ot, nt = open(o, 'rb').read(), open(n, 'rb').read()
        u2now = '-'
        if a.u2_bin:
            ru = L.compile_c(a.u2_bin, r['args'], pat, f'{O}/u/{i}.c')[0]
            ro2 = L.compile_c(a.u2_bin, r['args'], pat, f'{O}/v/{i}.c', ['--memfn=no-walk-vector'])[0]
            # U2NOW's deny must be OLD byte for byte (its own wrap identity), else its reading is of another text;
            # written under OLD's basename in its own dir (the size diagnostics count the basename, r415 F11)
            u2now = 'refused' if ru or ro2 else ('ok' if open(f'{O}/v/{i}.c', 'rb').read() == ot else 'deny-differs')
        ft = func_text(nt.decode('latin-1'))
        if ft is not None:
            open(f, 'w', encoding='latin-1').write(ft)
            if os.path.exists(f'{O}/n/{i}.h'):      # the header NEW's file includes, beside FUNC's
                open(f'{O}/f/{i}.h', 'wb').write(open(f'{O}/n/{i}.h', 'rb').read())
        why = []
        if b'_WV(' not in nt:
            why.append('no-macro-in-NEW')
        if b'_WV(' in ot:
            why.append('macro-in-OLD')
        if not why:
            probs = wv_shape(ot, nt)[0]
            if probs:
                why.append('shape:' + probs[0][:80].replace('\t', ' '))
        if ft is None and not why:
            why.append('no-FUNC')
        u2o = f'{a.u2_old}/{i}.c'
        if not os.path.exists(u2o):
            excl = 'no-u2-text'
        else:
            excl = '' if open(u2o, 'rb').read() == ot else 'old-text-moved'
        tk = {}
        for cc, lb in labels:
            to, tn = tokens(o, cc), tokens(n, cc)
            tk[lb] = 'eq' if to is not None and to == tn else ('cpp-failed' if to is None or tn is None else 'DIFF')
        ftok = '-'; ftok2 = '-'
        if a.u2_bin and u2now == 'ok' and ft is not None:
            cc0 = labels[0][0]
            ftok2 = 'eq' if tokens(f, cc0) == tokens(f'{O}/u/{i}.c', cc0) else 'DIFF'
        if a.u2_new and ft is not None and not excl and os.path.exists(f'{a.u2_new}/{i}.c'):
            cc0 = labels[0][0]
            ftok = 'eq' if tokens(f, cc0) == tokens(f'{a.u2_new}/{i}.c', cc0) else 'DIFF'
        return dict(id=i, src=r['src'], state='admitted' if not why else 'listed', why=';'.join(why) or '-',
                    excl=excl or '-', tok=tk, ftok=ftok, moved=ot != nt, u2now=u2now,
                    ftok2=ftok2)

    with ThreadPoolExecutor(a.jobs) as ex:
        R = list(ex.map(arms, rows))
    with open(f'{O}/rows.tsv', 'w') as fo:
        fo.write('id\tsrc\tstate\twhy\texcluded\ttext_moved\tfunc_tok_vs_u2new\tu2now\tfunc_tok_vs_u2now\n')
        for x in R:
            fo.write(f"{x['id']}\t{x['src']}\t{x['state']}\t{x.get('why', '-')}\t{x.get('excl', '-')}\t"
                     f"{'y' if x.get('moved') else 'n'}\t{x.get('ftok', '-')}\t{x.get('u2now', '-')}\t{x.get('ftok2', '-')}\n")
    tok_rows = [x for x in R if 'tok' in x]
    tok_bad = [(x['id'], lb, s) for x in tok_rows for lb, s in x['tok'].items() if s != 'eq']
    with open(f'{O}/tokens.tsv', 'w') as fo:
        fo.write('id\tsrc\t' + '\t'.join(lb for _, lb in labels) + '\n')
        for x in tok_rows:
            fo.write(f"{x['id']}\t{x['src']}\t" + '\t'.join(x['tok'][lb] for _, lb in labels) + '\n')
    ftok_n = sum(x.get('ftok') == 'eq' for x in R); ftok_bad = [x['id'] for x in R if x.get('ftok') == 'DIFF']
    adm = [x for x in R if x['state'] == 'admitted']
    one = sorted(x['id'] for x in R if x['state'] == 'one-arm-refused')
    walkrows = sum(1 for x in R if 'tok' in x and 'no-macro-in-NEW' not in x['why'])
    same = sum(1 for x in tok_rows if not x['moved'])
    lines = [f'u2p_census at {sha} on {box}: rows {len(R)} (population {len(rows) - len(B)}, bench {len(B)}: {broot}); '
             f'admitted {len(adm)}; listed {sum(x["state"] == "listed" for x in R)}; '
             f'refused {sum(x["state"] == "refused" for x in R)} (both arms); one-arm-refused {len(one)}'
             + (f' {one[:20]} (a STOP in every cell)' if one else '')
             + f'; U2NOW deny-differs {sum(x.get("u2now") == "deny-differs" for x in R)}',
             f'FLOOR {a.floor} (source: {a.floor_source}); the population\'s own walk rows (NEW holds the macro): '
             f'{walkrows}',
             f'TOKENS: {len(tok_rows)} rows through {", ".join(lb for _, lb in labels)}: '
             f'{len(tok_rows) * len(labels) - len(tok_bad)} of {len(tok_rows) * len(labels)} equal'
             + (f'; DIFFER {tok_bad[:20]}' if tok_bad else '')
             + f' ({same} of the {len(tok_rows)} rows have byte-identical texts, equal by construction; the proof '
               f'is the {len(tok_rows) - same} rows whose texts differ)',
             f'FUNC control tokens against U2\'s NEW (the function): {ftok_n} equal, {len(ftok_bad)} differ'
             + (f' {ftok_bad[:20]}' if ftok_bad else '')
             + ('' if a.u2_new else ' (not read: no --u2-new)')
             + (' (VACUOUS: no row compared, every row excluded by its OLD text or with no FUNC)'
                if a.u2_new and ftok_n + len(ftok_bad) == 0 else ''),
             f'FUNC control tokens against U2NOW\'s NEW (U2\'s kit-written function at this tree): '
             f'{sum(x.get("ftok2") == "eq" for x in R)} equal, {sum(x.get("ftok2") == "DIFF" for x in R)} differ'
             + ('' if a.u2_bin else ' (not read: no --u2-bin)')]
    cen = []; verdicts = []; ok = not tok_bad
    for cc, lb in labels:
        for lev in LEV:
            d = f'{O}/so/{lb}-O{lev}'
            for sd in 'onfu':
                os.makedirs(f'{d}/{sd}', exist_ok=True)

            def cell(x):
                i = x['id']; objs = {}
                for arm, sd in (('OLD', 'o'), ('NEW', 'n'), ('FUNC', 'f')):
                    so = f'{d}/{sd}/{i}.so'
                    if build(cc, lev, f'{O}/{sd}/{i}.c', so):
                        return [i, x['src'], 'listed', 'build-failed:' + arm, x['excl'], '-', '-', '-']
                    objs[arm] = dis(so)
                um = '-'
                if x['u2now'] == 'ok':
                    so = f'{d}/u/{i}.so'
                    um = '-' if build(cc, lev, f'{O}/u/{i}.c', so) else ('y' if dis(so) != objs['OLD'] else 'n')
                nm = objs['NEW'] != objs['OLD']; fm = objs['FUNC'] != objs['OLD']
                if nm:
                    import difflib
                    open(f'{d}/{i}.NEW_vs_OLD.diff', 'w').write('\n'.join(difflib.unified_diff(
                        objs['OLD'], objs['NEW'], 'OLD', 'NEW', lineterm='')))
                return [i, x['src'], 'compared', '-', x['excl'], 'y' if nm else 'n', 'y' if fm else 'n', um]
            with ThreadPoolExecutor(a.jobs) as ex:
                res = list(ex.map(cell, adm))
            comp = [r for r in res if r[2] == 'compared']
            new_m = [r[0] for r in comp if r[5] == 'y']
            u2c = u2.get((lb, 'O' + lev))
            if u2c is None:
                verdicts.append(f'VERDICT VOID at {sha}: {box} {lb} O{lev}: U2\'s census has no such cell'); ok = False
                continue
            bnote = f'bench {len(B)} patterns' + ('' if B else (f' {broot}' if a.no_bench else f' (pcrec-bench absent: {broot} is not on this box)'))
            # THE DESIGN-LITERAL READING (exclusion against U2's old bundle): INFORMATION, never deciding (ruling R-2)
            cid = {r[0] for r in comp}
            exc = sorted({r[0] for r in comp if r[4] != '-'} | {i for i in cid if i not in u2c})
            fset = {r[0] for r in comp if r[6] == 'y' and r[0] not in exc}
            uset = {i for i, v in u2c.items() if v == 'y' and i in cid and i not in exc}
            lit = (f'INFO-LITERAL {box} {lb} O{lev}: after the exclusion against U2\'s OLD texts (excluded {len(exc)} of '
                   f'{len(comp)}): FUNC movers {len(fset)}, U2\'s {len(uset)}, sets {"equal" if fset == uset else "differ"}')
            if comp and len(exc) >= len(comp):
                lit += ('; VACUOUS: every compared row is excluded, because every OLD text here differs from U2\'s '
                        '(main\'s capture_spans store rewrite since U2\'s tree), so a set test over empty sets says nothing')
            # U2's original census set against U2NOW's, by id, no exclusion: the drift since U2's tree (information)
            uall = {i for i, v in u2c.items() if v == 'y' and i in cid}
            fall = {r[0] for r in comp if r[6] == 'y'}
            if a.u2_bin:
                rd = [r for r in comp if r[7] in ('y', 'n')]
                f2 = {r[0] for r in rd if r[6] == 'y'}; u2n = {r[0] for r in rd if r[7] == 'y'}
                ref, refname, nread = u2n, 'U2NOW', len(rd)
                drift = (f'INFO-DRIFT {box} {lb} O{lev}: U2NOW movers {len(u2n)} vs U2\'s original census {len(uall)} '
                         f'by id: {"equal" if u2n == uall else "U2NOW only %s; U2 only %s" % (sorted(u2n - uall)[:20], sorted(uall - u2n)[:20])}')
            else:   # no U2NOW: the literal reading is the only one there is, and decides
                f2, ref, refname, nread = fset, uset, 'U2', len(comp)
                drift = (f'INFO-DRIFT {box} {lb} O{lev}: FUNC movers {len(fall)} vs U2\'s original census {len(uall)} '
                         f'by id, no exclusion: {"equal" if fall == uall else "differ"}')
            void = []
            if len(comp) < a.floor: void.append(f'compared {len(comp)} < floor {a.floor}')
            if a.floor < walkrows: void.append(f'floor {a.floor} < the population\'s own walk rows {walkrows}')
            if nread < a.floor: void.append(f'{refname} read {nread} < floor {a.floor}')
            if not ref: void.append(f'{refname} moves 0 rows (a set test over empty sets never passes)')
            if len(f2) < len(ref): void.append(f'FUNC movers {len(f2)} < {refname}\'s {len(ref)}')
            if f2 != ref: void.append(f'FUNC set != {refname}\'s')
            v = 'STOP' if new_m or one else ('VOID' if void else 'PASS')
            ok = ok and v == 'PASS'
            line = (f'VERDICT {v} at {sha}: {box} {lb} O{lev} compared {len(comp)} >= {a.floor}; NEW movers {len(new_m)}'
                    f'{" " + str(new_m[:20]) if new_m else ""}; reference {refname} read {nread}; FUNC movers {len(f2)} '
                    f'>= {refname}\'s {len(ref)}; FUNC set {"==" if f2 == ref else "!="} {refname}\'s; {bnote}')
            if one: line += f'; STOP: one arm refused on {one[:20]}'
            if void: line += '; VOID: ' + '; '.join(void)
            if f2 != ref:
                line += f'; FUNC only {sorted(f2 - ref)[:20]}; {refname} only {sorted(ref - f2)[:20]}'
            verdicts += [line, lit, drift]
            for l in (line, lit, drift): print(l, flush=True)
            cen += [[box, lb, 'O' + lev] + r for r in res]
    with open(f'{O}/census.tsv', 'w') as fo:
        fo.write('box\tcompiler\tlevel\tid\tsrc\tstate\twhy\texcluded\tnew_moved\tfunc_moved\tu2now_moved\n')
        for r in cen:
            fo.write('\t'.join(r) + '\n')
    lines += verdicts + [f'CENSUS COMPLETE {"PASS" if ok else "NOT-PASS"} cells {sum(l.startswith("VERDICT ") for l in verdicts)} at {sha}']
    open(f'{O}/verdict.txt', 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()

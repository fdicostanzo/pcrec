#!/usr/bin/env python3
"""u2p_census.py -- R-64 U2' (the walk MACRO by default): THE TWO PROOFS of docs/design/memfn/walk_vector.md rev 4.1 §0.4,
the unit's done-when. No timing (§0.4: the default's machine code is today's, so D233 has no loss to explain).

  python3 -I u2p_census.py --pcrec NEW_PCREC --out DIR --u2-census TSV[.gz] --u2-old DIR --floor N
          [--u2-new DIR] [--pop tests/memfn/timing/u2time_pop.tsv] [--cc gcc-16 --cc clang] [--levels 2,3]
          [--no-bench] [--jobs J]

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
  VERDICT per cell (§0.4, r414 W2, W3; the kit manager's lane ruling R-1 of r64rev41):
   1. compared >= --floor (K35; below: VOID, an unread deny or a census building both arms from one file);
   2. NEW movers == 0 (else STOP: the row's pattern, cell and diff go back to main, D240 add. 1);
   3. FUNC movers >= U2's mover count in that cell, after the exclusion (else VOID);
   4. FUNC's mover SET == U2's `code_moved == y` set of that cell, joined by row id, after the exclusion (else VOID,
      the ids on either side printed).
  THE EXCLUSION: a row whose OLD text here differs byte for byte from the OLD text U2's census compiled (--u2-old's
  <id>.c) is excluded from 3 and 4 by id and listed; it still counts in 1 and is judged by 2. A row with no U2 reading
  (a bench row U2's census did not hold) is excluded from 3 and 4 the same way.
  The FUNC control's own check (§0.4 "the control's own check", the prototype's): where --u2-new is given (U2's NEW
  texts, the function), FUNC's gcc-family preprocessed tokens equal U2's NEW's on every non-excluded row: counted.
THE VERDICT LINE, per cell: `VERDICT PASS|VOID|STOP at <sha>: <box> <compiler> O<l> compared N >= FLOOR; NEW movers 0;
  FUNC movers M >= U2's K; FUNC set == U2's (excluded E: ids)`, <sha> the pcrec binary's own (`--version`'s
  `build` field, else the sha the caller passes as --sha). Output: DIR/rows.tsv, DIR/tokens.tsv, DIR/census.tsv,
  DIR/verdict.txt (its last lines the verdict lines, then `CENSUS COMPLETE ...`). Exit 0 iff every cell is PASS and the
  token proof holds; 1 otherwise; 2 on a setup failure.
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
            if l.strip() and 'file format' not in l and not l.startswith(so)]


def build(cc, lev, src, out):
    return subprocess.run([cc, '-O' + lev, '-w', '-shared', '-fPIC', '-o', out, src], capture_output=True,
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
    ap.add_argument('--cc', action='append'); ap.add_argument('--levels', default='2,3')
    ap.add_argument('--no-bench', action='store_true'); ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--sha', default='')
    a = ap.parse_args()
    ccs = a.cc or ['gcc', 'clang']; LEV = a.levels.split(','); O = a.out
    for d in ('o', 'n', 'f', 'u', 'so', 'tmp'):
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
        rn = L.compile_c(a.pcrec, r['args'], pat, n)[0]
        if ro or rn:
            return dict(id=i, src=r['src'], state='refused' if ro and rn else 'one-arm-refused')
        ot, nt = open(o, 'rb').read(), open(n, 'rb').read()
        u2now = '-'
        if a.u2_bin:
            ru = L.compile_c(a.u2_bin, r['args'], pat, f'{O}/u/{i}.c')[0]
            ro2 = L.compile_c(a.u2_bin, r['args'], pat, f'{O}/u/{i}.old.c', ['--memfn=no-walk-vector'])[0]
            # U2NOW's deny must be OLD byte for byte (its own wrap identity), else its reading is of another text
            u2now = 'refused' if ru or ro2 else ('ok' if open(f'{O}/u/{i}.old.c', 'rb').read().replace(
                b'"' + i.encode() + b'.old.h"', b'"' + i.encode() + b'.h"') == ot else 'deny-differs')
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
    lines = [f'u2p_census at {sha} on {box}: rows {len(R)} (population {len(rows) - len(B)}, bench {len(B)}: {broot}); '
             f'admitted {len(adm)}; listed {sum(x["state"] == "listed" for x in R)}; '
             f'refused {sum(x["state"] in ("refused", "one-arm-refused") for x in R)}',
             f'TOKENS: {len(tok_rows)} rows through {", ".join(lb for _, lb in labels)}: '
             f'{len(tok_rows) * len(labels) - len(tok_bad)} of {len(tok_rows) * len(labels)} equal'
             + (f'; DIFFER {tok_bad[:20]}' if tok_bad else ''),
             f'FUNC control tokens against U2\'s NEW (the function): {ftok_n} equal, {len(ftok_bad)} differ'
             + (f' {ftok_bad[:20]}' if ftok_bad else '') + ('' if a.u2_new else ' (not read: no --u2-new)'),
             f'FUNC control tokens against U2NOW\'s NEW (U2\'s kit-written function at this tree): '
             f'{sum(x.get("ftok2") == "eq" for x in R)} equal, {sum(x.get("ftok2") == "DIFF" for x in R)} differ'
             + ('' if a.u2_bin else ' (not read: no --u2-bin)')]
    cen = []; verdicts = []; ok = not tok_bad
    for cc, lb in labels:
        for lev in LEV:
            d = f'{O}/so/{lb}-O{lev}'; os.makedirs(d, exist_ok=True)

            def cell(x):
                i = x['id']; objs = {}
                for arm, sd in (('OLD', 'o'), ('NEW', 'n'), ('FUNC', 'f')):
                    so = f'{d}/{i}.{arm}.so'
                    if build(cc, lev, f'{O}/{sd}/{i}.c', so):
                        return [i, x['src'], 'listed', 'build-failed:' + arm, x['excl'], '-', '-', '-']
                    objs[arm] = dis(so)
                um = '-'
                if x['u2now'] == 'ok':
                    so = f'{d}/{i}.U2NOW.so'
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
            exc = sorted({r[0] for r in comp if r[4] != '-'})
            fset = {r[0] for r in comp if r[6] == 'y' and r[0] not in exc}
            cid = {r[0] for r in comp}
            exc = sorted(set(exc) | {i for i in cid if i not in u2c})      # no U2 reading: excluded the same way
            fset = {r[0] for r in comp if r[6] == 'y' and r[0] not in exc}
            uset = {i for i, v in u2c.items() if v == 'y' and i in cid and i not in exc}
            k = len(uset); m = len(fset)
            v = 'PASS'
            if new_m:
                v = 'STOP'
            elif len(comp) < a.floor or m < k or fset != uset:
                v = 'VOID'
            ok = ok and v == 'PASS'
            line = (f'VERDICT {v} at {sha}: {box} {lb} O{lev} compared {len(comp)} >= {a.floor}'
                    f'{"" if len(comp) >= a.floor else " FAILS"}; NEW movers {len(new_m)}'
                    f'{" " + str(new_m[:20]) if new_m else ""}; FUNC movers {m} >= U2\'s {k}'
                    f'{"" if m >= k else " FAILS"}; FUNC set {"==" if fset == uset else "!="} U2\'s '
                    f'(excluded {len(exc)}: {",".join(exc) if exc else "none"})')
            if fset != uset:
                line += f'; FUNC only {sorted(fset - uset)[:20]}; U2 only {sorted(uset - fset)[:20]}'
            if comp and len(exc) >= len(comp):
                line += ' (VACUOUS for 3 and 4: every compared row is excluded; read VERDICT-U2NOW)'
            verdicts.append(line)
            # informative, never a verdict: FUNC's movers against U2's reading by id with NO exclusion
            fall = {r[0] for r in comp if r[6] == 'y'}
            uall = {i for i, v in u2c.items() if v == 'y' and i in cid}
            verdicts.append(f'INFO {box} {lb} O{lev}: FUNC movers {len(fall)} vs U2\'s reading {len(uall)} by id, '
                            f'no exclusion: {"equal" if fall == uall else "FUNC only %s; U2 only %s" % (sorted(fall - uall)[:20], sorted(uall - fall)[:20])}')
            if a.u2_bin:
                # U2's reading RE-TAKEN at this tree by U2's own kit writer (U2NOW): FUNC's movers against it,
                # over the compared rows U2NOW read (its deny = OLD byte for byte), none excluded
                rd = [r for r in comp if r[7] in ('y', 'n')]
                f2 = {r[0] for r in rd if r[6] == 'y'}; u2n = {r[0] for r in rd if r[7] == 'y'}
                v2 = 'STOP' if new_m else ('PASS' if len(comp) >= a.floor and len(rd) >= a.floor and f2 == u2n
                                           and len(f2) >= len(u2n) else 'VOID')
                ok = ok and v2 == 'PASS'
                l2 = (f'VERDICT-U2NOW {v2} at {sha}: {box} {lb} O{lev} compared {len(comp)} >= {a.floor}; NEW '
                      f'movers {len(new_m)}; U2NOW read {len(rd)}; FUNC movers {len(f2)} >= U2NOW\'s {len(u2n)}; '
                      f'FUNC set {"==" if f2 == u2n else "!="} U2NOW\'s')
                if f2 != u2n:
                    l2 += f'; FUNC only {sorted(f2 - u2n)[:20]}; U2NOW only {sorted(u2n - f2)[:20]}'
                verdicts.append(l2)
                print(l2, flush=True)
            cen += [[box, lb, 'O' + lev] + r for r in res]
            print(line, flush=True)
    with open(f'{O}/census.tsv', 'w') as fo:
        fo.write('box\tcompiler\tlevel\tid\tsrc\tstate\twhy\texcluded\tnew_moved\tfunc_moved\tu2now_moved\n')
        for r in cen:
            fo.write('\t'.join(r) + '\n')
    lines += verdicts + [f'CENSUS COMPLETE {"PASS" if ok else "NOT-PASS"} cells {len(verdicts)} at {sha}']
    open(f'{O}/verdict.txt', 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()

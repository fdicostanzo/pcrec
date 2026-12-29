#!/usr/bin/env python3
"""u2cause: the variants, the timed objects and their machine-code census (docs/dev/lanes/u2cause_rule.md "Arms").
  python3 -I u2cause_build.py BUNDLE CELLS.tsv OUT_CENSUS.tsv GCC CLANG        env: J (parallel builds, 4)
BUNDLE is u2time_bundle.py's output over u2cause_pop.tsv. Per (compiler, row the cells name), into BUNDLE/so/<label>-O2/:
  OLD   o/<id>.c                                      NEW   n/<id>.c                 OLD2  o/<id>.c again (the null's arm)
  NG    g/<id>.c = u2cause_variant.py guard n/<id>.c  (H1's one change: the entry guard; every compiler)
  OLDA  o/<id>.c + ALIGN    NEWA  n/<id>.c + ALIGN    (H2's one change: the same alignment flags on both; gcc rows with a P cell)
each `CC -O2 -w -shared -fPIC [ALIGN] -o X.so SRC` (u2time's build line). Then, per arm, BUNDLE/dis/<label>-O2/<id>.<arm>.dis:
`objdump -d --no-show-raw-insn` of the rx_ functions, addresses cut (THE x86 READING of gcc's code, which the Mac cannot make).
Census columns, one line per (compiler, id): the instructions (nops apart) and the nops of the scan function rx__search, per
arm; ng_eq_new (NG's code is NEW's: the guard changed nothing), pad_only_old / pad_only_new (OLDA is OLD, NEWA is NEW, but for
nops: H2's one-change check); variant `n/a` where the guard reader refused the text."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
E = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, E)
import u2time_lib as L
import u2time_census as C
import u2cause_variant as V

ALIGN = ['-falign-loops=64', '-falign-jumps=64']
NOP = re.compile(r'\bnop|xchg\s+%ax,\s*%ax|^\s*(data16|cs)\b')
TGT = re.compile(r'\b(?:0x)?[0-9a-f]+ <_?([^>+]+)(\+0x[0-9a-f]+)?>')


def fns(so):
    """the rx_ functions' instructions, addresses and branch-target addresses cut: {fn: [lines]}"""
    out, cur = {}, None
    for l in subprocess.run(['objdump', '-d', '--no-show-raw-insn', so], capture_output=True, text=True, errors='replace').stdout.split('\n'):
        m = re.match(r'^[0-9a-f]+ <_?(\w+)>:', l)
        if m:
            cur = m[1] if m[1].startswith('rx_') else None
            if cur:
                out[cur] = []
            continue
        if cur and re.match(r'^\s*[0-9a-f]+:', l):
            out[cur].append(TGT.sub(r'<\1>', C.ADDR.sub('', l)).rstrip())
    return out


def body(f, nops):
    return [x for x in f if bool(NOP.search(x)) == nops]


def main(a):
    B, cells, out, gcc, clang = a
    J = int(os.environ.get('J', '4'))
    rows = {r['id']: r for r in L.read_pop(B + '/rows.tsv')}
    need = {}
    for c in L.read_pop(cells):
        cc = c['cell'].split('-')[0]
        need.setdefault((cc, c['alias']), set()).add(c['class'])
    os.makedirs(B + '/g', exist_ok=True)
    gfail = set()
    for i in sorted({k[1] for k in need}):
        if rows.get(i, {}).get('text_moved') != 'y':
            continue
        r = subprocess.run([sys.executable, '-I', '-B', E + '/u2cause_variant.py', 'guard', '%s/n/%s.c' % (B, i), '%s/g/%s.c' % (B, i)],
                           capture_output=True, text=True)
        if r.returncode:
            gfail.add(i)
        hdr = '%s/n/%s.h' % (B, i)
        if os.path.exists(hdr):
            open('%s/g/%s.h' % (B, i), 'wb').write(open(hdr, 'rb').read())
    lab = {'gcc': C.label(gcc), 'clang': C.label(clang)}; ccs = {'gcc': gcc, 'clang': clang}
    res = []; bad = 0

    def one(k):
        cc, i = k; lb = lab[cc]; d = '%s/so/%s-O2' % (B, lb); dd = '%s/dis/%s-O2' % (B, lb)
        os.makedirs(d, exist_ok=True); os.makedirs(dd, exist_ok=True)
        if rows.get(i, {}).get('text_moved') != 'y':
            return [lb, i, 'no-text-move'] + ['-'] * 9
        arms = [('OLD', 'o', []), ('NEW', 'n', []), ('OLD2', 'o', [])]
        if i not in gfail:
            arms.append(('NG', 'g', []))
        if cc == 'gcc' and 'P' in need[k]:
            arms += [('OLDA', 'o', ALIGN), ('NEWA', 'n', ALIGN)]
        F = {}
        for arm, s, fl in arms:
            so = '%s/%s.%s.so' % (d, i, arm)
            p = subprocess.run([ccs[cc], '-O2', '-w', '-shared', '-fPIC', *fl, '-o', so, '%s/%s/%s.c' % (B, s, i)], capture_output=True, timeout=600)
            if p.returncode:
                return [lb, i, 'BUILD-FAILED ' + arm] + ['-'] * 9
            F[arm] = fns(so)
            with open('%s/%s.%s.dis' % (dd, i, arm), 'w') as f:
                for fn in sorted(F[arm]):
                    f.write('<%s>:\n' % fn + ''.join(x + '\n' for x in F[arm][fn]))
        sc = lambda arm: F[arm].get('rx__search', F[arm].get('rx_search', []))
        cnt = lambda arm: '%d/%d' % (len(body(sc(arm), False)), len(body(sc(arm), True))) if arm in F else '-'
        eq = lambda x, y, nops: all(body(F[x][fn], False) == body(F[y].get(fn, []), False) for fn in F[x]) if nops else F[x] == F[y]
        return [lb, i, 'ok', ' '.join(a for a, _, _ in arms), cnt('OLD'), cnt('NEW'), cnt('NG'), cnt('OLDA'), cnt('NEWA'),
                ('y' if eq('NG', 'NEW', False) else 'n') if 'NG' in F else 'n/a',
                ('y' if eq('OLDA', 'OLD', True) else 'n') if 'OLDA' in F else '-',
                ('y' if eq('NEWA', 'NEW', True) else 'n') if 'NEWA' in F else '-']
    with ThreadPoolExecutor(J) as ex:
        res = list(ex.map(one, sorted(need)))
    bad = sum(x[2].startswith('BUILD-FAILED') for x in res)
    with open(out, 'w') as f:
        f.write('compiler\tid\tstate\tarms\told\tnew\tng\tolda\tnewa\tng_eq_new\tpad_only_old\tpad_only_new\n')
        for x in res:
            f.write('\t'.join(x) + '\n')
    ok = [x for x in res if x[2] == 'ok']
    print('u2cause_build guard n/a %d; ng_eq_new %d of %d; pad_only old %d new %d of %d' % (
        len(gfail), sum(x[9] == 'y' for x in ok), sum(x[9] != 'n/a' for x in ok), sum(x[10] == 'y' for x in ok),
        sum(x[11] == 'y' for x in ok), sum(x[10] != '-' for x in ok)))
    print('u2cause_build COMPLETE lines %d build_failed %d' % (len(res), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

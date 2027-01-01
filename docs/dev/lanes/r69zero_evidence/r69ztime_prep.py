"""r69ztime: the bundle and the census of R-69's SECOND population (docs/dev/lanes/r69ztime_rule.md; lane r69zero) = r69job's r69time_prep.py with
  ONLY its names changed: texts69z.py and texts69z.sha256 for texts69.py and texts69.sha256 (`diff` shows nothing else). No time is read here.
  python3 -I -B r69time_prep.py bundle|census    all inputs by environment, set by the R-69 jobs (121-main-r69time-gcc.job, 120-main-r69pre.job):
  OUT (the run dir), LIST (the rows to time: fresh69z.tsv), TOOLS (u2time_bundle.py, u2time_lib.py, by blob),
  IN (texts69z.py, texts69z.sha256), REPO, PO PO2 PN (the three pcrec binaries) PTRACE (O's -DPCREC_CAND_TRACE build), CC, J.
bundle: OUT/c/{O,O2,N}/ID.c (each built `pcrec -p rx --features all ARGS`), OUT/bundle/o/ID.c (O with --memfn=no-walk-vector, the
  made texts' input), OUT/bundle/t (texts69z.py's texts, hashes checked), OUT/bundle/b/ID (u2time_bundle.py made()), OUT/texts.tsv.
census: the rule's "Before the timing": O holds one byte walk loop; N holds `_WL(` (stratum c) or O's text/machine code
  (table, five); clang -O2 and -O3 object code equal O vs N (objdump, addresses cut). Prints `FINDING id why` lines; a finding is
  reported to main and changes nothing: the list never changes."""
import hashlib, os, re, subprocess, sys
import multiprocessing
from multiprocessing import Pool
multiprocessing.set_start_method('fork', force=True)   # the Mac's default is spawn, which re-runs this file

E = os.environ; OUT = E['OUT']; TOOLS = E['TOOLS']; CC = E.get('CC', 'gcc'); J = int(E.get('J', '4'))
sys.path.insert(0, TOOLS)
ARMP = {'O': E['PO'], 'O2': E['PO2'], 'N': E['PN']}
B = OUT + '/bundle'


def rows():
    return [dict(zip(('id', 'src', 'cmps', 'pattern_esc', 'args', 'stratum', 'freq', 'share'), l.rstrip('\n').split('\t')))
            for l in open(E['LIST'], encoding='latin-1') if l.strip()]


def compile_row(r):
    import u2time_lib as L
    pat = L.unesc(r['pattern_esc']); bad = []
    for a, p in ARMP.items():
        if L.compile_c(p, r['args'], pat, f"{OUT}/c/{a}/{r['id']}.c")[0]:
            bad.append(a)
    if L.compile_c(ARMP['O'], r['args'], pat, f"{B}/o/{r['id']}.c", ['--memfn=no-walk-vector'])[0]:
        bad.append('O-no-walk-vector')
    return r['id'], bad


def made_row(r):
    import u2time_bundle as BU, u2time_lib as L
    pat = L.unesc(r['pattern_esc'])
    k = BU.made(dict(id=r['id'], args=r['args']), pat, open(f"{B}/o/{r['id']}.c", encoding='latin-1').read())
    return r['id'], ['t/' + x for x in ('prose', 'log', 'source', 'records', 'short')] + k


def bundle():
    for x in ('c/O', 'c/O2', 'c/N', 'bundle/o', 'bundle/t', 'bundle/b', 'bundle/tmp'):
        os.makedirs(f'{OUT}/{x}', exist_ok=True)
    R = rows()
    with Pool(J) as p:
        C = p.map(compile_row, R, chunksize=2)
    refused = {i: b for i, b in C if b}
    for i, b in sorted(refused.items()):
        print('FINDING', i, 'pcrec refused or failed:', ' '.join(b))
    # the natural texts: texts69z.py at its pinned commit; its printed hashes must be texts69z.sha256's lines
    o = subprocess.run([sys.executable, '-I', '-B', E['IN'] + '/texts69z.py', E['REPO'], B + '/t'], capture_output=True, text=True)
    if o.returncode:
        sys.exit('r69time_prep: texts69z.py failed: ' + o.stderr[-300:])
    want = open(E['IN'] + '/texts69z.sha256').read().split('\n')
    if sorted(x for x in o.stdout.split('\n') if x) != sorted(x for x in want if x):
        sys.exit('r69time_prep: the natural texts differ from texts69z.sha256')
    for l in want:
        if l:
            n, sz, h = l.split()
            if hashlib.sha256(open(f'{B}/t/{n}', 'rb').read()).hexdigest() != h:
                sys.exit('r69time_prep: text ' + n + ' differs on disk from texts69z.sha256')
    print('r69time_prep natural texts: 5, hashes equal texts69z.sha256')
    # the made texts: u2time_bundle.made() (blob 782e6176f1fd) on O's no-walk-vector text, COVERSET from O's trace build
    os.environ['TRACE'] = E['PTRACE']; os.environ['PCREC'] = ARMP['O']; os.environ['CC'] = CC
    sys.argv = ['u2time_bundle', 'x', B]
    import u2time_bundle  # noqa: F401  (module state: OUT, TMP, TR, CC)
    with Pool(J) as p:
        M = dict(p.map(made_row, [r for r in R if r['id'] not in refused], chunksize=1))
    n = 0
    with open(OUT + '/texts.tsv', 'w') as f:
        for r in R:
            if r['id'] in M:
                n += len(M[r['id']]) - 5
                f.write(r['id'] + '\t' + ' '.join(M[r['id']]) + '\n')
    cnt = {}
    for t in M.values():
        for x in t[5:]:
            cnt[x] = cnt.get(x, 0) + 1
    print('r69time_bundle COMPLETE rows %d refused %d made texts %d (%s)' % (
        len(M), len(refused), n, ' '.join('%s %d' % kv for kv in sorted(cnt.items()))))


def norm(cmd, obj):
    t = subprocess.run(cmd + [obj], capture_output=True, text=True).stdout
    o = []
    for l in t.split('\n'):
        if 'file format' in l or not l.strip():
            continue
        l = re.sub(r'^\s*[0-9a-f]+:\s*', '', l); l = re.sub(r'^[0-9a-f]+ <', '<', l)
        l = re.sub(r'\b0x[0-9a-f]+\b', '0x', l); l = re.sub(r'\b[0-9a-f]+ (<[^>]*>)', r'\1', l)
        o.append(l.strip())
    return o


def machine(cc, flags, a, b, tag):
    """True when the two texts compile to the same code (objdump, addresses cut)"""
    ob = []
    for k, x in enumerate((a, b)):
        o = f'{OUT}/tmp/{tag}.{k}.o'
        r = subprocess.run([cc, *flags, '-w', '-c', '-fPIC', '-I', os.path.dirname(x), '-o', o, x], capture_output=True)
        if r.returncode:
            return None
        ob.append(norm(['objdump', '-d', '--no-show-raw-insn'], o))
    return ob[0] == ob[1] and len(ob[0]) > 3


def one_census(r):
    import u2time_lib as L
    i = r['id']; s = r['stratum']; po, pn = f'{OUT}/c/O/{i}.c', f'{OUT}/c/N/{i}.c'
    if not (os.path.exists(po) and os.path.exists(pn)):
        return i, s, ['no text (refused)']
    to = open(po, encoding='latin-1').read(); tn = open(pn, encoding='latin-1').read(); why = []
    w = len(L.CMP.findall(to)) + len(L.TAB.findall(to))
    if w != 1:
        why.append('O holds %d byte walk loops, not one' % w)
    if s.startswith('c'):
        if '_WL(' not in tn:
            why.append('N has no _WL(')
    elif tn != to and not machine(CC, ['-O2'], po, pn, i + '.g'):
        why.append('N differs from O in text and in %s -O2 machine code' % CC)
    for lv in ('-O2', '-O3'):
        m = machine('clang', [lv], po, pn, i + '.c' + lv[2])
        if m is None:
            why.append('clang %s did not build' % lv)
        elif not m:
            why.append('clang %s object code differs O vs N' % lv)
    return i, s, why


def census():
    os.makedirs(OUT + '/tmp', exist_ok=True)
    with Pool(J) as p:
        X = p.map(one_census, rows(), chunksize=2)
    with open(OUT + '/census.tsv', 'w') as f:
        for i, s, why in X:
            f.write('%s\t%s\t%s\n' % (i, s, 'ok' if not why else '; '.join(why)))
            for w in why:
                print('FINDING', i, s, w)
    print('r69time_census COMPLETE rows %d findings %d rows with one' % (len(X), sum(1 for _, _, w in X if w)))


if __name__ == '__main__':
    {'bundle': bundle, 'census': census}[sys.argv[1]]()

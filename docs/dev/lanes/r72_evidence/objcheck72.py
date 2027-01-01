"""r72 objcheck72.py: COMPILE ONLY (no timing, no clock read). R-72's CHECK FIRST (r72_rulings.md R-0): over the 684 timed
rows of R-71 (docs/dev/lanes/r71_evidence/time/pop.tsv), does the new DEFAULT text (R-72: both loops behind
`#if defined(__GNUC__) && !defined(__clang__)`) give each compiler the object code of the arm it was timed with?
  - a GNU C compiler that is not clang (gcc): the default's object code == R-71's FORCED arm (`--memfn=walk-rotated` of
    R-71's own binary), the arm R-71's gcc leg timed;
  - clang: the default's object code == TODAY's (the default of main b7e963b89, the base, before this change).

  python3 -I objcheck72.py OUT NEW BASE R71 LEG=CC[:WORD..] ..     (J=N: parallel rows; objcheck_cmd.sh is the entry)

NEW, BASE, R71: three pcrec binaries (this lane's tip, main b7e963b89, R-71's tip 59d2b693a); R-71's forced arm is the
flag `--memfn=walk-rotated` on R71. Per row, five texts, each
written as OUT/work/ID/ARM/rx.c (the same file name and prefix `rx` in every arm, so the objects can be compared):
  D  NEW default            O  BASE default (today's)            R  R71 --memfn=walk-rotated (R-71's forced, timed arm)
  F  NEW --memfn=walk-rotated (must be R's text)   N  NEW --memfn=no-walk-rotated (must be O's text: the deny is today's)
Per (row, leg): cc -O2 -w -c of D, O and R; `objdump -d --no-show-raw-insn` of each, the header line (the file name) cut.
The leg's KIND is read from the compiler itself (`cc -dM -E`): `gnu` where it defines __GNUC__ and not __clang__ (the
default's #if arm), `clang` where it defines __clang__, `other` else (reported, no expectation). Expected: gnu D==R, clang
D==O. A row that differs is printed (`DIFFER`) and listed in OUT/objcheck.tsv.

OUT/objcheck.tsv: id  walk(D holds the #if: 1/0)  leg  kind  D=R  D=O  expect  verdict(ok|DIFFER|-)  D=R(.o bytes)
OUT/texts.tsv:    id  walk  F=R  N=O  D-minus-#if-lines=O-or-R (the text checks; any `no` is a FAIL line)
OBJ_IDS=ID,ID.. (a smoke only) limits the rows. A row that is ok everywhere has its texts deleted once read.
Last line: `objcheck: COMPLETE rows N walk W legs L differ K text-fail T` (K and T are the verdict: 0 and 0 = PASS)."""
import csv, hashlib, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

H = os.path.dirname(os.path.abspath(__file__)); LANES = os.path.dirname(H)
POP = os.path.join(LANES, 'r71_evidence/time/pop.tsv')
un = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')
IF = '#if defined(__GNUC__) && !defined(__clang__)\n'
ROT = re.compile(r'^( *)if \(__builtin_expect\((.*), 1\)\) do ([a-z_]+)\+\+; while \(\2\);$', re.M)


def run(a, **k):
    q = subprocess.run(a, capture_output=True, timeout=600, **k)
    if q.returncode:
        raise RuntimeError('%s rc %d: %s' % (a[0], q.returncode, (q.stdout + q.stderr).decode('latin-1')[-300:]))
    return q.stdout


def kind(cc):
    m = run(cc + ['-dM', '-E', '-x', 'c', '/dev/null']).decode()
    g, c = '#define __GNUC__ ' in m, '#define __clang__ ' in m
    return 'clang' if c else 'gnu' if g else 'other'


def texts(u, out, bins):
    d = os.path.join(out, 'work', u['id']); pat = un(u['pattern_esc'])
    fl = ['--no-captures'] * (u['set'] == 'nocap') + ['-i'] * (u['icase'] == '1') + ['-e', 'utf8'] * (u['enc'] == 'utf8')
    t = {}
    for arm, b, x in (('D', bins[0], []), ('O', bins[1], []), ('R', bins[2], ['--memfn=walk-rotated']),
                      ('F', bins[0], ['--memfn=walk-rotated']), ('N', bins[0], ['--memfn=no-walk-rotated'])):
        os.makedirs(f'{d}/{arm}', exist_ok=True)
        run([b, *fl, *x, '-p', 'rx', '--features', 'all', '-o', f'{d}/{arm}/rx.c', '--pattern', pat])
        t[arm] = open(f'{d}/{arm}/rx.c', encoding='latin-1').read()
    walk = int(IF in t['D'])
    # D with its #if block resolved each way: the gnu arm must be R's text, the other arm O's (the default adds only the
    # #if, #else and #endif lines and the two loops between them)
    def arm_of(s, keep):
        o, st = [], None
        for ln in s.splitlines(True):
            if ln == IF: st = 1; continue
            if st and ln == '#else\n': st = 2; continue
            if st and ln == '#endif\n': st = None; continue
            if st is None or st == keep: o.append(ln)
        return ''.join(o)
    dg, do = arm_of(t['D'], 1), arm_of(t['D'], 2)
    return d, walk, dict(FR=t['F'] == t['R'], NO=t['N'] == t['O'], DgR=dg == t['R'], DoO=do == t['O'],
                         nif=t['D'].count(IF), nrot=len(ROT.findall(t['R'])))


def dis(cc, c):
    o = c[:-2] + '.' + cc[1] + '.o'
    run(cc[2] + ['-O2', '-w', '-c', c, '-o', o])
    txt = run(['objdump', '-d', '--no-show-raw-insn', o]).decode('latin-1').split('\n')
    body = '\n'.join(l for l in txt if not re.search(r'file format|^\S*rx\.[^ ]*\.o:', l))
    return body, hashlib.sha256(open(o, 'rb').read()).hexdigest()


def one(u, out, bins, legs):
    try:
        d, walk, tc = texts(u, out, bins)
    except Exception as e:
        return u['id'], None, [], 'TEXT RED ' + str(e)[:200]
    rows = []
    for leg in legs:
        try:
            (bd, hd), (bo, ho), (br, hr) = (dis(leg, f'{d}/{a}/rx.c') for a in 'DOR')
        except Exception as e:
            rows.append((u['id'], walk, leg[1], leg[0], '?', '?', '-', 'CC RED ' + str(e)[:200], '?')); continue
        exp = {'gnu': 'D=R', 'clang': 'D=O'}.get(leg[0], '-')
        got = {'D=R': bd == br, 'D=O': bd == bo}
        v = '-' if exp == '-' else 'ok' if got[exp] else 'DIFFER'
        rows.append((u['id'], walk, leg[1], leg[0], int(bd == br), int(bd == bo), exp, v, int(hd == hr)))
    tfail = not (tc['FR'] and tc['NO'] and tc['DgR'] and tc['DoO'])
    if not tfail and all(r[7] in ('ok', '-') for r in rows):
        shutil.rmtree(d)   # read and clean: ~1 GB over 684 rows otherwise; a DIFFER or text-fail row keeps its texts
    return u['id'], (walk, tc), rows, None


def main():
    out, bins, legs = sys.argv[1], sys.argv[2:5], []
    for s in sys.argv[5:]:
        name, cc = s.split('=', 1); cc = cc.split(':'); legs.append((kind(cc), name, cc))
    os.makedirs(out, exist_ok=True)
    U = list(csv.DictReader(open(POP, encoding='latin-1'), delimiter='\t', quoting=3))
    if os.environ.get('OBJ_IDS'): U = [u for u in U if u['id'] in os.environ['OBJ_IDS'].split(',')]   # a smoke only
    with open(f'{out}/legs.txt', 'w') as f:
        for k, n, cc in legs:
            f.write('%s\t%s\t%s\t%s\n' % (n, k, ' '.join(cc), run(cc + ['--version']).decode().splitlines()[0]))
    nw = differ = tfail = 0; red = []; per = {n: [0, 0, []] for k, n, cc in legs}   # leg -> compared, equal, differing ids
    with ThreadPoolExecutor(int(os.environ.get('J', '8'))) as ex, open(f'{out}/objcheck.tsv', 'w') as fo, \
            open(f'{out}/texts.tsv', 'w') as ft:
        fo.write('id\twalk\tleg\tkind\tD=R\tD=O\texpect\tverdict\tD=R.o\n')
        ft.write('id\twalk\tnif\tR_rot\tF=R\tN=O\tD_gnu_arm=R\tD_else_arm=O\n')
        for i, tc, rows, err in ex.map(lambda u: one(u, out, bins, legs), U):
            if err: red.append(i); print('RED', i, err, flush=True); continue
            walk, c = tc; nw += walk
            ok = c['FR'] and c['NO'] and c['DgR'] and c['DoO'] and c['nif'] == walk and c['nrot'] == walk
            tfail += not ok
            ft.write('%s\t%d\t%d\t%d\t%s\t%s\t%s\t%s\n' % (i, walk, c['nif'], c['nrot'], *('yes' if c[k] else 'no' for k in ('FR', 'NO', 'DgR', 'DoO'))))
            if not ok: print('TEXT FAIL', i, c, flush=True)
            for r in rows:
                fo.write('\t'.join(map(str, r)) + '\n')
                if r[7] in ('ok', 'DIFFER'):
                    per[r[2]][0] += 1; per[r[2]][1] += r[7] == 'ok'
                if r[7] not in ('ok', '-'): differ += 1; per[r[2]][2].append(i)
    for k, n, cc in legs:
        c, e, ids = per[n]
        print('objcheck %s compared %d equal %d differ %d   (kind %s: %s)' % (n, c, e, len(ids), k,
              {'gnu': 'default .o == R-71 forced arm', 'clang': 'default .o == the pre-change default'}.get(k, 'no expectation')))
        for i in sorted(ids): print('  differ %s %s' % (n, i))
    print('objcheck texts rows %d walk %d text-fail %d red %d   (forced == R-71 text, deny == pre-change text, '
          'the default\'s two #if arms == those two)' % (len(U), nw, tfail, len(red)))
    print('objcheck: COMPLETE rows %d walk %d legs %d differ %d text-fail %d red %d' % (len(U), nw, len(legs), differ, tfail, len(red)))
    return 0 if differ == tfail == len(red) == 0 else 1


if __name__ == '__main__':
    sys.exit(main())

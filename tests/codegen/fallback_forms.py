#!/usr/bin/env python3
"""fallback_forms.py COMPILER fallback_forms.tsv -- no default is refused where another form of the same pattern fits
(review r420, docs/dev/reviews/; the class guard of K278, D203). Run by run_fallback_table.sh section (h).

COMPILER is a trace build with BOTH emitted-byte limits lowered to 1000, so that the options (raise-only) can put a limit
anywhere above. Each pattern is compiled by default and with -fno-prefilter, --engine=vm, --unroll=1 and -fno-vm-free-search
(the way back of the row `decline-split`), the limits out of the way (a pattern flagged 8 keeps --unroll=8 in every form,
and --unroll=1 is not asked of it); then, for the total bytes and for the code bytes, the default is compiled again with that
limit SLACK above the smallest of them. A default refused -- there, or with the limits out of the way -- while another form
fits is a FAIL.
ONE exception: the smallest form is --unroll=1 and the default's run did take `unroll-rescue` (limits.md §8a¶5: the
compiler does not take a factor that declares less capacity, and the refusal is its answer).
It sees the forms and patterns it is given, no others. FORMS_J sets the pool (default: the cores, at most 8); the named
bug patterns are also run serially, and must come out as they did in the pool."""
import os, re, sys, subprocess
from multiprocessing import Pool

ALT = ('-fno-prefilter', '--engine=vm', '--unroll=1', '-fno-vm-free-search')
BIG, SLACK, SECONDS = 100000000, 400, 60
NAMED = ('K177', 'K179', 'K207-5', 'K207-7', 'K278', 'K278-islands', 'split-wait')
# Floors (K35): the limits asked (120 when written) and the defaults refused with the limits out of the way that were
# still asked of the forms (3: patterns libpcre2 refuses too, so no form fits them).
FLOOR, REFUSED_FLOOR = 115, 3

def compile_(comp, pat, enc, fl, feat, opt=(), total=BIG, code=BIG):
    """((total, code) or None where refused, the retry rows taken, the message)"""
    a = [comp, '--features', feat, '-p', 'rx', '--warn-emit-bytes=1', '--max-emit-bytes=%d' % total,
         '--max-emit-code-bytes=%d' % code]
    a += (['-i'] if 'i' in fl else []) + (['--ucp'] if 'u' in fl else []) + (['-e', 'utf8'] if enc != '-' else [])
    a += ['--unroll=8'] if '8' in fl else []
    r = subprocess.run(a + list(opt) + ['-o', '-', '--pattern', pat], stdout=subprocess.DEVNULL,
                       stderr=subprocess.PIPE, timeout=SECONDS)
    if r.returncode < 0:
        raise RuntimeError('died with signal %d' % -r.returncode)
    err = r.stderr.decode('latin-1')
    rows = {l.split('\t')[3].split()[0] for l in err.split('\n') if l.startswith('CANDTRACE\tfallback')}
    if r.returncode:
        why = [l for l in err.split('\n') if l.startswith('pcrec: ') and ': warning:' not in l and ': note:' not in l]
        return None, rows, (why or [''])[-1][:140]
    m = re.findall(r'large artifact: (\d+) bytes of emitted C source \((\d+) of code', err)   # the last: parts warn first
    if not m:
        raise RuntimeError('compiled, and no size was said')
    return (int(m[-1][0]), int(m[-1][1])), rows, ''

def one(job):
    """(name, limits asked, default refusals asked, excepted, [findings])"""
    comp, (name, enc, fl, feat, esc) = job
    pat = esc.encode('ascii').decode('unicode_escape').encode('latin-1')
    asked = refused = excepted = 0
    bad = []
    try:
        def run(*opt, **lim):
            return compile_(comp, pat, enc, fl, feat, opt, **lim)
        dflt, rows, why = run()
        fits = [(o, s) for o, s in ((o, run(o)[0]) for o in ALT if o != '--unroll=1' or '8' not in fl) if s]
        if dflt is None:
            refused = 1
            if fits:
                o, s = min(fits, key=lambda x: x[1][0])
                if o == '--unroll=1' and 'unroll-rescue' in rows:
                    excepted += 1
                else:
                    bad.append('refused by default, %s fits (%d bytes): %s' % (o, s[0], why))
        elif fits:
            for i, key in enumerate(('total', 'code')):
                o, s = min(fits, key=lambda x: x[1][i])
                lim = max(s[i] + SLACK, 1000)
                if lim >= dflt[i]:
                    continue
                asked += 1
                got, rows, why = run(**{key: lim})
                if got is None:
                    if o == '--unroll=1' and 'unroll-rescue' in rows:
                        excepted += 1
                    else:
                        bad.append('%s limit %d: refused, %s fits (%d bytes): %s' % (key, lim, o, s[i], why))
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        bad.append(str(e)[:200])
    return name, asked, refused, excepted, bad

def main():
    comp = sys.argv[1]
    pats = [l.rstrip('\n').split('\t') for l in open(sys.argv[2], encoding='ascii') if not l.startswith('#')]
    jobs = [(comp, p) for p in pats]
    with Pool(int(os.environ.get('FORMS_J') or min(os.cpu_count() or 1, 8))) as pool:
        res = pool.map(one, jobs, chunksize=1)
    got = {r[0]: r for r in res}
    for name in NAMED:
        if name not in got:
            print('FAIL: fallback forms: the %s pattern is not in the list' % name)
            continue
        alone = one(next(j for j in jobs if j[1][0] == name))
        if alone != got[name]:
            print('FAIL: fallback forms: %s alone %r, in the pool %r' % (name, alone[1:], got[name][1:]))
        elif not alone[1] + alone[2]:
            print('FAIL: fallback forms: %s: nothing was asked of it' % name)
        elif not alone[4]:
            print('PASS: fallback forms: %s: no form fits where the default is refused (%d limits asked)' % (name, alone[1]))
    for r in res:
        for b in r[4]:
            print('FAIL: fallback forms: %s: %s' % (r[0], b))
    asked, refused, excepted = (sum(r[i] for r in res) for i in (1, 2, 3))
    line = '%d patterns, %d limits asked, %d defaults refused with the limits out of the way, %d excepted' % (
        len(res), asked, refused, excepted)
    if asked < FLOOR or refused < REFUSED_FLOOR:
        print('FAIL: fallback forms: under a floor (%d limits, %d refused defaults): %s' % (FLOOR, REFUSED_FLOOR, line))
    elif not any(r[4] for r in res):
        print('PASS: fallback forms: no refused default that another form fits: ' + line)
    else:
        print('fallback forms: ' + line)

if __name__ == '__main__':
    main()

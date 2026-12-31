"""tests/captures/finish_check.py -- [ENG-TDFA] the finish of a pattern's moving groups, walked against libpcre2.

pcrec builds a finish on request (`build/pcrec-harness --harness=finish-listing`, src/opt/mark_finish.c) and writes it as
text. For each pattern of a population this script takes that text and nothing else of pcrec, walks every match and every
retry after an empty match with it (finish_replay.c, three walks), and compares every group with libpcre2's.

usage: finish_check.py HARNESS WORKDIR [-j N] [-v] POPULATION[:SEED:N] ...
  POPULATION is a generator of finish_pops.py (named, declined, fields, empties, big,
  family, page, anchored, utf8), or with --evidence DIR one of
  that directory's pops.py too (cases, pop, pieces).
Each population states its REACH (REACH below): what its matches must have met, red at zero; `named` also has one for a
single pattern (finish_pops.MUST). `named`, `declined`, `fields`, `big` and `family` say, pattern by pattern, whether there IS a finish; a
generated one has a FLOOR of finishes, and elsewhere a decline is counted under its reason. A crash, a refusal, or a pattern of
JUDGED without a match that libpcre2 finished is red. 
Before the populations, ALONE: the listing leaves its compile alone."""
""
import argparse
import ctypes as C
import itertools
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finish_pops

COUNTS = ('match', 'retry', 'bad', 'bad_reg', 'bad_fast', 'bad_retry', 'gave_up', 'set', 'loop', 'shift', 'copy', 'view',
          'nl', 'early', 'ctx', 'cycle', 'nllist', 'copyk', 'miss')
WALK = ('origins', 'registers', 'as it will run')
ALWAYS = ('match', 'set')
REACH = {'named': 'retry loop shift copy view nl early ctx cycle nllist copyk', 'family': 'retry loop shift copy early',
         'page': 'retry loop early', 'anchored': 'retry loop copy view nl early ctx nllist', 'utf8': 'retry loop view early nllist',
         'empties': 'retry loop shift copy view early', 'big': 'loop shift copy early copyk', 'fields': 'shift copy'}
JUDGED = ('named', 'fields', 'big')         # each of their patterns has a match that libpcre2 finishes
# of 100 patterns of a generated population, at least so many have a finish (each run is some points above)
FLOOR = {'page': 64, 'anchored': 77, 'utf8': 82, 'empties': 72}
# what a population's registers and register copies may cost, all patterns together (measured 2026-12-29: 271 registers and 522
# copies run a 1,000 matches): no answer shows a worse colouring (r416 F14, r418 F7)
CEILING = {'big': (285, 560)}
FAULT = ('BROKEN', 'CRASH', 'INTERNAL', 'TIMEOUT', 'refused:')      # red in every population
ENV = {}


def listing(pat, flags, utf8, opts=()):
    """-> (text of the listing, None) or (None, why there is none)"""
    p = pat if not flags else b'(?' + flags.encode() + b')' + pat
    out = os.path.join(ENV['work'], 'o%d.c' % os.getpid())
    cmd = [ENV['harness'], '--features', 'all', '--harness=finish-listing', '--warn-emit-bytes=0', '-p', 'rx', '-o', out,
           *(['-e', 'utf8'] if utf8 else []), *opts, '--pattern', p]
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=ENV['wall'])
    except subprocess.TimeoutExpired:
        return None, 'TIMEOUT pcrec'
    t = r.stderr.decode('latin-1')
    # how the compile ended comes first: it may have listed a finish or a decline before it died
    if r.returncode < 0:
        return None, 'CRASH signal %d' % -r.returncode
    if 'runtime error:' in t or 'Sanitizer' in t:
        return None, 'BROKEN compile, exit %d: %s' % (r.returncode, next(x for x in t.split('\n') if 'runtime error:' in x or 'Sanitizer' in x)[:200])
    if 'internal error' in t:
        return None, 'INTERNAL ' + t.strip().split('\n')[-1][:120]
    if r.returncode:
        return None, 'refused: ' + t.strip().split('\n')[-1][:70]
    i = t.rfind('finish-listing begin')
    j = t.rfind('finish-listing declined ')
    if i > j:
        k = t.find('finish-listing end', i)
        return (t[t.index('\n', i) + 1:k], None) if k > 0 else (None, 'BROKEN listing')
    if j >= 0:
        return None, 'declined: ' + t[j + 24:].split('\n')[0]
    return None, 'BROKEN compile: neither a listing nor a decline'


# the lever only looks (K283): the same compile with and without it ends the same way. (pattern, refused?, the
# line the listing says, reason included: a case that lists something else no longer reaches what it is here for)
OVER = b'finish-listing declined the machine that finds them is over a limit (4096 states)'
LISTED = b'finish-listing begin finish-search'
ALONE = ((b'((a)|ab){0,3000}c', True, OVER), (b'(a|b)*a(?:a|b){13}', True, OVER), (b'((a)|ab){0,4000}c', True, OVER),
         (b'(a*)(b*)', False, LISTED), (b'(a)?(.)*.', False, LISTED))


def split_trace(err):
    """-> (stderr without the build trace's lines, the set of the trace's lines for a finish's build)"""
    lines = err.split(b'\n')
    return (b'\n'.join(x for x in lines if not x.startswith(b'DFA')),
            {x for x in lines if x.startswith(b'DFABUILD\tsite=finish')})


def lever_alone():
    """-> the number of ALONE cases where the listing changed how the compile ended, or what the finish's build
    did: the trace of the build the compile runs after the listing's says what a plain compile's says"""
    env = dict(os.environ, PCREC_DFA_BUILD_TRACE='1')
    bad = 0
    for pat, refused, line in ALONE:
        cmd = [ENV['harness'], '--features', 'all', '--engine=dfa', '-p', 'rx', '-o', '-', '--pattern', pat]
        try:
            a, b = (subprocess.run(cmd + extra, stdin=subprocess.DEVNULL, capture_output=True, timeout=ENV['wall'], env=env)
                    for extra in ([], ['--harness=finish-listing']))
        except subprocess.TimeoutExpired:
            why = 'TIMEOUT'
        else:
            aerr, abuilds = split_trace(a.stderr)
            berr, bbuilds = split_trace(b.stderr)
            why = ('without the listing, exit %d where %d is expected' % (a.returncode, refused) if a.returncode != refused else
                   'exit %d with the listing, %d without' % (b.returncode, a.returncode) if b.returncode != a.returncode else
                   'not the listing line expected' if line not in berr.split(b'\n') else
                   'the listing changed what the compile says' if not berr.endswith(aerr) else
                   'no build trace for the finish' if not abuilds else
                   'the listing changed the build the compile runs' if abuilds != bbuilds else
                   'the listing changed the artifact' if b.stdout != a.stdout else None)
        if why:
            bad += 1
            print('WRONG', 'lever alone', pat.decode(), why, sep='\t')
    print('the lever alone: patterns %d, WRONG %d' % (len(ALONE), bad))
    return bad


def one(job):
    name, flags, pat, utf8, subs, *more = job
    more = more[0] if more else {}
    text, why = listing(pat, flags, utf8, more.get('opts', ()))
    if text is None:
        return name, flags, pat, why, None
    cnt, w, wg = (C.c_long * len(COUNTS))(), (C.c_long * 8)(), (C.c_long * 2000)()
    opt = (0x8 if 'i' in flags else 0) | (0x20 if 's' in flags else 0) | (0x80 if 'x' in flags else 0) | \
          (0x400 if 'm' in flags else 0) | (0x80000 if utf8 else 0) | (0x20000 if 'u' in flags else 0)
    ln = (C.c_uint32 * max(1, len(subs)))(*map(len, subs))
    lib = C.CDLL(ENV['so'])
    judge = more.get('judge', pat)
    rc = lib.check(judge, C.c_size_t(len(judge)), opt, C.create_string_buffer(text.encode()), b''.join(subs), ln, len(subs),
                   C.c_size_t(ENV['every']), C.c_uint32(ENV['limit']), cnt, w, wg)
    if rc:
        return name, flags, pat, ('BROKEN listing, line %d' % (-1000 - rc) if rc <= -1000 else 'BROKEN group count' if rc == -999
                             else 'libpcre2 refuses it (%d)' % rc), None
    d = dict(zip(COUNTS, cnt))
    head = text[text.index('shape'):].split('\n')[0].split()
    d['raw'] = sum(x.startswith('state ') for x in text.split('\n'))
    d['marks'] = int(head[6])
    r = [x for x in text.split('\n') if x.startswith('registers ')]
    if not r:
        return name, flags, pat, 'BROKEN listing: no registers', None
    d['states'], d['regs'], slots, looked = map(int, r[0].split()[1:])
    if 2 * looked > 5 * slots and name.count('(.*)') >= 8:      # 2.0; last in, first out 2.6 to 3.0
        d['wrong'] = 'the slot analysis looked at %d slots for %d' % (looked, slots)
    if w[0] >= 0:
        g = lambda o: ' '.join('%d..%d' % (wg[o + 2 * i], wg[o + 2 * i + 1]) if wg[o + 2 * i] >= 0 else '-'
                               for i in range(pat.count(b'(') + 1) if wg[o + 2 * i] or wg[o + 2 * i + 1])
        d['wrong'] = '%r S=%d E=%d%s, walk by %s (rc %d): libpcre2 %s, the finish %s' % (
            subs[w[0]][:80], w[1], w[2], ' retry' if w[3] else '', WALK[w[4]], w[5], g(0), g(1000))
    return name, flags, pat, None, d


def settle(env):
    ENV.update(env)      # in each worker


def results(pool, gen):
    """in order, a batch at a time: a population's subjects do not all have to be in memory"""
    while batch := list(itertools.islice(gen, 256)):
        yield from pool.map(one, batch)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('harness'), a.add_argument('work'), a.add_argument('pops', nargs='+')
    a.add_argument('-j', type=int, default=4), a.add_argument('--evidence'), a.add_argument('-v', action='store_true')
    a.add_argument('--every', type=int, default=24), a.add_argument('--limit', type=int, default=300000)
    a.add_argument('--wall', type=float, default=60)
    a = a.parse_args()
    ENV.update(harness=a.harness, work=a.work, every=a.every, limit=a.limit, wall=a.wall, so=os.path.join(a.work, 'finish_replay.so'))
    subprocess.run([os.environ.get('CC', 'gcc'), '-O2', '-shared', '-fPIC', '-Wall', '-o', ENV['so'], HERE + '/finish_replay.c']
                   + os.environ.get('PCRE2_CFLAGS', '').split() + (os.environ.get('PCRE2_LIBS') or '-lpcre2-8').split(), check=True)
    extra = None
    if a.evidence:
        sys.path.insert(0, os.path.abspath(a.evidence))
        import pops as extra
    red = lever_alone()
    good = len(ALONE) - red
    with ProcessPoolExecutor(a.j, initializer=settle, initargs=(dict(ENV),)) as pool:
        for spec in a.pops:
            pop, seed, n = (spec.split(':') + ['1', '0'])[:3]
            gen = finish_pops.get(pop, int(seed), int(n)) or (extra and extra.get(pop, int(seed), int(n)))
            want = finish_pops.expect(pop)
            tot, why, np, nw = dict.fromkeys(COUNTS, 0), {}, 0, 0
            big, regs = (0, 0, 0), 0
            for name, flags, pat, no, d in results(pool, gen):
                np += 1
                bad = None
                if no:
                    why[no] = why.get(no, 0) + 1
                    if no.split()[0] in FAULT:
                        bad = no
                    elif want is not None and (not want[name] or want[name] not in no):
                        bad = 'no finish, expected %r: %s' % (want[name] or 'one', no)
                else:
                    if want is not None and want[name]:
                        bad = 'a finish where %r declines it' % want[name]
                    for k in COUNTS:
                        tot[k] += d[k]
                    big = max(big, (d['raw'], d['states'], d['regs']))
                    regs += d['regs']
                    bad = bad or d.get('wrong')
                    if not bad and pop in JUDGED and not d['match']:
                        bad = 'no match was compared, libpcre2 gave up %d times' % d['gave_up']
                    if not bad and pop == 'named' and not d[finish_pops.MUST.get(name, 'match')]:
                        bad = 'its matches never met: ' + finish_pops.MUST[name]
                    if a.v:
                        print(name[:70], flags or '-', ' '.join('%s=%d' % (k, v) for k, v in d.items() if k != 'wrong'), sep='\t')
                if bad:
                    nw += 1
                    if nw <= 8:
                        print('WRONG', name[:60], pat.decode('utf8', 'backslashreplace'), flags or '-', bad, sep='\t')
            miss = [k for k in ALWAYS + tuple(REACH.get(pop, '').split()) if not tot[k] and pop != 'declined']
            print('%s: patterns %d, no finish %d, WRONG %d; matches %d, retries %d, walks that miss E %d, groups set %d, libpcre2 gave up %d'
                  % (spec, np, sum(why.values()), nw, tot['match'], tot['retry'], tot['miss'], tot['set'], tot['gave_up']))
            print('  reached: ' + ' '.join('%s=%d' % (k, tot[k]) for k in COUNTS[8:-1]) + '; largest: states %d, merged %d, registers %d' % big
                  + '; registers in all %d, copies run a 1,000 matches %d' % (regs, tot['copy'] * 1000 // max(1, tot['match'])))
            for k, v in sorted(why.items(), key=lambda x: -x[1])[:12]:
                print('  no finish %d: %s' % (v, k))
            nf = np - sum(why.values())
            if nf * 100 < FLOOR.get(pop, 0) * np:
                print('RED: %s: a finish for %d patterns of %d, fewer than %d in 100' % (spec, nf, np, FLOOR[pop]))
                red += 1
            if pop in CEILING and (regs > CEILING[pop][0] or tot['copy'] * 1000 > CEILING[pop][1] * tot['match']):
                print('RED: %s: more registers or register copies than %d and %d' % (spec, *CEILING[pop]))
                red += 1
            if miss:
                print('RED: %s never reached: %s' % (spec, ' '.join(miss)))
            sys.stdout.flush()
            red += nw + len(miss)
            good += np - nw
    print('checks passed: %d\nchecks failed: %d' % (good, red))
    return red > 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except BrokenProcessPool:       # a listing that contradicts itself
        print('WRONG: a walk crashed\nchecks passed: 0\nchecks failed: 1')
        sys.exit(1)

#!/usr/bin/env python3
"""tests/captures/moving_check.py -- [ENG-TDFA] step T2: under `--engine=dfa` an artifact reports the groups that move, through
the finish it holds (src/gen/emit_finish.c). finish_check.py asks the finish as a listing; this asks the compiled artifact.

For every subject: the search from every start, match-here at every start, find-all with its retries after an empty match one
at a time and three at a time, and the whole text (fixed_drv.c); every group of every match, against libpcre2 (fixed_oracle.c).
Where libpcre2 gives up, and for every pattern of `named` or under --vm, the same questions go to the forced VM artifact.

usage: moving_check.py PCREC WORKDIR [-j N] [--vm] POPULATION[:SEED:N] ...
  declined  finish_pops.DECLINED: refused under --engine=dfa with the true reason, and the default artifact's groups right
  corpus    every pattern of tests/**/*.rxt whose `--engine=dfa` artifact holds a finish; corpus:K:N takes the K-th of every N
  others    finish_pops.py's: named, big, family, empties, page, anchored, utf8
REACH: what the emitted text of a population's artifacts must contain, red at zero. Prints FAIL: lines; exit 1 on one."""
import argparse
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finish_pops  # noqa: E402
import fixed_check as F  # noqa: E402

HOLDS = b'__groups(const unsigned char *subject'
SHAPES = {      # name: what the emitted text has where the emitter wrote it
    'retry': rb'    if \(retry\) \{', 'own-retry': rb'(?s)#define RX_COMPOUND "split".* rx__groups\(const',
    'match-alone': rb'\n    int found = rx__span\(ctx->', 'part-match-alone': rb'\n    int r = rx__\w+__span\(ctx->',
    'loop': rb'    while \(at < match_end && .*\) at\+\+;', 'loop-writes': rb'do at\+\+; while', 'any-loop': rb'    at = match_end;',
    'copy': rb'\n +r\d+ = r\d+;', 'copy-k': rb'\n +r\d+ = r\d+ [+-] ', 'switch': rb'switch \(rx_\w*groups_class|switch \(\w+\[subject\[at',
    'start-byte': rb'subject\[at - 1\]', 'start-0': rb'if \(at == 0\)', 'view-end': rb'if \(at == subject_length\) goto end',
    'view-nl': rb"subject\[at\] == '\\n'\) goto end", 'step-nl': rb"subject\[at\] == '\\n'\) \{", 'early': rb'\ns\d+:\n    goto end',
    'unset': rb'moved\[\d+\] = PCREC_UNSET', 'trap': rb'\nlost:'}
REACH = {'named': list(SHAPES), 'corpus': ['own-retry', 'part-match-alone', 'retry', 'match-alone', 'loop', 'switch']}
# of 100 patterns of a generated population so many are answered by an artifact (each run is some points above)
FLOOR = {'page': 90, 'anchored': 60, 'utf8': 70, 'empties': 60}
# where libpcre2 has a defect (docs/dev/upstream_issues.md U9) and the corpus holds pcrec's answer: the forced VM judges
DEVIATES = (rb'(a?)(?>(b){0,4})a',)
CORPUS = 390       # patterns of the whole corpus whose artifact holds a finish: 411 at this writing
MATCHES = {'named': 20000, 'big': 1000}
ALL = ('named', 'big', 'family', 'corpus')      # each pattern of these has an artifact


def reason(why):
    """the sentence of a refusal, without the pattern's own place"""
    return re.sub(r' \(pattern offset \d+\)$', '', why)


def population(t, spec):
    """[(name, opts, pattern, subjects)]"""
    pop, seed, n = (spec.split(':') + ['1', '0'])[:3]
    if pop == 'corpus':
        rows = [(o, p, s) for o, p, s in F.corpus(t)][int(seed) - 1::int(n) or 1]
        return [('', o, p, F.near(s, o, p)) for o, p, s in rows]
    out = []
    gen = finish_pops.get(pop, int(seed), int(n))
    if pop == 'family' and int(n):      # it takes no count of its own: one in n
        gen = list(gen)[::int(n)]
    for name, flags, pat, utf8, subs, *_ in gen:
        p = (b'(?' + flags.encode() + b')' if flags else b'') + pat
        o = 'u' if utf8 else '-'
        if pop == 'big':
            subs = [s for s in subs if len(s) <= 200]
            subs = subs[:40] + subs[40::max(1, len(subs) // 80)]
        else:
            subs = F.near(list(subs)[:400], o, p)
        out.append((name, o, p, subs))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pcrec'), ap.add_argument('work'), ap.add_argument('pops', nargs='+')
    ap.add_argument('-j', type=int, default=4), ap.add_argument('--vm', action='store_true')
    a = ap.parse_args()
    t = F.Tools(os.path.abspath(a.pcrec), os.path.abspath(a.work))

    def pcre2(o, p, subs):
        try:
            return F.libpcre2(t, o, p, subs)
        except F.subprocess.TimeoutExpired:
            return 'libpcre2: out of time'

    def gives_up(want):
        return 'error -47' in want or 'out of time' in want

    def one(job):
        """-> (kind, detail, matches, artifact, asked of the VM)"""
        tag, pop, (name, o, p, subs) = job
        try:
            got = F.answers(t, tag, o, p, subs)
            if isinstance(got, str):
                return ('refused' if got.startswith('refused: pcrec: ') else 'wrong'), got, 0, b'', 0
            if pop == 'corpus' and HOLDS not in got[2]:
                return 'none', '', 0, b'', 0
            want = pcre2(o, p, subs)
            for most in (16, 5):        # a pattern whose tries multiply: its short subjects
                if not (isinstance(want, str) and gives_up(want)):
                    break
                keep = [i for i, s in enumerate(subs) if len(s) <= most]
                subs, got = [subs[i] for i in keep], ([got[0][i] for i in keep], *got[1:])
                want = pcre2(o, p, subs)
            gave_up = isinstance(want, str)
            if gave_up and not gives_up(want):
                return 'wrong', want, 0, got[2], 0
            # every match reported, in all five ways of asking: `S,E;..`
            n = sum(x.count(' ') - x.count(' -') for x in got[0])
            v = None if gave_up or p in DEVIATES else F.compare(got, want, subs)
            if v and v.why:
                return 'wrong', v.why, 0, got[2], 0
            if v and not (a.vm or pop == 'named'):
                return 'equal', '', n, got[2], 0
            try:
                vm = F.answers(t, tag + 'v', o, p, subs, engine='vm', on='vm')
            except F.subprocess.TimeoutExpired:
                return ('unjudged', '', 0, got[2], 0) if gave_up else ('equal', '', n, got[2], 0)
            if isinstance(vm, str):
                return 'wrong', 'the forced VM: ' + vm, 0, got[2], 0
            for s, g, w in zip(subs, got[0], vm[0]):
                for col, x, y in zip(F.COLS, g.split('|'), w.split('|')):
                    # the VM has a budget of steps, which its answer names
                    if x != y and 'rc-' not in y:
                        return 'wrong', '%s on %r: pcrec%s, the forced VM%s' % (col, s, x, y), 0, got[2], 0
            return 'equal', '', n, got[2], 1 + (v is None)
        except F.subprocess.TimeoutExpired as e:
            return 'wrong', 'ran out of time: %s' % os.path.basename(e.cmd[0]), 0, b'', 0

    def declined(job):
        tag, (p, why, *opts) = job
        o = 'u' if 'utf8' in opts else '-'
        p = p.encode()
        rc, _, msg = t.emit('rx', o, p, None)
        # over a limit, a lookaround the DFA was to host is what the refusal names
        said = finish_pops.SAID[finish_pops.L_VM if why == finish_pops.L_SEARCH and '(?<=' in p.decode() else why]
        if rc != 1 or said not in msg:
            return 'exit %d, %s; it should say %r' % (rc, msg, said)
        if b'(?C' in p or b'4000' in p:     # a callout's function is the caller's; libpcre2 refuses the size
            return None if b'\n#define RX_ENGINE "vm"' in t.emit('rx', o, p, None, engine='auto')[1] else 'the default is no VM artifact'
        subs = F.near([b'ab', b'aab1 b', b'fooa ab', b'abc'], o, p)
        got, want = F.answers(t, tag, o, p, subs, engine='auto', on='vm'), F.libpcre2(t, o, p, subs)
        if b'\\K' in p and not isinstance(got, str):      # the length match-here returns is not group 0's: `?` says so
            got = ([x.replace('?', '') for x in got[0]], *got[1:])
        return F.compare(got, want, subs).why

    with ThreadPoolExecutor(a.j) as pool:
        for k, spec in enumerate(a.pops):
            pop = spec.split(':')[0]
            if pop == 'declined':
                rows = [r for r in finish_pops.DECLINED if r[1] in finish_pops.SAID]
                bad = [(r[0], x) for r, x in zip(rows, pool.map(declined, [('d%d' % i, r) for i, r in enumerate(rows)])) if x]
                for r in bad[:8]:
                    F.bad('declined: %s: %s' % r)
                if len(rows) < 15:
                    F.bad('declined: %d patterns' % len(rows))
                elif not bad:
                    F.ok('declined: %d patterns, each refused under --engine=dfa for its reason, their default artifacts right' % len(rows))
                continue
            rows = population(t, spec)
            res = list(pool.map(one, [('m%d_%d' % (k, i), pop, r) for i, r in enumerate(rows)]))
            rows, res = zip(*[(r, x) for r, x in zip(rows, res) if x[0] != 'none']) if pop == 'corpus' else (rows, res)
            wrong = [(r, x[1]) for r, x in zip(rows, res) if x[0] == 'wrong' or 'internal error' in x[1]]
            refused = [(r, reason(x[1])) for r, x in zip(rows, res) if x[0] == 'refused']
            if pop in ALL and pop != 'corpus':
                wrong += refused
            for r, x in wrong[:8]:
                F.bad('%s: %s %s: %s' % (pop, r[1], r[2].decode('utf8', 'backslashreplace')[:100], x))
            equal = sum(x[0] == 'equal' for x in res)
            matches = sum(x[2] for x in res)
            shapes = {s: sum(bool(re.search(e, x[3])) for x in res) for s, e in SHAPES.items()}
            miss = [s for s in REACH.get(pop, []) if not shapes[s]]
            if miss:
                F.bad('%s: no artifact has: %s' % (spec, ' '.join(miss)))
            need = [r for r in refused if ' requires the VM engine' not in r[1]]
            if pop in FLOOR and equal * 100 < FLOOR[pop] * (equal + len(wrong) + len(need)):
                F.bad('%s: only %d of %d patterns are answered by an artifact' % (spec, equal, len(rows)))
            if pop == 'corpus':
                refused = [r for r in refused if 'cannot report' in r[1]]
                if equal * int((spec + ':1:1').split(':')[2]) < CORPUS * .75:
                    F.bad('%s: only %d patterns hold a finish' % (spec, equal))
            unjudged = [r[2] for r, x in zip(rows, res) if x[0] == 'unjudged']
            if unjudged:
                print('  no judge finished: %d, such as %r' % (len(unjudged), unjudged[0]))
            if len(unjudged) * 100 > len(rows):
                F.bad('%s: %d of %d patterns had no judge' % (spec, len(unjudged), len(rows)))
            if matches < MATCHES.get(pop, 1):
                F.bad('%s: only %d matches' % (spec, matches))
            for w in sorted({r[1] for r in refused}):
                print('  refused %d: %s' % (sum(r[1] == w for r in refused), w[:200]))
            print('  artifacts with: ' + ' '.join('%s=%d' % s for s in shapes.items()))
            if not wrong:
                F.ok('%s: %d patterns, %d matches in five ways of asking, every group right (%d refused; the forced VM asked for %d, for %d alone)'
                     % (spec, equal, matches, len(refused), sum(x[4] > 0 for x in res), sum(x[4] == 2 for x in res)))
            elif len(wrong) > 8:
                F.bad('%s: %d more patterns are wrong' % (spec, len(wrong) - 8))
            sys.stdout.flush()
    print('checks passed: %d\nchecks failed: %d' % (F.npass, F.nfail))
    return 1 if F.nfail else 0


if __name__ == '__main__':
    sys.exit(main())

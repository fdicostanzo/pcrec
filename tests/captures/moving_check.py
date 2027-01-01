#!/usr/bin/env python3
"""tests/captures/moving_check.py -- [ENG-TDFA] step T2: under `--engine=dfa` an artifact reports the groups that move, through
the finish it holds (src/gen/emit_finish.c). finish_check.py asks the finish as a listing; this asks the compiled artifact.

For every subject: the search from every start, match-here at every start, find-all with its retries after an empty match one
at a time and three at a time, and the whole text (fixed_drv.c); every group of every match, against libpcre2 (fixed_oracle.c).
Where libpcre2 gives up, and for every pattern of `named` or under --vm, the same questions go to the forced VM artifact.
The walk's text is held where no answer can show a loss (finish_pops.TEXT).

usage: moving_check.py PCREC WORKDIR [-j N] [--vm] POPULATION[:SEED:N] ...
  declined  finish_pops.DECLINED: refused under --engine=dfa with the true reason, and the default artifact's groups right
  corpus    every pattern of tests/**/*.rxt whose `--engine=dfa` artifact holds a finish; corpus:K:N takes the K-th of every N
  guard     the judge itself (`judge_check`); every entry at a start inside a UTF-8 character, and of an ill-formed text under -futf-check (moving_guard.c)
  others    finish_pops.py's: named, big, family, empties, page, anchored, utf8
REACH: what the emitted text of a population's artifacts must contain, red at zero.
RECORDS: each artifact is written again by the pcrec-harness beside PCREC with --harness=state-records, which refuses a record the
writer of its states (src/gen/state_code.c) must not be given: the same artifact, no refusal, and the states whose records were
checked counted, red at fewer than it wrote. Prints FAIL: lines; exit 1 on one."""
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
    'copy': rb'(?:\n +|[{:;] )r\d+ = r\d+;', 'copy-k': rb'(?:\n +|[{:;] )r\d+ = r\d+ [+-] ', 'switch': rb'switch \(rx_\w*groups_class|switch \(\w+\[subject\[at',
    'start-byte': rb'subject\[at - 1\]', 'start-0': rb'if \(at == 0\)', 'view-end': rb'if \(at == subject_length\) goto end',
    'view-nl': rb"subject\[at\] == '\\n'\) goto end", 'step-nl': rb"subject\[at\] == '\\n'\) \{", 'early': rb'\ns\d+:\n    goto end',
    'unset': rb'moved\[\d+\] = PCREC_UNSET', 'trap': rb'\nlost:'}
REACH = {'named': list(SHAPES), 'corpus': ['own-retry', 'part-match-alone', 'retry', 'match-alone', 'loop', 'switch']}
# of 100 patterns of a generated population so many are answered by an artifact (each run is some points above)
FLOOR = {'page': 90, 'anchored': 60, 'utf8': 70, 'empties': 60}
# where libpcre2 has a defect (docs/dev/upstream_issues.md U9) and the corpus holds pcrec's answer: the forced VM judges
DEVIATES = (rb'(a?)(?>(b){0,4})a',)
CORPUS = 390       # patterns of the whole corpus whose artifact holds a finish: 411 at this writing
# of 100 patterns that have an artifact, so many have the whole-text one too; and at most so many are judged by the VM alone
WHOLE, ALONE = 95, 3
MATCHES = {'named': 20000, 'big': 1000}
ALL = ('named', 'big', 'family', 'corpus')      # each pattern of these has an artifact


def reason(why):
    """the sentence of a refusal, without the pattern's own place"""
    return re.sub(r' \(pattern offset \d+\)$', '', why)


def walk(art):
    """the walks of an artifact, its `__groups` functions"""
    return b''.join(re.findall(rb'(?s)__groups\(const.*?\n}\n', art))


def by_records(t, o, p, art):
    """what is wrong with the records of an artifact's walks, or the number of them that were checked"""
    harness = os.path.join(os.path.dirname(t.pcrec), 'pcrec-harness')
    r = F.subprocess.run([harness, '--harness=state-records', '-p', 'rx', '--features', 'all', '--engine=dfa', '-o', '-',
                          *(['-e', 'utf8'] if 'u' in o else []), *(['-i'] if 'i' in o else []), *(['--ucp'] if 'p' in o else []),
                          '--pattern', p], capture_output=True, timeout=t.t_cc)
    if r.returncode:
        return 'the record check: ' + r.stderr.decode('utf8', 'replace').strip()[:300]
    if r.stdout != art:
        return 'the record check gives another artifact'
    n = [(int(x), int(y)) for x, y in re.findall(rb'STATERECORDS \S+__groups states=(\d+) checked=(\d+)', r.stderr)]
    if not n or any(checked < max(1, states) for states, checked in n):
        return 'the record check did not see every state of a walk, (written, checked): %r' % n
    return sum(checked for _, checked in n)


def by_vm(subs, got, vm):
    """(what the forced VM says is wrong or None, columns it judged, columns there are). It has a budget of steps, and a column
    whose answer names it (`rc-`) is no verdict."""
    if not len(subs) == len(got) == len(vm):
        return '%d answers, the forced VM %d, for %d subjects' % (len(got), len(vm), len(subs)), 0, 0
    judged = total = 0
    for s, g, w in zip(subs, got, vm):
        g, w = g.split('|'), w.split('|')
        if len(g) != len(w):
            return '%d columns on %r, the forced VM %d' % (len(g), s, len(w)), judged, total
        for col, x, y in zip(F.COLS, g, w):
            if not x or not y:      # one of the two has no whole-text artifact, over a limit: WHOLE counts them
                continue
            total += 1
            if 'rc-' in y:
                continue
            judged += 1
            if x != y:
                return '%s on %r: pcrec%s, the forced VM%s' % (col, s, x, y), judged, total
    return None, judged, total


def unset_groups(got):
    """the groups that no answer of a pattern sets: its subjects do not reach them"""
    seen, count = set(), 0
    for line in got:
        for m in line.replace('|', ' ').split():
            if ';' in m or ',' in m:
                pairs = m.split(';')
                count = max(count, len(pairs) - 1)
                seen.update(k for k, x in enumerate(pairs) if k and x != '~')
    return sorted(set(range(1, count + 1)) - seen) if count else [0]


def judge_check():
    """by_vm on answers that must not pass (review r418 F6): none, too few, only budgets spent, a wrong one"""
    s, g = [b'a', b'b'], [' 0,1| 0,1| -| -|'] * 2
    spent = [' rc-2| rc-2| rc-2| rc-2| rc-2'] * 2
    said = [by_vm(s, g, g), by_vm(s, g, []), by_vm(s, g, g[:1]), by_vm(s, g, spent), by_vm(s, g, [g[0], g[0].replace('0,1', '0,2')]),
            by_vm(s, [x + ' 0,1' for x in g], g), by_vm(s, g, [''] * 2)]
    if [bool(x[0]) for x in said] != [False, True, True, False, True, False, True] or said[0][1:] != (8, 8) or said[3][1:] != (0, 8):
        F.bad('the judge itself: %r' % said)
    else:
        F.ok('the judge itself: a VM that says nothing is no witness')


# starts inside a character: é,b then ,b behind a cut one; and what cannot be told apart there by libpcre2, which has no such call
GUARD = [b'\xc3\xa9,b', b'a,\xe2\x82\xacb', b'\xc3,b', b'b\xa9,b', b'']
STARTPOS, ILL_FORMED = -7, -9      # match_api.md section 4: PCREC_ERR_STARTPOS, PCREC_ERR_UTF


def guard(t):
    """every start of GUARD: one inside a character is refused by each entry, an ill-formed rest by each under -futf-check, and
    anywhere else the entries agree"""
    refused = {STARTPOS: 0, ILL_FORMED: 0}
    forms = set()
    for i, (p, opt) in enumerate((p, o) for p in ('(?m)^(.*),(.*)$', '(.+),(.+)', '(?:^|,)(.*)$') for o in ('', '-futf-check')):
        d = os.path.join(t.work, 'g%d' % i)
        os.makedirs(d, exist_ok=True)
        r = F.subprocess.run([t.pcrec, '-p', 'rx', '--features', 'all', '--engine=dfa', '-e', 'utf8', *([opt] if opt else []), '-o', d + '/rx.c',
                              '--pattern', p], capture_output=True, text=True, timeout=t.t_cc)
        if r.returncode:
            F.bad('guard: %s %s is refused: %s' % (p, opt, r.stderr.strip()[:300]))
            continue
        with open(d + '/rx.c', 'rb') as f:
            forms.add(bool(re.search(SHAPES['match-alone'], f.read())))
        r = F.subprocess.run(t.cc + t.cflags + ['-DART="%s/rx.c"' % d, '-o', d + '/drv', os.path.join(F.HERE, 'moving_guard.c')],
                             capture_output=True, text=True, timeout=t.t_cc)
        if r.returncode:
            F.bad('guard: %s %s does not build: %s' % (p, opt, r.stderr[:300]))
            continue
        out = F.subprocess.run([d + '/drv', *[s.hex() for s in GUARD]], capture_output=True, text=True, timeout=t.t_run).stdout
        asked = [(s, at) for s in GUARD for at in range(len(s) + 1)]
        lines = [x.split() for x in out.split('\n') if x and x != 'end']
        if [int(x[0]) for x in lines] != [at for _, at in asked]:
            F.bad('guard: %s %s: %d answers for %d starts' % (p, opt, len(lines), len(asked)))
            continue
        for (s, at), (_, *got) in zip(asked, lines):
            got = list(map(int, got))
            want = STARTPOS if s[at:at + 1] and s[at] & 0xC0 == 0x80 else ILL_FORMED if opt and not F.valid(s[at:], 'u') else None
            if want:
                refused[want] += 1
                bad = got != [want] * 4
            else:
                bad = got[0] != got[1] or got[2] != got[3] or min(got) < -1 or (got[2] >= 0 and got[0] != 1)
            if bad:
                F.bad('guard: %s %s on %r at %d: search %d, with no array %d, match %d, match_caps %d; expected %s' %
                      (p, opt, s, at, *got, want or 'agreement'))
                return
    if min(refused.values()) < 6 or len(forms) != 2:
        F.bad('guard: refusals %r, forms of match-here %r' % (refused, forms))
    else:
        F.ok('guard: each entry refuses %d starts inside a character and %d ill-formed texts' % tuple(refused.values()))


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
            subs = list(subs)
            more = [x for x in subs[400::10] if len(x) <= 48 and F.valid(x, o)] if pop == 'named' else []
            subs = list(dict.fromkeys(F.near(subs[:400], o, p) + more))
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

    unreached = []      # of `named`: a group that no match sets
    whole_too = []      # the tags whose whole-text artifact was asked too
    walked = []         # (tag, states whose records were checked)

    def one(job):
        """-> (kind, detail, matches, artifact, what the VM was: 1 a second witness, 2 the only one, -1 asked and silent)"""
        tag, pop, (name, o, p, subs) = job
        try:
            got = F.answers(t, tag, o, p, subs)
            if isinstance(got, str):
                return ('refused' if got.startswith('refused: pcrec: ') else 'wrong'), got, 0, b'', 0
            if pop == 'corpus' and HOLDS not in got[2]:
                return 'none', '', 0, b'', 0
            if HOLDS in got[2]:
                n = by_records(t, o, p, got[2])
                if isinstance(n, str):
                    return 'wrong', n, 0, got[2], 0
                walked.append((tag, n))
            if got[1]:
                whole_too.append(tag)
            if pop == 'named' and unset_groups(got[0]) != finish_pops.NEVER_SET.get(name, []):
                unreached.append('%s (group %s)' % (p.decode(), unset_groups(got[0])))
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
            why, judged, total = by_vm(subs, got[0], vm[0])
            if why:
                return 'wrong', why, 0, got[2], 0
            if judged * 2 < total:      # most of its answers are a budget spent
                return ('unjudged', '', 0, got[2], 0) if v is None else ('equal', '', n, got[2], -1)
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
            if pop == 'guard':
                judge_check()
                guard(t)
                continue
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
            text = [r[2] for r, x in zip(rows, res) if pop == 'named' and r[0] in finish_pops.TEXT and x[3] and
                    len(re.findall(finish_pops.TEXT[r[0]][0], walk(x[3]))) != finish_pops.TEXT[r[0]][1]]
            for p in text:
                F.bad('named: the emitted walk of %s: %s' % (p.decode(), finish_pops.TEXT[p.decode()][2]))
            if pop == 'named' and sum(r[0] in finish_pops.TEXT for r in rows) != len(finish_pops.TEXT):
                F.bad('named: a pattern of TEXT is not among them')
            if pop == 'named' and unreached:
                F.bad('named: no subject reaches %s' % ', '.join(sorted(unreached)))
            have = [x for x in res if x[3]]
            whole = sum(x.startswith('m%d_' % k) for x in whole_too)
            if whole * 100 < WHOLE * len(have):
                F.bad('%s: only %d of %d artifacts have the whole-text one beside them' % (spec, whole, len(have)))
            states = [n for tag, n in walked if tag.startswith('m%d_' % k)]
            if have and not states:
                F.bad('%s: the record check walked no state' % spec)
            print('  records: %d states of %d artifacts, each held to what the writer promises' % (sum(states), len(states)))
            alone = sum(x[4] == 2 for x in res)
            if alone * 100 > ALONE * len(rows):
                F.bad('%s: the forced VM alone judged %d of %d patterns' % (spec, alone, len(rows)))
            if matches < MATCHES.get(pop, 1):
                F.bad('%s: only %d matches' % (spec, matches))
            for w in sorted({r[1] for r in refused}):
                print('  refused %d: %s' % (sum(r[1] == w for r in refused), w[:200]))
            print('  artifacts with: ' + ' '.join('%s=%d' % s for s in shapes.items()))
            if not wrong:
                F.ok('%s: %d patterns, %d matches in five ways of asking, every group right (%d refused; the forced VM judged %d, %d of them alone, and spent its budget on %d; %d with the whole text)'
                     % (spec, equal, matches, len(refused), sum(x[4] > 0 for x in res), alone, sum(x[4] < 0 for x in res), whole))
            elif len(wrong) > 8:
                F.bad('%s: %d more patterns are wrong' % (spec, len(wrong) - 8))
            sys.stdout.flush()
    print('checks passed: %d\nchecks failed: %d' % (F.npass, F.nfail))
    return 1 if F.nfail else 0


if __name__ == '__main__':
    sys.exit(main())

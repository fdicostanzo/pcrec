#!/usr/bin/env python3
"""tests/mixed/mixed_check.py [--pin] -- [FEATURE-MIX] the shared set reaches each of its readers, whole and with `&` as an operator.

Run by run_mixed_tests.sh (`make test-mixed`). A reader is run as it runs elsewhere, and what it did with each row is read
from its own output. A row's kinds are then asked of pcrec again UNDER THE READER'S OWN OPTIONS, so a kind the reader
cannot reach counts 0 for it:
  list    mixed_set.py --list: the row's own options. For timings and counts.
  corpus  tests/harness/run.sh, the ordinary corpus run (no --engine= there: groups that move run on the VM).
  axis    the same harness under --engine=dfa, as tests/axes/run_axes.sh runs it; the one option that changes the set's kinds.
          Every other option of that sweep takes the same files (its population is run.sh's own, checked here).
  sweep   scripts/emit_sweep.py's corpus walk and its argv streams: the row's features, no -i, no utf8, no --engine=.
floors.tsv holds, per kind and reader, the least number of rows with `&` and without (`with/without`); `-` = the kind cannot be
there (floors.tsv says why). Red: a count of 0 or under its floor, a kind with no line, a reader that drops a row without
the refusal that explains it, a wrong answer, a stale .rxt file. `--pin` prints floors.tsv from today's counts, for a reader."""
import collections, concurrent.futures as cf, os, re, subprocess, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../scripts')]
import mixed_set as M, emit_sweep as ES
ROOT, READERS = M.ROOT, ('list', 'corpus', 'axis', 'sweep')
PCREC = os.path.abspath(os.environ.get('PCREC', os.path.join(ROOT, 'build/pcrec')))
JOBS = int(os.environ.get('JOBS') or len(os.sched_getaffinity(0)))
RUN = os.path.join(ROOT, 'tests/harness/run.sh')
FILES = [os.path.join(HERE, s + '.rxt') for s in M.ROWS]
SET = {name: (sec, pat, opts) for sec, name, pat, opts, _ in M.rows()}
ANDS = {n for n, (_, p, _) in SET.items() if M.is_and(p)}
passed = failed = 0

def verdict(ok, good, bad=None):
    global passed, failed
    if ok: passed += 1; print('PASS: ' + good)
    else: failed += 1; print('FAIL: ' + (bad or good), file=sys.stderr)

def lines_of():
    """{(file, line number): row name} for every line of a row's block in the committed files."""
    at = {}
    for f in FILES:
        name = None
        for i, l in enumerate(open(f, encoding='utf-8'), 1):
            if l.startswith('# mixed: '): name = l[9:].strip()
            if name: at[f, i] = name
    return at

def harness(tmp, flags):
    """({row: its answers}, {row: refusal}, the run's text) of tests/harness/run.sh over the set, under `flags`."""
    dump = os.path.join(tmp, 'dump' + flags)
    r = subprocess.run(['bash', RUN, *FILES], capture_output=True, text=True,
                       env={**os.environ, 'PCREC': PCREC, 'RXTFLAGS': flags, 'RXTDUMP': dump, 'PROCS': str(JOBS)})
    at, ans, ref = lines_of(), collections.defaultdict(list), {}
    for l in open(dump, encoding='utf-8', errors='replace'):
        f, line, _, _, rc, out = l.rstrip('\n').split('\t', 5)
        name = at[os.path.join(ROOT, f), int(line)]
        if rc == 'REFUSED': ref[name] = out
        else: ans[name].append((line, rc, out))
    return ans, ref, r.stdout + r.stderr

def corpus(tmp):
    pop = subprocess.run(['bash', RUN], capture_output=True, text=True, env={**os.environ, 'RXT_LIST_POPULATION': '1'}).stdout.split('\n')
    lost = [os.path.basename(f) for f in FILES if f not in pop]
    verdict(not lost, 'corpus: the ordinary run takes all %d files' % len(FILES), 'corpus: the ordinary run leaves out ' + ' '.join(lost))
    ans, ref, text = harness(tmp, '')
    n = re.search(r'cases passed: (\d+)\ncases failed: 0\n', text)
    verdict(n, 'corpus: every answer is libpcre2\'s (%s cases)' % (n and n.group(1)), 'corpus: wrong answers\n' + text[-3000:])
    refused = [k for k in SET if SET[k][0] == 'refused']                   # `perr` rows leave no dump line: a failure above would name them
    return ans, set(ans) | set(refused), ref

def axis(tmp, base):
    ans, ref, _ = harness(tmp, '--engine=dfa')
    moved = [n for n in ans if ans[n] != base[n]]
    verdict(ans and not moved, 'axis: --engine=dfa answers as the default does on %d rows' % len(ans), 'axis: other answers under --engine=dfa: ' + ' '.join(moved))
    for n, why in sorted(ref.items()): print('  axis drops %s: %s' % (n, why[:150]))
    alone = {n for n, (sec, p, o) in SET.items() if sec != 'refused' and 'refused' in M.kinds(PCREC, p, [x for x in o if x != 'dfa'] + ['dfa'])}
    odd = [n for n, why in ref.items() if '--engine=dfa' not in why] + sorted(alone ^ set(ref))
    verdict(ref and not odd, 'axis: %d rows dropped, the ones pcrec refuses under --engine=dfa' % len(ref),
            'axis: %d rows dropped, not the ones pcrec refuses under --engine=dfa (did the option arrive?): %s' % (len(ref), ' '.join(odd)))
    return set(ans) | {k for k in SET if SET[k][0] == 'refused'}, ref

def sweep():
    """What the sweep's own walk and argv streams compile, read off the artifacts' module stamp."""
    walk = ES.with_known_features([r for r in ES.enumerate_corpus(PCREC, ROOT, 60) if r[0].startswith('tests/mixed/')], (PCREC,), 60)
    names = collections.defaultdict(list)                                  # two rows may differ in their options alone
    for n, (_, p, _) in SET.items(): names[p.encode()].append(n)
    seen, plain = set(), []
    def one(item):
        """(row, why it is not seen as written or None, a line on the facts stream or None)"""
        pat = item[2]
        if bytes(pat) not in names: return repr(bytes(pat))[1:], 'in the .rxt files and not in the set', None
        name = names[bytes(pat)][0]
        ok, c, err = ES.compile_stream_c(PCREC, pat, 60)
        if not ok: return name, None if name in ANDS and "'&'" in err else 'refused: ' + err[:120], None    # refused for the operator
        want = name in ANDS
        read = lambda text: b'bool-ops' in re.search(rb'_FEATURE_MODULES\s+"([^"]*)"', text).group(1).split(b',')
        if read(c) != want: return name, 'compiled with `&` as a plain character', None
        if want and "'&'" not in ES.compile_stream_c(PCREC, pat, 60, engine='vm')[2]: return name, '--engine=vm took it: `&` as a plain character', None
        ok, c, err = ES.compile_stream_facts(PCREC, pat, 60)
        if ok: return name, None if read(c) == want else 'its facts read `&` as a plain character', None
        return name, None if 'too large' in err or SET[name][0] == 'refused' else 'its facts are refused: ' + err[:120], '  sweep: the facts stream, which asks for utf8 too, drops %s: %s' % (name, err[:110])
    with cf.ThreadPoolExecutor(JOBS) as ex:
        for name, why, note in ex.map(one, walk):
            if note: print(note)
            if why: plain.append('%s (%s)' % (name, why))
            else: seen.update(names[SET[name][1].encode()])
    verdict(not plain, 'sweep: every row it walks is compiled with the row\'s own features (%d rows, %d with `&`)' % (len(seen), len(seen & ANDS)),
            'sweep: ' + '; '.join(plain))
    return seen

def main(pin):
    p2cb, why = M.load_oracle()
    if not p2cb: print('SKIP: the .rxt files against libpcre2: ' + why)
    else:
        stale = [s for s, t in M.generate(p2cb).items() if open(os.path.join(HERE, s + '.rxt'), encoding='utf-8').read() != t]
        verdict(not stale, 'the .rxt files are what libpcre2 %s answers' % M.ORACLE, 'stale .rxt files (mixed_set.py --gen tests/mixed): ' + ' '.join(stale))
    l = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'mixed_set.py'), '--list'], capture_output=True, text=True, env={**os.environ, 'PCREC': PCREC})
    rows = [r.split('\t') for r in l.stdout.split('\n') if r]
    sees = {'list': {r[0] for r in rows}}
    with tempfile.TemporaryDirectory() as tmp:
        base, sees['corpus'], refused = corpus(tmp)
        verdict(not refused, 'corpus: no row is refused', 'corpus: refused: ' + ' '.join(refused))
        sees['axis'], dropped = axis(tmp, base)
    sees['sweep'] = sweep()
    for r in READERS:
        gone = set(SET) - sees[r] - (set(dropped) if r == 'axis' else set())
        verdict(not gone, '%s: %d of %d rows' % (r, len(sees[r]), len(SET)), '%s: rows that never reach it: %s' % (r, ' '.join(sorted(gone))))

    options = {'list': lambda o: o, 'corpus': lambda o: [x for x in o if x != 'dfa'], 'axis': lambda o: [x for x in o if x != 'dfa'] + ['dfa'],
               'sweep': lambda o: []}
    count = {r: collections.Counter() for r in READERS}                      # (kind, holds `&`) -> rows
    with cf.ThreadPoolExecutor(JOBS) as ex:
        for r in READERS:
            for n, ks in ex.map(lambda n: (n, M.kinds(PCREC, SET[n][1], options[r](SET[n][2]))), sorted(sees[r])):
                for k in ks: count[r][k, n in ANDS] += 1
    if any(set(r[3].split()) != M.kinds(PCREC, SET[r[0]][1], SET[r[0]][2]) for r in rows): verdict(False, '', '--list prints other kinds than it filters by')
    cells = lambda k: ['%d/%d' % (count[r][k, True], count[r][k, False]) for r in READERS]
    every = sorted({k for r in READERS for k, _ in count[r]})
    if pin:
        for k in every: print('\t'.join([k] + [re.sub(r'\b0\b', '-', c) for c in cells(k)]))
        return
    floors = {c[0]: c[1:] for c in (l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'floors.tsv')) if l.strip() and l[0] != '#')}
    print('%-20s %s   (rows with `&` / without; floor in brackets)' % ('kind', ' '.join('%-14s' % r for r in READERS)))
    low = ['%s: a kind with no line in floors.tsv' % k for k in every if k not in floors]
    for k, fl in floors.items():
        print('%-20s %s' % (k, ' '.join('%-14s' % ('%s [%s]' % x) for x in zip(cells(k), fl))))
        for r, f in zip(READERS, fl):
            for has, want in zip((True, False), f.split('/')):
                got = count[r][k, has]
                if want != '-' and (got < int(want) or got == 0):
                    low.append('%s: %d rows of kind %s %s `&`, floor %s' % (r, got, k, 'with' if has else 'without', want))
    verdict(floors and not low, 'every kind at or above its floor for every reader (%d kinds)' % len(floors), 'kinds under their floor:\n  ' + '\n  '.join(low))

main(sys.argv[1:] == ['--pin'])
if sys.argv[1:] != ['--pin']: print('checks passed: %d\nchecks failed: %d' % (passed, failed))
sys.exit(bool(failed))

#!/usr/bin/env python3
"""vmtwin: does the sabotage matrix's corpus arm still see each planted bug? For every row whose arms include `harness`
and whose target holds a block of MOVERS (or, with IDS, for the rows named): plant it in a copy of the source, build,
run the row's own target through run.sh as the arm did (RXTVM=0); where that sees nothing, with the VM re-run (RXTVM=1)
and as before the landing (-fno-vm-free-search). A row without a target, or with one over 20 files, runs the moved
blocks alone (cut out beside their files as *.moved.rxt) and says `narrowed`: a 0 there without the re-run is not yet a 0 on the row's whole target.
  python3 -I plants.py TREE MOVERS COPIES [IDS]   COPIES: comma-separated built copies of the source, one worker each
Prints: row, its arms, expectation, the plant's file, target, build, failures as the arm was / with the re-run / before the
landing, seconds of the first and second run."""
import glob, os, queue, re, subprocess, sys, tempfile, threading, time
T, MOV, COPIES = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
IDS = set(sys.argv[4].split(',')) if len(sys.argv) > 4 else None
moved = {l.split('\t')[0].rsplit(':', 1)[0] for l in open(MOV, encoding='latin-1') if not l.startswith('#') and l.split('\t')[1:3] == ['vm', 'dfa']}
lines = {}
for l in open(MOV, encoding='latin-1'):
    w = l.split('\t')
    if not l.startswith('#') and w[1:3] == ['vm', 'dfa']:
        f, n = w[0].rsplit(':', 1)
        lines.setdefault(f, []).append(int(n))


def prepare(tree):
    """The copy gets TREE's own source back, and each file of moved blocks a cut of those blocks beside it."""
    subprocess.run(['cp', '-r', T + '/tests/harness', T + '/tests/axes', tree + '/tests/'], check=True)
    subprocess.run(['cp', '-r', T + '/src', T + '/lib', T + '/cli', T + '/memfn', tree + '/'], check=True)
    for f, ns in () if os.environ.get('WHOLE') else lines.items():
        ls = open(f'{T}/{f}', 'rb').read().split(b'\n')
        opens = [i for i, x in enumerate(ls) if x.startswith((b'pattern ', b'pattern-esc '))]
        out = ls[:opens[0]]
        for i, o in enumerate(opens):
            if o + 1 in ns:
                out += ls[o:(opens + [len(ls)])[i + 1]]
        open(f'{tree}/{f[:-4]}.moved.rxt', 'wb').write(b'\n'.join(out) + b'\n')
    subprocess.run(['make', '-s', '-C', tree], check=True, capture_output=True)


VARS = 'SAB_ID SAB_FILE SAB_BEFORE SAB_AFTER SAB_COUNT SAB_FILE2 SAB_BEFORE2 SAB_AFTER2 SAB_COUNT2 SAB_SUITES SAB_HARNESS_TARGET SAB_HARNESS_RXTFLAGS SAB_EXPECT'.split()


def load(f):
    r = subprocess.run(['bash', '-c', 'SAB_COUNT=1; SAB_EXPECT=DETECTED; . "$1"; for v in %s; do printf "%%s\\0" "${!v-}"; done' % ' '.join(VARS), 'x', f], capture_output=True)
    return dict(zip(VARS, r.stdout.decode().split('\0')))


rows = queue.Queue()
for f in sorted(glob.glob(T + '/tests/mech/sabotages/S*.sh')):
    s = load(f)
    if 'harness' not in s['SAB_SUITES'].split() or s['SAB_FILE'].startswith('tests/'):
        continue
    t = s['SAB_HARNESS_TARGET']
    s['id'] = os.path.basename(f).split('_')[0]
    if (s['id'] in IDS) if IDS else any(not t or m == t or m.startswith(t.rstrip('/') + '/') for m in moved):
        rows.put(s)
print('#', rows.qsize(), 'rows', flush=True)


def plant(tree, s):
    undo = []
    for k in ('', '2'):
        f = s['SAB_FILE' + k]
        if not f:
            continue
        p = os.path.join(tree, f)
        old = open(p, encoding='utf-8').read()
        undo.append((p, old))
        if old.count(s['SAB_BEFORE' + k]) != int(s['SAB_COUNT' + k] or 1):
            return undo, 'NO-ANCHOR'
        open(p, 'w', encoding='utf-8').write(old.replace(s['SAB_BEFORE' + k], s['SAB_AFTER' + k]))
    return undo, ''


def targets(tree, s):
    t = s['SAB_HARNESS_TARGET']
    if os.environ.get('WHOLE'):          # no narrowing: the row's own target, or the corpus
        return ([os.path.join(tree, t)] if t else [tree + '/tests']), (t or '(all)')
    if t.endswith('.rxt') or t and len(glob.glob(f'{tree}/{t}/**/*.rxt', recursive=True)) <= 20:
        return [os.path.join(tree, t)], t
    return [os.path.join(tree, m[:-4] + '.moved.rxt') for m in sorted(moved) if not t or m.startswith(t.rstrip('/') + '/')], (t or '(all)') + ' narrowed'


def corpus(tree, s, vm, flags=''):
    t0 = time.time()
    tgt = targets(tree, s)[0]
    r = subprocess.run(['bash', tree + '/tests/harness/run.sh', *tgt], capture_output=True, text=True, errors='replace',
                       env=dict(os.environ, PROCS='1', HARNESS_BATCH='32', RXTVM=str(vm), RXTFLAGS=(s['SAB_HARNESS_RXTFLAGS'] + ' ' + flags).strip()))
    m = re.search(r'^cases failed: (\d+)', r.stdout, re.M)
    return (m[1] if m else 'ERR'), '%.0f' % (time.time() - t0)


def work(tree):
    prepare(tree)
    while True:
        try:
            s = rows.get_nowait()
        except queue.Empty:
            return
        undo, err = plant(tree, s)
        a = b = o = ('-', '0')
        if not err:
            r = subprocess.run(['make', '-s', '-C', tree], capture_output=True)
            err = 'built' if r.returncode == 0 else 'NO-BUILD'
            if err == 'NO-BUILD':
                print(s['id'], r.stderr.decode(errors='replace')[:400], file=sys.stderr, flush=True)
        if err == 'built':
            a = corpus(tree, s, 0)
            if a[0] == '0':
                b, o = corpus(tree, s, 1), corpus(tree, s, 0, '-fno-vm-free-search')
        for p, old in reversed(undo):       # two sites in one file: the first text last
            open(p, 'w', encoding='utf-8').write(old)
        if any(subprocess.run(['diff', '-rq', f'{T}/{d}', f'{tree}/{d}'], capture_output=True).returncode for d in ('src', 'lib', 'cli', 'memfn')):
            sys.exit(f'{tree}: not the clean source after {s["id"]}')
        print(s['id'], s['SAB_SUITES'], s['SAB_EXPECT'], s['SAB_FILE'], targets(tree, s)[1], err, a[0], b[0], o[0], a[1], b[1], sep='\t', flush=True)


ts = [threading.Thread(target=work, args=(c,)) for c in COPIES]
[t.start() for t in ts]
[t.join() for t in ts]

#!/usr/bin/env python3
"""vmtwin: does the sabotage matrix's corpus arm still see each planted bug? For every row whose arms include `harness`
and whose target holds a block of MOVERS (or, with IDS, for the rows named): plant it in a copy of the source, build,
run the row's own target through run.sh as `make test` did (RXTVM=0) and with the VM re-run (RXTVM=1).
  python3 -I plants.py TREE MOVERS COPIES [IDS]   COPIES: comma-separated built copies of the source, one worker each
Prints: row, its arms, the plant's file, build, failures without and with the re-run, seconds of each."""
import glob, os, queue, re, subprocess, sys, tempfile, threading, time
T, MOV, COPIES = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
IDS = set(sys.argv[4].split(',')) if len(sys.argv) > 4 else None
moved = {l.split('\t')[0].rsplit(':', 1)[0] for l in open(MOV, encoding='latin-1') if not l.startswith('#') and l.split('\t')[1:3] == ['vm', 'dfa']}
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


def corpus(tree, s, vm):
    t0 = time.time()
    tgt = [os.path.join(tree, s['SAB_HARNESS_TARGET'])] if s['SAB_HARNESS_TARGET'] else []
    r = subprocess.run(['bash', tree + '/tests/harness/run.sh', *tgt], capture_output=True, text=True, errors='replace',
                       env=dict(os.environ, PROCS='1', RXTVM=str(vm), RXTFLAGS=s['SAB_HARNESS_RXTFLAGS']))
    m = re.search(r'^cases failed: (\d+)', r.stdout, re.M)
    return (m[1] if m else 'ERR'), '%.0f' % (time.time() - t0)


def work(tree):
    while True:
        try:
            s = rows.get_nowait()
        except queue.Empty:
            return
        undo, err = plant(tree, s)
        a = b = ('-', '0')
        if not err:
            r = subprocess.run(['make', '-s', '-C', tree], capture_output=True)
            err = 'built' if r.returncode == 0 else 'NO-BUILD'
        if err == 'built':
            a = corpus(tree, s, 0)
            b = corpus(tree, s, 1)
        for p, old in undo:
            open(p, 'w', encoding='utf-8').write(old)
        print(s['id'], s['SAB_SUITES'], s['SAB_EXPECT'], s['SAB_FILE'], s['SAB_HARNESS_TARGET'] or '(all)', err, a[0], b[0], a[1], b[1], sep='\t', flush=True)


ts = [threading.Thread(target=work, args=(c,)) for c in COPIES]
[t.start() for t in ts]
[t.join() for t in ts]

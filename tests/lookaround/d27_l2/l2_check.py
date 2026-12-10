#!/usr/bin/env python3
"""D27 L2 promise checker. Usage: l2_check.py [--pcrec PATH] [--tsv PATH] [--update] [--no-match]
Re-runs every row of l2_promise.tsv against a pcrec build. Exit 0 only if every
non-SPEC-SILENT row passes. --update rewrites the observed and verdict columns.
Columns: id kind pattern flags subjects claim expect observed verdict
 kind: facts | match.  flags: space-separated CLI args.  subjects: ' || '-separated.
 expect (facts): ';'-joined key=value; keys run K byte pin handoff why kinds,
   pin_end_le=N (run_pin ends within N consumed positions), byte_in=HEX (req_byte in set),
   value forms: exact | ~regex (re.search) | !value (not equal);  expect=SILENT: observe only.
 expect (match): ORACLE (answers must equal python re's)."""
import sys, os, re, subprocess, argparse, tempfile, shutil
here = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('--pcrec', default=os.path.join(here, '..', '..', '..', 'build', 'pcrec'))
ap.add_argument('--tsv', default=os.path.join(here, 'l2_promise.tsv'))
ap.add_argument('--update', action='store_true')
ap.add_argument('--no-match', action='store_true')
a = ap.parse_args()
PCREC = os.path.abspath(a.pcrec)
# One private directory per run under the temp root (wired into make test-lookaround by lane l2fix, so two
# trees' suites may run it at once), removed at exit.
root = os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-' + os.environ.get('USER', 'u'))
os.makedirs(root, exist_ok=True)
tmp = tempfile.mkdtemp(prefix='l2_check.', dir=root)
import atexit
atexit.register(shutil.rmtree, tmp, True)
CC = os.environ.get('CC', 'gcc')
FIELD = {'run': 'req_whole_run', 'K': 'req_landmark_maxoff', 'byte': 'req_byte', 'pin': 'run_pin', 'kinds': 'kinds'}

def sh(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, timeout=120, **kw)

def facts(pattern, flags):
    r = sh([PCREC, '--emit-facts', '--features', 'all', '-p', 'rx'] + flags.split() + ['--pattern', pattern])
    if r.returncode != 0:
        return None, r.stderr.strip()
    f = {}
    for line in r.stdout.splitlines():
        if line.startswith('#') or not line.strip():
            continue
        c = line.split('\t')
        if len(c) >= 9 and c[2] == 'pattern':
            f[c[1]] = c[6]
            f[c[1] + '.why'] = c[7]
        elif len(c) == 3 and c[1] == 'RX_REQ_HANDOFF':
            f['handoff'] = c[2].strip('"')
        elif len(c) == 3 and c[1] == 'RX_REQ_RUN':
            f['stamp_run'] = c[2].strip('"')
    return f, ''

def obs_of(f):
    run = f.get('req_whole_run', '')
    return 'run=%s;K=%s;byte=%s;pin=%s;handoff=%s;why=%s' % (
        run or 'none', f.get('req_landmark_maxoff', ''), f.get('req_byte', ''), f.get('run_pin', ''),
        f.get('handoff', ''), f.get('req_whole_run.why', ''))

def cmp1(key, want, f):
    if key == 'handoff': got = f.get('handoff', '')
    elif key == 'why': got = f.get('req_whole_run.why', '')
    elif key == 'run': got = f.get('req_whole_run', '') or 'none'
    elif key in FIELD: got = f.get(FIELD[key], '')
    else: return None
    if want.startswith('~'): return re.search(want[1:], got) is not None
    if want.startswith('!'): return got != want[1:]
    return got == want

def check_facts(row):
    f, err = facts(row['pattern'], row['flags'])
    if f is None:
        return 'ERROR: ' + err, 'FAIL' if row['expect'] != 'SILENT' else 'SPEC-SILENT'
    o = obs_of(f)
    if row['expect'] == 'SILENT':
        return o, 'SPEC-SILENT'
    ok = True
    for term in row['expect'].split(';'):
        k, _, v = term.partition('=')
        if k == 'pin_end_le':
            p = f.get('run_pin', '')
            m = re.match(r'^(?:\d+:(\d+)\+(\d+)|(\d+))$', p)
            if p in ('', 'none'): continue
            if not m: ok = False; continue
            end = int(m.group(1)) + int(m.group(2)) if m.group(1) is not None else int(m.group(3)) + 1
            ok &= end <= int(v)
        elif k == 'byte_in':
            b = f.get('req_byte', 'none')
            ok &= (b == 'none') or (b.isdigit() and int(b) in bytes.fromhex(v))
        else:
            r = cmp1(k, v, f)
            ok &= bool(r)
    return o, 'PASS' if ok else 'FAIL'

def check_match(row):
    import re as pre
    utf8 = '-e utf8' in row['flags'] or '-e=utf8' in row['flags'] or '--encoding=utf8' in row['flags']
    pat = row['pattern']
    key = abs(hash((pat, row['flags'])))
    c = os.path.join(tmp, 'm%d.c' % key); exe = os.path.join(tmp, 'm%d' % key)
    r = sh([PCREC, '--features', 'all', '-p', 'rx', '--emit-main', '-o', c] + row['flags'].split() + ['--pattern', pat])
    if r.returncode != 0: return 'COMPILE-ERROR ' + r.stderr.strip(), 'FAIL'
    g = sh([CC, '-O1', '-o', exe, c])
    if g.returncode != 0: return 'GCC-ERROR', 'FAIL'
    reflags = pre.I if ' -i' in (' ' + row['flags']) else 0
    if utf8 and not reflags and '--ucp' not in row['flags']: reflags = pre.A  # PCRE2 default: \w \d \b are ASCII without UCP
    outs, bad = [], False
    for s in row['subjects'].split(' || '):
        s = s.replace('\\n', '\n')
        got = sh([exe, s]).stdout.strip()
        if utf8:
            m = pre.compile(pat, reflags).search(s)
            want = 'match %d %d' % (len(s[:m.start()].encode()), len(s[:m.end()].encode())) if m else 'nomatch'
        else:
            m = pre.compile(pat.encode('latin-1', 'ignore') if False else pat.encode(), reflags).search(s.encode())
            want = 'match %d %d' % (m.start(), m.end()) if m else 'nomatch'
        outs.append('%s=>%s' % (s, got))
        if got != want:
            bad = True; outs[-1] += ' (oracle %s)' % want
    for p_ in (exe, c):
        try: os.remove(p_)
        except OSError: pass
    return ' | '.join(outs), 'FAIL' if bad else 'PASS'

lines = open(a.tsv, encoding='utf-8').read().split('\n')
hdr = None; out = []; counts = {}; fails = []
for ln in lines:
    if not ln or ln.startswith('#'):
        out.append(ln); continue
    c = ln.split('\t')
    if c[0] == 'id':
        hdr = c; out.append(ln); continue
    row = dict(zip(hdr, c))
    if row['kind'] == 'match' and a.no_match:
        out.append(ln); continue
    o, v = check_match(row) if row['kind'] == 'match' else check_facts(row)
    counts[v] = counts.get(v, 0) + 1
    if v == 'FAIL': fails.append((row['id'], row['pattern'], row['flags'], row['expect'], o))
    row['observed'], row['verdict'] = o.replace('\t', ' ').replace('\n', '\\n'), v
    out.append('\t'.join(row[h] for h in hdr))
if a.update:
    open(a.tsv, 'w', encoding='utf-8').write('\n'.join(out))
for f in fails:
    print('FAIL', *f, sep='\t')
print('l2_check: ' + ' '.join('%s=%d' % kv for kv in sorted(counts.items())) + ' total=%d' % sum(counts.values()))
sys.exit(1 if fails else 0)

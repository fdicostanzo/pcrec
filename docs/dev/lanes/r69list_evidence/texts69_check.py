"""python3 -I texts69_check.py REPO TEXTS69DIR SCRATCHDIR: texts69.py's stretches against R-67's, u2time's and loopwhy's natural texts
(walk_bound.md rev 3 s7 D7). The other three lists' texts are rebuilt from their own recipes (R-67: texts3.py at its PIN;
loopwhy: fresh.py `texts` at ref 522004c2e734; u2time: u2time_bundle.py natural() at BASE 986adde73, its banned-word filter
included), each block of 4096 bytes at every 4096-byte multiple of THEIR text is looked up at EVERY byte offset of OURS
(stronger than block-against-block: a shifted overlap is found too). Prints one line a text pair and `BLOCKS PASS|FAIL`.
Exit 0 only when no block of any text of ours equals a block of any of theirs."""
import hashlib, os, re, subprocess, sys

repo, ours, scr = sys.argv[1], sys.argv[2], sys.argv[3]
N, B = 262144, 4096
NAMES = ('prose', 'source', 'log', 'records', 'short')


def git(ref, path):
    return subprocess.run(['git', '-C', repo, 'show', ref + ':' + path], capture_output=True, check=True).stdout


def ls(ref, d, suffix):
    out = subprocess.run(['git', '-C', repo, 'ls-tree', '-r', '--name-only', ref, '--', d], capture_output=True, check=True).stdout.decode().split()
    return sorted(p for p in out if p.endswith(suffix))


def r67():
    os.makedirs(scr + '/r67', exist_ok=True)
    subprocess.run([sys.executable, '-I', os.path.dirname(os.path.abspath(__file__)) + '/../r67list_evidence/texts3.py', repo, scr + '/r67'],
                   capture_output=True, check=True)
    return {n: open(scr + '/r67/' + n, 'rb').read() for n in NAMES}


def loopwhy():
    R = '522004c2e734'
    cat = lambda *paths: b''.join(git(R, p) for p in paths)
    log = [p for p in ls(R, 'third_party', 'apache_logs.txt') if 'elastic-examples-apache-logs-' in p]
    src = {'prose': cat('docs/spec/limits.md', 'docs/spec/rxt_format.md', 'docs/spec/measures.md', 'APPROACH.md', 'docs/testing.md'),
           'source': cat(*[p for p in ls(R, 'src/ir', '.c') if p.count('/') == 2], *[p for p in ls(R, 'src/parse', '.c') if p.count('/') == 2]),
           'log': cat(*log)[600000:], 'records': git(R, 'third_party/ucd-16.0.0/UnicodeData.txt')[1100000:]}
    T = {n: b[:N] for n, b in src.items()}
    T['short'] = b''.join(src[n][k * 7000 + 300:k * 7000 + 360] for k in range(36) for n in ('prose', 'log', 'records', 'source'))[:8192]
    return T


def u2time():
    R = '986adde73'
    BAN = re.compile(rb'frank|dicostanzo|claude|pcrec@|/home/|/Users/|[\w.]+@[\w.]+\.\w+|192\.168|100\.69|duxevents', re.I)
    w = lambda b: b''.join(l for l in b.splitlines(True) if not BAN.search(l))
    p = w(b''.join(git(R, 'docs/spec/' + f) for f in ('match_api.md', 'tuning.md')))
    s = w(b''.join(git(R, 'memfn/src/' + f) for f in ('compose.c', 'finder.c', 'generic.c', 'formhash.c', 'window_ren.c', 'ofsskip.c', 'kit.h')))
    l = w(git(R, 'third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt')[300000:])
    r = w(git(R, 'third_party/ucd-16.0.0/UnicodeData.txt'))
    T = {'prose': p[:N], 'source': s[:N], 'log': l[:N], 'records': r[:N]}
    T['short'] = b''.join(b[k * 9000 + 500:k * 9000 + 560] for k in range(40) for b in (p, l, r))[:8192]
    return T


def blocks(b):
    return {hashlib.sha256(b[i:i + B]).digest(): i for i in range(0, len(b) - B + 1, B)}


mine = {n: open(ours + '/' + n, 'rb').read() for n in NAMES}
bad = 0
for lab, fn in (('R-67', r67), ('u2time', u2time), ('loopwhy', loopwhy)):
    try:
        theirs = fn()
    except Exception as e:                 # a recipe that cannot be rebuilt is a failure, never a skip
        print('%-8s CANNOT REBUILD: %r' % (lab, e))
        bad += 1
        continue
    tb = {}
    for n, b in theirs.items():
        for h, i in blocks(b).items():
            tb.setdefault(h, (n, i))
    for n, b in mine.items():
        hit = [i for i in range(0, len(b) - B + 1) if hashlib.sha256(b[i:i + B]).digest() in tb] if len(b) >= B else []
        print('%-8s their blocks %5d | ours %-8s %d windows of 4096 bytes equal one of theirs' % (lab, len(tb), n, len(hit)))
        bad += len(hit)
print('BLOCKS', 'PASS' if not bad else 'FAIL %d' % bad)
sys.exit(1 if bad else 0)

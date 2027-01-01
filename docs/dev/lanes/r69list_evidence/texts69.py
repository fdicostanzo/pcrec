"""python3 -I texts69.py REPO OUTDIR: the natural texts of docs/dev/lanes/r69time_rule.md (texts3.py with `at` moved to the NEXT stretch, D7), from ONE pinned commit, new stretches
(not u2time's, not loopwhy's). Writes prose log source records short into OUTDIR; prints `name bytes sha256`."""
import hashlib, subprocess, sys

PIN, N = 'dec1063a3', 262144
repo, out = sys.argv[1], sys.argv[2]


def git(*a):
    return subprocess.run(['git', '-C', repo, *a], capture_output=True, check=True).stdout


def cat(*paths):
    return b''.join(git('show', PIN + ':' + p) for p in paths)


def under(d, suffix):
    return sorted(p for p in git('ls-tree', '-r', '--name-only', PIN, '--', d).decode().split() if p.endswith(suffix))


src = dict(prose=(cat(*under('docs/guide', '.md'), *under('docs/design/memfn', '.md')), 262144),
           source=(cat(*under('src/gen', '.c')), 262144),
           log=(cat('third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt'), 862144),   # R-4 (a): bytes 862144 to the end, 137856 bytes, the one stretch of the 1 MB file no other list used
           records=(cat('third_party/ucd-16.0.0/UnicodeData.txt'), 1862144))
T = {}
for name, (b, at) in src.items():
    T[name] = b[at:at + N]
    assert len(T[name]) == (137856 if name == 'log' else N), (name, len(T[name]))
T['short'] = b''.join(T[n][k * 7000 + 300:k * 7000 + 360] for k in range(36) for n in ('prose', 'log', 'records', 'source'))[:8192]
for name, b in T.items():
    open(out + '/' + name, 'wb').write(b)
    print(name, len(b), hashlib.sha256(b).hexdigest())

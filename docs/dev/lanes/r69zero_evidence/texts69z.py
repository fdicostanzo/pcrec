"""python3 -I texts69z.py [--pieces K] REPO OUTDIR | --check [--pieces K] REPO OUTDIR: the texts of R-69's SECOND population (the w = d = 0 class; main's R-11 item 3;
lane r69zero). Prints `name bytes sha256` a file; the printed lines are texts69z.sha256.
NATURAL texts (prose source log records): texts69.py's, byte for byte (the same PIN, stretches and lengths: 262,144 bytes, the log
  137,856; R-4 (a)); `--check` shows their hashes equal texts69.sha256's lines.
SHORT (the one change, R-11 item 3: "THOUSANDS of different pieces in one shuffled order, never a few repeated ones"): K pieces
  (K = 65,536 by main's R-14 after the pieces proof; 1,652,830 bytes, over a 1 MB L2, read in order, the same file for every arm), K/4 cut in turn from each natural text's SOURCE FILE, starting at the
  natural text's first byte and going on through the file, wrapping once to its start (R-13: "more of the same public texts, with
  no repeat"; the first 262,144 bytes so cut are the natural text itself), each 8 to 40 bytes long (random.Random(6911)); a piece whose bytes
  equal an earlier piece's is skipped (the cut moves on), so every piece is different; then ALL pieces are put in one order by
  random.Random(6911) (the same generator, continued). The file is the pieces in that order, each preceded by ONE length byte
  (8..40): r69z_drv.c's `short` mode calls the matcher once on each piece (subject = the piece; the length byte is never part of
  a subject), in file order, and its unit is a call. texts69.py's `short` (7,680 bytes, 256 calls of the same subjects again and
  again) is NOT used by this population.
  OUTDIR/short.order records the order: one line a piece, `k name offset length` (k = its place in the file; offset from the
  natural text's first byte in the wrapped source file), hashed like a text.
--check: rebuilds into OUTDIR and checks: pieces unique, K of them, each 8..40 bytes, the file's total length = K + the sum
  of the lengths, the order file re-derives the file from the source files, the natural hashes equal texts69.sha256's.
  Last line `TEXTS69Z CHECK PASS|FAIL`.
--pieces K (main's R-12 R2 and R-13, the pieces proof): K pieces in all (K/4 from each source; a multiple of 4, at most 65536), cut
  and ordered by the same generator (the proof's other sizes; the default is 65,536). A K of 4096 gives the file of before R-13."""
import hashlib, os, random, subprocess, sys

PIN, N = 'dec1063a3', 262144
SEED, PER, LO, HI = 6911, 16384, 8, 40   # PER: K/4, K = 65,536 (main's R-14, the pieces proof)
NAT = ('prose', 'source', 'log', 'records')
argv = sys.argv[1:]
check = argv[0] == '--check'
argv = argv[check:]
if argv[0] == '--pieces':
    PER = int(argv[1]) // 4
    assert PER * 4 == int(argv[1]) and 0 < PER <= 16384, argv[1]
    argv = argv[2:]
repo, out = argv[0], argv[1]


def git(*a):
    return subprocess.run(['git', '-C', repo, *a], capture_output=True, check=True).stdout


def cat(*paths):
    return b''.join(git('show', PIN + ':' + p) for p in paths)


def under(d, suffix):
    return sorted(p for p in git('ls-tree', '-r', '--name-only', PIN, '--', d).decode().split() if p.endswith(suffix))


# ---- texts69.py's natural part, unchanged
src = dict(prose=(cat(*under('docs/guide', '.md'), *under('docs/design/memfn', '.md')), 262144),
           source=(cat(*under('src/gen', '.c')), 262144),
           log=(cat('third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt'), 862144),
           records=(cat('third_party/ucd-16.0.0/UnicodeData.txt'), 1862144))
T, W = {}, {}
for name, (b, at) in src.items():
    W[name] = b[at:] + b[:at]   # R-13: the source file from the natural text's first byte, wrapped once (short's pieces only)
    T[name] = b[at:at + N]
    assert len(T[name]) == (137856 if name == 'log' else N), (name, len(T[name]))

# ---- the one change: short as thousands of different pieces in one shuffled order
r = random.Random(SEED)
pieces, seen = [], set()
for name in NAT:
    at = k = 0
    while k < PER:
        ln = r.randint(LO, HI)
        p = W[name][at:at + ln]
        assert len(p) == ln, (name, at)
        at += ln
        if p in seen:
            continue
        seen.add(p)
        pieces.append((name, at - ln, ln))
        k += 1
r.shuffle(pieces)
T['short'] = b''.join(bytes([ln]) + W[nm][o:o + ln] for nm, o, ln in pieces)
T['short.order'] = ''.join('%d %s %d %d\n' % (k, nm, o, ln) for k, (nm, o, ln) in enumerate(pieces)).encode()

os.makedirs(out, exist_ok=True)
lines = []
for name, b in T.items():
    open(out + '/' + name, 'wb').write(b)
    lines.append('%s %d %s' % (name, len(b), hashlib.sha256(b).hexdigest()))
if not check:
    print('\n'.join(lines))
    sys.exit(0)

# ---- --check
bad = 0
s = open(out + '/short', 'rb').read()
got, i = [], 0
while i < len(s):
    ln = s[i]
    got.append(s[i + 1:i + 1 + ln])
    i += 1 + ln
ok = i == len(s)
print('short: %d bytes, %d pieces read back, framing %s' % (len(s), len(got), 'exact' if ok else 'BROKEN'))
bad += not ok
print('pieces unique: %d of %d (want %d)' % (len(set(got)), len(got), 4 * PER))
bad += len(set(got)) != len(got) or len(got) != 4 * PER
ls = [len(p) for p in got]
print('lengths %d..%d, sum %d; total = pieces + sum of lengths: %s' % (min(ls), max(ls), sum(ls), len(s) == len(got) + sum(ls)))
bad += min(ls) < LO or max(ls) > HI or len(s) != len(got) + sum(ls)
order = [l.split() for l in open(out + '/short.order').read().splitlines()]
re_ = [W[nm][int(o):int(o) + int(ln)] for _, nm, o, ln in order]
print('order file: %d lines, re-derives the file from the source files: %s; places 0..%d in order: %s' % (
    len(order), re_ == got, len(order) - 1, [int(x[0]) for x in order] == list(range(len(order)))))
bad += re_ != got or [int(x[0]) for x in order] != list(range(len(order)))
per = {nm: sum(x[1] == nm for x in order) for nm in NAT}
print('pieces a source:', ' '.join('%s %d' % kv for kv in per.items()))
bad += any(v != PER for v in per.values())
runs = sum(order[k][1] == order[k - 1][1] and int(order[k][2]) == int(order[k - 1][2]) + int(order[k - 1][3]) for k in range(1, len(order)))
print('neighbours in the file that are neighbours in their source: %d (shuffled order)' % runs)
t69 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'r69list_evidence', 'texts69.sha256')
want = [l for l in open(t69).read().splitlines() if l and not l.startswith('short ')]
have = [l for l in lines if l.split()[0] in NAT]
print('natural texts equal texts69.sha256: %s (%d of 4)' % (sorted(want) == sorted(have), len(set(want) & set(have))))
bad += sorted(want) != sorted(have)
print('TEXTS69Z CHECK', 'PASS' if not bad else 'FAIL %d' % bad)
sys.exit(1 if bad else 0)

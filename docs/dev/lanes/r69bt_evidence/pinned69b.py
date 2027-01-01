"""pinned69b.py LOOPPLACE.tsv: main's R-3 (d) (lane r69bt): which arm an earlier timing's placements PINNED. A LISTING; no time is read.
Input: r69zwhy's loopplace.py output over one job's objects (`python3 -I loopplace.py objdump SODIR/*.so`), whose file names are
ID.ARM.Z.so (R-67's and R-69's mkso; Z = 0 16 32 48). A row and arm is PINNED when its first byte loop's head sits at ONE offset of
its 64-byte line in all four placements (the padding never reached it), MOVED when it takes four offsets, and PARTLY otherwise;
UNREAD when no placement shows a byte loop. Prints one line per arm: rows pinned / moved / partly / unread, and the pinned rows."""
import collections, re, sys

H = collections.defaultdict(dict)
for l in open(sys.argv[1]):
    f = l.rstrip('\n').split('\t')
    m = re.match(r'(.+)\.([A-Za-z0-9]+)\.(\d+)\.so$', f[0])
    if not m:
        continue
    i, a, z = m[1], m[2], int(m[3])
    H[i, a].setdefault(z, int(f[3]))   # the first byte loop of that object
rows = sorted({i for i, _ in H})
arms = sorted({a for _, a in H})
for a in arms:
    k = collections.defaultdict(list)
    for i in rows:
        h = H.get((i, a), {})
        n = len(set(h.values()))
        k['unread' if not h else 'pinned' if n == 1 and len(h) == 4 else 'moved' if n == 4 else 'partly'].append(i)
    print('%-3s rows %d: pinned %d, moved %d, partly %d, unread %d | pinned: %s' % (
        a, len(rows), len(k['pinned']), len(k['moved']), len(k['partly']), len(k['unread']), ' '.join(k['pinned'][:40]) or '-'))

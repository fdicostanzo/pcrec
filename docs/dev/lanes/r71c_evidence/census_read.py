"""r71c census_read: the two numbers R-0 asks for, from census_cmd.sh's census.tsv (walkstop.py rows).

  python3 -I census_read.py census.tsv GCCLEG CLANGLEG        (Linux: gcc clang; the Mac self-test: gcc16 clangx86)

(a) GCCLEG: per form, the rows whose walk STOPS by a taken jump (walkstop `stop` = taken, read at the steady loop's probes
    of <p>__search), listed with their shape; the jumps a byte; the jumps a walk of k = 0, 1, 3 bytes (walk_r, from the
    resume entry), each form against B.
(b) CLANGLEG: the call path to the walk's first probe (instructions, taken jumps, stack stores = spills, stack loads =
    reloads) and the resume path, exp forms against N against B: the medians, and per row the sign of (form - B).
"""
import collections, csv, statistics, sys

FORMS = ['B', 'N', 'exp1', 'exp2', 'exp3']


def load(path):
    rows = collections.defaultdict(dict)
    for r in csv.DictReader(open(path), delimiter='\t'):
        rows[r['cc']].setdefault(r['id'], {})[r['arm']] = r
    return rows


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def walk(r, k):
    w = (r.get('walk_r') or '').split(',')
    return num(w[k]) if len(w) > k else None


def dist(vals):
    c = collections.Counter(vals)
    return ' '.join('%s:%d' % (('%+g' % k) if isinstance(k, float) else k, v) for k, v in sorted(c.items(), key=lambda kv: str(kv[0])))


def part_a(R, leg):
    ids = sorted(R)
    print('== (a) %s: %d rows' % (leg, len(ids)))
    for f in FORMS:
        have = [i for i in ids if f in R[i] and R[i][f].get('stop') in ('fall', 'taken')]
        tk = [i for i in have if R[i][f]['stop'] == 'taken']
        print('%-5s read %d, stop TAKEN %d, falls %d; jumps a byte %s' % (
            f, len(have), len(tk), len(have) - len(tk), dist([R[i][f]['perbyte'] for i in have])))
        unread = [i for i in ids if i not in have]
        if unread:
            print('      NOT READ %d: %s' % (len(unread), ' '.join(unread[:20])))
        if f.startswith('exp') and tk:
            sh = collections.Counter(R[i][f]['stop_shape'].split()[0] if R[i][f]['stop_shape'] != '-' else '-' for i in tk)
            print('      taken shapes (first jump): %s' % dict(sh))
            for i in tk:
                r = R[i][f]
                print('      %s %s stop_j=%s walk=%s  B walk=%s' % (i, r['stop_shape'], r['stop_j'], r['walk_r'],
                                                                   R[i].get('B', {}).get('walk_r')))
    for f in FORMS[1:]:
        for k in (0, 1, 3):
            d = [walk(R[i][f], k) - walk(R[i]['B'], k) for i in ids if f in R[i] and 'B' in R[i]
                 and walk(R[i][f], k) is not None and walk(R[i]['B'], k) is not None]
            print('%-5s - B, jumps a %d-byte walk: %s' % (f, k, dist(d)))


def part_b(R, leg):
    ids = sorted(R)
    print('== (b) %s: %d rows; the call path to the first probe (c_*) and the resume path (r_*)' % (leg, len(ids)))
    cols = ['c_ins', 'c_jmp', 'c_st', 'c_ld', 'c_push', 'r_ins', 'r_jmp', 'r_ld']
    for f in FORMS:
        v = {c: [num(R[i][f][c]) for i in ids if f in R[i] and num(R[i][f].get(c)) is not None] for c in cols}
        print('%-5s n=%d  ' % (f, len(v['c_ins'])) + '  '.join('%s med %g (sum %g)' % (c, statistics.median(v[c]), sum(v[c]))
                                                         for c in cols if v[c]))
    for f in FORMS[1:]:
        for c in cols:
            d = [num(R[i][f][c]) - num(R[i]['B'][c]) for i in ids if f in R[i] and 'B' in R[i]
                 and num(R[i][f].get(c)) is not None and num(R[i]['B'].get(c)) is not None]
            if d:
                print('%-5s - B %-6s: more %3d, same %3d, fewer %3d; median %+g; %s' % (
                    f, c, sum(x > 0 for x in d), sum(x == 0 for x in d), sum(x < 0 for x in d), statistics.median(d),
                    dist(d) if len(set(d)) <= 12 else '(spread)'))
    for f in ('exp1', 'exp2', 'exp3'):
        d = [num(R[i][f]['c_ins']) - num(R[i]['N']['c_ins']) for i in ids if f in R[i] and 'N' in R[i]
             and num(R[i][f].get('c_ins')) is not None and num(R[i]['N'].get('c_ins')) is not None]
        if d:
            print('%-5s - N c_ins: more %d, same %d, fewer %d, median %+g' % (f, sum(x > 0 for x in d), sum(x == 0 for x in d),
                                                                         sum(x < 0 for x in d), statistics.median(d)))
    for f in FORMS:
        have = [i for i in ids if f in R[i] and R[i][f].get('stop') in ('fall', 'taken')]
        print('%-5s walk(0..4) shapes: %s' % (f, dict(collections.Counter(R[i][f]['walk_r'] for i in have).most_common(4))))


if __name__ == '__main__':
    R = load(sys.argv[1])
    part_a(R[sys.argv[2]], sys.argv[2])
    part_b(R[sys.argv[3]], sys.argv[3])

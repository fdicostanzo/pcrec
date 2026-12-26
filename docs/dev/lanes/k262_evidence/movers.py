#!/usr/bin/env python3
"""movers.py BASE NEW OUT.tsv [--old MID] -- which corpus patterns does the needed-byte test move?

Compiles every distinct corpus pattern with BASE and NEW, byte and utf8, default flags and -fprefilter-collapse, and
writes one row per pattern whose C differs: the _REQ_WHY token on both sides and where NEW's test stands (behind or
in front of the scan). Two gates, exit 1 when one is broken: a pattern NEW refuses and BASE compiles (`refused`), and a
test that stood in FRONT on BASE and does not on NEW, or the reverse for an emitted one (`place`)."""
import collections, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
sys.path.insert(0, ROOT + '/scripts')
import emit_sweep as es

STREAMS = [('byte/default', ()), ('byte/collapse', ('-fprefilter-collapse',)),
           ('utf8/default', ('-e', 'utf8')), ('utf8/collapse', ('-e', 'utf8', '-fprefilter-collapse'))]


def why(c):
    m = re.search(rb'#define RX_REQ_WHY "([^"]+)"', c)
    return m.group(1).decode() if m else '-'


def place(c):
    """front / behind / none: the order of the test and the scan's call in the VM entry, ahead of its loop."""
    if why(c) != 'emitted':
        return 'none'
    end = c.find(b'_match_anchored(&ctx, run')
    if end < 0:
        return 'front'
    b = c[c.rfind(b'\n{\n', 0, end):end]     # the search body (rx_search_run, or rx__find under utf8)
    scan = b.find(b'rx_prefilter(subject,')
    test = [x.start() for x in re.finditer(rb'rx_reqrun\(subject,|memchr\(subject \+ (?:search_from|attempt_position)', b)]
    if not test:
        return 'NO-TEST'
    return 'behind' if 0 <= scan < test[0] else 'front'


def main():
    base, new, out = sys.argv[1:4]
    pats = es.distinct_patterns(es.enumerate_corpus(new, ROOT, 60))
    tot, bad = collections.Counter(), 0
    with open(out, 'w') as f:
        for tag, fl in STREAMS:
            for p in pats:
                a, ca, _ = es.compile_stream_c(base, p, 60, extra=fl)
                b, cb, eb = es.compile_stream_c(new, p, 60, extra=fl)
                tot[tag, 'compiled' if b else 'refused-both' if not a else 'REFUSED-NEW'] += 1
                if a and not b:
                    bad += 1
                    f.write('%s\tREFUSED\t%r\t%s\n' % (tag, p, eb))
                if not a or not b or ca == cb:
                    continue
                pa, pb = place(ca), place(cb)
                wrong = 'NO-TEST' in (pa, pb) or (pa != 'none' and pa != pb)
                bad += wrong
                tot[tag, 'moved'] += 1
                tot[tag, '%s -> %s' % (why(ca), pb)] += 1
                f.write('%s\t%s\t%s\t%s\t%s%r\n' % (tag, why(ca), pa, pb, 'PLACE\t' if wrong else '', p))
    print(len(pats), 'patterns')
    for k, n in sorted(tot.items()):
        print(*k, n, sep='\t')
    print('movers: DONE rc=%d' % bool(bad))
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())

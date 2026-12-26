#!/usr/bin/env python3
"""movers.py BASE NEW OUT.tsv [LIMIT] -- which corpus patterns' C does the question at the give-up move, and only by it?

Compiles every distinct corpus pattern with BASE and NEW, byte and utf8. Three gates, each must be 0:
  REFUSED  NEW refuses a pattern BASE compiles;
  OTHER    the C differs by anything but the question's three pieces (its function, the loop's exit lines, the exit behind the loop);
  MISSED   an artifact whose program can return a give-up and that has a needed byte or run does not ask,
           read off the text: a use of a macro or line that returns one, outside its definition, and RX_REQ_WHY."""
import collections, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
sys.path.insert(0, ROOT + '/scripts')
import emit_sweep as es

FN = re.compile(rb'(?:/\* A search that would give up asks.*?\*/\n)?static [^\n]*int rx__gave_up\(.*?\n}\n\n', re.S)
EXIT = re.compile(rb'    if \(result < -1\) \{\n(?:        [^\n]*\n){1,3}    \}\n')
LOOP = b'        if (result != -1) break;\n'
FIVE = re.compile(rb'(?:        if \(result == RX_R_\w+\) +return PCREC_ERR_\w+;\n){5}(?:        if \(result < -1\) return \(int\)result;\n)?        if \(result >= 0\) break;\n')


def can(c):
    """Does the program (macro definitions left out) hold anything that returns a give-up?"""
    body = re.sub(rb'^#define (?:[^\n]*\\\n)*[^\n]*\n', b'', c, flags=re.M)
    return bool(re.search(rb'return RX_R_(?:STEPS|FRAMES|WORK)|\bRX_(?:PUSH\w*|CALL\w*|TRAIL\w*|CHARGE_WORK|SET\w*)\(', body))


def main():
    base, new, out = sys.argv[1:4]
    pats = es.distinct_patterns(es.enumerate_corpus(new, ROOT, 60))
    if len(sys.argv) > 4:
        pats = pats[::max(1, len(pats) // int(sys.argv[4]))]
    tot, bad = collections.Counter(), 0
    with open(out, 'w') as f:
        for tag, fl in (('byte', ()), ('utf8', ('-e', 'utf8'))):
            for p in pats:
                a, ca, _ = es.compile_stream_c(base, p, 60, extra=fl)
                b, cb, eb = es.compile_stream_c(new, p, 60, extra=fl)
                if not b:
                    tot[tag, 'REFUSED' if a else 'refused-both'] += 1
                    bad += bool(a)
                    continue
                tot[tag, 'compiled'] += 1
                asks = LOOP in cb
                tot[tag, 'asks'] += asks
                needs = can(cb) and b'RX_REQ_WHY "none"' not in cb and b'#define RX_REQ_WHY' in cb
                tot[tag, 'needs it'] += needs
                kind = ['MISSED'] if needs and not asks else []
                if a and ca != cb:
                    tot[tag, 'moved'] += 1
                    tot[tag, 'added bytes'] += len(cb) - len(ca)
                    back = EXIT.sub(b'', FN.sub(b'', cb)).replace(LOOP, b'@')
                    if back != FIVE.sub(b'@', ca):
                        kind.append('OTHER')
                elif asks:
                    kind.append('OTHER')
                for k in kind:
                    tot[tag, k] += 1
                    bad += 1
                if kind or ca != cb:
                    f.write('%s\t%s\t%d\t%r\n' % (tag, ','.join(kind) or 'moved', len(cb) - len(ca), p))
    print(len(pats), 'patterns')
    for k, n in sorted(tot.items()):
        print(*k, n, sep='\t')
    print('movers: DONE rc=%d' % bool(bad))
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())

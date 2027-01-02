"""walkutf: every answer of the patterns the rule moves.   answers.py MAIN NEW OUT [--tune=-2]   (OUT fresh; both folders hold pcrec and pcrec-harness)
walkerc_evidence/arms.py --check (AddressSanitizer, no byte behind a text; every start and three beyond; all groups; main against libpcre2 with PCRE2_UTF, which
takes no start inside a character; the new text, and the new text without its loops, against main at every start, those inside a character too). The patterns:
ways.py's lists and single words, walkmend's lists before every end, all with -e utf8, and with --engine=dfa where there is a group. The texts: arms.py's walks of the
machine, and of every length 0 to 40 CHARACTERS of one to four bytes and words, ending in no, one and two newlines, one in eight with a byte that is no UTF-8."""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + '/../walkerc_evidence', H]
import arms as A, kinds as K, ways
W8 = 'error|warning|fatal|panic|timeout|refused|denied|failed'; POP = {}
for kind, p in ways.extra():
    if kind != 'extra: one' and int(kind.split()[1]) < 5: continue
    POP.setdefault(p, kind)
for e in ('$', r'\Z', r'\z', r'(?!\n)$', r'$\n', r'$\n?', r'\Z\n', r'(?=\n)', r'(?=\n?\z)'):
    for pre in ('^.*', r'\G.*?', '^[a-z]*', '(?m)^.*', '^(?s:.)*', '^(.*)', r'\G(\w*)'): POP.setdefault('%s(?:%s)%s' % (pre, W8, e), 'lists before every end')
for p in (r'^.*(?:%s)(?=\d|$)', r'^.*\b(%s)\b', r'(?m)^(?:.*(%s))+$', r'^(?:%s|[a-z ])*$', r'(?s)^.*(?:%s).*$', r'\G.*?(?:%s)\s*$', r'^.*(?:%s)|^x+$'): POP.setdefault(p % W8, 'lists before every end')
POP = dict(list(POP.items())[::int(os.environ.get('EVERY', '1'))])
OLD = A.texts
def texts(m, R):
    out = OLD(m, R)[::2]; words = [w for l in ways.WORDS for w in l.split(' ')]
    AL = ('a é\n', 'ж я,7', '错a误 ', '😀 xé', ' \n', 'éжz', 'ab ')
    for n in range(41):
        for t in ('', '\n', '\n\n'):
            for al in AL:
                s = ''.join(R.choice(al) for _ in range(n)) + t; b = s.encode()
                if R.random() < .125 and b: j = R.randrange(len(b)); b = b[:j] + R.choice((b'\xff', b'\x80', b'\xd0', b'\0')) + b[j + 1:]
                out.append(b)
            s = ''
            while len(s) < n: s += R.choice(words) + R.choice((' ', '', 'é', '\n', ','))
            out.append((s[len(s) - n:] + t).encode())
    return out[:2000]
if __name__ == '__main__':
    A.texts = texts
    K.population = lambda: {(f, p.encode()): (kind + (', --engine=dfa' if 'd' in f else ''), None) for p, kind in POP.items() for f in (('u', 'ud') if re.search(r'\((?!\?)', p) else ('u',))}
    print(len(K.population()), 'patterns'); sys.argv.append('--check'); A.main()

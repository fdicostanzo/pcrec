"""walkmend: every answer of the patterns the two rows are for.   answers.py MAIN NEW OUT [--tune=-2]   (OUT fresh; both folders hold pcrec and pcrec-harness)
walkerc_evidence/arms.py --check (AddressSanitizer, no byte behind a text; every start and three beyond; all groups; main against libpcre2, the new text and the new text
without its loops against main; the judge of a pattern with `&` is JUDGE's), over nl.py's populations of all three rounds, the lists, ends of every kind, and texts made for the last bytes: every length 0 to 40, ending
in no, one and two newlines, newlines inside or not, and a byte that leaves before the last one or at it."""
import os, re, sys, random
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + '/../walkerc_evidence']
import arms as A, kinds as K
import importlib.util
S = importlib.util.spec_from_file_location('nl', H + '/nl.py'); POP = {}
for r in ('1', '2', '3'):
    os.environ['NL'] = r; m = importlib.util.module_from_spec(S); S.loader.exec_module(m)
    for kind, p in m.P: POP.setdefault(p, kind)
W8 = 'error|warning|fatal|panic|timeout|refused|denied|failed'
ENDS = ('$', r'\Z', r'\z', r'(?!\n)$', r'$\n', r'$\n?', r'\Z\n', r'(?=\n)', r'(?=\n?\z)', r'(?<=\n)$', r'$(\n)', r'(?:$\n)*x?', r'$(?:\n\n|x)', r'(?:$a|\n)*')
for i in (r'[^,]', r'\s', r'[ab\n]', r'(?:a|\n)', r'(a|\n)', r'(?:\n|(a))'):
    for pre in ('^', '(?m)^', r'\G'):
        for e in ENDS:
            for q in ('*', '+?'): POP.setdefault(pre + i + q + e, 'the newline before every end')
for e in ENDS[:9]:
    for pre in (r'^.*', r'\G.*?', r'^[a-z]*', '(?m)^.*', r'^(?s:.)*', r'^(.*)', r'\G(\w*)'): POP.setdefault('%s(?:%s)%s' % (pre, W8, e), 'lists before every end')
for p in (r'^.*(?:%s)(?=\d|$)', r'^.*\b(%s)\b', r'(?m)^(?:.*(%s))+$', r'^(?:%s|[a-z ])*$', r'(?s)^.*(?:%s).*$', r'\G.*?(?:%s)\s*$', r'^.*(?:%s)|^x+$'): POP.setdefault(p % W8, 'lists before every end')
# what libpcre2, which has no `&`, is asked in their place; `$` in an operand is the end of the stretch (pattern_language.md 7.13¶3)
JUDGE = {r'^(?:[ \n]*&.{4,}$)': r'^ {4,}', r'^(?:[0-9\n]*$&(?s:.)*7(?s:.)*)': r'^(?=[0-689\n]*7)[0-9\n]*', r'^(?:[ \n]*$&~ )': r'^(?:[ \n]{2,}|\n|)', r'^(?:[a-f\n]*$&~(?s:.)*aa(?s:.)*)': r'^(?:[b-f\n]|a(?<!aa))*'}
OLD = A.texts
def texts(m, R):
    out = OLD(m, R); words = W8.split('|')
    for n in range(41):
        for t in (b'', b'\n', b'\n\n'):
            for al in (b' \n', b'a\n', b'ab', b'a \nx,;7', b' ', b'x\n'):
                o = (bytes(R.choice(al) for _ in range(n)) + t)[:max(n, len(t))]; out.append(o)
                if len(o) > 1: j = R.choice((len(o) - 1, len(o) - 2, R.randrange(len(o)))); out.append(o[:j] + R.choice((b',', b'x', b'\n', b'\0', b'\xff')) + o[j + 1:])
            out.append((b' '.join(R.choice(words).encode() for _ in range(6)))[-n:] + t if n else t)
    return out
if __name__ == '__main__':
    A.texts = texts
    K.population = lambda: {(f, p.encode()): (kind + (', --engine=dfa' if f else ''), JUDGE[p].encode() if p in JUDGE else None) for p, kind in POP.items() for f in (('', 'd') if re.search(r'\((?!\?)', p) else ('',))}
    sys.argv.append('--check'); A.main()

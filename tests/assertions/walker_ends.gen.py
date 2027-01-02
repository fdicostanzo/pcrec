HEAD = r'''# tests/assertions/walker_ends.rxt -- the `^` and `\G` walker (`RX_DFA_SCAN
# "attempt"`, emit_dfa.c's walk_*): where a match ends. Its states loop over the
# bytes that lead back to them, and the patterns here are those a wrong loop,
# a wrong end or a wrong start answers wrongly: an end before a last newline, one
# that hangs on the next byte, one that lies some bytes back, `\G` beside `^`,
# a run of steps, a set too mixed for one compare. Sabotage S6090 to S6099 and S6103 to S6105
# read it. The last block is groups, which a walk of their own finds.
# S6106 and S6107 too.
# run_assertions_tests.sh asks it again under --tune=-2 and --engine=dfa.
#
# Generated: python3 tests/lib/p2gen.py tests/assertions/walker_ends.gen.py
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
import itertools
A = 'ab\n'
SET = r'^[bd]*(?:[A]1|[^Abd]2)(?:[A]3|[^A]4)$'.replace('A', r'ace\x01\x05\x09\x11\x13\x20\x22\x30\x41-\x45\x50\x71\x80\x90\xa5\xc0\xd1\xe3\xf0')
WORDS = [p % 'error|warning|fatal|panic|timeout|refused|denied|failed' for p in (r'^.*(?:%s)', r'(?m)^.*(?:%s)', r'\G.*?(?:%s)', r'^[a-z]*(?:%s)$', r'(?i)^.*(?:%s)')]
SET2 = r'^(?:[acegikm]+1|[bdfhjln]+2)'
WORDS2 = [p % 'error|warning|fatal|panic|timeout|refused|denied|failed' for p in (r'^.*(%s)', r'^.*(?:%s)$', r'(?m)^.*(%s)$', r'^.*(?:%s)\Z', r'^.*(?:%s)|^x+$')]
WORDS3 = r'^[a-z]*(?:(?:error|warning|fatal|panic|timeout|refused|denied|failed)\n)*$'  # a list that matches the empty text
LARGE = [r'^(?:\d{1,60}[;,])*', r'^(?:(\d{1,60})[;,])*$', r'\G(?:\d{1,60}[;,])*(?=\d)', r'(?m)^(?:\d{1,60}[;,])*$', r'^(?:.{1,260}\n)*', r'^(?:x{2,5}\n|[^\n]{1,10}\b)*']
MANY = [r'^(?:\d{1,14}[;,])*', r'^(?:\d{1,14}[;,])+$', r'\G(?:\d{1,14}[;,])*', r'^((?:\d{1,14}[;,])+)$']
WALK = [
    ('the end before the last newline, and a loop up to it', [
        (r'^a+(?:$\n)?', A), (r'^a*(?:$\n)?', A), (r'^a+(?:\Z\n)?', A), (r'^[^,]*$', 'a,\n'), (r'^[^,]*$\n', 'a,\n'),
        (r'^\s*$\n', 'a \n'), (r'^[^x]*(?:$x)?', 'ax\n'), (r'^a{2,4}$', A), (r'^$', A), (r'^\z', A), (r'^(?:a*$|b)', A),
        (r'(?s)^a.{3}(?:b|\n)$', A), (r'^(a|ab)(?!b)\Z', A), (r'^a(?:\z|$\n)', A), (r'^a(?m:$)\Z', A)]),
    ('an end the next byte decides', [
        (r'^\w+\b', 'ab \n'), (r'^\w+\B', 'ab \n'), (r'^a*\B', 'ab '), (r'^a+\b', 'ab '), (r'^(?<!a)a*\b', 'ab '),
        (r'^(?:a+$\n|a+(?=aa))', A), (r'^(?:a(?=bb)b*|ab*$)', A), (r'(?s)^.*(?=.)', A)]),
    ('an end some bytes back', [(r'^(?:abcd\b|ab(?=cd))', None)]),
    ('line starts', [
        (r'(?m)^[^c]*', 'ac\n'), (r'(?m)^(?:bab)*', A), (r'(?m)^\n*^', A), (r'^(?:\n(?m:^))*', A), (r'^(?:\n(?m:^)|a)*', A),
        (r'(?m)a(?:$|\Z)|^b', A), (r'^(?:ab|(?m)a(?:$|\Z))', A), (r'(?m)^a+$', A), (r'(?m)^a[^b]*b$', A), (r'(?m)^', A)]),
    ('`\\G`, alone and beside `^`', [
        (r'\Ga', A), (r'\Ga|^b', A), (r'\Ga|(?m)^b', A), (r'\G(?:a|\bb)|^c', 'abc '), (r'\G\bfoo|^b|\Bo', 'fob '),
        (r'(?<=a)\Gb+|^a', 'ab'), (r'(?s)\Ga.{2}b*', A), (r'\G(?:a+(?=aa)|a+$\n|b)', A), (r'\G', A),
        (r'\G(?!b)', A), (r'(?<=b)\G', A), (r'(?:\G|^)a*', A)]),
    ('short ones, and runs of steps', [
        (r'^ab?', A), (r'^.', A), (r'^', A), (r'(?s)^a.*', A), (r'(?s)^.{4}', A), (r'(?s)^.{4}a', A)]),
    ('a set too mixed for one compare, beside another that holds some of the same bytes', [(SET, None)]),
    ('two sets of as many intervals, each too mixed for one compare', [(SET2, None)]),
    ('the byte 255, in a set and out of it', [(r'^[^\xff]+', None), (r'^(?:\xffa|a|bb)$', None)]),
    ('a list of words behind a free run: a letter stays beside many ways, and is one of them (review r453 F1)', [
        (WORDS[0], None), (WORDS[1], None), (WORDS[2], None), (WORDS[3], None), (r'^(?:x|aa|bb|cc|dd|ee|ff)*$', None), (r'^(?:[x\n]|aa|bb|cc|dd|ee|ff)*$', None), (WORDS[4], None)]),
    ('lists of words again, each state a jump by a table: ends, a group, a second walk', [
        (WORDS2[0], None), (WORDS2[1], None), (WORDS2[2], None), (WORDS2[3], None), (WORDS2[4], None)]),
    ('a list of words that can match at the end of the text, where the walk may begin (review r457 F6)', [(WORDS3, None)]),
    ('a walk of many switches, where a position past the text says that no end was passed (K294)', [(p, None) for p in MANY]),
    ('a walk of more choices than gcc takes as switches and tests (PCREC_WALK_MAX_SWITCHES, _TESTS): all by tables, the ways that write through labels of their own (review r458 F3)', [(p, None) for p in LARGE]),
    ('a newline that comes back, in the loop up to the last byte but one', [
        (r'^[ab\n]*$', A), (r'^[ab\n]*\Z', A), (r'^[ab\n]*(?!\n)$', A), (r'^[ab\n]*$(\n)?', A), (r'\G[a\n]*$\n', A), (r'^(?:a|(\n))*$', A), (r'^(\s+)*$', 'a \n'), (r'\G[^a]*$', A),
        (r'^(?:[ \n]+(?:$|;))*$', ' ;\n'), (r'^(?:[a\n]+(?:$|b))*$', A), (r'^(?:[0-9\n]+(?:$|[on]))*$', '1o\n'), (r'^(?:[ \n]|hx|uy|mz|gv)*$', 'hx\n'), (r'(?s)^x(?:.)*$', 'xa\n'),
        (r'^[^,]*$(?:\n|,)', 'a,\n'), (r'^(?:\w+ )+$', 'a \n'), (r'(?i:\G)*', A),
        (r'^(?s:.)*?$', 'xa\n'), (r'(?s)^x.*?$', 'xa\n')]),     # lazy: the match ends before the last newline, so the last byte's own test shows (review r457 F6)
    ('whole fields, and the shapes of the predicate language', [
        (r'^(\w+),(\w+)$', 'ab,\n'), (r'^(?:(\w+),)+', 'ab,\n')]),
    ('groups that move', [
        (r'(?:(a+)$|(a+)\b|(a+))', 'ab \n'), (r'(?:(a)$|(a))(\n|b)', None), (r'(?s)^x(?:(.))*$', 'xa\n'),
        (r'(x+)(?:(a)|(b)|(c))', None), (r'(x+)(?:abc(y+)?|(a)|(ab))', None), (r'(x+)y*(?:a(?:b(?:c(?:d(z+)?)?)?)?)?', None), (r'(\w*)(\W?)\b', 'a \n'),
        (r'(?:(a+)\b|(a+))', 'ab '), (r'(x+)(?:a(?:(b)(?:c(d))?)?)?', None)]),
]
OWN = {  # subjects of the patterns whose letters are too many to ask every short text
    r'^(?:abcd\b|ab(?=cd))': ['abcde', 'abcd', 'abcd ', 'abc', 'ab', 'abce', 'abcdab', 'e abcd'],
    SET: ['x2b4', 'x2d4', 'a1b4', 'a1a3', 'bbx2b4', 'bda1x4', 'a1x4', 'x1a3', 'x2a3', 'b1b4', 'b2b4', 'a2b4', 'a1b3', 'x2b4\n', '', b'\x801\x803', b'\xff2\xff4', b'\x812\x80\x33', b'\x802b4'],
    SET2: ['ba2a', 'bb2', 'a1', 'ac1', 'b2', 'b1', 'a2', 'aceg1', 'bdfh2', 'aceb1', 'bdfa2', 'l2', 'm1', 'n2', 'o2', ''],
    r'^[^\xff]+': [b'b\xff', b'\xff', b'b', b'', b'ab\xfe\xffa', b'\xfe\xfe', b'a\xffb'],
    r'^(?:\xffa|a|bb)$': [b'\xffa', b'a', b'bb', b'\xff', b'\xffa\n', b'\xfea', b'ba', b'\xffbb', b'\x00a', b''],
    r'(x+)(?:(a)|(b)|(c))': ['xa', 'xxb', 'xc', 'xxxd', 'x', 'yxcxa', 'xxa\n', 'axb'],
    r'(?:(a)$|(a))(\n|b)': ['a\nb', 'a\n\n', 'a\n', 'ab', 'aab', 'a', 'ba\na', 'a\nb\n', 'ca\n\nab', 'aa\n', '\na', 'ac'],
    r'(x+)(?:abc(y+)?|(a)|(ab))': ['xabcyy', 'xabc', 'xab', 'xa', 'xxabcy', 'xabx', 'x', 'yxabyc'],
    r'(x+)y*(?:a(?:b(?:c(?:d(z+)?)?)?)?)?': ['xxyabcdzz', 'xyabc', 'xyab', 'xya', 'xy', 'x', 'xabcdz', 'xabcz', 'yxyabcdx'],
    r'(x+)(?:a(?:(b)(?:c(d))?)?)?': ['xabcd', 'xabc', 'xab', 'xa', 'x', 'xxabcdx', 'xabd', 'axabcx'],
}
HAVE_START = (r'\G', '(?m)', '|^', r'\B')


OWN.update({p: ['eerror', 'errerror', 'an error and a warning', 'ffatal', 'ppanicc', 'wwarninge', 'timeoutt', 'refuseddenied', 'failefailed', 'eeeerrror', 'errorr\nfatal', 'x\nfailed', 'warnin', 'rrefused\n', 'panic\n', '', 'e', 'failed7', 'xx', 'error\nx',
                'deniedeniedd', 'ttimeoutimeout'] + [(n, 'error ffatal panic') for n in (1, 6, 7, 13, 18)] for p in WORDS + WORDS2})
OWN[WORDS3] = ['', '\n', 'ab', 'ab\n', 'error\n', 'error\n\n', 'error', 'aberror\nfatal\n', 'xfailed\ndenied', 'error\nab\n', 'panic\npanic\npani\n', 'E\n']
OWN[r'^(?:[x\n]|aa|bb|cc|dd|ee|ff)*$'] = ['xx\nxaa', 'aa\n\nbb\n', 'x\n', '\n', '\n\n', '', 'xxxcc\n\n', 'a', 'xa', 'aabb\nc', 'bbx\nx\nx', 'x\n\ny', 'aaaa', 'aaa', 'ddx\neeffx', 'eed\n', 'xddee\n']
OWN.update({p: ['', ';', '1', '1;', '12,', '1;2', '1;2,', '12;34,\n', '\n', '1;\n', '1;\n\n', '12345678901234;', '123456789012345;', '12345678901234;1;', '1;123456789012345;', '1;;', 'a1;', '1;a'] + [(n, '12;3,45;') for n in range(1, 9)] for p in MANY})
DIGITS = ['', ';', '1', '1;', '12,', '1;2', '12;34,\n', '\n', '1;\n', '1;\n\n', '1;;', 'a1;', '1;a', '1' * 60 + ';', '1' * 61 + ';', '1;' + '2' * 60 + ',3', '7' * 59 + ',\n', '5' * 130] + [(n, '12;3,45;') for n in range(1, 9)]
OWN.update({p: DIGITS for p in LARGE[:4]})
OWN[LARGE[4]] = ['', '\n', 'ab\n', 'ab', 'a\nbc\n\nd\n', 'a' * 260 + '\n', 'a' * 261 + '\n', 'x\n' + 'a' * 259 + '\n\n', 'b\x00\nb', 'a\n' * 9 + 'c']
OWN[LARGE[5]] = ['', '\n', 'xx\n', 'x\n', 'xxab cd', 'xx\nab, ', 'ab;cd\n', ' ab', 'xxxxx\nx', 'xxxxxx\nx', 'a' * 11, 'a' * 10 + ' b', 'a' * 10, 'a b c d\n', 'x x\nxx\n']
OWN[r'^(?:x|aa|bb|cc|dd|ee|ff)*$'] = ['', 'x', 'xx', 'xxaa', 'aaxx', 'aax\n', 'xxbbxccx', 'xa', 'xaxa', 'xxy', 'ffxxxxxee\n', 'xx\nx', 'xxxd', 'a']
OWN[WORDS[4]] = ['eRrOr', 'EERROR', 'ffAtal Panicc', 'WWARNINGe', 'Errorr\nFATAL', 'x\nfAilEd', 'DeniedenIedd', 'timeouT', '', 'E', 'RREFUSED\n', 'warnin']


def subjects(p, al):
    """every text of up to three of the letters `al`, some longer ones; where a match can begin late, from every start of some"""
    if al is None:
        return OWN[p]
    short = [''.join(t) for n in range(4 if len(al) < 4 else 3) for t in itertools.product(al, repeat=n)]
    long = [al[0] * 4, al[0] * 5 + al[-1], al[:2] * 3, al[0] * 3 + al[1] + al[-1], al[-1] * 3 + al[0] * 2, al + al, al[1] + al[0] * 3 + al[1] * 2, 'foo' if 'f' in al else al[::-1]]
    out = short + [x for x in dict.fromkeys(long) if x not in short]
    if any(h in p for h in HAVE_START):
        out += [(n, t) for t in [al[0] * 3, al[1] + al[0] * 2, al[-1] + al[1] + al[0], al[0] + al[-1] + al[1], al[0] + al[1] + al[-1], al[0] + al[1] * 2] for n in range(1, len(t) + 1)]
    if r'\G' in p:  # and from 1, 2 and 3 bytes beyond the end (K290): no match
        out += [(len(t) + k, t) for t in ('', al[:2], al[0] * 3 + al[1] * 2) for k in (1, 2, 3)]
    return out


BLOCKS = [dict(c=c if not i else '', p=p, f='all', s=subjects(p, al), **(dict(po=1) if r'\Z' in p or r'\G' in p or r'\z' in p else {}))
          for c, rows in WALK for i, (p, al) in enumerate(rows)]
# the same lists without byte rates (`-e utf8`), where the writer finds them by the number of ways (lane walkutf); `^.*healthcheck` is no list, though `.` alone has seven ways
WORDS8, CYR, CJK = 'error|warning|fatal|panic|timeout|refused|denied|failed', 'ошибка|сбой|паника|тревога|запрет|авария|утечка|разрыв', '错误|警告|致命|恐慌|超时|拒绝|失败|崩溃'
U8 = [(r'^.*(?:%s)' % WORDS8, ('error', 'panic')), (r'^.*(%s)$' % WORDS8, ('denied', 'failed')), (r'^[a-z]*(?:%s)$' % WORDS8, ('timeout', 'fatal')), (r'(?m)^.*(?:%s)' % CYR, ('сбой', 'разрыв')),
      (r'^.*(%s)' % CYR, ('паника', 'авария')), (r'^.*(?:%s)' % CJK, ('错误', '崩溃')), (r'^.*healthcheck', ('healthcheck', 'health'))]
CYR5 = 'ошибка|сбой|отказ|паника|тревога'    # five words in two-byte letters are no list to the writer: 49 switches
U8 += [(p % CYR5, ('сбой', 'отказ')) for p in (r'^.*?(?:%s)\z|^(?:failed)', r'^.*(?:%s)$', r'\G.*(?:%s)', r'^(?:.*(?:%s))?', r'(?m)^.*(%s)')]
def u8(a, b):
    """texts with characters of one to four bytes before, between and behind the words, cut words, and ends in one and two newlines"""
    out = ['', '\n', a, b, a[:-1], a + '\n', a + '\n\n', 'é' + a, 'x' + a + 'é', '€😀' + a + b, a[:2] + b, a[:-1] + 'é' + b + '\n', 'é\n' + a, a + '\n' + b, b[0] + b + '😀' + a[:-1], a[0] * 3 + a, 'жé错' * 4 + b]
    return list(dict.fromkeys(out)) + [(len('é'.encode()), 'é' + a), (len(a.encode()), a + b), (1, 'x\n' + a), (2, 'x\n' + a)]
BLOCKS += [dict(c='LISTS OF WORDS WITHOUT BYTE RATES.' if not i else '', p=p, f='all', e='utf8', s=u8(*w)) for i, (p, w) in enumerate(U8)]

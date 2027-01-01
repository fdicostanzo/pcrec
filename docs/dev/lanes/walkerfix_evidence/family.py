"""review r453 F1's family: a list of words behind a free run.  pat(form, n), texts(form, n): two texts of 2,600 bytes"""
import random, os, re
W = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../../..')
LOG8 = 'error|warning|fatal|panic|timeout|refused|denied|failed'.split('|')
FORMS = {'^.*(..)': '^.*(?:%s)', r'\G.*?(..)': r'\G.*?(?:%s)', '^[a-z]*(..)$': '^[a-z]*(?:%s)$'}
SIZES = (8, 20, 80)
def words(n, seed=5):
    if n == 8: return LOG8
    g = random.Random(seed); w = set()
    while len(w) < n: w.add(''.join(g.choice('bcdfghklmnprst') + g.choice('aeiou') for _ in range(4))[:g.randint(4, 7)])
    return sorted(w)
def pat(form, n): return FORMS[form] % '|'.join(words(n))
ONE = (r'^(?:\w+ )+$', 's')        # review r453 F2: a loop that asks a kit matcher, at --tune=-2
def rows():
    for f in FORMS:
        for n in SIZES: yield 'word lists behind a free run', '', pat(f, n), None
    yield 'word lists behind a free run', 'i', pat('^.*(..)', 20), None
    yield 'a loop with a kit matcher (--tune=-2)', ONE[1], ONE[0], None
def cells(k):
    """the two long texts of a pattern of rows(), by cell name; {} for any other"""
    if k == (ONE[1], ONE[0].encode()): return {'W1': b'abcdefgh ' * 289, 'W2': (' '.join(re.findall('[a-z]+', prose(False)))[:2600] + ' ').encode()}
    for f in FORMS:
        for n in SIZES:
            if k[1] == pat(f, n).encode(): a = texts(f, n); return {'W1': a['letters'], 'W2': a['prose']}
    return {}
def prose(letters):
    """this tree's own prose in one line, small letters; without the blanks where `letters`"""
    t = open(W + '/docs/spec/limits.md', encoding='utf-8').read().lower()[20000:]
    return ''.join(c for c in t if 'a' <= c <= 'z' or not letters and c in ' ,.:-0123456789')
def texts(form, n):
    """`letters`: one made-up word again and again, no match.  `prose`: prose, a word of the list at its end"""
    last = words(n)[n // 2]
    return {'letters': ('thequickbrown' * 200)[:2600].encode(), 'prose': (prose(form[1] == '[')[:2600 - len(last)] + last).encode()}

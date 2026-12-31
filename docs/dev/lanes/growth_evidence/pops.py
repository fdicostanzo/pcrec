"""growth: the pattern families that grow one thing. families(): {name: (what grows, [(size, pattern bytes)])}"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..')
OF = ['client: ([^,\\n]+)', 'server: ([^,\\n]*)', 'request: "([^"\\n]*)"', 'upstream: "([^"\\n]*)"', 'host: "([^"\\n]*)"', 'referrer: "([^"\\n]*)"']
NG = lambda k: r'(?m)^(\d{4}/\d\d/\d\d \d\d:\d\d:\d\d) \[(\w+)\] (\d+)#(\d+): (?:\*(\d+) )?(.*?)' + ''.join('(?:, %s)?' % x for x in OF[:k]) + '$'
M = 'jan feb mar apr may jun jul aug sep oct nov dec'.split()
WORDS = 'alpha beta gamma delta order paid late north south river stone maple cedar birch aspen elder hazel lemon peach plum'.split()
def opt(n):
    r = ''
    for i in reversed(range(n)): r = '(?:%s%s)?' % ('bcdefghij'[i % 9], r)
    return r
F = {
 'knot': ('one knot: every state reaches every other', [(n, r'(a|b)*a(?:a|b){%d}' % n) for n in (5, 6, 7, 8, 9, 10)]),
 'count': ('a counted loop in a loop: a chain with ways back to its start', [(n, r'(?:(a{1,%d})b)*c' % n) for n in (60, 125, 250, 500, 1000)]),
 'fields': ('loops one after another, never back: no knot', [(n, r'^(?:(\w+)[,;]?){1,%d}$' % n) for n in (4, 8, 16, 32, 64)]),
 'choices': ('two ways that join again, never back', [(n, r'(a*)' + 'b(?:c|dd)' * n + r'(k*)') for n in (32, 64, 128, 256, 512)]),
 'ends': ('a match may end after each byte', [(n, r'(k*)' + opt(n) + '$') for n in (32, 64, 128, 240)]),
 'nginx': ('optional parts of a log line', [(n, NG(n)) for n in (1, 2, 3, 4, 5)]),
 'registers': ('registers and copies, few states', [(n, r'(?m)^(.+)' + r'\W(.+)' * (n - 1) + '$') for n in (3, 5, 8, 12, 16)]),
 'groups': ('groups, `(.*)a(.*)b..`', [(n, '(.*)' + ''.join('%s(.*)' % chr(97 + i) for i in range(n))) for n in (3, 6, 12, 18, 24)]),
 'arms': ('ways out of one state', [(n, '(?:' + '|'.join('(%s)' % chr(97 + i) for i in range(n)) + ')*!') for n in (4, 8, 16, 26)]),
 'words': ('words in a loop: many small ways back', [(n, r'(?:(' + '|'.join(w + x for x in ('', 'er', 'ing', 'ly')[:max(1, n // 20)] for w in WORDS[:min(n, 20)]) + r')\s*)+;') for n in (5, 10, 20, 40, 80)]),
 'dates': ('a date spelled out by month', [(n, '(?:' + '|'.join(r'(%s) (?:0[1-9]|[12]\d|3[01]) (\d+)' % m for m in M[:n]) + ')') for n in (3, 6, 12)]),
 'window': ('a gap of up to N letters, then a word', [(n, r'(\w+)=.{0,%d}(\d+)' % n) for n in (5, 10, 20, 40, 80)]),
}
NEST = lambda n: r'(?:(a)' + ''.join('(?:%s' % 'bcdefghij'[i % 9] for i in range(n)) + ')*' * n + ')*!'
if os.environ.get('NESTS'): F = {'nest': ('a loop in a loop, N deep: ways back to every outer loop', [(n, NEST(n)) for n in (15, 30, 60, 90, 120, 180, 240)])}
def families(): return {k: (w, [(n, p.encode()) for n, p in L]) for k, (w, L) in F.items()}

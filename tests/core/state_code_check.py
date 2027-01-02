#!/usr/bin/env python3
"""tests/core/state_code_check.py BINARY WORKDIR HARNESS -- the machines state_code_check.c describes by hand, as the one writer of a
DFA written as code (src/gen/state_code.c) writes them, compiled with -Wall -Wextra -Werror and asked every text of up to six of
`a b , \\n x`; the judge is python's `re`. Then the broken records, each to be refused. Then the two customers, asked of HARNESS
(build/pcrec-harness) over the patterns of tests/assertions/walker_ends.rxt: how many machines and states of each the record check
held, how many texts the lever no-walker-loops moves, and none of either is a FAIL. Prints PASS:/FAIL: lines; exit 1 on a FAIL.
Env: CC (default gcc)."""
import collections
import ctypes
import itertools
import os
import random
import re
import shlex
import subprocess
import sys

BIN, WORK, HARNESS = sys.argv[1:4]
# the machine's pattern, and the group whose end it keeps in r0 (0: none)
PATTERNS = {'groups': (rb'\A([ab]+),([ab]+)$', 1), 'ends': (rb'\Aab?', 0), 'behind': (rb'\Aa+(?!\Z)', 0), 'follows': (rb'\Aa(?=\Z|,)', 0),
            'atend': (rb'(?s)\A.{0,2}\Z', 0), 'everybyte': (rb'(?s)\A(?:.?|..\n*)\Z', 0), 'before': (rb'(?s)\A.{0,2}(?=.)', 0), 'marked': (rb'(?s)\A()....', 1), 'firstway': (rb'\Ab', 0),
            'waywrites': (rb'(?s)\A(?=.)', 0), 'whole': (rb'(?s)\Aa.*', 0), 'notlast': (rb'\Aa(?!\n?\Z)', 0), 'lastline': (rb'\A[^,a]*$\n', 0),
            'fewstay': (rb'\Aa*(?:b|,|\nb|(?=x))', 0), 'fewshared': (rb'\Aa*(?:b|,|\nb|(?=x))', 0)}
# machines over a range that ends before the text does: the bytes that stay, and where the walk of them says it ended, by the range and the rest behind it
RANGES = {'rangeback': (b'ab\n', lambda t, rest: len(t) - 1 if not rest and t[-1:] == b'\n' else len(t)),
          'rangeway': (b'ab', lambda t, rest: way_end(len(t), rest)),
          'rangenl': (b'ab', lambda t, rest: len(t) - 1 if rest == b'\n' else len(t))}
way_end = lambda n, rest: n if not rest else n - 2 if rest[:1] == b',' else n - 1 if rest[:1] == b'\n' else -1
MACHINES, BROKEN = 20, 38
fails = 0


def say(good, text):
    global fails
    fails += not good
    print(('PASS: ' if good else 'FAIL: ') + 'state-code: ' + text)


r = subprocess.run([BIN, 'text'], capture_output=True, text=True, timeout=60)
src, lib = os.path.join(WORK, 'state_code.c'), os.path.join(WORK, 'state_code.so')
with open(src, 'w') as f:
    f.write(r.stdout)
if r.returncode:
    say(False, 'a machine is refused: ' + r.stderr[:400])
    sys.exit(1)
src_text = r.stdout
g = subprocess.run(shlex.split(os.environ.get('CC') or 'gcc') + ['-O1', '-std=gnu11', '-Wall', '-Wextra', '-Werror', '-shared', '-fPIC', '-o', lib, src],
                   capture_output=True, text=True, timeout=120)
if g.returncode:
    say(False, 'the text does not compile: ' + g.stderr[:600])
    sys.exit(1)
so = ctypes.CDLL(lib)
TEXTS = [bytes(t) for n in range(7) for t in itertools.product(b'ab,\nx', repeat=n)]


def ask(name, text, start=0, begin=0, end=None):
    f = getattr(so, name)
    f.restype = ctypes.c_long
    f.argtypes = [ctypes.c_char_p, ctypes.c_long, ctypes.c_long, ctypes.c_long, ctypes.c_long, ctypes.POINTER(ctypes.c_long)]
    group = ctypes.c_long(-7)
    return f(text, len(text) if end is None else end, len(text), start, begin, ctypes.byref(group)), group.value


for name, (pattern, keep) in PATTERNS.items():
    p, wrong, hits = re.compile(pattern), [], 0
    for t in TEXTS:
        m, (last, r0) = p.match(t), ask(name, t)
        hits += m is not None
        if last != (m.end() if m else -1) or (m and keep and r0 != m.end(keep)):
            wrong.append((t, last, r0))
    say(not wrong and hits > 30, 'machine %s answers %d texts as %s does, %d of them matches%s'
        % (name, len(TEXTS), pattern.decode(), hits, ''.join('; wrong: %r gives %d, r0 %d' % w for w in wrong[:3])))
for name, (letters, right) in RANGES.items():
    wrong, said = [], collections.Counter()
    for t in TEXTS:
        for end in range(len(t) + 1):
            want = right(t[:end], t[end:]) if not t[:end].strip(letters) else -1
            said[want - end if want >= 0 else 'no'] += 1
            if ask(name, t, end=end)[0] != want:
                wrong.append((t, end, want))
    say(not wrong and min(said.values()) > 50 and len(said) > 1 + (name != 'rangeback'), 'machine %s says how the walk ends by what stands behind its range (%s)%s'
        % (name, dict(said), ''.join('; wrong: %r up to %d is not %d' % w for w in wrong[:3])))
FIRST = {'zero': b'ab', 'from': b'a', 'other': b'b'}
seen, wrong = dict.fromkeys(FIRST, 0), []
for t in TEXTS:
    if len(t) > 3:
        continue
    for start in range(len(t) + 1):
        for begin in range(len(t) + 1):
            case = 'zero' if start == 0 else 'from' if start == begin else 'other'
            want = start + 1 if t[start:start + 1] and t[start] in FIRST[case] else -1
            seen[case] += want >= 0
            if ask('starts', t, start, begin)[0] != want:
                wrong.append((t, start, begin))
say(not wrong and min(seen.values()) > 50, 'machine starts begins at 0, at `from` and elsewhere in its own state (%s)%s'
    % (seen, ''.join('; wrong: %r from %d, begun at %d' % w for w in wrong[:3])))
wrong = [(t, s) for t in TEXTS if len(t) < 4 for s in range(len(t) + 1)
         if ask('zerofirst', t, s)[0] != (s + 1 if t[s:s + 1] and t[s] in b'ab' and (not s or t[s - 1] in b'ab') else -1)]
say(not wrong, 'machine zerofirst begins at 0 without the byte before, elsewhere by it%s' % ''.join('; wrong: %r from %d' % w for w in wrong[:3]))
# no answer shows a read of the byte before the text, so the text is asked: the test for 0 stands in front of it
loops = {n: 'while (' in re.search(r'(?s)\nlong %s\((.*?)\n}\n' % n, src_text)[1] for n in ('fewstay', 'fewshared', 'groups')}
say(loops == {'fewstay': False, 'fewshared': True, 'groups': True}, 'a byte that stays beside many ways has no loop, but where its class has a way, or the ways are few: %s' % loops)
before = {m[1]: (m[2].find('subject[at - 1]'), m[2].find('if (at == 0)')) for m in re.finditer(r'(?s)\nlong (\w+)\((.*?)\n}\n', src_text) if 'subject[at - 1]' in m[2]}
say('zerofirst' in before and all(0 <= zero < byte for byte, zero in before.values()),
    'no start reads the byte before the text: %s' % (', '.join('%s (test for 0 at %d, read at %d)' % (k, v[1], v[0]) for k, v in before.items()) or 'no machine asks that byte'))
r = subprocess.run([BIN, 'refuse'], capture_output=True, text=True, timeout=60)
lines = [x for x in r.stdout.splitlines() if x.startswith(('PASS: ', 'FAIL: '))]
for x in lines:
    say(x.startswith('PASS: '), x[6:])
if r.returncode or len(lines) != MACHINES + BROKEN:
    say(False, 'the broken records: exit %d, %d answers, %d expected' % (r.returncode, len(lines), MACHINES + BROKEN))


def write(pattern, *levers):
    """the artifact of `pattern` under `levers`, and what the record check said of it"""
    x = subprocess.run([HARNESS, '--engine=dfa', '--features', 'all', '-p', 'rx', '-o', '-', *levers, '--pattern', pattern], capture_output=True, timeout=120)
    if x.returncode:
        say(False, '%r under %s is refused: %s' % (pattern, ' '.join(levers) or 'no lever', x.stderr[:200]))
    return x.stdout, re.findall(rb'STATERECORDS \S+?__(walk|groups) states=(\d+) checked=(\d+) every=([01])', x.stderr)


ENDS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assertions', 'walker_ends.rxt')
with open(ENDS, 'rb') as f:
    asked = [x[8:].rstrip(b'\n') for x in f if x.startswith(b'pattern ')]
# states that have to loop: over a class that holds '\n', over every byte, and up to an end before a newline (review r453 F6)
LOOP = [rb'^[^,]*$', rb'(?s)^a.*', rb'(?m)^[^c]*']
held, short, moved, same, part = {b'walk': [0, 0], b'groups': [0, 0]}, [], [], [], []
for p in asked:
    plain, _ = write(p)
    checked, said = write(p, '--harness=state-records')
    stepped, _ = write(p, '--harness=no-walker-loops')
    for who, states, n, every in said:
        if who == b'walk' and every != b'1':
            part.append(p)
        held[who][0] += 1
        held[who][1] += int(n)
        if int(n) < max(1, int(states)):
            short.append(p)
    if plain != checked:
        same.append(p)
    if plain != stepped:
        moved.append(p)
for who, name, floor in ((b'walk', 'the `^` walker', 45), (b'groups', 'the walk that finds groups', 8)):
    say(held[who][0] >= floor and held[who][1] > held[who][0], 'records held, %s: %d machines (floor %d), %d states' % (name, held[who][0], floor, held[who][1]))
say(not short and not same, 'the record check sees every state that is written and changes no text%s' % ''.join('; not so: %r' % p for p in (short + same)[:3]))
say(not part, 'the `^` walker says that any byte can come, so that its records are held to it%s' % ''.join('; not for %r' % p for p in part[:3]))
say(len(moved) >= 20, 'the lever no-walker-loops moves %d of %d texts (floor 20)' % (len(moved), len(asked)))
say(not set(LOOP) - set(moved), 'it moves %s%s' % (' '.join(p.decode() for p in LOOP), ''.join('; not %r' % p for p in LOOP if p not in moved)))
# The two rows with a condition on the walk (src/gen/state_code.c: `table` of the ways, `loop-back` of the bytes that stay), by the text: which patterns have
# them and which, much like them, have not. (docs/dev/lanes/walkmend_report.md has the timings behind each.) Every text also has to compile without a warning.
W8 = b'error|warning|fatal|panic|timeout|refused|denied|failed'
TABLE, BACK = rb'goto \*to\[', rb'if \(at \+ 1 < \w+\) at = \w+ - 1;|while \(at \+ 1 < \w+ && '
# flat rates, every byte as frequent as every other, for both encodings
with open(os.path.join(WORK, 'flat.rxt'), 'w') as f:
    f.write(re.sub(r'(?m)^(\s*row [0-9a-f]{2}) \d+$', r'\1 1', subprocess.run([HARNESS, '--list-analysis', 'default', '--view=canonical'], capture_output=True, text=True, check=True).stdout
                   .replace('analysis default', 'analysis flat').replace('when byte via', 'when byte,utf8 via')))
FLAT = ('--analysis', 'flat', '-I', WORK)
FORMS = [   # (pattern, levers, a step of most states a table, or how many steps by a table and by a switch; the newline in a loop)
    (b'^.*(?:%s)' % W8, (), True, False), (rb'\G.*?(?:%s)' % W8, (), True, False), (b'^[a-z]*(?:%s)$' % W8, (), True, False), (b'(?m)^.*(%s)$' % W8, (), True, False),
    (b'^.*(%s)' % W8, (), True, False),                                                           # with the walk that finds its group
    (b'^.*(?:error|warning|fatal)', (), False, False), (b'(?m)^.*(?:error|warning|fatal|panic)', (), (20, 1), False),   # three first letters are too few for the free run, four are not (review r457 F2, job 121)
    (b'^[^,]*(?:(?:error|warning|fatal),)?$', (), False, False),                                    # .. and the newline that comes back is no letter
    (b'^level=.*(?:error|warning|fatal)', (), False, False), ('^.*(?:erreur|échec|panne)\\b'.encode(), (), False, False),   # the same words where other states are more than half, and words of which one begins with a letter of two bytes
    (rb'^\d{4}-\d\d-\d\d .*(?:%s)' % W8, (), True, False),                                         # the free run decides, not what stands in front of it
    (rb'^[a-z]*=.*(?:%s)' % W8, (), True, False), (rb'^\w+ .*(?:%s)' % W8, (), True, False),         # .. nor a run in front of it: the home is the state most steps lead back to (review r458 F11)
    ('^.*(?:мир|да|нет|ещё)'.encode(), ('-e', 'utf8'), (0, 17), False),                            # no byte rates: under a quarter of the states have many ways to choices (review r458 F12)
    # the walk's size, both sides of PCREC_WALK_MAX_SWITCHES (48) and PCREC_WALK_MAX_TESTS (256): one more and every choice is a table (review r458 F3)
    (rb'^(?:\d{1,49}[;,])*', (), (0, 48), False), (rb'^(?:\d{1,50}[;,])*', (), (51, 0), False), (rb'^(?:.{1,255}\n)*', (), (0, 0), False), (rb'^(?:.{1,256}\n)*', (), (257, 0), False),
    (b'^.*(?:GET|POST|PUT|DELETE|HEAD|PATCH|TRACE|OPTIONS|CONNECT|SUBSCRIBE|NOTIFY|SEARCH|MKCOL)', (), True, False),      # capitals, no list for the rates, but many
    (b'^.*(?:%s)' % W8, ('-e', 'utf8'), True, False), (b'^[a-z]*(?:%s)$' % W8, ('-e', 'utf8'), True, False),      # no byte rates: by the number of ways
    (b'^.*(?:%s)' % W8, FLAT, True, False), (b'^[a-z]*(?:%s)$' % W8, FLAT, True, False),                             # flat rates answer as none
    ('^.*(?:ошибка|сбой|паника|тревога|запрет|авария|утечка|разрыв)'.encode(), ('-e', 'utf8'), True, False),   # words of two-byte letters
    # words of bytes the rates call rare: none of them is a list for the rates (job 122), but those of two-byte letters are one by the number of ways, half of their states standing inside a letter
    (b'^.*(?:GET|POST|PUT|DELETE|HEAD|PATCH|TRACE|OPTIONS)', (), (0, 30), False), (b'^.*(?:1204|3391|5520|7782|9043|2267|4410|8125)', (), (0, 32), False),
    ('^.*(?:ошибка|сбой|паника|тревога|запрет|авария|утечка|разрыв)'.encode(), (), (36, 38), False), (b'^.*(?:mon|sun|warning|panic|10)$', (), (0, 16), False),
    (b'^.*healthcheck', ('-e', 'utf8'), False, False), (b'(?m)^.*healthcheck', ('-e', 'utf8'), False, False),        # many ways, those of `.` above 0x7F: no list
    (b'(?m)^(?:.*&.*ERROR.*&~.*(?:retry|timeout).*)$', ('-e', 'utf8'), False, False),
    (b'^(?:.*&.*ERROR.*&~.*healthcheck.*)$', (), False, False),                                    # a filter over lines: few hard states in the walk
    (b'^(?:.*&.*ERROR.*&~.*(?:retry|timeout).*)$', (), False, False),
    (b'^(?:kern|user|mail|daemon)\\.(?:emerg|alert|crit|err|warning|notice)', (), False, False),
    # each number of `spread` and what it counts: another least number of ways, another largest share, the staying bytes or the ways that end left out or counted in, all move one of these (review r457 F7)
    (rb'^[a-z]*(?:in|10|error|warning|POST|to|of)[xyz]', (), (17, 0), False), (rb'(?m)^.*(?:end|_a|jul|mon|warning)$', (), (15, 1), False), (rb'^.*(?:x9|sun|to)', (), (0, 6), False),
    (rb'(?m)^.*(?:jul|panic|mon|GET|id)$', (), (0, 14), False), (rb'^[a-z ]*(?:jul|x9|beta|GET|_a)', (), (0, 8), False),
    (rb'^[^,]*$', (), False, True), (rb'^\s*$\n', (), False, True), (rb'(?s)^x(?:(.))*$', (), False, True),    # no way on
    (rb'^(?:[ \n]+(?:$|;))*$', (), False, True), (rb'^(?:[0-9\n]+(?:$|[a-z]))*$', (), False, False),     # one way on, the newline more and less than a fifth of it
    (rb'^(?:[ \n]+(?:$|;))*$', ('-e', 'utf8'), False, False), (rb'^(?:[ \n]+(?:$|;))*$', FLAT, False, False), (rb'^\s*$\n', FLAT, False, True), (rb'^\s*$\n', ('-e', 'utf8'), False, True),      # no byte rates: only where there is no way on
    (rb'^(?:[ \n]|hx|uy|mz|gv)*$', (), False, False),                                              # two ways on and more
    (rb'^(?:a|(\n))*$', (), False, True)]                                                         # the walker has the loop; the group's walk writes at each newline
# gcc 14 to 16 did not end at -O2 on these where the steps are switches and `last` begins as -1 (K294). Either cure alone is enough for them: the table, their form here, and the other start value.
HANGS = [rb'^.*?(?:error|warning|fatal|panic|timeout|refused)\z|^(?:failed)', rb'^.*?(?:ju|en|DELETE|warning|z9)\z|^(?:failed)']
FORMS += [(p, levers, True, False) for p in HANGS for levers in ((), ('-e', 'utf8'), FLAT)]
# On switches, and with a start value of -1 (K294) 4.6 to 8.9 s under gcc 15.2, 6.5 to 12.7 s under gcc-14; with the position past the text 0.1 s (the worst of job 130's 44,958 patterns, R-10)
FORMS += [(rb'^[a-z]*(?i:refused|timeout|abort|error|jan)\b|^(?:warning)', (), False, False), (rb'^[a-z]*(?i:jul|eega|refused|bar|POST)$|^(?:POST|failed)', ('-e', 'utf8'), False, False)]
# 299 steps as switches take gcc 14 and 15 11 s whatever the start value, as tables 0.4 s (review r458 F3)
FORMS += [(rb'^(?:\d{1,300}[;,])*', levers, True, False) for levers in ((), ('-e', 'utf8'))]
# so many seconds of CPU a compile may take here, far over what each of them needs and under what the worst of them take without their cure (review r458 F13)
SECONDS = {'GENCPU': '2'}
LIMITED = ['bash', '-c', '. "$0" 2>/dev/null; gen_cc "$@"; rc=$?; printf %s "$GEN_CC_LOG" >&2; exit $rc', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'gen_timeout.sh')]
for p, levers, table, back in FORMS:
    text, _ = write(p, *levers)
    tables, switches, backs = len(re.findall(TABLE, text)), len(re.findall(rb'switch \(', text)), len(re.findall(BACK, text))
    f = os.path.join(WORK, 'form.c')
    with open(f, 'wb') as o:
        o.write(text)
    g = subprocess.run(LIMITED + [p.decode()] + shlex.split(os.environ.get('CC') or 'gcc') + ['-O2', '-std=gnu11', '-Wall', '-Wextra', '-Werror', '-c', '-o', f + '.o', f], capture_output=True, text=True, env={**os.environ, **SECONDS})
    right = (tables, switches) == table if isinstance(table, tuple) else tables > 20 and switches * 4 < tables if table else not tables
    say(right and bool(backs) == back and not g.returncode,
        'the form of %s %s: %d steps by a table, %d by a switch, %d loops that hold the newline%s' % (p.decode(), ' '.join(levers), tables, switches, backs, '; gcc: ' + g.stderr[:300] if g.returncode else ''))
# Review r458 F1: three DFAs of 2,700 and 2,880 states that were over the limit on code with `switch`es of three and four ways, and left the DFA, or the third, whose `&` has no other engine, was
# refused. They are built, and answer as `re` does; the texts are drawn over a few letters, half of them around a word. -O0, for -O2 takes gcc 10 s and more here, as it did before.
# The third is built only where the compile for one start at a time, which holds that walk, fits too (limits.md 8.4¶1f); inside an operand of `&` `^` is the start of the match (pattern_language.md 7.13), so both calls are asked from everywhere.
THREE, FOUR = rb'(?:(?:a|b)*a(?:a|b){10}c|d(?:a|b)*a(?:a|b){8}c|e(?:a|b)*a(?:a|b){7}c|f(?:a|b)*a(?:a|b){5}c)', rb'(?:[a-c]*(?:a[a-c]{6}w|b[a-c]{6}x)|h(?:a|b)*a(?:a|b){8}c)'
three, four, word = re.compile(THREE), re.compile(FOUR), re.compile(rb'(?s).*ab{7}ab.*')


def at_with(t, s):    # the third pattern at s; an end of `three` is the one `c` in reach
    m = three.match(t, s)
    return m.end() if m and not word.fullmatch(t, s, m.end()) else 1 if not s and t[:1] == b'x' else None


class Ctx(ctypes.Structure):
    _fields_ = [('subject', ctypes.c_char_p), ('length', ctypes.c_size_t), ('pos', ctypes.c_size_t), ('rest', ctypes.c_size_t * 16)]


rnd = random.Random(458)
for p, at, every, heads, ends in ((b'^' + THREE, lambda t, s: (m := three.match(t, s)) and m.end(), False, 'def', 'c'), (b'^' + FOUR, lambda t, s: (m := four.match(t, s)) and m.end(), False, 'h', 'cwx'),
                                  (b'(?:^%s&~.*ab{7}ab.*)|^x' % THREE, at_with, True, 'defx', 'c')):
    text, _ = write(p, '--features', 'all,bool-ops')
    f = os.path.join(WORK, 'three.%d' % len(p))
    with open(f + '.c', 'wb') as o:
        o.write(text)
    g = subprocess.run(shlex.split(os.environ.get('CC') or 'gcc') + ['-O0', '-std=gnu11', '-w', '-shared', '-fPIC', '-o', f + '.so', f + '.c'], capture_output=True, text=True, timeout=120)
    if g.returncode or not text:
        say(False, 'the DFA of %s is not built: %s' % (p.decode(), g.stderr[:300]))
        continue
    so = ctypes.CDLL(f + '.so')
    so.rx_search.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p]
    so.rx_match.restype = ctypes.c_ssize_t
    span, hits, wrong = (ctypes.c_ssize_t * 2)(), 0, []
    for _ in range(4000):
        t = (rnd.choice(['', rnd.choice(heads)]) + ''.join(rnd.choice('ab') for _ in range(rnd.randint(0, 20))) + rnd.choice(['', 'abbbbbbbab', 'abbbbbbbab']) +
             ''.join(rnd.choice('ab' if 'w' not in ends else 'abc') for _ in range(rnd.randint(5, 14))) + rnd.choice(ends + 'a\n') + rnd.choice(['', 'c', '\n'])).encode()
        here = {s: at(t, s) for s in (range(len(t) + 1) if every else (0,))}
        first = next((s for s in here if here[s] is not None), None)
        found = so.rx_search(t, len(t), 0, span) > 0
        hits += first is not None
        if found != (first is not None) or found and (span[0], span[1]) != (first, here[first]):
            wrong.append((t, tuple(span) if found else None))
        for s in here:
            n = so.rx_match(ctypes.byref(Ctx(t, len(t), s)))
            if n != (-1 if here[s] is None else here[s] - s):
                wrong.append((t, s, n))
    say(not wrong and hits > 200 and b'#define RX_ENGINE "dfa"' in text, 'a DFA near the limit on code is one, and answers 4000 texts as `re` does, %d of them matches: %s%s' % (hits, p.decode(), ''.join('; wrong: %r' % (x,) for x in wrong[:3])))
# What `last` holds where no end was passed: a position past the text from PCREC_WALK_MANY_SWITCHES (12) states on that jump by a `switch`, -1 below; the test has to fit the value.
for p, levers, past in ((rb'^(?:\d{1,13}[;,])*', (), True), (rb'^(?:\d{1,12}[;,])*', (), False), ('^.*(?:ошибка|сбой|отказ|паника|тревога)$'.encode(), ('-e', 'utf8'), True), (b'^.*(?:%s)' % W8, (), False)):
    text, _ = write(p, *levers)
    say((b'last = subject_length + 1;' in text, b'(last <= subject_length, 0)' in text, b'last = (size_t)-1;' in text, b'(last != (size_t)-1, 0)' in text) == (past, past, not past, not past),
        '%s: no end passed is %s, with %d switches' % (p.decode(), 'a position past the text' if past else '-1', len(re.findall(rb'switch \(', text))))
# A start that enters a list of words in a state that only jumps does it by the label's address (`enters_by_address`): a `goto` there cost a `jmp` a byte that stays.
ENTRY = re.compile(rb'goto \*\(at == \w+ \? &&\w+ : &&s\d+\);')
for p, want in ((b'^.*(?:%s)' % W8, 1), (b'^[a-z]*(?:%s)$' % W8, 1), (rb'^[a-z]*(?:(?:%s)\n)*$' % W8, 0), (b'^.*(?:error|warning|fatal)', 0)):    # the third may match at the text's end, which writes; the fourth has no table
    n = len(ENTRY.findall(write(p)[0]))
    say(n == want, 'the start of %s enters its state by an address %d times, %d expected' % (p.decode(), n, want))
# The walk that finds groups has registers that nobody reads before a write. Where it jumps by a table gcc does not see that and would warn, so they begin with 0 there; elsewhere with nothing.
for p, first in ((b'^.*(%s)' % W8, b' = 0'), (rb'(x+)(?:(a)|(b)|(c))', b'')):
    text, _ = write(p, '--engine=dfa'); regs = re.findall(rb'\n    ptrdiff_t r\d+( = \d+)?;', text)
    say(len(regs) > 0 and set(regs) == {first}, 'the %d registers of %s begin with %s' % (len(regs), p.decode(), first.decode()[3:] or 'nothing') + ('' if set(regs) == {first} else ': %r' % regs))
# The range: a list of 300 words is a DFA by default, with byte rates and without (main before the one writer: 441 and 355 words; without row `table`: 160 and 120).
rnd, words = random.Random(7), set()
while len(words) < 300:
    words.add(''.join(rnd.choice('abcdefghiklmnoprstuvwxyz') for _ in range(rnd.randint(4, 9))))
for enc in ('byte', 'utf8'):
    x = subprocess.run([HARNESS, '--features', 'all', '-p', 'rx', '-o', '-', '-e', enc, '--pattern', '^.*(?:%s)' % '|'.join(sorted(words))], capture_output=True, timeout=120)
    engine = re.search(rb'#define RX_ENGINE "(\w+)"', x.stdout)
    say(not x.returncode and engine and engine[1] == b'dfa', 'a list of 300 words is a DFA under -e %s%s' % (enc, '' if engine and engine[1] == b'dfa' else ': ' + (engine[1].decode() if engine else x.stderr.decode()[:200])))
sys.exit(fails != 0)

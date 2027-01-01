#!/usr/bin/env python3
"""tests/core/state_code_check.py BINARY WORKDIR -- the machines state_code_check.c describes by hand, as the one writer of a
DFA written as code (src/gen/state_code.c) writes them, compiled with -Wall -Wextra -Werror and asked every text of up to six of
`a b , \\n x`; the judge is python's `re`. Then the broken records, each to be refused. Prints PASS:/FAIL: lines; exit 1 on a FAIL.
Env: CC (default gcc)."""
import collections
import ctypes
import itertools
import os
import re
import shlex
import subprocess
import sys

BIN, WORK = sys.argv[1:3]
# the machine's pattern, and the group whose end it keeps in r0 (0: none)
PATTERNS = {'groups': (rb'\A([ab]+),([ab]+)$', 1), 'ends': (rb'\Aab?', 0), 'behind': (rb'\Aa+(?!\Z)', 0), 'follows': (rb'\Aa(?=\Z|,)', 0),
            'atend': (rb'(?s)\A.{0,2}\Z', 0), 'before': (rb'(?s)\A.{0,2}(?=.)', 0), 'marked': (rb'(?s)\A()....', 1), 'firstway': (rb'\Ab', 0),
            'waywrites': (rb'(?s)\A(?=.)', 0), 'whole': (rb'(?s)\Aa.*', 0), 'notlast': (rb'\Aa(?!\n?\Z)', 0), 'lastline': (rb'\A[^,a]*$\n', 0)}
# machines over a range that ends before the text does: where the walk of [ab]* says it ended, by the rest behind the range
RANGES = {'rangeway': lambda n, rest: n if not rest else n - 2 if rest[:1] == b',' else n - 1 if rest[:1] == b'\n' else -1,
          'rangenl': lambda n, rest: n - 1 if rest == b'\n' else n}
MACHINES, BROKEN = 15, 34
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
for name, right in RANGES.items():
    wrong, said = [], collections.Counter()
    for t in TEXTS:
        for end in range(len(t) + 1):
            want = right(end, t[end:]) if not t[:end].strip(b'ab') else -1
            said[want - end if want >= 0 else 'no'] += 1
            if ask(name, t, end=end)[0] != want:
                wrong.append((t, end, want))
    say(not wrong and min(said.values()) > 50 and len(said) > 2, 'machine %s says how the walk ends by what stands behind its range (%s)%s'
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
r = subprocess.run([BIN, 'refuse'], capture_output=True, text=True, timeout=60)
lines = [x for x in r.stdout.splitlines() if x.startswith(('PASS: ', 'FAIL: '))]
for x in lines:
    say(x.startswith('PASS: '), x[6:])
if r.returncode or len(lines) != MACHINES + BROKEN:
    say(False, 'the broken records: exit %d, %d answers, %d expected' % (r.returncode, len(lines), MACHINES + BROKEN))
sys.exit(fails != 0)

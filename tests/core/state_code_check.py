#!/usr/bin/env python3
"""tests/core/state_code_check.py BINARY WORKDIR -- the machines state_code_check.c describes by hand, as the one writer of a
DFA written as code (src/gen/state_code.c) writes them, compiled with -Wall -Wextra -Werror and asked every text of up to six of
`a b , \\n x`; the judge is python's `re`. Then the broken records, each to be refused. Prints PASS:/FAIL: lines; exit 1 on a FAIL.
Env: CC (default gcc)."""
import ctypes
import itertools
import os
import re
import shlex
import subprocess
import sys

BIN, WORK = sys.argv[1:3]
# the machine's pattern, the group whose end it keeps in r0, and whether only a walk from 0 can match
PATTERNS = {'groups': (rb'\A([ab]+),([ab]+)$', 1), 'ends': (rb'\Aab?', 0), 'behind': (rb'\Aa+(?!\Z)', 0), 'follows': (rb'\Aa(?=\Z|,)', 0)}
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


def ask(name, text, start=0, begin=0):
    f = getattr(so, name)
    f.restype = ctypes.c_long
    f.argtypes = [ctypes.c_char_p, ctypes.c_long, ctypes.c_long, ctypes.c_long, ctypes.POINTER(ctypes.c_long)]
    group = ctypes.c_long(-7)
    return f(text, len(text), start, begin, ctypes.byref(group)), group.value


for name, (pattern, keep) in PATTERNS.items():
    p, wrong, hits = re.compile(pattern), [], 0
    for t in TEXTS:
        m, (last, r0) = p.match(t), ask(name, t)
        hits += m is not None
        if last != (m.end() if m else -1) or (m and keep and r0 != m.end(keep)):
            wrong.append((t, last, r0))
    say(not wrong and hits > 100, 'machine %s answers %d texts as %s does, %d of them matches%s'
        % (name, len(TEXTS), pattern.decode(), hits, ''.join('; wrong: %r gives %d, r0 %d' % w for w in wrong[:3])))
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
if r.returncode or len(lines) != 14:
    say(False, 'the broken records: exit %d, %d answers, 14 expected' % (r.returncode, len(lines)))
sys.exit(fails != 0)

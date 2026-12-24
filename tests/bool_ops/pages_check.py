#!/usr/bin/env python3
"""tests/bool_ops/pages_check.py [ROOT] -- the public pages of module `bool-ops` against tests/bool_ops/pages.rxt.

pages.rxt holds libpcre2's answers and the corpus runs it, but nothing in it reads a page. This reads the pages: every row
of the example table of docs/spec/pattern_language.md 7.13p2a must be a `pattern` of pages.rxt with that row's subject and
span as an `m` line, and every pattern fence of docs/guide/matching-two-conditions.md must be a `pattern` of it. Both
populations are pinned. A fence with no language is a pattern; an `sh` fence is a command; any other kind is red.
Prints `PASS:` / `FAIL:` lines. A new page example is a new row of pages_gen.py and a moved pin here."""
import os, re, sys

TABLE_ROWS, GUIDE_FENCES = 12, 9
root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def read(name):
    with open(os.path.join(root, name), encoding='utf-8') as f:
        return f.read()


def verdict(good, what):
    print('%s: pages: %s' % ('PASS' if good else 'FAIL', what))


blocks, here = {}, None
for line in read('tests/bool_ops/pages.rxt').splitlines():
    if line.startswith('pattern '):
        here = blocks.setdefault(line[len('pattern '):], set())
    elif here is not None:
        here.add(line)

section = read('docs/spec/pattern_language.md').partition('<a id="s7-13-p2a"></a>')[2].partition('<a id="')[0]
rows = [l for l in section.splitlines() if l.startswith('| `')]
for row in rows:
    cells = [c.strip() for c in re.split(r'(?<!\\)\|', row)[1:4]]
    span = re.fullmatch(r'`\[(\d+), (\d+)\)`', cells[2]) if len(cells) == 3 else None
    if not span:
        verdict(False, 'spec table row not read: %s' % row)
        continue
    pattern, subject = cells[0].strip('`').replace('\\|', '|'), cells[1].strip('`')
    want = 'm "%s" %s %s' % (subject.replace('"', '\\"'), span[1], span[2])
    verdict(want in blocks.get(pattern, ()), 'spec table: pattern %s with `%s`' % (pattern, want))
verdict(len(rows) == TABLE_ROWS, 'spec table rows: %d, pinned %d' % (len(rows), TABLE_ROWS))

fences = re.findall(r'^```(\S*)\n(.*?)^```$', read('docs/guide/matching-two-conditions.md'), re.M | re.S)
patterns = [body.rstrip('\n') for kind, body in fences if kind != 'sh']
for kind, body in fences:
    if kind not in ('', 'sh'):
        verdict(False, 'guide: a fence of unknown kind `%s`' % kind)
for pattern in patterns:
    verdict(pattern in blocks, 'guide fence: %s' % pattern)
verdict(len(patterns) == GUIDE_FENCES, 'guide pattern fences: %d, pinned %d' % (len(patterns), GUIDE_FENCES))

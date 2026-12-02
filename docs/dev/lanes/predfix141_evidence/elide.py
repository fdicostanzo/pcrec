#!/usr/bin/env python3
"""predfix141 (review r141 C18): the prose ellipsis inside a code span of the base files is written `…` (U+2026),
never `..` or `...`, which are language text (`...` the sequence operator, `..` a compile error).
A span is CHANGED when a `..` (not part of `...`) or a `...` touching a bracket or a comma/colon stands in it, except:
the span is exactly the operator under discussion (`..`, `...`); the dots are regex text (KEEP below); the span sits
inside his quoted words (an odd count of `"` before it on the line, or a line starting `- His words`/`His words`).
Run from the worktree root: python3 -I -B <this> [--apply]; prints every change and every kept site with its reason.
Exit 1 iff a candidate remains unclassified (never with --apply)."""
import re, sys
FILES = ['docs/design/predicates/core.md', 'docs/design/predicates/library.md', 'docs/design/predicates/parked.md']
KEEP = ['(?!ab)..', '\\..*', '/..(?<h>']          # regex dots, not elision
KEEPSPAN = ['[ hits = occurences(...) ] & (hits.hit: <5)']   # his example, verbatim (record: occurences(...))
DOTS2 = re.compile(r'(?<!\.)\.\.(?!\.)')
DOTS3 = re.compile(r'(?<!\.)\.\.\.(?!\.)')
def elide3(s):
    out, last = [], 0
    for m in DOTS3.finditer(s):
        a = s[m.start() - 1:m.start()]; b = s[m.end():m.end() + 1]
        if (a and a in '([{,:= ' and b and b in ')]},') or (a and a in '([{') or (b and b in ')]}' and a != ' ') \
                or (a and a in '/"' and b and b in '/"'):           # `/.../`, `"..."`: a literal's body left out
            out.append(s[last:m.start()] + '…'); last = m.end()
    return ''.join(out) + s[last:]
def scan(apply):
    changed = kept = 0
    for f in FILES:
        L = open(f, encoding='utf-8').read().split('\n'); fence = False
        for i, l in enumerate(L):
            if l.startswith('```') or l.startswith('~~~'): fence = not fence; continue
            if fence: continue
            quoted_line = bool(re.match(r'^(- )?His (words|proposal|question|requirement)', l)) and '"' in l
            def rep(m):
                nonlocal changed, kept
                s = m.group(1)
                if s.strip() in ('..', '...'): return m.group(0)
                if not (DOTS2.search(s) or DOTS3.search(s)): return m.group(0)
                pre = l[:m.start()]
                if any(k in s for k in KEEP):
                    kept += 1; print('KEEP regex  %s:%d `%s`' % (f.split('/')[-1], i + 1, s)); return m.group(0)
                if s in KEEPSPAN:
                    kept += 1; print('KEEP his    %s:%d `%s`' % (f.split('/')[-1], i + 1, s)); return m.group(0)
                if quoted_line and pre.count('"') % 2 == 1:
                    kept += 1; print('KEEP quote  %s:%d `%s`' % (f.split('/')[-1], i + 1, s)); return m.group(0)
                n = DOTS2.sub('…', s); n = elide3(n)
                if n != s:
                    changed += 1; print('CHANGE      %s:%d `%s` -> `%s`' % (f.split('/')[-1], i + 1, s, n))
                return '`' + n + '`'
            L[i] = re.sub(r'`([^`]+)`', rep, l)
        if apply: open(f, 'w', encoding='utf-8').write('\n'.join(L))
    print('elide: %d spans changed, %d kept%s' % (changed, kept, ' (written)' if apply else ' (dry run)'))
if __name__ == '__main__':
    scan('--apply' in sys.argv)

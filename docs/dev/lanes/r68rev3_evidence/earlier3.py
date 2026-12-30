"""r68rev3: the census of EVERY earlier list, widened (review r428 re-check COORD-R1), a checked census, never a hand list.

Rev 2's earlier.py read only `.tsv` fields, `.py` literals and `.md` backtick spans under docs/dev/lanes/ and
tests/memfn/timing/ (plus three branch lists), and missed three judged rows: `[^\n]{24}` (a review's meas.md),
`[a-z0-9]{18}` (loopmend_evidence/cand.txt) and `[0-9a-f]{12}` (memfn/docs/ideas.md, requests.md). Rev 3 keeps all of
rev 2's sources and adds:
  (1) FIELDS, every file of every extension under docs/ (reviews, spec, design, measurements included), memfn/docs/
      and tests/memfn/ (text files: no NUL in the first 8 KB; under 50 MB): each TAB field of each line, each backtick
      span, each string literal of a `.py`, and each whitespace token that holds a pattern character (`[`, `\\`, `{`,
      `(`, `.`);
  (2) the branch-only lists of the lanes running now: every file R-67's build (lane/memfn-r67) adds or changes against
      origin/main under docs/ and tests/ (its census populations, r67u1's included), read by `git show`;
  (3) rev 2's own population (r68rev2_evidence/r68_pop.tsv): rev 2's critics compiled it, so it is an EARLIER list now;
  (4) a SUBSTRING match beside the field match: `has(pattern)` is true if the pattern, in any of its written forms (as
      is, every backslash doubled, unicode-escaped), occurs anywhere in any of those files' text. gen_pop3.py asks it of
      every row it takes, so a pattern quoted inside a sentence, a table cell or a code line is seen too.
Excluded: this lane's own outputs (r68rev3_evidence/ files the generator writes; a re-run reproduces them).

Library: Census(tree) with .S (strings), .by ({source: count}), .has(pattern), check() (fails if a named source gives
nothing, or a pattern r428 and its re-check showed seen is not seen by BOTH the field and the substring match).
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'r68rev2_evidence'))
import earlier as E2  # noqa: E402

ROOTS = ['docs', 'memfn/docs', 'tests/memfn']
R67_BUILD = os.environ.get('R68_R67_REF', 'lane/memfn-r67')  # COORD-5: pin a commit with the run (the rows did not move when both refs moved)
MAIN_REF = os.environ.get('R68_MAIN_REF', 'origin/main')
SELF = {'docs/dev/lanes/r68rev3_evidence/r68a_pop.tsv', 'docs/dev/lanes/r68rev3_evidence/gen_pop3_out.txt'}
# COORD-1 (r428 re-check 2): every later lane's committed COPY of the generator's output is the generator's own output
# too, or a re-run at the freeze takes all 96 frozen rows as seen. By name, in any lane's evidence directory.
COPY = re.compile(r'^docs/dev/lanes/r68[a-z0-9]*_evidence/(r68a_pop[^/]*\.tsv|gen_pop3_out[^/]*\.txt)$')


def is_self(rel):
    return rel in SELF or bool(COPY.match(rel))

TOKCH = re.compile(r'[\[\\{(.]')
MAXF = 50 * 1024 * 1024


def text_of(p):
    try:
        if os.path.getsize(p) > MAXF: return None
        b = open(p, 'rb').read()
    except OSError:
        return None
    return None if b'\x00' in b[:8192] else b.decode('latin-1')


def strings_of(name, t):
    out = []
    if name.endswith('.py'): out += list(E2.py_strings(t))
    out += E2.TICK.findall(t)
    for l in t.splitlines():
        if '\t' in l: out += l.split('\t')
        out += [w for w in l.split() if TOKCH.search(w) and len(w) < 200]
    return out


def written(p):
    return {p, p.replace('\\', '\\\\'), p.encode('unicode_escape').decode('latin-1')}


class Census:
    def __init__(self, tree):
        E2.SELF = 'docs/dev/lanes/r68rev3_evidence/r68a_pop.tsv'  # rev 2's file is read now; rev 3's own is not
        E2.EXTRA_SELF = is_self
        self.S, self.by = E2.seen(tree)
        self.texts = []

        def add(src, strings, text):
            n = 0
            for s in strings:
                for f in E2.forms(s): self.S.add(f); n += 1
            self.by[src] = self.by.get(src, 0) + n
            self.texts.append(text)

        for root in ROOTS:
            for d, _, fs in os.walk(os.path.join(tree, root)):
                for f in fs:
                    p = os.path.join(d, f); rel = os.path.relpath(p, tree)
                    if is_self(rel): continue
                    t = text_of(p)
                    if t is None: continue
                    add('fields:' + root, strings_of(f, t), t)
        r2 = os.path.join(tree, 'docs/dev/lanes/r68rev2_evidence/r68_pop.tsv')
        t = open(r2, encoding='latin-1').read()
        add('r68rev2 population', [l.split('\t')[-1] for l in t.splitlines()], t)
        names = E2.git(tree, 'diff', '--name-only', MAIN_REF + '...' + R67_BUILD, '--', 'docs', 'tests').split()
        for f in names:
            t = E2.git(tree, 'show', '%s:%s' % (R67_BUILD, f))
            if t: add('branch:' + R67_BUILD, strings_of(f, t), t)
        self.blob = '\n\x00\n'.join(self.texts)

    def has(self, pat):
        return any(w in self.blob for w in written(pat))

    NAMED = ['fields:docs', 'fields:memfn/docs', 'fields:tests/memfn', 'r68rev2 population', 'branch:' + R67_BUILD]
    # r428's MUST list (rev 2) and the re-check's three (COORD-R1), seen by BOTH matches
    MUST = E2.MUST + [r'[^\n]{24}', r'[a-z0-9]{18}', r'[0-9a-f]{12}']

    def check(self):
        E2.check(self.S, self.by)
        miss = [n for n in self.NAMED if not self.by.get(n)]
        gone = [m for m in self.MUST if m not in self.S or not self.has(m)]
        if miss or gone:
            raise SystemExit('earlier-list census FAILED: sources with nothing %s, patterns not seen %s' % (miss, gone))


if __name__ == '__main__':
    c = Census(sys.argv[1]); c.check()
    print('census strings', len(c.S), 'text', len(c.blob), 'bytes;', ', '.join('%s %d' % kv for kv in sorted(c.by.items())
                                                                              if not kv[0].endswith('_evidence'))[:2000])

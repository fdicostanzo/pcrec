"""r68rev2: the census of EVERY earlier list (RULE-1/RULE-2), a checked grep, never a hand list.

A string is "seen" if it is any of:
  (1) any TAB field of any line of any `.tsv` under docs/dev/lanes/ (every lane's evidence, job 588's s3_evidence and
      s3_job_* included) and tests/memfn/timing/;
  (2) any string literal of any `.py` under docs/dev/lanes/ (pick_esh_588.py's HAND and FORCED lists, kern.py's classes,
      every generator's own constants);
  (3) any `backtick span` of any `.md` under docs/dev/lanes/ (losswhy's, capnight's cure and every report's named
      patterns) and of review r428's files (lane/memfn-r64, the critics' witnesses);
  (4) the lists that live on branches only: lane/u2time-x86's u2time_pop.tsv and R-67's frozen list lane/r67list
      (c36d60faf: every file of docs/dev/lanes/r67list_evidence/, fresh3.tsv among them), read by `git show`.
Over-inclusion is harmless (a seen string that is no pattern excludes nothing); a missed list is the failure RULE-1
found, so the CHECK below names every source the review named and fails if one contributes nothing.

Library: seen(TREE) -> (set of strings, {source: count}); check(seen) raises on a missing named source.
"""
import ast, os, re, subprocess

R67 = 'c36d60faf'
R428 = 'lane/memfn-r64'
R428_DIR = 'docs/dev/reviews/2026-12-30-r428-memfn-hoplimits-design'
SELF = 'docs/dev/lanes/r68rev2_evidence/r68_pop.tsv'
EXTRA_SELF = None  # a predicate on a repo-relative path: every committed COPY of the generator's output (COORD-1)
TICK = re.compile(r'`([^`\n]{1,200})`')


def forms(v):
    v = v.strip()
    out = {v, v.strip('"'), v.replace('\\\\', '\\')}
    try: out.add(v.encode('latin-1').decode('unicode_escape'))
    except Exception: pass
    out.discard('')
    return out


def git(tree, *a):
    r = subprocess.run(['git', '-C', tree, *a], capture_output=True)
    return r.stdout.decode('latin-1') if r.returncode == 0 else ''


def py_strings(text):
    try: t = ast.parse(text)
    except Exception: return set()
    return {n.value for n in ast.walk(t) if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) < 400}


def seen(tree):
    S, by = set(), {}

    def add(src, strings):
        n = 0
        for s in strings:
            for f in forms(s):
                S.add(f); n += 1
        by[src] = by.get(src, 0) + n

    roots = [os.path.join(tree, 'docs/dev/lanes'), os.path.join(tree, 'tests/memfn/timing')]
    for root in roots:
        for d, _, fs in os.walk(root):
            for f in fs:
                p = os.path.join(d, f)
                rel = os.path.relpath(p, tree)
                src = rel.split('/')[3] if rel.startswith('docs/dev/lanes/') and rel.count('/') > 3 else rel
                if rel == SELF or (EXTRA_SELF and EXTRA_SELF(rel)): continue  # the generator's own output is not an earlier list (a re-run reproduces it)
                if f.endswith('.tsv'):
                    if os.path.getsize(p) > 50 * 1024 * 1024: continue
                    add(src, [x for l in open(p, encoding='latin-1') for x in l.rstrip('\n').split('\t')])
                elif f.endswith('.py'):
                    add(src, py_strings(open(p, encoding='latin-1').read()))
                elif f.endswith('.md'):
                    add(src, TICK.findall(open(p, encoding='latin-1').read()))
    u2 = git(tree, 'show', 'origin/lane/u2time-x86:tests/memfn/timing/u2time_pop.tsv')
    add('u2time_pop.tsv@lane/u2time-x86', [x for l in u2.splitlines() for x in l.split('\t')])
    for f in git(tree, 'ls-tree', '-r', '--name-only', R67, 'docs/dev/lanes/r67list_evidence/').split():
        t = git(tree, 'show', '%s:%s' % (R67, f))
        strings = py_strings(t) if f.endswith('.py') else TICK.findall(t) if f.endswith('.md') else \
            [x for l in t.splitlines() for x in l.split('\t')]
        add('r67list@' + R67, strings)
    for f in git(tree, 'ls-tree', '-r', '--name-only', R428, R428_DIR + '/').split() + [R428_DIR + '.md']:
        add('r428@' + R428, TICK.findall(git(tree, 'show', '%s:%s' % (R428, f))))
    return S, by


# every source review r428 named (RULE-1's list; job 588's rows live in s3_evidence, its job directory holds no
# file in the tree), and four patterns it showed in rev 1's population
NAMED = ['s3_evidence', 'r27b_evidence', 'r66time_evidence', 'walkrun_evidence',
         'losswhy_evidence', 'capnight_evidence', 'loopmend_evidence', 'loopwhy_evidence', 'findwhy_evidence',
         'r68design_evidence', 'u2time_pop.tsv@lane/u2time-x86', 'r67list@' + R67, 'r428@' + R428]
MUST = [r'[0-9a-f]{7}', r'[a-z]{6}', r'[0-9a-f]{8}', r'[a-z]{4}', r'\b(\w\w)\b', r'([^a-z ])']


def check(S, by):
    miss = [n for n in NAMED if not by.get(n)]
    gone = [m for m in MUST if m not in S]
    if miss or gone: raise SystemExit('earlier-list census FAILED: sources with nothing %s, patterns not seen %s' % (miss, gone))

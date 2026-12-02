#!/usr/bin/env python3
"""predfold1202c census: how `math`, `assert`, `json` are spelled in the predicate documents, at a git revision.

Run from the worktree root: python3 -I -B <this dir>/census.py REV [REV2]   (REV a commit, or WORKTREE for the files).
Rows: file, kind, count. Kinds:
  bare-member   `math.x` / `assert.x` / `json.x` not preceded by `pcrec.` (a program or prose use under `{*} := pcrec`)
  pcrec-member  `pcrec.math` / `pcrec.assert` / `pcrec.json` (with or without a member)
  module-line   a piece's `module:` line naming one of them (value printed)
  import-call   `import("math")` / `import("assert")` / `import("json")`
  answer-line   a printed answer line (holds `WHOLE ` or `modes:`) using a bare member; its program text is what
                default-imports' `{*} := pcrec` must cover
"""
import collections, re, subprocess, sys
FILES = ('core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md', 'parked_details.md')
BARE = re.compile(r'(?<![.\w])(math|assert|json)\.[a-z_]+')
PCREC = re.compile(r'\bpcrec\.(math|assert|json)\b')
MOD = re.compile(r'^module: (.*)$', re.M)
IMP = re.compile(r'import\("(math|assert|json)"\)')
def text(rev, f):
    p = 'docs/design/predicates/' + f
    if rev == 'WORKTREE': return open(p, encoding='utf-8').read()
    return subprocess.run(['git', 'show', '%s:%s' % (rev, p)], capture_output=True, text=True, check=True).stdout
def census(rev):
    rows = collections.OrderedDict()
    for f in FILES:
        t = text(rev, f)
        rows[(f, 'bare-member')] = len(BARE.findall(t))
        rows[(f, 'pcrec-member')] = len(PCREC.findall(t))
        for m in MOD.findall(t):
            if re.search(r'\b(math|assert|json)\b', m): rows[(f, 'module-line ' + m)] = rows.get((f, 'module-line ' + m), 0) + 1
        rows[(f, 'import-call')] = len(IMP.findall(t))
        rows[(f, 'answer-line')] = sum(1 for l in t.split('\n') if ('WHOLE ' in l or 'modes:' in l) and BARE.search(l))
    return rows
if __name__ == '__main__':
    revs = sys.argv[1:] or ['WORKTREE']
    cs = [census(r) for r in revs]
    keys = list(dict.fromkeys(k for c in cs for k in c))
    print('file\tkind\t' + '\t'.join(revs))
    for k in keys: print('%s\t%s\t%s' % (k[0], k[1], '\t'.join(str(c.get(k, 0)) for c in cs)))

#!/usr/bin/env python3
"""predfold1202d census: how `eval` is spelled in the predicate documents, at a git revision.

Run from the worktree root: python3 -I -B <this dir>/census.py REV [REV2]   (REV a commit, or WORKTREE for the files).
Rows: file, kind, count. Kinds:
  bare-eval     the word `eval` not preceded by `pcrec.` (a name, a module or a prose mention)
  pcrec-eval    `pcrec.eval`
  module-line   a piece's `module:` line naming `eval` (value printed)
  own-module    the phrase "`eval` its own module" (the library header's home statement before the move)
  import-call   `import("eval")`
  answer-line   a printed answer line (holds `WHOLE ` or `modes:`) naming `eval` (none: no printed program calls it)
"""
import collections, re, subprocess, sys
FILES = ('core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md', 'parked_details.md')
BARE = re.compile(r'(?<!pcrec\.)\beval\b')
PCREC = re.compile(r'\bpcrec\.eval\b')
MOD = re.compile(r'^module: (.*)$', re.M)
def text(rev, f):
    p = 'docs/design/predicates/' + f
    if rev == 'WORKTREE': return open(p, encoding='utf-8').read()
    return subprocess.run(['git', 'show', '%s:%s' % (rev, p)], capture_output=True, text=True, check=True).stdout
def census(rev):
    rows = collections.OrderedDict()
    for f in FILES:
        t = text(rev, f)
        rows[(f, 'bare-eval')] = len(BARE.findall(t))
        rows[(f, 'pcrec-eval')] = len(PCREC.findall(t))
        for m in MOD.findall(t):
            if re.search(r'\beval\b', m): rows[(f, 'module-line ' + m)] = rows.get((f, 'module-line ' + m), 0) + 1
        rows[(f, 'own-module')] = len(re.findall(r'`eval` its own module', t))
        rows[(f, 'import-call')] = len(re.findall(r'import\("eval"\)', t))
        rows[(f, 'answer-line')] = sum(1 for l in t.split('\n') if ('WHOLE ' in l or 'modes:' in l) and re.search(r'\beval\b', l))
    return rows
if __name__ == '__main__':
    revs = sys.argv[1:] or ['WORKTREE']
    cs = [census(r) for r in revs]
    keys = list(dict.fromkeys(k for c in cs for k in c))
    print('file\tkind\t' + '\t'.join(revs))
    for k in keys: print('%s\t%s\t%s' % (k[0], k[1], '\t'.join(str(c.get(k, 0)) for c in cs)))

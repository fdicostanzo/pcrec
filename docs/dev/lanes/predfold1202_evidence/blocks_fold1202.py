#!/usr/bin/env python3
"""blocks_fold1202.py -- lane predfold1202: carry building_blocks.md's data (predfix141_evidence/blocks/, never edited
there) through vm-switch-in-set-one, the VM-verdict OBSERVATION and default-imports, into ./blocks/ beside a verbatim
copy of its blocks_check.py; and apply the matching building_blocks.md edits. Every edit asserts it hit once. Run once
from the worktree root: python3 -I -B <this file>; then python3 -I -B <this dir>/blocks/blocks_check.py --root ."""
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'predfix141_evidence', 'blocks')
OUT = os.path.join(HERE, 'blocks'); os.makedirs(OUT, exist_ok=True)
for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copyfile(os.path.join(SRC, f), os.path.join(OUT, f))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(SRC, 'blocks.tsv'), encoding='utf-8')]
C = {h: i for i, h in enumerate(rows[0])}; byid = {r[1]: r for r in rows[1:]}
def subf(bid, col, old, new):
    v = byid[bid][C[col]]; assert v.count(old) == 1, (bid, col, old); byid[bid][C[col]] = v.replace(old, new)
def app(bid, col, s): byid[bid][C[col]] += s
VERDICT = '; may need the VM: the build decides on the written program (the OBSERVATION of 2026-12-01: the VM need is a compile verdict, never a feature list)'
subf('vm-engine', 'reason', "(the manager's reading (1))", "(the manager's reading (1), CONFIRMED by vm-switch-in-set-one, RULED 2026-12-01)")
app('state-cap-behaviour', 'reason', "; vm-switch-in-set-one, RULED 2026-12-01: the `vm` switch is in set 1, turning it on a compile error requiring the VM unit until it lands, the default VM not allowed; the VM need is the compile verdict on the written program, never a feature list (`/(\\w)\\1/` expands in ASCII; `(\\w+)\\1` never a DFA)")
for b in ('match-time-read', 'atomic-with-conditions', 'vm-checker-call'): app(b, 'reason', VERDICT)
subf('module-import', 'status', 'owner: export-choice default-imports tuple-parts; default-set and export are readings',
     'owner: export-choice tuple-parts; default-set ruled (default-imports, RULED 2026-12-01: nothing bare except `pcrec`); export a reading')
open(os.path.join(OUT, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(r) for r in rows) + '\n')

BB = 'docs/dev/pred/building_blocks.md'; t = open(BB, encoding='utf-8').read()
def sub(old, new):
    global t; assert t.count(old) == 1, (t.count(old), old[:80]); t = t.replace(old, new)
sub("count below is that output's.\n",
    "count below is that output's.\n\n"
    "FOLDED by lane predfold1202 (2026-12-01): vm-switch-in-set-one (RULED: the `vm` switch is in set 1, turning it on a\n"
    "compile error requiring the VM unit until it lands; the default \"VM not allowed\" ruled, confirming the manager's\n"
    "reading (1) of vm-scope), his OBSERVATION that needing the VM is a compile verdict on the written program, never a\n"
    "feature list, and default-imports (RULED: nothing bare except `pcrec`). The data is now\n"
    "`docs/dev/lanes/predfold1202_evidence/blocks/` (carried from predfix141's by `../blocks_fold1202.py`, the same\n"
    "checker, its output `blocks_check.out`); no block, edge or category moved.\n")
sub("| match-time-read | `$y` as a one-string rx known at match time |", "| match-time-read | `$y` as a one-string rx known at match time (may need the VM: the build decides) |")
sub("| atomic-with-conditions | a condition inside an atomic part |", "| atomic-with-conditions | a condition inside an atomic part (may need the VM: the build decides) |")
sub("2's VM half and item 10's mechanism by vm-scope and size-policy (2026-12-01);",
    "2's VM half and item 10's mechanism by vm-scope and size-policy (2026-12-01), item 2's set-1 `vm` switch by\nvm-switch-in-set-one (2026-12-01);")
sub("   mode-driver runs the modes over the DFA in set 1 (the manager's reading (1) of vm-scope; the set-1 `vm` switch,\n"
    "   whose engine is then category 2, is a refuse-only switch or a contradiction: asked, vm-switch-in-set-one).\n",
    "   mode-driver runs the modes over the DFA in set 1 (the manager's reading (1) of vm-scope, CONFIRMED by\n"
    "   vm-switch-in-set-one, RULED 2026-12-01: the `vm` switch is in set 1 and turning it on is a compile error\n"
    "   requiring the VM unit until that unit lands; the default, VM not allowed, is ruled). Which written programs need\n"
    "   the VM is the compiler's verdict on each program in its mode, never a feature list (his OBSERVATION, 2026-12-01:\n"
    "   `/(\\w)\\1/` is `aa|bb|…` in ASCII; the copy language `(\\w+)\\1` can never be a DFA): an edge to `vm-engine`\n"
    "   (match-time-read, atomic-with-conditions, vm-checker-call) says the build may need the VM there, and decides.\n")
sub("docs/dev/lanes/predfold1132_report.md, not in the record); export-choice, default-imports (module-import);",
    "docs/dev/lanes/predfold1132_report.md, not in the record); export-choice (module-import; default-imports RULED\n2026-12-01);")
sub("first build judges on the VM is no longer a set-1 question: none, unless the program opts in (vm-checker-call).",
    "first build judges on the VM is no longer a set-1 question: none, unless the program opts in (vm-checker-call);\nwhether a written program needs the VM at all is the compile verdict on it.")
open(BB, 'w', encoding='utf-8').write(t)
print('blocks_fold1202: %d rows written to %s; building_blocks.md edited' % (len(rows) - 1, OUT))

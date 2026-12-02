#!/usr/bin/env python3
"""blocks_fix141.py -- lane predfix141 (review r141 C23): carry building_blocks.md's data through the 2026-12-01 respell
and this lane's fixes. Reads ../predfold1201_evidence/blocks/{blocks.tsv, needs_waivers.tsv} (never edited there:
historical after merge) and writes them into ./blocks/ beside a verbatim copy of its blocks_check.py. Every edit
asserts it hit. Run from the worktree root: python3 -I -B docs/dev/lanes/predfix141_evidence/blocks_fix141.py, then
python3 -I -B docs/dev/lanes/predfix141_evidence/blocks/blocks_check.py --root ."""
import os, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'predfold1201_evidence', 'blocks')
OUT = os.path.join(HERE, 'blocks'); os.makedirs(OUT, exist_ok=True)
shutil.copyfile(os.path.join(SRC, 'blocks_check.py'), os.path.join(OUT, 'blocks_check.py'))
RETAG = {'lib/sets/between': 'lib/sets/range', 'lib/strings/strlen': 'lib/strings/length-of',
         'lib/counting/occurs': 'lib/counting/exactly', 'lib/sets/prefix-in': 'lib/sets/left'}   # r141 C21
def retag(s):
    for a, b in RETAG.items(): s = re.sub(r'(?<![\w/-])' + re.escape(a) + r'(?![\w/-])', b, s)
    return s
rows = [retag(l.rstrip('\n')).split('\t') for l in open(os.path.join(SRC, 'blocks.tsv'), encoding='utf-8')]
hdr = rows[0]; C = {h: i for i, h in enumerate(hdr)}
byid = {r[1]: r for r in rows[1:]}
def setf(bid, col, val): byid[bid][C[col]] = val
def subf(bid, col, old, new):
    v = byid[bid][C[col]]; assert old in v, (bid, col, old); byid[bid][C[col]] = v.replace(old, new)
# respelled names and spellings (one-equals, parentheses-transparent, words-and-strings, one-strictness-control,
# plus-quantifier-or-addition, counting-family-home, naming-pass, zero-width-family-spelling, the marks renamed)
subf('export-visibility', 'reason', '`[(=) = rx]`', '`[{*} = rx]`')
setf('file-options', 'meaning', "`options.on(…)` / `options.off(…)` over the named options: the program options of a file's literals written after it (the weak `i`); strictness is `warn.error(…)`, no option")
subf('file-options', 'pieces', 'lib/builtin/options', 'lib/builtin/options lib/builtin/options/names')
subf('file-options', 'reason', "the mark's `file` value", "the mark's `weak` value")
setf('arithmetic', 'meaning', '`math.add`, `math.sub`, `math.mul`, `math.mod` on decimal numerals; outside the domain, nothing, with a warning where known')
subf('arithmetic', 'pieces', 'core/values/arithmetic', 'core/values/arithmetic lib/math/arithmetic')
subf('group-questions', 'meaning', '`some`, `count`, `occurs`', '`some`, `count`, `exactly`/`at_least`/`at_most`')
subf('module-import', 'meaning', '`(=)`', '`{*}`')
subf('single-value-functions', 'meaning', '`strlen`', '`length_of`')
subf('single-value-functions', 'meaning', '(`left`,', '(`left_of`,')
subf('lib-wrappers', 'meaning', 'startsWith, endsWith', 'starts_with, ends_with')
setf('lib-control', 'meaning', 'The conditional and its test: when')
subf('lib-control', 'pieces', 'lib/control/peek ', '')
subf('lib-control', 'reason', ' (peek is default-imported)', ' (the lookahead is the operator `^A`, lookahead-operator)')
subf('lib-derived', 'meaning', 'between', 'range')
subf('expression-parser', 'pieces', 'core/spellings/placeholders', 'core/spellings/placeholders core/spellings/syntax-summary')
subf('expression-parser', 'pieces', 'core/operators/statements', 'core/operators/statements lib/builtin/return')
rows = [r for r in rows if r[1] != 'lib/structural/sorted']          # merged into lib/structural/sort (naming-pass)
rows.append(['noblock', 'lib/math', 'section heading', 'lib/math', '-', '-', '-', '-', '-', '-'])   # the new section (r141 C20)
open(os.path.join(OUT, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(r) for r in rows) + '\n')
W = [retag(l.rstrip('\n')) for l in open(os.path.join(SRC, 'needs_waivers.tsv'), encoding='utf-8')]
def wsub(old, new):
    hit = [i for i, l in enumerate(W) if old in l]; assert hit, old
    for i in hit: W[i] = W[i].replace(old, new)
wsub("`@options` sets the mark's `file` value", "`options.on(…)` sets the mark's `weak` value")
wsub('(`@warn` selectors)', '(`warn.*` selectors)')
W.append('file-options\twarning-framework\tSHARED\tlib/builtin/options is file-options\' (the flags) and warning-framework\'s (the warning selectors); lib/builtin/options/names (r141 C23: covered by file-options) selects options only, the flag part, which file-options holds')
open(os.path.join(OUT, 'needs_waivers.tsv'), 'w', encoding='utf-8').write('\n'.join(W) + '\n')
print('blocks_fix141: %d rows, %d waivers written to %s' % (len(rows) - 1, len(W), OUT))

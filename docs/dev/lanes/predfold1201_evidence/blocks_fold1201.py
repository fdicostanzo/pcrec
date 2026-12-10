#!/usr/bin/env python3
"""blocks_fold1201.py -- lane predfold1201: re-derive predblocks1's blocks.tsv and needs_waivers.tsv under the
2026-11-30/12-01 rulings (explicit-case-category, zero-in-set-one, effects-capture-category, who-orders-shared,
vm-scope, size-policy, restriction-targets, the case marks renamed). Reads ../predblocks1_evidence/{blocks.tsv,
needs_waivers.tsv} (never edited: historical after merge) and writes them into ./blocks/ beside a verbatim copy of
blocks_check.py. Run from the worktree root: python3 -I docs/dev/lanes/predfold1201_evidence/blocks_fold1201.py,
then python3 -I docs/dev/lanes/predfold1201_evidence/blocks/blocks_check.py --root . ; every edit asserts it hit."""
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'predblocks1_evidence'); OUT = os.path.join(HERE, 'blocks')
os.makedirs(OUT, exist_ok=True)
shutil.copyfile(os.path.join(SRC, 'blocks_check.py'), os.path.join(OUT, 'blocks_check.py'))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(SRC, 'blocks.tsv'))]
hdr = rows[0]; C = {h: i for i, h in enumerate(hdr)}
byid = {r[1]: r for r in rows[1:] if r[0] == 'block'}
def setf(bid, col, val): byid[bid][C[col]] = val
def subf(bid, col, old, new):
    v = byid[bid][C[col]]; assert old in v, (bid, col, old); byid[bid][C[col]] = v.replace(old, new)
# vm-scope: the VM engine is a specified choice of the program -> category 2; the modes run over the DFA
setf('vm-engine', 'category', '2')
setf('vm-engine', 'reason', 'vm-scope, RULED 2026-12-01 ("Vm scope: wide"): whether a program may compile into the VM is specified by the program; the VM engine itself is an opt-in unit (the manager\'s reading (1))')
subf('mode-driver', 'depends', 'priority-nfa subset-dfa-min vm-engine', 'priority-nfa subset-dfa-min')
# zero-in-set-one: match-so-far-zero to category 1
setf('match-so-far-zero', 'category', '1')
subf('match-so-far-zero', 'reason', 'a definition-start tag beside the labels', 'zero-in-set-one, RULED 2026-11-30 ("set 1"), its in-loop reading included; a definition-start tag beside the labels')
subf('bare-condition-hole', 'depends', byid['bare-condition-hole'][C['depends']], byid['bare-condition-hole'][C['depends']] + ' match-so-far-zero')
# effects-capture-category: the plain request to category 1; the array request split out to category 2
setf('effects-capture', 'category', '1')
setf('effects-capture', 'meaning', 'What the caller receives as captures, and the PLAIN capture request (`capture("name")` on a label, the wrapper form): never under a negation, never inside a set')
setf('effects-capture', 'pieces', 'core/labels/labels-vs-captures core/labels/export/capture-export core/filters/negation/effects lib/structural/capture lib/structural/capture/in-set')
setf('effects-capture', 'reason', 'effects-capture-category, RULED 2026-11-30 ("set 1 as per your lean statement"): the plain request only')
setf('effects-capture', 'status', 'ruled (category); the array request split out (effects-capture-array)')
new = ['block', 'effects-capture-array', 'The ARRAY capture request (a label\'s settings handed out as captures): a first build refuses it as under construction', 'lib/structural/capture/add-on', 'effects-capture label-array', '2', 'effects-capture-category, RULED 2026-11-30: "The array request stays under construction"', 'the match API\'s capture output, per setting', 'under construction; owner: how a helper declares a capture (capture/add-on)', 'main: the match API\'s capture output']
# the case marks renamed (the manager's, 2026-12-01): own -> fixed, open -> free, file -> weak
subf('char-edge-case-mark', 'meaning', '(own, file, open)', '(fixed, weak, free)')
subf('char-edge-case-mark', 'status', 'owner: and-edge-mark case-relation-beyond-ascii', 'owner: case-relation-beyond-ascii (and-edge-mark, case-free-class-mark, paren-caret-mark RULED 2026-12-01)')
setf('explicit-case-at-place', 'meaning', 'An explicit `i` (or `-i`) at a place visits the free and weak edges of the placed pattern and makes them fixed; a product edge\'s set becomes its case closure')
subf('explicit-case-at-place', 'reason', 'it plugs into the case mark without changing it', 'explicit-case-category, RULED 2026-11-30 (category 2, the manager\'s lean): it plugs into the case mark without changing it')
subf('explicit-case-at-place', 'status', 'minus-i-over-result and-edge-mark widened-labels', 'minus-i-over-result widened-labels')
# size-policy: the restriction mechanism is the set-1 part
setf('state-cap-behaviour', 'meaning', 'The restriction mechanism: a program states what it may compile into (a named target, switches overriding it); a written piece that cannot become a DFA, or costs too many states, is a compile error naming the piece, what it needed and the way out')
setf('state-cap-behaviour', 'pieces', 'core/principles/all-dfa lib/builtin/options/restrictions')
setf('state-cap-behaviour', 'reason', 'size-policy (2026-12-01): "the important part is the restriction mechanism"; restriction-targets and his clarification (restrictions are on what is WRITTEN); without the VM allowed an overflow cannot fall back to it')
setf('state-cap-behaviour', 'status', 'partly; owner: which remedies at the cap exist and which targets admit them (not ruled); main: target and switch spellings (parked)')
subf('definition-scope', 'pieces', byid['definition-scope'][C['pieces']], byid['definition-scope'][C['pieces']] + ' core/principles/one-scope')
out = [hdr] + [r for r in rows[1:] if not (r[0] == 'noblock' and r[1] == 'parked/ideas/known-nothing')]
k = [i for i, r in enumerate(out) if r[0] == 'block' and r[1] == 'effects-capture'][0]
out.insert(k + 1, new)
# phase 4's new parked pieces (each extends the named block on its trigger)
for tag, blk in (('parked/ideas/value-mapping', 'map-value'), ('parked/ideas/value-capture', 'effects-capture'),
                 ('parked/ideas/bracket-math', 'arithmetic'), ('parked/ideas/restriction-per-section', 'state-cap-behaviour'),
                 ('parked/ideas/restriction-per-definition', 'state-cap-behaviour'), ('parked/ideas/free-within-literal', 'char-edge-case-mark')):
    out.append(['noblock', tag, 'parked, not in the language; on its trigger it extends the named block', tag, blk, '-', '-', '-', '-', '-'])
open(os.path.join(OUT, 'blocks.tsv'), 'w').write(''.join('\t'.join(r) + '\n' for r in out))
wv = [l for l in open(os.path.join(SRC, 'needs_waivers.tsv')) if not l.startswith('bare-condition-hole\tmatch-so-far-zero\t')]
assert len(wv) == len(open(os.path.join(SRC, 'needs_waivers.tsv')).readlines()) - 1
why = ('SHARED\tlib/builtin/options/restrictions needs lib/builtin/options for the options STATEMENT (restriction-word-and-home: '
       'restrictions are options, `options.off("vm")`); the restriction mechanism is set 1 (size-policy), the file options and '
       'warnings are category 2: a first build reads a restriction statement without them (lane predfold1201\'s reading, for the manager)\n')
wv += ['state-cap-behaviour\tfile-options\t' + why, 'state-cap-behaviour\twarning-framework\t' + why]
open(os.path.join(OUT, 'needs_waivers.tsv'), 'w').write(''.join(wv))
print('blocks_fold1201: written', len(out) - 1, 'rows')

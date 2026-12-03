#!/usr/bin/env python3
r"""rulings_fold3.py -- lane predfix151: the rulings file items R-5 (clash-spread-names RULED: spread names are
bindings; strictness by options) and R-6 (rename a printed program's label named like a spread name), folded after
rulings_fold2.py (run once). Run from the worktree root: python3 -I -B <this file>"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import details_fold_lib as L  # noqa: E402
rep, add = L.rep, L.add
RS = '2026-12-02 OWNER RULING — clash-spread-names: keep it regular (spread names are bindings); strictness by options'
blk = L.T and open(os.path.join(L.ROOT, 'docs/design/plan_row_bodies/COND-FAMILY.md'), encoding='utf-8').read()
b = blk[blk.index('### ' + RS):]; b = b[:b.find('\n### ', 5) if b.find('\n### ', 5) > 0 else len(b)]
k = b.index('His words, verbatim:\n"') + len('His words, verbatim:\n"')
HS = '"' + b[k:b.index('". Class: RULING', k)].replace('\n', ' ') + '"'
P = 'docs/dev/lanes/predfix151_evidence/predfix151_model.py'
def hist(tag, items, what): add(tag, 'history', '- 2026-12-02 (lane predfix151, %s; record "%s"): %s' % (items, RS, what))

# ---- R-5 base ----
rep('core', 'one this line brings included (a reading, pending clash-spread-names)', 'one this line brings included (ruled, clash-spread-names)')
rep('core', "compile error naming `pattern(x)` or a rename (ruled, bare-label-clash: lib/builtin/pattern).\n",
    "compile error naming `pattern(x)` or a rename (ruled, bare-label-clash: lib/builtin/pattern).\n"
    "- Ruled (clash-spread-names): a name spread in by `{*}` is a binding in scope like any other, so setting a label of its name is a compile error (`[range = …]` under `{*} := pcrec`), and a name a later release adds can so break a `{*}` program: the accepted cost, `{*}` being the ad hoc and test convenience; finished code names its imports, `{sys, rx, range} := pcrec`. A strict mode refuses `{*}` (his spelling `sys.options.on(\"strict\")`, a placeholder); the manager's reading, to confirm (strict-spelling): `{*}` draws a warning, off by default, made an error by `sys.warn.error(…)` (one-strictness-control). Spread names yielding to labels under an option: parked/ideas/spread-names-yield.\n")
rep('core', "The hide-label rule fires per name, so a name a library adds\n  later can start a warning, or in pattern position the clash error (core/modules/default-set; pending\n  clash-spread-names), in a program that used `{*}` (a reading).",
    "A name a library adds later is a binding in scope under `{*}`, so\n  it can break a program that used `{*}`: a label set to that name, or a bare name in pattern position, becomes a compile error (ruled, clash-spread-names: the accepted cost of `{*}`, core/modules/default-set).")
rep('library', "- Errors cannot be switched off. Its reach (the rest of the file), a per-binding form and a whole-build compiler\n  option are readings.\n",
    "- Errors cannot be switched off. Its reach (the rest of the file), a per-binding form and a whole-build compiler\n  option are readings.\n"
    "- Ruled (clash-spread-names): a strict mode refuses `{*}` (his spelling `sys.options.on(\"strict\")`, a placeholder); the manager's reading, to confirm (strict-spelling): a warning on `{*}`, off by default, that `sys.warn.error(…)` makes an error (core/modules/default-set).\n")
# ---- R-5: the reading made a case of the ruling (a part label named like the provided macro) ----
rep('core', "- A part label written in the definition named like the macro (`[hits = …] & hits(…)`) wins: `hits.hit` is the part label's, with the hide-label warning (a reading, run: the line \"A part label named like the macro\").",
    "- A part label named like a provided macro (`[hits = …] & hits(…)` under `{*} := pcrec`) is a compile error: the macro's name is a binding in scope (ruled, clash-spread-names: core/modules/default-set); label the call otherwise (the line \"Labelled\").")
rep('core', "A part label named like the macro: WHOLE `a1b3` HOLDS, `a3b9` HOLDS, `a12` HOLDS / SEARCHED `x9 3` `x9 3`@0 / FIND-ALL `a3 b9 c1` [`a3 b9 c1`@0] (`[hits = occurrences(/\\d+/)] & hits(/\\d/) & (hits.hit: <5)`); the part label wins, with the hide-label warning",
    "A part label named like the macro: modes: a compile error (`[hits = occurrences(/\\d+/)] & hits(/\\d/) & (hits.hit: <5)`: under `{*} := pcrec` `hits` is a binding in scope, so setting a label of its name is a compile error (clash-spread-names))")
# ---- R-6: printed programs and examples setting a label named like a spread name, renamed ----
rep('library', "(`[hits = occurrences(/\\d+/)] & (hits.hit: <5)`)", "(`[found = occurrences(/\\d+/)] & (found.hit: <5)`)")
rep('library', "(`[hits = occurrences(/\\d+/)] & !some(@hits.hit, >= 5)`)", "(`[found = occurrences(/\\d+/)] & !some(@found.hit, >= 5)`)")
rep('core', "(`[left = chars]`, `left.ch`)", "(`[l = chars]`, `l.ch`)")
rep('core', "`M([x = [date = isodate]])` gives the body `q.date.year`", "`M([x = [dt = isodate]])` gives the body `q.dt.year`")
# ---- parked: the IDEA ----
L.T['parked'] = L.T['parked'].rstrip('\n') + '\n' + """
### Spread names yielding to labels   [parked/ideas/spread-names-yield]   parked 2026-12-02
An option, given before the `{*}` line, under which a name spread in yields to a label of its name: the label is set and wins instead of the compile error.
Trigger: the first test suite that hits a spread-name clash.
Source: his words in clash-spread-names, an idea he named beside the ruling, not ruled (the details entry).
see: core/modules/default-set core/modules/all-symbols lib/builtin/options
- Today a spread name is a binding in scope like any other, and setting a label of its name is a compile error
  (ruled, clash-spread-names); the option's spelling and reach are open.
modes: n/a (parked: not in the language)
"""
L.T['parked_details'] = L.T['parked_details'].rstrip('\n') + '\n' + """
## parked/ideas/spread-names-yield — Spread names yielding to labels
slugs: -
rulings:
- 2026-12-02 %s (record: "%s"); the IDEA in it, not ruled: "you could also have an option to provide the functionality you want but then you'd have to do that before the {*}"
rejected:
readings:
- an option before the `{*}` under which spread names yield to labels — PARKED with the manager's trigger "the first test suite that hits a spread-name clash" (R-5 of lane predfix151); UNTESTED.
evidence: %s PLAN151
history:
- 2026-12-02 (lane predfix151, R-5; record "%s"): a new parked piece.
""" % (HS, RS, P, RS)
# ---- details ----
for tag, why in (('core/modules/default-set', 'RULED against the manager\'s lean: a spread name is a binding in scope like any other, so setting a label of its name is the compile error; `{*}` the ad hoc / test convenience, finished code names its imports; a strict mode refuses `{*}` (his spelling a placeholder; strict-spelling to confirm); the option before `{*}` an IDEA (parked/ideas/spread-names-yield)'),
                 ('core/modules/all-symbols', 'RULED: a name a later release adds under `{*}` can break the program, the accepted cost'),
                 ('lib/builtin/options', 'RULED: strictness by options; his spelling, `sys.options.on` with "strict", a placeholder; the manager\'s reading (strict-spelling, to confirm) puts it in lib/builtin/warn: a warning on `{*}`, made an error by `sys.warn.error(…)`'),
                 ('lib/builtin/warn', 'RULED: a strict mode refuses `{*}`; the manager\'s reading, to confirm (strict-spelling): a warning on `{*}`, off by default, `sys.warn.error(…)` its error form (one-strictness-control)'),
                 ('core/labels/paths', 'RULED: a label may not be set to a spread name; no line of this piece sets one')):
    add(tag, 'rulings', '- 2026-12-02 %s (record: "%s"); %s' % (HS, RS, why))
f = 'core_details'; t = L.T[f]; m = re.search(r'^## core/modules/default-set — .*\nslugs:(.*)$', t, re.M)
L.T[f] = t[:m.start(1)] + m.group(1).rstrip() + ' strict-spelling' + t[m.end(1):]
rep('core_details', 'a reading, PENDING clash-spread-names (asked; the critic\'s lean: names spread in lose to the label, own bindings and parameters clash)',
    'a reading, then RULED the same day by clash-spread-names: a spread name is a binding in scope like any other (against the critic\'s lean: names spread in lose to the label)')
add('core/labels/paths/call-prefix', 'readings', '- a part label named like the provided macro (`[hits = …] & hits(…)`) wins, with the hide-label warning — NOT SUPPORTED after clash-spread-names (R-5 of lane predfix151): under `{*}` `hits` is a binding in scope, so the setting is a compile error; the line "A part label named like the macro" now prints it (its answers before: WHOLE `a1b3` HOLDS, `a3b9` HOLDS, `a12` HOLDS / SEARCHED `x9 3` `x9 3`@0 / FIND-ALL `a3 b9 c1` [`a3 b9 c1`@0]).')
hist('core/modules/default-set', 'R-5', 'the clause on a binding the line brings marked ruled (before: "(a reading, pending clash-spread-names)"); a bullet for the ruling, the strict mode and the parked option')
hist('core/modules/all-symbols', 'R-5', 'the later-addition sentence (before: "The hide-label rule fires per name, so a name a library adds later can start a warning, or in pattern position the clash error (core/modules/default-set; pending clash-spread-names), in a program that used `{*}` (a reading)")')
hist('lib/builtin/warn', 'R-5', 'a bullet for the strict mode (the manager\'s reading, strict-spelling to confirm)')
hist('core/labels/paths/call-prefix', 'R-5, R-6', 'the bullet "A part label written in the definition named like the macro (`[hits = …] & hits(…)`) wins: `hits.hit` is the part label\'s, with the hide-label warning (a reading, run …)" now states the compile error; the line "A part label named like the macro" moved from HOLDS answers to a compile error (ANSWER CHANGED)')
hist('lib/search/occurrences', 'R-6', 'the lines "Plain read, the last hit" and "Every hit, a group question" set a label `hits`, a spread name: renamed `found` (and every read in the line), answers unchanged')
hist('core/labels/paths/binding-prefix', 'R-6', 'the example `[left = chars]`, `left.ch` (a spread name set as a label) renamed `[l = chars]`, `l.ch`')
hist('core/labels/rule/gates', 'R-6', 'the example `M([x = [date = isodate]])`, `q.date.year` (the family name `date` set as a label) renamed `dt`')
L.save()
print('rulings_fold3.py: done')

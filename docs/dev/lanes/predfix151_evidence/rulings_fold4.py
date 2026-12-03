#!/usr/bin/env python3
r"""rulings_fold4.py -- lane predfix151: the rulings file item R-7 (strict-spelling RULED: strict = warnings made
errors), folded after rulings_fold3.py (run once). Run from the worktree root: python3 -I -B <this file>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import details_fold_lib as L  # noqa: E402
rep, add = L.rep, L.add
RT = '2026-12-02 OWNER RULING — strict-spelling: yes (strict = warnings made errors)'
HT = '"strict-spelling: yes."'
def hist(tag, what): add(tag, 'history', '- 2026-12-02 (lane predfix151, R-7; record "%s"): %s' % (RT, what))
NEW = ("ruled (strict-spelling): `{*}` draws `pcrec.import.spread`, off by default, and strict is `sys.warn.error(…)` on it "
       "(one-strictness-control kept); \"strict\" as a named bundle turning a set of such warnings into errors is his direction, its membership not ruled")
rep('core', "the manager's reading, to confirm (strict-spelling): `{*}` draws a warning, off by default, made an error by `sys.warn.error(…)` (one-strictness-control).", NEW + '.')
rep('library', "the manager's reading, to confirm (strict-spelling): a warning on `{*}`, off by default, that `sys.warn.error(…)` makes an error (core/modules/default-set).",
    NEW + ' (core/modules/default-set).')
# the warnings index: one wrapped bullet joined (layout only) to keep the piece within 40 lines, and the new row
rep('core', "  Every name below is a placeholder, one order: `pcrec.<subject>.<state>`; the names and wordings are the\n  manager's call, not yet made.",
    "  Every name below is a placeholder, one order: `pcrec.<subject>.<state>`; the names and wordings are the manager's call, not yet made.")
rep('core', "| `pcrec.skip.literal` |", "| `pcrec.import.spread` | a `{*}` binding list; OFF by default, and strict is `sys.warn.error(…)` on it (a name the manager's) | strict-spelling; core/modules/default-set, lib/builtin/warn |\n| `pcrec.skip.literal` |")
for tag, why in (('lib/builtin/warn', 'RULED as put: `{*}` draws a warning, off by default; strict is making it an error with `sys.warn.error(…)`; "strict" may be a named bundle (his direction, membership not ruled); no strictness mechanism beside the warnings'),
                 ('lib/builtin/options', 'RULED: no strictness mechanism beside the warnings (one-strictness-control kept); his `sys.options.on` with "strict" is not an option of its own'),
                 ('core/modules/default-set', 'RULED: `{*}` draws a warning (named here `pcrec.import.spread`, the manager\'s placeholder), off by default; strict = `sys.warn.error(…)` on it')):
    add(tag, 'rulings', '- 2026-12-02 %s (record: "%s"); %s' % (HT, RT, why))
hist('core/modules/default-set', 'the strict mode stated as ruled (before: "the manager\'s reading, to confirm (strict-spelling)")')
hist('lib/builtin/warn', 'the strict mode stated as ruled (before: "the manager\'s reading, to confirm (strict-spelling)")')
add('core/diagnostics/warnings', 'rulings', '- 2026-12-02 %s (record: "%s"); the row `pcrec.import.spread` (its name the manager\'s placeholder, as every row\'s)' % (HT, RT))
hist('core/diagnostics/warnings', 'the row `pcrec.import.spread`; the NAMES bullet\'s wrapped second line joined to its third (layout only, the piece at 40 lines)')
L.save()
print('rulings_fold4.py: done')

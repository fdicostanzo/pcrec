#!/usr/bin/env python3
r"""rulings_fold2.py -- lane predfix151: the rulings file item R-3 (optional-on-always-set RULED), folded after
rulings_fold.py (run once). Run from the worktree root: python3 -I -B <this file>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import details_fold_lib as L  # noqa: E402
rep, add = L.rep, L.add
RA = '2026-12-02 OWNER QUESTION (aside) — `?:` on a label that is always set'
RR = '2026-12-02 OWNER RULING — optional-on-always-set: yes'
HA = '"aside: is it currently an error (or warning) if: [d = digit] .. (d?: 4) as the ? isn\'t needed"'
HR = '"optional on always set: yes"'
P = 'docs/dev/lanes/predfix151_evidence/predfix151_model.py'
def hist(tag, what): add(tag, 'history', '- 2026-12-02 (lane predfix151, R-3; record "%s"): %s' % (RR, what))

rep('core', "| `pcrec.default.unused` | a default that can never be used: one beside `?:`, one on `$0`; `?:` on `$0` | default-unused;",
    "| `pcrec.default.unused` | a default that can never be used: one beside `?:`; `?:` or a default on a label the compiler proves always set, wherever it can decide (`$0` its first case) | default-unused, optional-on-always-set;")
rep('core', "`$0` is never absent, so\n  `?:` on it draws the same (core/conditions/match-so-far).",
    "`?:` or a default on a label the\n  compiler proves always set, wherever it can decide, draws the same, `$0` its first case (ruled, optional-on-always-set; core/conditions/match-so-far, core/conditions/defaults).")
rep('core', "- Never absent: a default or the optional entry on `$0` never applies and draws `pcrec.default.unused` (reading (b)).",
    "- Never absent: a default or the optional entry on `$0` never applies and draws `pcrec.default.unused` (reading (b)); it is the first case of the rule for any label the compiler proves always set (ruled, optional-on-always-set: core/conditions/defaults).")
rep('core', "### Defaults and absent labels   [core/conditions/defaults]   ruled 2026-12-01", "### Defaults and absent labels   [core/conditions/defaults]   ruled 2026-12-02")
rep('core', "can never be used: `pcrec.default.unused`.\nWHOLE `x` HOLDS, `3x` FAILS, `7x` HOLDS",
    "can never be used: `pcrec.default.unused`; so do `?:` and a default on any label the compiler\n  proves always set, wherever it can decide, `$0` its first case (ruled, optional-on-always-set; the line \"On a label always set\").\nWHOLE `x` HOLDS, `3x` FAILS, `7x` HOLDS")
L.T['core'] = L.T['core'].replace("(`/(?<h>\\d)?x/ & (h = \"x\": ~<5)`)\n",
    "(`/(?<h>\\d)?x/ & (h = \"x\": ~<5)`)\n"
    "On a label always set: WHOLE `4` HOLDS, `5` FAILS / SEARCHED `5 4` `4`@2 / FIND-ALL `4 5 4` [`4`@0, `4`@4] (`[d = rx.digit] .. (d ?: \"4\")`: `pcrec.default.unused`; the answers of `[d = rx.digit] .. (d: \"4\")`)\n", 1)
if 'On a label always set: WHOLE' not in L.T['core']: sys.exit('rulings_fold2.py: the line not placed')
for tag in ('core/conditions/form/optional-entry', 'core/conditions/defaults', 'core/diagnostics/warnings'):
    add(tag, 'rulings', '- 2026-12-02 (class: QUESTION) %s (record: "%s"); the manager\'s answer from the documents: neither today, `pcrec.default.unused` covered only `$0`; the general form proposed as optional-on-always-set' % (HA, RA))
    add(tag, 'rulings', '- 2026-12-02 %s (record: "%s"); RULED as proposed: `?:` or a default on a label the compiler proves always set (wherever it can decide) draws `pcrec.default.unused`, `$0` its first case; a warning, not an error' % (HR, RR))
import re  # the slug
t = L.T['core_details']; m = re.search(r'^## core/conditions/defaults — .*\nslugs:(.*)$', t, re.M)
v = m.group(1).strip(); v = 'optional-on-always-set' if v in ('', '-', 'none') else v + ' optional-on-always-set'
L.T['core_details'] = t[:m.start(1)] + ' ' + v + t[m.end(1):]
add('core/conditions/defaults', 'readings', '- `[d = rx.digit] .. (d ?: "4")` answers as `(d: "4")` and draws `pcrec.default.unused` — RUN (%s ALWAYS151: python3 -I re, both forms, equal answers).' % P)
hist('core/diagnostics/warnings', 'the row `pcrec.default.unused` generalized (before: "a default that can never be used: one beside `?:`, one on `$0`; `?:` on `$0`")')
hist('core/conditions/form/optional-entry', 'the default bullet generalized from `$0` to any label proved always set (before: "`$0` is never absent, so `?:` on it draws the same")')
hist('core/conditions/match-so-far', 'the never-absent bullet names `$0` the first case of the general rule')
hist('core/conditions/defaults', 'status date 2026-12-01 to 2026-12-02; the warning sentence generalized; the line "On a label always set"')
L.save()
print('rulings_fold2.py: done')

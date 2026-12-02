#!/usr/bin/env python3
"""fold1202_apply.py -- lane predfold1202: the five late 2026-12-01 record entries folded into the predicate documents
(default-equals, tuple-brackets, the VM-verdict OBSERVATION, vm-switch-in-set-one, default-imports). Every edit asserts
it hit exactly once. Run ONCE from the worktree root: python3 -I -B <this file>; then predfix141_evidence/add_rulings.py
--apply adds the RULING entries' `rulings:` items by their `tags:` lines (default-equals and the OBSERVATION, whose titles
do not say RULING, are added here by hand)."""
import re
P = 'docs/design/predicates/'
T = {}
def rd(f):
    if f not in T: T[f] = open(f, encoding='utf-8').read()
    return T[f]
def sub(f, old, new):
    t = rd(f); n = t.count(old); assert n == 1, (f, n, old[:90]); T[f] = t.replace(old, new)
CORE, LIB, CD, LD, BB = P + 'core.md', P + 'library.md', P + 'core_details.md', P + 'library_details.md', 'docs/dev/pred/building_blocks.md'
FIELDS = ('slugs:', 'rulings:', 'rejected:', 'readings:', 'evidence:', 'history:')
def entry_span(f, tag):
    t = rd(f); m = re.search(r'^## ' + re.escape(tag) + ' — ', t, re.M); assert m, tag
    e = t.find('\n## ', m.end()); e = len(t) if e < 0 else e + 1
    return m.start(), e
def field_add(f, tag, field, line):
    """append `line` at the end of `field`'s block in tag's details entry (before the next field header)."""
    s, e = entry_span(f, tag); t = rd(f); body = t[s:e].split('\n')
    i = [k for k, l in enumerate(body) if l.startswith(field)]; assert len(i) == 1, (tag, field)
    j = i[0] + 1
    while j < len(body) and not any(body[j].startswith(x) for x in FIELDS) and not body[j].startswith('## ') and body[j] != '':
        j += 1
    body.insert(j, line); T[f] = t[:s] + '\n'.join(body) + t[e:]
def slug_add(f, tag, slug):
    s, e = entry_span(f, tag); t = rd(f); seg = t[s:e]
    m = re.search(r'^slugs:(.*)$', seg, re.M); assert m, tag
    new = 'slugs:' + (m.group(1).rstrip() + ' ' if m.group(1).strip() else ' ') + slug
    T[f] = t[:s] + seg[:m.start()] + new + seg[m.end():] + t[e:]
def hist(f, tag, line): field_add(f, tag, 'history:', '- 2026-12-01 (lane predfold1202): ' + line)

R_DEFEQ = '2026-12-01 OWNER — default-equals: `=`, "because h is a label"; the manager\'s `:=` call WITHDRAWN'
R_OBS = '2026-12-01 OWNER — OBSERVATION on vm-switch-in-set-one: "needs the VM" is not a feature list (`/(\\w)\\1/` is `aa|bb|...`)'
R_TUP = '2026-12-01 OWNER RULING — tuple-brackets: (a) the comma makes the tuple, in either grouping bracket'
R_VMS = '2026-12-01 OWNER RULING — vm-switch-in-set-one: agree with lean ((a): the switch is in set 1, "on" refuses until the VM unit; default "VM not allowed" CONFIRMED)'
R_IMP = '2026-12-01 OWNER RULING — default-imports: (a) nothing is bare except `pcrec`'
W_DEFEQ = 'i would think it was = because h is a label'
W_OBS = "/(\\w)\\1/: but thats the trick. this doesn't need a vm. it could be aa|bb|cc|etc. thats why its tricky to just list features"
for r in (R_DEFEQ, R_OBS, R_TUP, R_VMS, R_IMP):
    assert ('### ' + r + '\n') in rd('docs/design/plan_row_bodies/COND-FAMILY.md'), r

# ---------------- core.md ----------------
# OBSERVATION + vm-switch: core/principles/all-dfa
sub(CORE, "- How a program says otherwise: a restriction, an option (lib/builtin/options/restrictions).\n",
    "- How a program says otherwise: a restriction, an option (lib/builtin/options/restrictions); the `vm` switch is in\n"
    "  set 1, turning it on a compile error requiring the VM unit until that unit lands; by default the VM is not allowed.\n"
    "- Needing the VM is the compiler's verdict on the written program in its mode, never a feature list (his\n"
    "  observation): `/(\\w)\\1/` is the 63-way alternation `aa|bb|…` in ASCII and compiles to a DFA (a size question\n"
    "  under Unicode); the copy language `(\\w+)\\1` can never be a DFA. A feature these documents list as needing the VM\n"
    "  reads \"the build decides; may need it\".\n")
# the family table's DFA column
sub(CORE, "  goal (core/principles/all-dfa), not ruled; \"maybe\" carries the told weight.\n",
    "  goal (core/principles/all-dfa), not ruled; \"maybe\" carries the told weight. A column entry is an estimate per\n"
    "  form; whether a written program needs the VM is the compile verdict on that program (core/principles/all-dfa).\n")
# default-equals
sub(CORE, "a value\"); a default (`h = v`) stays a label form (a reading, the manager's answer to his question).",
    "a value\"); a default (`h = v`) is a label form, the labelling `=` (ruled: core/conditions/defaults).")
sub(CORE, "### Defaults and absent labels   [core/conditions/defaults]   ruled 2026-11-16\n",
    "### Defaults and absent labels   [core/conditions/defaults]   ruled 2026-12-01\n")
sub(CORE, "- Two tests may give one label different defaults.\n",
    "- Two tests may give one label different defaults.\n"
    "- A default is spelled with the labelling `=`: in `(h = \"x\": ~<5)` h is the label and `\"x\"` its stand-in text, the\n"
    "  operator's own use, not an exception.\n")
# tuple-brackets
sub(CORE, "### Tuples   [core/values/tuples]   ruled 2026-11-22\n", "### Tuples   [core/values/tuples]   ruled 2026-12-01\n")
sub(CORE, "- A tuple is used as a value wherever values are used: bound, passed, returned.\n",
    "- A tuple is used as a value wherever values are used: bound, passed, returned.\n"
    "- The comma makes the tuple, in either grouping bracket: `[9, 30]` is `(9, 30)`. Inside braces the comma separates\n"
    "  array entries: `{9, 10}` is an array of two arity-1 entries, `{(9, 30), (10, 15)}` an array of tuples (a set of\n"
    "  rows of arity 2).\n")
sub(CORE, "- `[ ]` is no constructor: `[A, B]` is a compile error naming `{A, B}`; `[ ]` and `( )` only group (a reading of\n  one-labelled-alternation).\n",
    "- `[ ]` is no constructor: `[A, B]`, as `(A, B)`, is a pair of patterns (the comma makes the tuple,\n"
    "  core/values/tuples); where one pattern is expected it is the arity error \"only an arity-1 set has text\", its\n"
    "  message naming `{A, B}`; `[ ]` and `( )` otherwise only group.\n")
# the positional candidate (NOT a ruling)
sub(CORE, "- By-name selection from a map is always marked by `=` (the binding list, ruled) and is not part of this question.\n",
    "- By-name selection from a map is always marked by `=` (the binding list, ruled) and is not part of this question.\n"
    "- A CANDIDATE spelling for (B1), the manager's suggestion told to him, NOT a ruling: since the comma makes the\n"
    "  tuple, taking one apart would naturally be `(a, b) := lo`; to be asked with this question.\n")
# default-imports: statements
sub(CORE, "- Every provided name lives in the standard module `pcrec`, the one predeclared name (his ruling for the counting\n"
          "  family; every other provided name, the manager's reading (b)); `{*} := pcrec` at the top of a\n"
          "  program gives all the standard bindings bare (his ruling), and without it a program writes `pcrec.some(…)`; no\n"
          "  word is reserved (the manager's reading). The documents' printed programs are read as if they began\n"
          "  `{*} := pcrec`.\n",
    "- Every provided name lives in the standard module `pcrec` (his ruling for the counting family; every other\n"
    "  provided name, the manager's reading (b)); `pcrec` is the one predeclared name and nothing else is bare:\n"
    "  `{*} := pcrec` at the top of a program gives all the standard bindings bare, and without it a program writes\n"
    "  `pcrec.some(…)`, `pcrec.options.on(…)` (core/modules/default-set/members); no word is reserved (the manager's\n"
    "  reading). Every printed program in these documents assumes `{*} := pcrec` first.\n")
sub(CORE, "- An undeclared name that is not a label is a compile error with a suggestion; a binding",
    "- An undeclared name that is not a label is a compile error with a suggestion (for a standard name: `{*} := pcrec`\n"
    "  or `pcrec.NAME`); a binding")
# default-set and its members
sub(CORE, "### The default-imported set   [core/modules/default-set]   reading 2026-12-01\n"
          "The standard names live in the module `pcrec`; `{*} := pcrec` at the top of a program gives them bare, an ordinary line of the `{*}` form, no special mechanism.\n"
          "needs: core/modules/all-symbols\n"
          "see: core/operators/statements\n"
          "- That it is an ordinary line of the `{*}` form, no special mechanism: ruled; that `pcrec` holds every provided name\n"
          "  and is the one predeclared name: the manager's reading of counting-family-home (core/operators/statements).\n"
          "- Library pieces of names imported without any line would carry `default: yes`; no piece does today.\n"
          "- Examples in these documents call every provided name bare, as if `{*} := pcrec` were written first.\n",
    "### The default-imported set   [core/modules/default-set]   ruled 2026-12-01\n"
    "The standard names live in the module `pcrec`, the one predeclared name; `{*} := pcrec` at the top of a program gives them bare, an ordinary line of the `{*}` form.\n"
    "needs: core/modules/all-symbols\n"
    "see: core/operators/statements\n"
    "- That it is an ordinary line of the `{*}` form, no special mechanism: ruled; that `pcrec` is the one predeclared\n"
    "  name and nothing else is bare: ruled (core/modules/default-set/members); that `pcrec` holds every provided name:\n"
    "  the manager's reading (core/operators/statements).\n"
    "- No library piece carries `default: yes`: no provided name is imported without the line.\n"
    "- Every example in these documents assumes `{*} := pcrec` first and calls provided names bare.\n")
sub(CORE, "### Which names are in the default set   [core/modules/default-set/members]   open default-imports 2026-12-01\n"
          "Which provided names, if any, are reached bare without the `{*} := pcrec` line is a question for the owner.\n"
          "needs: core/modules/default-set\n"
          "- No piece carries `default: yes`. Candidates: none (every program writes the import); every name the core's own\n"
          "  pieces point at (`when`, `occurrences`, `some`, ...); the whole `pcrec` module by an implicit line.\n",
    "### Which names are in the default set   [core/modules/default-set/members]   ruled 2026-12-01\n"
    "No provided name is reached bare without the `{*} := pcrec` line: nothing is bare except `pcrec` itself.\n"
    "needs: core/modules/default-set\n"
    "- Without the line a program writes `pcrec.some(…)`, `pcrec.options.on(…)`; no piece carries `default: yes`.\n"
    "- A standard name written bare without the line is a compile error naming it and suggesting `{*} := pcrec` or\n"
    "  `pcrec.NAME` (`/(?<h>\\d+):${some(…)}/ & (h: <5)` with no import line names `some`).\n")
# syntax summary
sub(CORE, "  reference; name lists in braces, `{l := left, right} := X`; `{}` the one constructor; `pattern(x)` a group's pattern.\n",
    "  reference; name lists in braces, `{l := left, right} := X`; `{}` the one constructor; `pattern(x)` a group's pattern;\n"
    "  a condition's default `(h = \"x\": S)` is the labelling `=` (h the label, `\"x\"` its stand-in text).\n")
sub(CORE, "the condition, `< <= > >=` its comparisons (no `==`); parentheses group (a tuple `(9, 30)` aside, asked).\n",
    "the condition, `< <= > >=` its comparisons (no `==`); `( )` and `[ ]` group, and a comma inside either makes a\n"
    "  tuple (`[9, 30]` = `(9, 30)`); inside braces the comma separates array entries (`{(9, 30), (10, 15)}` a set of rows).\n")
sub(CORE, "  6. `=` the condition default `(h = \"0\": S)` beside the labelling `=` (default-equals, asked); `[ ]` and `( )` both\n     group, `[ ]` customary around a label.\n",
    "  6. `[ ]` and `( )` both group, `[ ]` customary around a label; the comma makes the tuple in either.\n")
# errors index
sub(CORE, "| an undeclared name that is not a label (with a suggestion); a bare",
    "| an undeclared name that is not a label (with a suggestion; a standard name's: `{*} := pcrec` or `pcrec.NAME`); a bare")
sub(CORE, "a map member `m.a` the map lacks; a numeral as a label name in a map literal |",
    "a map member `m.a` the map lacks; a numeral as a label name in a map literal; `[A, B]` where one pattern is expected (the arity error, naming `{A, B}`) |")
sub(CORE, "| `pattern($x)` (it names `pattern(x)`); a bare numeral left of `:` (it names `$1`); a selector matching no name on its list (options, warnings, export, import; the manager's reading) | lib/builtin/pattern, core/labels/numbers, lib/builtin/options/names |",
    "| `pattern($x)` (it names `pattern(x)`); a bare numeral left of `:` (it names `$1`); a selector matching no name on its list (options, warnings, export, import; the manager's reading); `options.on(\"vm\")` until the VM unit lands (it says the unit is required) | lib/builtin/pattern, core/labels/numbers, lib/builtin/options/names, lib/builtin/options/restrictions |")

# ---------------- library.md ----------------
sub(LIB, "(automaton code only by default, his\n  lean; lib/builtin/options/restrictions)", "(automaton code only by default, ruled;\n  lib/builtin/options/restrictions)")
sub(LIB, "the language is unchanged. The default (no VM) is his LEAN; the specifiability is ruled. The default is per ENTRY",
    "the language is unchanged. The default, VM not allowed, is ruled, as is the specifiability. The default is per ENTRY")
sub(LIB, "  it. The first set builds the mechanism with the default (a pure fixed DFA, his lean) and the VM switch (the\n"
         "  manager's reading of \"agree with lean\"; whether a set-1 `vm` switch only refuses is asked).\n",
    "  it. The first set builds the mechanism with the default (a pure fixed DFA) and the `vm` switch, whose \"on\" is a\n"
    "  compile error saying it requires the VM unit until that unit lands, programs keeping their spelling.\n")
sub(LIB, "today's engine=dfa, that simply says the pattern or predicate can't be built as written given the restrictions\".\n",
    "today's engine=dfa, that simply says the pattern or predicate can't be built as written given the restrictions\"."
    " Needing the VM is that verdict on the written program in its mode, never a feature list: with the switch off"
    " `/(\\w)\\1/` compiles in ASCII by expansion and `/(\\w+)\\1/` (the copy language) is refused.\n")  # one line: the 40-line cap

# ---------------- core_details.md ----------------
slug_add(CD, 'core/conditions/defaults', 'default-equals')
field_add(CD, 'core/conditions/defaults', 'rulings:', '- 2026-12-01 "%s" (record: "%s"); on the manager\'s told call that the default is a value and so `:=`: it keeps `=`, the labelling operator\'s own use' % (W_DEFEQ, R_DEFEQ))
field_add(CD, 'core/conditions/defaults', 'rejected:', '- the default spelled `:=`, `(h := "x": ~<5)` (the manager\'s call by one-equals, told to him; record "2026-12-01 MANAGER — default-equals settled by one-equals (the condition default is spelled `:=`), not asked") — by owner ruling — default-equals ("because h is a label"); never folded.')
hist(CD, 'core/conditions/defaults', 'default-equals folded: a bullet, the default spelled with the labelling `=`; status date 2026-11-16 to 2026-12-01. No answer moved.')
field_add(CD, 'core/spellings/syntax-summary', 'rulings:', '- 2026-12-01 "%s" (record: "%s"); exception 6\'s default clause dropped: not an exception' % (W_DEFEQ, R_DEFEQ))
hist(CD, 'core/spellings/syntax-summary', 'exception 6\'s condition-default clause dropped (default-equals: the labelling operator\'s own use) and the default stated under Labels; "parentheses group (a tuple `(9, 30)` aside, asked)" replaced by the tuple-brackets rule (the comma makes the tuple in either bracket; braces separate array entries); exception 6 keeps the brackets.')
hist(CD, 'core/conditions/form/value-left', '"a default (`h = v`) stays a label form (a reading, the manager\'s answer to his question)" is now RULED by default-equals ("because h is a label", record "%s").' % R_DEFEQ)
slug_add(CD, 'core/values/tuples', 'tuple-brackets')
field_add(CD, 'core/values/tuples', 'rejected:', '- (b) only `( )` makes tuples, an exception; (c) a call `tuple(9, 30)` — by owner ruling — tuple-brackets (a).')
field_add(CD, 'core/values/tuples', 'readings:', '- inside braces the comma separates ARRAY entries, not tuple parts (the manager\'s answer to his follow-up "{a,b,c} is a tuple in curly brackets"): `(h: {9, 10})` holds on `9:05`, `((h, m): {(9, 30), (10, 15)})` does not — SUPPORTED (predfold1202_evidence/predfold1202_model.py BRACES1202, libpcre2, the label through a per-pass marker).')
field_add(CD, 'core/values/tuples', 'readings:', '- `/(?<h>\\d+):(?<m>\\d+)/ & ((h, m): >= (9, 30))`, and the same with `[9, 30]`: WHOLE `10:15`, `9:30` HOLD, `9:05`, `8:45` FAIL / SEARCHED `8:45 9:05 10:15` `10:15`@10 / FIND-ALL `9:30 8:45 10:15` [`9:30`@0, `10:15`@10] — SUPPORTED (predfold1202_model.py BRACES1202; the record entry\'s run reproduced).')
hist(CD, 'core/values/tuples', 'tuple-brackets (a) folded: the comma makes the tuple in either grouping bracket; braces separate array entries; status date 2026-11-22 to 2026-12-01. No printed answer moved.')
hist(CD, 'core/modules/map', 'tuple-brackets (a): `[A, B]` is no longer "a compile error naming `{A, B}`" (a reading of one-labelled-alternation) but a pair of patterns, the arity error where one pattern is expected, its message still naming `{A, B}`.')
field_add(CD, 'core/modules/positional', 'readings:', '- `(a, b) := lo` as the take-apart spelling ("taking a tuple apart would naturally be `(a, b) := lo`", the manager to him with tuple-brackets, a suggestion to ask later) — UNTESTED (a candidate, NOT a ruling; the question stays open).')
hist(CD, 'core/modules/positional', 'the candidate spelling `(a, b) := lo` recorded, marked the manager\'s suggestion, not a ruling (record "%s").' % R_TUP)
field_add(CD, 'core/modules/default-set', 'readings:', '- `pcrec` the one predeclared name (the manager\'s reading of counting-family-home) — RULED by default-imports (a).')
hist(CD, 'core/modules/default-set', 'default-imports (a) folded: status reading to ruled; `pcrec` the one predeclared name ruled; every example assumes `{*} := pcrec` first. The record\'s "program examples print the line once" is read as: the line is stated once, here, and every example assumes it (the lane\'s reading; no example was respelled).')
field_add(CD, 'core/modules/default-set/members', 'rejected:', '- (b) everything bare, as if every program began with the line, the user\'s definitions shadowing; (c) a small core bare (`options`, `warn`, `return`, `pcrec`), the rest by the line — by owner ruling — default-imports (a).')
field_add(CD, 'core/modules/default-set/members', 'readings:', '- the "peek only" reading above — SUPERSEDED (peek dropped by zero-width-family-spelling; nothing is bare but `pcrec` by default-imports).')
hist(CD, 'core/modules/default-set/members', 'default-imports (a) folded: open to ruled; the error\'s suggestion (`{*} := pcrec` or `pcrec.NAME`), the manager\'s consequence as put to him.')
hist(CD, 'core/operators/statements', 'default-imports (a): `pcrec` the one predeclared name and nothing else bare, `pcrec.options.on(…)` without the line; the suggestion names `{*} := pcrec` or `pcrec.NAME` (record "%s").' % R_IMP)
field_add(CD, 'core/principles/all-dfa', 'rulings:', '- 2026-12-01 (class: OBSERVATION) "%s" (record: "%s")' % (W_OBS, R_OBS))
field_add(CD, 'core/principles/all-dfa', 'readings:', '- `(\\w)\\1` is the 63-way alternation of doubled `\\w` characters (ASCII) — SUPPORTED (predfold1202_model.py ALT63, python3 -I `re`: every 2-character printable subject agrees; SEARCHED and FIND-ALL equal).')
hist(CD, 'core/principles/all-dfa', 'the OBSERVATION (needing the VM is a compile verdict on the written program, never a feature list; `(\\w+)\\1` the copy language) and the set-1 `vm` switch with the ruled default (vm-switch-in-set-one) added.')
hist(CD, 'core/filters/family', 'the DFA column marked an estimate per form; the VM need is the compile verdict (record "%s").' % R_OBS)
hist(CD, 'core/diagnostics/errors', 'three cells extended: a standard name\'s suggestion (default-imports), `[A, B]` where one pattern is expected (tuple-brackets), `options.on("vm")` until the VM unit lands (vm-switch-in-set-one).')

# ---------------- library_details.md ----------------
slug_add(LD, 'lib/builtin/options/restrictions', 'vm-switch-in-set-one')
field_add(LD, 'lib/builtin/options/restrictions', 'rulings:', '- 2026-12-01 (class: OBSERVATION) "%s" (record: "%s")' % (W_OBS, R_OBS))
def ld_sub(old, new): sub(LD, old, new)
ld_sub("- vm-engine leaves the first set for category 2 (an opt-in unit), vm-checker-call with it (the manager's reading (1) of vm-scope; the set-1 `vm` switch's role asked, vm-switch-in-set-one) — SUPPORTED by reading",
       "- vm-engine leaves the first set for category 2 (an opt-in unit), vm-checker-call with it (the manager's reading (1) of vm-scope, CONFIRMED by vm-switch-in-set-one: the set-1 `vm` switch refuses \"on\" until the VM unit) — SUPPORTED by reading")
ld_sub("- the default (no VM) — a LEAN, not ruled (\"I could see the option working the other way\").",
       "- the default (no VM) — RULED by vm-switch-in-set-one (\"agree with lean\", the default CONFIRMED); before it a LEAN (\"I could see the option working the other way\").")
field_add(LD, 'lib/builtin/options/restrictions', 'rejected:', '- (b) the VM engine into set 1; (c) no `vm` switch in set 1 — by owner ruling — vm-switch-in-set-one (a).')
hist(LD, 'lib/builtin/options/restrictions', 'vm-switch-in-set-one (a) folded: the `vm` switch in set 1, "on" a compile error requiring the VM unit; the default ruled (its LEAN marks removed); the OBSERVATION (the VM need is a compile verdict, `/(\\w)\\1/` by expansion, `/(\\w+)\\1/` refused) added.')
hist(LD, 'lib/builtin/import', '"automaton code only by default" marked ruled (vm-switch-in-set-one), no longer his lean.')

for f, t in T.items(): open(f, 'w', encoding='utf-8').write(t)
print('fold1202_apply: %d files written' % len(T))

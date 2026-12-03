#!/usr/bin/env python3
r"""fix.py -- lane predfix157: the ruled dispositions of review r157 applied to the predicate documents. Run ONCE from
the cut 05e78dac4 (lane/pred-rev28); every anchor is asserted (exact count) before it is replaced, so a second run
fails at its first anchor. Output: fix.out (each operation and its count).
Run: python3 -I -B <this file>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
DP = os.path.join(ROOT, 'docs', 'design', 'predicates')
FN = {'core': 'core.md', 'library': 'library.md', 'parked': 'parked.md',
      'core_details': 'core_details.md', 'library_details': 'library_details.md', 'parked_details': 'parked_details.md'}
T = {k: open(os.path.join(DP, v), encoding='utf-8').read() for k, v in FN.items()}
MGR = '2026-12-03 MANAGER — review r157 (predfold1203b): dispositions ruled; label-paths to ask'
LOG = []
def rep(f, old, new, n=1, why=''):
    c = T[f].count(old)
    assert c == n, ('anchor count', f, c, n, old[:90])
    T[f] = T[f].replace(old, new); LOG.append('REPLACE %s x%d %s' % (f, n, why))
BASEHIST = {}   # tag -> [(items, what, old)] for the details history lines
def base(f, tag, old, new, items, what):
    rep(f, old, new, 1, '%s %s' % (tag, items)); BASEHIST.setdefault(tag, []).append((items, what, old))
def norm(t): return ' '.join(t.split())
RENAMES = []    # (file, old line, new line): token renames only (RENAME157 reads this list)
def rename_line(f, key, subs, items):
    ls = T[f].split('\n'); hit = [i for i, l in enumerate(ls) if key in l]
    assert len(hit) == 1, ('rename key', f, len(hit), key[:60])
    i = hit[0]; old = ls[i]; new = old
    for a, b, n in subs:
        assert new.count(a) == n, ('rename sub', f, new.count(a), n, a)
        new = new.replace(a, b)
    ls[i] = new; T[f] = '\n'.join(ls); RENAMES.append((f, old, new, items)); LOG.append('RENAME %s line %d (%s)' % (f, i + 1, items))

# ======================= core.md =======================
B_OLD = """- No shadowing (ruled, no-shadowing): in any scope a binding, a parameter (`->a`, `<-r` too) or a label may not reuse
  a name in scope where it is written (a program binding, a macro's name, a `{*}` name, an enclosing parameter): a
  compile error naming the outer name, asking for a rename (the manager's reading). A callee's parameters and a named
  argument's name (`range(lo := 1)`) are not in the caller's scope; one label set twice, and a recursive macro's own
  name in its body (under construction), are no reuse (the manager's reading). Examples name a parameter `x`, not `rx`. A binding's own name is in scope in its body for these clashes: `year := /(?<year>\\d{4})/` is the error (ruled, binding-names-own-group; lib/builtin/pattern)."""
B_NEW = """- No shadowing (ruled, no-shadowing): in any scope a binding, a parameter (`->a`, `<-r` too) or a label may not reuse
  a name in scope where it is written (an imported name, a `{*}` name or a named import; `pcrec`; a program binding; a macro's name; an enclosing parameter or hole binding; a label set in scope; `pcrec` and a hole binding by the manager's reading): a
  compile error naming the outer name, asking for a rename (the manager's reading). A callee's parameters and a named
  argument's name (`range(lo := 1)`) are not in the caller's scope (ruled, as asked). One label set twice is no reuse (ruled, as asked: "one label, two settings, not shadowing"); nor is a symbol's own setting in its body, a symbol being the label its body sets (the manager's reading; core/operators/bindings/label-variables); nor is a use of a name, a recursive macro's own name in its body included (the manager's reading). Two labels of one last name under different parents in one definition (`[y = /(?<v>\\d)/] .. "-" .. [m = /(?<v>\\d)/]`) are UNDECIDED (label-paths, asked; six printed lines rest on it: the details entry). One name bound twice in one program (`x := /a/` and `x := /b/`) is the error, a program's bindings being in scope throughout (core/operators/statements; the manager's reading). `rx` being a `{*}` name, no parameter is named `rx`; examples name it `x`.
  A binding's own name is in scope in its body (core/operators/statements; the manager's reading): `year := /(?<year>\\d{4})/` is the error (ruled, binding-names-own-group; lib/builtin/pattern); what a use of the name there means is binding-own-name, not stated."""
base('core', 'core/operators/bindings', B_OLD, B_NEW, 'A1, A2, A3 (RUL-1, RUL-2), A4, A5, A7 (GEN-6 (b)), U1',
     'the no-shadowing bullet: the outer names listed as asked (an imported name, `pcrec`, a hole binding, a label); the ruled "one label set twice" marked ruled apart from the readings; a symbol\'s own setting exempted (A1); a use of a name no reuse, what it means not stated (A2); the label-paths cell UNDECIDED (A5); one name bound twice the error (A7); `rx` never a parameter as a consequence (U1); the own-name clause separates scope from meaning (A2, RUL-1)')

LV_OLD = "A symbol is the label its body sets, not a binding there: one-label-rule and one-kind-per-name do not reach the body's own setting of it (the manager's reading)."
LV_NEW = "A symbol is the label its body sets, not a binding there: one-label-rule, one-kind-per-name and no-shadowing do not reach the body's own setting of it, that setting being the one label, not a reuse (the manager's reading; the asked \"one label, two settings, not shadowing\")."
base('core', 'core/operators/bindings/label-variables', LV_OLD, LV_NEW, 'A1', 'the exemption names no-shadowing too')
base('core', 'core/operators/bindings/label-variables', "Two symbols sent one name set one label twice: not shadowing.",
     "Two symbols sent one name set one label twice: not shadowing (ruled, as asked).", 'A3 (RUL-2)', 'the asked "one label set twice" marked ruled')

base('core', 'core/operators/bindings/label-needs-mark',
     "  a symbol `->l` is the label the body sets, not a binding there, so neither rule reaches it (the manager's readings;",
     "  a symbol `->l` is the label the body sets, not a binding there, so neither rule, nor no-shadowing, reaches it (the manager's readings;",
     'A1 (lesson 1)', 'the exemption lists no-shadowing too')

base('core', 'core/operators/statements',
     "`pcrec.some(…)`, `pcrec.sys.options.on(…)` (core/modules/default-set/members); no word is reserved (the manager's\n  reading).",
     "`pcrec.some(…)`, `pcrec.sys.options.on(…)` (core/modules/default-set/members); no keyword is reserved, and `pcrec` can never be reused (no-shadowing) (the manager's\n  readings).",
     'A7 (GEN-6 (c))', '"no word is reserved" restated: `pcrec` is never reusable')

base('core', 'core/operators/bindings/call-forms',
     "Two heads for one name: modes: a compile error (`R(rx.digit)`, R(x) := `/${x}/`, R(x, y) := `/${x}${y}/`: one head per name, no overloading).",
     "Two heads for one name: modes: a compile error (`R(rx.digit)`, R(x) := `/${x}/`, R(x, y) := `/${x}${y}/`: one head per name, no overloading; the general rule is no-shadowing, core/operators/bindings, this line its message: the manager's reading).",
     'A7 (GEN-6 (a))', 'the two-heads line cites no-shadowing as the general rule, keeping "no overloading" as its message')

base('core', 'core/modules/all-symbols',
     "  it can break a program that used `{*}`: a label set to that name (`[range = …]`, `(?<range>…)`) becomes a compile error (ruled, clash-spread-names and one-label-rule: the accepted cost of `{*}`, core/modules/default-set).",
     "  it can break a program that used `{*}`: a binding, a parameter or a label of that name (`count := …`, `[range = …]`, `(?<range>…)`) becomes a compile error (ruled, clash-spread-names, one-label-rule and no-shadowing: the accepted cost of `{*}`, core/modules/default-set).",
     'A6 (GEN-5)', 'the cost sentence counts bindings and parameters too (no-shadowing)')

DS_OLD = """- A program's own binding or parameter named like a name the line brings (`date := …`, a parameter `text`) is a
  compile error, not the two-spreads error (ruled, no-shadowing: core/operators/bindings; `pcrec` alike, a reading);"""
DS_NEW = """- A program's own binding or parameter named like a name the line brings (`date := …`, a parameter `text`), or like a name a named import list brings (`{sys, rx, range} := pcrec`, then `range := …`), is a
  compile error, not the two-spreads error (ruled, no-shadowing: core/operators/bindings; `pcrec` alike, a reading); pcrec's own library file has its own names in scope, so a provided head names no parameter after one (the manager's reading);"""
base('core', 'core/modules/default-set', DS_OLD, DS_NEW, 'A4, A6 (GEN-3)', 'a named import list\'s names listed (A4); pcrec\'s own library file has its own names in scope (GEN-3, the manager\'s reading)')
base('core', 'core/modules/default-set',
     "and a name a later release adds can so break a `{*}` program: the accepted cost",
     "and a name a later release adds can so break a `{*}` program, through a binding, a parameter or a label of its name (one-label-rule, no-shadowing): the accepted cost",
     'A6 (GEN-5)', 'the cost counts bindings and parameters too')
base('core', 'core/modules/default-set',
     "- Every example in these documents assumes `{*} := pcrec` first and calls the first level bare.\nmodes: n/a (no matching involved)",
     "- Every example in these documents assumes `{*} := pcrec` first and calls the first level bare.\nA binding named like a brought name: modes: a compile error (`count .. \" items\"`, count := `/\\d+/`: under `{*} := pcrec` `count` is a name the line brings: rename the binding or name the imports)\nmodes: n/a (no matching involved)",
     'A9', 'a printed error line: a binding named like a name `{*}` brings (no-shadowing)')

ER_OLD = "a name reused where it is already in scope: a binding, a parameter (a symbol, a reference) or a label over a program binding, a macro's name, a name `{*}` brings or an enclosing definition's parameter (ruled, no-shadowing; it names the outer name and asks for a rename, the manager's reading)"
ER_NEW = "a name reused where it is already in scope: a binding or a parameter (a symbol, a reference) over an imported name (a `{*}` name or a named import), `pcrec`, a program binding, a macro's name, or an enclosing parameter or hole binding (ruled, no-shadowing; it names the outer name and asks for a rename, the manager's reading; a label over a name in scope is one-label-rule's clause above)"
base('core', 'core/diagnostics/errors', ER_OLD, ER_NEW, 'A4, A7 (GEN-4)', 'the no-shadowing clause: "or a label" dropped (labels are one-label-rule\'s clause); the outer names listed as asked')

# ======================= library.md =======================
PT_OLD = "A binding naming its own group (`year := /(?<year>\\d{4})/`) is a compile error (ruled, binding-names-own-group): the binding's own name is in scope in its body for name clashes, so one-label-rule decides it, a part label `[year = …]` or a label-only group `(?<:year>…)` in the body alike; the message names the binding and asks to rename the group or the binding (the manager's readings); what a self-reference means stays binding-own-name."
PT_NEW = "A binding naming its own group (`year := /(?<year>\\d{4})/`) is a compile error (ruled, binding-names-own-group; the line \"A binding naming its own group\"): the binding's own name is in scope in its body (core/operators/statements), so one-label-rule decides it, a part label `[year = …]` or a label-only group `(?<:year>…)` in the body alike; the message names the binding and asks to rename the group or the binding (the manager's readings); what a use of the name there means is binding-own-name, not stated."
base('library', 'lib/builtin/pattern', PT_OLD, PT_NEW, 'A2, A3 (RUL-8)', 'scope separated from meaning: "for name clashes" dropped, binding-own-name "not stated"')
PT_LAST = "Own name, the meaning to come (under construction): WHOLE `aabb` HOLDS, `aab` FAILS / SEARCHED `xaaabbb` `aaabbb`@1 / FIND-ALL `ab aabb aab` [`ab`@0, `aabb`@3, `ab`@9] (`[x = \"a\" .. x? .. \"b\"]` is `(?<x>a(?&x)?b)`; today the diagnostic \"recursion: under construction\")"
base('library', 'lib/builtin/pattern', PT_LAST,
     PT_LAST + "\nA binding naming its own group: modes: a compile error (`year & (year.year: < 2000)`, year := `/(?<year>\\d{4})/`: the group `year` is set inside the binding `year`, whose own name is in scope in its body: rename the group or the binding)",
     'A9', 'a printed error line: the ruled example of binding-names-own-group')
base('library', 'lib/records/records',
     "`file.records(text, x)` is an rx whose array has one item per compile-time match of the item rx over a compile-time text.",
     "`file.records(t, x)` is an rx whose array has one item per compile-time match of the item rx `x` over a compile-time text `t`.",
     'A6 (GEN-3)', 'the head\'s parameter `text` (a `{*}` name, in scope in pcrec\'s own file: the manager\'s reading) renamed `t`')

# ======================= parked.md =======================
SY_OLD = """  (`[range = …]`, `(?<range>…)`: one-label-rule), is a compile error (ruled, clash-spread-names); the option's spelling and reach are open."""
SY_NEW = """  (`[range = …]`, `(?<range>…)`: one-label-rule), is a compile error (ruled, clash-spread-names); so is a binding, a parameter or a symbol of its name (ruled, no-shadowing), a larger population a release adding a name can break; whether the option reaches those too is open (the manager's reading), as are its spelling and reach."""
base('parked', 'parked/ideas/spread-names-yield', SY_OLD, SY_NEW, 'A6 (GEN-5)', 'the Today bullet counts bindings, parameters and symbols (no-shadowing)')

# ======================= details: marks, readings, rulings =======================
APPLIED = ' [APPLIED 2026-12-03 by no-shadowing: the sentence "A name may be shadowed" replaced by the ban (core/operators/bindings); review r157 A6 (GEN-1)]'
SAW = 'which stays as written: asked as no-shadowing\n'
rep('core_details', SAW, SAW[:-1] + APPLIED + '\n', 4, 'A6 GEN-1 x4')
rep('library_details', SAW, SAW[:-1] + APPLIED + '\n', 1, 'A6 GEN-1 x1')

rep('core_details', "a hole's own binding, its scope the hole (core/operators/statements, `${ d := /\\d/ ; d .. \"-\" .. d }`; \"an inner binding … hides the outer one inside its scope\", core/operators/bindings)",
    "a hole's own binding, its scope the hole (core/operators/statements, `${ d := /\\d/ ; d .. \"-\" .. d }`; \"an inner binding … hides the outer one inside its scope\", core/operators/bindings [this cited base sentence REMOVED 2026-12-03 by no-shadowing: replaced by the ban; review r157 A6 (GEN-2)])",
    1, 'A6 GEN-2 (a)')
rep('core_details', "- the binding-hides-label warning is the owner's 2026-11-13 \"Warn (or error) on hiding label\", read as a warning — UNTESTED.",
    "- [ANSWERED 2026-12-03 by one-kind-per-name and no-shadowing: an error, not a warning; the warning has no row (review r157 A6 (GEN-2))] the binding-hides-label warning is the owner's 2026-11-13 \"Warn (or error) on hiding label\", read as a warning — UNTESTED.",
    1, 'A6 GEN-2 (b)')

# A3 (RUL-1): the BNOG general clause marked a reading at core/operators/bindings
rep('core_details', "RULED: a binding's own name is in scope in its body for name clashes (one-label-rule, one-kind-per-name, no-shadowing).",
    "RULED: the example, `year := /(?<year>\\d{4})/`, is a compile error (the record's class line: RULING, the example is a compile error); that a binding's own name is in scope in its body for name clashes (one-label-rule, one-kind-per-name, no-shadowing) is the manager's reading (review r157 A3 (RUL-1)).",
    1, 'A3 RUL-1')
# A3 (RUL-6): the asked examples were the manager's
rep('core_details', "is a compile error (his example `count := /\\d+/` under `{*}`).",
    "is a compile error (the asked example `count := /\\d+/` under `{*}`, the manager's: review r157 A3 (RUL-6)).", 1, 'A3 RUL-6 default-set')
rep('core_details', "Two printed lines added (his example: the parameter `n` over the binding `n`, a compile error; the parameter renamed `p`, run).",
    "Two printed lines added (the asked example, the manager's (review r157 A3 (RUL-6)): the parameter `n` over the binding `n`, a compile error; the parameter renamed `p`, run).", 1, 'A3 RUL-6 bindings history')

# A10 (GRID-7) + A2: the no-shadowing reading 2 restated (its ground; not "under construction")
rep('core_details', "- (no-shadowing, reading 2) a recursive macro's own name in its body is not shadowing — SUPPORTED by the documents: the rule names what is WRITTEN",
    "- (no-shadowing, reading 2) a recursive macro's own name in its body is not shadowing — SUPPORTED by the documents' words (no run): the rule names what is WRITTEN", 1, 'A10 reading 2 verdict word')
rep('core_details', "and lib/builtin/pattern's own-name sentence (UNDER CONSTRUCTION) is unchanged (docs/dev/lanes/predfold1203b_evidence/predfold1203b_model.py NAMEGRID1203B, the own-name rows).",
    "and lib/builtin/pattern's own-name sentence (a LABEL's own name, under construction) is unchanged [review r157 A10 (GRID-7): the grid cited until then restates the reading and cannot support it; review r157 A2: what such a use MEANS is binding-own-name, not stated, not under construction].", 1, 'A10/A2 reading 2 ground')
# GEN-3 at reading 4
rep('core_details', "Open edge, the manager's reading: a library file sees pcrec's names bare only by its own `{*} := pcrec` line (parked/ideas/namespace-node).",
    "Open edge, the manager's reading: a library file sees pcrec's names bare only by its own `{*} := pcrec` line (parked/ideas/namespace-node). [review r157 A6 (GEN-3), the manager's reading: pcrec's own library file has its own names in scope, so a provided head naming a parameter after one of them is the error there too; the census of library.md, parked.md and their details' live items (predfix157_model.py NEGSWEEP157): one head, `file.records(text, x)` (lib/records/records), renamed `file.records(t, x)`, and one readings body, `padded(rx, n)` (lib/modifiers/padded), renamed `padded(x, n)`; his quoted `any_case(rx)` kept (his words); none could not be renamed.]",
    1, 'A6 GEN-3 reading 4')

NEWREAD = """- (review r157 A1, the manager's reading, to tell) a symbol is the label its body sets ("one label with two names", symbol-two-names), so its body's setting `[a = …]` under `->a` is that one label set, not a reuse: no-shadowing does not reach it, nor one-label-rule nor one-kind-per-name — SUPPORTED by the documents' words (no run): the asked "one label, two settings, not shadowing" and symbol-two-names' "one label with two names"; the printed symbol lines resting on it RUN unchanged ("Read by its body and by the caller", "Two symbols sent one name": predfix157_model.py NAMEGRID157).
- (review r157 A2, the manager's reading, to tell) a binding's own name is in scope in its body (core/operators/statements, "in scope over the whole program, before its own line as after"); what a use of it there MEANS is binding-own-name, not stated; the record's "under construction" for it was the manager's phrasing — SUPPORTED by the documents' words (no run): lib/builtin/pattern's "a binding naming itself (`A := "a" .. A? .. "b"`) is not stated (binding-own-name, …)".
- UNDECIDED (review r157 A5; asked as label-paths) a label written under a last name already set at another path in the same definition, `ymd := [y = /(?<v>\\d)/] .. "-" .. [m = /(?<v>\\d)/]`: two labels (`ymd.y.v`, `ymd.m.v`, "two full paths" by same-path-last) or a reuse of a label set in scope? The manager's lean: a label is in scope by its full path, so two labels, neither a reuse (their bare read is same-path-last's error). Six printed legal lines rest on it: "A part label over an expression in an argument" (core/patterns/atomic), "A loop around an alternation, the array form" (core/labels/rule/one-path), "Across `|`", "Across a sequence, the full path" and "Through a part label inside the binding" (core/labels/export/flat-read-outside), "One alternative labelled" (core/operators/precedence): each RUN unchanged (predfix157_model.py NAMEGRID157); under the lean none moves, under a reuse reading all six become compile errors.
- UNDECIDED (review r157 A11) a parameter of a nested definition over an enclosing parameter: no definition inside a definition is defined or printed, so the cell has no construct; no-shadowing's letter ("an enclosing parameter") would make it the error.
- UNDECIDED (review r157 A11) a label named `pcrec` (`[pcrec = …]`): one-label-rule needs a binding in scope, and `pcrec` is a binding only by inference from the name-kind table ("binding | a provided name"); no-shadowing's "`pcrec` … by the manager's reading" would make it the error.
- (review r157 A7 (GEN-6 (b)), the manager's reading) one name bound twice in one program (`x := /a/` and `x := /b/`) is no-shadowing's error, a program's bindings being in scope throughout (core/operators/statements) — SUPPORTED by the documents' words (no run).
- (review r157 A6 (EX-1, GEN-3)) readings dated before 2026-12-03 that bind or label `date` or name a parameter `rx` are read renamed (`ymd`, `x`): under `{*} := pcrec` both are names in scope (no-shadowing, one-label-rule); no answer moves (a name does not enter the regex). The live readings that were twins of renamed base lines are renamed (fix.py; predfix157_model.py RENAME157); the residue, read renamed by this item: core/labels/rule/gates, core/labels/rule/one-path, core/labels/rule/argument-place, core/labels/export/named-list, core/labels/paths, core/labels/paths/call-prefix, core/labels/paths/closed-argument, core/conditions/match-so-far (predfix157_model.py NEGSWEEP157 holds the list equal to the census)."""
ANCH = "- (no-shadowing, reading 5) a symbol parameter `->l` named like a binding or a `{*}` name in scope at its definition is the error"
k = T['core_details'].index(ANCH); e = T['core_details'].index('\n', k)
T['core_details'] = T['core_details'][:e + 1] + NEWREAD + '\n' + T['core_details'][e + 1:]; LOG.append('INSERT core_details core/operators/bindings readings: 7 items (A1, A2, A5, A11 x2, A7, A6)')

# library_details: BNOG readings 1 and 2 (A2, A3 RUL-7, A10)
rep('library_details', "- (binding-names-own-group, the manager's reading 1) the binding's own name is in scope in its body for name clashes only; what a self-reference MEANS stays binding-own-name (under construction) — SUPPORTED by the record (the RULING's class line) and the grid (docs/dev/lanes/predfold1203b_evidence/predfold1203b_model.py NAMEGRID1203B: the binding being defined, 5 spellings x 5 read kinds, each the error; the own-name use row still UNDER CONSTRUCTION).",
    "- (binding-names-own-group, the manager's reading 1) the binding's own name is in scope in its body for name clashes; what a self-reference MEANS stays binding-own-name, not stated — SUPPORTED by the record (the RULING's class line: the example is a compile error) [review r157 A2 (RUL-4, RUL-8): \"only\" dropped, the name being in scope in its body (core/operators/statements) and its MEANING not stated; \"under construction\" was the manager's phrasing; review r157 A10 (GRID-7): the grid, cited until then, restates the reading and cannot support it].",
    1, 'A2/A10 BNOG reading 1')
rep('library_details', "- (binding-names-own-group, reading 2) a part label `[year = …]` in the body and a symbol or label-only group `(?<:year>…)` are the same error — SUPPORTED: one-label-rule covers every spelling that sets a label (`[x = …]`, `(?<x>…)`, `(?<:x>…)`, `(?P<x>…)`, `(?'x'…)`), the grid's five spellings.",
    "- (binding-names-own-group, reading 2) a part label `[year = …]` in the body and a label-only group `(?<:year>…)` are the same error — SUPPORTED by the documents' words (no run): one-label-rule covers every spelling that sets a label (`[x = …]`, `(?<x>…)`, `(?<:x>…)`, `(?P<x>…)`, `(?'x'…)`) [review r157 A3 (RUL-7): the record's reading says \"a symbol or label-only group\"; \"symbol\" was the manager's loose wording for the label-only group, dropped; review r157 A10: \"the grid's five spellings\" dropped as support].",
    1, 'A3 RUL-7 BNOG reading 2')

# ======================= A6 renames (token only) =======================
rename_line('core_details', "the dropped-dot slip `date.month` for `date..month`", [('`date.month` for `date..month`', '`ymd.month` for `ymd..month`', 1)], 'A6 (EX-1)')
rename_line('core_details', "outside a binding the view is the inside view less the private names, so a read of `v` outside `date := [y = year]",
            [('the `date` example', 'the `ymd` example', 1), ('`date.v` skips', '`ymd.v` skips', 1), ('write `date.m.v`', 'write `ymd.m.v`', 1),
             ('outside `date := [y = year]', 'outside `ymd := [y = year]', 1), ('spelled `date.v`', 'spelled `ymd.v`', 1)], 'A6 (EX-1)')
rename_line('core_details', "(e) the list gives the part no path name — SUPPORTED as run (`date.isodate.month` refused, LIST).", [('`date.isodate.month`', '`ymd.isodate.month`', 1)], 'A6 (EX-1)')
rename_line('core_details', "- a placed PATH makes no implicit label; to read a placed part, label it (`[y = date.year]`)", [('`[y = date.year]`', '`[y = ymd.year]`', 1)], 'A6 (EX-1)')
rename_line('core_details', "- `$date.year` stays the VALUE read", [('`$date.year`', '`$ymd.year`', 1)], 'A6 (EX-1)')
rename_line('core_details', "- line 3's example re-spelled with the condition over the part written in place (`date := [year", [('(`date := [year = ', '(`ymd := [year = ', 1)], 'A6 (GEN-3; his `date := isodate …` kept, his words)')
rename_line('core_details', "(no reference lists; `<-date` and a missing `date.year`, review r141 C22)", [('`<-date` and a missing `date.year`', '`<-ymd` and a missing `ymd.year`', 1)], 'A6 (GEN-3)')
rename_line('parked_details', "        `date := [y = year] SEQ \"-\" SEQ [m = month]`, `date.v` is a compile error", [('`date := [y = year]', '`ymd := [y = year]', 1), ('`date.v` is', '`ymd.v` is', 1)], 'A6 (EX-1)')
rename_line('parked_details', "the bare `v` refused since label-reference, 2026-11-22): write `date.m.v`; outside", [('write `date.m.v`', 'write `ymd.m.v`', 1)], 'A6 (EX-1)')
rename_line('parked_details', "        `date := year SEQ \"-\" SEQ month` there is no `v` at all.", [('`date := year SEQ', '`ymd := year SEQ', 1)], 'A6 (EX-1)')
rename_line('library_details', "- the two-argument body `padded(rx, n) := (rx & /(?s:.){${n},}/) | (/0*${rx}/ & /(?s:.){${n}}/)`",
            [('`padded(rx, n) := (rx & /(?s:.){${n},}/) | (/0*${rx}/ & /(?s:.){${n}}/)`', '`padded(x, n) := (x & /(?s:.){${n},}/) | (/0*${x}/ & /(?s:.){${n}}/)`', 1)], 'A6 (GEN-3)')

# ======================= A12 =======================
rep('core_details', 'relaxable)"))', 'relaxable)")', 16, 'A12 x16')
rep('parked_details', 'relaxable)"))', 'relaxable)")', 3, 'A12 x3')

# ======================= details history lines =======================
def add_history(dname, tag, line):
    t = T[dname]; m = re.search(r'^## ' + re.escape(tag) + ' — .*$', t, re.M); assert m, tag
    nx = t.find('\n## ', m.end()); end = nx if nx >= 0 else len(t)
    seg = t[m.start():end]; body = seg.rstrip('\n'); tail = seg[len(body):]
    if '\nhistory:' not in seg: body += '\nhistory:'
    T[dname] = t[:m.start()] + body + '\n' + line + tail + t[end:]; LOG.append('HISTORY %s %s' % (dname, tag))
DET = {'core': 'core_details', 'lib': 'library_details', 'parked': 'parked_details'}
H = '- 2026-12-03 (lane predfix157, review r157 %s; record "%s"): %s'
for tag, ops in BASEHIST.items():
    items = ', '.join(dict.fromkeys(i for i, _, _ in ops))
    what = '; '.join('%s; until then, verbatim: "%s"' % (w, norm(o)) for _, w, o in ops)
    add_history(DET[tag.split('/')[0]], tag, H % (items, MGR, what))
DETHIST = {
    ('core_details', 'core/operators/bindings'): ('A1, A2, A3, A5, A6, A7, A10, A11, A12, U1', 'readings: seven items added after reading 5 (A1 and A2 the manager\'s readings, to tell; A5 UNDECIDED, asked as label-paths, naming its six printed lines; A11 two UNDECIDED cells; A7 one name bound twice; A6 the dated item for readings read renamed, with its residue list); reading 2\'s verdict "SUPPORTED by the documents" restated "by the documents\' words (no run)" and its grid cite replaced (A10, A2); reading 4 gains the GEN-3 census; the binding-names-own-group rulings item restated to the example (RUL-1); the one-kind-per-name rulings item marked APPLIED (GEN-1); the history item "his example" restated "the asked example, the manager\'s" (RUL-6); the parenthesis of the predfold1203b history items (A12)'),
    ('core_details', 'core/modules/default-set'): ('A3 (RUL-6)', 'the no-shadowing rulings item: "his example" restated "the asked example, the manager\'s"'),
    ('core_details', 'core/labels/paths/argument-default'): ('A6 (GEN-1, GEN-2)', 'the one-kind-per-name rulings item marked APPLIED; one-label-rule reading (2)\'s cite of the removed base sentence marked'),
    ('core_details', 'core/diagnostics/errors'): ('A6 (GEN-1)', 'the one-kind-per-name rulings item marked APPLIED'),
    ('core_details', 'core/diagnostics/warnings'): ('A6 (GEN-1, GEN-2)', 'the one-kind-per-name rulings item marked APPLIED; the binding-hides-label reading marked ANSWERED'),
    ('library_details', 'lib/builtin/pattern'): ('A2, A3 (RUL-7), A6 (GEN-1), A10', 'the one-kind-per-name rulings item marked APPLIED; binding-names-own-group readings 1 and 2 restated ("only" and "under construction" dropped; "symbol" dropped as the manager\'s loose wording; the grid no longer cited as support)'),
}
for (dn, tag), (items, what) in DETHIST.items():
    add_history(dn, tag, H % (items, MGR, what))
RNHIST = {}
for f, old, new, items in RENAMES:
    tg = None
    for l in T[f][:T[f].index(new)].split('\n'):
        m = re.match(r'^## (\S+) — ', l)
        if m: tg = m.group(1)
    RNHIST.setdefault((f, tg), []).append(items)
for (f, tg), its in RNHIST.items():
    add_history(f, tg, H % (', '.join(dict.fromkeys(its)), MGR, '%d line(s) of this entry renamed, program text only (`date` to `ymd`, a parameter `rx` to `x`): under `{*} := pcrec` the old name is in scope (no-shadowing); each changed line is the cut\'s (05e78dac4) with only those tokens changed (fix.py; predfix157_model.py RENAME157); no answer moves' % len(its)))

for k, v in FN.items():
    open(os.path.join(DP, v), 'w', encoding='utf-8').write(T[k])
with open(os.path.join(HERE, 'renames.tsv'), 'w', encoding='utf-8') as fh:
    fh.write('# fix.py\'s token renames: file<TAB>old line<TAB>new line (RENAME157 reads this file)\n')
    for f, old, new, items in RENAMES: fh.write('%s\t%s\t%s\n' % (f, old, new))
for l in LOG: print(l)
print('fix.py: %d operations, %d renamed lines, %d history lines' % (len(LOG), len(RENAMES), sum(1 for l in LOG if l.startswith('HISTORY'))))

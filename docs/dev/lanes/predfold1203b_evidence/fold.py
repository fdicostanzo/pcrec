#!/usr/bin/env python3
r"""fold.py -- lane predfold1203b, step 2 (run once, after rename.py, at daaee05b3): the owner's ruling no-shadowing
folded into the predicate documents. Base restatements (core/operators/bindings, core/modules/default-set,
core/diagnostics/errors, core/operators/bindings/label-variables, core/labels/paths/placed-part,
parked/ideas/namespace-node); details: the rulings items (RUL at its four tags, the DISCUSSION at its three, the
naming-pass item (5) marked REVERSED), the readings with verdicts, the predecessor's NOT APPLIED item and default-set's
shadow reading marked, a history item per base change carrying the replaced text verbatim, and a history item on every
entry whose piece rename.py touched. Every replacement asserts its old text occurs exactly once."""
import os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
DP = os.path.join(ROOT, 'docs/design/predicates/')
T = {n: open(DP + n + '.md', encoding='utf-8').read() for n in ('core', 'core_details', 'library', 'library_details', 'parked', 'parked_details')}
RUL = "2026-12-03 OWNER RULING — no-shadowing: yes (no name in scope is reused; naming-pass (5) reversed; relaxable)"
DISC = "2026-12-03 OWNER DISCUSSION — no-shadowing: scope of the ban (imported functions' argument names out; label symbols in)"
NP = "2026-12-01 OWNER RULING — naming-pass: adopt the set"
W_RUL = "no-shadowing: yes. It's a ruling that can be relaxed."
W_DISC = "no-shadowing: this does not include argument names provided by imported functions correct? It would include label symbols"
LANE = '2026-12-03 (lane predfold1203b; record "%s")' % RUL

def rep(name, old, new):
    k = T[name].count(old); assert k == 1, (name, k, old[:90]); T[name] = T[name].replace(old, new)

# ---------------- base: core/operators/bindings ----------------
B_OLD = ("- A name may be shadowed: an inner binding or parameter of any name, a provided one included, hides the outer one\n"
         "  inside its scope (ordinary scoping; the documents' examples name a pattern parameter `x`, not `rx`).\n")
B_NEW = ("- No shadowing (ruled, no-shadowing): in any scope a binding, a parameter (`->a`, `<-r` too) or a label may not reuse\n"
         "  a name in scope where it is written (a program binding, a macro's name, a `{*}` name, an enclosing parameter): a\n"
         "  compile error naming the outer name, asking for a rename (the manager's reading). A callee's parameters and a named\n"
         "  argument's name (`range(lo := 1)`) are not in the caller's scope; one label set twice, and a recursive macro's own\n"
         "  name in its body (under construction), are no reuse (the manager's reading). Examples name a parameter `x`, not `rx`.\n")
rep('core', B_OLD, B_NEW)
rep('core', '### Bindings and macros   [core/operators/bindings]   ruled 2026-11-22', '### Bindings and macros   [core/operators/bindings]   ruled 2026-12-03')
EX_OLD = "WHOLE `1,2` HOLDS / SEARCHED `x1,2` `1,2`@1 / FIND-ALL `1,2 3,3` [`1,2`@0, `3,3`@4] (`pair(p) := /${p},${p}/`, `pair(/\\d/)` is `(?:\\d),(?:\\d)`)\n"
EX_NEW = EX_OLD + (
    "A parameter reusing a binding: modes: a compile error (`pair(/[a-z]/) .. \":\" .. n`, n := `/\\d+/`, pair(n) := `/${n}-${n}/`: at pair's head, `n` is a binding in scope: rename the parameter)\n"
    "The parameter renamed: WHOLE `a-b:12` HOLDS, `a-b:x` FAILS, `1-2:12` FAILS / SEARCHED `x-1:2 a-b:34` `a-b:34`@6 / FIND-ALL `a-b:1 c-d:x e-f:22` [`a-b:1`@0, `e-f:22`@12] (`pair(/[a-z]/) .. \":\" .. n`, n := `/\\d+/`, pair(p) := `/${p}-${p}/`)\n")
rep('core', EX_OLD, EX_NEW)

# ---------------- base: core/modules/default-set ----------------
D_OLD = ("- A program's own binding or parameter named like a name the line brings (`date := …`, a parameter `text`) hides\n"
         "  it, by the shadow rule (the inner name wins, core/operators/bindings): legal, and not the two-spreads error. A\n"
         "  label is never set under a name the line brings (one-label-rule, the next bullet), so a bare name is never both a\n"
         "  label and a binding in scope (ruled, one-kind-per-name; bare-label-clash has no case left: lib/builtin/pattern).\n")
D_NEW = ("- A program's own binding or parameter named like a name the line brings (`date := …`, a parameter `text`) is a\n"
         "  compile error, not the two-spreads error (ruled, no-shadowing: core/operators/bindings; `pcrec` alike, a reading);\n"
         "  its message names the brought name and asks for a rename or a named import list (the manager's reading). A\n"
         "  label is never set under a name the line brings (one-label-rule, the next bullet), so a bare name is never both a\n"
         "  label and a binding in scope (ruled, one-kind-per-name; bare-label-clash has no case left: lib/builtin/pattern).\n")
rep('core', D_OLD, D_NEW)
rep('core', '### The default-imported set   [core/modules/default-set]   ruled 2026-12-02', '### The default-imported set   [core/modules/default-set]   ruled 2026-12-03')

# ---------------- base: core/diagnostics/errors (a row after the one-kind row) ----------------
m = re.search(r'^(\| `pattern\(\$x\)` \(it names `pattern\(x\)`\);.*?)( \| lib/builtin/pattern, .*) \|\n', T['core'], re.M); assert m
ROW_ADD = ("; a name reused where it is already in scope: a binding, a parameter (a symbol, a reference) or a label over a "
           "program binding, a macro's name, a name `{*}` brings or an enclosing definition's parameter (ruled, no-shadowing; "
           "it names the outer name and asks for a rename, the manager's reading)")
T['core'] = T['core'][:m.start()] + m.group(1) + ROW_ADD + m.group(2) + ', core/operators/bindings, core/modules/default-set |\n' + T['core'][m.end():]

# ---------------- base: label-variables ----------------
LV_OLD = "- After `S(->x)` the caller's `x` is a label like one it wrote itself: a reference argument may send it, and a declined symbol has no name to send (reference-forms line 3; core/operators/bindings/reference-call).\n"
LV_NEW = LV_OLD + ("- A symbol is a parameter: `->a` may not reuse a name in scope where its definition is written (ruled, no-shadowing, "
                   "his \"It would include label symbols\"); the caller's `->x` sets a label `x` in the caller, under one-label-rule and "
                   "one-kind-per-name (the manager's reading). Two symbols sent one name set one label twice: not shadowing.\n")
rep('core', LV_OLD, LV_NEW)
rep('core', '### A symbol: the caller gets a label set in the callee   [core/operators/bindings/label-variables]   ruled 2026-11-28',
    '### A symbol: the caller gets a label set in the callee   [core/operators/bindings/label-variables]   ruled 2026-12-03')

# ---------------- base: placed-part (his example's name) ----------------
PP_OLD = "- Line 3's example runs with the condition written over the labelled part, `ymd`'s own `year`, in place (a program must name `isodate.year` under label-reference): the placed part is still any four digits.\n"
PP_NEW = "- Line 3's example runs with the condition written over the labelled part, `ymd`'s own `year`, in place (a program must name `isodate.year` under label-reference): the placed part is still any four digits. His `date` is printed `ymd`: under `{*} := pcrec` `date` is in scope (no-shadowing; the manager's rename).\n"
rep('core', PP_OLD, PP_NEW)

# ---------------- base: parked namespace-node ----------------
rep('parked', "with its edges: two libraries' files of one name, import cycles, a library `rx` hiding pcrec's.",
    "with its edges: two libraries' files of one name, import cycles, a library `rx` beside pcrec's.")
NN_OLD = ("- Unstated today: two libraries with a file of one name, an import cycle, a library binding `rx` that hides\n"
          "  pcrec's `rx` without a word.\n")
NN_NEW = ("- Unstated today: two libraries with a file of one name, an import cycle. A library binding `rx` no longer hides\n"
          "  pcrec's without a word (no-shadowing, ruled): it is the error in a library file that spreads pcrec, and a program\n"
          "  spreading both has the two-spreads error (the manager's reading; a file is checked against its own names).\n")
rep('parked', NN_OLD, NN_NEW)

# ---------------- details helpers ----------------
def ent_span(name, tag):
    t = T[name]; m = re.search(r'^## ' + re.escape(tag) + ' — .*$', t, re.M); assert m, tag
    e = t.find('\n## ', m.end()); return m.start(), (e + 1 if e > 0 else len(t))
def field_insert(name, tag, fld, text, at_end=True):
    s, e = ent_span(name, tag); seg = T[name][s:e]
    fields = ['slugs', 'rulings', 'rejected', 'readings', 'evidence', 'history']
    k = seg.find('\n%s:' % fld)
    if k < 0:
        assert fld == 'history', (tag, fld); seg = seg.rstrip('\n') + '\nhistory:\n' + text + '\n' + ('\n' if e < len(T[name]) else '')
    else:
        nxt = [seg.find('\n' + f + ':', k + 1) for f in fields]; nxt = [x for x in nxt if x > k]
        end = min(nxt) if nxt else len(seg.rstrip('\n'))
        seg = seg[:end] + '\n' + text + seg[end:]
    T[name] = T[name][:s] + seg + T[name][e:]
def slug_add(name, tag, slug):
    s, e = ent_span(name, tag); seg = T[name][s:e]
    m = re.search(r'^slugs:(.*)$', seg, re.M); assert m, tag
    cur = m.group(1).strip(); new = 'slugs: ' + (cur + ' ' if cur else '') + slug
    T[name] = T[name][:s] + seg[:m.start()] + new + seg[m.end():] + T[name][e:]
def item_mark(name, tag, start, prefix):
    s, e = ent_span(name, tag); seg = T[name][s:e]; k = seg.count('\n' + start); assert k == 1, (tag, k, start[:60])
    T[name] = T[name][:s] + seg.replace('\n' + start, '\n' + start[:2] + prefix + ' ' + start[2:], 1) + T[name][e:]

RITEM = '- 2026-12-03 "%s" (record: "%s")' % (W_RUL, RUL)
DITEM = '- 2026-12-03 (class: DISCUSSION) "%s" (record: "%s")' % (W_DISC, DISC)
# core/operators/bindings
slug_add('core_details', 'core/operators/bindings', 'no-shadowing')
field_insert('core_details', 'core/operators/bindings', 'rulings', RITEM + (
    "; RULED: within any scope a binding, a parameter (symbols included) or a label may not reuse a name already in scope where "
    "it is written; names inside another definition are not in the caller's scope; an imported function's own name is; one label "
    "set twice is not shadowing. Class: RULING + OBSERVATION (conservative-first: relaxable).\n" + DITEM +
    "; his two scope questions, answered by the manager as readings and confirmed by the RULING's statement: an imported "
    "function's parameter names and a named argument's name are out; a symbol `->l` is in.\n"
    '- 2026-12-01 "Adopt the set" (record: "%s"); item (5): "`rx` as a parameter name: users may shadow any name, the inner one '
    'winning (ordinary scoping); the documents\' examples use `x`" — REVERSED 2026-12-03 by no-shadowing (RULING above): its last '
    'clause, the examples\' `x`, stands.' % NP))
item_mark('core_details', 'core/operators/bindings', '- (one-kind-per-name, his OBSERVATION) "I can\'t think of a legitimate need for shadowing names" — NOT APPLIED',
          '[SUPERSEDED 2026-12-03: applied by the ruling no-shadowing, the sentence "A name may be shadowed" replaced by the error]')
READ = (
    "- (no-shadowing, the manager's reading 1) the compile error names the outer name and asks for a rename — UNTESTED (no build; a "
    "diagnostic's wording, the D26 tier): stated as the manager's reading at core/operators/bindings, core/modules/default-set and the "
    "errors row.\n"
    "- (no-shadowing, reading 2) a recursive macro's own name in its body is not shadowing — SUPPORTED by the documents: the rule names "
    "what is WRITTEN in a scope (a binding, a parameter, a label) reusing a name; a use in a body writes none of these; a parameterised "
    "recursion is already read as legal in the errors table's last row (one integer literal parameter decreasing to a base case), and "
    "lib/builtin/pattern's own-name sentence (UNDER CONSTRUCTION) is unchanged (docs/dev/lanes/predfold1203b_evidence/"
    "predfold1203b_model.py NAMEGRID1203B, the own-name rows).\n"
    "- (no-shadowing, reading 3) the printed programs that shadow are renamed and no WHOLE/SEARCHED/FIND-ALL answer moves — SUPPORTED "
    "(predfold1203b_model.py RENAME1203B: 47 lines renamed `date` to `ymd` by rename.py, each the cut's line with only that token "
    "changed, `ymd` free; the renamed answer lines re-run by python3 -I re from their program text, equal to the printed answers; "
    "SWEEP1203B finds no printed program left reusing a name in scope).\n"
    "- (no-shadowing, reading 4) a macro defined in another file is checked against that file's names only — SUPPORTED by the "
    "documents: the ruling puts names inside another definition out of the caller's scope, a library keeps its own options "
    "(lib/builtin/options, the lines \"A library keeps its own options\" and \"Never across an import\"), and the provided bodies "
    "printed in library.md (`some(@d, S) := at_least(@d, S, 1)`, `atomic(X) := …`) define pcrec's own names in pcrec's file, which "
    "under the caller's `{*}` would otherwise all be the error. Open edge, the manager's reading: a library file sees pcrec's names bare "
    "only by its own `{*} := pcrec` line (parked/ideas/namespace-node).\n"
    "- (no-shadowing, reading 5) a symbol parameter `->l` named like a binding or a `{*}` name in scope at its definition is the error, "
    "the caller's `->x` remaining under one-label-rule and one-kind-per-name — SUPPORTED by his words \"It would include label "
    "symbols\" and the RULING's \"(symbols included)\" (NAMEGRID1203B's symbol rows); a LABEL in scope where a head is written: no "
    "printed case (at program level labels are set inside definitions, not in the program's scope), UNTESTED.\n")
field_insert('core_details', 'core/operators/bindings', 'readings', READ.rstrip('\n'))
field_insert('core_details', 'core/operators/bindings', 'history', (
    '- %s and record "%s"): the bullet until then, verbatim: "%s"; now the no-shadowing bullet. Two printed lines added (his '
    'example: the parameter `n` over the binding `n`, a compile error; the parameter renamed `p`, run). Status date 2026-11-22 to '
    '2026-12-03.') % (LANE, DISC, ' '.join(B_OLD.split())[2:]))
# label-variables
field_insert('core_details', 'core/operators/bindings/label-variables', 'rulings', RITEM + "; a symbol is a parameter, so `->a` may not reuse a name in scope where its definition is written.\n" + DITEM + "; \"It would include label symbols\": answered yes by the manager, confirmed by the RULING's \"(symbols included)\".")
field_insert('core_details', 'core/operators/bindings/label-variables', 'readings',
    "- (no-shadowing, reading 5) `->a` named like a binding or a `{*}` name in scope at its definition is the error; the caller's `->x` "
    "stays under one-label-rule and one-kind-per-name; two symbols sent one name (`B(->x, ->x)`) set one label twice, not shadowing — "
    "SUPPORTED by his words and the RULING (predfold1203b_model.py NAMEGRID1203B); a label in scope at a head: no printed case, UNTESTED.")
field_insert('core_details', 'core/operators/bindings/label-variables', 'history',
    '- %s and record "%s"): one bullet added (a symbol is a parameter, no-shadowing). Status date 2026-11-28 to 2026-12-03.' % (LANE, DISC))
# default-set
field_insert('core_details', 'core/modules/default-set', 'rulings', RITEM + "; a program's own binding or parameter named like a name `{*} := pcrec` brings is a compile error (his example `count := /\\d+/` under `{*}`).\n" + DITEM + "; an imported function's own name (`range` under `{*}`) is in the caller's scope, its parameters' names are not.")
item_mark('core_details', 'core/modules/default-set', "- [its `pcrec.label.hidden` clause has NO CASE after one-kind-per-name (2026-12-03); the shadow rule itself stands, no-shadowing pending]",
          '[REVERSED 2026-12-03 by no-shadowing: such a binding or parameter is the compile error; no shadow rule is left]')
field_insert('core_details', 'core/modules/default-set', 'history',
    '- %s and record "%s"): the bullet until then, verbatim: "%s"; now the compile error (no-shadowing). Status date 2026-12-02 to 2026-12-03.' % (LANE, DISC, ' '.join(D_OLD.split())[2:]))
# errors
field_insert('core_details', 'core/diagnostics/errors', 'rulings', RITEM + "; the row: a name reused where it is already in scope.")
field_insert('core_details', 'core/diagnostics/errors', 'history', '- %s): the one-kind row gains the no-shadowing case and its two pieces (appended; nothing replaced).' % LANE)
# placed-part
field_insert('core_details', 'core/labels/paths/placed-part', 'history', '- %s): a sentence added to the line-3 bullet: his `date` is printed `ymd` (no-shadowing).' % LANE)
# parked namespace-node
field_insert('parked_details', 'parked/ideas/namespace-node', 'history',
    '- %s): the statement until then, verbatim: "A namespace as one map node however it is built (a file re-exported, a map-valued '
    'export, a literal), with its edges: two libraries\' files of one name, import cycles, a library `rx` hiding pcrec\'s."; the bullet '
    'until then, verbatim: "%s"; both restated: no hiding is left (the manager\'s reading).' % (LANE, ' '.join(NN_OLD.split())[2:]))

# ---------------- history on every entry whose piece rename.py touched ----------------
cut = subprocess.run(['git', '-C', ROOT, 'show', '9d1d5d06c:docs/design/predicates/core.md'], capture_output=True, text=True, check=True).stdout
def tags_of_lines(text, lines):
    out, tag = [], None; ls = text.split('\n')
    for i, l in enumerate(ls, 1):
        m = re.match(r'^### .*\[(\S+)\]', l)
        if m: tag = m.group(1)
        if i in lines and tag not in out: out.append(tag)
    return out
import importlib.util
spec = importlib.util.spec_from_file_location('ren_lines', os.path.join(HERE, 'rename.py'))
src = open(os.path.join(HERE, 'rename.py'), encoding='utf-8').read()
LINES = eval(re.search(r'^LINES = (\{.*?\})\n', src, re.M | re.S).group(1))
cutp = subprocess.run(['git', '-C', ROOT, 'show', '9d1d5d06c:docs/design/predicates/parked.md'], capture_output=True, text=True, check=True).stdout
RT = [('core_details', t) for t in tags_of_lines(cut, set(LINES['core.md']))] + [('parked_details', t) for t in tags_of_lines(cutp, set(LINES['parked.md']))]
for d, tag in RT:
    field_insert(d, tag, 'history', ('- %s): printed `date` (a program binding, a parameter `Y(date)`, a reference `<-date`) renamed `ymd`: under '
        '`{*} := pcrec` `date` is a name in scope, the no-shadowing compile error. Each changed line is the cut\'s (9d1d5d06c) with '
        '`ymd` for `date` and nothing else (rename.py); no answer moved (predfold1203b_model.py RENAME1203B).') % LANE)
print('fold.py: renamed pieces given a history item: %d (%s)' % (len(RT), ' '.join(t for _, t in RT)))
for n, t in T.items(): open(DP + n + '.md', 'w', encoding='utf-8').write(t)
print('fold.py: done')

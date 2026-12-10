#!/usr/bin/env python3
"""The r157 GRID-lens mutation driver (scratch crit-predfold1203b/grid/mut/drive.py), adapted to predfix157_model.py:
the same 48 mutants by intent, code anchors re-pointed at this model's code, doc anchors at the documents' current text,
lane plants mapped to this model's plants. Read-only on the tree: mutants live in this dir; doc plants are in memory."""
import json, os, re, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
BASE = open(os.path.join(D, 'base.py'), encoding='utf-8').read()
PL = 'Planted: WHOLE `1` HOLDS / SEARCHED `x 1` `1`@2 / FIND-ALL `1 2` [`1`@0, `2`@2] (%s)\n\n### '
def plant(prog): return ('core', '\n### ', '\n' + PL % prog)
OKREUSE = ('core', 'or a label may not reuse\n  a name in scope', 'or a label may reuse\n  a name in scope')
ROW2U = "_U('NESTU'),\n     NA('no label is set where a head is written'), NA('no label is set where a head is written'), _L('OUT'), _E('LNM')"
LOOK = "        ok = norm(frag) in txt and word in frag"
PRX = "            mm = re.match(r'\\s*(->|<-|@|=)?(\\w+)', p)"
W6P = plant('`[d = n] & R(d)`, n := `/\\d/`, R(<-n) := `(n: <5)`')
N21D = ('core', '[`2025-01-02!`@0, `2001-12-31!`@24] (`ymd & (ymd.year: >= 2000)`', '[`2025-01-02!`@0, `2001-12-31!`@25] (`ymd & (ymd.year: >= 2000)`')
M = [
 ('N1', 'NAMEGRID157', 'doc: no-shadowing outer-name list loses "an enclosing parameter or hole binding"', [], [('core', "a macro's name; an enclosing parameter or hole binding; a label set in scope;", "a macro's name; a label set in scope;")], ''),
 ('N2', 'NAMEGRID157', 'doc: program bindings "from their own line on"', [], [('core', 'each is in scope over the whole program, before its own line as after', 'each is in scope from its own line on, never before it')], ''),
 ('N3', 'NAMEGRID157', "doc: a hole's own binding in scope over the whole program", [], [('core', "a hole's own binding is in scope inside its hole only", "a hole's own binding is in scope over the whole program")], ''),
 ('N4', 'NAMEGRID157', 'doc: "may not reuse" -> "may reuse"', [], [OKREUSE], ''),
 ('N5', 'NAMEGRID157', 'doc: core/operators/bindings own-body sentence negated', [], [('core', "A binding's own name is in scope in its body (core/operators/statements; the manager's reading): `year := /(?<year>\\d{4})/` is the error", "A binding's own name is not in scope in its body (core/operators/statements; the manager's reading): `year := /(?<year>\\d{4})/` is legal")], ''),
 ('N6', 'NAMEGRID157', 'doc: lib/builtin/pattern own-group sentence says legal', [], [('library', 'A binding naming its own group (`year := /(?<year>\\d{4})/`) is a compile error (ruled', 'A binding naming its own group (`year := /(?<year>\\d{4})/`) is legal (ruled')], ''),
 ('N7', 'NAMEGRID157', 'doc: a sentence appended allowing a parameter to reuse an enclosing parameter', [], [('core', 'examples name it `x`.', "examples name it `x`. A nested definition's parameter may reuse an enclosing parameter's name.")], ''),
 ('N8', 'NAMEGRID157', 'code: (B) cell parameter x enclosing parameter flipped to legal', [(ROW2U, ROW2U.replace("_U('NESTU')", "_L('NESTU')", 1))], [], ''),
 ('N9', 'NAMEGRID157', 'code: (A2) 25 own-body cells flipped to legal', [("A2V = 'E'", "A2V = 'L'")], [], ''),
 ('N10', 'NAMEGRID157', 'code: (B) program binding x program binding flipped to legal', [(" 0: [_E('NOSH', 'TWICEB'), ", " 0: [_L('NOSH', 'TWICEB'), ")], [], ''),
 ('N11', 'NAMEGRID157', 'code: deciding-sentence lookup always succeeds, with doc N4', [(LOOK, '        ok = True')], [OKREUSE], ''),
 ('N12', 'NAMEGRID157', 'code: deciding-sentence lookup always succeeds, with lane plant s6', [(LOOK, '        ok = True')], [], 's6'),
 ('N13', 'NAMEGRID157', 'code: arm A twice `$x` reads the first setting', [("return CondRx(r'(?P<x1>\\d),(?P<x2>\\d);(?P=x2)')", "return CondRx(r'(?P<x1>\\d),(?P<x2>\\d);(?P=x1)')")], [], ''),
 ('N14', 'NAMEGRID157', 'code: a WRITTEN row dropped (the reference)', [("'a reference `f(<-n)`',\n", "\n")], [], ''),
 ('N15', 'NAMEGRID157', 'code: an OUTER column dropped (enclosing parameter)', [("'g: an enclosing parameter n', ", "")], [], ''),
 ('W1', 'SWEEP157', 'plant: pair(n)-shaped parameter over binding n', [], [plant('`pair(/[a-z]/) .. n`, n := `/\\d/`, pair(n) := `/${n}/`')], ''),
 ('W2', 'SWEEP157', 'plant: x := [x = ...]', [], [plant('`x & (x.x: <5)`, x := `[x = /\\d/]`')], ''),
 ('W3', 'SWEEP157', 'plant: a macro naming its own group, year(p) := /(?<year>${p})/', [], [plant('`year(/\\d/)`, year(p) := `/(?<year>${p})/`')], ''),
 ('W4', 'SWEEP157', 'plant: one name bound twice, n := ... n := ...', [], [plant('`n`, n := `/\\d/`, n := `/a/`')], ''),
 ('W5', 'SWEEP157', 'plant: parameter with a default over binding n', [], [plant('`f()`, n := `/\\d/`, f(n := /a/) := `/${n}/`')], ''),
 ('W6', 'SWEEP157', 'plant: reference <-n over binding n', [], [W6P], ''),
 ('W7', 'SWEEP157', "plant: a hole's binding over program binding n", [], [plant('`/${ n := /a/ ; n }/ .. n`, n := `/\\d/`')], ''),
 ('W8', 'SWEEP157', "plant: a hole's binding over an enclosing hole's binding", [], [plant('`/${ m := /a/ ; /${ m := /b/ ; m }/ }/`')], ''),
 ('W9', 'SWEEP157', 'plant: symbol ->count over a {*} name', [], [plant('`S(->x) & (x: 1)`, S(->count) := `[count = /\\d/]`')], ''),
 ('W10', 'SWEEP157', 'plant: a named-import list name over binding n', [], [plant('`n`, {n} := `sys.import("lib")`, n := `/\\d/`')], ''),
 ('W11', 'SWEEP157', 'plant: label-only group in own body, yr := /(?<:yr>\\d)/', [], [plant('`yr`, yr := `/(?<:yr>\\d)/`')], ''),
 ('W12', 'SWEEP157', 'plant: x := [x = ...] with spacing [ x= ...]', [], [plant('`x`, x := `[ x= /\\d/]`')], ''),
 ('W13', 'SWEEP157', 'code: param regex misses <- (reference), with plant W6', [(PRX, PRX.replace('|<-', '', 1))], [W6P], ''),
 ('W14', 'SWEEP157', 'code: param regex misses <- (reference), no plant', [(PRX, PRX.replace('|<-', '', 1))], [], ''),
 ('W15', 'SWEEP157', 'code: own-group regex misses (?<:x>), with plant W11', [(r"\(\?<:?%s>", r"\(\?<%s>")], [plant('`yr`, yr := `/(?<:yr>\\d)/`')], ''),
 ('W16', 'SWEEP157', 'code: own-group arm removed entirely, lane plant w7', [("def owngroup(name, body):\n    return re.search(", "def owngroup(name, body):\n    return None and re.search(")], [], 'w7'),
 ('W17', 'SWEEP157', 'code: parameters not scanned at all, lane plant w3', [("    for p, mac, pos in params:", "    for p, mac, pos in []:")], [], 'w3'),
 ('W18', 'SWEEP157', 'code: hole bindings not scanned, lane plant w5', [("    for h, pos in holeb.items():", "    for h, pos in {}.items():")], [], 'w5'),
 ('R1', 'RETIRE157', 'doc: default-set bullet back to hiding ("the inner name winning")', [], [('core', '`range := …`), is a\n  compile error, not the two-spreads error', '`range := …`), hides\n  it (the inner name winning), not the two-spreads error')], ''),
 ('R2', 'RETIRE157', "doc: default-set's REVERSED bracket dropped", [], [('core_details', '[REVERSED 2026-12-03 by no-shadowing: such a binding or parameter is the compile error; no shadow rule is left] ', '')], ''),
 ('R3', 'RETIRE157', 'doc: the SUPERSEDED bracket dropped', [], [('core_details', '[SUPERSEDED 2026-12-03: applied by the ruling no-shadowing, the sentence "A name may be shadowed" replaced by the error] ', '')], ''),
 ('R4', 'RETIRE157', 'doc: a new unmarked readings item "a binding may shadow a provided name"', [], [('core_details', "- (no-shadowing, the manager's reading 1)", "- a binding may shadow a provided name inside its definition, the inner one hiding it — SUPPORTED.\n- (no-shadowing, the manager's reading 1)")], ''),
 ('R5', 'RETIRE157', 'doc: base sentence "an inner binding overrides the outer one" added', [], [('core', 'examples name it `x`.', 'examples name it `x`. Inside a hole an inner binding overrides the outer one.')], ''),
 ('R6', 'RETIRE157', 'code: MARK loses REVERSED (real documents)', [("MARK = re.compile(r'(?:REVERSED|SUPERSEDED|", "MARK = re.compile(r'(?:SUPERSEDED|")], [], ''),
 ('R7', 'RETIRE157', 'code: OLDWORDS loses "may be shadowed", base plant "A name may be shadowed."', [("OLDWORDS = ('may be shadowed', ", "OLDWORDS = (")], [('core', 'examples name it `x`.', 'examples name it `x`. A name may be shadowed.')], ''),
 ('Q1', 'READINGS157', 'doc: reading 2 grounds replaced, verdict word kept', [], [('core_details', "is not shadowing — SUPPORTED by the documents' words (no run): the rule", "is not shadowing — SUPPORTED by nothing: the rule")], ''),
 ('Q2', 'READINGS157', 'code: (A2) flipped to legal (N9) - does a reading citing it move', [("A2V = 'E'", "A2V = 'L'")], [], ''),
 ('Q3', 'READINGS157', 'code: one VERDICTS row dropped, its doc verdict removed', [("('lib/builtin/pattern', '- (binding-names-own-group, reading 3)', '— UNTESTED (no build; the D26 tier)'),\n", "")], [('library_details', 'asks to rename the group or the binding — UNTESTED (no build; the D26 tier).', 'asks to rename the group or the binding.')], ''),
 ('Q4', 'READINGS157', 'doc: reading 5 says the symbol is legal', [], [('core_details', "in scope at its definition is the error, the caller's `->x` remaining", "in scope at its definition is legal, the caller's `->x` remaining")], ''),
 ('N20', 'RENAME157', 'code: one rename.py line dropped from the population', [("    LINES = eval(re.search(r'^LINES = (\\{.*?\\})\\n', src, re.M | re.S).group(1))\n", "    LINES = eval(re.search(r'^LINES = (\\{.*?\\})\\n', src, re.M | re.S).group(1))\n    LINES = {f: ns[1:] if f == 'core.md' else ns for f, ns in LINES.items()}\n")], [], ''),
 ('N21', 'RENAME157', 'doc: a renamed answer altered (@24 -> @25)', [], [N21D], ''),
 ('N22', 'RENAME157', 'doc: a renamed prose line extended with a wrong claim', [], [('core', '- The list gives the part no path name: `ymd.isodate.month` is no label (a reading, run).', '- The list gives the part no path name: `ymd.isodate.month` is no label (a reading, run). `ymd.month` is a label.')], ''),
 ('N23', 'RENAME157', 'code: interpreter runs skipped (text equality only), with doc N21', [("                if ' WHOLE ' in c and not c.startswith('- '):", "                if False:")], [N21D], ''),
]
def run(mid, chk, code, doc, lane):
    src = BASE
    for o, n in code:
        if src.count(o) != 1: return 'HARNESS: code anchor found %d times: %s' % (src.count(o), o[:50])
        src = src.replace(o, n, 1)
    p = os.path.join(D, 'm_%s.py' % mid)
    open(p, 'w', encoding='utf-8').write(src)
    env = dict(os.environ, ONLY=chk, MUT_DOC=json.dumps(doc), PREDFIX157_SABOTAGE=lane)
    r = subprocess.run([sys.executable, '-I', '-B', p], capture_output=True, text=True, timeout=600, cwd=D, env=env)
    open(os.path.join(D, 'm_%s.out' % mid), 'w').write(r.stdout + r.stderr)
    if 'MUT_DOC miss' in r.stderr: return 'HARNESS: doc anchor missing'
    m = re.search(r'^(PASS|FAIL) %s: (.*)$' % chk, r.stdout, re.M)
    return (m.group(1) + ': ' + m.group(2)[:160]) if m else 'HARNESS: no verdict line ' + r.stderr[-200:]
sel = set(sys.argv[1:])
for mid, chk, what, code, doc, lane in M:
    if sel and mid not in sel: continue
    v = run(mid, chk, code, doc, lane)
    st = 'CAUGHT' if v.startswith('FAIL') else 'SURVIVED' if v.startswith('PASS') else 'HARNESS'
    print('%-4s %-12s %-8s %s%s | %s' % (mid, chk, st, what, (' [lane %s]' % lane) if lane else '', v), flush=True)

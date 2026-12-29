#!/usr/bin/env python3
"""tests/codegen/success_writer_scan.py -- [ENG-TDFA] U4a: a DFA success is
written by ONE writer (review r233 F2; docs/design/dfa_engine/fixcap_design.md
section 4.7, "One-writer census").

`pcrec_emit_dfa_success` (src/gen/emit_dfa.c) writes every DFA success site:
group 0 through `emit_group0`, the groups above it through the fill. A site
that writes its own span instead compiles, answers group 0 right and leaves
the other groups unwritten (sabotage S1135's shape). This scan reads the
EMITTED text, the string literals of every .c/.h under src/, and finds each
WRITE into a span array in it:

    A[i][j] = ...     and     (*A)[j] = ...     (no `==`, no declaration)
    the same with `+=` and the other compound forms, `++`, `--`
    mem{cpy,move,set}(capture_spans.., ..)      *capture_spans[i] = ...

the two-subscript forms whatever the array is called (an index may hold one
bracket pair), with a `%s` or `%d` in any place. Adjacent
literals are joined first, as C joins them. Every write must stand in a
function that WRITERS below names, with exactly the count it states, so a new
write in any file is red until a person says there what it is.

The DFA success writer spells no write in a literal: it calls `span_store`
(emit_dfa.c), which stores the END as unsigned (capture_repairs.md section 1.2)
and whose slot and value are arguments no literal shows. So the scan counts the
CALLS of `span_store` too, in their own column, and refuses what would get
round that count: a call of `pcrec_span_slot`, the slot's text, outside SLOT_CALLS; a
literal that ENDS in a slot (`"%s[%d][1]"`) in the files of the DFA's sites
(DFA_FILES) outside `pcrec_span_slot`; and a
`"%s = "` in a DFA writer's own literals.

A green run says only that no write it reads stands outside WRITERS. It does
not say every success writes: one that writes NO span stays green (answers
catch that), and so does a swap inside a listed function that keeps its count.

What it cannot see: a write whose text is put together from several calls or
from arguments in another way (a row name from an argument, a slot's text as
an argument in a file outside DFA_FILES), a pointer alias of the array or of
a row, a macro joined between literals, an emitted comment or line
continuation before the `=`, a prefix `++`/`--`, a parenthesised row
`(A[0])[0]`, a mem call or `*A[i]` on an array not named capture_spans*, a
file that is not .c or .h, one through a helper the artifact calls, and
memfn/'s text (the kit is handed no span array).

Usage: success_writer_scan.py ROOT [EXPECTED_FILES]   (the caller's own count
of the same files). Prints `PASS:`/`FAIL:` lines; exit 1 on any FAIL."""
import os, re, sys

DFA = 'the DFA success writer'
# (file, function): (writes in its text, calls of span_store, what they are). By hand.
WRITERS = {
    ('src/gen/emit_dfa.c', 'emit_group0'):          (0, 2, DFA + ': group 0'),
    ('src/gen/emit_dfa.c', 'emit_dead_group_fill'): (2, 0, DFA + ': the groups above 0, all unset, constants nothing waits for'),
    ('src/gen/emit_dfa.c', 'emit_fixed_group_fill'): (0, 1, DFA + ': the groups above 0, each at its place'),
    # a copy of what the search already wrote through the writer
    ('src/gen/emit_comb.c', 'emit_match_caps_def'):           (2, 0, 'copies the spans of the search it calls'),
    ('src/gen/emit_compound.c', 'pcrec_emit_compound_match'): (2, 0, 'copies the spans of the search it calls'),
    # a part's groups the controller promises and the part does not have: a fill of its
    # own, outside the writer (r233 F10); no artifact reaches it (S895 UNREACHED)
    ('src/gen/emit_compound.c', 'pcrec_emit_compound_search'): (2, 0, "the missing groups of a compound's part"),
    ('src/gen/emit_iter.c', 'emit_controllers'):    (2, 0, "the loop controller's local span, zeroed before a call"),
    # the VM's own results, from its slots
    ('src/gen/emit_vm.c', 'vm_emit_search_body'):   (5, 0, "the VM's success"),
    ('src/gen/vm_stmt.c', 'vm_r_callout'):          (4, 0, "the span view a callout is given"),
}

# who asks for a slot's text: the one store, and the readers
SLOT_CALLS = {('src/gen/emit_dfa.c', 'span_store'): 1, ('src/gen/emit_iter.c', 'emit_step'): 1,
              ('src/gen/emit_dfa.c', 'pcrec_emit_search_groups'): 2}     # reads S and E, for the walk that finds the groups
DFA_FILES = ('src/gen/emit_dfa.c', 'src/gen/emit_comb.c')     # elsewhere such a literal is a reader's
SLOT_HOME = ('src/gen/emit_dfa.c', 'pcrec_span_slot')

LIT = re.compile(r'"((?:[^"\\\n]|\\.)*)"', re.S)
_SUB = r'\[(?:[^\[\]]|\[[^\[\]]*\])*\]'          # a subscript, one bracket pair inside
WRITE = re.compile(
    # A[i][j] and (*A)[j]: assigned, compound-assigned or stepped
    r'(?:' + _SUB + r'|\(\s*\*+\s*[\w%]+\s*\))\s*' + _SUB +
    r'\s*(?:(?:[-+*/%&|^]|<<|>>)?=(?!=)(?!\s*\{)|\+\+|--)'
    # a mem call into the array
    r'|mem(?:cpy|move|set)\s*\(\s*&?\(?\*?\s*capture_spans\w*'
    # *capture_spans[i] = (not a declaration's `*`)
    r'|(?<![\w)] )(?<!\w)\*\s*capture_spans\w*\s*\[[^\[\]]*\]\s*=(?!=)')
SLOT_END = re.compile(_SUB + r'\s*' + _SUB + r'\s*$')
BY_ARG = re.compile(r'%s\s*=(?!=)')
SKIP = re.compile(r'/\*.*?\*/|//[^\n]*|"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'', re.S)


def blank(s):
    return re.sub(r'[^\n]', ' ', s)


def split(text):
    """(code with comments, literals and preprocessor lines blanked;
    text with only comments blanked), same offsets as `text`."""
    code = SKIP.sub(lambda m: blank(m[0]), text)
    code = re.sub(r'^[ \t]*#(?:[^\n]*\\\n)*[^\n]*', lambda m: blank(m[0]), code, flags=re.M)
    lits = SKIP.sub(lambda m: blank(m[0]) if m[0][0] in "/'" else m[0], text)
    return code, lits


def definitions(code):
    """[(start, end, name)] of the top-level brace blocks; None when the
    braces do not balance."""
    out, depth, head = [], 0, 0
    for m in re.finditer(r'[{};]', code):
        c, i = m[0], m.start()
        if c == '{':
            if depth == 0:
                names = [n for n in re.findall(r'(\w+)\s*(?:\(|\[|=)', code[head:i])
                         if not n.startswith('__') and not n.isupper()]
                start, name = i, names[0] if names else '?'
            depth += 1
        elif c == '}':
            depth -= 1
            if depth < 0:
                return None
            if depth == 0:
                out.append((start, i, name)); head = i + 1
        elif depth == 0:
            head = i + 1
    return out if depth == 0 else None


def writes_of(text):
    """What one file holds, each as (kind, line, function, text), or None: `write`, a write in a literal; `store` and `slot`,
    a call of span_store and of pcrec_span_slot; `end`, a literal that ends in a slot; `by-arg`, a literal's `%s = `."""
    code, lits = split(text)
    defs = definitions(code)
    if defs is None:
        return None
    runs = []                       # adjacent literals, joined
    for m in LIT.finditer(lits):
        if runs and not lits[runs[-1][1]:m.start()].strip():
            runs[-1][1] = m.end(); runs[-1][2] += m[1]
        else:
            runs.append([m.start(), m.end(), m[1]])
    out = []
    for at, _, body in runs:
        body = re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t'}.get(m[1], m[1]), body, flags=re.S)
        fn = next((n for a, b, n in defs if a <= at <= b), '(file scope)')
        line = text.count('\n', 0, at) + 1
        for kind, rx in (('end', SLOT_END), ('by-arg', BY_ARG)):
            m = rx.search(body)
            if m: out.append((kind, line, fn, m[0]))
        for w in WRITE.finditer(body):
            before = re.search(r'(\w+)\s*$', body[:w.start()])
            if w[0][0] == '(' and before and before[1] not in ('else', 'do'):
                continue            # `ptrdiff_t (*c)[2] = x`, a declaration
            out.append(('write', line, fn, body[max(0, w.start() - 20):w.end()].split('\n')[-1].strip()))
    for m in re.finditer(r'\b(span_store|pcrec_span_slot)\s*\(', code):
        fn = next((n for a, b, n in defs if a <= m.start() <= b), None)
        if fn:                      # not its own definition's head or a prototype
            out.append(('store' if m[1] == 'span_store' else 'slot', text.count('\n', 0, m.start()) + 1, fn, m[1]))
    return out


def check(files):
    """The failure lines and the number of writes over {path: text}."""
    bad, seen, slots = [], {}, {}
    for path in sorted(files):
        ws = writes_of(files[path])
        if ws is None:
            bad.append(f"{path}: its braces do not balance, so no write in it can be placed")
            continue
        for kind, no, fn, w in ws:
            key = (path, fn)
            if kind in ('write', 'store'):
                seen.setdefault(key, []).append((kind, no, w))
            elif kind == 'slot':
                slots.setdefault(key, []).append(no)
            elif kind == 'end' and path in DFA_FILES and key != SLOT_HOME:
                bad.append(f"{path}: {fn} spells a span slot as a text of its own, line {no} `{w}`: a slot's text is pcrec_span_slot's")
            elif kind == 'by-arg' and WRITERS.get(key, (0, 0, ''))[2].startswith(DFA):
                bad.append(f"{path}: {fn} writes by a format whose slot the scan cannot read, line {no} `{w}`: a span is written by span_store")
    for key, ws in sorted(seen.items()):
        want = WRITERS.get(key, (0, 0))[:2]
        got = tuple(sum(k == kind for k, _, _ in ws) for kind in ('write', 'store'))
        if got != want:
            bad.append(f"{key[0]}: {key[1]} writes a span array in {got[0]} places and by {got[1]} calls of span_store, "
                       f"WRITERS says {want[0]} and {want[1]}: " + ', '.join(f"line {no} `{w}`" for _, no, w in ws)
                       + "; a DFA success goes through pcrec_emit_dfa_success")
    for key in sorted(set(slots) | set(SLOT_CALLS)):
        if len(slots.get(key, [])) != SLOT_CALLS.get(key, 0):
            bad.append(f"{key[0]}: {key[1]} asks for a span slot's text {len(slots.get(key, []))} times, SLOT_CALLS says "
                       f"{SLOT_CALLS.get(key, 0)}: a write goes through span_store")
    for key in WRITERS:
        if key not in seen:
            bad.append(f"WRITERS row {key[0]} {key[1]} finds no write: a stale row, or the scan reads nothing there")
    return bad, sum(len(v) for v in seen.values())


def main():
    root, expected = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None
    files = {}
    for d, _, fs in os.walk(os.path.join(root, 'src')):
        for f in fs:
            if f.endswith(('.c', '.h')):
                p = os.path.join(d, f)
                files[os.path.relpath(p, root)] = open(p, encoding='utf-8', errors='replace').read()
    bad, n = check(files)
    if expected is not None and expected != len(files):
        bad.append(f"population: scanned {len(files)} files, the caller counts {expected}")
    print(f"population: {len(files)} files, {n} span writes in emitted text, {len(WRITERS)} writer rows")
    # the scan must go red on each shape of a hand-written success, planted in memory
    home = 'src/gen/emit_dfa.c'
    for what, plant in PLANTS:
        old = '    if (s->ret)\n'
        if files.get(home, '').count(old) != 1:
            bad.append(f"self-test: the plant's place in {home} is gone"); break
        got, _ = check({**files, home: files[home].replace(old, plant + old)})
        if not any('pcrec_emit_dfa_success writes' in b for b in got):
            bad.append(f"self-test: a planted {what} is not seen")
    for what, old, new, say in SWAPS:
        if files.get(home, '').count(old) != 1:
            bad.append(f"self-test: the place of the plant '{what}' in {home} is gone"); continue
        got, _ = check({**files, home: files[home].replace(old, new)})
        if not any(say in b for b in got):
            bad.append(f"self-test: a planted {what} is not seen")
    for b in bad:
        print("FAIL: success-writer: " + b)
    if not bad:
        print("PASS: no span write the scan reads stands outside the listed writers; "
              f"each of {len(PLANTS) + len(SWAPS)} planted hand writes is seen")
    return 1 if bad else 0


PLANTS = [
    ("group 0 write (S1135's shape)",
     '    pcrec_sb_printf(c, "    if (capture_spans) { capture_spans[0][0] = (ptrdiff_t)scan_position;"\n'
     '                    " capture_spans[0][1] = (ptrdiff_t)(scan_position + %d); }\\n", 1);\n'),
    ("group 0 write split between two literals",
     '    pcrec_sb_puts(c, "capture_spans[0]" "[0] = 0;\\n");\n'),
    ("per-group write by a format", '    pcrec_sb_printf(c, "%s[%d][1] = PCREC_UNSET;\\n", s->spans, 1);\n'),
    ("write through a row pointer", '    pcrec_sb_puts(c, "(*capture_spans)[0] = 0;\\n");\n'),
    ("compound assignment", '    pcrec_sb_puts(c, "capture_spans[0][1] += 3;\\n");\n'),
    ("increment", '    pcrec_sb_puts(c, "capture_spans[0][1]++;\\n");\n'),
    ("decrement", '    pcrec_sb_puts(c, "capture_spans[0][1]--;\\n");\n'),
    ("memcpy", '    pcrec_sb_puts(c, "memcpy(capture_spans[0], t, sizeof t);\\n");\n'),
    ("memmove", '    pcrec_sb_puts(c, "memmove(&capture_spans[0], t, sizeof t);\\n");\n'),
    ("memset", '    pcrec_sb_puts(c, "memset(capture_spans, 0, 8);\\n");\n'),
    ("deref of a row", '    pcrec_sb_puts(c, "*capture_spans[0] = 0;\\n");\n'),
    ("bracketed index", '    pcrec_sb_puts(c, "capture_spans[g[0]][0] = 0;\\n");\n'),
]

# (what, a text of emit_dfa.c, what the plant puts there, a part of the line that must name it)
FILL = '            pcrec_sb_printf(c, "%s%s%s\\n", ind, in, span_store(cx, s->spans, n, j == 1, v));\n'
RET = '    if (s->ret)\n'
SWAPS = [
    ("fill that spells the end itself", FILL,
     '            pcrec_sb_printf(c, "%s%s%s[%d][%d] = %s;\\n", ind, in, s->spans, n, j, v);\n',
     'emit_fixed_group_fill writes a span array in 1 places and by 0 calls'),
    ("fill that writes by a format", FILL,
     FILL + '            pcrec_sb_printf(c, "%s = %s;\\n", where, v);\n', 'emit_fixed_group_fill writes by a format'),
    ("slot handed over as an argument", RET,
     '    pcrec_sb_printf(c, "%s = 0;\\n", "capture_spans[0][1]");\n' + RET, 'pcrec_emit_dfa_success spells a span slot'),
    ("slot asked for by another writer", RET,
     '    pcrec_sb_printf(c, "%s = 0;\\n", pcrec_span_slot(cx, s->spans, 0, true));\n' + RET,
     "pcrec_emit_dfa_success asks for a span slot's text 1 times"),
    ("store called outside the writers", RET,
     '    pcrec_sb_puts(c, span_store(cx, s->spans, 1, true, "0"));\n' + RET, 'and by 1 calls of span_store'),
]

if __name__ == '__main__':
    sys.exit(main())

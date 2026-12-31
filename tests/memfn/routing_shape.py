#!/usr/bin/env python3
"""tests/memfn/routing_shape.py -- C18's ROUTING leg: the shape every
offset-skip/pre-check function takes in an emitted artifact since R4e'.0b
([MEMFN] R-11; integration.md §R4.9.2.5/§R4.9.2.6; D155 item 6 and
addendum 1). Read by libc_census.py (C11, `make test-memfn-stamps`) over its
whole corpus population; run with no argument (or `--selftest`) it runs the
planted controls alone (they run on every invocation, before any FILE).

THE RULE (Frank, D155 addendum 1): "A function that does work never contains
#if. A selector function's whole body may be the #if chain, one call per
arm, and nothing else." For an artifact's text it checks:
  routed     every FUNC (a file-scope `static inline size_t` whose name ends
             in one of pcrec's FUNC suffixes, _reqrun, _reqrun_whole,
             _ofsskip) has its helper `<fn>__body`, with the FUNC's own
             parameter list, defined ABOVE it;
  selector   the FUNC's whole body is either the one line
             `    return <callee>(<its parameters>);`, the callee `<fn>__body`
             or (since the target seam, U2+U3: the art's target picks the
             level, no `#if`) a level helper `<fn>__<token>` defined above
             it, or a chain of conditional directives with exactly one such
             call per arm and the `#else` arm's call `<fn>__body` (floor
             rule (c));
  no #if     no OTHER function body holds a conditional directive
             (#if/#ifdef/#ifndef/#elif/#else/#endif);
  no walk    NO function body at all (a selector's included) holds a
  pair       `#define`/`#undef` of a window walk's macro, `<UP>_MF<h>_WV`
             (walk_vector.md rev 4.1 §0.5, C18 leg (d) as amended at R-64 U3,
             main's plant S5898: the walk's vector levels redefine the macro
             after its function by one bracketed pair, which the exclusivity
             lint admits by SHAPE, so only this leg sees it placed inside a
             body). The clause names the walk names only; widening it to every
             `#define` in a body is a separate change (trigger: a second macro
             family written by the kit).
It returns (number of FUNCs, [violation, ...]).

THE INDEPENDENT CONTROL (docs/dev/learnings.md §3): the rule is read from
the ruling's text, never from the kit's renderer (memfn/src/ofsskip.c): this
file shares no code with it, and a pin re-pinned over a work-bearing
selector (tests/memfn/pins/arms.tsv is a change detector, not a rule) still
reads red here. The FUNC population is named by pcrec's FUNC suffixes, a
NAME filter (coding_guide.md §5 item 4): what it cannot see is a FUNC whose
name ends otherwise, which is why C11's floor on `funcs` is a literal the
FUNC census of the same population must reach (K35).
"""
import re
import sys

FUNC_SUFFIXES = ('_reqrun_whole', '_reqrun', '_ofsskip')
HEAD = re.compile(r'^static inline size_t (\w+)\(const unsigned char \*subject, size_t n, size_t pos'
                  r'((?:, const unsigned char \*\w+)*)\)$')
# THE VECTOR SPAN'S FAMILY (R-47 U4, block_span.md §10.2 [R-11]): a FUNC is named by the
# NAME rule `_mf<h>_vs<j>` and heads `static inline __attribute__((always_inline[, unused]))
# int <fn>(const unsigned char *<s>, size_t <c>)`; its parameters are forwarded as `<s>, <c>`.
VHEAD = re.compile(r'^static inline __attribute__\(\(always_inline(?:, unused)?\)\) int (\w+)'
                   r'\(const unsigned char \*(\w+), size_t (\w+)\)$')
VNAME = re.compile(r'_mf\d+_vs\d+$')
ANY_HEAD = re.compile(r'^[A-Za-z_][^;{}]*\b(\w+)\s*\([^;]*\)\s*$')
COND = re.compile(r'^\s*#\s*(if|ifdef|ifndef|elif|else|endif)\b')
# every `_MF<digits>_W<letter>` name, as walk_vector.md's place rule reads (review r425 RECHECK-2,
# R-20 4: the R-67 prototype tested `_W[VLT]` only; its control is the `_WQ` row below)
WALKDEF = re.compile(r'^\s*#\s*(define|undef)\s+[A-Z_][A-Z0-9_]*_MF[0-9]+_W[A-Za-z]\b')
CALL = re.compile(r'^    return (\w+)\((.*)\);$')


def bodies(lines):
    """[(name or None, head line index, [body lines])] for every brace-at-
    column-0 function body: a `{` line opens one (a `{ ... }` line is a whole
    one-line body), a `}` line closes it."""
    out = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('{'):
            head = lines[i - 1] if i else ''
            m = ANY_HEAD.match(head)
            name = m.group(1) if m else None
            if ln.rstrip().endswith('}') and ln.strip() != '{':
                out.append((name, i - 1, [ln[1:].rstrip()[:-1]]))
                i += 1
                continue
            j = i + 1
            while j < len(lines) and not lines[j].startswith('}'):
                j += 1
            out.append((name, i - 1, lines[i + 1:j]))
            i = j + 1
            continue
        i += 1
    return out


def check(text):
    lines = text.split('\n')
    heads = {}
    for i, ln in enumerate(lines):
        m = HEAD.match(ln)
        if m:
            heads.setdefault(m.group(1), []).append((i, m.group(2)))
    funcs = [n for n in heads if n.endswith(FUNC_SUFFIXES)]
    bad = []
    selector_at = set()
    vheads = {}
    for i, ln in enumerate(lines):
        m = VHEAD.match(ln)
        if m:
            vheads.setdefault(m.group(1), []).append((i, m.group(2), m.group(3)))
    vfuncs = [n for n in vheads if VNAME.search(n)]
    for fn in sorted(vfuncs):
        if len(vheads[fn]) != 1:
            bad.append('%s defined %d times' % (fn, len(vheads[fn])))
            continue
        at, s_, c_ = vheads[fn][0]
        selector_at.add(at)
        helper = vheads.get(fn + '__body')
        if not helper:
            bad.append('%s is not routed: no %s__body' % (fn, fn))
            continue
        if helper[0][0] > at:
            bad.append('%s__body is defined below %s' % (fn, fn))
        if helper[0][1:] != (s_, c_):
            bad.append('%s__body does not take %s\'s parameters' % (fn, fn))
        why = selector_body(fn, body_at(lines, at), '%s, %s' % (s_, c_),
                            {h for h, d in vheads.items() if d[0][0] < at})
        if why:
            bad.append('%s: %s' % (fn, why))
    for fn in sorted(funcs):
        if len(heads[fn]) != 1:
            bad.append('%s defined %d times' % (fn, len(heads[fn])))
            continue
        at, tparams = heads[fn][0]
        selector_at.add(at)
        helper = heads.get(fn + '__body')
        if not helper:
            bad.append('%s is not routed: no %s__body' % (fn, fn))
            continue
        if helper[0][0] > at:
            bad.append('%s__body is defined below %s' % (fn, fn))
        if helper[0][1] != tparams:
            bad.append('%s__body does not take %s\'s parameters' % (fn, fn))
        args = 'subject, n, pos' + ''.join(', ' + t for t in re.findall(r'\*(\w+)', tparams))
        why = selector_body(fn, body_at(lines, at), args,
                            {h for h, d in heads.items() if d[0][0] < at})
        if why:
            bad.append('%s: %s' % (fn, why))
    for name, at, body in bodies(lines):
        for ln in body:
            if WALKDEF.match(ln):
                bad.append('%s holds the walk macro\'s redefinition: %s' % (name or '(a function)', ln.strip()))
                break
        if at in selector_at:
            continue
        for ln in body:
            if COND.match(ln):
                bad.append('%s holds a directive: %s' % (name or '(a function)', ln.strip()))
                break
    return len(funcs) + len(vfuncs), bad


def body_at(lines, head):
    if head + 1 >= len(lines) or lines[head + 1] != '{':
        return None
    j = head + 2
    while j < len(lines) and not lines[j].startswith('}'):
        j += 1
    return lines[head + 2:j]


def selector_body(fn, body, args, above=()):
    """None when `body` is a selector's whole body, else why not; `above`
    names the functions defined above the selector."""
    if body is None:
        return 'its body does not open with a `{` line'
    if not body:
        return 'its body is empty'

    def call(ln, last):
        m = CALL.match(ln)
        if not m:
            return 'a line that is not one call: %r' % ln.strip()
        if m.group(2) != args:
            return 'a call that does not forward its parameters: %r' % ln.strip()
        if last and m.group(1) != fn + '__body':
            return 'the last arm calls %s, not %s__body' % (m.group(1), fn)
        if m.group(1) != fn + '__body' and not re.match(re.escape(fn) + r'__\w+$', m.group(1)):
            return 'a call to %s, which is not one of its helpers' % m.group(1)
        return None

    if len(body) == 1:
        m = CALL.match(body[0])
        if m and m.group(1) != fn + '__body' and re.match(re.escape(fn) + r'__\w+$', m.group(1)):
            if m.group(1) not in above:
                return 'it calls %s, which is not defined above it' % m.group(1)
            return call(body[0], False)
        return call(body[0], True)
    # the #if chain: #if, call, (#elif, call)*, #else, call, #endif
    want = 'if'
    for k, ln in enumerate(body):
        m = COND.match(ln)
        if want in ('if', 'cond'):
            if not m or (want == 'if' and m.group(1) != 'if') or \
               (want == 'cond' and m.group(1) not in ('elif', 'else')):
                return 'the chain is not #if/#elif/#else: %r' % ln.strip()
            seen_else = m.group(1) == 'else'
            want = 'call'
        elif want == 'call':
            why = call(ln, seen_else)
            if why:
                return why
            want = 'endif' if seen_else else 'cond'
        elif want == 'endif':
            if not m or m.group(1) != 'endif' or k != len(body) - 1:
                return 'the chain does not end at its #else arm\'s #endif'
            return None
    return 'the chain has no #else arm and #endif'


# ---- the planted controls ----------------------------------------------------

HELPER = ('static inline size_t rx_reqrun__body(const unsigned char *subject, size_t n, size_t pos)\n'
          '{\n    while (pos < n) { if (subject[pos] == 97) return pos; pos++; }\n    return n;\n}\n\n')
SELECTOR = ('static inline size_t rx_reqrun(const unsigned char *subject, size_t n, size_t pos)\n'
            '{\n    return rx_reqrun__body(subject, n, pos);\n}\n\n')
CHAIN = ('static inline size_t rx_reqrun__w16(const unsigned char *subject, size_t n, size_t pos)\n'
         '{\n    return rx_reqrun__body(subject, n, pos);\n}\n\n'
         'static inline size_t rx_reqrun(const unsigned char *subject, size_t n, size_t pos)\n'
         '{\n#if defined(__SSE2__)\n    return rx_reqrun__w16(subject, n, pos);\n'
         '#else\n    return rx_reqrun__body(subject, n, pos);\n#endif\n}\n\n')
LEVEL = ('static inline size_t rx_reqrun__w16(const unsigned char *subject, size_t n, size_t pos)\n'
         '{\n    return rx_reqrun__body(subject, n, pos);\n}\n\n')
CONTROLS = [
    # (name, text, expect a violation)
    ('routed', HELPER + SELECTOR, False),
    ('the D155 chain', HELPER + CHAIN, False),
    ('no FUNC at all', 'static int f(int x)\n{\n    return x;\n}\n', False),
    ('unrouted (the old shape)', HELPER.replace('rx_reqrun__body', 'rx_reqrun'), True),
    ('selector does work', HELPER + SELECTOR.replace('    return', '    pos++;\n    return'), True),
    ('selector drops a parameter', HELPER + SELECTOR.replace('(subject, n, pos)', '(subject, n, 0)'), True),
    ('helper below the selector', SELECTOR + HELPER, True),
    ('#if in a work body', HELPER.replace('{\n    while', '{\n#if 1\n    while').replace(
        '    return n;\n', '    return n;\n#endif\n') + SELECTOR, True),
    ('chain arm does work', HELPER + CHAIN.replace('#else\n    return', '#else\n    pos++;\n    return'), True),
    ('chain #else calls a level', HELPER + CHAIN.replace('#else\n    return rx_reqrun__body',
                                                       '#else\n    return rx_reqrun__w16'), True),
    # the target seam's one-call selector (U2+U3): the art's level, by name
    ('one call to a level', HELPER + LEVEL + SELECTOR.replace('rx_reqrun__body(', 'rx_reqrun__w16('), False),
    ('one call to a level not defined', HELPER + SELECTOR.replace('rx_reqrun__body(', 'rx_reqrun__w16('), True),
    ('one call to a level defined below', HELPER + SELECTOR.replace('rx_reqrun__body(', 'rx_reqrun__w16(')
     + LEVEL, True),
    ('one call to another FUNC\'s level', HELPER + LEVEL.replace('rx_reqrun__w16', 'rx_ofsskip__w16')
     + SELECTOR.replace('rx_reqrun__body(', 'rx_ofsskip__w16('), True),
    # the helper-parameter rule's own control (r78 C18WIRE-2, the ofsskip sibling): the helper
    # takes a table parameter the FUNC does not, so not the FUNC's own parameter list (HEAD fixes
    # `subject, n, pos`; the rule compares the table parameters after them)
    ('helper takes other parameters', HELPER.replace('size_t pos)', 'size_t pos, const unsigned char *t)')
     + SELECTOR, True),
]


# the vector span's shapes (U4): its heads, `int`, the forwarded `<s>, <c>`
VH = 'static inline __attribute__((always_inline%s)) int %s(const unsigned char *s, size_t c)\n'
VBODY = (VH % (', unused', 'rx_mf1_vs0__body') + '{\n    return c < 4 && s[c] == 97;\n}\n\n')
VSEL = (VH % ('', 'rx_mf1_vs0') + '{\n    return rx_mf1_vs0__body(s, c);\n}\n\n')
VLEVEL = (VH % ('', 'rx_mf1_vs0__w32') + '{\n    return rx_mf1_vs0__body(s, c);\n}\n\n')
# the walk's redefinition pair (R-64 U3, leg (d) as amended; S5898): after a function
# it is clean, inside any function body (at column 0 or indented) it is red
WPAIR = ('#undef RX_MF1_WV\n#define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) '
         'rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);\n')
WFN = 'static int rx__search(int x)\n{\n    return x;\n}\n'
CONTROLS += [
    ('the walk pair after a function', WFN + WPAIR, False),
    ('the walk pair inside a function body', WFN.replace('{\n', '{\n' + WPAIR), True),
    ('the walk pair indented inside a body', WFN.replace('{\n', '{\n' + ''.join(
        '    ' + l + '\n' for l in WPAIR.splitlines())), True),
    ('the walk pair inside a selector body', HELPER + SELECTOR.replace('{\n', '{\n' + WPAIR), True),
    # RECHECK-2's unknown-letter control: a `_W<letter>` name no writer emits today is still red
    ('an unknown-letter walk pair inside a body', WFN.replace('{\n', '{\n' + WPAIR.replace('_WV', '_WQ')), True),
]

VCONTROLS = [
    # (name, text, expect a violation, expected FUNC count)
    ('V routed (SIMD off)', VBODY + VSEL, False, 1),
    ('V one call to its level', VBODY + VLEVEL + VSEL.replace('__body(', '__w32('), False, 1),
    ('V selector does work', VBODY + VSEL.replace('    return', '    c++;\n    return'), True, 1),
    ('V selector drops a parameter', VBODY + VSEL.replace('(s, c)', '(s, 0)'), True, 1),
    ('V helper below the selector', VSEL + VBODY, True, 1),
    ('V level not defined above', VBODY + VSEL.replace('__body(', '__w32('), True, 1),
    # r78 C18WIRE-1: the level IS defined, but BELOW the selector (tells "above" from "absent")
    ('V level defined below', VBODY + VSEL.replace('__body(', '__w32(') + VLEVEL, True, 1),
    # r78 C18WIRE-2: the helper's parameters renamed (the helper-parameter rule's control)
    ('V helper takes other parameters', VBODY.replace('*s, size_t c', '*t, size_t c').replace(
        's[c]', 't[c]') + VSEL, True, 1),
    ('V unrouted', VBODY.replace('vs0__body', 'vs0'), True, 1),
]



def selftest():
    """[(name, ok)]: each control's verdict against its expectation."""
    out = []
    for name, text, expect in CONTROLS:
        n, why = check(text)
        out.append((name, bool(why) == expect, why))
    for name, text, expect, nf in VCONTROLS:     # the V leg counts its FUNC, too
        n, why = check(text)
        out.append((name + ' (counts %d FUNC)' % nf, n == nf and bool(why) == expect, why))
    return out


if __name__ == '__main__':
    bad = 0
    for name, ok, why in selftest():
        print('%s: control %s%s' % ('PASS' if ok else 'FAIL', name, '' if ok else ' (%s)' % why))
        bad += not ok
    # `--selftest` (or no argument) runs the planted controls alone; the controls run on every
    # invocation, and any other argument is an artifact's file path
    paths = [x for x in sys.argv[1:] if x != '--selftest']
    if paths:
        for path in paths:
            n, why = check(open(path, encoding='utf-8', errors='surrogateescape').read())
            print('%s: %d FUNC(s)%s' % (path, n, ''.join('\n  ' + w for w in why)))
            bad += bool(why)
    sys.exit(1 if bad else 0)

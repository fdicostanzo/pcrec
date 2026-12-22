#!/usr/bin/env python3
"""tests/core/first_row_check.py -- THE FALLBACK-ROW CHECK (architecture.md's
register row 19), run by run_core_tests.sh.

`PCREC_FIRST_ROW` (src/core/internal.h) takes a table's LAST row without
asking it, so a last row that can decline is taken anyway, silently. This
check reads every table walked that way and holds its last row to two facts:

 (1) no option denies it: the row's text names no public option bit, no
     internal key and no restored arm (`DENY_RE`);
 (2) its test always holds: the member the walk's `test` calls on the row is
     NULL (never asked) or a function whose body is `return true;`.

A table walked by `PCREC_FIRST_ROW_OR_NONE` tests its last row too and is
not in the population.

A walk is a use of `PCREC_FIRST_ROW(` or of a macro that passes a parameter
on to it as the table (`DFA_SELECT`). The table's row type and the tested
member are read from the C text; a walk this file cannot read is a FAIL,
never a skip. THE POPULATION'S CONTROL is a line count over the RAW text
(`raw_uses`), which shares nothing with the parser, plus a floor on the
distinct tables. A self-test plants each fault in memory and must see it red
on its own line before the tree is judged.

WHAT IT CANNOT SEE: a hand-written first-match loop, and a test that always
holds but is written another way than `return true;` (a FAIL here: spell it so).
Also green (r281 F6, none in the tree): a second conjunct in the walk's test,
designated rows whose index order is not textual, a deny through an alias macro.
The self-test's five plants do not hold the population controls (r281 F7).
Exit 0 green, 1 red.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import list_files  # population pins (D209 item 4)

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..')
WALK = 'PCREC_FIRST_ROW'
DENY_RE = re.compile(r'\bPCREC_(?:NO|FORCE)_\w+|\bPCREC_XKEY\s*\(|\bPCREC_WALK_ARM\s*\(')
TABLE_FLOOR = 17    # distinct tables at the check's birth (lane lookrm)
OPEN, CLOSE = '([{', ')]}'


class Unread(Exception):
    """A walk, table or type this file cannot read."""


def blank(s):
    """`s` with every comment and string body blanked, newlines kept."""
    def rep(m):
        t = m.group(0)
        if t[0] in '"\'':
            return t[0] + '_' * (len(t) - 2) + t[0]
        return re.sub(r'[^\n]', ' ', t)
    return re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', rep, s, flags=re.S)


def match_at(s, i):
    """The index just past the bracket that closes the one at `s[i]`."""
    d = 0
    for j in range(i, len(s)):
        if s[j] in OPEN:
            d += 1
        elif s[j] in CLOSE:
            d -= 1
            if d == 0:
                return j + 1
    raise Unread('unbalanced bracket')


def split_top(s, sep):
    """`s` split at the `sep` characters outside every bracket, stripped."""
    out, d, k = [], 0, 0
    for i, c in enumerate(s):
        if c in OPEN:
            d += 1
        elif c in CLOSE:
            d -= 1
        elif c == sep and d == 0:
            out.append(s[k:i].strip())
            k = i + 1
    out.append(s[k:].strip())
    return [x for x in out if x]


def defines(s):
    """Every function-like `#define` of `s`: (name, params, body, start, end)."""
    for m in re.finditer(r'^[ \t]*#[ \t]*define[ \t]+(\w+)\(([^)]*)\)((?:[^\n]*\\\n)*[^\n]*)', s, re.M):
        yield (m.group(1), [p.strip() for p in m.group(2).split(',')],
               m.group(3).replace('\\\n', ' \n'), m.start(), m.end())


def calls(s, name):
    """The argument list of every `name(` in `s`, with its offset."""
    for m in re.finditer(r'\b' + name + r'\s*\(', s):
        i = m.end() - 1
        yield m.start(), split_top(s[i + 1:match_at(s, i) - 1], ',')


def function(srcs, home, name):
    """(parameter text, body) of the function `name`, its own file first."""
    pat = re.compile(r'\b' + re.escape(name) + r'\s*\(')
    for p in [home] + [q for q in srcs if q != home]:
        s = srcs[p]
        for m in pat.finditer(s):
            e = match_at(s, m.end() - 1)
            b = re.match(r'\s*\{', s[e:])
            if b:
                o = e + b.end() - 1
                return s[m.end():e - 1], s[o + 1:match_at(s, o) - 1]
    raise Unread(f'no definition of the function {name}')


def struct_body(srcs, home, name):
    """The member text of the struct type `name` (a typedef or a tag)."""
    for p in [home] + [q for q in srcs if q != home]:
        s = srcs[p]
        for m in re.finditer(r'\bstruct\s*(\w*)\s*\{', s):
            e = match_at(s, m.end() - 1)
            t = re.match(r'\s*(\w+)\s*;', s[e:])
            is_typedef = re.search(r'\btypedef\s+$', s[:m.start()])
            if m.group(1) == name or (is_typedef and t and t.group(1) == name):
                return s[m.end():e - 1]
    raise Unread(f'no definition of the row type {name}')


def members(body):
    """The struct's members in order: (name, type text)."""
    out = []
    for d in split_top(body, ';'):
        fp = re.search(r'\(\s*\*\s*(?:const\s+)?(\w+)\s*\)\s*\(', d)
        if fp:
            out.append((fp.group(1), ''))
            continue
        parts = split_top(d, ',')
        ty = re.sub(r'\W*\w+\s*(\[[^\]]*\]|:\s*\d+)?\s*$', '', parts[0])
        for q in parts:
            out.append((re.search(r'(\w+)\s*(?:\[[^\]]*\]|:\s*\d+)?\s*$', q).group(1), ty))
    return out


def member_value(srcs, home, body, row, path):
    """The initializer text the brace row `row` gives member `path`, '' if none."""
    mem = members(body)
    names = [n for n, _ in mem]
    if path[0] not in names:
        raise Unread(f'the row type has no member {path[0]}')
    at, val = 0, ''
    for f in split_top(row.strip()[1:-1], ','):
        d = re.match(r'\.(\w+)\s*=\s*(.*)$', f, re.S)
        if d:
            if d.group(1) not in names:
                raise Unread(f'initializer names no member {d.group(1)}')
            at, f = names.index(d.group(1)), d.group(2)
        if at < len(names) and names[at] == path[0]:
            val = f
        at += 1
    if len(path) == 1 or not val:
        return val
    inner = mem[names.index(path[0])][1].replace('const', '').split()[-1]
    return member_value(srcs, home, struct_body(srcs, home, inner), val, path[1:])


def table(srcs, home, name):
    """(file, struct member text, rows) of the array `name`."""
    pat = re.compile(r'\b' + re.escape(name) + r'\s*\[\s*\w*\s*\]\s*=\s*\{')
    for p in [home] + [q for q in srcs if q != home]:
        s = srcs[p]
        m = pat.search(s)
        if not m:
            continue
        rows = split_top(s[m.end():match_at(s, m.end() - 1) - 1], ',')
        before = s[:m.start()].rstrip()
        if before.endswith('}'):    # `struct [TAG] { .. } name[]`
            d = 0
            for i in range(len(before) - 1, -1, -1):
                d += (before[i] == '}') - (before[i] == '{')
                if d == 0:
                    return p, before[i + 1:-1], rows
        return p, struct_body(srcs, p, re.search(r'(\w+)$', before).group(1)), rows
    raise Unread(f'no definition of the table {name}')


def tested_member(srcs, home, row, test):
    """The member path the walk's `test` calls on the row, through one helper."""
    m = re.search(r'\b' + row + r'\s*->\s*(\w+(?:\s*\.\s*\w+)*)\s*\(', test)
    if m:
        return re.split(r'\s*\.\s*', m.group(1))
    for f in re.finditer(r'\b(\w+)\s*\(', test):
        args = split_top(test[f.end():match_at(test, f.end() - 1) - 1], ',')
        if row in args:
            params, body = function(srcs, home, f.group(1))
            q = re.search(r'(\w+)$', split_top(params, ',')[args.index(row)]).group(1)
            m = re.search(r'\b' + q + r'\s*->\s*(\w+(?:\s*\.\s*\w+)*)\s*\(', body)
            if m:
                return re.split(r'\s*\.\s*', m.group(1))
    raise Unread('the walk\'s test calls no member of the row')


def always(srcs, home, val):
    """Does the test `val` hold for every input (NULL: never asked)?"""
    if val in ('', 'NULL', '0'):
        return True
    if not re.fullmatch(r'\w+', val):
        raise Unread(f'the last row\'s test is not a function name: {val[:40]}')
    body = function(srcs, home, val)[1]
    return re.sub(r'\(\s*void\s*\)\s*\w+\s*;|\s+', '', body) == 'returntrue;'


def raw_uses(raw, name):
    """The population's control: RAW lines that use macro `name`, no parser."""
    n = 0
    for t in raw.values():
        for line in t.split('\n'):
            if name + '(' in line and not re.match(r'\s*(\*|/\*|//|#\s*define\s+' + name + r'\b)', line):
                n += line.count(name + '(')
    return n


def check(raw):
    """(failure lines, distinct tables, walks) of the {path: raw text} set."""
    bad, seen, walks = [], {}, []
    srcs = {p: blank(t) for p, t in raw.items()}
    wrap, inside = {}, 0
    for p, s in srcs.items():
        spans = []
        for name, params, body, a, b in defines(s):
            if name == WALK:
                spans.append((a, b))
                continue
            for _, args in calls(body, WALK):
                inside += 1
                spans.append((a, b))
                tab = args[0].strip('() ')
                if tab not in params:
                    bad.append(f'{p}: macro {name} walks {tab}, not a parameter: this check cannot read it')
                    continue
                wrap[name] = (params.index(tab), args[1], args[2])
        for off, args in calls(s, WALK):
            if any(a <= off < b for a, b in spans):
                continue
            walks.append((p, args[0], args[1], args[2]))
    for name, (k, row, test) in wrap.items():
        got = 0
        for p, s in srcs.items():
            for off, args in calls(s, name):
                if re.search(r'#[ \t]*define[ \t]+$', s[max(0, off - 40):off]):
                    continue
                got += 1
                walks.append((p, args[k], row, test))
        want = raw_uses(raw, name)
        if got != want:
            bad.append(f'population: {got} walks read through {name}, the raw text holds {want}')
    direct = len(walks) - sum(raw_uses(raw, n) for n in wrap)
    want = raw_uses(raw, WALK)
    if direct + inside != want:
        bad.append(f'population: {direct + inside} uses of {WALK} read, the raw text holds {want}')
    for p, tab, row, test in walks:
        try:
            home, body, rows = table(srcs, p, tab)
            if any('#' in x for x in rows):
                raise Unread('a preprocessor line inside the table')
            last = re.sub(r'^\[[^\]]*\]\s*=\s*', '', rows[-1])
            if not last.startswith('{'):
                raise Unread(f'the last row is not a brace initializer: {last[:40]}')
            d = DENY_RE.search(last)
            if d:
                bad.append(f'{tab} ({home}): an option denies the last row ({d.group(0)})')
            val = member_value(srcs, home, body, last, tested_member(srcs, p, row, test))
            if not always(srcs, home, val):
                bad.append(f'{tab} ({home}): the last row\'s test {val} can fail, and the walk never asks it')
            seen[tab] = home
        except Unread as e:
            bad.append(f'{tab} ({p}): cannot read this walk: {e}')
    if len(seen) < TABLE_FLOOR:
        bad.append(f'population: {len(seen)} tables, floor {TABLE_FLOOR}')
    return sorted(set(bad)), seen, len(walks)


def planted(raw, path, old, new):
    """`raw` with `old` replaced by `new` once in the file ending in `path`."""
    p = next(q for q in raw if q.endswith(path))
    if raw[p].count(old) != 1:
        raise SystemExit(f'FAIL: first_row self-test: the anchor "{old}" is in {path} '
                         f'{raw[p].count(old)} times, want 1: re-aim the plant')
    return {**raw, p: raw[p].replace(old, new)}


def main():
    raw = {}
    for d, _, fs in os.walk(os.path.join(ROOT, 'src')):
        for f in fs:
            if f.endswith(('.c', '.h')):
                p = os.path.join(d, f)
                raw[os.path.relpath(p, ROOT)] = open(p, errors='replace').read()
    m = list_files.mismatch("src_ch", len(raw))
    if m:
        print("FAIL: " + m)
        return 1
    bad, seen, walks = check(raw)
    rc = 0
    for b in bad:
        print('FAIL: first_row: ' + b)
        rc = 1
    plants = [
        ('a real test on a last row', 'pflw_rep can fail', 'src/core/compile.c',
         '{ "no-rep",   pflw_always,', '{ "no-rep",   pflw_rep,'),
        ('a real test on a nested last row', 'view_eol_only_applies can fail', 'src/gen/emit_dfa.c',
         '{ { "none",    0, cand_always, NULL }, NULL                  },',
         '{ { "none",    0, view_eol_only_applies, NULL }, NULL                  },'),
        ('a denied last row', 'an option denies the last row (PCREC_NO_SCAN_EDGE)', 'src/gen/emit_dfa.c',
         '{ { "table-walk", 0, ', '{ { "table-walk", PCREC_NO_SCAN_EDGE, '),
        ('a restore table walked with its last row untested', 'an option denies the last row (PCREC_WALK_ARM(',
         'src/facts/req.c', 'PCREC_FIRST_ROW_OR_NONE(rr_alt_rows,', 'PCREC_FIRST_ROW(rr_alt_rows,'),
        ('a table this check cannot find', 'no definition of the table no_such_rows', 'src/core/compile.c',
         'PCREC_FIRST_ROW(pflw_rows,', 'PCREC_FIRST_ROW(no_such_rows,'),
    ]
    for name, want, path, old, new in plants:
        added = [g for g in check(planted(raw, path, old, new))[0] if g not in bad]
        if any(want in b for b in bad):
            continue    # the tree is red on this clause already: reported below
        if not any(want in g for g in added):
            print(f'FAIL: first_row self-test: the plant "{name}" was not caught '
                  f'(want a line holding "{want}"; added {added or "none"})')
            rc = 1
    if rc == 0:
        print(f'PASS: first_row: {len(seen)} tables over {walks} {WALK} walks end in a row no option '
              f'denies and whose test always holds ({len(plants)} self-test plants red)')
    return rc


if __name__ == '__main__':
    sys.exit(main())

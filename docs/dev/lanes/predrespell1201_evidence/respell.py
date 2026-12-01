#!/usr/bin/env python3
"""predrespell1201 P2: respell the predicate documents' printed programs to the 2026-12-01 ruled syntax.

Run from the worktree root: python3 -I -B <this dir>/respell.py [--apply] [--report FILE]
Without --apply it only prints what would change. The census is a separate script (census.py).

SCOPE: the base files core.md, library.md, parked.md (every inline code span, plus macro HEADS written in prose
just before ` :=`): the current definition. NOT touched: the record, filed reviews, lane reports, and the three
details files (the reasoning record: his words verbatim under `rulings:`, and the readings, rejected candidates and
history as they were stated and RUN then; respelling them would make a recorded run claim a text never run; the
census counts what they keep); in a base file, a span inside a prose double quote (his words or a
record quote) or directly after the word "his" (his own spelling, attributed); subject spans of a mode line (the text
matched, not a program). Overrides (OVERRIDES below) replace a whole span exactly, for the context-dependent cases a
token rule cannot decide (each with its reason); every other change is a numbered rule R1..R20, each logged.
"""
import re
import sys
import collections

FILES_BASE = ['core.md', 'library.md', 'parked.md']
FILES_DET = ['core_details.md', 'library_details.md', 'parked_details.md']
DIR = 'docs/design/predicates/'

LOG = collections.Counter()

# ---------------------------------------------------------------------------------------------------------------
# masking: rx literals and strings are opaque operands in the expression language; holes inside a literal are code
# again and are respelled recursively.


def _scan_hole(s, i):
    """s[i] is just after '${'; return index of the matching '}' (code-level brace counting, literals skipped)."""
    depth = 0
    while i < len(s):
        c = s[i]
        if c == '"':
            j = i + 1
            while j < len(s) and s[j] != '"':
                j += 2 if s[j] == '\\' else 1
            i = j + 1
            continue
        if c == '/':
            i = _scan_rx(s, i)[0]
            continue
        if c == '{':
            depth += 1
        elif c == '}':
            if depth == 0:
                return i
            depth -= 1
        i += 1
    return -1


def _scan_rx(s, i):
    """s[i] == '/'; return (end index after the literal incl. flags, list of (start,end) hole contents)."""
    j = i + 1
    holes = []
    while j < len(s):
        c = s[j]
        if c == '\\':
            j += 2
            continue
        if c == '$' and s[j + 1:j + 2] == '{':
            e = _scan_hole(s, j + 2)
            if e < 0:
                return len(s), holes
            holes.append((j + 2, e))
            j = e + 1
            continue
        if c == '/':
            j += 1
            while j < len(s) and s[j] in 'imsxn':
                j += 1
            return j, holes
        j += 1
    return len(s), holes


def mask(code, ctx):
    """Replace each rx literal / string by \x00N\x00; respell holes inside literals first. Returns (masked, table)."""
    out = []
    table = []
    i = 0
    while i < len(code):
        c = code[i]
        if c == '"':
            j = i + 1
            while j < len(code) and code[j] != '"':
                j += 2 if code[j] == '\\' else 1
            table.append(code[i:j + 1])
            out.append('\x00%d\x00' % (len(table) - 1))
            i = j + 1
            continue
        if c == '/':
            e, holes = _scan_rx(code, i)
            lit = code[i:e]
            # respell holes (relative positions)
            if holes:
                pieces = []
                last = i
                for (a, b) in holes:
                    pieces.append(code[last:a])
                    pieces.append(respell_code(code[a:b], ctx))
                    last = b
                pieces.append(code[last:e])
                lit = ''.join(pieces)
            table.append(lit)
            out.append('\x00%d\x00' % (len(table) - 1))
            i = e
            continue
        out.append(c)
        i += 1
    return ''.join(out), table


def unmask(s, table):
    return re.sub(r'\x00(\d+)\x00', lambda m: table[int(m.group(1))], s)


# ---------------------------------------------------------------------------------------------------------------
# helpers on masked code

def match_close(s, i):
    """s[i] is an opening bracket; index of its partner, or -1."""
    pairs = {'(': ')', '[': ']', '{': '}'}
    st = []
    for j in range(i, len(s)):
        c = s[j]
        if c in pairs:
            st.append(pairs[c])
        elif c in ')]}':
            if not st or st[-1] != c:
                return -1
            st.pop()
            if not st:
                return j
    return -1


def split_top(s, sep):
    """split s at depth-0 occurrences of the one-char separator sep."""
    parts, d, cur = [], 0, []
    for c in s:
        if c in '([{':
            d += 1
        elif c in ')]}':
            d -= 1
        if c == sep and d == 0:
            parts.append(''.join(cur))
            cur = []
        else:
            cur.append(c)
    parts.append(''.join(cur))
    return parts


def is_operand_end(ch):
    return ch.isalnum() or ch in '_)]}\x00$@.'


def sub(rule, pat, rep, s, flags=0):
    new, n = re.subn(pat, rep, s, flags=flags)
    if n:
        LOG[rule] += n
    return new


# ---------------------------------------------------------------------------------------------------------------
# the rules, on masked code

OPTION_NAMES = {'i': 'case-insensitive', 's': 'dot-all', 'm': 'multi-line', 'x': 'extended-pattern-literals',
                'n': 'no-auto-capture'}


def r_effects(s):
    # R2 at-sign-roles + one-strictness-control + words-and-strings: `@` leaves every effect; options take strings
    s = sub('R2', r'@options\.strict\b', 'warn.error', s)

    def opt(m):
        arg = m.group(1).strip()
        if arg in ('', '..', '...'):
            return 'options.on(%s)' % arg
        neg = arg.startswith('-')
        letter = arg.lstrip('-')
        if letter in OPTION_NAMES:
            return 'options.%s(\x01%s\x01)' % ('off' if neg else 'on', OPTION_NAMES[letter])
        return m.group(0)
    new, n = re.subn(r'@options\(([^()]*)\)', opt, s)
    if n:
        LOG['R2'] += n
    s = new
    s = sub('R2', r'@options\b', 'options.on', s)
    s = sub('R2', r'@warn\b', 'warn', s)
    s = sub('R2', r'@export\b', 'export', s)
    # R13 counting-family-home: assert members renamed
    s = sub('R13', r'@?assert\.some\b', 'assert.nonempty', s)
    s = sub('R13', r'@?assert\.none\b', 'assert.empty', s)
    s = sub('R2', r'@assert\b', 'assert', s)
    return s


def r_lists(s):
    # R4 parentheses-transparent + one-equals: name lists in braces; `(=)` every member is `{*}`
    s = sub('R4', r'\(=\)', '{*}', s)
    s = sub('R4', r'\(=, (\w+) = (\w+)\)', r'{*, \1 = \2}', s)
    # an export list's renames `[(y = year) = X]` -> `[{y = year} = X]`
    s = sub('R4', r'\[\((\w+ = \w+(?:, \w+(?: = \w+)?)*)\) = ', r'[{\1} = ', s)
    s = sub('R4', r'(?<![=\w])\(=(\w+)((?:, =\w+)*)\)(?!\s*:=)',
            lambda m: '{' + m.group(1) + m.group(2).replace('=', '') + '}', s)
    # binding lists at a statement start: `(...) := X` -> `{...} := X`, entries `n := v`, shorthand `=n` -> `n`
    def bl(m):
        inner = m.group(1)
        inner = re.sub(r'(?:(?<=^)|(?<=, ))=(\w+)', r'\1', inner)
        inner = re.sub(r'(\w+) = ', r'\1 := ', inner)
        return '{' + inner + '} :='
    s = sub('R4', r'^\(([^()]*)\) :=', bl, s)
    def bl2(m):
        inner = m.group(1)
        inner = re.sub(r'(\w+) = ', r'\1 := ', inner)
        return '{' + inner + '} :='
    s = sub('R4', r'^\{([^{}]*=[^{}]*)\} :=', bl2, s) if re.match(r'^\{[^{}]*[^:]= ', s) else s
    return s


def r_symbols(s):
    # R5 one-equals: symbol `x=` -> `->x`; a decline default `l = _=` -> `->l := _`; by name `l = x=` -> `l := ->x`
    s = sub('R5', r'(?<![\w.])(\w+) = _=(?=[,)])', r'->\1 := _', s)
    s = sub('R5', r'(?<![\w.])(\w+) = \(?(\w+)=\)?(?=[,)]|$)', r'\1 := ->\2', s)
    s = sub('R5', r'(?<![\w.=<>!:])([A-Za-z_][\w.]*)=(?=[,)]|$)', r'->\1', s)
    return s


def r_refs_shorthand(s):
    # R6 one-equals: a reference in a HEAD `B(=date) :=` -> `B(<-date) :=`; a call shorthand `f(=x)` -> `f(x := x)`
    s = sub('R6', r'\b(\w+)\(=(\w+)\)(?=\s*:=)', r'\1(<-\2)', s)
    s = sub('R6', r'\b(\w+)\(=(\w+)\)', r'\1(\2 := \2)', s)
    return s


def r_named(s):
    # R7 one-equals: `name = value` directly inside call parentheses (a named argument or a head default) -> `:=`
    out = list(s)
    st = []
    for i, c in enumerate(s):
        if c in '([{':
            kind = c
            if c == '(' and i > 0 and (s[i - 1].isalnum() or s[i - 1] == '_'):
                kind = 'call'
            st.append(kind)
        elif c in ')]}':
            if st:
                st.pop()
        elif c == '=' and st and st[-1] == 'call':
            prev = s[i - 1] if i else ''
            nxt = s[i + 1] if i + 1 < len(s) else ''
            if prev == ' ' and nxt == ' ' and re.search(r'(?:^|[(,] ?)[A-Za-z_]\w* $', s[:i]):
                out[i] = ':='
                LOG['R7'] += 1
    return ''.join(out)


def r_arrays(s):
    # R8 one-labelled-alternation: `{}` the one constructor: an array `[a, b]` (or `[a = A, b = B]`) at an operand
    # start becomes `{a, b}`; a `[a = A | b = B]` (each alternative labelled) becomes `{a = A, b = B}`.
    i = 0
    while True:
        i = s.find('[', i)
        if i < 0:
            return s
        j = i - 1
        while j >= 0 and s[j] == ' ':
            j -= 1
        if j >= 0 and is_operand_end(s[j]) and not s[max(0, j - 2):j + 1].endswith('...'):
            i += 1
            continue
        e = match_close(s, i)
        if e < 0:
            return s
        inner = s[i + 1:e]
        commas = split_top(inner, ',')
        bars = split_top(inner, '|')
        if len(commas) > 1:
            s = s[:i] + '{' + inner + '}' + s[e + 1:]
            LOG['R8'] += 1
        elif len(bars) > 1 and all(re.match(r'\s*[A-Za-z_]\w* = ', b) for b in bars):
            s = s[:i] + '{' + ', '.join(b.strip() for b in bars) + '}' + s[e + 1:]
            LOG['R8'] += 1
        i += 1


def r_numlabel(s):
    # R9 numeral-as-label: a group number left of `:` is read `$N`
    s = sub('R9', r'(?<![\w)\]])\((\d+)(\s*\??:)', r'($\1\2', s)
    return s


def r_values(s):
    # R10 number-or-text-literal: `==` dropped; `between` is `range`
    s = sub('R10', r'==\s*', '', s)
    s = sub('R10', r'\bbetween\(low = (\w+), high = (\w+)\)', r'range(\1, \2)', s)
    s = sub('R10', r'\bbetween\(low := (\w+), high := (\w+)\)', r'range(\1, \2)', s)
    s = sub('R10', r'\bbetween\b', 'range', s)
    # R11 dollar-in-pattern
    s = sub('R11', r'\bpattern\(\$(\w+)\)', r'pattern(\1)', s)
    return s


def _args(s, i):
    """s[i] == '('; return (end, [args]) split at depth-0 commas."""
    e = match_close(s, i)
    return e, [a.strip() for a in split_top(s[i + 1:e], ',')]


def r_counting(s):
    # R12 counting-family-home: `occurs.none(@d, S)` -> `!some(@d, S)`; exactly/at_least/at_most: acted-on first,
    # tested set, then the count (naming-pass argument order)
    s = sub('R12', r'\boccurs\.none\(', '!some(', s)
    while True:
        m = re.search(r'(?:\boccurs\.)?\b(exactly|at_least|at_most)\((?=[^@)]*,\s*@)', s)
        if not m:
            return s
        e, a = _args(s, m.end() - 1)
        if len(a) == 3 and a[1].startswith('@'):
            s = s[:m.start()] + '%s(%s, %s, %s)' % (m.group(1), a[1], a[2], a[0]) + s[e + 1:]
            LOG['R12'] += 1
        else:
            return s


def r_names(s):
    # R14 naming-pass
    for old, new in (('startsWith', 'starts_with'), ('endsWith', 'ends_with'), ('upperStart', 'upper_start'),
                     ('lengthSorted', 'length_sorted'), ('strlen', 'length_of'), ('sorted', 'sort'),
                     ('distinct', 'unique')):
        s = sub('R14', r'\b%s\b' % old, new, s)
    s = sub('R14', r'(?<![\w.])left\(', 'left_of(', s)
    s = sub('R14', r'\bprefix_in\.', 'left.', s)
    for old, new in (('prefix_in', 'left'), ('suffix_in', 'right')):
        while True:
            m = re.search(r'\b%s\(' % old, s)
            if not m:
                break
            e, a = _args(s, m.end() - 1)
            if len(a) == 2:
                s = s[:m.start()] + '%s(%s, %s)' % (new, a[1], a[0]) + s[e + 1:]
            else:
                s = s[:m.start()] + new + s[m.end() - 1:]
            LOG['R14'] += 1
    while True:
        m = re.search(r'\bslice_in\(', s)
        if not m:
            break
        e, a = _args(s, m.end() - 1)
        if len(a) == 3:
            s = s[:m.start()] + 'slice(%s, %s, %s)' % (a[2], a[0], a[1]) + s[e + 1:]
        else:
            s = s[:m.start()] + 'slice' + s[m.end() - 1:]
        LOG['R14'] += 1
    return s


UNSLASHED = re.compile(r'^\\[dwsDWS]$')


def _operand_left(s, i):
    """the operand ending just before index i (s[i-1] is its last char)."""
    j = i
    d = 0
    while j > 0:
        c = s[j - 1]
        if c in ')]}':
            d += 1
        elif c in '([{':
            if d == 0:
                break
            d -= 1
        elif d == 0 and c in ' ,:<>|&!~':
            break
        j -= 1
    return j


def _operand_right(s, i):
    j = i
    d = 0
    while j < len(s):
        c = s[j]
        if c in '([{':
            d += 1
        elif c in ')]}':
            if d == 0:
                break
            d -= 1
        elif d == 0 and c in ' ,:|&':
            break
        j += 1
    return j


def _rxop(x):
    return '/' + x + '/' if UNSLASHED.match(x) else x


def r_math(s):
    # R15 plus-quantifier-or-addition: binary arithmetic is a call in `math` (`+` add, `-` sub, `*` mul, `%` mod)
    names = {'+': 'math.add', '-': 'math.sub', '*': 'math.mul', '%': 'math.mod'}
    while True:
        m = re.search(r'(?<=[\w)\]}\x00$]) ([-+*%]) (?=[\w(\[{\\\x00$])', s)
        if not m:
            return s
        a = _operand_left(s, m.start())
        b = _operand_right(s, m.end())
        left, right = s[a:m.start()], s[m.end():b]
        call = '%s(%s, %s)' % (names[m.group(1)], _rxop(left), _rxop(right))
        # parentheses that wrap exactly the arithmetic only group: drop them
        if a > 0 and s[a - 1] == '(' and b < len(s) and s[b] == ')' and not (a > 1 and (s[a - 2].isalnum() or s[a - 2] in '_.')):
            a -= 1
            b += 1
        s = s[:a] + call + s[b:]
        LOG['R15'] += 1


def respell_code(code, ctx):
    """respell one piece of the expression language (a span, a hole's content, or a prose head)."""
    m, table = mask(code, ctx)
    m = r_effects(m)
    m = r_refs_shorthand(m)
    m = r_lists(m)
    m = r_symbols(m)
    m = r_named(m)
    m = r_arrays(m)
    m = r_numlabel(m)
    m = r_values(m)
    m = r_counting(m)
    m = r_names(m)
    m = r_math(m)
    m = sub('R1', r'\bSEQ\b', '...', m)
    if ctx.get('rxname'):
        m = r_rxparam(m, ctx['rxname'])
    m = m.replace('\x01', '"')
    out = unmask(m, table)
    # R1 inside the literal table already respelled via holes; a string's content is never respelled
    return out


RX_MEMBERS = r'(?:alnum|any|any_but_newline|any_of|digit|digits|letter|none_of|range|repeat|space|word_char)'


def r_rxparam(s, name):
    # R16 naming-pass (5): the examples' parameter `rx` is spelled `x` (or the piece's free letter); `rx.member` of
    # the rx module unchanged
    return sub('R16', r'(?<![\w.])rx\b(?!\.%s\b)' % RX_MEMBERS, name, s)


# ---------------------------------------------------------------------------------------------------------------
# overrides: whole spans, exact text -> new text (context-dependent cases; each line's reason in OVERRIDE_WHY)

OVERRIDES = {}
OVERRIDE_WHY = {}


def ov(old, new, why):
    OVERRIDES[old] = new
    OVERRIDE_WHY[old] = why


exec(open(__file__.rsplit('/', 1)[0] + '/respell_overrides.py').read())

# ---------------------------------------------------------------------------------------------------------------
# line walking

SPAN = re.compile(r'(`+)(.+?)\1')
MODE_WORDS = re.compile(r'WHOLE|SEARCHED|FIND-ALL')
HEAD = re.compile(r'\b[A-Za-z_][\w.]*\((?:[^()`"]|\([^()`"]*\))*\)(?=\s*:=)')


def is_subject(line, a, b, inner):
    """a span on a mode line that is a subject (text matched), not a program."""
    if not MODE_WORDS.search(line):
        return False
    after = line[b:b + 9]
    before = line[max(0, a - 10):a]
    if re.match(r'@\d|@-|\s(HOLDS|FAILS|holds|fails|no match|none)\b|\s\[|,? ?\]|\s->|\s→', after):
        return True
    if re.search(r'(WHOLE|SEARCHED|FIND-ALL|\[|on) $', before):
        return True
    return False


def piece_rxname(lines):
    """the parameter letter replacing `rx` in a piece: x, else p, else q, else y."""
    text = ' '.join(lines)
    code = ' '.join(m.group(2) for m in SPAN.finditer(text))
    if not re.search(r'(?<![\w.])rx\b(?!\.%s\b)' % RX_MEMBERS, code):
        return None
    for cand in ('x', 'p', 'q', 'y'):
        if not re.search(r'(?<![\w.\\?])%s\b' % cand, re.sub(r'/(?:[^/\\]|\\.)*/', '', code)):
            return cand
    return 'p1'


def respell_line(line, ctx, state):
    """respell one line; state carries the prose-quote flag across lines of one paragraph."""
    if '``@' in line:  # an empty subject span (``@7) is one empty span, not a double-backtick delimiter
        out, ch = respell_line(line.replace('``@', '\x02@'), ctx, state)
        return out.replace('\x02@', '``@'), ch
    out = []
    pos = 0
    changed = False
    inq = state['inq']
    for m in SPAN.finditer(line):
        prose = line[pos:m.start()]
        # prose heads before ` :=` (outside a quote)
        prose_new = []
        p = 0
        for hm in HEAD.finditer(prose):
            seg = prose[p:hm.start()]
            q = inq ^ (seg.count('"') % 2 == 1)
            prose_new.append(seg)
            head = hm.group(0)
            if not q and not re.search(r'\bhis\s*$', seg):
                nh = respell_code(head + ' :=', ctx)[:-3]  # a head: the ` :=` after it decides `=x` (a reference)
                if nh != head:
                    changed = True
                    LOG['HEAD'] += 1
                head = nh
            prose_new.append(head)
            inq = q
            p = hm.end()
        seg = prose[p:]
        prose_new.append(seg)
        inq ^= (seg.count('"') % 2 == 1)
        out.append(''.join(prose_new))
        inner = m.group(2)
        before = line[max(0, m.start() - 8):m.start()]
        skip = inq or re.search(r'\b[Hh]is:?\s*\(?$', before) or is_subject(line, m.start(), m.end(), inner)
        new = inner
        if not skip:
            if inner in OVERRIDES:
                new = OVERRIDES[inner]
                LOG['OVR'] += 1
            else:
                new = respell_code(inner, ctx)
        if new != inner:
            changed = True
        out.append(m.group(1) + new + m.group(1))
        pos = m.end()
    tail = line[pos:]
    prose_new = []
    p = 0
    for hm in HEAD.finditer(tail):
        seg = tail[p:hm.start()]
        q = inq ^ (seg.count('"') % 2 == 1)
        prose_new.append(seg)
        head = hm.group(0)
        if not q:
            nh = respell_code(head + ' :=', ctx)[:-3]
            if nh != head:
                changed = True
                LOG['HEAD'] += 1
            head = nh
        prose_new.append(head)
        inq = q
        p = hm.end()
    seg = tail[p:]
    prose_new.append(seg)
    inq ^= (seg.count('"') % 2 == 1)
    out.append(''.join(prose_new))
    state['inq'] = inq
    return ''.join(out), changed


def walk(path, details):
    lines = open(path, encoding='utf-8').read().split('\n')
    out = []
    state = {'inq': False}
    field = None
    # pieces: from a heading to the next heading
    starts = [i for i, l in enumerate(lines) if l.startswith('#')] + [len(lines)]
    piece_of = {}
    for k in range(len(starts) - 1):
        for i in range(starts[k], starts[k + 1]):
            piece_of[i] = k
    names = {}
    for k in range(len(starts) - 1):
        names[k] = piece_rxname(lines[starts[k]:starts[k + 1]])
    changes = []
    for i, l in enumerate(lines):
        if l.startswith('#') or not l.strip() or not l.startswith(' '):
            state['inq'] = False  # a quote continues only onto an indented continuation line
        if details:
            fm = re.match(r'^(was|formerly|slugs|rulings|rejected|readings|evidence|history):', l)
            if fm:
                field = fm.group(1)
            if l.startswith('## '):
                field = None
            if field != 'readings':
                out.append(l)
                continue
        ctx = {'rxname': names.get(piece_of.get(i))}
        nl, ch = respell_line(l, ctx, state)
        if ch:
            changes.append((i + 1, l, nl))
        out.append(nl)
    return '\n'.join(out), changes


def main():
    apply = '--apply' in sys.argv
    total = 0
    for f in FILES_BASE:
        path = DIR + f
        new, changes = walk(path, False)
        total += len(changes)
        for (n, a, b) in changes:
            print('%s:%d\n  - %s\n  + %s' % (f, n, a, b))
        if apply:
            open(path, 'w', encoding='utf-8').write(new)
    print('respell: %d lines changed; rules %s' % (total, dict(sorted(LOG.items()))))


if __name__ == '__main__':
    main()

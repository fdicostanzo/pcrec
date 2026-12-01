#!/usr/bin/env python3
"""predrespell1201: the before/after token census of the OLD spellings, per file.

Run from the worktree root: python3 -I -B <this dir>/census.py BEFORE_REV [--list]
BEFORE_REV is the branch point (9fb6eec59). Counts are taken with plain regexes written here, NOT with respell.py's
rules (a census sharing its source with the respell would certify only itself). Each pattern is counted in every
inline code span of the file (where programs are printed) and, for the tokens that are never English words, in the
prose too. --list prints every remaining base-file occurrence with its class: QUOTE (inside a prose double quote:
his words or a record quote), HIS (directly after "his": his spelling, attributed), SUBJECT (a mode line's matched
text), OLD-NAMED (a sentence naming the old spelling as old, listed in census_reasons.tsv), or UNEXPLAINED.
The verdict is the last line; exit 1 iff an UNEXPLAINED base occurrence remains.
"""
import re
import subprocess
import sys

DIR = 'docs/design/predicates/'
FILES = ['core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md', 'parked_details.md']
BASE = FILES[:3]

# name, regex (searched in code spans), counted in prose too?
OLD = [
    ('SEQ', r'\bSEQ\b', True),
    ('@effect', r'@(?:options|warn|export|assert|import)\b', True),
    ('options.strict', r'options\.strict', True),
    ('occurs.', r'\boccurs\.', True),
    ('peek(', r'\bpeek\(', True),
    ('between(', r'\bbetween\(', True),
    ('==', r'==', False),
    ('pattern($', r'\bpattern\(\$', True),
    ('label = "', r'\blabel = "', True),
    ('(=)', r'\(=\)', True),
    ('(=name', r'\(=\w', True),
    ('name= (symbol)', r'(?<![\w.=<>!:])[A-Za-z_][\w.]*=(?=[,)]|$)', False),
    ('(N: group number', r'(?<![\w)\]$])\(\d+\s*\??:', False),
    ('startsWith/endsWith/upperStart/lengthSorted', r'\b(?:startsWith|endsWith|upperStart|lengthSorted)\b', True),
    ('strlen', r'\bstrlen\b', True),
    ('prefix_in/suffix_in/slice_in', r'\b(?:prefix|suffix|slice)_in\b', True),
    ('sorted/distinct(', r'\b(?:sorted|distinct)\(', False),
    ('rx parameter', r'(?<![\w.])rx\b(?!\.(?:alnum|any|any_but_newline|any_of|digit|digits|letter|none_of|range|repeat|space|word_char)\b)', False),
    ('binary arithmetic', r'(?<=[\w)\]$]) [-+*%] (?=[\w(\[$\\])', False),
    ('[a = A | b = B]', r'\[\s*\w+ = [^\[\]|]*\|\s*\w+ = ', False),
    ('named argument NAME = in a call', None, False),
    ('array [a, b]', None, False),
]

SPAN = re.compile(r'(`+)(.+?)\1')


def strip_rx(code):
    """drop rx literal and string contents (PCRE text and strings are not the language's tokens)."""
    out, i = [], 0
    while i < len(code):
        c = code[i]
        if c == '"':
            j = code.find('"', i + 1)
            j = len(code) if j < 0 else j
            out.append('""')
            i = j + 1
        elif c == '/':
            j = i + 1
            depth = 0
            while j < len(code):
                if code[j] == '\\':
                    j += 2
                    continue
                if code[j:j + 2] == '${':
                    depth += 1
                    out.append(' ')
                    j += 2
                    continue
                if code[j] == '}' and depth:
                    depth -= 1
                if code[j] == '/' and not depth:
                    break
                if depth:
                    out.append(code[j])
                j += 1
            out.append('//')
            i = j + 1
        else:
            out.append(c)
            i += 1
    return ''.join(out)


def count_named(code):
    n, st = 0, []
    for i, c in enumerate(code):
        if c in '([{':
            st.append('call' if c == '(' and i and (code[i - 1].isalnum() or code[i - 1] == '_') else c)
        elif c in ')]}':
            if st:
                st.pop()
        elif c == '=' and st and st[-1] == 'call' and code[i - 1:i] == ' ' and code[i + 1:i + 2] == ' ':
            n += 1
    return n


def count_arrays(code):
    n = 0
    for m in re.finditer(r'(?:^|[\s(,=|&!~^:{])\[', code):
        i = m.end() - 1
        d = 0
        for j in range(i, len(code)):
            if code[j] in '([{':
                d += 1
            elif code[j] in ')]}':
                d -= 1
                if d == 0:
                    break
            elif code[j] == ',' and d == 1:
                n += 1
                break
    return n


def counts(text):
    res = {}
    spans = []
    prose = []
    for line in text.split('\n'):
        line = line.replace('``@', '\x02@')
        spans += [strip_rx(m.group(2)) for m in SPAN.finditer(line)]
        prose.append(SPAN.sub(' ', line))
    code = '\n'.join(spans)
    ptext = '\n'.join(prose)
    for name, rx, inprose in OLD:
        if name.startswith('named'):
            res[name] = sum(count_named(s) for s in spans)
        elif name.startswith('array'):
            res[name] = sum(count_arrays(s) for s in spans)
        else:
            res[name] = len(re.findall(rx, code, re.M)) + (len(re.findall(rx, ptext)) if inprose else 0)
    return res


def classify(path, reasons):
    out = []
    inq = False
    for ln, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n').replace('``@', '\x02@')  # an empty subject span is not a delimiter
        if line.startswith('#') or not line.strip() or not line.startswith(' '):
            inq = False
        pos = 0
        for m in SPAN.finditer(line):
            pre = line[pos:m.start()]
            inq ^= pre.count('"') % 2 == 1
            code = strip_rx(m.group(2))
            for name, rx, _ in OLD:
                if rx is None or not re.search(rx, code):
                    continue
                before = line[max(0, m.start() - 8):m.start()]
                after = line[m.end():m.end() + 9]
                if inq:
                    cls = 'QUOTE'
                elif re.search(r'\b[Hh]is:?\s*\(?$', before):
                    cls = 'HIS'
                elif re.search(r'WHOLE|SEARCHED|FIND-ALL', line) and (
                        re.match(r'@\d|\s(HOLDS|FAILS)\b|\s\[', after) or re.search(r'(WHOLE|SEARCHED|FIND-ALL|\[) $', before)):
                    cls = 'SUBJECT'
                else:
                    key = '%s:%d:%s' % (path.split('/')[-1], ln, m.group(2))
                    cls = 'OLD-NAMED' if key in reasons else 'UNEXPLAINED'
                out.append((cls, path.split('/')[-1], ln, name, m.group(2), reasons.get('%s:%d:%s' % (path.split('/')[-1], ln, m.group(2)), '')))
            pos = m.end()
        inq ^= line[pos:].count('"') % 2 == 1
    return out


def main():
    rev = sys.argv[1]
    here = __file__.rsplit('/', 1)[0]
    reasons = {}
    try:
        for row in open(here + '/census_reasons.tsv', encoding='utf-8'):
            if row.strip() and not row.startswith('#'):
                k, why = row.rstrip('\n').split('\t', 1)
                reasons[k] = why
    except FileNotFoundError:
        pass
    print('# old spelling\tfile\tbefore\tafter')
    for f in FILES:
        before = subprocess.run(['git', 'show', '%s:%s%s' % (rev, DIR, f)], capture_output=True, text=True).stdout
        after = open(DIR + f, encoding='utf-8').read()
        cb, ca = counts(before), counts(after)
        for name, _, _ in OLD:
            if cb[name] or ca[name]:
                print('%s\t%s\t%d\t%d' % (name, f, cb[name], ca[name]))
    rows = []
    for f in BASE:
        rows += classify(DIR + f, reasons)
    tally = {}
    for r in rows:
        tally[r[0]] = tally.get(r[0], 0) + 1
    if '--list' in sys.argv:
        for r in rows:
            print('%s\t%s:%d\t%s\t`%s`\t%s' % r)
    bad = tally.get('UNEXPLAINED', 0)
    print('census: base remaining %s; details files not respelled (the reasoning record); %s' % (
        dict(sorted(tally.items())), 'UNEXPLAINED %d' % bad if bad else 'every remaining base occurrence classed'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

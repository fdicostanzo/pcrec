#!/usr/bin/env python3
"""tests/core/label_printers_check.py ROOT -- THE LIST OF WHAT PRINTS A LABEL under src/gen, so that a second writer of a DFA
written as code cannot come in unseen (docs/design/dfa_engine/one_writer_design.md section 8; src/gen/state_code.c is the one).

Every string literal of src/gen/*.c and *.h (literals side by side are one) that holds a C label (an identifier, its `%` pieces
included, then `:`, at the start of the literal or of a line in it, behind blanks, tabs or a `}`) is attributed to its function and compared, both ways and by count, with
tests/core/label_printers.tsv: a new one is red until it is entered with what it is, and so is a row whose printer is gone.
A `default:` is no label of its own (nor a `case`, which has a blank). Behind the colon stands the end of the literal or the
line, a `;`, a brace or a comment, or a statement up to its `;`; where the name has a `%` piece, as a state's has, anything
behind a blank. Prose in an emitted comment (`note: ..`) has neither form.

WHAT IT CANNOT SEE: a label put together from pieces none of which has the form (`"%s"` with the colon in the argument, a
`PRId32` between two literals), one without a `%` in front of text that is no whole statement, one behind other text on its
line, and one printed outside src/gen; the kit's text (memfn/) is not read. A self-test plants a printer under another name, in
five spellings, one inside a longer text and a row with no printer, in memory, before the tree is judged. Prints PASS:/FAIL:
lines; exit 1 on a FAIL."""
import collections
import glob
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
TABLE = 'tests/core/label_printers.tsv'
TOKEN = re.compile(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"(?:\s*"(?:\\.|[^"\\\n])*")*|\'(?:\\.|[^\'\\\n])*\'', re.S)
LABEL = re.compile(r'(?:^|\\n)(?: |\\t|\})*(?:%s +)?((?:[A-Za-z_]|%[-*0-9]*[a-z]+)(?:\w|%[-*0-9]*[a-z]+)*):'
                   r'(?=($|\\n| *(?:[;{]|/\*|//)| [^\\]*;(?:$|\\n))| |\\t)')
LITERAL = re.compile(r'"((?:\\.|[^"\\\n])*)"')
HEAD = re.compile(r'(\w+)\s*\([^;{}]*\)\s*$')


def labels(text):
    """[(function, label)] of one source text."""
    found, code, at = [], [], 0
    for m in TOKEN.finditer(text):
        code.append(text[at:m.start()])
        if m.group()[0] == '"':
            for x in LABEL.finditer(''.join(LITERAL.findall(m.group()))):
                if not x.group(1).endswith('default') and (x.group(2) is not None or '%' in x.group(1)):
                    found.append((sum(map(len, code)), x.group(1)))
        code.append(re.sub(r'[^\n]', '_' if m.group()[0] in '"\'' else ' ', m.group()))
        at = m.end()
    plain = ''.join(code) + text[at:]
    out, depth, name, k = [], 0, '(file)', 0
    for i, ch in enumerate(plain):
        while k < len(found) and found[k][0] <= i:
            out.append((name, found[k][1]))
            k += 1
        if ch == '{':
            if not depth:
                head = HEAD.search(plain[max(plain.rfind('}', 0, i), plain.rfind(';', 0, i)) + 1:i])
                name = head.group(1) if head else '(file)'
            depth += 1
        elif ch == '}':
            depth -= 1
            if not depth:
                name = '(file)'
    return out + [(name, x) for _, x in found[k:]]


def judge(sources, table):
    """Every finding for {path: text} against the table's text."""
    have = collections.Counter((path, f, x) for path, text in sources.items() for f, x in labels(text))
    want, bad = collections.Counter(), []
    for line in table.splitlines():
        if not line or line.startswith('#'):
            continue
        row = line.split('\t')
        if len(row) != 5 or not row[3].isdigit() or not row[4]:
            bad.append('a row is not file, function, label, count, what it is: %r' % line)
            continue
        want[tuple(row[:3])] += int(row[3])
    for key in sorted(have.keys() | want.keys()):
        if have[key] > want[key]:
            bad.append('%s: %s prints the label `%s` %d time(s), %d entered: a DFA written as code goes through src/gen/state_code.c;'
                       ' anything else is a row of %s' % (*key, have[key], want[key], TABLE))
        elif have[key] < want[key]:
            bad.append('%s: %s prints the label `%s` %d time(s), %d entered: the row is stale' % (*key, have[key], want[key]))
    return bad, have


def main():
    sources = {}
    for path in sorted(glob.glob(os.path.join(ROOT, 'src/gen/*.[ch]'))):
        with open(path, encoding='utf-8') as f:
            sources[os.path.relpath(path, ROOT)] = f.read()
    with open(os.path.join(ROOT, TABLE), encoding='utf-8') as f:
        table = f.read()
    plants = [('a second state printer, ' + text, {'src/gen/x.c': 'static void other(W *w)\n{\n    pcrec_sb_printf(b, %s, s);\n}\n' % text}, '', 'other prints the label `q%')
              for text in (r'"q%d:\n"', r'"q%d: if (%s) {\n"', r'"\tq%02d: /* state %d */\n"', r'"} q%d:" "\n"', r'"q%d" ":\n"')] + [
        ('one inside a longer text', {'src/gen/x.c': 'void f(void) { puts("  goto x;\\n  %s_x%d: at++;\\n"); }\n'}, '', 'f prints the label `%s_x%d`'),
        ('a row without its printer', {}, 'src/gen/x.c\tf\ts%d\t1\tgone\n', 'the row is stale'),
    ]
    rc = 0
    for name, src, tab, said in plants:
        if not any(said in x for x in judge(src, tab)[0]):
            print('FAIL: label-printers self-test: %s is not seen' % name)
            rc = 1
    bad, have = judge(sources, table)
    for x in bad:
        print('FAIL: label-printers: ' + x)
    if not bad:
        print('PASS: label-printers: %d labels printed by %d functions of src/gen, each entered; a DFA state by state_code.c alone'
              % (sum(have.values()), len({k[:2] for k in have})))
    return 1 if bad or rc else 0


if __name__ == '__main__':
    sys.exit(main())

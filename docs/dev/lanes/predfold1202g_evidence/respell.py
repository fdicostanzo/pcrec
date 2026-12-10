#!/usr/bin/env python3
"""predfold1202g respell: the names pcrec-first-level moved one level down (record "2026-12-02 OWNER RULING —
pcrec-first-level: adopt (a short first level; `sys` and families one level down)").

Scope: the six predicate files docs/design/predicates/{core,library,parked}{,_details}.md. Never the record, never a
filed review.

The rule: inside an inline code span (a span may cross a line end, closed at a paragraph break; the scanner is
../predfold1202f_evidence/respell.py's `spans`/`mask`), in PROGRAM text (rx literals `/…/` and strings `"…"` masked,
holes `${…}` program text again), a moved name standing as a name of its own (not after a word character, `.`, `$`,
`@`, `-`, `<`, `>`) gets its new home in front:
  sys:  import export options warn eval            (`options.on(` -> `sys.options.on(`, `export(` -> `sys.export(`)
  date: days weekday_of days_in month_numbered
  file: file_text file_literals records
  text: quoted padded padded_to upper_start luhn
and `pcrec.NAME` becomes `pcrec.<home>.NAME`. NOT respelled, each logged with its class:
  QUOTE    a span inside a prose double quote (his words; a cited record title), tracked per paragraph outside spans;
  DETAILS  any span of a details file: its rulings, rejected candidates, readings and history are records of what
           was said, proposed, run or written THEN (the base files carry the current spelling); only the entry
           headings' name lists move, to stay the base piece's name;
  USER     a moved name the piece itself binds (`NAME :=`, `NAME(…) :=` anywhere in the piece): an example's own
           binding or parameter, which hides the provided name (core/operators/bindings); in a library piece its own
           names are exempt (they are the provided name), and their DEFINITION site `NAME(…) :=` is class DEF;
  DEF      the defining occurrence `NAME(…) :=` of a provided body, written inside its own module;
  WARNNAME `pcrec.warn.<state>`, a warning NAME (`pcrec.<subject>.<state>`), not the module path;
  KEEP     a listed span (file, span) with its reason.
Headings (`### NAME [tag]`, `## tag — NAME`) whose name part is a list of names (`a, b.c, …`) are respelled by the
same token rule; a prose heading ("A filter inside the import") is not a name list and is left.

Usage (from the worktree root): python3 -I -B <this> [--apply] [--root DIR] [--log FILE]
"""
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('rs1202f', os.path.join(HERE, '..', 'predfold1202f_evidence', 'respell.py'))
rs = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(rs)

FILES = ["core", "library", "parked", "core_details", "library_details", "parked_details"]
HOME = {}
for fam, names in (('sys', 'import export options warn eval'), ('date', 'days weekday_of days_in month_numbered'),
                   ('file', 'file_text file_literals records'), ('text', 'quoted padded padded_to upper_start luhn')):
    for n in names.split():
        HOME[n] = fam
TOK = re.compile(r'(?<![\w.$@<>\-])(pcrec\.)?(' + '|'.join(sorted(HOME, key=len, reverse=True)) + r')\b(?!-)')
WARNNAME = re.compile(r'pcrec\.warn\.(?!off\b|on\b|error\b)\w')
KEEP = {  # (file, span) -> reason
    ('core', '`weekday_of(=(=year, =month, =day))`'): "his line 1's list head, respelled for the list form only: a definition head quoted from his words",
    ('library', '`import("file1"|"file2", search(string))`'): 'his example, quoted as he wrote it',
    ('library', '`padded(blah, 4)`'): 'his spelling, quoted ("his `padded(blah, 4)`")',
    ('library', '`limited(padded(digits), 5)`'): 'his uses, quoted ("His uses:")',
    ('library', '`padded(limited(digits, 5))`'): 'his uses, quoted ("His uses:")',
    ('library', '`file_literals("w.txt")[~starts_with("#") & length(<=20)]`'): 'its use in the record, quoted',
    ('library', '`d := math.sub(days($b), days($a))`'): "the frozen draft's worked example, quoted and kept as found (the piece says so)",
    ('library', '`wd := weekday_of($rest.year, $rest.month, $rest.day)`'): "the frozen draft's worked example, quoted and kept as found (the piece says so)",
    ('library', '`dim := days_in($year, $month)`'): "the frozen draft's worked example, quoted and kept as found (the piece says so)",
    ('library', '`card := /\\d{4}( ?\\d{4}){3}/ & luhn & starts_with("4")`'): "the frozen draft's worked example, quoted and kept as found (the piece says so)",
    ('parked', '`padded(blah)`'): 'his spelling, quoted ("his `padded(blah)` and `padded(blah, 4)`")',
    ('parked', '`padded(blah, 4)`'): 'his spelling, quoted ("his `padded(blah)` and `padded(blah, 4)`")',
}


def user_defined(span):
    """names the span itself binds (`NAME :=`, `NAME(…) :=`)."""
    return set(re.findall(r'(?<![\w.])([a-z_]\w*)\s*(?:\([^()]*\))?\s*:=', span))


USED = set()


def respell_span(span, user):
    prog = rs.mask(span)
    out, last, n, skipped = [], 0, 0, []
    for m in TOK.finditer(span):
        if not prog[m.start()]:
            continue
        name = m.group(2)
        if re.match(r'\s*(\([^()]*\))?\s*:=', span[m.end():]) and not m.group(1):
            skipped.append(('DEF', name)); continue
        if name in user:
            skipped.append(('USER', name)); continue
        if m.group(1) and WARNNAME.match(span, m.start()):
            skipped.append(('WARNNAME', span[m.start():m.start() + 30])); continue
        new = '%s%s.%s' % (m.group(1) or '', HOME[name], name)
        out.append(span[last:m.start()]); out.append(new); last = m.end(); n += 1
    out.append(span[last:])
    return ''.join(out), n, skipped


def quote_state(text):
    """for each offset: True inside a prose double quote (outside code spans), tracked per paragraph."""
    inq = bytearray(len(text))
    q, incode, fence = False, False, False
    pos = 0
    for ln in text.split('\n'):
        s = ln.lstrip()
        if s.startswith(('```', '~~~')):
            fence = not fence
        if not ln.strip() or s.startswith(('- ', '#', '|')) or re.match(r'^[a-z]+:', ln):
            q = False
            incode = False if not ln.strip() or s.startswith('#') else incode
        if not fence:
            for k, c in enumerate(ln):
                if c == '`':
                    incode = not incode
                elif c == '"' and not incode:
                    q = not q
                inq[pos + k] = q
        pos += len(ln) + 1
    return inq


HEAD = re.compile(r'^(### )(.*?)(   \[[a-z/\-]+\].*)$|^(## [a-z][a-z/\-]+ — )(.*)$', re.M)
NAMELIST = re.compile(r'^[a-z_][\w.]*(, [a-z_][\w.]*)*$')


def pieces(text):
    """(start, end, own names) of each piece (`### `) or details entry (`## tag — `); sections end a piece too."""
    hs = [m for m in re.finditer(r'^#{2,3} .*$', text, re.M)]
    out = []
    for k, m in enumerate(hs):
        e = hs[k + 1].start() if k + 1 < len(hs) else len(text)
        h = HEAD.match(m.group(0))
        nm = (h.group(2) if h.group(1) else h.group(5)) if h else ''
        own = set(x.strip() for x in nm.split(',')) if NAMELIST.match(nm or '-') else set()
        out.append((m.start(), e, own))
    return out


def respell_text(name, text, log):
    edits = []
    inq = quote_state(text)
    lib = name.startswith('library')
    pcs = pieces(text)
    def piece_user(a):
        for s, e, own in pcs:
            if s <= a < e:
                u = user_defined(text[s:e])
                return u - own if lib else u
        return set()
    for a, b in rs.spans(text):
        span = text[a:b]
        ln = text.count('\n', 0, a) + 1
        if not TOK.search(span):
            continue
        new, n, skipped = respell_span(span, piece_user(a))
        for k, v in skipped:
            log.append('%s.md:%d\t%s\t%s\t%s' % (name, ln, k, v, span[:120].replace('\n', ' ')))
        if n == 0:
            continue
        cls = None
        if (name, span) in KEEP:
            cls = 'KEEP (%s)' % KEEP[(name, span)]
            USED.add((name, span))
        elif inq[a]:
            cls = 'QUOTE'
        elif name.endswith('_details'):
            cls = 'DETAILS'

        if cls:
            log.append('%s.md:%d\t%s\t%s' % (name, ln, cls, span[:120].replace('\n', ' ')))
            continue
        edits.append((a, b, new))
        log.append('%s.md:%d\tRESPELL x%d\t%s\t->\t%s' % (name, ln, n, span[:120].replace('\n', ' '), new[:140].replace('\n', ' ')))
    # headings: the name part
    for m in HEAD.finditer(text):
        nm = m.group(2) if m.group(1) else m.group(5)
        s = m.start(2) if m.group(1) else m.start(5)
        if not NAMELIST.match(nm):
            continue
        new, n, _ = respell_span(nm, set())
        if n and not any(s >= a and s < b for a, b, _ in edits):
            edits.append((s, s + len(nm), new))
            log.append('%s.md:%d\tHEADING x%d\t%s\t->\t%s' % (name, text.count('\n', 0, s) + 1, n, nm, new))
    for a, b, new in sorted(edits, reverse=True):
        text = text[:a] + new + text[b:]
    return text, len(edits)


def main():
    apply = '--apply' in sys.argv
    root = sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv else '.'
    logf = sys.argv[sys.argv.index('--log') + 1] if '--log' in sys.argv else None
    allog = []
    seen = set()
    for name in FILES:
        path = os.path.join(root, 'docs/design/predicates', name + '.md')
        text = open(path, encoding='utf-8').read()
        log = []
        new, n = respell_text(name, text, log)
        allog += log
        allog.append('== %s.md: %d spans respelled' % (name, n))
        if apply and new != text:
            open(path, 'w', encoding='utf-8').write(new)
    for k in KEEP:
        if k not in USED:
            allog.append('KEEP NOT FOUND\t%s.md\t%s' % k)
    if logf:
        open(logf, 'w', encoding='utf-8').write('\n'.join(allog) + '\n')
    else:
        print('\n'.join(allog))
    return 0


if __name__ == '__main__':
    sys.exit(main())

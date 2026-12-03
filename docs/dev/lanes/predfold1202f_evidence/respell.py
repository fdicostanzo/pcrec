#!/usr/bin/env python3
"""predfold1202f respell: the sequence mark `...` -> `..` (record "2026-12-02 OWNER RULING — sequence-mark: `..`
the sequence, `::` no-go-back, no spacing rule").

Scope: the six predicate files docs/design/predicates/{core,library,parked}{,_details}.md. Never the record, never a
filed review.

The rule: inside an inline code span (fenced blocks skipped; a span may cross a line end, closed at a paragraph
break), with rx literals `/…/` (holes `${…}` inside them re-entered as program text) and strings `"…"` masked, a
`...` (exactly three dots) whose nearest non-blank neighbours are an operand end on the left and an operand start on
the right is the SEQUENCE OPERATOR and becomes `..`. Every other `...` is not the operator (an elision `f(...)`,
`x := ...`, a list tail `aa|bb|...`, the mark named alone, rx text `\\Q...\\E`) and is left as written; the census
(census.py, its own regexes) lists every remaining one with its class.

OVERRIDES (below) name the spans the rule must not touch (his words; a verbatim history quote) and the elisions that
become `…` (the format's elision rule), each with its reason. Pieces rewritten BY HAND in the same commit (the
sequence piece's mark bullet, the placeholder/summary/errors/precedence rows naming `..` as an error) are not this
script's: it runs FIRST, then the hand edits.

Usage (from the worktree root): python3 -I -B <this> [--apply] [--root DIR]
Prints one line per change and a per-file count; --apply writes.
"""
import os
import re
import sys

FILES = ["core", "library", "parked", "core_details", "library_details", "parked_details"]

OPERAND_END = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_)]}\"/?+*")
OPERAND_START = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_([\"/!^~$@<{")

# (file, line text fragment that identifies the span uniquely on its line, action, reason)
# action KEEP: the span is not respelled although the rule reads an operator in it.
# action ELIDE: every `...` in the span becomes `…` (an elision in code, doc_format "ELISION IN CODE").
OVERRIDES = [
    ("core_details", "`[a = digit? ] ... (math.add(a,5)?: <4)`", "KEEP",
     "his program, quoted as he wrote it (his words, before the sequence-mark ruling)"),
    ("core", "`[l = ...]`", "KEEP",
     "the question as asked, quoted verbatim (label-needs-mark); an elision inside a quote"),
    ("library", "`[ hits = occurences(...) ] & (hits.hit: <5)`", "KEEP",
     "his example, quoted as he wrote it (his words); an elision inside a quote"),
    ("library", "`sha256 = ...`", "ELIDE", "an elision in a rule sentence: `…`, the format's elision rule"),
    ("parked", "`example(g & /\\d+/) := ...`", "ELIDE", "an elision in a parked sketch: `…`"),
    ("parked", "`isodate := ...`", "ELIDE", "an elision in a parked sketch: `…`"),
    ("parked", "`B(@x) := ...`", "ELIDE", "an elision in a parked sketch: `…`"),
]


def mask(span):
    """Return a list of booleans, True where the character is PROGRAM text (not rx text, not string text)."""
    prog = [True] * len(span)
    stack = ["P"]  # P program, R rx, S string; a hole `${` inside R pushes P, its `}` pops
    depth = [0]
    i = 0
    while i < len(span):
        c = span[i]
        mode = stack[-1]
        if mode == "P":
            if c == "/":
                stack.append("R"); depth.append(0); prog[i] = False
            elif c == '"':
                stack.append("S"); depth.append(0); prog[i] = False
            elif c == "{":
                depth[-1] += 1
            elif c == "}":
                if depth[-1] == 0 and len(stack) > 1:
                    stack.pop(); depth.pop(); prog[i] = False
                else:
                    depth[-1] -= 1
            i += 1
            continue
        prog[i] = False
        if mode == "R":
            if c == "\\" and i + 1 < len(span):
                prog[i + 1] = False; i += 2; continue
            if c == "$" and i + 1 < len(span) and span[i + 1] == "{":
                prog[i + 1] = False; stack.append("P"); depth.append(0); i += 2; continue
            if c == "/":
                stack.pop(); depth.pop()
        elif mode == "S":
            if c == "\\" and i + 1 < len(span):
                prog[i + 1] = False; i += 2; continue
            if c == '"':
                stack.pop(); depth.pop()
        i += 1
    return prog


def operator_sites(span):
    """Offsets of `...` in span (exactly three dots, program text) read as the sequence operator."""
    prog = mask(span)
    out = []
    for m in re.finditer(r"(?<!\.)\.\.\.(?!\.)", span):
        a, b = m.start(), m.end()
        if not all(prog[a:b]):
            continue
        j = a - 1
        while j >= 0 and span[j] in " \n":
            j -= 1
        k = b
        while k < len(span) and span[k] in " \n":
            k += 1
        if j < 0 or k >= len(span):
            continue
        if span[j] in OPERAND_END and span[k] in OPERAND_START:
            out.append(a)
    return out


def spans(text):
    """Yield (start, end) of inline code spans outside fences; a span closes at a paragraph break."""
    i = 0
    lines = text.split("\n")
    pos = 0
    infence = False
    open_at = None
    for ln in lines:
        s = ln.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            infence = not infence
            open_at = None
            pos += len(ln) + 1
            continue
        if infence:
            pos += len(ln) + 1
            continue
        if open_at is not None and (ln.strip() == "" or s.startswith("- ") or s.startswith("#")):
            open_at = None  # a stray backtick: drop the open span at a paragraph break
        for m in re.finditer("`", ln):
            p = pos + m.start()
            if open_at is None:
                open_at = p
            else:
                yield open_at, p + 1
                open_at = None
        pos += len(ln) + 1


def respell_text(name, text, log):
    edits = []  # (start, end, replacement)
    used = set()
    for a, b in spans(text):
        span = text[a:b]
        lineno = text.count("\n", 0, a) + 1
        ov = None
        for k, (f, frag, act, why) in enumerate(OVERRIDES):
            if f == name and span == frag:
                ov = (k, act, why)
        if ov is not None:
            used.add(ov[0])
            if ov[1] == "KEEP":
                log.append(f"{name}.md:{lineno}: KEEP {span}  ({ov[2]})")
                continue
            if ov[1] == "ELIDE":
                new = span.replace("...", "…")
                edits.append((a, b, new))
                log.append(f"{name}.md:{lineno}: ELIDE {span} -> {new}  ({ov[2]})")
                continue
        sites = operator_sites(span)
        if not sites:
            continue
        new = span
        for off in reversed(sites):
            new = new[:off] + ".." + new[off + 3:]
        edits.append((a, b, new))
        log.append(f"{name}.md:{lineno}: SEQ x{len(sites)} {span[:100]}")
    for k, (f, frag, act, why) in enumerate(OVERRIDES):
        if f == name and k not in used:
            log.append(f"{name}.md: OVERRIDE NOT FOUND {frag}")
    for a, b, new in sorted(edits, reverse=True):
        text = text[:a] + new + text[b:]
    return text, sum(1 for e in log if e.startswith(f"{name}.md:") and " SEQ " in e)


def main():
    apply = "--apply" in sys.argv
    root = "."
    if "--root" in sys.argv:
        root = sys.argv[sys.argv.index("--root") + 1]
    bad = 0
    for name in FILES:
        path = os.path.join(root, "docs/design/predicates", name + ".md")
        text = open(path, encoding="utf-8").read()
        log = []
        new, n = respell_text(name, text, log)
        for line in log:
            print(line)
            if "NOT FOUND" in line:
                bad += 1
        print(f"== {name}.md: {n} spans respelled")
        if apply and new != text:
            open(path, "w", encoding="utf-8").write(new)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

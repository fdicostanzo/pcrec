#!/usr/bin/env python3
"""[CHECKERS] u2efix (r164 R-1/R-14): the START-STATE READER census as a check.

Two structural facts, found by parsing src/ (comments and strings stripped,
each hit attributed to its enclosing top-level function by brace depth):

 (1) Every function that reads a machine's start states DIRECTLY -- a member
     access `->s0`/`.s0`, `s1u`, `s1g`, `seedcol` or `nprime` -- is a row of
     tests/core/start_readers.tsv (file, function, role, disposition): the
     census by role, kept. A reader not in the table is RED (a new start
     reader must say why the start-index column and the decline table do not
     concern it, or read through `pcrec_dfa_seed_of`/`pcrec_dfa_seed_rows`/
     `pcrec_dfa_interior_dead`); a row whose function no longer reads is RED
     too (a stale row certifies nothing: coding.md §5 item 4).
 (2) Every `PcrecDeclineSite` enumerator (src/core/internal.h, all but the
     count) is named by EXACTLY ONE `pcrec_dfa_site_declines(` call outside
     src/ir/dfa.c: a deleted reader call (r164 R-14) or a second hand site is
     RED.

What it cannot see: a start read through a local alias of the array (an
`int *fam = d->s1u` is seen at the alias, not at its later uses), and a
macro that expands to a member access. Both would be a new direct read in
the function that takes the alias, which (1) sees.
Prints one PASS/FAIL line per fact and exits 1 on any FAIL.
"""
import os, re, subprocess, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
TABLE = os.path.join(ROOT, "tests/core/start_readers.tsv")
FIELD = re.compile(r"(?:->|\.)\s*(s0|s1u|s1g|seedcol|nprime)\b")
CALL = re.compile(r"pcrec_dfa_site_declines\s*\(([^;]*?)\)\s*[;)&|?]")
POP_MIN = 19   # half the measured 39 reader functions (2026-12-04)


def strip(text):
    """Comments, strings and char literals blanked; newlines kept."""
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append(re.sub(r"[^\n]", " ", text[i:j])); i = j
        elif text.startswith("//", i):
            j = text.find("\n", i); j = n if j < 0 else j
            out.append(" " * (j - i)); i = j
        elif c in "\"'":
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == "\\" else 1
            out.append(c + re.sub(r"[^\n]", " ", text[i + 1:j]) + c); i = j + 1
        else:
            out.append(c); i += 1
    return "".join(out)


def functions(code):
    """(name, start, end) of each top-level brace block; `<data>` when the
    text before the brace holds no parameter list (a table, a struct)."""
    depth, acc_start, res, cur = 0, 0, [], None
    for i, c in enumerate(code):
        if c == "{":
            if depth == 0:
                head = code[acc_start:i]
                head = re.sub(r"^\s*#.*$", "", head, flags=re.M)
                m = re.search(r"([A-Za-z_]\w*)\s*\([^()]*(?:\([^()]*\)[^()]*)*\)\s*$", head)
                cur = (m.group(1) if m and "=" not in head else "<data>", i)
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0 and cur:
                res.append((cur[0], cur[1], i)); cur = None; acc_start = i + 1
        elif c == ";" and depth == 0:
            acc_start = i + 1
    return res


def src_files():
    out = subprocess.run(["git", "-C", ROOT, "ls-files", "src"], capture_output=True,
                         text=True, check=True).stdout.split()
    return [f for f in out if f.endswith((".c", ".h"))]


fails = 0
found = {}
calls = {}
for f in src_files():
    code = strip(open(os.path.join(ROOT, f), encoding="utf-8").read())
    for name, a, b in functions(code):
        body = code[a:b]
        if FIELD.search(body):
            found[(f, name)] = len(FIELD.findall(body))
    if f != "src/ir/dfa.c":
        for m in CALL.finditer(code):
            for e in re.findall(r"PCREC_DSITE_\w+", m.group(1)):
                calls[e] = calls.get(e, 0) + 1

rows = {}
for ln in open(TABLE, encoding="utf-8"):
    if not ln.strip() or ln.startswith("#"):
        continue
    parts = ln.rstrip("\n").split("\t")
    if len(parts) != 4 or not all(p.strip() for p in parts):
        print(f"FAIL: start readers: malformed table row: {ln.rstrip()}"); fails += 1
        continue
    rows[(parts[0], parts[1])] = parts[2]

new = sorted(set(found) - set(rows))
stale = sorted(set(rows) - set(found))
for f, n in new:
    print(f"FAIL: start readers: {f} `{n}` reads a start state directly and is not in "
          f"the census (tests/core/start_readers.tsv): read through the start-index "
          f"accessors, or add its row with its role and disposition")
for f, n in stale:
    print(f"FAIL: start readers: census row {f} `{n}` no longer reads a start state "
          f"(stale: delete or re-aim the row)")
fails += len(new) + len(stale)
if not new and not stale:
    if len(found) >= POP_MIN:
        roles = {}
        for k in found:
            roles[rows[k]] = roles.get(rows[k], 0) + 1
        print(f"PASS: start readers: {len(found)} functions read a start state directly, "
              f"each a census row (" + ", ".join(f"{r} {c}" for r, c in sorted(roles.items()))
              + f"; floor {POP_MIN})")
    else:
        print(f"FAIL: start readers: only {len(found)} reader functions found (floor "
              f"{POP_MIN}): the scan stopped seeing them"); fails += 1

hdr = strip(open(os.path.join(ROOT, "src/core/internal.h"), encoding="utf-8").read())
m = re.search(r"typedef\s+enum\s*\{([^}]*)\}\s*PcrecDeclineSite\s*;", hdr)
sites = [e for e in re.findall(r"PCREC_DSITE_\w+", m.group(1) if m else "")
         if e != "PCREC_DSITE_N"]
bad = [f"{e} x{calls.get(e, 0)}" for e in sites if calls.get(e, 0) != 1]
extra = sorted(set(calls) - set(sites) - {"PCREC_DSITE_N"})
if len(sites) >= 8 and not bad and not extra:
    print(f"PASS: decline sites: each of {len(sites)} `PcrecDeclineSite` rows is asked by "
          f"exactly one `pcrec_dfa_site_declines` call outside src/ir/dfa.c")
else:
    print(f"FAIL: decline sites: {len(sites)} declared (floor 8); not asked exactly once: "
          f"{', '.join(bad) or '-'}; unknown names: {', '.join(extra) or '-'}"); fails += 1
sys.exit(1 if fails else 0)

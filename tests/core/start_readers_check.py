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
     [r165 R-5] AND BY MEMBER: each row's READS column is the exact set of
     start members the function reads, compared both ways (a census of
     functions alone was green on a revert of the r164 R-1 defect itself, an
     EMPTY row reading `s1u` instead of every start), plus the `+NAME`
     accessor calls the row's disposition rests on, each required in the
     body as many times as it is listed (a deleted `pcrec_dfa_interior_dead`
     call, either half of the pair proof's, is RED).
 (2) Every `PcrecDeclineSite` enumerator (src/core/internal.h, all but the
     count) is named by EXACTLY ONE `pcrec_dfa_site_declines(` call outside
     src/ir/dfa.c: a deleted reader call (r164 R-14) or a second hand site is
     RED.
     [r170 CHECKSNEW-3] AND each `.decline` column initializer carries the
     ROLE (the machine `cand_select` asks) stated by hand in EXPECT_ROLE
     below, from checkers.md R7's text ("keeps each site's machine EXACTLY
     as today"): a role slipped to `CDR_NONE` (no decline asked at all) or to
     another machine was green in every other check for `pinned` and
     `landing` (no lever row reaches them) and, until U3 3d-B, `reseed` (since
     3d-B three lever rows reach it on `s0-fresh` primed machines, and the
     DFA hat's rows ask `hat-reseed`). The table is the control and is
     written by hand, never read from emit_dfa.c.

(2c) [CHECKERS] U3 step 1 SEED-FACT-ACCESSORS (r189 F4): the seed facts
     have ONE home each, src/ir/dfa.c (SEED_FACTS below, by hand): each is
     defined there exactly once and nowhere else, and no function outside
     src/ir/dfa.c re-spells the two family comparisons the accessors own
     (`s1u[u] != s1u[UPC_PLAIN]`, needs_seed's; `s1g[u] != s1u[u]`,
     needs_gseed's): a hand copy (known.c's loop before this step) is RED.
     The census rows that rest on an accessor list it as `+NAME` (1).

(3) [r165 R-7] THE READ RATIO's COUNTER IS COMPLETE: product_check's READ
     ratio row counts `Ctx.chk_reads`, which `slot_live` (src/ir/dfa.c)
     bumps per slot examination, so the pin covers exactly the reads that go
     through `slot_live`. The generation stamp `cqstamp` is therefore READ
     in `slot_live` alone (written by `gchk_expand`, allocated by
     `prod_open`): a function that reads it inline (the measured read
     bypassing its counter, the critic's x4.00-green / x1.95-instructions
     variant) is RED. An independent count (instructions) is NOTED, not built.

A function-like or object-like MACRO whose body reads a start member
(anywhere under src/, any file) is attributed to every function that names
it (r165 R-5: a file-scope `#define` read no function before).

What it cannot see: a start read through a local alias of the array (an
`int *fam = d->s1u` is seen at the alias, not at its later uses) and an
`offsetof` / pointer-arithmetic read (deliberate evasion); a call token in
dead code still counts as the call.
Prints one PASS/FAIL line per fact and exits 1 on any FAIL.
"""
import os, re, subprocess, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
TABLE = os.path.join(ROOT, "tests/core/start_readers.tsv")
# U2e-2 (a) (lane u2e2b2, checkers.md r167 D6): `prime` (the Nfa's priming table) joins the
# column members, so the table has checked readers as the column does: the
# builders (BUILD/FACT rows) and ONE emitter reader, the role accessor dfa_prime_of.
FIELD = re.compile(r"(?:->|\.)\s*(s0|s1u|s1g|seedcol|nprime|prime)\b")
CALL = re.compile(r"pcrec_dfa_site_declines\s*\(([^;]*?)\)\s*[;)&|?]")
# U2e-2 R7: a site named in a `cand_rows[]` `.decline` column initializer
# (or the one macro that spells it for many rows)
DECL_INIT = re.compile(r"\.decline\s*=\s*\{\s*(PCREC_DSITE_\w+)\s*(?:,\s*(\w+))?")
# r170 CHECKSNEW-3: each column site's ROLE, by hand from checkers.md R7
# ("keeps each site's machine EXACTLY as today"); never derived from the code
EXPECT_ROLE = {
    "PCREC_DSITE_RESEED": "CDR_SEL",        # the row's own selected machine
    "PCREC_DSITE_REV_END": "CDR_JOB_RDFA",  # the job's reverse machine
    "PCREC_DSITE_PINNED": "CDR_SEL",
    "PCREC_DSITE_LANDING": "CDR_JOB_DFA",   # the job's forward machine
    "PCREC_DSITE_HAT_RESEED": "CDR_SEL",    # U3 3d-B: the DFA hat rows' own machine
}
# U3 step 1 (r189 F4): the seed facts' accessors, by hand from checkers.md
SEED_FACTS = ("pcrec_dfa_needs_seed", "pcrec_dfa_needs_gseed", "pcrec_dfa_gseed_varies", "pcrec_dfa_boundary_start", "pcrec_dfa_start_beyond_seed",
              "pcrec_dfa_start_from_context", "pcrec_dfa_interior_seeded")
# the two family comparisons the accessors own, either operand order
HAND_COPY = re.compile(r"s1u\s*\[\s*\w+\s*\]\s*!=\s*[\w>.-]*s1u\s*\[\s*UPC_PLAIN\s*\]"
                       r"|s1u\s*\[\s*UPC_PLAIN\s*\]\s*!=\s*[\w>.-]*s1u\s*\[\s*\w+\s*\]"
                       r"|s1g\s*\[\s*(\w+)\s*\]\s*!=\s*[\w>.-]*s1u\s*\[\s*\1\s*\]"
                       r"|s1u\s*\[\s*(\w+)\s*\]\s*!=\s*[\w>.-]*s1g\s*\[\s*\2\s*\]"
                       # r195 EQUIV-2: boundary_start's pair (s0 vs the interior start, either
                       # polarity and order) and gseed_varies' (s1g[u] vs s1g[PLAIN])
                       r"|(?:->|\.)\s*s0\s*[!=]=\s*[\w>.-]*s1u\s*\[\s*UPC_PLAIN\s*\]"
                       r"|s1u\s*\[\s*UPC_PLAIN\s*\]\s*[!=]=\s*[\w>.-]*(?:->|\.)\s*s0\b"
                       r"|s1g\s*\[\s*\w+\s*\]\s*[!=]=\s*[\w>.-]*s1g\s*\[\s*UPC_PLAIN\s*\]"
                       r"|s1g\s*\[\s*UPC_PLAIN\s*\]\s*[!=]=\s*[\w>.-]*s1g\s*\[\s*\w+\s*\]")
SITES_MIN = 9   # 8 at U2e, + `landmark` (U2e-2 R5)
# the `.decline.site` column is read by exactly ONE call, its one reader
# `cand_row_declined` (U2e-2 R7); its askers (`cand_select`, the walk, and K186's
# `window_reseed_admitted`) ask through it, never by hand (lane u3bbcol)
COLREADS = 1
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
    """Every .c/.h under src/, from the ONE lister (tests/lib/list_files.py:
    git when ROOT is a work tree's top, else a walk -- a sabotage plant tree
    is a `git archive` extract with no .git; gitfree lane, r181 POP-6).
    Floor 60 = about half the 121 measured sources (2026-12-06)."""
    sys.path.insert(0, os.path.join(ROOT, "tests", "lib"))
    import list_files
    return list_files.list_files(ROOT, 60, r"^src/.*\.[ch]$", pop="src_ch")


DEFINE = re.compile(r"^[ \t]*#[ \t]*define[ \t]+([A-Za-z_]\w*)((?:[^\n]|\\\n)*)", re.M)

fails = 0
found = {}      # (file, function) -> the start members it reads
bodies = {}     # (file, function) -> its stripped body
calls = {}
colreads = []   # U2e-2 R7: the files of `.decline.site` column-read calls
drole = {}      # r170 CHECKSNEW-3: column site -> the roles its initializers carry
codes = {f: strip(open(os.path.join(ROOT, f), encoding="utf-8").read()) for f in src_files()}
macros = {}     # macro name -> the start members its body reads
for f, code in codes.items():
    for m in DEFINE.finditer(code):
        fs = set(FIELD.findall(m.group(2)))
        if fs:
            macros[m.group(1)] = macros.get(m.group(1), set()) | fs
for f, code in codes.items():
    for name, a, b in functions(code):
        body = code[a:b]
        fs = set(FIELD.findall(body))
        for mac, mf in macros.items():
            if re.search(r"\b%s\b" % re.escape(mac), body):
                fs |= mf
        if fs:
            found[(f, name)] = fs
            bodies[(f, name)] = body
    if f != "src/ir/dfa.c":
        for m in CALL.finditer(code):
            for e in re.findall(r"PCREC_DSITE_\w+", m.group(1)):
                calls[e] = calls.get(e, 0) + 1
            if re.search(r"\bdecline\s*\.\s*site\b", m.group(1)):
                colreads.append(f)
        for m in DECL_INIT.finditer(code):
            calls[m.group(1)] = calls.get(m.group(1), 0) + 1
            drole.setdefault(m.group(1), []).append(m.group(2) or "-")

rows = {}
for ln in open(TABLE, encoding="utf-8"):
    if not ln.strip() or ln.startswith("#"):
        continue
    parts = ln.rstrip("\n").split("\t")
    if len(parts) != 5 or not all(p.strip() for p in parts):
        print(f"FAIL: start readers: malformed table row: {ln.rstrip()}"); fails += 1
        continue
    toks = parts[3].split()
    rows[(parts[0], parts[1])] = (parts[2], set(toks[0].split(",")) if toks and not toks[0].startswith("+") else set(),
                                  [t[1:] for t in toks if t.startswith("+")])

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
# [r165 R-5] the members and the rested-on calls of every row
nmem = ncall = 0
fails0 = fails
for k in sorted(set(found) & set(rows)):
    role, want, need = rows[k]
    if found[k] != want:
        print(f"FAIL: start readers: {k[0]} `{k[1]}` ({role}) reads "
              f"{','.join(sorted(found[k]))}; its row allows {','.join(sorted(want)) or '-'} "
              f"(a member read the census did not argue, or a listed one gone)"); fails += 1
    for c in sorted(set(need)):
        have = len(re.findall(r"\b%s\s*\(" % re.escape(c), bodies[k]))
        if have < need.count(c):
            print(f"FAIL: start readers: {k[0]} `{k[1]}` ({role}) calls `{c}` {have} time(s), "
                  f"its row {need.count(c)}: a call its disposition rests on is gone"); fails += 1
    nmem += len(want); ncall += len(need)
if not new and not stale and fails == fails0:
    if len(found) >= POP_MIN:
        roles = {}
        for k in found:
            roles[rows[k][0]] = roles.get(rows[k][0], 0) + 1
        print(f"PASS: start readers: {len(found)} functions read a start state directly, "
              f"each a census row (" + ", ".join(f"{r} {c}" for r, c in sorted(roles.items()))
              + f"; floor {POP_MIN}); {nmem} member reads and {ncall} rested-on calls "
              f"checked per row")
    else:
        print(f"FAIL: start readers: only {len(found)} reader functions found (floor "
              f"{POP_MIN}): the scan stopped seeing them"); fails += 1

hdr = strip(open(os.path.join(ROOT, "src/core/internal.h"), encoding="utf-8").read())
m = re.search(r"typedef\s+enum\s*\{([^}]*)\}\s*PcrecDeclineSite\s*;", hdr)
sites = [e for e in re.findall(r"PCREC_DSITE_\w+", m.group(1) if m else "")
         if e != "PCREC_DSITE_N"]
bad = [f"{e} x{calls.get(e, 0)}" for e in sites if calls.get(e, 0) != 1]
extra = sorted(set(calls) - set(sites) - {"PCREC_DSITE_N"})
if len(sites) >= SITES_MIN and not bad and not extra and len(colreads) == COLREADS:
    print(f"PASS: decline sites: each of {len(sites)} `PcrecDeclineSite` rows is named "
          f"exactly once, by a literal `pcrec_dfa_site_declines` call outside src/ir/dfa.c "
          f"or a `cand_rows[]` `.decline` initializer, and the column is read by exactly "
          f"{COLREADS} calls ({', '.join(colreads)}; U2e-2 R7, K186)")
else:
    print(f"FAIL: decline sites: {len(sites)} declared (floor {SITES_MIN}); not named exactly "
          f"once: {', '.join(bad) or '-'}; unknown names: {', '.join(extra) or '-'}; "
          f"column reads {len(colreads)} (want {COLREADS}: {', '.join(colreads) or '-'})"); fails += 1
# (2b) r170 CHECKSNEW-3: each column initializer's role, both ways
role_bad = [f"{e} {','.join(drole.get(e, [])) or 'no initializer'} (want {r})"
            for e, r in sorted(EXPECT_ROLE.items()) if drole.get(e) != [r]]
role_bad += [f"{e} {','.join(rs)} (no expected role)" for e, rs in sorted(drole.items())
             if e not in EXPECT_ROLE]
if not role_bad:
    print(f"PASS: decline roles: each of the {len(EXPECT_ROLE)} `.decline` column sites "
          f"carries its hand-stated role (" + ", ".join(f"{e[12:].lower()} {r[4:].lower()}"
          for e, r in sorted(EXPECT_ROLE.items())) + "; checkers.md R7; r170 CHECKSNEW-3)")
else:
    print(f"FAIL: decline roles: {'; '.join(role_bad)} -- a column site asks the wrong "
          f"machine for its decline (CDR_NONE: none at all); checkers.md R7"); fails += 1
# (2c) U3 step 1: the seed facts' one home, and no hand copy outside it
defs, copies = {}, []
for f, code in codes.items():
    for name, a, b in functions(code):
        if name in SEED_FACTS:
            defs.setdefault(name, []).append(f)
        if f != "src/ir/dfa.c" and HAND_COPY.search(code[a:b]):
            copies.append(f"{f} `{name}`")
seed_bad = [f"{n} defined in {','.join(defs.get(n, [])) or 'nothing'}" for n in SEED_FACTS
            if defs.get(n) != ["src/ir/dfa.c"]]
if not seed_bad and not copies:
    print(f"PASS: seed facts: each of the {len(SEED_FACTS)} seed-fact accessors is defined once, "
          f"in src/ir/dfa.c, and no function outside it re-spells the s1u/s1g family "
          f"comparisons (r189 F4)")
else:
    print(f"FAIL: seed facts: {'; '.join(seed_bad) or 'homes ok'}; hand copies of a seed fact "
          f"outside src/ir/dfa.c: {', '.join(copies) or '-'} -- read it through its "
          f"pcrec_dfa_* accessor (U3 step 1, r189 F4)"); fails += 1
# (3) the stamp's readers (r165 R-7)
STAMP_ROLES = {"slot_live": "read", "gchk_expand": "write", "prod_open": "alloc"}
dfa = codes.get("src/ir/dfa.c", "")
stamp_bad, stamp_n = [], 0
for name, a, b in functions(dfa):
    body = dfa[a:b]
    if name == "<data>" or not re.search(r"\bcqstamp\b", body):
        continue   # the `Prod` declaration names the field
    stamp_n += 1
    reads = len(re.findall(r"\bcqstamp\s*\[(?:[^\[\]]|\[[^\[\]]*\])*\](?!\s*=[^=])", body))
    role = STAMP_ROLES.get(name)
    if role is None or (reads and role != "read") or (role == "read" and not reads):
        stamp_bad.append(f"{name} ({reads} read(s))")
if stamp_n == len(STAMP_ROLES) and not stamp_bad:
    print(f"PASS: slot reads: the product's slot stamp `cqstamp` is read in `slot_live` alone "
          f"(the READ ratio row's counter sees every slot examination; {stamp_n} functions "
          f"name it)")
else:
    print(f"FAIL: slot reads: `cqstamp` named by {stamp_n} function(s) (expected "
          f"{len(STAMP_ROLES)}: {', '.join(STAMP_ROLES)}); outside its role: "
          f"{', '.join(stamp_bad) or '-'} -- a slot read that bypasses `slot_live` is "
          f"unseen by the READ ratio row's counter"); fails += 1
sys.exit(1 if fails else 0)

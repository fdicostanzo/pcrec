#!/usr/bin/env python3
"""tests/codegen/cand_rows_check.py -- the START TABLE's structural checks
(`src/gen/emit_dfa.c`'s `cand_rows[]`, docs/design/start_table.md; until
[START-TABLE] C3 the candidate table `dfa_pfs[]`, D148).

[cand-no-name-strcmp] (K84, startset.md §8 stage 0, review r4 checks-F10;
re-aimed at C3, start_table.md §3.5)
    No string comparison anywhere under src/ cli/ lib/ reads the NAME of a
    row of the slots `cand_rows[]` decides since C3 (NEXT, the old
    `dfa_pfs[]`, and RECOVER, the old `dfa_search_starts[]`) and since C4
    (PRESENCE, the old `req_admits[]`, and FIRST, the old `req_uses[]`;
    their readers test `u.admit.verdict`/`u.use.use`). Two readers
    used to classify the selected prefilter row by
    `strcmp(pf->c.name, "memchr")`; a new row with another name then escaped
    G1's dominance and the re-seed price silently. The row's PROPERTY
    (`CandRow.u.pf.scan`, `u.recover.pinned`) is what a reader tests now. A
    comparison call (strcmp, strncmp, strcasecmp, strncasecmp, memcmp) fails
    the check when either
      (a) one of its arguments is a string literal equal to one of those
          rows' identities or spellings (`c.name`, `tok`), read off the table
          itself -- except `"none"`, the total-fallback name EVERY axis's
          list ends with and an ordinary word in a dozen unrelated
          comparisons (an encoding list, a stamp fold), so it cannot be
          keyed on by text -- or
      (b) one of its arguments reads `c.name` or `tok` through a receiver
          whose name ends in `pf` (`pf->c.name`, `f->pf->tok`; this half
          covers `"none"`) or through one of the selection functions
          (`dfa_pf_of(...)`, `vm_start_row`, `attempt_next_of`,
          `dfa_search_start_of`, `cand_select`, and since C5
          `cand_window_of`, `pcrec_cand_select_vm`, `vm_width_row`,
          `vm_bound_row`, and since C5b the selection read `cand_read`/
          `CAND_READ`), or is `pcrec_cand_tok(...)`/
          `pcrec_cand_listed(...)` (the VM emitter's name accessors).
    SINCE C5 the other four slots (WINDOW, WIDTH, RETRY, BOUND) join: their
    readers ask the table, and their rows' names and spellings are read off
    it too. Several of them -- `all`, `exact`, `window`, `fixed`,
    `anchored` -- are ordinary words that unrelated comparisons use
    (`strcmp(spec, "all")`), so for THEIR names the literal half (a) fires
    only where the same call also reads a row-name EXPRESSION (`->c.name`,
    `->tok`, `pcrec_cand_tok(`, `pcrec_cand_listed(`, `cand_listed_name(`,
    or any `*_name(` projection call): §3.5's row-name-expression rule. The
    receiver half (b) also covers the C5 selection functions
    (`cand_window_of`, `pcrec_cand_select_vm`, `vm_width_row`,
    `vm_bound_row`) and the two VM accessors that return a name.
    WHAT IT CANNOT SEE: a row name copied into a differently named local and
    compared to another such local (no literal, no `pf` receiver), and a
    name-keyed lookup that is not a comparison call (a hash, a switch on a
    character). It is a name-keyed filter on the RECEIVER half and says so
    (coding_guide §5 item 4); the literal half is keyed on the table's own
    contents, so a new row's name joins it with no edit here.

[cand-route-init] (stage 1, review r4 checks-F6)
    Every `CandSel NAME = { ... };` initializer under src/ names `.route`
    (`CandSel` is the type since C2 and the only spelling since C4, D148
    Q2's sweep; the pattern still accepts the retired `DfaSel`).
    The selection value gained a route whose zero value is the legacy DFA
    route; an initializer that omits it compiles silently (a designated
    initializer zero-fills), so the omission is caught here instead. The
    population is counted and must be non-empty (K35). WHAT IT CANNOT SEE: a
    `CandSel` built by assignment after declaration, or copied from another.

[cand-route-walk] (stage 1, checks-F6; re-aimed at C3)
    `cand_select`'s body tests the row's route mask (`CAND_ON(s->route)`)
    BEFORE it calls `cand_applies(` (the predicate call since
    [CAND-PATH-READS]; its two spellings -- the trace build's function and
    the default build's macro -- must each reach `.applies(`, and the check
    reads both definitions): the route mask is data the walk tests, so a
    VM-route selection never reaches a predicate that reads a machine. (Until
    C3 the walk was `dfa_select` and the test `cand_routed(`.)

[cand-no-row-pointer] ([OPT-REVEND] L0, docs/design/locate_finish.md §5 L0,
F-2's revert as a grep row)
    No comparison under src/ cli/ lib/ has `&cand_rows[...]` as an operand,
    and the identifier `dfa_matches` does not appear: axis G's old table was
    read by comparing the selected row's POINTER with `&dfa_matches[0]`
    (F-2), so a reorder or an inserted row silently flipped the reading.
    Since the fold `dfa_match_is_unwrapped` reads `u.finish.act`. WHAT IT
    CANNOT SEE: a pointer compare through a local holding `&cand_rows[k]`,
    or an index compare (`r - cand_rows == k`); `dfa_edge_taken`'s
    `&dfa_edges[0]` (axis H, not a start-table row) is out of its scope.

[cand-ma-dfa-only] ([LANDWALK] stage 1, lane p1mech, 2026-10-30)
    No FINISH row declares the anchored machine `CAND_MA` in its `.needs`
    for a non-DFA route it serves (`.routes`). `build_anchored_dfa` builds A
    iff a FINISH row on the finisher's route declares it
    (`pcrec_cand_finish_needs`), so while this holds A exists only for a DFA
    finisher and `lmwalk_conj[]` row 2 (`anchored-A`) implies row 1
    (`finisher-dfa`): row 1 declines no pattern row 2 would not, and its
    sabotage S1822 is retired UNREACHED. The check is that retirement's
    re-arm tripwire. POSITIVE CONTROL: the DFA entry of `verify-at` must read
    as declaring `CAND_MA`, so a parser that stopped seeing the machine field
    fails rather than reading an empty absence. WHAT IT CANNOT SEE: a needs
    entry built by a macro or outside the table's literal text.

[cand-row-ties] ([CHOICE-TIES], docs/design/choice_join_plan.md phase 1)
    Every row of `cand_rows[]` carries exactly one `SAYS_<SLOT>(` and, beside
    it, a named `.c` and a `.routes`; and no text outside the macros writes
    `.slot =`, `.said =`, `.stands =`, `.proves =` or `.scans =`, so an answer
    has one spelling. The build itself stops a row without its macro (the
    count under the table) and a missing argument; what it cannot see is a row
    that is its macro and nothing else, which routes nowhere and is silent.
    WHAT THIS CANNOT SEE: an answer that is stated and wrong.

The row-name population is read off the table's text and must be non-empty
(K35): an empty population would make (a) pass vacuously.

    cand_rows_check.py [TREE]      (default: this script's repo root)
Prints PASS:/FAIL: lines and `checks passed:`/`checks failed:` trailers.
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import list_files  # population pins (D209 item 4)

TREE = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
EMIT = os.path.join(TREE, "src", "gen", "emit_dfa.c")
CMP = re.compile(r"\b(strcmp|strncmp|strcasecmp|strncasecmp|memcmp)\s*\(")

passed = failed = 0


def ok(msg):
    global passed
    passed += 1
    print("PASS: " + msg)


def bad(msg):
    global failed
    failed += 1
    print("FAIL: " + msg)


def table_block(src, decl):
    """The text of `decl ... };`, or None."""
    i = src.find(decl)
    if i < 0:
        return None
    j = src.find("\n};", i)
    return src[i:j] if j > 0 else None


def strip_comments(s):
    """C comments blanked (newlines kept, so line numbers survive)."""
    out, i, n = [], 0, len(s)
    while i < n:
        if s.startswith("/*", i):
            j = s.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append(re.sub(r"[^\n]", " ", s[i:j]))
            i = j
        elif s.startswith("//", i):
            j = s.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif s[i] == '"':
            j = i + 1
            while j < n and s[j] != '"':
                j += 2 if s[j] == "\\" else 1
            out.append(s[i:j + 1])
            i = j + 1
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def call_args(s, open_paren):
    """The text between `(` at open_paren and its matching `)`."""
    depth, i = 0, open_paren
    while i < len(s):
        c = s[i]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return s[open_paren + 1:i]
        elif c == '"':
            i += 1
            while i < len(s) and s[i] != '"':
                i += 2 if s[i] == "\\" else 1
        i += 1
    return s[open_paren + 1:]


def main():
    try:
        src = open(EMIT).read()
    except OSError as e:
        bad("[cand-no-name-strcmp] cannot read %s: %s" % (EMIT, e))
        return
    block = table_block(src, "static const CandRow cand_rows[] = {")
    names, wnames = [], []
    for row in re.split(r"\n    \{ ", block or "")[1:]:
        if re.search(r"\bSAYS_(?:NEXT|RECOVER|PRESENCE|FIRST)\(", row):
            dst = names
        elif re.search(r"\bSAYS_(?:WINDOW|WIDTH|RETRY|BOUND)\(", row):
            dst = wnames
        else:
            continue
        dst += re.findall(r'\.c\s*=\s*\{\s*"([^"]+)"', row)
        dst += re.findall(r'\.tok\s*=\s*"([^"]+)"', row)
    names = sorted(set(names))
    wnames = sorted(set(wnames) - set(names))
    print("REACH: cand_rows[] NEXT/RECOVER/PRESENCE/FIRST row names read off the table: %d (%s)" % (len(names), ", ".join(names)))
    print("REACH: cand_rows[] WINDOW/WIDTH/RETRY/BOUND row names (row-name-expression rule): %d (%s)" % (len(wnames), ", ".join(wnames)))
    if not names or not wnames:
        bad("[cand-no-name-strcmp] a slot group read no row name from %s -- the literal half is vacuous" % EMIT)
        return
    lits = {'"%s"' % n for n in names if n != "none"}
    wlits = {'"%s"' % n for n in wnames if n != "none"}
    hits, ncalls, nfiles = [], 0, 0
    for root in ("src", "cli", "lib"):
        for d, _sub, files in os.walk(os.path.join(TREE, root)):
            for fn in sorted(files):
                if not fn.endswith((".c", ".h")):
                    continue
                path = os.path.join(d, fn)
                nfiles += 1
                text = strip_comments(open(path, errors="replace").read())
                for m in CMP.finditer(text):
                    ncalls += 1
                    args = call_args(text, m.end() - 1)
                    strs = set(re.findall(r'"(?:[^"\\]|\\.)*"', args))
                    why = sorted(strs & lits)
                    if re.search(r"->\s*(?:c\s*\.\s*name|tok)\b|\bpcrec_cand_(?:tok|listed)\s*\(|"
                                 r"\bcand_listed_name\s*\(|\w_name\s*\(", args):
                        why += sorted(strs & wlits)
                    if re.search(r"\w*pf\s*->\s*(?:c\s*\.\s*name|tok)\b|"
                                 r"(?:dfa_pf_of|vm_start_row|attempt_next_of|dfa_search_start_of|cand_select|"
                                 r"cand_window_of|pcrec_cand_select_vm|vm_width_row|vm_bound_row|"
                                 r"cand_read|CAND_READ)"
                                 r"\s*\([^;]*\)\s*->\s*(?:c\s*\.\s*name|tok)\b|"
                                 r"\bpcrec_cand_(?:tok|listed)\s*\(", args):
                        why.append("a selected row's c.name/tok")
                    if why:
                        line = text.count("\n", 0, m.start()) + 1
                        hits.append("%s:%d %s(%s) [%s]" % (os.path.relpath(path, TREE), line,
                                    m.group(1), " ".join(args.split())[:80], ", ".join(why)))
    list_files.pin("srccli_ch", nfiles)
    print("REACH: %d comparison call(s) scanned in %d file(s)" % (ncalls, nfiles))
    if ncalls == 0:
        bad("[cand-no-name-strcmp] no comparison call found under src/ cli/ lib/ -- the scan reads nothing")
    elif hits:
        bad("[cand-no-name-strcmp] a comparison reads a cand_rows[] row NAME (K84): " + "; ".join(hits))
    else:
        ok("[cand-no-name-strcmp] no comparison call reads any of the %d + %d cand_rows[] row names" % (len(names), len(wnames)))


def route_checks():
    files = []
    for root in ("src", "cli", "lib"):
        for d, _sub, fs in os.walk(os.path.join(TREE, root)):
            files += [os.path.join(d, f) for f in sorted(fs) if f.endswith((".c", ".h"))]
    list_files.pin("srccli_ch", len(files))
    n, missing = 0, []
    for path in files:
        text = strip_comments(open(path, errors="replace").read())
        for m in re.finditer(r"\b(?:DfaSel|CandSel)\s+\w+\s*=\s*\{", text):
            n += 1
            body = text[m.end():text.find("};", m.end())]
            if not re.search(r"\.route\s*=", body):
                missing.append("%s:%d" % (os.path.relpath(path, TREE), text.count("\n", 0, m.start()) + 1))
    print("REACH: %d DfaSel/CandSel initializer(s) under src/ cli/ lib/" % n)
    if n == 0:
        bad("[cand-route-init] no DfaSel/CandSel initializer found -- the check reads nothing")
    elif missing:
        bad("[cand-route-init] a DfaSel/CandSel initializer omits .route: " + ", ".join(missing))
    else:
        ok("[cand-route-init] all %d DfaSel/CandSel initializers name .route" % n)
    src = strip_comments(open(EMIT).read())
    m = re.search(r"static const CandRow \*cand_select\(CandSlot slot,[^)]*\)\s*\{", src)
    body = src[m.end():src.find("\n}", m.end())] if m else ""
    # The walk asks a row's predicate through `cand_applies` ([CAND-PATH-READS]:
    # the trace build keeps the asking slot on a stack around the call). That
    # indirection is only the walk's applies call if BOTH spellings of it still
    # reach `.applies(` -- the trace build's function and the default build's
    # macro -- so each definition is read, not assumed.
    r, a = body.find("CAND_ON(s->route)"), body.find("cand_applies(")
    defs = re.findall(r"bool cand_applies\(CandSlot slot,[^)]*\)\s*\{[^}]*\}", src) \
        + re.findall(r"#\s*define\s+cand_applies\([^)]*\)[^\n]*", src)
    if not body or a < 0:
        bad("[cand-route-walk] cand_select's body or its applies call not found in %s" % EMIT)
    elif len(defs) != 2 or not all(".applies(" in d for d in defs):
        bad("[cand-route-walk] cand_applies is not defined in both build spellings (%d found) "
            "or one of them does not call the row's .applies( predicate" % len(defs))
    elif r < 0 or r > a:
        bad("[cand-route-walk] cand_select does not test the route mask (CAND_ON(s->route)) before applies")
    else:
        ok("[cand-route-walk] cand_select tests the row's route mask before its applies")


def row_pointer_check():
    """[cand-no-row-pointer] F-2's revert, as a grep row ([OPT-REVEND] L0)."""
    files = []
    for root in ("src", "cli", "lib"):
        for d, _sub, fs in os.walk(os.path.join(TREE, root)):
            files += [os.path.join(d, f) for f in sorted(fs) if f.endswith((".c", ".h"))]
    list_files.pin("srccli_ch", len(files))
    cmp_ = re.compile(r"[!=]=\s*&\s*cand_rows\s*\[|&\s*cand_rows\s*\[[^]]*\]\s*[!=]=")
    hits, nfiles = [], 0
    for path in files:
        text = strip_comments(open(path, errors="replace").read())
        nfiles += 1
        rel = os.path.relpath(path, TREE)
        for m in cmp_.finditer(text):
            hits.append("%s:%d" % (rel, text.count("\n", 0, m.start()) + 1))
        for m in re.finditer(r"\bdfa_matches\b", text):
            hits.append("%s:%d (dfa_matches)" % (rel, text.count("\n", 0, m.start()) + 1))
    if nfiles == 0:
        bad("[cand-no-row-pointer] no source file read under src/ cli/ lib/")
    elif hits:
        bad("[cand-no-row-pointer] a reader compares a cand_rows[] row POINTER, or axis G's "
            "folded table is back (F-2): " + ", ".join(hits))
    else:
        ok("[cand-no-row-pointer] no comparison against &cand_rows[...] and no dfa_matches[] "
           "in %d files: a FINISH reader tests the row's u.finish.act" % nfiles)


def finish_ma_check():
    """[cand-ma-dfa-only] the landmark walk's row 1 is implied by its row 2."""
    src = strip_comments(open(EMIT).read())
    block = table_block(src, "static const CandRow cand_rows[] = {")
    nrows = nother = ndfa_ma = 0
    hits = []
    for row in re.split(r"\n    \{ ", block or "")[1:]:
        if not re.search(r"\bSAYS_FINISH\(", row):
            continue
        nrows += 1
        name = (re.findall(r'\.c\s*=\s*\{\s*"([^"]+)"', row) or ["?"])[0]
        m = re.search(r"\.routes\s*=\s*([^,]*(?:\|[^,]*)*),", row)
        routes = m.group(1) if m else ""
        m = re.search(r"\.needs\s*=\s*\{", row)
        if not m:
            continue
        needs = row[m.end():]
        for e in re.finditer(r"\[CAND_ROUTE_(\w+)\]\s*=\s*\{([^{}]*)\}", needs):
            route, body = e.group(1), e.group(2)
            md = re.search(r"\.mach\s*=\s*([^,]*)", body)
            mach = md.group(1) if md else body.split(",")[0]
            ma = re.search(r"\bCAND_MA\b", mach) is not None
            if route == "DFA":
                ndfa_ma += ma
                continue
            if "CAND_ALL_ROUTES" not in routes and not re.search(r"\bCR_%s\b" % route, routes):
                continue
            nother += 1
            if ma:
                hits.append("%s on CAND_ROUTE_%s" % (name, route))
    print("REACH: cand_rows[] FINISH rows %d; their non-DFA needs entries %d; DFA entries declaring CAND_MA %d"
          % (nrows, nother, ndfa_ma))
    if nrows == 0 or nother == 0:
        bad("[cand-ma-dfa-only] no FINISH row or no non-DFA needs entry read from %s -- the check reads nothing" % EMIT)
    elif ndfa_ma == 0:
        bad("[cand-ma-dfa-only] no DFA-route FINISH needs entry declares CAND_MA (verify-at does today) -- "
            "the parser no longer sees the machine field, so the absence below would be vacuous")
    elif hits:
        bad("[cand-ma-dfa-only] a FINISH row on a non-DFA route declares the anchored machine CAND_MA (%s), so "
            "build_anchored_dfa builds A for a non-DFA finisher: the landmark walk's row 1 `finisher-dfa` is now "
            "reachable: re-arm S1822 (tests/mech/sabotages/S1822_lmwalk_row1_body_route.sh) at a witness it "
            "alone declines" % ", ".join(hits))
    else:
        ok("[cand-ma-dfa-only] CAND_MA is declared on the DFA route only (%d FINISH rows, %d non-DFA needs "
           "entries): A is built only for a DFA finisher, so lmwalk_conj[] row 2 implies row 1 (S1822 retired "
           "unreachable)" % (nrows, nother))


def tie_check():
    """[cand-row-ties] a row is its answers, its name and its routes."""
    src = strip_comments(open(EMIT).read())
    block = table_block(src, "static const CandRow cand_rows[] = {") or ""
    rows = re.split(r"(?m)^    \{ ", block)[1:]
    hits = []
    for i, row in enumerate(rows):
        name = re.search(r'\.(?:c\s*=\s*\{\s*|name\s*=\s*)"([^"]+)"', row)
        who = name.group(1) if name else "row %d" % i
        if len(re.findall(r"\bSAYS_[A-Z]+\(", row)) != 1:
            hits.append("%s: not one SAYS_<SLOT>(..)" % who)
        if not name:
            hits.append("%s: no name" % who)
        if not re.search(r"\.routes\s*=\s*C", row):
            hits.append("%s: no .routes" % who)
    macros = "\n".join(l for l in src.split("\n") if l.startswith("#define ROW_SAYS(") or l.startswith("#define SAYS_"))
    writes = re.compile(r"(?<!\w)\.(slot|said|stands|proves|scans)\s*=(?!=)")
    nall, nmac = len(writes.findall(src)), len(writes.findall(macros))
    print("REACH: cand_rows[] rows %d; the answers' writers %d, in the macros %d" % (len(rows), nall, nmac))
    if len(rows) < 2 or nmac < 5:
        bad("[cand-row-ties] %d rows and %d macro writers read from %s -- the check reads nothing" % (len(rows), nmac, EMIT))
    elif hits or nall != nmac:
        bad("[cand-row-ties] " + ("; ".join(hits) or "%d writer(s) of a row's answer outside the SAYS_ macros" % (nall - nmac)))
    else:
        ok("[cand-row-ties] %d rows, each with one SAYS_<SLOT>(..), a name and its routes; the answers are "
           "written by the macros alone" % len(rows))


main()
route_checks()
row_pointer_check()
finish_ma_check()
tie_check()
print("checks passed: %d" % passed)
print("checks failed: %d" % failed)
sys.exit(1 if failed else 0)

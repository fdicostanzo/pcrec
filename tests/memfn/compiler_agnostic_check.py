#!/usr/bin/env python3
"""tests/memfn/compiler_agnostic_check.py -- THE D252 CHECK: pcrec's output does not depend on the compiler
(docs/design/memfn/walk_loop.md rev 2 §10a; the owner's standing rule D252, main's R-D252 and R-D252b). It lands with
R-67, the first row whose text holds a compiler condition; R-68 reuses it.

The owner: "kit can output a macro set that works differently on different compilers but the output shouldn't depend
on the compiler"; "It can still say `#if clang`. I just don't want kit using a compiler in its decision tables".

  (a) TABLES. Every row of every kit table names no compiler, in any field, description text included: every
      `memfn/src/*.def` file and every brace-initialized `static const` array in `memfn/src/*.c` (the kit's row
      arrays: ren_fn[], ren_loop[], ren_search[], the runcmp rows, ...), comments cut. A compiler name is NAMES below,
      any case. (A row whose expansion is a form's macro text, MF_NEEDS in targets.def, names the macro, not a
      compiler: the text is (c)'s.)
  (b) READS. No option, probe or environment read in src/, cli/, lib/ (.c .h .inc .def), memfn/src/, memfn/include/ names a compiler:
      every getenv() argument is a string literal naming none and not a build variable (CC, CXX, CPP, CFLAGS); no
      option spelling (a string literal starting `-`) names one; no compiler macro (MACROS) appears outside a string
      literal and a comment (a `#if __GNUC__` in pcrec's source would make the text depend on the compiler that
      built pcrec). THE ALLOWLIST of such reads is EMPTY (R-10, RECHECK-5: none in these trees at R-67); one would be
      a committed line here with its reason, never a pattern.
  (c) EMITTED CONDITIONS stand only in the ONE compiler-block writer: every C string literal in those directories
      that holds a compiler macro is listed with its file and its enclosing function or `#define`, and the list must
      be SITES below exactly (a new site is red until listed here; a listed site gone is red too). Since R-69 (lane
      r69build; walk_bound.md §4.1) the sites are the writer `kit_compiler_block` (kit_kb.c) and the vector levels'
      region MF_NEEDS (targets.def, targets.c). READERS: every mention of `kit_compiler_block` (its NAME in code: a call,
      a function pointer, a macro wrapping it; its own definition, prototype and `#define` cut; r448 ROWS-2), by (file, enclosing function), must be one of the
      declared FORM WRITERS below; a call anywhere else (a row array's initializer, a decision or options file, any
      other function) is red, and a declared writer with no call is red too.
  (d) SIZES READ THE WHOLE TEXT. For each WITNESS (an artifact holding a compiler block), the size pcrec reports
      (`--warn-emit-bytes=1`'s figure, the figure the caps and rungs read, limits.md §8.1, §8.2) grows from the
      deny's artifact by at least the bytes of BOTH of the block's arms: a reader of one arm cannot pass. A witness
      CARRIES ITS FORM (r447 FI-8): its deny (`--memfn=no-walk-loop` for WL, `--memfn=no-walk-rotated` for PFWALK)
      and its macro (`_WL`, `_PFWALK`), read from the witness row, never hard-coded.
IN-SCRIPT CONTROLS (each must be RED, or the check fails): a table row with a `gcc` field (a); a getenv("CC") read
(b); a second string literal holding `__clang__` in an unlisted writer (c); the writer called from a row table's
initializer, from a function not in FORM_WRITERS, from a `#define` wrapper, held as a pointer in a row array,
and from a row array that is not `static const` (READERS); a witness's figure with its gcc arm cut, once per
form (d). Independent control: the names, the sites, the writers and the witnesses are written HERE, from the rule
and the design, never read off the kit.
Usage: compiler_agnostic_check.py [--root TREE] [--pcrec BIN]     (no --pcrec: (d) is skipped and says so)
Exit 0 iff every clause holds and every control is red.
"""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
import list_files  # noqa: E402  (D209 item 4: the EXACT population pins, tests/lib/populations.tsv)

NAMES = re.compile(r"gcc|clang|__GNUC__|__clang__|_MSC_VER|__INTEL_COMPILER|\bicc\b|msvc|\bGNU C\b|llvm", re.I)
MACROS = re.compile(r"\b(__GNUC__|__GNUC_MINOR__|__GNUC_PATCHLEVEL__|__clang__|__clang_major__|_MSC_VER|"
                    r"__INTEL_COMPILER|__VERSION__)\b")
BUILDVARS = {"CC", "CXX", "CPP", "CFLAGS", "CPPFLAGS", "LDFLAGS"}
# (c): the listed sites, (file, enclosing function or #define), each a FORM's macro writer
SITES = {
    ("memfn/src/targets.c", "MF_NEEDS"): "the vector levels' target region (D155): a clang push or a GCC push",
    ("memfn/src/kit_kb.c", "kit_compiler_block"): "THE ONE writer of a compiler block's #define lines (walk_bound.md §4.1)",
}
# READERS: the one writer's name and the form writers that may call it (walk_bound.md §4.1)
WRITER = "kit_compiler_block"
FORM_WRITERS = {
    ("memfn/src/window_find.c", "wf_loop_define"): "R-67's loop macro WL (walk_loop.md §2.1, walk_bound.md §2)",
    ("memfn/src/pffind.c", "pf_walk_define"): "R-72's landmark walk macro PFWALK (tuning.md §2.66)",
}
# (d): witnesses whose artifact holds a compiler block, each with its FORM: (pattern, flags, deny, macro suffix)
# (R-69 v2 at class z, lane r69z1, R-1: the loop macro stands at d = w = 0 only, and a block (two arms) only where
# the window's test is real; `\d{8}`, `[a-z][QXZ][a-z][a-z]` and `[a-z]{2}[A-Z]` (w > 0) keep today's loop now)
WITNESSES = [("\\b[A-Z]", ["--features", "all", "--no-captures"], "--memfn=no-walk-loop", "_WL"),
             ("(?<![a-c])\\d", ["--features", "all", "--no-captures"], "--memfn=no-walk-loop", "_WL"),
             ("\\b[\\xc7-\\xff]", ["--features", "all"], "--memfn=no-walk-loop", "_WL"),
             ("(?:^|,)[a-c]+\\d", ["--no-captures"], "--memfn=no-walk-rotated", "_PFWALK")]


def lex(text):
    """[(kind, text, line)] tokens 'str', 'chr', 'code' of C text, comments cut (newlines kept for line numbers)."""
    out, i, n, line = [], 0, len(text), 1
    buf, bline = [], 1
    def flush():
        if buf:
            out.append(("code", "".join(buf), bline))
            buf.clear()
    while i < n:
        c = text[i]
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            line += text.count("\n", i, j)
            buf.append(" " + "\n" * text.count("\n", i, j))
            i = j
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif c in "\"'":
            flush()
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == "\\" else 1
            out.append(("str" if c == '"' else "chr", text[i:j + 1], line))
            line += text.count("\n", i, j + 1)
            i = j + 1
            bline = line
        else:
            if not buf:
                bline = line
            buf.append(c)
            line += c == "\n"
            i += 1
    flush()
    return out


def code_only(text):
    """The text with comments cut and string/char literals kept (for (a)'s row reading)."""
    return "".join(t for _, t, _ in lex(text))


def enclosing(text, pos):
    """The function or #define a position of `text` lies in: the last `#define NAME` whose continued lines reach it,
    else the last function head `NAME(...)\\n{` above it."""
    head = text[:pos]
    ls = head.split("\n")
    k = len(ls) - 1
    while k > 0 and ls[k - 1].rstrip().endswith("\\"):
        k -= 1
    m = re.match(r"\s*#\s*define\s+(\w+)", ls[k])
    if m:
        return m.group(1)
    fns = list(re.finditer(r"^[A-Za-z_][\w \t\*]*?\b(\w+)\s*\([^;{}]*\)\s*\{", head, re.M))
    return fns[-1].group(1) if fns else "?"


def arrays(text):
    """(name, body, line) of every brace-initialized `static const` array of a C text (comments cut)."""
    t = code_only(text)
    for m in re.finditer(r"static\s+const\s+[\w \*]+?\b(\w+)\s*\[[^\]]*\]\s*=\s*\{", t):
        depth, j = 1, m.end()
        while j < len(t) and depth:
            depth += {"{": 1, "}": -1}.get(t[j], 0)
            j += 1
        yield m.group(1), t[m.end():j], t.count("\n", 0, m.start()) + 1


def check_tables(files):
    """(a): problems over {path: text} (.def whole, .c arrays)."""
    probs = []
    for p, text in sorted(files.items()):
        if p.endswith(".def"):
            for k, l in enumerate(code_only(text).split("\n"), 1):
                if NAMES.search(l):
                    probs.append(f"(a) {p}:{k}: a kit table row names a compiler: {l.strip()[:100]}")
        elif p.endswith(".c"):
            for name, body, line in arrays(text):
                for mm in NAMES.finditer(body):
                    probs.append(f"(a) {p}: row array {name}[] (line {line}) names a compiler "
                                 f"({mm.group(0)!r}): {body[max(0, mm.start() - 40):mm.end() + 40]!r}")
                    break
    return probs


def check_reads(files):
    """(b): problems over {path: text}."""
    probs = []
    for p, text in sorted(files.items()):
        toks = lex(text)
        for i, (k, t, line) in enumerate(toks):
            if k == "code":
                for mm in MACROS.finditer(t):
                    probs.append(f"(b) {p}:{line + t.count(chr(10), 0, mm.start())}: the compiler macro "
                                 f"{mm.group(1)} read in pcrec's own source")
                for gm in re.finditer(r"\bgetenv\s*\(\s*$", t):
                    nxt = toks[i + 1] if i + 1 < len(toks) else ("code", "", line)
                    if nxt[0] != "str":
                        probs.append(f"(b) {p}:{line}: getenv() of a non-literal")
                    else:
                        v = nxt[1][1:-1]
                        if v in BUILDVARS or NAMES.search(v):
                            probs.append(f"(b) {p}:{line}: getenv(\"{v}\") reads a compiler or a build variable")
                if re.search(r"\bgetenv\s*\(\s*[^\s\"]", t):
                    probs.append(f"(b) {p}:{line}: getenv() of a non-literal")
            elif k == "str" and t[1:2] == "-" and NAMES.search(t):
                probs.append(f"(b) {p}:{line}: an option spelling names a compiler: {t[:80]}")
    return probs


def check_sites(files):
    """(c): (problems, the sites found)."""
    found = {}
    for p, text in sorted(files.items()):
        t = text
        for k, s, line in lex(t):
            if k == "str" and MACROS.search(s):
                pos = sum(len(x) for x in t.split("\n")[:line - 1]) + line - 1
                found.setdefault((p, enclosing(t, pos)), line)
    probs = [f"(c) {p}:{l}: a string literal holding a compiler macro in {fn}, a writer not listed in SITES"
             for (p, fn), l in sorted(found.items()) if (p, fn) not in SITES]
    probs += [f"(c) {p}: listed site {fn} holds no compiler-macro literal any more" for (p, fn) in sorted(SITES)
              if (p, fn) not in found]
    return probs, found


def code_nostr(text):
    """The text with comments cut and every string and char literal emptied (a name inside a literal is no call)."""
    return "".join(t if k == "code" else t[0] * 2 for k, t, _ in lex(text))


def check_readers(files):
    """READERS: (problems, {(file, function): mentions}) for every mention of WRITER's NAME in code (a call, a
    function pointer, a macro that wraps it), outside its own definition, prototype and `#define` (r448 ROWS-2: the
    name followed by `(` alone missed a `#define` wrapper and a row array holding the pointer)."""
    found, probs = {}, []
    own = re.compile(r"\s*(#\s*define\s+%s\b|(?:extern\s+)?int\s+%s\s*\()" % (WRITER, WRITER))
    for p, text in sorted(files.items()):
        t = code_nostr(text)
        spans = []
        for m in re.finditer(r"\b(\w+)\s*\[[^\]]*\]\s*=\s*\{", t):
            depth, j = 1, m.end()
            while j < len(t) and depth:
                depth += {"{": 1, "}": -1}.get(t[j], 0)
                j += 1
            spans.append((m.end(), j, m.group(1)))
        for m in re.finditer(r"\b%s\b" % WRITER, t):
            ls = t.rfind("\n", 0, m.start()) + 1
            le = t.find("\n", m.start())
            line = t[ls:le if le >= 0 else len(t)]
            if own.match(line):
                continue                      # its own #define, prototype or definition
            arr = [n for a, b, n in spans if a <= m.start() < b]
            where = ("row array " + arr[0] + "[]") if arr else enclosing(t, m.start())
            found[(p, where)] = found.get((p, where), 0) + 1
    probs += [f"(readers) {p}: {WRITER} called from {fn}, not a declared form writer"
              for (p, fn) in sorted(found) if (p, fn) not in FORM_WRITERS]
    probs += [f"(readers) {p}: declared form writer {fn} calls {WRITER} no more" for (p, fn) in sorted(FORM_WRITERS)
              if (p, fn) not in found]
    return probs, found


def reported(pcrec, pat, flags):
    r = subprocess.run([pcrec, "-p", "rx", *flags, "--warn-emit-bytes=1", "-o", "-", "--pattern", pat],
                       capture_output=True, timeout=120)
    m = re.search(rb"large artifact: (\d+) bytes of emitted C source", r.stderr)
    return (int(m.group(1)) if m else None), r.stdout


def arms_of(text, macro):
    """(gcc arm line, #else arm line) byte lengths of the first block of `macro` (`_WL`, `_PFWALK`), or None."""
    mc = re.escape(macro).encode()
    m = re.search(rb"#if defined\(__GNUC__\) && !defined\(__clang__\)\n(#define \w+" + mc + rb"\([^\n]*\n)#else\n"
                  rb"(#define \w+" + mc + rb"\([^\n]*\n)#endif\n", text)
    return (len(m.group(1)), len(m.group(2))) if m else None


def check_sizes(pcrec, figure_of=None, form=None):
    """(d): problems over the witnesses (of `form`, a macro suffix, where given). `figure_of(default, deny, arms)`
    replaces the default's reported figure (the control)."""
    probs = []
    for pat, fl, deny, macro in WITNESSES:
        if form and macro != form:
            continue
        fd, td = reported(pcrec, pat, fl)
        fo, _ = reported(pcrec, pat, fl + [deny])
        a = arms_of(td, macro)
        if fd is None or fo is None or a is None:
            probs.append(f"(d) {pat}: no reported figure or no {macro} block (default {fd}, deny {fo}, arms {a})")
            continue
        if figure_of:
            fd = figure_of(fd, fo, a)
        if fd - fo < a[0] + a[1]:
            probs.append(f"(d) {pat}: the reported size grows by {fd - fo} bytes, less than {macro}'s two arms "
                         f"({a[0]} + {a[1]}): a size reader that does not read the whole text")
    return probs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    ap.add_argument("--pcrec", default="")
    a = ap.parse_args()
    # THE WALK, by the ONE lister with its EXACT pins (D209 item 4, tests/lib/populations.tsv): pcrec's own
    # source with its .inc and .def files (srccli_all), the kit's (kit_src_chdef), the kit's public header
    # (kit_include_h). A lost or added file is a row edit there.
    files, fails, passed = {}, [], 0
    for pop, ere in (("srccli_all", r"^(src|cli|lib)/.*\.(c|h|inc|def)$"), ("kit_src_chdef", r"^memfn/src/.*\.(c|h|def)$"),
                     ("kit_include_h", r"^memfn/include/.*\.h$")):
        got = list_files.list_files(a.root, 1, ere)
        m = list_files.mismatch(pop, len(got))
        if m:
            fails.append("[d252-population] " + m)
        for q in got:
            files[q] = open(os.path.join(a.root, q), encoding="utf-8", errors="replace").read()
    kit = {p: t for p, t in files.items() if p.startswith("memfn/src/")}
    for name, probs in (("tables", check_tables(kit)), ("reads", check_reads(files)),
                        ("sites", check_sites(files)[0]), ("readers", check_readers(files)[0])):
        fails += probs
        passed += not probs
        print(f"d252 {name}: {len(probs)} problem(s)")
    n_rows = sum(1 for p, t in kit.items() if p.endswith(".c") for _ in arrays(t))
    n_defs = sum(1 for p in kit if p.endswith(".def"))
    found = check_sites(files)[1]
    print(f"d252 population: {len(files)} files, {n_defs} kit .def tables, {n_rows} kit row arrays, "
          f"{len(found)} emitted-condition site(s): {sorted(fn for _, fn in found)}; "
          f"{WRITER} called from {sorted(fn for _, fn in check_readers(files)[1])}")
    if n_defs < 5 or n_rows < 20 or len(files) < 100:
        fails.append(f"[d252-population] {len(files)} files / {n_defs} .def / {n_rows} arrays: the walk read too little")
    if a.pcrec:
        pr = check_sizes(a.pcrec)
        fails += pr
        passed += not pr
        print(f"d252 sizes: {len(WITNESSES)} witnesses, {len(pr)} problem(s)")
    else:
        print("d252 sizes: SKIPPED (no --pcrec)")
    # ---- the in-script controls: each must be RED ----
    ctl = {
        "(a) a table row with a gcc field": check_tables(
            {"memfn/src/plant.def": 'MF_OPT("x", MF_OPT_DENY, MF_B_ANY, MF_L_SCALAR, "gcc")\n'}),
        "(b) a getenv(\"CC\") read": check_reads({"src/plant.c": 'int f(void) { return !!getenv("CC"); }\n'}),
        "(c) a second __clang__ literal in an unlisted writer": [x for x in check_sites(
            {"memfn/src/plant.c": 'int g(kb *b)\n{\n    kb_puts(b, "#if defined(__clang__)\\n");\n}\n'})[0]
            if "plant.c:3" in x and " in g, " in x],
        "(readers) the writer called from a row table's initializer": [x for x in check_readers(
            {"memfn/src/plant.c": "static const int rows[] = {\n    kit_compiler_block(o, \"X\", \"S\", \"a\\n\", \"b\\n\"),\n};\n"})[0]
            if "row array rows[]" in x],
        "(readers) the writer called from a function not in FORM_WRITERS": [x for x in check_readers(
            {"memfn/src/window_decide.c": "int decide(mf_sink *o)\n{\n    return kit_compiler_block(o, \"X\", \"S\", NULL, \"b\\n\");\n}\n"})[0]
            if " from decide," in x],
        # r448 ROWS-2: the two forms the call-only reading missed, and a row array that is not `static const`
        "(readers) the writer wrapped in a #define": [x for x in check_readers(
            {"memfn/src/window_decide.c": "#define EMIT(o) kit_compiler_block(o, \"X\", \"S\", NULL, \"b\\n\")\n"
             "int decide(mf_sink *o)\n{\n    return EMIT(o);\n}\n"})[0] if " from EMIT," in x],
        "(readers) the writer held as a pointer in a row array": [x for x in check_readers(
            {"memfn/src/window_ren.c": "static const struct row rows[] = { { \"walk\", kit_compiler_block } };\n"})[0]
            if "row array rows[]" in x],
        "(readers) the writer called from a row array that is not static const": [x for x in check_readers(
            {"memfn/src/plant.c": "int rows[] = {\n    kit_compiler_block(o, \"X\", \"S\", \"a\\n\", \"b\\n\"),\n};\n"})[0]
            if "row array rows[]" in x],
    }
    if a.pcrec:
        for form in sorted({w[3] for w in WITNESSES}):
            ctl[f"(d) the {form} figure with the gcc arm cut"] = check_sizes(a.pcrec, lambda fd, fo, ar: fd - ar[0], form)
    for what, probs in ctl.items():
        if probs:
            passed += 1
            print(f"d252 control {what}: red ({len(probs)})")
        else:
            fails.append(f"[d252-control] {what}: NOT red, the clause cannot fail")
    for f in fails[:40]:
        print("FAIL: " + f)
    print(f"checks passed: {passed}")
    print(f"checks failed: {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

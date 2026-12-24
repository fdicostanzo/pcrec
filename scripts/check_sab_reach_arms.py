#!/usr/bin/env python3
"""Reach-arm lint: every mech row's SAB_REACH_POP target that is a runner SCRIPT
(.sh/.py) must be EXECUTED by at least one of the row's declared SAB_SUITES arms.

Why (lane armfix, r165 R-8): S3953's REACH_POP named tests/registry/axes_registry_check.sh
and proved the witness line exists, but its arm (`registry`) never ran that script, so the
matrix read UNDETECTED for a plant the script catches. REACH_POP proves a file holds a line;
nothing proved a declared arm RUNS the file.

How the arm -> script mapping is read (no hand-written table): the matrix's own
`case "$suite" in` dispatch (tests/mech/run_sabotage_matrix.sh) is parsed; an arm's body is
the text between its `name)` header and the next arm header. A script is RUN by an arm when
its basename appears on a RUNNING line of the arm body, or (transitively, depth 3) of a script
the body runs. A running line is not a comment and holds bash/sh/python3/source/import/`.` or an
assignment from a variable (`X="$ROOT/..."`), read from that word on: run_codegen_tests.sh NAMES
run_facts_checks.sh in a pattern and never runs it, and S4917 passed on the mention (K225).

Scope, stated honestly: only .sh/.py targets are checked. Other targets (src/ files, .c
checkers, .rxt/.tsv/.txt data) are read by a runner the arm names only indirectly (the
harness arm walks every .rxt; a .c check is built by its wrapper), so no arm body can be
matched to them mechanically; they are counted and reported, not judged.

Modes: (none) lint the tree. --selftest: three controls, each an inline synthetic row in a scratch copy (the registry runner
under the `registry` arm, which never runs it; a row whose REACH_POP names a script no arm runs; a script the arm's runner only MENTIONS, in a comment and in a pattern) must each be red.
Exit 0 green, 1 flagged, 2 cannot read."""
import glob, os, re, shutil, subprocess, sys, tempfile
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../tests/lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp


def die(msg):
    print("reach-arm lint: CANNOT READ: " + msg)
    sys.exit(2)

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def arm_bodies(root):
    lines = open(os.path.join(root, "tests/mech/run_sabotage_matrix.sh")).read().split("\n")
    start = next((i for i, l in enumerate(lines) if l.strip() == 'case "$suite" in'), None)
    if start is None:
        die("cannot find the arm dispatch: case \"$suite\" in")
    bodies, cur = {}, None
    for l in lines[start + 1:]:
        if re.match(r'^        esac\b', l):
            break
        m = re.match(r'^            ([A-Za-z0-9_|-]+|\*)\)\s*$', l)
        if m:
            cur = m.group(1).split("|")
            for c in cur:
                bodies[c] = []
            continue
        if cur:
            for c in cur:
                bodies[c].append(l)
    return {k: "\n".join(v) for k, v in bodies.items() if k != "*"}


RUN_LINE = re.compile(r"""(?:\b(?:bash|sh|python3?|source|import)\s|^\s*\.\s|^\s*[A-Za-z_]\w*=["']?\$).*""")


def running_text(text):
    """The text from the running word on, of each line that runs something."""
    ms = (RUN_LINE.search(l) for l in text.split("\n") if not re.match(r"\s*#", l))
    return "\n".join(m.group(0) for m in ms if m)


def runs(root, text, seen, depth=3):
    """basenames of scripts the text runs, closed over the scripts' own text."""
    out = set()
    text = running_text(text)
    for b in set(re.findall(r'[A-Za-z0-9_.+-]+\.(?:sh|py)\b', text)):
        if b in seen:
            continue
        seen.add(b)
        out.add(b)
        if depth:
            for p in glob.glob(os.path.join(root, "tests/**", b), recursive=True) + \
                     glob.glob(os.path.join(root, "scripts", b)):
                try:
                    out |= runs(root, open(p).read(), seen, depth - 1)
                except OSError:
                    pass
    return out


def rows(root):
    for f in sorted(glob.glob(os.path.join(root, "tests/mech/sabotages/*.sh"))):
        o = subprocess.run(["bash", "-c", 'SAB_SUITES=;SAB_REACH_POP=; . "%s"; '
                            'printf "%%s\\x00%%s" "$SAB_SUITES" "$SAB_REACH_POP"' % f],
                           capture_output=True, text=True)
        if o.returncode or o.stderr.strip():
            die("row %s: %s" % (f, o.stderr.strip()[:80]))
        suites, pop = o.stdout.split("\x00")
        yield os.path.basename(f), suites.split(), [l.split("|")[0] for l in pop.splitlines() if l.strip()]


def lint(root):
    bodies = arm_bodies(root)
    cache, pop_rows, targets, judged, flagged = {}, 0, 0, 0, []
    for name, suites, tg in rows(root):
        if not tg:
            continue
        pop_rows += 1
        for a in suites:
            if a not in bodies:
                flagged.append((name, a, "(arm not in the dispatch)"))
        for t in tg:
            targets += 1
            if not re.search(r'\.(sh|py)$', t):
                continue
            judged += 1
            b = os.path.basename(t)
            ok = False
            for a in suites:
                if a not in cache:
                    cache[a] = runs(root, bodies.get(a, ""), set())
                if b in cache[a]:
                    ok = True
                    break
            if not ok:
                flagged.append((name, " ".join(suites), t))
    print("reach-arm lint: %d arms read, %d rows with REACH_POP, %d targets (%d script targets judged, "
          "%d data/source targets counted only)" % (len(bodies), pop_rows, targets, judged, targets - judged))
    for f in flagged:
        print("FLAG  %s  arms[%s]  runs-no-arm: %s" % f)
    print("reach-arm lint: %s" % ("RED, %d flagged" % len(flagged) if flagged else "green"))
    return 1 if flagged else 0


def selftest():
    ok = True
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
        for label in ("registry runner under the registry arm", "REACH_POP on a script no arm runs",
                      "mentioned, never run"):
            r = os.path.join(d, label[:4].strip())
            shutil.copytree(os.path.join(HERE, "tests/mech"), os.path.join(r, "tests/mech"))
            for sub in ("tests/registry", "scripts"):
                if os.path.isdir(os.path.join(HERE, sub)):
                    shutil.copytree(os.path.join(HERE, sub), os.path.join(r, sub), dirs_exist_ok=True)
            # The control row is carried INLINE (r196 CHECKS-1): a control that opens a live row by
            # name dies with the row. It names the registry runner under an arm that does not run it.
            row = os.path.join(r, "tests/mech/sabotages/S0000_selftest_control.sh")
            pop = "tests/registry/axes_registry_check.sh|x|1"
            if not label.startswith("registry"):
                pop = "tests/registry/no_arm_runs_this.sh|x|1"
                open(os.path.join(r, "tests/registry/no_arm_runs_this.sh"), "w").write("#\n")
            if label.startswith("mentioned"):
                for f in [os.path.join(r, "tests/registry/compliance_section.py")]:   # the arm runs it
                    open(f, "a").write("\n# no_arm_runs_this.sh\n    '^tests/registry/no_arm_runs_this.sh:'\n")
            open(row, "w").write('SAB_ID="S0000-selftest-control"\nSAB_SUITES="registry"\n'
                                 "SAB_REACH_POP='%s'\n" % pop)
            # Red for the CONTROL row: the copy lacks most of tests/, so other rows flag there too and
            # the exit code alone is 1 whatever the control does.
            o = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "--root", r],
                                capture_output=True, text=True)
            red = o.returncode == 1 and "FLAG  S0000_selftest_control.sh " in o.stdout
            print("control [%s]: %s" % (label, "red (good)" if red else "NOT RED rc=%d" % o.returncode))
            ok &= red
        rc = lint(HERE)
    return 0 if ok and rc == 0 else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    root = HERE
    if "--root" in sys.argv:
        root = sys.argv[sys.argv.index("--root") + 1]
    sys.exit(lint(root))

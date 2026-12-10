#!/usr/bin/env python3
"""Unbounded-arm census (lane mechrot, class C of the 2026-12-09/10 mech-rot finds).

Why: cloud mech shard 44 hit its 180-minute step limit because ONE sabotage row's `core` arm ran a
checker binary (`product_check`) with no wall bound under a plant that made it loop (lane s44tri).
The matrix's ~120 other arms ran their `bash tests/.../run_X.sh` unbounded the same way.

THE RULE: in tests/mech/run_sabotage_matrix.sh, between `case "$suite" in` and its closing `esac`,
every logical command (backslash continuations joined; comment lines dropped) that RUNS a suite
script or checker -- `bash "$tree/..."`, `python3 [-I] "$tree/..."`, or a built checker binary
`"$work/NAME_check"` / `"$work/NAME"` -- must be wrapped by the arm bound `"${ARMT[@]}"` (the
matrix's one definition: `$TIMEOUT_BIN` + MECH_ARM_WALL), or name `$TIMEOUT_BIN`, `watchdog` or
`gen_run`. The same rule holds for tests/core/run_core_tests.sh: each checker-binary execution
(`"$BIN..."`) names `$TIMEOUT_BIN`.

BLIND SPOTS (grep-based, stated so a green is not over-read): (1) a command that runs a suite by a
form this regex does not know (`eval`, a function, a `$VAR` holding the script, `source`, `make`,
`sh`) is not seen; (2) a compile (`$CC ...`) is not a run and is not bounded here; (3) a bound
that exists but is too large to matter (3600 s) passes; (4) a command in a heredoc or a here-
string; (5) the rule reads the arm region only: a hang in the matrix's own scoring code is out of
scope; (6) only the two files above are covered -- other runners are their own sections' to bound
(tests/lib/timeout_bin.sh is the primitive).

Usage: check_matrix_arm_bounds.py [--file PATH --kind matrix|core] | --selftest
Exit 0 green, 1 flagged, 2 cannot read."""
import os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MATRIX = os.path.join(HERE, "tests/mech/run_sabotage_matrix.sh")
CORE = os.path.join(HERE, "tests/core/run_core_tests.sh")
FLOOR_MATRIX = 90   # measured 2026-12-10: 124 bounded commands
FLOOR_CORE = 6      # measured 2026-12-10: 8 checker executions

BOUND = re.compile(r'"\$\{ARMT\[@\]\}"|\$TIMEOUT_BIN|\$\{TIMEOUT_BIN\}|\bwatchdog\b|\bgen_run\b')
RUNS_MATRIX = re.compile(r'(?:^|[\s;{(])(?:bash|python3(?:\s+-\w+)*)\s+"\$tree/|^\s*(?:\w+="[^"]*"\s+|\w+=\S+\s+)*"\$work/\w+"')
RUNS_CORE = re.compile(r'(?:^\s*|\bexec\s+|\|\s*|"\$TIMEOUT_BIN"\s+\d+\s+)(?:\w+=\S+\s+)*"\$(?:BIN\w*|WORKDIR/\w+)"(?!\s*"\$)')


def logical_lines(text, start=0):
    """[(lineno, joined command)] with continuations joined and comment lines dropped."""
    out, buf, bno = [], "", None
    for i, l in enumerate(text.split("\n"), 1):
        if i < start:
            continue
        if not buf and l.lstrip().startswith("#"):
            continue
        if bno is None:
            bno = i
        if l.rstrip().endswith("\\"):
            buf += l.rstrip()[:-1] + " "
            continue
        out.append((bno, buf + l))
        buf, bno = "", None
    return out


def arm_region(text):
    lines = text.split("\n")
    s = next((i for i, l in enumerate(lines, 1) if l.strip() == 'case "$suite" in'), None)
    if s is None:
        return None
    # the arm dispatch's own esac: first line `            esac` (12 spaces) after s that is
    # followed by the loop's `done`
    for j in range(s, len(lines)):
        if lines[j] == "            esac" and lines[j + 1].strip() == "done":
            return s, j + 1
    return None


def check(text, kind):
    """(runs_seen, [flagged (lineno, command)])."""
    if kind == "matrix":
        reg = arm_region(text)
        if reg is None:
            return None
        s, e = reg
        rx, cmds = RUNS_MATRIX, [(n, c) for n, c in logical_lines(text, s) if n <= e]
    else:
        rx, cmds = RUNS_CORE, logical_lines(text)
    seen, bad = 0, []
    for n, c in cmds:
        if rx.search(c):
            seen += 1
            if not BOUND.search(c):
                bad.append((n, c.strip()[:140]))
    return seen, bad


def selftest():
    bad = 0

    def chk(name, got, want):
        nonlocal bad
        ok = got == want
        print("selftest %-38s %s%s" % (name, "ok" if ok else "FAIL", "" if ok else "  got %r want %r" % (got, want)))
        bad += not ok
    arm = 'case "$suite" in\n    x)\n        %s\n        ;;\n            esac\n        done\n'
    chk("bounded bash arm green",
        check(arm % 'PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/x/run_x.sh" > "$work/x.log" 2>&1', "matrix")[1], [])
    chk("unbounded bash arm RED",
        len(check(arm % 'PCREC="$pcrec" bash "$tree/tests/x/run_x.sh" \\\n   > "$work/x.log" 2>&1', "matrix")[1]), 1)
    chk("unbounded python arm RED",
        len(check(arm % 'TMPDIR="$work" python3 -I "$tree/tests/x/y.py" --a', "matrix")[1]), 1)
    chk("unbounded checker binary RED",
        len(check(arm % '"$work/registry_check" > "$work/r.log" 2>&1', "matrix")[1]), 1)
    chk("continuation bound seen (joined)",
        check(arm % '"$TIMEOUT_BIN" 60 \\\n   bash "$tree/tests/x/run_x.sh"', "matrix")[1], [])
    chk("comment not a command",
        check(arm % '# bash "$tree/tests/x/run_x.sh" here', "matrix")[0], 0)
    chk("core binary unbounded RED", len(check('"$BIN2" | tee o\n', "core")[1]), 1)
    chk("core binary bounded green", check('"$TIMEOUT_BIN" 900 "$BIN2" | tee o\n', "core")[1], [])
    print("arm-bound selftest: %d failed" % bad)
    return bad != 0


def main(a):
    if a[:1] == ["--selftest"]:
        return 1 if selftest() else 0
    files = [(MATRIX, "matrix", FLOOR_MATRIX), (CORE, "core", FLOOR_CORE)]
    if a[:1] == ["--file"] and len(a) == 4 and a[2] == "--kind":
        files = [(a[1], a[3], 0)]
    elif a:
        print("usage: check_matrix_arm_bounds.py [--file PATH --kind matrix|core] | --selftest")
        return 2
    rc = 0
    for path, kind, floor in files:
        try:
            r = check(open(path, errors="replace").read(), kind)
        except OSError as ex:
            print("arm-bound census: CANNOT READ %s: %s" % (path, ex))
            return 2
        if r is None:
            print("arm-bound census: CANNOT READ: no arm dispatch in %s" % path)
            return 2
        seen, bad = r
        print("arm-bound census: %s: %d suite/checker commands read, %d unbounded" % (os.path.basename(path), seen, len(bad)))
        if seen < floor:
            print("FLOOR: %d commands read, below the floor of %d: the pattern stopped seeing the arms" % (seen, floor))
            rc = 1
        for n, c in bad:
            print("  UNBOUNDED %s:%d: %s" % (os.path.basename(path), n, c))
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

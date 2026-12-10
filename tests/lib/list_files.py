"""tests/lib/list_files.py -- the python side of tests/lib/list_files.sh: the
ONE lister for a check whose population is "the files of this tree matching
X" (r181 POP-6 / gitfree3 R-1).  Read list_files.sh's header for WHY and the
rule; in short: git (tracked + untracked-not-ignored) only when ROOT is the TOP
of a git work tree, else os.walk with one prune set; a mandatory FLOOR.

    sys.path.insert(0, os.path.join(<tests dir>, "lib")); import list_files
    files = list_files.list_files(root, floor, r"^src/.*\\.[ch]$")

Raises SystemExit(1) with a `list_files:` message below the floor.
"""
import os
import re
import subprocess
import sys

PRUNE_DIRS = (".git", "worktrees")


def _prune(name):
    return name in PRUNE_DIRS or name.startswith("build")


def _git_top(root):
    r = subprocess.run(["git", "-C", root, "rev-parse", "--show-toplevel"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return r.stdout.strip()


def list_files(root, floor, ere):
    root = os.path.abspath(root)
    rx = re.compile(ere)
    top = _git_top(root)
    out = None
    if top and os.path.realpath(top) == os.path.realpath(root):
        r = subprocess.run(["git", "-C", root, "ls-files", "-co",
                            "--exclude-standard"], capture_output=True, text=True)
        if r.returncode == 0:
            out = [x for x in r.stdout.splitlines() if x]
    if out is None:
        out = []
        for d, dirs, fs in os.walk(root):
            dirs[:] = [x for x in dirs if not _prune(x)]
            for f in fs:
                out.append(os.path.relpath(os.path.join(d, f), root))
    out = sorted(x for x in out if rx.search(x))
    if len(out) < floor:
        sys.stderr.write("list_files: %d path(s) match /%s/ under %s, below the "
                         "floor %d (a short or empty listing, not drift)\n"
                         % (len(out), ere, root, floor))
        raise SystemExit(1)
    return out

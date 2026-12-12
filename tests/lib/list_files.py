"""tests/lib/list_files.py -- the python side of tests/lib/list_files.sh: the
ONE lister for a check whose population is "the files of this tree matching
X" (r181 POP-6 / gitfree3 R-1).  Read list_files.sh's header for WHY and the
rule; in short: git (tracked + untracked-not-ignored) only when ROOT is the TOP
of a git work tree, else os.walk with one prune set; a mandatory FLOOR.

    sys.path.insert(0, os.path.join(<tests dir>, "lib")); import list_files
    files = list_files.list_files(root, floor, r"^src/.*\\.[ch]$")

Raises SystemExit(1) with a `list_files:` message below the floor.

EXACT POPULATION PINS (D209 item 4): the floor only catches a short or empty
listing.  Every check that walks files states the EXACT count it expects, and
the counts live in ONE hand-maintained table, tests/lib/populations.tsv (one
row per walked population: name, the walk in words, the count).  A lost file
turns the check red; an added one is one deliberate row edit.  The table is
never derived from a walk (a count read from the walk it checks is vacuous).

    files = list_files.list_files(root, floor, ere, pop="src_ch")
    list_files.pin("src_c", len(my_own_walk))        # a check's own walk

Both raise SystemExit(1) naming the population, the count seen and the count
pinned; an unknown population name is also a failure.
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


def _table():
    t = {}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "populations.tsv")
    with open(path) as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            name, _words, count = line.rstrip("\n").split("\t")
            t[name] = int(count)
    return t


def mismatch(name, got):
    """The failure message when `got` is not the pinned count of population `name`, else None."""
    t = _table()
    if name not in t:
        return "population pin: no population named %s in tests/lib/populations.tsv" % name
    if got != t[name]:
        return ("population pin: %s: walked %d, pinned %d in tests/lib/populations.tsv "
                "(a lost or new file: edit that row in the same change)" % (name, got, t[name]))
    return None


def pin(name, got):
    """Fail (SystemExit 1) unless the population walked is exactly the pinned count."""
    m = mismatch(name, got)
    if m:
        sys.stderr.write(m + "\n")
        raise SystemExit(1)


def list_files(root, floor, ere, pop=None):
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
    if pop is not None:
        pin(pop, len(out))
    return out

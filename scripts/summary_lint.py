#!/usr/bin/env python3
"""summary_lint.py -- the summary tier's lint (docs/summary/; lane sumtier, owner 2026-12-15).

The summary tier is ONE directory of tight, referential topic summaries the manager reads in full at wake
(docs/summary/CLAUDE.md). A summary names the commit it was checked against and cites its sources by ANCHOR;
this lint keeps the references honest and says which summaries the tree has moved under.

Usage:
  summary_lint.py [--root DIR] [--today YYYY-MM-DD]          the check: RED lines, then DRIFT warnings; exit 1 on any RED
  summary_lint.py --drift [--root DIR] [--today YYYY-MM-DD]  only the warnings, one line per drifting summary (and one
                                                             for FRESH.md), for the heartbeat (scripts/gestalt); exit 0
  summary_lint.py --staged [--root DIR]                      the same check on the INDEX (what a commit would record),
                                                             never the working files: scripts/hooks/pre-commit
  summary_lint.py --selftest                                 the planted fixtures (tests/doc_lint/fixtures/summary_lint/)

FILES (docs/summary/): every `*.md` except CLAUDE.md, NOTES.md, INDEX.md and FRESH.md is a SUMMARY.
  A summary: line 1 `# <title>`; within its first 3 lines `verified: <40-hex sha> <YYYY-MM-DD>` (the commit whose
  sources it was checked against; it must be a commit of this repository).
  INDEX.md: one `- [<title>](<file>.md) — <hook>` line per summary; every summary listed, every line names a file.
  FRESH.md: rolling timestamped entries `- YYYY-MM-DD HH:MM — <text>`; any other `- ` line is malformed.

REFERENCES (found anywhere in a summary or a FRESH entry; a line may carry none):
  [TAG]          a plan row (docs/dev/plan.md or plan_completed.md, via scripts/entry: the ONE plan parser),
                 else a REFERENCES.md key (`### [KEY]`). An all-caps bracket that resolves to neither is RED.
  D123, D123.a2, D123 add. 2
                 a decisions.md entry (`## D123 —`); its text is every line it owns (its `## D123` extent and every
                 `### D123 ...` block, wherever it sits). The addendum forms must exist (owner table or heading);
                 drift compares the WHOLE entry for a plain `D123`, and only the cited addendum for an addendum form.
  PATH, PATH §N  a repository path whose first component is a top-level entry of the tree (or a root *.md);
                 `§N` (a `¶` suffix is ignored) names the heading whose text starts with N (`## 4.`, `### 6.3.4 `, `## §4`).
  r231           a review, docs/dev/reviews/*-r231-*.md.

CODE SPANS AND FENCES: a reference inside a `code span` or a fenced block is NOT a reference (a summary may quote
  a hypothetical tag, a path pattern or an example); only prose is scanned.

RED (exit 1): a reference that does not resolve; a summary without a valid `verified:` header, or whose verified
  sha is not a commit that is an ANCESTOR of HEAD (a side-branch sha makes `sha..HEAD` unrelated history); an INDEX gap or
  dangling line; a malformed FRESH line; a summary over PER_CAP bytes; summaries + INDEX over TOTAL_CAP; FRESH over
  FRESH_CAP.
NO HISTORY (the root is not the top of a git checkout: a release tarball, a mech plant tree): the sha checks and
  drift are not run, and one SKIP line says so; everything else is checked.
DRIFT (warning, never red): a reference whose source moved after the summary's verified commit. For an ANCHOR in a
  tracker (a plan tag, a D entry, a § section, a REFERENCES key) the anchor's TEXT at the verified commit is
  compared with the working tree (whitespace-normalised: a reflow or a doubled space is not drift), so daily churn
  elsewhere in a big tracker does not stale every summary; a `D<n> add. <k>` cite compares ONLY that addendum's
  text, and a `PATH §N` cite only that section. What an addendum IS comes from scripts/doc_census.py (the one
  addendum census: its extent runs to the next addendum or `## ` heading, sub-headings included), run on the
  decisions file and rulings of each side. A cited part that cannot be located on either side is REPORTED
  (`... (not located ...)`), never passed over. A plain `D<n>` or `PATH` cite is the whole item. For a
  plain path (a file or a directory) any commit touching it after the verified commit, or an uncommitted change,
  is drift (the owner's rule: "references older than the summary"). A FRESH entry older than FRESH_DAYS is drift:
  promote it into a summary or delete it.

Every run ends `summary_lint: DONE rc=N`. Run with `python3 -I` (stdlib + scripts/entry, loaded in-process).
"""
import datetime
import fnmatch
import glob
import importlib.machinery
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SUMDIR = "docs/summary"
NOT_SUMMARIES = ("CLAUDE.md", "NOTES.md", "INDEX.md", "FRESH.md")
PER_CAP = 4096            # one summary (owner 2026-12-15: "tight and referential")
TOTAL_CAP = 40 * 1024     # every summary + INDEX.md (FRESH.md excluded): what the manager reads at wake
FRESH_CAP = 16 * 1024     # FRESH.md on its own
FRESH_DAYS = 21           # a FRESH entry older than this is promoted or deleted ("a few working weeks")
DECISIONS = "docs/dev/decisions.md"
OWNERS = "docs/dev/doc_index/decisions_owners.tsv"
RULINGS = "docs/dev/doc_index/decisions_owner_rulings.tsv"
REFS_MD = "REFERENCES.md"

VERIFIED = re.compile(r"^verified: ([0-9a-f]{40}) (\d{4}-\d{2}-\d{2})\s*$")
INDEX_LINE = re.compile(r"^- \[[^\]]+\]\(([^)\s]+\.md)\) — \S")
FRESH_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) — \S")
TAG_REF = re.compile(r"\[([A-Z][A-Z0-9]*(?:[-_.][A-Z0-9]+)*)\](?!\()")
D_REF = re.compile(r"(?<![A-Za-z0-9_/.-])D(\d+)(?:\.a(\d+)|\s+add(?:endum|\.)\s*(\d+))?(?![A-Za-z0-9])")
R_REF = re.compile(r"(?<![A-Za-z0-9_/.-])r(\d{2,4})(?![A-Za-z0-9])")
PATH_TOK = re.compile(r"(?<![A-Za-z0-9_./-])((?:[A-Za-z0-9_][A-Za-z0-9_.+-]*/)+[A-Za-z0-9_.+-]*|[A-Z][A-Za-z0-9_-]*\.md)"
                      r"(?:\s+§\s?([0-9A-Za-z][0-9A-Za-z.]*?))?(?=[\s,;:)`'\"¶]|\.(?:\s|$)|$)")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
D_HEAD = re.compile(r"^(#{2,3})\s+D(\d+)\b")


def load_script(fname):
    """A sibling script as a module (scripts/entry has no .py suffix)."""
    name = "pcrec_" + fname.split(".")[0]
    loader = importlib.machinery.SourceFileLoader(name, os.path.join(HERE, fname))
    spec = importlib.util.spec_from_loader(name, loader)
    mod = importlib.util.module_from_spec(spec)
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    loader.exec_module(mod)
    return mod


def load_entry():
    """scripts/entry: the ONE plan parser."""
    return load_script("entry")


class Tree:
    """File text at a revision (None = the working tree), cached; plan rows through scripts/entry."""

    def __init__(self, root, entry, now=None):
        """NOW: None = the working tree is 'now'; else a tree object (--staged: the index, written out)."""
        self.root, self.entry, self.now = root, entry, now
        self._text, self._ctx, self._changed = {}, {}, {}
        self._status = None
        self._adds, self._census = {}, None

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root] + list(args), capture_output=True, text=True, encoding="utf-8",
                              errors="replace")

    def read(self, path, rev=None):
        rev = rev or self.now
        k = (rev, path)
        if k not in self._text:
            if rev is None:
                try:
                    with open(os.path.join(self.root, path), encoding="utf-8", errors="replace") as fh:
                        self._text[k] = fh.read()
                except OSError:
                    self._text[k] = None
            else:
                r = self.git("show", "%s:%s" % (rev, path))
                self._text[k] = r.stdout if r.returncode == 0 else None
        return self._text[k]

    def has_history(self):
        """ROOT is the top of a git checkout; a `git archive` tree (a release tarball, a mech plant tree) is not. Asked of
        the file system, not of git: a git that FAILS on a checkout must turn the sha checks red, never skip them."""
        return os.path.exists(os.path.join(self.root, ".git"))

    def is_commit(self, sha):
        return self.git("cat-file", "-e", sha + "^{commit}").returncode == 0

    def is_ancestor(self, sha):
        heads = ["HEAD"] + (["MERGE_HEAD"] if self.now else [])  # a resolved merge's commit brings its side's shas
        return any(self.git("merge-base", "--is-ancestor", sha, h).returncode == 0 for h in heads)

    def kind(self, path):
        """"blob", "tree" or None."""
        path = path.rstrip("/")
        if self.now is None:
            p = os.path.join(self.root, path)
            return "tree" if os.path.isdir(p) else "blob" if os.path.exists(p) else None
        r = self.git("cat-file", "-t", "%s:%s" % (self.now, path))
        return r.stdout.strip() if r.returncode == 0 else None

    def listdir(self, path):
        """The names in directory PATH ('' = the top), empty when there is none."""
        if self.now is None:
            p = os.path.join(self.root, path)
            return os.listdir(p) if os.path.isdir(p) else []
        r = self.git("ls-tree", "--name-only", "%s:%s" % (self.now, path))
        return r.stdout.splitlines() if r.returncode == 0 else []

    def plan_row(self, tag, rev=None):
        """The row's own text (its head and its own attribute/charter lines; a child row is its own anchor, so a
        child's churn does not move its parent), or None."""
        rev = rev or self.now
        if rev not in self._ctx:
            self._ctx[rev] = self.entry.Ctx(self.root, self.entry.doc_profiles.PROFILES, rev)
        ctx = self._ctx[rev]
        for p in ctx.profiles:
            if p["name"] not in ("plan", "completed"):
                continue
            its = ctx.items(p) or []
            hits = [i for i in its if i.id == tag]
            if hits:
                return "\n".join([hits[0].head] + hits[0].own)
        return None

    def addendum(self, n, a, rev=None):
        """The text of D<n>'s addendum <a> at REV as scripts/doc_census.py bounds it, or None when the census finds
        no such addendum there."""
        rev = rev or self.now
        if rev not in self._adds:
            text = self.read(DECISIONS, rev)
            found = {}
            if text is not None:
                if self._census is None:
                    self._census = load_script("doc_census.py")
                tsv = [ln.split("\t") for ln in (self.read(RULINGS, rev) or "").split("\n")
                       if ln and not ln.startswith("#")]
                lines = text.split("\n")
                rows = self._census.derive(lines, [dict(zip(tsv[0], r)) for r in tsv[1:]], "-")[1]
                for row in rows:
                    found[row["new_id"]] = "\n".join(lines[int(row["old_line"]) - 1:int(row["old_end"])])
            self._adds[rev] = found
        return self._adds[rev].get("D%s.a%s" % (n, a))

    def changed_since(self, rev):
        """Paths touched by a commit in rev..HEAD, plus uncommitted changes (the working tree is 'now')."""
        if rev not in self._changed:
            r = self.git("log", "--format=", "--name-only", "%s..HEAD" % rev)
            s = {ln.strip() for ln in r.stdout.splitlines() if ln.strip()}
            if self._status is None and self.now:
                st = self.git("diff", "--cached", "--name-only")
                self._status = {ln.strip() for ln in st.stdout.splitlines() if ln.strip()}
            elif self._status is None:
                st = self.git("status", "--porcelain", "--untracked-files=no")
                self._status = {ln[3:].split(" -> ")[-1].strip() for ln in st.stdout.splitlines() if len(ln) > 3}
            self._changed[rev] = s | self._status
        return self._changed[rev]


def d_entry(text, n):
    """Every line decisions.md assigns to D<n>: its `## Dn` extent and its `### Dn ...` blocks; None if absent."""
    if text is None:
        return None
    owner, out, found = None, [], False
    for ln in text.split("\n"):
        m = D_HEAD.match(ln)
        if m:
            if m.group(1) == "##" or m.group(2) != owner:
                owner = m.group(2)
            if m.group(1) == "##" and m.group(2) == str(n):
                found = True
        elif ln.startswith("## "):
            owner = None
        if owner == str(n):
            out.append(ln)
    return "\n".join(out) if found else None


def norm(s):
    """Whitespace-normalised text for drift comparison (None stays None)."""
    return None if s is None else " ".join(s.split())


def strip_code(lines):
    """LINES with fenced blocks and `code spans` blanked (line count kept, so reported line numbers stay true)."""
    out, fence = [], False
    for ln in lines:
        if ln.lstrip().startswith("```"):
            fence = not fence
            out.append("")
        elif fence:
            out.append("")
        else:
            out.append(re.sub(r"`[^`]*`", " ", ln))
    return out


def d_addendum_exists(tree, n, a):
    owners = tree.read(OWNERS) or ""
    if re.search(r"\tD%s\.a%s\t" % (n, a), owners):
        return True
    text = tree.read(DECISIONS) or ""
    return re.search(r"^### D%s addendum %s\b" % (n, a), text, re.M) is not None


def md_section(text, key):
    """The text of the heading whose title starts with KEY (`4`, `6.3.4`, `§4`, `[Tro19]`) to the next heading of
    the same or a higher level, fenced code skipped; None if absent."""
    if text is None:
        return None
    lines, fence, start, level = text.split("\n"), False, None, 0
    pat = re.compile(r"^§?\s*" + re.escape(key) + r"(?:[.\s:—)]|$)")
    for i, ln in enumerate(lines):
        if ln.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        m = HEADING.match(ln)
        if not m:
            continue
        lv = len(m.group(1))
        if start is not None and lv <= level:
            return "\n".join(lines[start:i])
        if start is None and pat.match(m.group(2).strip()):
            start, level = i, lv
    return "\n".join(lines[start:]) if start is not None else None


class Ref:
    def __init__(self, kind, key, path=None, sec=None, extra=None):
        self.kind, self.key, self.path, self.sec, self.extra = kind, key, path, sec, extra

    def label(self):
        return self.key


def find_refs(line, tops):
    """The references on one line (see the header). TOPS: the tree's top-level entry names."""
    refs = []
    for m in TAG_REF.finditer(line):
        refs.append(Ref("tag", "[%s]" % m.group(1), extra=m.group(1)))
    for m in D_REF.finditer(line):
        a = m.group(2) or m.group(3)
        refs.append(Ref("d", "D%s" % m.group(1) + (" add. %s" % a if a else ""), extra=(m.group(1), a)))
    for m in R_REF.finditer(line):
        refs.append(Ref("review", "r%s" % m.group(1), extra=m.group(1)))
    for m in PATH_TOK.finditer(line):
        p = m.group(1).rstrip(".")
        first = p.split("/")[0]
        if "/" in p and first not in tops:
            continue
        if "/" not in p and p not in tops:
            continue
        sec = m.group(2).rstrip(".") if m.group(2) else None
        refs.append(Ref("path", p + (" §" + sec if sec else ""), path=p, sec=sec))
    return refs


def resolve(tree, ref):
    """None when the reference resolves, else the RED reason."""
    if ref.kind == "tag":
        if tree.plan_row(ref.extra) is not None:
            ref.sub = "plan"
            return None
        if md_section(tree.read(REFS_MD), "[%s]" % ref.extra) is not None:
            ref.sub = "refs"
            return None
        return "no plan row and no REFERENCES.md key %s" % ref.key
    if ref.kind == "d":
        n, a = ref.extra
        if d_entry(tree.read(DECISIONS), n) is None:
            return "no decision D%s in %s" % (n, DECISIONS)
        if a and not d_addendum_exists(tree, n, a):
            return "D%s has no addendum %s" % (n, a)
        return None
    if ref.kind == "review":
        want = "*-r%s-*.md" % ref.extra
        hits = fnmatch.filter(tree.listdir("docs/dev/reviews"), want)
        if not hits:
            return "no review docs/dev/reviews/*-r%s-*.md" % ref.extra
        ref.path = "docs/dev/reviews/" + sorted(hits)[0]
        return None
    if not tree.kind(ref.path):
        return "no such path %s" % ref.path
    if ref.sec is not None:
        if tree.kind(ref.path) == "tree":
            return "§%s on a directory %s" % (ref.sec, ref.path)
        if md_section(tree.read(ref.path), ref.sec) is None:
            return "no section §%s in %s" % (ref.sec, ref.path)
    return None


def anchor_moved(then, now, rev):
    """Compare a cited PART at REV and now: False = unmoved, True = moved, a string = it cannot be located on a
    side, so it cannot be checked (reported as drift)."""
    if then is None or now is None:
        where = [w for w, t in (("at %s" % rev[:9], then), ("now", now)) if t is None]
        return "not located %s" % " or ".join(where)
    return norm(then) != norm(now)


def drifted(tree, ref, rev):
    """Truthy when the reference's source moved after REV (see the header and anchor_moved)."""
    if ref.kind == "tag" and getattr(ref, "sub", None) == "plan":
        return anchor_moved(tree.plan_row(ref.extra, rev), tree.plan_row(ref.extra), rev)
    if ref.kind == "tag":
        return anchor_moved(md_section(tree.read(REFS_MD, rev), ref.key), md_section(tree.read(REFS_MD), ref.key), rev)
    if ref.kind == "d":
        n, a = ref.extra
        if a:
            return anchor_moved(tree.addendum(n, a, rev), tree.addendum(n, a), rev)
        return anchor_moved(d_entry(tree.read(DECISIONS, rev), n), d_entry(tree.read(DECISIONS), n), rev)
    if ref.kind == "path" and ref.sec is not None:
        return anchor_moved(md_section(tree.read(ref.path, rev), ref.sec), md_section(tree.read(ref.path), ref.sec),
                            rev)
    p = ref.path.rstrip("/")
    ch = tree.changed_since(rev)
    return any(c == p or c.startswith(p + "/") for c in ch)


class Report:
    def __init__(self):
        self.red, self.drift, self.skip, self.checks = [], [], [], 0

    def check(self, ok, msg):
        self.checks += 1
        if not ok:
            self.red.append(msg)


def lint(root, today, entry=None, now=None):
    entry = entry or load_entry()
    tree = Tree(root, entry, now)
    rep = Report()
    if tree.kind(SUMDIR) != "tree":
        rep.check(False, "%s: no such directory" % SUMDIR)
        return rep
    tops = set(tree.listdir("")) - {".git"}
    names = sorted(f for f in tree.listdir(SUMDIR) if f.endswith(".md") and f not in NOT_SUMMARIES)
    rep.check(len(names) > 0, "%s: no summaries (a population of 0 is a broken sweep, not a clean tree)" % SUMDIR)
    total = 0
    history = tree.has_history()
    if not history:
        rep.skip.append("%s is not a git checkout: the verified sha of %d summaries (a commit, an ancestor of HEAD) and "
                        "every drift comparison were NOT checked" % (root, len(names)))

    def refs_of(rel, lines, start=0):
        out = []
        for i, ln in enumerate(strip_code(lines)[start:], start + 1):
            for r in find_refs(ln, tops):
                why = resolve(tree, r)
                rep.check(why is None, "%s:%d: broken reference %s: %s" % (rel, i, r.key, why))
                if why is None:
                    out.append(r)
        return out

    for name in names:
        rel = "%s/%s" % (SUMDIR, name)
        text = tree.read(rel) or ""
        size = len(text.encode("utf-8"))
        total += size
        rep.check(size <= PER_CAP, "%s: %d bytes, over the per-summary cap %d" % (rel, size, PER_CAP))
        lines = text.split("\n")
        rep.check(lines[0].startswith("# "), "%s:1: no `# title` first line" % rel)
        ver = [(i, VERIFIED.match(ln)) for i, ln in enumerate(lines[:3]) if VERIFIED.match(ln)]
        sha = None
        if not ver:
            rep.check(False, "%s: no `verified: <40-hex sha> <YYYY-MM-DD>` header in its first 3 lines" % rel)
        else:
            sha, day = ver[0][1].group(1), ver[0][1].group(2)
            ok_day = True
            try:
                datetime.date.fromisoformat(day)
            except ValueError:
                ok_day = False
            rep.check(ok_day, "%s: verified date %s is not a date" % (rel, day))
            is_c = history and tree.is_commit(sha)
            if history:
                rep.check(is_c, "%s: verified sha %s is not a commit of this repository" % (rel, sha[:12]))
            if not is_c:
                sha = None
            else:
                anc = tree.is_ancestor(sha)
                rep.check(anc, "%s: verified sha %s is a commit but not an ancestor of HEAD" % (rel, sha[:12]))
                if not anc:
                    sha = None
        body = [ln if not VERIFIED.match(ln) else "" for ln in lines]
        refs = refs_of(rel, body)
        if sha:
            moved, seen = [], set()
            for r in refs:
                if r.key in seen:
                    continue
                seen.add(r.key)
                m = drifted(tree, r, sha)
                if m:
                    moved.append(r.key + (" (%s)" % m if isinstance(m, str) else ""))
            if moved:
                rep.drift.append("drift: %s (verified %s %s): %s" % (rel, sha[:9], day, ", ".join(moved)))

    idx_rel = "%s/INDEX.md" % SUMDIR
    idx = tree.read(idx_rel)
    rep.check(idx is not None, "%s: missing" % idx_rel)
    if idx is not None:
        total += len(idx.encode("utf-8"))
        listed = []
        for i, ln in enumerate(idx.split("\n"), 1):
            if ln.startswith("- "):
                m = INDEX_LINE.match(ln)
                rep.check(m is not None, "%s:%d: not `- [title](file.md) — hook`" % (idx_rel, i))
                if m:
                    listed.append(m.group(1))
                    rep.check(m.group(1) in names, "%s:%d: names %s, which is not a summary here" % (idx_rel, i, m.group(1)))
        for n in names:
            rep.check(n in listed, "%s: %s has no INDEX.md line" % (idx_rel, n))
    rep.check(total <= TOTAL_CAP, "%s: summaries + INDEX.md are %d bytes, over the total budget %d" % (SUMDIR, total, TOTAL_CAP))

    fr_rel = "%s/FRESH.md" % SUMDIR
    fr = tree.read(fr_rel)
    rep.check(fr is not None, "%s: missing" % fr_rel)
    if fr is not None:
        size = len(fr.encode("utf-8"))
        rep.check(size <= FRESH_CAP, "%s: %d bytes, over its cap %d" % (fr_rel, size, FRESH_CAP))
        flines = fr.split("\n")
        refs_of(fr_rel, flines)
        old = []
        for i, ln in enumerate(flines, 1):
            if not ln.startswith("- "):
                continue
            m = FRESH_LINE.match(ln)
            rep.check(m is not None, "%s:%d: not `- YYYY-MM-DD HH:MM — text`" % (fr_rel, i))
            if not m:
                continue
            try:
                d = datetime.date.fromisoformat(m.group(1))
            except ValueError:
                rep.check(False, "%s:%d: %s is not a date" % (fr_rel, i, m.group(1)))
                continue
            if (today - d).days > FRESH_DAYS:
                old.append(m.group(1) + " " + m.group(2))
        if old:
            rep.drift.append("drift: %s: %d entr%s older than %d days (oldest %s): promote into a summary or delete"
                             % (fr_rel, len(old), "y" if len(old) == 1 else "ies", FRESH_DAYS, min(old)))
    return rep


def run(argv, out, root=ROOT, entry=None):
    today, drift_only, staged, now = datetime.date.today(), False, False, None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--root":
            root, i = argv[i + 1], i + 1
        elif a == "--today":
            today, i = datetime.date.fromisoformat(argv[i + 1]), i + 1
        elif a == "--drift":
            drift_only = True
        elif a == "--staged":
            staged = True
        else:
            out.write(__doc__)
            out.write("summary_lint: DONE rc=2\n")
            return 2
        i += 1
    if staged:
        r = subprocess.run(["git", "-C", root, "write-tree"], capture_output=True, text=True)
        if r.returncode:
            out.write("RED: cannot write the index as a tree: %s\nsummary_lint: DONE rc=1\n" % r.stderr.strip())
            return 1
        now = r.stdout.strip()
    rep = lint(root, today, entry, now)
    nfresh = sum(1 for d in rep.drift if "/FRESH.md:" in d)
    nsum = len(rep.drift) - nfresh
    if drift_only:
        for r in rep.skip:
            out.write("SKIP: " + r + "\n")
        for d in rep.drift:
            out.write(d + "\n")
        if rep.red:
            out.write("red: %d problem(s): run scripts/summary_lint.py\n" % len(rep.red))
        out.write("summary_lint: drift %d summaries, %d fresh expired, %d red\n" % (nsum, nfresh, len(rep.red)))
        out.write("summary_lint: DONE rc=0\n")
        return 0
    for r in rep.skip:
        out.write("SKIP: " + r + "\n")
    for r in rep.red:
        out.write("RED: " + r + "\n")
    for d in rep.drift:
        out.write("WARNING " + d + "\n")
    rc = 1 if rep.red else 0
    out.write("summary_lint: checks passed %d, failed %d; drift %d summaries, %d fresh expired\n"
              % (rep.checks - len(rep.red), len(rep.red), nsum, nfresh))
    out.write("summary_lint: DONE rc=%d\n" % rc)
    return rc


# ---------------------------------------------------------------- selftest

FIXTURES = os.path.join(ROOT, "tests", "doc_lint", "fixtures", "summary_lint")
HOOK_FILES = ("summary_lint.py", "entry", "doc_profiles.py", "plan_lint.py", "pred_doc_lint.py", "doc_census.py",
              "hooks/pre-commit")  # what the pre-commit hook's summary block needs, copied into a fixture repo


def selftest():
    """The fixture tree (a mini repository: plan, decisions, a spec, two small files, two summaries, INDEX, FRESH)
    committed into a scratch git repo; each plant must turn RED naming its fault, each anchor change must drift ONLY
    the summary that cites it, and the unplanted tree must be green with no drift (the control)."""
    entry = load_entry()
    tmproot = os.environ.get("PCREC_TMPDIR") or "/var/tmp/pcrec-%s" % os.environ.get("USER", "user")
    os.makedirs(tmproot, exist_ok=True)
    base = tempfile.mkdtemp(prefix="summary_lint.", dir=tmproot)
    fails, n = [], 0
    today = datetime.date(2026, 12, 15)

    def sh(*args, cwd=None):
        r = subprocess.run(list(args), cwd=cwd, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError("%s: %s" % (" ".join(args), r.stderr))
        return r.stdout.strip()

    def git(repo, *args):
        return sh("git", "-C", repo, "-c", "user.name=selftest", "-c", "user.email=selftest@invalid",
                  "-c", "commit.gpgsign=false", *args)

    def fresh_repo(name):
        repo = os.path.join(base, name)
        shutil.copytree(FIXTURES, repo)
        git(repo, "init", "-q")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "c1", "--no-verify")
        c1 = git(repo, "rev-parse", "HEAD")
        for f in glob.glob(os.path.join(repo, SUMDIR, "*.md")):
            with open(f, encoding="utf-8") as fh:
                t = fh.read()
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(t.replace("@C1@", c1))
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "summaries verified at c1", "--no-verify")
        return repo

    def edit(repo, rel, old, new, commit=True):
        p = os.path.join(repo, rel)
        with open(p, encoding="utf-8") as fh:
            t = fh.read()
        if old not in t:
            raise RuntimeError("fixture edit: %r not in %s" % (old, rel))
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(t.replace(old, new, 1))
        if commit:
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "edit " + rel, "--no-verify")

    def lint_out(repo, *extra):
        buf = io.StringIO()
        rc = run(["--root", repo, "--today", today.isoformat()] + list(extra), buf, entry=entry)
        return rc, buf.getvalue()

    def expect(label, repo, rc_want, has=(), lacks=(), extra=()):
        nonlocal n
        n += 1
        rc, out = lint_out(repo, *extra)
        bad = [h for h in has if h not in out] + ["(unwanted) " + x for x in lacks if x in out]
        if rc != rc_want or bad:
            fails.append("%s: rc=%d want %d; %s\n%s" % (label, rc, rc_want, bad, out))
        else:
            print("ok: %s" % label)

    try:
        # control: the unplanted fixture is green and drift-free, and `--drift` says so in its trailer
        g = fresh_repo("green")
        expect("control: the fixture tree is green, no drift", g, 0,
               has=["failed 0; drift 0 summaries, 0 fresh expired"], lacks=["RED:", "WARNING"])
        expect("control: --drift prints only its trailer", g, 0,
               has=["summary_lint: drift 0 summaries, 0 fresh expired, 0 red"], lacks=["drift: docs"], extra=("--drift",))
        # the anchor refinement's control: churn ELSEWHERE in each tracker moves no summary
        edit(g, "docs/dev/plan.md", "an unrelated row", "an unrelated row, edited")
        edit(g, "docs/dev/plan.md", "a child row", "a child row, edited")
        edit(g, "docs/dev/decisions.md", "Unrelated body.", "Unrelated body, edited.")
        edit(g, "docs/spec/demo.md", "Other section text.", "Other section text, edited.")
        edit(g, "docs/notes/other.md", "other", "other, edited")
        expect("control: churn outside every anchor drifts nothing", g, 0, has=["drift 0 summaries"], lacks=["WARNING"])

        # RED plants, one fault each
        plants = [
            ("broken file reference", "docs/summary/beta.md", "docs/notes/small.md", "docs/notes/gone.md",
             "broken reference docs/notes/gone.md"),
            ("broken plan tag", "docs/summary/alpha.md", "[DEMO-ROW]", "[NO-SUCH-ROW]", "broken reference [NO-SUCH-ROW]"),
            ("broken decision number", "docs/summary/alpha.md", "D2 ", "D9 ", "broken reference D9"),
            ("broken addendum", "docs/summary/alpha.md", "D2 ", "D2 add. 7 ", "D2 has no addendum 7"),
            ("broken spec section", "docs/summary/alpha.md", "§2", "§9", "no section §9"),
            ("broken review number", "docs/summary/beta.md", "r12", "r99", "broken reference r99"),
            ("missing verified header", "docs/summary/beta.md", "verified: ", "checked: ", "no `verified:"),
            ("verified sha not a commit", "docs/summary/beta.md", "verified: ", "verified: " + "0" * 40 + " 2026-12-15\nx",
             "is not a commit"),
            ("summary missing from INDEX", "docs/summary/INDEX.md", "- [Beta](beta.md)", "- [Beta](gamma.md)",
             "beta.md has no INDEX.md line"),
            ("malformed FRESH entry", "docs/summary/FRESH.md", "- 2026-12-14 09:00 — ", "- 2026-12-14 — ",
             "not `- YYYY-MM-DD HH:MM"),
        ]
        # K225: a `git archive` tree has no history to ask, so the sha checks SKIP loudly; the rest still lints
        r = fresh_repo("nogit")
        os.rename(os.path.join(r, ".git"), os.path.join(base, "nogit.git"))
        expect("no .git: green, and says what it did not check", r, 0, has=["SKIP: ", "were NOT checked", "failed 0"])
        edit(r, "docs/summary/beta.md", "docs/notes/small.md", "docs/notes/gone.md", commit=False)
        expect("RED: no .git: a broken reference is still red", r, 1, has=["broken reference docs/notes/gone.md"])
        r = fresh_repo("gitfails")
        os.rename(os.path.join(r, ".git", "HEAD"), os.path.join(r, ".git", "HEAD.away"))
        expect("RED: a checkout git refuses is no archive tree", r, 1, has=["is not a commit"], lacks=["SKIP: "])
        # LINT-1: a sha that is a commit but not an ancestor of HEAD (a side-branch commit)
        r = fresh_repo("sidesha")
        side = git(r, "commit-tree", "HEAD^{tree}", "-m", "side")
        edit(r, "docs/summary/beta.md", git(r, "rev-parse", "HEAD~1"), side, commit=False)
        expect("RED: verified sha not an ancestor of HEAD", r, 1, has=["is a commit but not an ancestor of HEAD"],
               lacks=["is not a commit of", "WARNING drift: docs/summary/beta.md"])
        for i, (label, rel, old, new, want) in enumerate(plants):
            r = fresh_repo("plant%d" % i)
            edit(r, rel, old, new, commit=False)
            expect("RED: " + label, r, 1, has=[want])
        r = fresh_repo("dangling")
        with open(os.path.join(r, SUMDIR, "INDEX.md"), "a", encoding="utf-8") as fh:
            fh.write("- [Ghost](ghost.md) — names no file\n")
        expect("RED: dangling INDEX line", r, 1, has=["names ghost.md, which is not a summary"])
        r = fresh_repo("percap")
        with open(os.path.join(r, SUMDIR, "beta.md"), "a", encoding="utf-8") as fh:
            fh.write(("judgement line, no reference. " * 20 + "\n") * 8)
        expect("RED: one summary over the per-summary cap", r, 1, has=["over the per-summary cap"])
        r = fresh_repo("total")
        for k in range(12):
            with open(os.path.join(r, SUMDIR, "pad%02d.md" % k), "w", encoding="utf-8") as fh:
                fh.write("# Pad\nverified: %s 2026-12-15\n" % git(r, "rev-parse", "HEAD~1") + "x" * 3800 + "\n")
            with open(os.path.join(r, SUMDIR, "INDEX.md"), "a", encoding="utf-8") as fh:
                fh.write("- [Pad](pad%02d.md) — padding\n" % k)
        expect("RED: summaries over the total budget", r, 1, has=["over the total budget"], lacks=["per-summary cap"])
        r = fresh_repo("nosum")
        for f in ("alpha.md", "beta.md", "gamma.md"):
            os.remove(os.path.join(r, SUMDIR, f))
        edit(r, "docs/summary/INDEX.md", "- [Alpha](alpha.md) — the demo row and its decision\n", "", commit=False)
        edit(r, "docs/summary/INDEX.md", "- [Beta](beta.md) — the review and the small file\n", "", commit=False)
        edit(r, "docs/summary/INDEX.md", "- [Gamma](gamma.md) — one addendum cite, code spans, reflow\n", "", commit=False)
        expect("RED: an empty summary population", r, 1, has=["no summaries"])

        # DRIFT plants: each anchor kind moved after the verified commit drifts the summary that cites it, exit 0
        drifts = [
            ("plan row text", "docs/dev/plan.md", "the demo row", "the demo row, changed", "alpha.md", "[DEMO-ROW]"),
            ("decision entry text", "docs/dev/decisions.md", "Demo decision body.", "Demo decision body, changed.",
             "alpha.md", "D2"),
            ("decision addendum elsewhere", "docs/dev/decisions.md", "Late addendum body.", "Late addendum, changed.",
             "alpha.md", "D2"),
            ("spec section text", "docs/spec/demo.md", "Section two text.", "Section two text, changed.", "alpha.md",
             "docs/spec/demo.md §2"),
            ("small file (file-time rule)", "docs/notes/small.md", "small", "small, changed", "beta.md",
             "docs/notes/small.md"),
            ("a file under a cited directory", "docs/notes/sub/inner.md", "inner", "inner, changed", "beta.md",
             "docs/notes/sub/"),
        ]
        for i, (label, rel, old, new, summ, key) in enumerate(drifts):
            r = fresh_repo("drift%d" % i)
            edit(r, rel, old, new)
            other = "beta.md" if summ == "alpha.md" else "alpha.md"
            expect("DRIFT: " + label, r, 0, has=["drift: docs/summary/%s" % summ, key],
                   lacks=["RED:", "drift: docs/summary/%s" % other], extra=("--drift",))
        # LINT-6: a `D<n> add. <k>` cite compares only that addendum (gamma cites D2 add. 1 and no plain D2)
        for k, (label, old, new, who, notwho) in enumerate([
                ("the D2 main body (gamma cites only add. 1)", "Demo decision body.", "Demo decision body, changed.",
                 ["alpha.md"], ["gamma.md", "beta.md"]),
                ("D2 addendum 2 (gamma cites add. 1)", "Second addendum body.", "Second addendum, changed.",
                 ["alpha.md"], ["gamma.md", "beta.md"]),
                ("D2 addendum 1 itself", "Late addendum body.", "Late addendum, changed.",
                 ["alpha.md", "gamma.md"], ["beta.md"])]):
            r = fresh_repo("add%d" % k)
            edit(r, "docs/dev/decisions.md", old, new)
            expect("DRIFT scope: " + label, r, 0,
                   has=["drift: docs/summary/%s" % w for w in who],
                   lacks=["drift: docs/summary/%s" % w for w in notwho] + ["RED:"], extra=("--drift",))
        # the census bounds an addendum: a sub-heading inside it does not cut it short
        r = fresh_repo("subhead")
        edit(r, "docs/dev/decisions.md", "Sub-heading body.", "Sub-heading body, changed.")
        expect("DRIFT: a cited addendum moved below its own sub-heading", r, 0,
               has=["drift: docs/summary/gamma.md", "D2 add. 1"], lacks=["not located", "RED:"], extra=("--drift",))
        # a cited part that cannot be located is reported, never passed over
        for k, (label, rel, old, new, key) in enumerate([
                ("an addendum", "docs/dev/decisions.md", "Unrelated body.",
                 "Unrelated body.\n\n### D2 addendum 3 — 2026-12-05 — new\n\nThird.", "D2 add. 3"),
                ("a section", "docs/spec/demo.md", "Three text.", "Three text.\n\n## 9. New\n\nNine.",
                 "docs/spec/demo.md §9")]):
            r = fresh_repo("unloc%d" % k)
            edit(r, rel, old, new)
            with open(os.path.join(r, SUMDIR, "gamma.md"), "a", encoding="utf-8") as fh:
                fh.write("A late cite: %s.\n" % key)
            expect("DRIFT: %s that did not exist at the verified commit is reported" % label, r, 0,
                   has=["drift: docs/summary/gamma.md", "%s (not located at " % key], lacks=["RED:"],
                   extra=("--drift",))
        # LINT-5: a whitespace-only change to an anchor is not drift (a reflow, a doubled space); a real one still is
        for k, (label, rel, old, new) in enumerate([
                ("a plan row", "docs/dev/plan.md", "the demo row", "the   demo  row"),
                ("a decision addendum", "docs/dev/decisions.md", "Late addendum body.", "Late   addendum\nbody."),
                ("a spec section", "docs/spec/demo.md", "Three text.", "Three   text.")]):
            r = fresh_repo("ws%d" % k)
            edit(r, rel, old, new)
            expect("DRIFT control: whitespace-only change to " + label + " is not drift", r, 0,
                   has=["drift 0 summaries"], lacks=["WARNING", "RED:"])
        r = fresh_repo("uncommitted")
        edit(r, "docs/notes/small.md", "small", "small, uncommitted", commit=False)
        expect("DRIFT: an uncommitted change counts", r, 0, has=["drift: docs/summary/beta.md", "docs/notes/small.md"],
               extra=("--drift",))
        r = fresh_repo("fresh-old")
        edit(r, "docs/summary/FRESH.md", "- 2026-12-14 09:00", "- 2026-11-23 09:00")
        expect("DRIFT: a FRESH entry 22 days old", r, 0, has=["1 entry older than 21 days (oldest 2026-11-23 09:00)"],
               extra=("--drift",))
        # --staged judges the index, never the working file, both ways
        r = fresh_repo("staged-red")
        edit(r, "docs/summary/alpha.md", "[DEMO-ROW]", "[NO-SUCH-ROW]", commit=False)
        git(r, "add", "-A")
        edit(r, "docs/summary/alpha.md", "[NO-SUCH-ROW]", "[DEMO-ROW]", commit=False)
        expect("RED: --staged judges a broken index under a clean working file", r, 1,
               has=["broken reference [NO-SUCH-ROW]"], extra=("--staged",))
        expect("control: the working file itself is green", r, 0, has=["failed 0"])
        r = fresh_repo("staged-green")
        edit(r, "docs/summary/alpha.md", "[DEMO-ROW]", "[NO-SUCH-ROW]", commit=False)
        expect("control: --staged ignores an unstaged break", r, 0, has=["failed 0"], extra=("--staged",))
        # the pre-commit hook: runs the check only when docs/summary/ is staged, and blocks on a RED
        r = fresh_repo("hook")
        os.makedirs(os.path.join(r, "scripts", "hooks"))
        for f in HOOK_FILES:
            shutil.copy(os.path.join(HERE, f), os.path.join(r, "scripts", f))

        def hook(label, rc_want, has=(), lacks=()):
            nonlocal n
            n += 1
            p = subprocess.run(["bash", "scripts/hooks/pre-commit"], cwd=r, capture_output=True, text=True, timeout=60)
            out = p.stdout + p.stderr
            bad = [h for h in has if h not in out] + ["(unwanted) " + x for x in lacks if x in out]
            if p.returncode != rc_want or bad:
                fails.append("%s: rc=%d want %d; %s\n%s" % (label, p.returncode, rc_want, bad, out))
            else:
                print("ok: %s" % label)

        edit(r, "docs/summary/beta.md", "r12", "r99", commit=False)
        git(r, "add", "docs/summary/beta.md")
        hook("hook: a staged broken summary blocks the commit", 1, has=["broken reference r99", "commit blocked"])
        git(r, "reset", "-q")
        edit(r, "docs/notes/other.md", "other", "other, staged", commit=False)
        git(r, "add", "docs/notes/other.md")
        hook("hook: nothing under docs/summary/ staged runs no summary lint", 0, lacks=["summary_lint"])
        git(r, "rm", "-q", "-f", "docs/summary/beta.md")
        hook("hook: a staged summary DELETION runs it (dangling INDEX line)", 1, has=["names beta.md"])
        r = fresh_repo("hookmv")
        os.makedirs(os.path.join(r, "scripts", "hooks"))
        for f in HOOK_FILES:
            shutil.copy(os.path.join(HERE, f), os.path.join(r, "scripts", f))
        git(r, "mv", "docs/summary/beta.md", "docs/notes/moved.md")
        hook("hook: a summary RENAMED out of docs/summary/ runs it", 1, has=["names beta.md"])

        # --staged reads the index through every accessor, not the working files (r267 CHECKS-4)
        def restore(repo, rel):
            git(repo, "restore", "--source=HEAD", "--worktree", "--", rel)

        r = fresh_repo("staged-row")
        edit(r, "docs/dev/plan.md", "[DEMO-ROW]", "[GONE-ROW]", commit=False)
        git(r, "add", "-A")
        restore(r, "docs/dev/plan.md")
        expect("RED: --staged sees a staged plan-row removal under a clean working file", r, 1,
               has=["broken reference [DEMO-ROW]"], extra=("--staged",))
        r = fresh_repo("staged-path")
        git(r, "rm", "-q", "--cached", "docs/notes/small.md")
        expect("RED: --staged sees a staged path deletion, the file still on disk", r, 1,
               has=["no such path docs/notes/small.md"], extra=("--staged",))
        r = fresh_repo("staged-review")
        git(r, "rm", "-q", "--cached", "docs/dev/reviews/2026-12-01-r12-demo.md")
        expect("RED: --staged sees a staged review deletion, the file still on disk", r, 1,
               has=["broken reference r12"], extra=("--staged",))
        r = fresh_repo("staged-drift")
        edit(r, "docs/notes/small.md", "small", "small, staged", commit=False)
        git(r, "add", "-A")
        restore(r, "docs/notes/small.md")
        expect("DRIFT: --staged sees a staged-only source change", r, 0,
               has=["drift: docs/summary/beta.md", "docs/notes/small.md"], extra=("--staged",))
        r = fresh_repo("unstaged-drift")
        edit(r, "docs/notes/small.md", "small", "small, unstaged", commit=False)
        expect("DRIFT control: --staged ignores an unstaged source change", r, 0, has=["drift 0 summaries"],
               lacks=["WARNING"], extra=("--staged",))
        # a resolved, not yet committed merge: a summary verified at the other side's commit is an ancestor
        r = fresh_repo("merge")
        main = git(r, "rev-parse", "--abbrev-ref", "HEAD")
        git(r, "checkout", "-q", "-b", "side")
        edit(r, "docs/notes/other.md", "other", "other, on the side")
        side = git(r, "rev-parse", "HEAD")
        edit(r, "docs/summary/beta.md", git(r, "rev-parse", "HEAD~2"), side)
        git(r, "checkout", "-q", main)
        edit(r, "docs/notes/sub/inner.md", "inner", "inner, on main")
        git(r, "merge", "-q", "--no-ff", "--no-commit", "side")
        expect("control: --staged accepts a resolved merge's verified sha", r, 0, has=["failed 0"],
               lacks=["not an ancestor"], extra=("--staged",))
        # the hand rulings bound an addendum: D2 addendum 2 ruled one line long, so its body is outside it
        r = fresh_repo("rulings")
        os.makedirs(os.path.join(r, os.path.dirname(RULINGS)))
        with open(os.path.join(r, RULINGS), "w", encoding="utf-8") as fh:
            fh.write("host\told_label\towner\tnumber\told_end\ttitle\tdate\treason\n"
                     "D3\tD2 addendum 2 — 2026-12-04 — a second addendum, filed under D3\t-\t-\tlines:1\t-\t-\tfixture\n")
        git(r, "add", "-A")
        git(r, "commit", "-q", "-m", "rulings", "--no-verify")
        ruled = git(r, "rev-parse", "HEAD")
        edit(r, "docs/summary/gamma.md", git(r, "rev-parse", "HEAD~2"), ruled, commit=False)
        with open(os.path.join(r, SUMDIR, "gamma.md"), "a", encoding="utf-8") as fh:
            fh.write("The second: D2 add. 2.\n")
        git(r, "add", "-A")
        git(r, "commit", "-q", "-m", "cite add. 2", "--no-verify")
        edit(r, "docs/dev/decisions.md", "Second addendum body.", "Second addendum, changed.")
        expect("DRIFT scope: the rulings file bounds the cited addendum", r, 0,
               lacks=["drift: docs/summary/gamma.md", "not located", "RED:"], extra=("--drift",))
        r = fresh_repo("fresh-edge")
        edit(r, "docs/summary/FRESH.md", "- 2026-12-14 09:00", "- 2026-11-24 09:00")
        expect("DRIFT control: a FRESH entry 21 days old is not expired", r, 0, has=["0 fresh expired"],
               extra=("--drift",))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    for f in fails:
        print("FAIL: " + f)
    print("summary_lint selftest: %d cases, %d failed" % (n, len(fails)))
    print("summary_lint: DONE rc=%d" % (1 if fails else 0))
    return 1 if fails else 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    return run(sys.argv[1:], sys.stdout)


if __name__ == "__main__":
    sys.exit(main())

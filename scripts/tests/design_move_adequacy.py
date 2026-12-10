#!/usr/bin/env python3
"""design_move_adequacy.py -- the mutation drill for scripts/design_move (r182 ADEQ-5).

WHEN: you changed scripts/design_move or scripts/tests/design_move.test, or want to know whether the
self-test still guards the tool. Opt-in (about a minute, parallel); not part of make test.

WHAT: applies each single-clause mutant of scripts/design_move (a deleted refusal branch, a changed
exit code, a dropped history class, a removed rewrite form ...) to a scratch copy and runs
scripts/tests/design_move.test against it. A mutant is KILLED when the self-test fails (or times out).
Every mutant carries a class:
  MUST   the self-test has to kill it: the refusal gates (exit 1/2/3/4/5, dirty tree, collisions,
         byte-identical refusal, rehearsal) and the rewrite core. A surviving MUST mutant, or a mutant
         whose search text no longer matches the tool (NOMATCH), exits 1.
  <reason>  a survivor is allowed, with the one-line reason it is listed (an equivalent mutant, a
         form the self-test deliberately leaves, a diagnostic wording). A listed mutant that is now
         killed prints as "now killed" and is not an error: tighten the list.
Prints one line per mutant, the score, and `design_move_adequacy: DONE rc=N`.

USAGE  python3 -I scripts/tests/design_move_adequacy.py [-j N] [-k SUBSTRING]
"""
import argparse
import concurrent.futures
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
SUBJECT = os.path.join(SCRIPTS, "design_move")
SELFTEST = os.path.join(HERE, "design_move.test")
TMPDIR_SH = os.path.join(SCRIPTS, "tmpdir.sh")

MUST = None
E = "equivalent mutant: "

# (name, search text (exactly once), replacement, MUST | reason)
M = [
    # ---- decide(): exit codes
    ("decide: stop -> 9", '    if res["stop"]:\n        return 3', '    if res["stop"]:\n        return 9', MUST),
    ("decide: stop ignored", '    if res["stop"]:\n        return 3\n', '    if False:\n        return 3\n', MUST),
    ("decide: leftover ignored", '    if res["leftover"] or res["deadlinks"]:\n        return 2', '    if False:\n        return 2', MUST),
    ("decide: deadlinks ignored", 'if res["leftover"] or res["deadlinks"]:', 'if res["leftover"]:', MUST),
    ("decide: leftover ignored (deadlinks only)", 'if res["leftover"] or res["deadlinks"]:', 'if res["deadlinks"]:', MUST),
    ("decide: size ignored", '    if res["size"]:\n        return 5', '    if False:\n        return 5', MUST),
    ("decide: hand never refuses", '    if res["hand"]:\n        return 4\n    return 0', '    return 0', MUST),
    # ---- main(): the refusal gate and the apply path
    ("main: refusal removed", '    if rc in (1, 2, 3, 5) or (rc == 4 and not a.allow_hand):', '    if False:', MUST),
    ("main: hand w/o --allow-hand applies", '(rc == 4 and not a.allow_hand)', 'False', MUST),
    ("main: rc 2 applies", 'if rc in (1, 2, 3, 5) or', 'if rc in (1, 3, 5) or', MUST),
    ("main: rc 3 applies", 'if rc in (1, 2, 3, 5) or', 'if rc in (1, 2, 5) or', MUST),
    ("main: rc 5 applies", 'if rc in (1, 2, 3, 5) or', 'if rc in (1, 2, 3) or', MUST),
    ("main: rc 1 applies (rehearsal io)", 'if rc in (1, 2, 3, 5) or', 'if rc in (2, 3, 5) or', MUST),
    ("main: apply return 4 dropped", '    return 4 if res["hand"] else 0\n\n\nif __name__', '    return 0\n\n\nif __name__', MUST),
    ("main: post-apply verify failure ignored", '    if bad:\n        return 2\n    print("design_move: applied', '    if False:\n        return 2\n    print("design_move: applied', MUST),
    ("main: apply failure returns 0", '    if not apply_real(plan, res):\n        return 1', '    if not apply_real(plan, res):\n        return 0', MUST),
    ("main: dirty-tree check removed", 'if a.apply and git(root, "status", "--porcelain", "--untracked-files=no").strip():', 'if False:', MUST),
    ("main: dry-run message", 'print("design_move: DRY RUN (nothing written); --apply would exit %d" % rc)', 'print("design_move: dry")', MUST),
    ("main: dry-run returns 0", '        return rc\n    if rc in (1,', '        return 0\n    if rc in (1,', MUST),
    ("main: writability preflight removed", '        if unw:\n            sys.exit(', '        if False:\n            sys.exit(', MUST),
    ("main: MOVES.tsv writability not checked", '        if not writable(root, DESIGN + "/MOVES.tsv"):', '        if False:', E + "MOVES.tsv is writable in every drill; the file check is the same code as the texts check"),
    ("main: rehearsal skipped", '    if rc in (0, 4) and (a.apply or not a.no_rehearse):', '    if False:', MUST),
    ("main: dry run does not rehearse", '(a.apply or not a.no_rehearse)', 'a.apply', MUST),
    ("main: rehearsal rc ignored", '        if rrc:\n            rc = rrc', '        if False:\n            rc = rrc', MUST),
    ("main: --no-rehearse skips on --apply too", '(a.apply or not a.no_rehearse)', '(not a.no_rehearse)', "--apply with --no-rehearse is not drilled (the flag is documented dry-run only)"),
    ("main: rehearsal only on rc 0", '    if rc in (0, 4) and', '    if rc in (0,) and', "a dry run that would exit 4 is not rehearsed: tested only through the apply drills"),
    ("main: family slash check removed", 'if "/" in a.family or a.family in ("", ".", ".."):', 'if False:', MUST),
    ("main: family '.' accepted", 'a.family in ("", ".", "..")', 'a.family in ("",)', E + "git itself refuses '.' and '..' families later"),
    # ---- the plan's preconditions
    ("plan: untracked entry accepted", '        if not (base in plan.tracked_set or plan.dir_flags[e]):', '        if False:', MUST),
    ("plan: existing target accepted", '        if os.path.exists(os.path.join(root, newb)):', '        if False:', MUST),
    ("plan: family-is-a-file accepted", '    if os.path.isfile(os.path.join(root, plan.fam_dir)):', '    if False:', MUST),
    ("plan: ENTRY slash accepted", 'if "/" in e or not e:', 'if not e:', MUST),
    ("plan: family == entry accepted", '        if family in self.entries:', '        if False:', MUST),
    ("plan: duplicate entries kept", '            if e not in self.entries:', '            if True:', MUST),
    # ---- C code guard
    ("guard: C strings not stopped", '            if isc and not in_c_comment(regions, starts, pos):', '            if False:', MUST),
    ("guard: C comments stopped too", '            if isc and not in_c_comment(regions, starts, pos):', '            if isc:', MUST),
    ("c_regions: string literals dropped", '|\\"(?:\\\\.|[^\\"\\\\\\n])*\\"|\'(?:\\\\.|[^\'\\\\\\n])*\'"', '"', MUST),
    ("C_ROOTS: lib/ dropped", 'C_ROOTS = ("src/", "cli/", "lib/", ', 'C_ROOTS = ("src/", "cli/", ', MUST),
    ("C_ROOTS: memfn/include dropped", '"memfn/src/", "memfn/include/")', '"memfn/src/",)', MUST),
    ("C_SUFFIX: .h dropped", 'C_SUFFIX = (".c", ".h", ".def", ".inc")', 'C_SUFFIX = (".c", ".def", ".inc")', MUST),
    ("C_SUFFIX: .def dropped", 'C_SUFFIX = (".c", ".h", ".def", ".inc")', 'C_SUFFIX = (".c", ".h", ".inc")', MUST),
    # ---- history classes (what is NOT rewritten)
    ("history: reviews/ dropped", 'HISTORY_PREFIXES = ("docs/dev/reviews/", ', 'HISTORY_PREFIXES = (', MUST),
    ("history: journal dropped", 'HISTORY_FILES = ("docs/dev/dev_journal.md", ', 'HISTORY_FILES = (', MUST),
    ("history: MOVES.tsv dropped", '"docs/design/MOVES.tsv")\nHISTORY_LANE', '"docs/dev/dev_journal.md")\nHISTORY_LANE', MUST),
    ("history: history/ dropped", '"docs/dev/history/", ', '', MUST),
    ("history: measurements/ dropped", ', "docs/measurements/")', ')', MUST),
    ("history: dated maps living", '    if p in HISTORY_FILES or p.startswith(HISTORY_PREFIXES) or DATED_MAP.match(p):', '    if p in HISTORY_FILES or p.startswith(HISTORY_PREFIXES):', MUST),
    ("history: all lane files living", '        return os.path.basename(p) not in HISTORY_LANE_LIVE or p.count("/") > 3', '        return False', MUST),
    ("history: all lane files history", '        return os.path.basename(p) not in HISTORY_LANE_LIVE or p.count("/") > 3', '        return True', MUST),
    ("history: lane living names emptied", 'HISTORY_LANE_LIVE = {"BOILERPLATE.md", "BRIEF_TEMPLATE.md", "CLAUDE.md", "NOTES.md", "RUNS.md"}', 'HISTORY_LANE_LIVE = set()', MUST),
    ("history: lane depth rule dropped", 'or p.count("/") > 3', 'or False', "docs/dev/lanes/ is not in the fixture"),
    ("bare: NEVER_BARE emptied", 'NEVER_BARE = {"CLAUDE.md", "NOTES.md", "MOVES.tsv"}', 'NEVER_BARE = set()', "the fixture's other.md never says CLAUDE.md in a way that would move"),
    # ---- the path forms
    ("form: dir followed by .ext taken as the dir", '    return not (isdir and re.match(r"\\.[A-Za-z0-9_]", text[end:end + 2]))', '    return True', MUST),
    ("form: a1 boundary dropped", '(?![A-Za-z0-9_])" % alt)\n    a2', '" % alt)\n    a2', MUST),
    ("form: a1 lookbehind dropped", '(?:(?<=docs/)|(?<![\\w/.~$-]))design/', 'design/', "no `xdocs/design/` lookalike in the fixture"),
    ("form: a2 removed from rewrite", '        text = a2.sub(a23_sub, text)\n', '', MUST),
    ("form: a3 removed from rewrite", '        text = a3.sub(a23_sub, text)\n', '', MUST),
    ("form: a1 removed from rewrite", '        text = a1.sub(a1_sub, text)\n', '', MUST),
    ("leftover: a1 not scanned", 'cands = [(a1, "path"), (a2, "split-path"), (a3, "split-path")]', 'cands = [(a2, "split-path"), (a3, "split-path")]', MUST),
    ("leftover: a2 not scanned", 'cands = [(a1, "path"), (a2, "split-path"), (a3, "split-path")]', 'cands = [(a1, "path"), (a3, "split-path")]', "the leftover scan on an a2 form needs a planner miss, which the rewrite never has (the plain check drill covers a1)"),
    ("leftover: a3 not scanned", 'cands = [(a1, "path"), (a2, "split-path"), (a3, "split-path")]', 'cands = [(a1, "path"), (a2, "split-path")]', "same as a2"),
    ("leftover: bare names not scanned", '    if os.path.dirname(q) == DESIGN:\n        alt =', '    if False:\n        alt =', "a bare miss needs a planner miss (the fault drills cover rc 2)"),
    # ---- relative references
    ("rel: ../ pass skipped", '            text2 = REL.sub(rel, text)', '            text2 = text', MUST),
    ("rel: no shift", '            nrel = os.path.relpath(ntgt, os.path.dirname(Q))\n            if body.endswith("/"):\n                nrel += "/"\n            if nrel == tok:', '            nrel = tok\n            if nrel == tok:', MUST),
    ("rel: deadlink detection removed", '            if tgt in pre_exists and ntgt not in post_exists:', '            if False:', E + "a link that resolved before always resolves after: the new path is the relpath of an existing target; reachable only by the injected fault"),
    ("rel: outside-tree check removed", '            if tgt.startswith(".."):\n                return m.group(0)\n', '', "no `../../..` escaping the repo in the fixture"),
    ("moved: moving flag false", '        moving = (P != Q) or bullet_mode', '        moving = False or bullet_mode', MUST),
    ("bullets: ../ pass skipped", 'moved_bul = [rewrite(parent, famp, b, bullet_mode=True) for b in bullets["moved"]]', 'moved_bul = list(bullets["moved"])', MUST),
    # ---- bare names in docs/design files
    ("bare: pass skipped", '        if os.path.dirname(P) == DESIGN:\n            alt =', '        if False:\n            alt =', MUST),
    ("bare: dir-vs-file guard removed", '                    if n.endswith("/") is False and n in [x for x in top_names if x.endswith("/")]:\n                        return n\n', '', E + "falt never contains a dir name"),
    ("bare: unchanged-token shortcut removed", '                    if nrel == n:\n                        return n\n', '', E + "bump() then returns the same text"),
    ("bare: repo-root dir tokens rewritten (ADEQ-1)", '                        if in_root:\n', '                        if False:\n', MUST),
    ("bare: non-design dir tokens rewritten", '                        if not in_design:\n                            return n\n', '                        if False:\n                            return n\n', MUST),
    ("bare: ambiguous token not listed", '                            if in_design:\n                                res["hand"].append(', '                            if False:\n                                res["hand"].append(', MUST),
    # ---- parent CLAUDE.md and the family file
    ("bullets: moved bullets not recognised", '            if head in names or (head and head.split("/")[0] in names and "/" in head):', '            if False:', MUST),
    ("bullets: sub-path heads not recognised", 'or (head and head.split("/")[0] in names and "/" in head)', '', "the fixture's bullets name top-level entries"),
    ("family: no heading on a new file", '    if ftxt is None:\n        ftxt = (', '    if ftxt is None:\n        ftxt = ("" if True else ', MUST),
    ("family: append branch newline dropped", '        if not ftxt.endswith("\\n"):\n            ftxt += "\\n"', '', MUST),
    ("family: pointer duplicate check removed", '    if re.search(r"^- `%s/`" % re.escape(fam), ptxt, re.M):\n        pass\n    elif', '    if False:\n        pass\n    elif', "a second move into an existing family is not drilled"),
    ("family: no-bullet warning dropped", '        res["hand"].append((parent, 0, "no bullet found', '        pass\n        _x = ((parent, 0, "no bullet found', "the fixture's entries have bullets"),
    ("family: entries without a bullet get no line", '        if not any(e in b for b in moved_bul):', '        if False:', "the fixture's entries have bullets"),
    # ---- hand detectors
    ("hand: wrapped path not listed", '            res["hand"].append((q, text.count("\\n", 0, m.start()) + 1, "path wrapped across a line: " + e))', '            pass', MUST),
    ("hand: variable join not listed", '                res["hand"].append((q, ln, "possible path join naming " + e))', '                pass', "a variable join is not in the fixture"),
    ("hand: variable join family exemption removed", '                if before == plan.family + "/":\n                    continue\n', '', MUST),
    ("hand: `..` in moved code not listed", '                    res["hand"].append((Q, text.count("\\n", 0, m.start()) + 1, "`..` path component in a moved file"))', '                    pass', "the fixture's moved files have no `..` in code"),
    ("hand: `..` rule applied to .md too", 'if moving and not bullet_mode and not P.endswith(".md"):', 'if moving and not bullet_mode:', MUST),
    ("hand: globs not listed", '    glob_scan(plan, res, q, text)\n', '', MUST),
    ("hand: glob needs no design/ prefix outside docs/design", '        elif not top:\n            continue', '        elif False:\n            continue', MUST),
    ("hand: ./ENTRY not listed", '    if q.startswith(DESIGN + "/"):\n        for e in plan.entries:', '    if False:\n        for e in plan.entries:', MUST),
    ("hand: brace form unbalanced guard", '            if depth < 0:\n                return None', '            if False:\n                return None', E + "an unbalanced brace in the fixture never forms a token"),
    ("hand: glob candidates not grepped", '    cand.update(x for x in git(root, "grep", "-I", "-l", "-z", "-E", r"design/[^[:space:]]*[*?{]", check=False).decode().split("\\0") if x)\n', '', MUST),
    # ---- candidate set
    ("cand: stem grep removed", '    cand.update(x for x in git(root, *args, check=False).decode().split("\\0") if x)', '', MUST),
    ("cand: moved files not examined", '    cand.update(moved)\n', '', MUST),
    ("cand: parent CLAUDE.md not added", '    cand.add("%s/CLAUDE.md" % DESIGN)', '', E + "the plan always rebuilds the parent text from the file itself, so a parent that names no entry is handled by the pointer code, not by cand"),
    ("remap: dir prefix", '            if p == base or p.startswith(base + "/"):', '            if p == base:', MUST),
    ("is_dir_entry always false", '        return any(p.startswith("%s/%s/" % (DESIGN, e)) for p in self.tracked)', '        return False', MUST),
    ("kind_of: spec", '    if p.startswith("docs/spec/"):\n        return "spec"', '    if False:\n        return "spec"', "a label in the summary only"),
    ("report: leftover title", '("LEFTOVER (a living file still names an old path)", "leftover"),', '("LEFTOVER", "leftover"),', "wording of the report"),
    ("worktrees skipped in the plan", '        if is_history(p) or p.startswith("worktrees/") or p in GENERATED:', '        if is_history(p) or p in GENERATED:', "no worktrees/ in the fixture (they are untracked)"),
    ("final_text: family text", '    if q == res["family_text"][0]:\n        return res["family_text"][1]\n', '', "the family CLAUDE.md has nothing for the leftover scan to find"),
    # ---- size pre-flight
    ("size: check removed", '        if new_n > claudemd_limit(Q_) and new_n > old_n:', '        if False:', MUST),
    ("size: growth condition dropped", '        if new_n > claudemd_limit(Q_) and new_n > old_n:', '        if new_n > claudemd_limit(Q_):', "a CLAUDE.md already over its limit and not growing is not drilled"),
    ("size: limit raised", '    return 12288\n', '    return 99999\n', MUST),
    ("size: only CLAUDE.md files", '        if os.path.basename(Q_) != "CLAUDE.md":\n            continue', '        if False:\n            continue', "a non-CLAUDE.md file is never over the limit in the fixture"),
    ("size: scripts/CLAUDE.md limit", '"scripts/CLAUDE.md"):\n        return 4096', '"scripts/CLAUDE.md"):\n        return 99999', "the 4 KB hot-path limits are one tuple; only the 12288 default is drilled"),
    ("size: root limit", '    if p == "CLAUDE.md":\n        return 20480', '    if p == "CLAUDE.md":\n        return 1', "the root CLAUDE.md is not in the fixture"),
    # ---- generated files
    ("generated: never skipped by the rewrite", '        if is_history(p) or p.startswith("worktrees/") or p in GENERATED:', '        if is_history(p) or p.startswith("worktrees/"):', MUST),
    ("generated: not detected", '    res["generated"] = sorted(g for g in GENERATED if g in cand and g in plan.tracked_set)', '    res["generated"] = []', MUST),
    ("generated: generators not run on the real tree", '        fails = run_generators(plan, res)\n        if fails:\n            raise', '        fails = []\n        if fails:\n            raise', MUST),
    ("generated: generator failure ignored (rehearsal)", '        fails = run_generators(p2, res2)\n        if fails:\n            return 5, fails', '        fails = run_generators(p2, res2)\n        if False:\n            return 5, fails', MUST),
    ("generated: nonzero generator rc ignored", '            if r.returncode or FAULT == "generator":', '            if FAULT == "generator":', MUST),
    ("generated: output not staged", '        git(plan.root, "add", "--", g)', '        pass', "the staged state of a regenerated file is not drilled (the next commit stages it)"),
    # ---- rehearsal and rollback
    ("rehearsal: verify not run", '        bad, _ = check(p2, "rehearsal")\n        if bad:\n            return 2, bad', '        bad = []\n        if bad:\n            return 2, bad', MUST),
    ("rehearsal: plan refusal ignored", '        if rc2 in (2, 3, 5):', '        if False:', E + "the scratch plan is the real plan on the same HEAD; reachable only when the real tree differs from HEAD"),
    ("rehearsal: moves not applied in the scratch", '            do_apply(p2, res2, "rehearsal")\n', '            pass\n', MUST),
    ("rollback: reset removed", '        git(plan.root, "reset", "-q", "--hard", "HEAD", check=False)', '        pass', MUST),
    ("rollback: family dir kept", '            shutil.rmtree(os.path.join(plan.root, plan.fam_dir), ignore_errors=True)', '            pass', MUST),
    ("rollback: io errors not caught", '            raise RuntimeError("; ".join(w for _, _, w in fails))\n    except (Exception, SystemExit) as ex:', '            raise RuntimeError("; ".join(w for _, _, w in fails))\n    except KeyboardInterrupt as ex:', MUST),
    ("writable: new file's dir not walked", '    while d and not os.path.isdir(d):', '    while False:', MUST),
    ("writable: unwritable file accepted", '        return os.access(full, os.W_OK)', '        return True', MUST),
    # ---- apply steps
    ("apply: MOVES rows not written", '            f.write("%s\\t%s\\t%s\\n" % (old, new, date))', '            pass', MUST),
    ("apply: MOVES header not written", '            f.write("old\\tnew\\tdate\\n")', '            pass', "the fixture's MOVES.tsv is created empty by the append; the header line is cosmetic"),
    ("apply: no git mv", '        git(root, "mv", "%s/%s" % (DESIGN, e), "%s/%s/%s" % (DESIGN, plan.family, e))', '        pass', MUST),
    ("apply: no git add", '    git(root, "add", "--", *sorted(set(changed)))', '    pass', "staging is not observed by the self-test (it reads the files)"),
    ("apply: texts not written", '        write(root, q, new)', '        pass', MUST),
    # ---- check()
    ("check: missing entry not reported", '            bad.append((plan.fam_dir + "/" + e, 0, "entry missing in the family dir"))', '            pass', "the post-apply verify cannot reach a missing entry (git mv just made it)"),
    ("check: old path still there not reported", '            bad.append((DESIGN + "/" + e, 0, "entry still at the old path"))', '            pass', "same as above"),
    ("check: no family CLAUDE.md not reported", '        bad.append((plan.fam_dir + "/CLAUDE.md", 0, "family dir has no CLAUDE.md"))', '        pass', "same as above"),
    ("check: parent line left not reported", '            bad.append((DESIGN + "/CLAUDE.md", 0, "parent still has a line for " + e))', '            pass', "same as above"),
    ("check: leftovers not returned", '    return bad + [(f, ln, w) for f, ln, w in res["leftover"]], res["hand"]', '    return bad, res["hand"]', MUST),
    ("check: rc 2 on a problem", '        return 2 if bad else (4 if hand else 0)', '        return 0', MUST),
    ("check: history not skipped", '        if is_history(p) or p.startswith("worktrees/"):\n            continue\n        if not os.path.isfile', '        if not os.path.isfile', MUST),
    ("check: file list not re-read", '    plan.tracked = [p for p in git(root, "ls-files", "-z").decode().split("\\0") if p]\n    plan.tracked_set = set(plan.tracked)\n', '', MUST),
    # ---- test-only lever
    ("fault: lever ignored", 'FAULT = os.environ.get("DESIGN_MOVE_TEST_FAULT", "")', 'FAULT = ""', MUST),
]


def run_one(i, name, old, new, work, src, env):
    if old is not None and src.count(old) != 1:
        return (name, "NOMATCH(%d)" % src.count(old), "")
    d = os.path.join(work, "m%d" % i)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "scripts", "tests"))
    with open(os.path.join(d, "scripts", "design_move"), "w") as f:
        f.write(src if old is None else src.replace(old, new, 1))
    shutil.copy(TMPDIR_SH, os.path.join(d, "scripts"))
    shutil.copy(SELFTEST, os.path.join(d, "scripts", "tests"))
    e = dict(env, TMPDIR=os.path.join(d, "tmp"), PCREC_TMPDIR=os.path.join(d, "tmp"))
    os.makedirs(e["TMPDIR"])
    try:
        r = subprocess.run(["bash", os.path.join(d, "scripts", "tests", "design_move.test")],
                           capture_output=True, text=True, env=e, timeout=120)
        killed = r.returncode != 0
        last = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
    except subprocess.TimeoutExpired:
        killed, last = True, "timeout"
    shutil.rmtree(d, ignore_errors=True)
    return (name, "KILLED" if killed else "SURVIVED", last)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-j", type=int, default=max(1, (os.cpu_count() or 4) // 2))
    ap.add_argument("-k", default="")
    a = ap.parse_args()
    base = os.environ.get("PCREC_TMPDIR") or "/var/tmp/pcrec-%s" % os.environ.get("USER", "x")
    work = os.path.join(base, "scratch", "design_move_adequacy.%d" % os.getpid())
    os.makedirs(work, exist_ok=True)
    src = open(SUBJECT).read()
    # the unmutated tool must pass its own self-test first (a red baseline kills every mutant)
    base_r = run_one(-1, "baseline", None, None, work, src, os.environ)
    if base_r[1] != "SURVIVED":
        print("design_move_adequacy: the UNMUTATED tool fails its self-test (%s): %s" % (base_r[1], base_r[2]))
        print("design_move_adequacy: DONE rc=1")
        return 1
    todo = [(i, m) for i, m in enumerate(M) if a.k in m[0]]
    with concurrent.futures.ThreadPoolExecutor(a.j) as ex:
        futs = [ex.submit(run_one, i, m[0], m[1], m[2], work, src, os.environ) for i, m in todo]
        res = [f.result() for f in futs]
    bad = killed = allowed = 0
    for (i, m), (name, status, last) in zip(todo, res):
        cls = m[3]
        if status == "KILLED":
            killed += 1
            tag = "killed" if cls is MUST else "killed (listed as allowed survivor: now killed, tighten the list)"
        elif status == "SURVIVED" and cls is not MUST:
            allowed += 1
            tag = "SURVIVOR allowed: " + cls
        else:
            bad += 1
            tag = "FAIL " + status + (" (MUST be killed)" if cls is MUST else " (search text no longer matches the tool)")
        print("%-52s %s" % (name, tag))
    print("design_move_adequacy: %d mutants, %d killed, %d allowed survivors (listed above), %d failing" % (len(todo), killed, allowed, bad))
    shutil.rmtree(work, ignore_errors=True)
    print("design_move_adequacy: DONE rc=%d" % (1 if bad else 0))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""regen_pins.py -- ONE command that regenerates the corpus POPULATION PINS a new .rxt file moves ([CORPUS-PIN-REGEN]).

Usage: python3 -I scripts/regen_pins.py [--tree DIR] [--check] [--only rxtsource,startset,d3] [--note TEXT]

The three pins (they stay: they catch accidental corpus loss; only their upkeep is one step whose diff you commit):
  rxtsource  tests/rxtsource/run_rxtsource_tests.sh: CENSUS_*, RUNSH_*, the C3_* populations. Measured by that script's own
             counts (RXTSOURCE_MEASURE_OUT mode: it stops after C3 and writes NAME=value lines); each moved value is edited
             in place and its comment gets one `# pinregen` lead-in.
  startset   tests/startset/manifests/manifest_s2_vm_{auto,forced}.tsv + manifest_s3_dfa.tsv: the corpus rows, from
             docs/design/startset/s1/census_s1.py (NO_BENCH=1). Rows are keyed by (id, options) -- the key the checks read;
             the hex column is decoration. pcrec-bench rows and the comment history are kept; gained rows are appended.
  d3         tests/memfn/d3_census.tsv + d3_floor.tsv: tests/memfn/run_d3floor.sh with D3FLOOR_REPIN=1 (it lives outside
             `make test`, in test-axes' last step). A run that moves nothing but the provenance text is restored byte-for-byte.

Prints, per pin, what moved (old -> new, names gained, names LOST) and ends with one SUMMARY line. Exit 1 when ANY pin LOST an
entry (a count that must not fall, a manifest row or census member that vanished with no same-pattern twin, an .rxt file
deleted against the merge-base with main) or a generator failed or a health count (C3 timeouts) moved: growth with lost=0 is
the normal case and exits 0; a loss needs a human. The files are still written (the diff is what you read); --check restores
them afterwards (a pure report: exit 0 and "no change" is what main's tree must print). Needs build/pcrec (run make first).
Heavy (~3 min, the three generators run concurrently): run it under scripts/boxlock run. Scratch under $PCREC_TMPDIR.
"""
import argparse, concurrent.futures as cf, datetime, getpass, os, re, shutil, signal, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RXT = "tests/rxtsource/run_rxtsource_tests.sh"
MANIFESTS = ("s2_vm_auto", "s2_vm_forced", "s3_dfa")
MDIR = "tests/startset/manifests"
D3FILES = ("tests/memfn/d3_census.tsv", "tests/memfn/d3_floor.tsv")
# rxtsource: the pins this command owns, the ones whose FALL is a loss, the python-version-sensitive split, and the
# health counts (not populations: a move is a finding, never re-pinned silently).
POP = ["CENSUS_FILES", "CENSUS_BLOCKS", "CENSUS_LINES", "RUNSH_FILES", "RUNSH_BLOCKS", "RUNSH_LINES", "C3_PASS", "C3_SKIP",
       "C3_INFO", "C3_SKIP_PCRE2ONLY", "C3_SKIP_GIVEUP", "C3_SKIP_COMPOSED", "C3_SKIP_NOPYTHON", "C3_SKIP_PERRACCEPT",
       "C3_SKIP_OWNORACLE", "C3_SKIP_UNDER", "C3_VERIFIABLE"]
NOFALL = {"CENSUS_FILES", "CENSUS_BLOCKS", "CENSUS_LINES", "RUNSH_FILES", "RUNSH_BLOCKS", "RUNSH_LINES", "C3_PASS",
          "C3_VERIFIABLE"}
PYSENS = {"C3_PASS", "C3_SKIP", "C3_INFO", "C3_SKIP_NOPYTHON", "C3_SKIP_PERRACCEPT"}
HEALTH = ["C3_TIMEOUT", "C3_STOREUNCOVERED"]
TODAY = datetime.date.today().isoformat()


def run(cmd, env, timeout, log):
    """one generator run in its own process group, killed whole on a timeout; returns rc"""
    with open(log, "w") as f:
        p = subprocess.Popen(cmd, env=env, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            return p.wait(timeout)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGTERM)
            p.wait()
            return 124


def gen_rxtsource(tree, env, w):
    out = os.path.join(w, "rxt.measure")
    e = dict(env, RXTSOURCE_MEASURE_OUT=out)
    rc = run(["nice", "-n", "19", "bash", os.path.join(tree, RXT)], e, 900, os.path.join(w, "rxt.log"))
    if rc or not os.path.exists(out):
        return None, "rxtsource measure run failed rc=%s (log %s)" % (rc, os.path.join(w, "rxt.log"))
    return dict(l.split("=", 1) for l in open(out).read().split("\n") if "=" in l), None


def gen_startset(tree, env, w):
    md = os.path.join(w, "man")
    os.makedirs(md, exist_ok=True)
    e = dict(env, NO_BENCH="1", PCREC=os.path.join(tree, "build/pcrec"), TREE=tree, OUT=w, MANIFESTS=md, JOBS="4")
    rc = run(["nice", "-n", "19", "python3", "-I", os.path.join(tree, "docs/design/startset/s1/census_s1.py")], e, 600,
             os.path.join(w, "census.log"))
    if rc:
        return None, "census_s1.py failed rc=%s (log %s)" % (rc, os.path.join(w, "census.log"))
    return md, None


def gen_d3(tree, env, w, note):
    e = dict(env, D3FLOOR_REPIN="1", D3FLOOR_NOTE=note)
    log = os.path.join(w, "d3.log")
    rc = run(["nice", "-n", "19", "bash", os.path.join(tree, "tests/memfn/run_d3floor.sh"), tree], e, 1500, log)
    return rc, log


# ---- rxtsource -------------------------------------------------------------------------------------------------------
def apply_rxtsource(tree, m, note, rep):
    path = os.path.join(tree, RXT)
    s = open(path).read()
    ref = re.search(r'^C3_PY_REF="([^"]*)"', s, re.M).group(1)
    lost = 0
    c3_ok = m.get("C3_OK") == "1"
    if not c3_ok:
        rep.append("  C3 UNHEALTHY (files read, failures or crash count off): the C3_* pins are NOT written; "
                   "run bash %s for the verdict" % RXT)
        lost += 1
    for name in POP + HEALTH:
        if name.startswith("C3_") and not c3_ok:
            continue
        mo = re.search(r"^%s=(\d+)(.*)$" % name, s, re.M)
        if not mo:
            rep.append("  %-22s no such pin in %s" % (name, RXT)); lost += 1; continue
        old, new, tail = int(mo.group(1)), m.get(name, ""), mo.group(2)
        if not new.isdigit():
            rep.append("  %-22s measured value %r is not a count" % (name, new)); lost += 1; continue
        new = int(new)
        if new == old:
            continue
        if name in HEALTH:
            rep.append("  %-22s %d -> %d  NEEDS A HUMAN (a health count, not a population: not rewritten)" % (name, old, new))
            lost += 1; continue
        if name in PYSENS and m["C3_PY_VER"] != ref:
            rep.append("  %-22s %d -> %d  not written: python %s is not the reference %s (version-sensitive split)"
                       % (name, old, new, m["C3_PY_VER"], ref)); continue
        flag = ""
        if name in NOFALL and new < old:
            flag = "  LOST %d" % (old - new); lost += 1
        rep.append("  %-22s %d -> %d%s" % (name, old, new, flag))
        lead = "# pinregen%s (%s): %d -> %d" % (" " + note if note else "", TODAY, old, new)
        rest = tail.strip()
        newtail = "  " + lead + ("; before that: " + rest[1:].strip() if rest.startswith("#") else "")
        s = s[:mo.start()] + "%s=%d%s" % (name, new, newtail) + s[mo.end():]
    open(path, "w").write(s)
    if not rep:
        rep.append("  no change")
    return lost


# ---- startset --------------------------------------------------------------------------------------------------------
def key(line):
    f = line.rstrip("\n").split("\t")
    return (f[0], f[1] if len(f) > 1 else "")


def apply_manifests(tree, md, note, rep):
    lost = 0
    for k in MANIFESTS:
        path = os.path.join(tree, MDIR, "manifest_%s.tsv" % k)
        old = open(path).read().split("\n")
        if old and old[-1] == "":
            old.pop()
        new = {}
        for l in open(os.path.join(md, "manifest_%s.tsv" % k)).read().split("\n"):
            if l and not l.startswith("#"):
                new[key(l)] = l
        have = {key(l): l for l in old if l and not l.startswith("#") and not l.startswith("bench/")}
        gone = sorted(set(have) - set(new))
        gain = sorted(set(new) - set(have))
        # a vanished row whose (options, pattern) reappears under another id was RE-KEYED (a file edited above it), not lost
        newpat = {tuple(new[g].split("\t")[1:]): g for g in gain}
        moved = [(g, newpat[tuple(have[g].split("\t")[1:])]) for g in gone if tuple(have[g].split("\t")[1:]) in newpat]
        really = [g for g in gone if g not in {a for a, _ in moved}]
        nb = sum(1 for l in old if l.startswith("bench/"))
        line = "  manifest_%-12s corpus rows %d -> %d (+%d gained, -%d gone: %d re-keyed, %d LOST); %d bench rows kept" % (
            k, len(have), len(new), len(gain), len(gone), len(moved), len(really), nb)
        rep.append(line)
        for g in gain[:12]: rep.append("      + %s [%s]" % g)
        for a, b in moved[:12]: rep.append("      ~ %s [%s] -> %s" % (a[0], a[1], b[0]))
        for g in really[:12]: rep.append("      - LOST %s [%s]" % g)
        if len(gain) > 12 or len(moved) > 12 or len(really) > 12:
            rep.append("      (first 12 of each shown; the file diff has all)")
        lost += len(really)
        if not gain and not gone:
            continue
        drop = set(gone)
        out = [l for l in old if not (l and not l.startswith("#") and key(l) in drop)]
        out.append("# pinregen%s (%s): +%d rows (corpus, census_s1.py NO_BENCH=1), -%d gone (%d re-keyed same pattern and options, %d lost)"
                   % (" " + note if note else "", TODAY, len(gain), len(gone), len(moved), len(really)))
        out += [new[g] for g in gain]
        open(path, "w").write("\n".join(out) + "\n")
    return lost


# ---- d3 --------------------------------------------------------------------------------------------------------------
def d3_norm(path, text):
    out = []
    for l in text.split("\n"):
        if l.startswith("# Provenance of this pin:"): continue
        if path.endswith("d3_floor.tsv") and l and not l.startswith("#") and not l.startswith("cell\t"):
            l = "\t".join(l.split("\t")[:-1])
        out.append(l)
    return "\n".join(out)


def apply_d3(tree, rc, log, saved, rep):
    txt = open(log).read()
    if rc:
        rep.append("  run_d3floor.sh REPIN failed or refused, rc=%s; nothing re-pinned (log %s)" % (rc, log))
        rep += ["    " + l for l in txt.strip().split("\n")[-6:]]
        return 1
    lost = [l for l in txt.split("\n") if re.match(r"D3-REPIN \S+ - ", l)]
    gained = [l for l in txt.split("\n") if re.match(r"D3-REPIN \S+ \+ ", l)]
    same = all(d3_norm(f, open(os.path.join(tree, f)).read()) == d3_norm(f, saved[f]) for f in D3FILES)
    if same:
        for f in D3FILES:  # nothing but the provenance text moved: put the committed bytes back
            open(os.path.join(tree, f), "w").write(saved[f])
        rep.append("  no change (census members, floors and counts identical)")
        return 0
    oldrow = {l.split("\t")[0]: l.split("\t") for l in saved[D3FILES[1]].split("\n") if l.count("\t") > 6 and not l.startswith(("#", "cell"))}
    for l in open(os.path.join(tree, D3FILES[1])).read().split("\n"):
        if l.count("\t") > 6 and not l.startswith(("#", "cell")):
            n, o = l.split("\t"), oldrow.get(l.split("\t")[0])
            rep.append("  %-16s census %s -> %s, compiles %s -> %s, failed %s -> %s, records %s -> %s" % (
                n[0], o[1] if o else "?", n[1], o[3] if o else "?", n[3], o[4] if o else "?", n[4], o[6] if o else "?", n[6]))
    rep.append("  census members gained %d, LOST %d" % (len(gained), len(lost)))
    rep += ["      " + l[len("D3-REPIN "):] for l in gained[:12]]
    rep += ["      LOST " + l[len("D3-REPIN "):] for l in lost[:12]]
    return len(lost)


# ---- names (the deleted-file loss for every pin) -----------------------------------------------------------------------
def rxt_names(tree, rep):
    base = os.environ.get("PINREGEN_BASE", "main")
    r = subprocess.run(["git", "-C", tree, "merge-base", "HEAD", base], capture_output=True, text=True)
    if r.returncode:
        rep.append("  (no merge-base with %s: file names not compared)" % base); return 0
    d = subprocess.run(["git", "-C", tree, "diff", "--name-status", "--no-renames", r.stdout.strip(), "--", "tests"],
                       capture_output=True, text=True).stdout.split("\n")
    st = subprocess.run(["git", "-C", tree, "status", "--porcelain", "--", "tests"], capture_output=True, text=True).stdout
    added = [l.split("\t")[1] for l in d if l.startswith("A\t") and l.endswith(".rxt")]
    deleted = [l.split("\t")[1] for l in d if l.startswith("D\t") and l.endswith(".rxt")]
    added += [l[3:] for l in st.split("\n") if l.startswith("??") and l.endswith(".rxt")]
    rep.append("  .rxt files vs merge-base with %s: %d added, %d deleted" % (base, len(added), len(deleted)))
    rep += ["      + " + a for a in added[:12]] + ["      LOST " + a for a in deleted[:12]]
    return len(deleted)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default=ROOT)
    ap.add_argument("--check", action="store_true", help="report only: restore every pin file afterwards")
    ap.add_argument("--only", default="rxtsource,startset,d3")
    ap.add_argument("--note", default="", help="who/why for the pin comments (default: none)")
    a = ap.parse_args()
    tree, only = os.path.abspath(a.tree), set(a.only.split(","))
    if not os.access(os.path.join(tree, "build/pcrec"), os.X_OK):
        sys.exit("regen_pins: no %s/build/pcrec (run make first)" % tree)
    tmp = os.environ.get("PCREC_TMPDIR") or "/var/tmp/pcrec-%s" % getpass.getuser()
    os.makedirs(os.path.join(tmp, "scratch"), exist_ok=True)
    env = dict(os.environ, TMPDIR=tmp, LC_ALL="C")
    pinfiles = ([RXT] if "rxtsource" in only else []) + (["%s/manifest_%s.tsv" % (MDIR, k) for k in MANIFESTS]
                                                         if "startset" in only else []) + (list(D3FILES) if "d3" in only else [])
    saved = {f: open(os.path.join(tree, f)).read() for f in pinfiles}
    note = a.note or subprocess.run(["git", "-C", tree, "describe", "--always"], capture_output=True, text=True).stdout.strip()
    rep = {"rxtsource": [], "startset": [], "d3": []}
    lost = {"rxtsource": 0, "startset": 0, "d3": 0}
    with tempfile.TemporaryDirectory(dir=os.path.join(tmp, "scratch"), prefix="regen_pins.") as w:
        with cf.ThreadPoolExecutor(3) as ex:
            f1 = ex.submit(gen_rxtsource, tree, env, w) if "rxtsource" in only else None
            f2 = ex.submit(gen_startset, tree, env, w) if "startset" in only else None
            f3 = ex.submit(gen_d3, tree, env, w, "pinregen %s %s" % (note, TODAY)) if "d3" in only else None
            r1, r2, r3 = (f.result() if f else None for f in (f1, f2, f3))
        if r1:
            m, err = r1
            if err: rep["rxtsource"].append("  " + err); lost["rxtsource"] += 1
            else: lost["rxtsource"] += apply_rxtsource(tree, m, a.note, rep["rxtsource"])
        if r2:
            md, err = r2
            if err: rep["startset"].append("  " + err); lost["startset"] += 1
            else: lost["startset"] += apply_manifests(tree, md, a.note, rep["startset"])
        if r3:
            lost["d3"] += apply_d3(tree, r3[0], r3[1], saved, rep["d3"])
        nl = rxt_names(tree, namerep := [])
        for name in ("rxtsource", "startset", "d3"):
            if name in only:
                print("== pin %s" % name)
                print("\n".join(rep[name]) or "  no change")
        print("== corpus file names")
        print("\n".join(namerep))
        total = sum(lost.values()) + nl
        if a.check:
            for f, t in saved.items():
                open(os.path.join(tree, f), "w").write(t)
        changed = subprocess.run(["git", "-C", tree, "diff", "--stat", "--"] + pinfiles, capture_output=True, text=True).stdout
        print("== pin files vs HEAD\n" + (changed.rstrip() or "  no diff") + ("\n  (--check: restored)" if a.check else ""))
        print("SUMMARY: lost=%d (rxtsource %d, startset %d, d3 %d, deleted .rxt %d)%s" % (
            total, lost["rxtsource"], lost["startset"], lost["d3"], nl, "  -> a human must read this" if total else ""))
    sys.exit(1 if total else 0)


main()

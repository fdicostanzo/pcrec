#!/usr/bin/env python3
"""regen_pins.py -- ONE command that regenerates the corpus POPULATION PINS a new .rxt file moves ([CORPUS-PIN-REGEN]).

Usage: python3 -I scripts/regen_pins.py [--tree DIR] [--check] [--only rxtsource,startset,d3] [--note TEXT]
                                        [--accept-loss] [--base REF]

The three pins (they stay: they catch accidental corpus loss; only their upkeep is one step whose diff you commit):
  rxtsource  tests/rxtsource/run_rxtsource_tests.sh: every corpus pin that file holds (CENSUS_*, RUNSH_*, HEAD_*, the C3_*
             populations). That script's measure mode (RXTSOURCE_MEASURE_OUT) prints `NAME=value TIERS` for each pin it
             counts and this command edits what it is given: a new pin is one line there, none here. A moved value gets
             one `# pinregen` lead-in (it REPLACES the previous run's lead-in, never chains).
  startset   tests/startset/manifests/manifest_s2_vm_{auto,forced}.tsv + manifest_s3_dfa.tsv: the corpus rows, from
             docs/design/startset/s1/census_s1.py (NO_BENCH=1). A row is (id, options, hex), compared whole; a gone row
             whose (options, hex) reappears under another id was RE-KEYED (a line shift), counted once per twin. pcrec-bench
             rows and the comment history are kept; gained rows are appended, stale rows removed.
  d3         tests/memfn/d3_census.tsv + d3_floor.tsv: tests/memfn/run_d3floor.sh with D3FLOOR_REPIN=1 (it lives outside
             `make test`, in test-axes' last step). A run that moves nothing but the provenance text is restored byte-for-byte.

Prints, per pin, what moved (old -> new, names gained, names LOST) and ends with one SUMMARY line. A LOSS (a count that must
not fall, a manifest row or census member that vanished with no twin, a pattern line removed from an .rxt file against the
base and not re-added, an .rxt file deleted, the base unresolvable) is reported and NOT WRITTEN: exit 1, the pin keeps its
committed value (a refused manifest is left unwritten whole), until a human decides. `--accept-loss` writes the loss and lists every accepted loss
by name (put that list in the commit message); it never accepts a generator failure or a moved health count (C3 timeouts).
Growth with no loss is the normal case and exits 0. --check is a pure report: it writes nothing and restores whatever a
generator touched (d3 writes in place), exit 0 and "no change" is what main's tree must print. A SIGTERM/SIGINT/SIGHUP, a
timeout or an error kills every generator tree and restores every pin file to its starting bytes. Needs build/pcrec.
--base REF: the ref the .rxt names are compared against (default $PINREGEN_BASE, else merge-base(HEAD, main)). On main after
a merge that merge-base is HEAD, so pass the pre-merge main: a landing runs `--base <pre-merge main>`; a lane runs it BEFORE
merging. An unresolvable base is a failure (the check did not run), never a pass. --only names must be rxtsource, startset, d3.
Heavy (~3 min, the three generators run concurrently): run it under scripts/boxlock run. Scratch under $PCREC_TMPDIR.
"""
import argparse, collections, concurrent.futures as cf, datetime, getpass, os, re, signal, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RXT = "tests/rxtsource/run_rxtsource_tests.sh"
MANIFESTS = ("s2_vm_auto", "s2_vm_forced", "s3_dfa")
MDIR = "tests/startset/manifests"
D3FILES = ("tests/memfn/d3_census.tsv", "tests/memfn/d3_floor.tsv")
PINS = ("rxtsource", "startset", "d3")
TODAY = datetime.date.today().isoformat()


class Abort(Exception):
    pass


CHILDREN = []   # session ids of every generator started; killed whole on a signal, a timeout or an error


def proc_table():
    out = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                f = open("/proc/%s/stat" % d).read()
                r = f[f.rindex(")") + 2:].split()
                out[int(d)] = (int(r[1]), int(r[3]))   # ppid, session
            except (OSError, ValueError):
                pass
    return out


def kill_tree(sid):
    """SIGTERM then SIGKILL everything in session SID or descended from it (timeout(1) children keep the session)"""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        tab = proc_table()
        victims = {p for p, (pp, s) in tab.items() if s == sid or p == sid}
        grow = True
        while grow:
            grow = False
            for p, (pp, s) in tab.items():
                if pp in victims and p not in victims:
                    victims.add(p); grow = True
        victims.discard(os.getpid())
        for p in victims:
            try: os.kill(p, sig)
            except OSError: pass
        if sig == signal.SIGTERM and victims:
            time.sleep(2)


def on_signal(signum, frame):
    for sid in CHILDREN:
        kill_tree(sid)
    raise Abort("signal %d" % signum)


def run(cmd, env, timeout, log):
    """one generator run in its own session, the whole tree killed on a timeout; returns rc"""
    with open(log, "w") as f:
        p = subprocess.Popen(cmd, env=env, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        CHILDREN.append(p.pid)
        try:
            return p.wait(timeout)
        except subprocess.TimeoutExpired:
            kill_tree(p.pid)
            p.wait()
            return 124
        finally:
            kill_tree(p.pid)   # anything the generator left behind


def gen_rxtsource(tree, env, w):
    out = os.path.join(w, "rxt.measure")
    e = dict(env, RXTSOURCE_MEASURE_OUT=out)
    rc = run(["nice", "-n", "19", "bash", os.path.join(tree, RXT)], e, 900, os.path.join(w, "rxt.log"))
    if rc or not os.path.exists(out):
        return None, "rxtsource measure run failed rc=%s (log %s)" % (rc, os.path.join(w, "rxt.log"))
    m = {}
    for l in open(out).read().split("\n"):
        if "=" in l:
            k, v = l.split("=", 1)
            val, _, tiers = v.partition(" ")
            m[k] = (val, set(tiers.split(",")) if tiers else set())
    return m, None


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


# Each apply_* returns (losses, bad): losses = names of refused/accepted losses, bad = problems --accept-loss never covers.
# ---- rxtsource -------------------------------------------------------------------------------------------------------
def apply_rxtsource(tree, m, note, rep, write, accept):
    path = os.path.join(tree, RXT)
    s = open(path).read()
    ref = re.search(r'^C3_PY_REF="([^"]*)"', s, re.M).group(1)
    losses, bad = [], 0
    c3_ok = m.get("C3_OK", ("0",))[0] == "1"
    if not c3_ok:
        rep.append("  C3 UNHEALTHY (files read or failures off): the C3_* pins are NOT written; run bash %s for the verdict" % RXT)
        bad += 1
    if m.get("RECON_OK", ("0",))[0] != "1":
        rep.append("  RUNSH_* (run.sh's own discovered population) disagrees with census - known_fail - findings: "
                   "the exclusion lists differ; NOT written, a human reads it")
        bad += 1
    for name, (val, tiers) in m.items():
        if name in ("C3_OK", "C3_PY_VER", "RECON_OK"):
            continue
        if (name.startswith("C3_") and not c3_ok) or (name.startswith("RUNSH_") and m.get("RECON_OK", ("0",))[0] != "1"):
            continue
        mo = re.search(r"^%s=(\d+)(.*)$" % name, s, re.M)
        if not mo:
            rep.append("  %-22s no such pin in %s" % (name, RXT)); bad += 1; continue
        old, tail = int(mo.group(1)), mo.group(2)
        if not val.isdigit():
            rep.append("  %-22s measured value %r is not a count" % (name, val)); bad += 1; continue
        new = int(val)
        if new == old:
            continue
        if "health" in tiers:
            rep.append("  %-22s %d -> %d  NEEDS A HUMAN (a health count, not a population: not rewritten)" % (name, old, new))
            bad += 1; continue
        if "pysens" in tiers and m["C3_PY_VER"][0] != ref:
            rep.append("  %-22s %d -> %d  not written: python %s is not the reference %s (version-sensitive split)"
                       % (name, old, new, m["C3_PY_VER"][0], ref)); continue
        if "nofall" in tiers and new < old:
            losses.append("%s %d -> %d (-%d)" % (name, old, new, old - new))
            if not accept:
                rep.append("  %-22s %d -> %d  LOST %d  NOT WRITTEN (--accept-loss writes it)" % (name, old, new, old - new))
                continue
            rep.append("  %-22s %d -> %d  LOST %d  (accepted)" % (name, old, new, old - new))
        else:
            rep.append("  %-22s %d -> %d" % (name, old, new))
        lead = "# pinregen%s (%s): %d -> %d" % (" " + note if note else "", TODAY, old, new)
        rest = tail.strip()
        if rest.startswith("# pinregen"):   # replace the previous lead-in, keep what it sat in front of
            rest = rest.split("; before that: ", 1)[1] if "; before that: " in rest else ""
            rest = "# " + rest if rest else ""
        newtail = "  " + lead + ("; before that: " + rest[1:].strip() if rest.startswith("#") else "")
        s = s[:mo.start()] + "%s=%d%s" % (name, new, newtail) + s[mo.end():]
    if write:
        open(path, "w").write(s)
    if not rep:
        rep.append("  no change")
    return losses, bad


# ---- startset --------------------------------------------------------------------------------------------------------
def apply_manifests(tree, md, note, rep, write, accept):
    losses = []
    for k in MANIFESTS:
        path = os.path.join(tree, MDIR, "manifest_%s.tsv" % k)
        old = open(path).read().split("\n")
        if old and old[-1] == "":
            old.pop()
        rows = lambda ls: [tuple(l.split("\t")) for l in ls if l and not l.startswith("#") and not l.startswith("bench/")]
        new = rows(open(os.path.join(md, "manifest_%s.tsv" % k)).read().split("\n"))
        have = rows(old)
        gone = sorted(set(have) - set(new))
        gain = sorted(set(new) - set(have))
        # a gone row whose (options, hex) reappears under another id was RE-KEYED; each gained twin absolves ONE gone row
        twins = collections.defaultdict(list)
        for g in gain:
            twins[g[1:]].append(g)
        moved, really = [], []
        for g in gone:
            if twins.get(g[1:]):
                moved.append((g, twins[g[1:]].pop(0)))
            else:
                really.append(g)
        nb = sum(1 for l in old if l.startswith("bench/"))
        rep.append("  manifest_%-12s corpus rows %d -> %d (+%d gained, -%d gone: %d re-keyed, %d LOST); %d bench rows kept" % (
            k, len(have), len(new), len(gain), len(gone), len(moved), len(really), nb))
        for g in gain[:12]: rep.append("      + %s [%s]" % (g[0], g[1]))
        for a, b in moved[:12]: rep.append("      ~ %s [%s] -> %s" % (a[0], a[1], b[0]))
        for g in really[:12]: rep.append("      - LOST %s [%s]%s" % (g[0], g[1], "" if accept else "  NOT WRITTEN (row kept)"))
        if len(gain) > 12 or len(moved) > 12 or len(really) > 12:
            rep.append("      (first 12 of each shown; the file diff has all)")
        losses += ["manifest_%s: %s [%s]" % (k, g[0], g[1]) for g in really]
        if not gain and not gone:
            continue
        if really and not accept:
            rep.append("      manifest_%s NOT WRITTEN AT ALL (a refused run writes neither the gained nor the lost rows: no duplicate key)" % k)
            continue
        drop = set(gone)  # reaching here, a LOST row means accept: the lost rows are dropped, listed in `losses`
        out = [l for l in old if not (l and not l.startswith("#") and not l.startswith("bench/") and tuple(l.split("\t")) in drop)]
        out.append("# pinregen%s (%s): +%d rows (corpus, census_s1.py NO_BENCH=1), -%d gone (%d re-keyed same options and hex, %d lost)"
                   % (" " + note if note else "", TODAY, len(gain), len(gone), len(moved), len(really)))
        out += ["\t".join(g) for g in gain]
        if write:
            open(path, "w").write("\n".join(out) + "\n")
    return losses, 0


# ---- d3 --------------------------------------------------------------------------------------------------------------
def d3_norm(path, text):
    out = []
    for l in text.split("\n"):
        if l.startswith("# Provenance of this pin:"): continue
        if path.endswith("d3_floor.tsv") and l and not l.startswith("#") and not l.startswith("cell\t"):
            l = "\t".join(l.split("\t")[:-1])
        out.append(l)
    return "\n".join(out)


def d3_restore(tree, saved):
    for f in D3FILES:
        open(os.path.join(tree, f), "w").write(saved[f])


def apply_d3(tree, rc, log, saved, rep, write, accept):
    txt = open(log).read()
    if rc:
        rep.append("  run_d3floor.sh REPIN failed or refused, rc=%s; nothing re-pinned (log %s)" % (rc, log))
        rep += ["    " + l for l in txt.strip().split("\n")[-6:]]
        d3_restore(tree, saved)
        return [], 1
    lost = [l[len("D3-REPIN "):] for l in txt.split("\n") if re.match(r"D3-REPIN \S+ - ", l)]
    gained = [l for l in txt.split("\n") if re.match(r"D3-REPIN \S+ \+ ", l)]
    same = all(d3_norm(f, open(os.path.join(tree, f)).read()) == d3_norm(f, saved[f]) for f in D3FILES)
    if same:
        d3_restore(tree, saved)  # nothing but the provenance text moved: put the committed bytes back
        rep.append("  no change (census members, floors and counts identical)")
        return [], 0
    oldrow = {l.split("\t")[0]: l.split("\t") for l in saved[D3FILES[1]].split("\n") if l.count("\t") > 6 and not l.startswith(("#", "cell"))}
    for l in open(os.path.join(tree, D3FILES[1])).read().split("\n"):
        if l.count("\t") > 6 and not l.startswith(("#", "cell")):
            n, o = l.split("\t"), oldrow.get(l.split("\t")[0])
            rep.append("  %-16s census %s -> %s, compiles %s -> %s, failed %s -> %s, records %s -> %s" % (
                n[0], o[1] if o else "?", n[1], o[3] if o else "?", n[3], o[4] if o else "?", n[4], o[6] if o else "?", n[6]))
    rep += ["  %-16s hand note kept, marked [RE-READ]: re-read it in %s" % (l.split("\t")[0], D3FILES[1])
            for l in open(os.path.join(tree, D3FILES[1])).read().split("\n") if "[RE-READ" in l and not l.startswith("#")]
    rep.append("  census members gained %d, LOST %d" % (len(gained), len(lost)))
    rep += ["      " + l[len("D3-REPIN "):] for l in gained[:12]]
    rep += ["      LOST " + l for l in lost[:12]]
    # d3_floor.py calls a records fall a population loss and a moved failed-compile count a crash wave: both are LOSSES here
    # (r179b ruling 2 / r179c ruling 2): refused without --accept-loss, written with it and named in the accepted-loss list
    olds = {l.split("\t")[0]: l.split("\t") for l in saved[D3FILES[1]].split("\n") if l.count("\t") > 6 and not l.startswith(("#", "cell"))}
    news = {l.split("\t")[0]: l.split("\t") for l in open(os.path.join(tree, D3FILES[1])).read().split("\n") if l.count("\t") > 6 and not l.startswith(("#", "cell"))}
    for c, n in news.items():
        o = olds.get(c)
        if not o: continue
        if n[6].isdigit() and o[6].isdigit() and int(n[6]) < int(o[6]):
            lost.append("%s records %s -> %s" % (c, o[6], n[6]))
            rep.append("  %-16s records FELL %s -> %s: a LOSS" % (c, o[6], n[6]))
        if n[4] != o[4]:
            lost.append("%s failed compiles %s -> %s" % (c, o[4], n[4]))
            rep.append("  %-16s failed compiles MOVED %s -> %s: a LOSS (a crash wave? a human reads it)" % (c, o[4], n[4]))
    if lost and not accept:
        d3_restore(tree, saved)
        rep.append("  NOT WRITTEN: the saved bytes are restored (--accept-loss writes the loss)")
    elif not write:
        d3_restore(tree, saved)
    return ["d3: " + l for l in lost], 0


# ---- names (the deleted-file / removed-pattern loss for every pin) -------------------------------------------------------
def git(tree, *args):
    return subprocess.run(["git", "-C", tree] + list(args), capture_output=True, text=True)


def rxt_names(tree, base, rep):
    """returns (losses, bad): .rxt files deleted, and pattern lines removed against BASE and not re-added anywhere"""
    explicit = base is not None
    base = base or os.environ.get("PINREGEN_BASE") or "main"
    if git(tree, "rev-parse", "--verify", "-q", base + "^{commit}").returncode:
        rep.append("  BASE %r DOES NOT RESOLVE: the file-name check did not run (pass --base REF)" % base)
        return [], 1
    mb = git(tree, "merge-base", "HEAD", base)
    if mb.returncode:
        rep.append("  no merge-base of HEAD with %s: the file-name check did not run (pass --base REF)" % base)
        return [], 1
    ref = base if explicit else mb.stdout.strip()
    head = git(tree, "rev-parse", "HEAD").stdout.strip()
    if ref == head:
        rep.append("  (base == HEAD: only uncommitted changes are compared; after a merge pass --base <pre-merge main>)")
    ns = git(tree, "diff", "-M", "--name-status", ref, "--", "tests").stdout.split("\n")
    st = git(tree, "status", "--porcelain", "-uall", "--", "tests").stdout
    added = [l.split("\t")[1] for l in ns if l.startswith("A\t") and l.endswith(".rxt")]
    untracked = [l[3:] for l in st.split("\n") if l.startswith("??") and l.endswith(".rxt")]
    added += untracked
    deleted = [l.split("\t")[1] for l in ns if l.startswith("D\t") and l.endswith(".rxt")]
    renamed = [l.split("\t")[1:3] for l in ns if l.startswith("R") and l.endswith(".rxt")]
    rep.append("  .rxt files vs %s: %d added, %d deleted, %d renamed" % (ref[:12], len(added), len(deleted), len(renamed)))
    rep += ["      + " + a for a in added[:12]] + ["      ~ %s -> %s" % tuple(r) for r in renamed[:12]]
    # pattern lines: removed text not re-added anywhere (a multiset over the whole diff)
    df = git(tree, "diff", "-M", "-U0", "--no-color", ref, "--", "tests").stdout.split("\n")
    rem, add, cur, curb = collections.Counter(), collections.Counter(), None, None
    where, remfile = {}, collections.Counter()
    for l in df:
        if l.startswith("--- "): cur = l[6:] if l[4:6] == "a/" else None
        elif l.startswith("+++ "): curb = l[6:] if l[4:6] == "b/" else None
        elif cur and cur.endswith(".rxt") and re.match(r"-(pattern|pattern-esc)[ \t]", l):
            rem[l[1:]] += 1; where.setdefault(l[1:], cur); remfile[cur] += 1
        elif curb and curb.endswith(".rxt") and re.match(r"\+(pattern|pattern-esc)[ \t]", l):
            add[l[1:]] += 1
    for u in untracked:   # untracked new .rxt files are not in `git diff`: their pattern lines are adds
        try:
            for l in open(os.path.join(tree, u), errors="replace").read().split("\n"):
                if re.match(r"(pattern|pattern-esc)[ \t]", l): add[l] += 1
        except OSError:
            pass
    gone = []
    for t, n in rem.items():
        for _ in range(n - add.get(t, 0)):
            gone.append((where[t], t))
    # a deleted file whose removed pattern lines ALL reappear (plain `mv`: the new name is untracked, so git cannot pair it) MOVED
    lostfiles = [d for d in deleted if not (remfile[d] and not any(w == d for w, _ in gone))]
    movedfiles = [d for d in deleted if d not in lostfiles]
    rep += ["      ~ %s (every pattern line re-added elsewhere: moved, not lost)" % d for d in movedfiles[:12]]
    rep += ["      LOST file " + d for d in lostfiles[:12]]
    rep += ["      LOST pattern %s: %s" % g for g in gone[:12]]
    if len(gone) > 12: rep.append("      (first 12 shown)")
    return ["file %s" % d for d in lostfiles] + ["pattern %s: %s" % g for g in gone], 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default=ROOT)
    ap.add_argument("--check", action="store_true", help="report only: write nothing, restore whatever a generator touched")
    ap.add_argument("--only", default=",".join(PINS))
    ap.add_argument("--note", default="", help="who/why for the pin comments (default: none for rxtsource/startset; d3 uses git describe)")
    ap.add_argument("--accept-loss", action="store_true", help="write a loss too and list it by name")
    ap.add_argument("--base", default=None, help="ref the .rxt names are compared against (default merge-base(HEAD, main))")
    a = ap.parse_args()
    tree, only = os.path.abspath(a.tree), set(a.only.split(","))
    if not only or only - set(PINS):
        ap.error("--only takes a comma list of %s (got %r)" % (", ".join(PINS), a.only))
    if not os.access(os.path.join(tree, "build/pcrec"), os.X_OK):
        sys.exit("regen_pins: no %s/build/pcrec (run make first)" % tree)
    tmp = os.environ.get("PCREC_TMPDIR") or "/var/tmp/pcrec-%s" % getpass.getuser()
    os.makedirs(os.path.join(tmp, "scratch"), exist_ok=True)
    env = dict(os.environ, TMPDIR=tmp, LC_ALL="C")
    pinfiles = ([RXT] if "rxtsource" in only else []) + (["%s/manifest_%s.tsv" % (MDIR, k) for k in MANIFESTS]
                                                         if "startset" in only else []) + (list(D3FILES) if "d3" in only else [])
    saved = {f: open(os.path.join(tree, f)).read() for f in pinfiles}
    note = a.note or git(tree, "describe", "--always").stdout.strip()
    write = not a.check
    rep = {p: [] for p in PINS}
    losses, bad = {p: [] for p in PINS}, {p: 0 for p in PINS}
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, on_signal)
    ok = False
    try:
        with tempfile.TemporaryDirectory(dir=os.path.join(tmp, "scratch"), prefix="regen_pins.") as w:
            with cf.ThreadPoolExecutor(3) as ex:
                f1 = ex.submit(gen_rxtsource, tree, env, w) if "rxtsource" in only else None
                f2 = ex.submit(gen_startset, tree, env, w) if "startset" in only else None
                f3 = ex.submit(gen_d3, tree, env, w, "pinregen %s %s" % (note, TODAY)) if "d3" in only else None
                r1, r2, r3 = (f.result() if f else None for f in (f1, f2, f3))
            if r1:
                m, err = r1
                if err: rep["rxtsource"].append("  " + err); bad["rxtsource"] += 1
                else: losses["rxtsource"], bad["rxtsource"] = apply_rxtsource(tree, m, a.note, rep["rxtsource"], write, a.accept_loss)
            if r2:
                md, err = r2
                if err: rep["startset"].append("  " + err); bad["startset"] += 1
                else: losses["startset"], bad["startset"] = apply_manifests(tree, md, a.note, rep["startset"], write, a.accept_loss)
            if r3:
                losses["d3"], bad["d3"] = apply_d3(tree, r3[0], r3[1], saved, rep["d3"], write, a.accept_loss)
            nl, nbad = rxt_names(tree, a.base, namerep := [])
            for name in PINS:
                if name in only:
                    print("== pin %s" % name)
                    print("\n".join(rep[name]) or "  no change")
            print("== corpus file names")
            print("\n".join(namerep))
            losses_all = [("%s: %s" % (n, x)) for n in PINS for x in losses[n]] + ["names: " + x for x in nl]
            badn = sum(bad.values()) + nbad
            if a.check:
                for f, t in saved.items():
                    open(os.path.join(tree, f), "w").write(t)
            changed = git(tree, "diff", "--stat", "--", *pinfiles).stdout
            print("== pin files vs HEAD\n" + (changed.rstrip() or "  no diff") + ("\n  (--check: nothing written)" if a.check else ""))
            if a.accept_loss and losses_all:
                print("== ACCEPTED LOSSES (--accept-loss; put these in the commit message)")
                print("\n".join("  " + x for x in losses_all))
            refused = 0 if a.accept_loss else len(losses_all)
            notrun = sorted(set(PINS) - only)
            print("SUMMARY: lost=%d%s, problems=%d (rxtsource %d, startset %d, d3 %d, names %d)%s%s" % (
                len(losses_all), " (accepted)" if a.accept_loss and losses_all else "", badn, bad["rxtsource"], bad["startset"],
                bad["d3"], nbad, ("; not run: " + ",".join(notrun)) if notrun else "",
                "  -> a human must read this" if refused or badn else ""))
            ok = not (refused or badn)
    except Abort as e:
        print("regen_pins: aborted (%s); generators killed, pin files restored" % e, file=sys.stderr)
        for sid in CHILDREN: kill_tree(sid)
        for f, t in saved.items():
            open(os.path.join(tree, f), "w").write(t)
        sys.exit(130)
    except BaseException:
        for sid in CHILDREN: kill_tree(sid)
        for f, t in saved.items():
            open(os.path.join(tree, f), "w").write(t)
        raise
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

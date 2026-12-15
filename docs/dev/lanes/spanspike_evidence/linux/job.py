#!/usr/bin/env python3
"""spanspike job: build every (cell, arm), check answers, take the run-length census, time, write one TSV.

usage: job.py MACHINE OUTDIR [--quick] [--cells a,b] [--arms A,B] [--no-xover] [--bench DIR]
  MACHINE   a label (mac, linux) written into every row
  OUTDIR    where cells_<MACHINE>.tsv, census_<MACHINE>.txt, xover_<MACHINE>.tsv go
Build products go to $SPANSPIKE_BUILD (default $PCREC_TMPDIR/scratch/spanspike_job/MACHINE, PCREC_TMPDIR
defaulting to /var/tmp/pcrec-$USER). CC defaults to gcc (the Mac needs CC=gcc-16). Pins with `taskset -c 7`
and counts `perf stat -e cycles:u,instructions:u` where they exist and work. Exit 1 on any answer mismatch,
a manifest mismatch, or a build failure."""
import hashlib, os, re, shutil, statistics, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xform  # noqa: E402

ARMS = ["T", "D", "Tb", "N", "M", "W", "WT", "WM", "R8", "R16", "R32"]
BENCH_NAMES = {"t-1m": "t-1m.bin", "t-tail-txt-1m": "t-tail-txt-1m.bin",
               "t-hyb-logline-16k": "t-hyb-logline-16k.bin", "t-evil-match-60k": "t-evil-match-60k.bin"}


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        raise SystemExit(__doc__)
    machine, outdir = a[0], os.path.abspath(a[1])
    quick = "--quick" in a
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    cc = os.environ.get("CC", "gcc")
    tmproot = os.environ.get("PCREC_TMPDIR") or "/var/tmp/pcrec-%s" % os.environ.get("USER", "user")
    B = os.environ.get("SPANSPIKE_BUILD") or os.path.join(tmproot, "scratch", "spanspike_job", machine)
    os.makedirs(B, exist_ok=True)
    os.makedirs(outdir, exist_ok=True)
    bad = []

    # the box's tools
    pin = ["taskset", "-c", "7"] if shutil.which("taskset") and sh(["taskset", "-c", "7", "true"]).returncode == 0 else []
    perf = bool(shutil.which("perf")) and sh(["perf", "stat", "-x,", "-e", "cycles:u,instructions:u", "true"]).returncode == 0
    ccv = sh([cc, "--version"]).stdout.splitlines()[0] if shutil.which(cc) else "MISSING"
    print("job: machine=%s cc=%s (%s) pin=%s perf=%s build=%s" % (machine, cc, ccv, bool(pin), perf, B), flush=True)
    if "clang" in ccv.lower() or ccv == "MISSING":
        raise SystemExit("job: CC must be GNU gcc (on the Mac: CC=gcc-16)")

    # subjects: the synthetic set (identical bytes on every box) + the bench's real files when present
    if sh([cc, "-O2", "-o", B + "/gen_subjects", HERE + "/gen_subjects.c"]).returncode:
        raise SystemExit("job: gen_subjects build failed")
    sdir = B + "/subjects"
    os.makedirs(sdir, exist_ok=True)
    sh([B + "/gen_subjects", sdir])
    want = dict(l.split()[::-1] for l in open(HERE + "/subjects.sha256") if l.strip())
    subjects = {}
    for name, h in sorted(want.items()):
        got = sha(os.path.join(sdir, name))
        if got != h:
            bad.append("subject %s sha %s != manifest %s" % (name, got, h))
        subjects[name[:-4] + ":syn"] = os.path.join(sdir, name)
    bench = opt("--bench") or os.path.normpath(os.path.join(HERE, "../../../../../../pcrec-bench/bench/capability/throughput"))
    for base, fn in BENCH_NAMES.items():
        if os.path.exists(os.path.join(bench, fn)):
            subjects[base + ":bench"] = os.path.join(bench, fn)
    print("job: subjects " + " ".join(sorted(subjects)), flush=True)

    # cells and arms
    cells = []
    for line in open(HERE + "/cells.tsv"):
        if line.startswith("#") or not line.strip():
            continue
        c, role, subj, bname, pat = line.rstrip("\n").split("\t", 4)
        cells.append((c, role, subj.split(","), bname))
    if opt("--cells"):
        keep = opt("--cells").split(",")
        cells = [x for x in cells if x[0] in keep]
    arms = opt("--arms").split(",") if opt("--arms") else ARMS
    manifest = {}
    if os.path.exists(HERE + "/arms.sha256"):
        manifest = dict(l.split()[::-1] for l in open(HERE + "/arms.sha256") if l.strip())
    adir = B + "/arms"
    os.makedirs(adir, exist_ok=True)
    for h in os.listdir(HERE + "/src"):
        if h.endswith(".h"):
            shutil.copy(os.path.join(HERE, "src", h), adir)
    cflags = ["-O2", "-w"]
    forms = {}
    newman = []
    for c, role, subj, bname in cells:
        src = open(os.path.join(HERE, "src", c + ".c")).read()
        for arm in arms + ["Tt"]:
            out, sites = xform.transform(arm, src)
            fn = "%s.%s.c" % (c, arm)
            open(os.path.join(adir, fn), "w").write(out)
            h = sha(os.path.join(adir, fn))
            newman.append("%s  %s" % (h, fn))
            if manifest and manifest.get(fn) not in (None, h):
                bad.append("arm source %s sha differs from the Mac manifest" % fn)
            forms[(c, arm)] = ",".join("%s:%s" % (s[1], s[3]) for s in sites if s[0]) or "-"
            exe = os.path.join(adir, "%s.%s" % (c, arm))
            extra = ["-DSS_CENSUS"] if arm == "Tt" else []
            r = sh([cc] + cflags + extra + ["-I" + adir, "-o", exe, HERE + "/drv.c", os.path.join(adir, fn)])
            if r.returncode:
                bad.append("build %s: %s" % (fn, r.stderr[:400]))
    open(os.path.join(outdir, "arms_%s.sha256" % machine), "w").write("\n".join(newman) + "\n")

    # census (instrumented table arm; one pass per subject)
    with open(os.path.join(outdir, "census_%s.txt" % machine), "w") as cf:
        for c, role, subj, bname in cells:
            for sname, spath in sorted(subjects.items()):
                if sname.split(":")[0] not in subj:
                    continue
                r = sh([os.path.join(adir, c + ".Tt"), spath])
                cf.write("== %s %s %s\n%s" % (c, sname, forms[(c, "Tt")], r.stdout))

    # answers first, then timing
    reps, ms, rounds = (1, 5, 1) if quick else (3, 50, 3)
    rows = []
    for c, role, subj, bname in cells:
        for sname, spath in sorted(subjects.items()):
            if sname.split(":")[0] not in subj:
                continue
            ans = {}
            for arm in arms:
                exe = os.path.join(adir, "%s.%s" % (c, arm))
                r = sh([exe, spath, "-r", "1", "-t", "0"], timeout=600)
                m = re.search(r"matches (\d+) hash (\w+)", r.stdout)
                ans[arm] = m.groups() if m else ("ERR", r.stdout.strip()[:80])
            ref = ans.get("T")
            if not ref or ref[0] == "ERR":
                bad.append("ANSWER %s %s: today's arm T has no answer (%s)" % (c, sname, ref))
            for arm in arms:
                if ans[arm] != ref:
                    bad.append("ANSWER %s %s %s: %s != T %s" % (c, sname, arm, ans[arm], ref))
            samples = {arm: [] for arm in arms}
            sh(pin + [os.path.join(adir, "%s.T" % c), spath, "-r", "1", "-t", str(ms)], timeout=600)  # warm-up
            for rd in range(rounds):  # round-robin over arms, so drift spreads over every arm alike
                for arm in arms:
                    if ans[arm] != ref:
                        continue
                    exe = os.path.join(adir, "%s.%s" % (c, arm))
                    r = sh(pin + [exe, spath, "-r", str(reps), "-t", str(ms)], timeout=600)
                    m = re.search(r"passes (\d+) med_ns ([\d.]+) min_ns ([\d.]+) max_ns ([\d.]+)", r.stdout)
                    if m:
                        samples[arm].append(tuple(float(x) for x in m.groups()))
            for arm in arms:
                s = samples[arm]
                if not s:
                    rows.append([machine, c, role, sname, arm, forms[(c, arm)], ans[arm][0], ans[arm][1], "FAIL"] + ["-"] * 7)
                    continue
                med = statistics.median(x[1] for x in s)
                passes = int(s[-1][0])
                cyc = ins = "-"
                if perf:
                    exe = os.path.join(adir, "%s.%s" % (c, arm))
                    r = sh(["perf", "stat", "-x,", "-e", "cycles:u,instructions:u"] + pin + [exe, spath, "-n", str(passes)])
                    cm = re.search(r"^([\d.]+),[^,]*,cycles", r.stderr, re.M)
                    im = re.search(r"^([\d.]+),[^,]*,instructions", r.stderr, re.M)
                    if cm and im:
                        cyc = "%.0f" % (float(cm.group(1)) / passes)
                        ins = "%.0f" % (float(im.group(1)) / passes)
                nb = int(re.search(r"bytes (\d+)", sh([os.path.join(adir, "%s.%s" % (c, arm)), spath, "-n", "1"]).stdout).group(1))
                rows.append([machine, c, role, sname, arm, forms[(c, arm)], ans[arm][0], ans[arm][1], "ok",
                             "%.1f" % med, "%.1f" % min(x[2] for x in s), "%.1f" % max(x[3] for x in s),
                             "%.4f" % (med / nb), "", cyc, ins])
            tmed = [r for r in rows if r[1] == c and r[3] == sname and r[4] == "T" and r[8] == "ok"]
            for r in rows:
                if r[1] == c and r[3] == sname and r[8] == "ok" and tmed:
                    r[13] = "%.3f" % (float(r[9]) / float(tmed[0][9]))
            for r in rows:
                if r[1] == c and r[3] == sname:
                    print("\t".join(r), flush=True)
    hdr = ["machine", "cell", "role", "subject", "arm", "forms", "matches", "hash", "answer", "med_ns", "min_ns",
           "max_ns", "ns_per_B", "ratio_vs_T", "cyc_per_pass", "ins_per_pass"]
    with open(os.path.join(outdir, "cells_%s.tsv" % machine), "w") as f:
        f.write("\t".join(hdr) + "\n")
        for r in rows:
            f.write("\t".join(r) + "\n")

    # crossover kernels
    if "--no-xover" not in a:
        xo = B + "/xover"
        os.makedirs(xo, exist_ok=True)
        sh([sys.executable, "-I", HERE + "/gen_xover.py", xo + "/xover_kern.h"])
        r = sh([cc, "-O2", "-w", "-I" + xo, "-o", xo + "/xover", HERE + "/xover.c"])
        if r.returncode:
            bad.append("xover build: " + r.stderr[:300])
        else:
            chk = sh([xo + "/xover", "check"])
            print("job: " + chk.stdout.strip(), flush=True)
            if chk.returncode:
                bad.append("xover kernel check failed")
            args = ["1", "2"] if quick else ["5", "20"]
            r = sh(pin + [xo + "/xover"] + args, timeout=3600)
            open(os.path.join(outdir, "xover_%s.tsv" % machine), "w").write(r.stdout)

    for b in bad:
        print("job: PROBLEM " + b)
    print("job: %s rows=%d problems=%d" % ("DONE" if not bad else "RED", len(rows), len(bad)), flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

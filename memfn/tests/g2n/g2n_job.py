#!/usr/bin/env python3
"""g2n_job.py -- one G2-N pattern, end to end (D27-blinded author).

    python3 -I g2n_job.py --seed S --index I --work DIR --pcrec PCREC \
        --driver g2n_driver.c [--gen gen_g2n.py] [--subjects K]

Steps, for pattern I of seed S:
  1. generate it (gen_g2n.py --seed S --first I --count 1) into DIR/PID/;
  2. compile it twice with build/pcrec: -fmemfn-simd=armv8-a (prefix von)
     and -fno-memfn-simd (prefix voff), each under GNU timeout;
  3. read <PFX>_MEMFN_FORMS from each .c (the stamps live beside rx_info,
     match_api.md §6.3.10¶1) -- REACH = a token beginning "span-vector@";
  4. link the guard-page driver with BOTH artifacts at -O2 under gcc-16 and
     under clang (plain `gcc` on the Mac): both must build;
  5. the compile surface (extract §5): each artifact -c at -O2 under
     -march=armv8-a+nosimd and under -mgeneral-regs-only, with both
     compilers.  von must REFUSE iff its MEMFN_FORMS names an arm64 level
     (READING: any token carrying "@LEVEL" -- at armv8-a every rendered
     level is an arm64 one), and compile otherwise; voff must compile;
  6. run both drivers (GNU timeout), then check every answer of both arms,
     both placements, both compilers against python `re` and (where it
     applies) the scalar byte loop, the witnesses, and the address counts.

Writes DIR/res/PID.txt: one "P ..." summary line and zero or more
"FAIL ..." lines, a deterministic function of (S, I).  Exit status 0.

G2N_SABOTAGE (self-test only): expect = pattern 0's first expected answer is
corrupted; iff = the IFF expectation is inverted on every artifact; the
driver reads fault / noguard / hang itself.
"""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT = os.environ.get("G2N_TIMEOUT_BIN", "timeout")
CCS = [("gcc", "gcc-16"), ("clang", "gcc")]
SURFACE = [("nosimd", "-march=armv8-a+nosimd"), ("gro", "-mgeneral-regs-only")]


def run(cmd, tmo, **kw):
    try:
        p = subprocess.run([TIMEOUT, "-k", "5", str(tmo)] + cmd,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)
        return p.returncode, p.stdout, p.stderr
    except OSError as e:
        return 127, b"", str(e).encode()


def stamp(cfile, name):
    rx = re.compile(r'^#define\s+%s\s+"([^"]*)"' % re.escape(name))
    with open(cfile, "r", errors="replace") as f:
        for line in f:
            m = rx.match(line)
            if m:
                return m.group(1)
    return None


def names_arm64_level(forms):
    return forms not in (None, "none") and any("@" in t for t in forms.split(","))


def reaches(forms):
    return forms not in (None, "none") and any(t.startswith("span-vector@") for t in forms.split(","))


def shq(s):
    return "'" + s.replace("'", "'\\''") + "'"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--index", type=int, required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--pcrec", required=True)
    ap.add_argument("--subjects", type=int, default=240)
    a = ap.parse_args()
    sab = os.environ.get("G2N_SABOTAGE", "")

    pid = "%05d" % a.index
    d = os.path.join(a.work, pid)
    resd = os.path.join(a.work, "res")
    os.makedirs(resd, exist_ok=True)
    fails = []

    def finish(summary):
        with open(os.path.join(resd, pid + ".txt"), "w") as f:
            f.write(summary + (" FAIL" if fails else " ok") + "\n")
            for x in fails:
                f.write("FAIL %s %s\n" % (pid, x))

    rc, _, err = run([sys.executable, "-I", os.path.join(HERE, "gen_g2n.py"),
                      "--seed", str(a.seed), "--first", str(a.index), "--count", "1",
                      "--subjects", str(a.subjects), "--out", a.work], 600)
    if rc != 0:
        fails.append("generator rc=%d: %s" % (rc, err.decode(errors="replace").strip()[:500]))
        finish("P %s gen-failed" % pid)
        return
    with open(os.path.join(d, "pat.txt")) as f:
        pat, flags, fam, scal = [x.rstrip("\n") for x in f.readlines()[:4]]
    flags = flags.split()

    # 2. two arms
    arms = {}
    for arm, pfx, simd in (("on", "von", "-fmemfn-simd=armv8-a"), ("off", "voff", "-fno-memfn-simd")):
        cmd = [a.pcrec, simd] + flags + ["-p", pfx, "-o", os.path.join(d, pfx + ".c"), "--pattern", pat]
        rc, _, err = run(cmd, 120)
        arms[arm] = (rc, err.decode(errors="replace").strip().splitlines()[:1])
    if arms["on"][0] != 0 or arms["off"][0] != 0:
        if arms["on"][0] != 0 and arms["off"][0] != 0:
            finish("P %s fam=%s refused=1 reach=0 forms=- runs_on=0 answered_reach=0"
                   % (pid, fam))  # both refuse: outside the base tier pcrec accepts
            return
        fails.append("one arm refused the pattern %s: on rc=%d %s / off rc=%d %s"
                     % (shq(pat), arms["on"][0], arms["on"][1], arms["off"][0], arms["off"][1]))
        finish("P %s fam=%s refused=asym reach=0 forms=- runs_on=0 answered_reach=0" % (pid, fam))
        return

    # 3. stamps
    forms_on = stamp(os.path.join(d, "von.c"), "VON_MEMFN_FORMS")
    forms_off = stamp(os.path.join(d, "voff.c"), "VOFF_MEMFN_FORMS")
    if forms_on is None:
        fails.append("no VON_MEMFN_FORMS stamp")
    if forms_off != "none":
        fails.append("-fno-memfn-simd artifact's MEMFN_FORMS is %r, not \"none\"" % forms_off)
    reach = reaches(forms_on)

    # 4. drivers
    built = {}
    for tag, cc in CCS:
        exe = os.path.join(d, "drv_" + tag)
        rc, _, err = run([cc, "-O2", "-I" + d, os.path.join(HERE, "g2n_driver.c"),
                          os.path.join(d, "von.c"), os.path.join(d, "voff.c"), "-o", exe], 300)
        built[tag] = rc == 0
        if rc != 0:
            fails.append("driver does not build under %s -O2 (rc=%d): %s"
                         % (cc, rc, err.decode(errors="replace").strip().splitlines()[:1]))

    # 5. compile surface
    surface_refused = 0
    must_refuse = names_arm64_level(forms_on)
    if sab == "iff":
        must_refuse = not must_refuse
    for pfx in ("von", "voff"):
        for tag, cc in CCS:
            for ftag, fl in SURFACE:
                obj = os.path.join(d, "%s_%s_%s.o" % (pfx, tag, ftag))
                rc, _, _ = run([cc, "-O2", fl, "-c", os.path.join(d, pfx + ".c"), "-o", obj], 300)
                if rc == 124 or rc == 137:
                    fails.append("compile surface: %s %s %s timed out" % (pfx, cc, fl))
                    continue
                refused = rc != 0
                if refused:
                    surface_refused += 1
                want = must_refuse if pfx == "von" else False
                if refused != want:
                    fails.append("compile surface IFF: %s.c (MEMFN_FORMS %r) under %s %s %s, expected %s"
                                 % (pfx, forms_on if pfx == "von" else forms_off, cc, fl,
                                    "REFUSED" if refused else "COMPILED",
                                    "refuse" if want else "compile"))

    # 6. run + check
    exp = {}
    with open(os.path.join(d, "expect.txt")) as f:
        for line in f:
            p = line.split()
            exp[int(p[1])] = p[2:]
    if sab == "expect" and a.index == 0 and 0 in exp:
        exp[0] = ["s0=999,999"] + exp[0][1:]
    sca = None
    if scal == "scalar":
        sca = {}
        with open(os.path.join(d, "scalar.txt")) as f:
            for line in f:
                p = line.split()
                sca[int(p[1])] = p[2:]
    subj_bytes = {}
    with open(os.path.join(d, "cases.txt")) as f:
        for line in f:
            p = line.split()
            subj_bytes[int(p[1])] = (p[3], p[2])  # (hex, startpos)
    nsub = len(exp)

    runs_on = 0
    answered_on = 0
    outs = {}
    env = dict(os.environ)
    for tag, cc in CCS:
        if not built.get(tag):
            continue
        exe = os.path.join(d, "drv_" + tag)
        rc, out, err = run([exe, pid, os.path.join(d, "cases.txt")], 600, env=env)
        out = out.decode(errors="replace")
        outs[tag] = out
        if rc == 124 or rc == 137:
            fails.append("driver %s timed out (GNU timeout)" % tag)
        lines = out.splitlines()
        if "WITNESS LOW faulted" not in lines or "WITNESS HIGH faulted" not in lines:
            fails.append("driver %s: self-witness missing (a guard that does not fault proves nothing)" % tag)
        for ln in lines:
            if ln.startswith("FAULT ") or ln.startswith("HANG "):
                fails.append("driver %s: %s" % (tag, ln))
        tl = [ln for ln in lines if ln.startswith("T ")]
        if len(tl) != 1:
            fails.append("driver %s: no trailer (rc=%d)" % (tag, rc))
        else:
            kv = dict(x.split("=") for x in tl[0].split()[1:])
            want = nsub * 6
            if int(kv["subjects"]) != nsub:
                fails.append("driver %s drove %s subjects, %d generated" % (tag, kv["subjects"], nsub))
            for pl in ("low", "high"):
                if int(kv["driven_" + pl]) != want or int(kv["flush_" + pl]) != want:
                    fails.append("driver %s %s placement: driven=%s flush=%s, generated runs=%d"
                                 % (tag, pl.upper(), kv["driven_" + pl], kv["flush_" + pl], want))
        if rc not in (0, 1, 124, 137) and not any(f.startswith("driver %s" % tag) for f in fails):
            fails.append("driver %s exit %d" % (tag, rc))
        seen = set()
        for ln in lines:
            if not ln.startswith("R "):
                continue
            p = ln.split()
            idx, place, arm = int(p[1]), p[2], p[3]
            got = p[4:]
            seen.add((idx, place, arm))
            ok = True
            if exp.get(idx) != got:
                ok = False
                sh, sp = subj_bytes[idx]
                fails.append("FINDING vs re: pattern=%s flags=%s arm=%s cc=%s placement=%s subject_hex=%s "
                             "startpos=%s got=%s re=%s"
                             % (shq(pat), " ".join(flags) or "-", arm, cc, place, sh, sp,
                                " ".join(got), " ".join(exp.get(idx, ["?"]))))
            if sca is not None and sca.get(idx) != got:
                ok = False
                sh, sp = subj_bytes[idx]
                fails.append("FINDING vs scalar: pattern=%s arm=%s cc=%s placement=%s subject_hex=%s "
                             "got=%s scalar=%s" % (shq(pat), arm, cc, place, sh, " ".join(got),
                                                   " ".join(sca.get(idx, ["?"]))))
            if arm == "on":
                runs_on += 1
                if ok:
                    answered_on += 1
        want_rows = {(i, pl, ar) for i in exp for pl in ("LOW", "HIGH") for ar in ("on", "off")}
        missing = want_rows - seen
        if missing:
            fails.append("driver %s: %d expected result rows missing" % (tag, len(missing)))
    if len(outs) == 2:
        r1 = [l for l in outs["gcc"].splitlines() if l.startswith("R ")]
        r2 = [l for l in outs["clang"].splitlines() if l.startswith("R ")]
        if r1 != r2:
            fails.append("gcc-16 and clang drivers answer differently")
    if len(fails) > 12:
        n = len(fails)
        fails[:] = fails[:12] + ["... %d more failure lines for this pattern" % (n - 12)]
    finish("P %s fam=%s refused=0 reach=%d forms=%s runs_on=%d answered_reach=%d surface_refused=%d"
           % (pid, fam, 1 if reach else 0, forms_on, runs_on, answered_on if reach else 0,
              surface_refused))
    if not os.environ.get("G2N_KEEP"):
        for fn in os.listdir(d):
            if fn.endswith(".o") or fn.startswith("drv_"):
                try:
                    os.remove(os.path.join(d, fn))
                except OSError:
                    pass


if __name__ == "__main__":
    main()

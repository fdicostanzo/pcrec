#!/usr/bin/env python3
# gen.py -- u2fd27 generator/runner.
# Usage: python3 tests/checkers_d27/gen.py [BUILD_DIR] [--only PROMISE_PREFIX] [-j N] [--out DIR] [--record]
# Needs BUILD_DIR/pcrec-harness and BUILD_DIR/pcrec, gcc, python3, libpcre2-8.so.0 (10.46).
# Writes cells.tsv, findings.tsv, summary.txt into --out DIR (or $U2F_OUT; default: a directory under the
# pcrec temp root, never the source tree; `make test-checkers-d27` names its own). Exit 0 iff every cell holds
# and no promise group has fewer cells than the committed summary.txt records (the cell-count floor);
# 1 = cells not holding or a group below its floor; 2 = a HARNESS error (a unit raised; named in findings.tsv).
# --record: the one way to rewrite the COMMITTED findings.tsv / summary.txt (beside this file) = re-pin the floor.
# It needs a full run (no --only) with every cell holding, and skips the floor check (it IS the re-pin).
import os, sys, re, subprocess, shutil, tempfile, collections, random, threading, traceback
sys.dont_write_bytecode = True      # a run writes only under the temp root (r187 F11)
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib, cases

args = sys.argv[1:]
only = None
jobs = 4
if "--only" in args:
    i = args.index("--only"); only = args[i + 1]; del args[i:i + 2]
if "-j" in args:
    i = args.index("-j"); jobs = int(args[i + 1]); del args[i:i + 2]
# the temp root, by scripts/tmpdir.sh's rule (PCREC_TMPDIR, default /var/tmp/pcrec-<user>); never /tmp
TMPROOT = os.environ.get("PCREC_TMPDIR") or "/var/tmp/pcrec-" + __import__("pwd").getpwuid(os.getuid()).pw_name
record = "--record" in args
if record:
    args.remove("--record")
OUT = os.environ.get("U2F_OUT") or os.path.join(TMPROOT, "checkers_d27-out")
if "--out" in args:
    i = args.index("--out"); OUT = args[i + 1]; del args[i:i + 2]
if record:
    if only is not None:
        sys.exit("gen.py: --record needs a full run (no --only): it re-pins the per-promise cell-count floor")
    OUT = HERE
os.makedirs(OUT, exist_ok=True)
BUILD = os.path.abspath(args[0]) if args else os.path.abspath(os.path.join(HERE, "..", "..", "build"))
SCR = os.environ.get("U2F_SCRATCH") or os.path.join(TMPROOT, "scratch", "checkers_d27")
os.makedirs(SCR, exist_ok=True)
WORK = tempfile.mkdtemp(prefix="run", dir=SCR)
if not lib.oracle_ok():
    sys.stderr.write("gen.py: WARNING: libpcre2 is %r, the cells were verified against %s\n"
                     % (lib.oracle_version(), lib.ORACLE_VERSION))
HARNESS_ROWS = []          # rows for units that raised: the run is a HARNESS error (exit 2), named per unit
ABORT = threading.Event()  # set after MAX_HARNESS_ERRORS: queued units return at once instead of timing out one by one
MAX_HARNESS_ERRORS = 20
GIVEUPS = collections.Counter()   # P9 size-band-vm give-ups, recorded into summary.txt (r187 F9)
OFF_RE = re.compile(r"\(pattern offset (\d+)\)")


def esc(b):
    return "".join(chr(c) if 32 <= c < 127 and chr(c) not in "\\\t" else "\\x%02x" % c for c in b)


def row(p, pat, fl, subj, frm, mode, exp, obs, eng, holds, note=""):
    return [p, pat.replace("\n", "\\n"), " ".join(fl), subj, str(frm), mode, str(exp), str(obs), eng or "",
            "Y" if holds else "N", note]


def guarded(promise, pat, flags, fn):
    """run one unit; an exception becomes a failing HARNESS row naming promise/pattern/flags, not a bare traceback"""
    if ABORT.is_set():
        return []
    try:
        return fn()
    except Exception as e:
        tb = traceback.extract_tb(e.__traceback__)[-1]
        r = row(promise, pat, flags, "<harness error>", "-", "-", "no exception",
                "%s: %s (%s:%d)" % (type(e).__name__, str(e)[:120], os.path.basename(tb.filename), tb.lineno),
                None, False, "HARNESS")
        HARNESS_ROWS.append(r)
        if len(HARNESS_ROWS) >= MAX_HARNESS_ERRORS:
            ABORT.set()
        return [r]


def first_la(pat):
    m = re.search(r"\(\?(?:<=|<!|=|!)", pat)
    return m.start() if m else None


def run_case(idx, cs):
    rows = []
    pat, fl, p = cs["pat"], cs["fl"], cs["p"]
    utf = "utf8" in fl
    ucp = "--ucp" in fl
    ci = "-i" in fl
    p2 = lib.P2(pat, utf, ucp, ci)
    if cs.get("only_subs"):
        subs = list(cs.get("subs", []))
    else:
        ss, rnd = lib.make_subjects(pat, cs.get("alpha"), cs.get("extra", ""), cs.get("nrand", 40))
        subs = []
        for s in ss:
            for f in lib.froms_for(len(s), rnd):
                subs.append((s, f))
        subs += cs.get("subs", [])
    bsubs = [(s.encode("utf-8"), len(s[:f].encode("utf-8"))) for s, f in subs]
    equiv = None
    exp_ans = None
    if not p2.err:
        exp_ans = [p2.match(b, f) for b, f in bsubs]
    elif cs.get("s1_equiv"):
        equiv = lib.P2(cs["s1_equiv"], utf, ucp, ci)
        if not equiv.err:
            exp_ans = [equiv.match(b, f) for b, f in bsubs]
    for mode in ("lever", "default"):
        want = cs["lev"] if mode == "lever" else cs["dfl"]
        key = "c%d_%s" % (idx, mode)
        c = lib.compile_case(BUILD, WORK, key, pat, fl, mode, cs.get("eng"))
        refused = (c.rc != 0)
        obs_eng = "refuse" if refused else c.engine
        ok = True
        note = ""
        if c.broken:
            # neither a clean artifact nor a clean refusal: never holds, whatever the cell expects (r187 F1)
            rows.append(row(p, pat, fl + ([cs["eng"]] if cs.get("eng") else []), "<engine>", "-", mode,
                            want if want else "-", "broken: %s %s" % (c.broken, c.err.split("\n")[-1][:140]),
                            c.engine, False, "broken compile: " + c.broken))
            continue
        if want in ("dfa", "vm"):
            ok = (not refused) and c.engine == want
        elif want == "refuse":
            ok = refused and not c.outfile
            if ok and c.rc != 1:
                ok = False
                note = "exit %d" % c.rc
            m = OFF_RE.search(c.err)
            if ok and cs.get("msg_has") and cs["msg_has"] not in c.err:
                ok = False
                note = "refusal lacks %r" % cs["msg_has"]
            if ok and not m:
                ok = False
                note = "no pattern offset in diagnostic"
            elif ok and m and not cs.get("no_off"):
                n = int(m.group(1))
                offs = cs.get("offs")
                if cs.get("off_first_lookaround") or (offs is None and cs.get("off_re")):
                    offs = [first_la(pat)]
                if offs is not None and n not in offs:
                    ok = False
                    note = "offset %d not in %s" % (n, offs)
        elif want == "ok":
            ok = not refused
        if cs.get("only_default_check") and mode == "lever":
            ok = True
        why_re = cs.get("why_lev" if mode == "lever" else "why_dfl")
        if why_re and ok and want == "vm":
            m = re.search(why_re, c.why or "")
            if not m:
                ok = False
                note = "why=%r" % c.why
            elif cs.get("offs") and int(m.group(1)) not in cs["offs"]:
                ok = False
                note = "why offset %s not in %s" % (m.group(1), cs["offs"])
        if refused and want in ("?", None) and not p2.err:
            note = ("refused where nothing promises it: " + c.err.split("\n")[-1][:120]).strip()
        rows.append(row(p, pat, fl + ([cs["eng"]] if cs.get("eng") else []), "<engine>", "-", mode,
                        want if want else "-",
                        obs_eng + ((" why=" + c.why) if c.why else "")
                        + (" err=" + c.err.split("\n")[-1][:140] if refused else ""),
                        c.engine, ok, note))
        if refused or c.binary is None:
            continue
        obs = lib.run_subjects(c, bsubs)
        if exp_ans is None:
            for (b, bf), o in zip(bsubs, obs):
                rows.append(row(p, pat, fl, esc(b), bf, mode, "libpcre2 refuses (err %d)" % p2.err, o, c.engine,
                                p == "S1", "exempt S1" if p == "S1" else "pcrec accepts, libpcre2 refuses"))
        else:
            for (b, bf), e, o in zip(bsubs, exp_ans, obs):
                rows.append(row(p, pat, fl, esc(b), bf, mode, e, o, c.engine, e == o or (e.startswith("e") and o.startswith("g")), "both error" if (e != o and e.startswith("e") and o.startswith("g")) else ""))
    p2.free()
    if equiv:
        equiv.free()
    return rows


def facts_of(pat, mode):
    H = os.path.join(BUILD, "pcrec-harness")
    cmd = ["nice", "-n", "19", H, "-p", "rx", "--features", "all"] + \
        (["--harness=product"] if mode == "lever" else []) + ["--emit-facts", "--pattern", pat]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return "timeout"
    val = None
    for ln in r.stdout.decode().split("\n"):
        f = ln.split("\t")
        if len(f) > 6 and f[1] == "never_matches":
            val = f[6]
    return val


def p8_extra():
    rows = []
    seen = set()
    probes = [s.encode() for s in ["", "a", "b", "ab", "ba", "abc", "aab", "xay", "cb", "abab", "ac", "aa", "abcd",
                                   "xyz", "z", "bc", "c", "ca", "abb", "bab"]]
    for cs in [c for c in cases.C if c.get("nm")]:
        pat = cs["pat"]
        if pat in seen:
            continue
        seen.add(pat)
        p2 = lib.P2(pat)
        never = True
        for s in probes:
            for f in range(len(s) + 1):
                if p2.match(s, f) != "n":
                    never = False
        p2.free()
        c = lib.compile_case(BUILD, WORK, "f%d" % len(seen), pat, [], "lever", None)
        vl = facts_of(pat, "lever")
        vd = facts_of(pat, "default")
        if pat in ("ab(?<=cb)", "(?=ab)ac"):
            rows.append(row("P8", pat, [], "<facts never_matches>", "-", "lever", "empty-machine", vl, c.engine,
                            vl == "empty-machine"))
            rows.append(row("P8", pat, [], "<facts never_matches>", "-", "default", "no", vd, None, vd == "no"))
            rows.append(row("P8", pat, [], "<RX_DFA_SCAN>", "-", "lever", "empty", c.scan, c.engine, c.scan == "empty"))
        elif never:
            rows.append(row("P8", pat, [], "<facts never_matches>", "-", "lever",
                            "empty-machine (inferred from promise: never matches)", vl, c.engine,
                            vl == "empty-machine", "inferred"))
            rows.append(row("P8", pat, [], "<RX_DFA_SCAN>", "-", "lever", "empty (inferred)", c.scan, c.engine,
                            c.scan == "empty", "inferred"))
        else:
            rows.append(row("P8", pat, [], "<facts never_matches>", "-", "lever", "info: not never-matching on probes",
                            vl, c.engine, True, "info"))
    return rows


def p1_run(argv, outc):
    """run one compiler; -> (rc, stderr text). The output files are deleted first so a failed run cannot leave a
    stale artifact behind for the comparison to read (r187 F4)."""
    for ext in (".c", ".h"):
        try:
            os.unlink(outc[:-2] + ext)
        except FileNotFoundError:
            pass
    try:
        r = subprocess.run(argv, capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    return r.returncode, r.stderr.decode("utf-8", "replace")


def p1_rows():
    rows = []
    B = BUILD
    o = os.path.join(WORK, "p1.c")
    rc, err = p1_run([os.path.join(B, "pcrec"), "--features", "all", "--harness=product", "-p", "rx", "-o", o,
                      "--pattern", "a(?=bc)"], o)
    ok = rc == 1 and not os.path.exists(o)
    rows.append(row("P1", "a(?=bc)", ["--harness=product"], "<build/pcrec refuses lever>", "-", "pcrec",
                    "exit 1, no output", "exit %d: %s" % (rc, err[:80].strip()), None, ok))
    for n, (pat, flg) in enumerate([("a(?=bc)", []), ("(?<=ab)c", []), ("x(?<=a|bc)y", ["-i"]),
                                    ("a(?=bc)", ["-e", "utf8"]), ("(a)(?=b)", []), ("(?<=ab)c|^d", [])]):
        # the two artifacts share one file name in two directories, so their text (and #include line) is
        # directly comparable; both exit codes must be 0 and both .c and .h must exist and agree
        dh = os.path.join(WORK, "p1h%d" % n)
        dp = os.path.join(WORK, "p1p%d" % n)
        os.makedirs(dh, exist_ok=True)
        os.makedirs(dp, exist_ok=True)
        oh, op = os.path.join(dh, "p1.c"), os.path.join(dp, "p1.c")
        rch, errh = p1_run([os.path.join(B, "pcrec-harness"), "--features", "all", "-p", "rx", "-o", oh] + flg +
                           ["--pattern", pat], oh)
        rcp, errp = p1_run([os.path.join(B, "pcrec"), "--features", "all", "-p", "rx", "-o", op] + flg +
                           ["--pattern", pat], op)
        note = ""
        same = False
        if rch != 0 or rcp != 0:
            obs = "NOT COMPARED: exit harness %d, pcrec %d" % (rch, rcp)
            note = "a compile failed: " + (errh if rch else errp).strip().split("\n")[-1][:100]
        else:
            ra, rb = [], []
            for ext in (".c", ".h"):
                for d, acc in ((dh, ra), (dp, rb)):
                    f = os.path.join(d, "p1" + ext)
                    acc.append(open(f, encoding="utf-8", errors="replace").read().replace(d, "<D>")
                               if os.path.exists(f) else None)
            if None in ra or None in rb:
                obs = "NOT COMPARED: artifact missing (.c/.h harness %s, pcrec %s)" % (
                    ["y" if x is not None else "n" for x in ra], ["y" if x is not None else "n" for x in rb])
            else:
                same = ra == rb
                obs = "identical" if same else "DIFFERENT (%s)" % "+".join(
                    e for e, x, y in zip((".c", ".h"), ra, rb) if x != y)
        rows.append(row("P1", pat, flg, "<default harness artifact == build/pcrec artifact (.c and .h)>", "-", "default",
                        "identical", obs, None, same, note))
    return rows


SIZE_CAP = 1000000


def p9_band(N):
    # extract 3.6: "N <= 21 dfa; N = 22..31 the emitted-size cap; N >= 32 the state cap"
    return "dfa" if N <= 21 else ("size" if N <= 31 else "state")


def p9_rows():
    rows = []
    res = {}
    Ns = list(range(4, 41))
    sizere = re.compile(r"^dfa over the emitted-size cap: (\d+) bytes \(limit (\d+)\) at pattern offset 0$")
    refre = re.compile(r"^pcrec: pattern too large: (\d+) bytes of emitted C source \(limit (\d+), .*\).*\(pattern offset 0\)$", re.S)
    statewhy = "dfa overflowed: >32000 states at pattern offset 0"
    staterefuse = "pcrec: pattern too complex for the DFA engine (>32000 states; try --engine=vm) (pattern offset 0)"

    def comp(N, eo):
        pat = cases.SIZE_TMPL % (N, N, N)
        return (N, eo), lib.compile_case(BUILD, WORK, "p9_%d_%s" % (N, eo[9:]), pat, [], "lever", eo, timeout=300)
    with ThreadPoolExecutor(jobs) as ex:
        for k, c in ex.map(lambda t: comp(*t), [(N, eo) for N in Ns for eo in ("--engine=auto", "--engine=dfa")]):
            res[k] = c
    for N in Ns:
        pat = cases.SIZE_TMPL % (N, N, N)
        ca = res[(N, "--engine=auto")]
        cd = res[(N, "--engine=dfa")]
        band = p9_band(N)
        # ---- --engine=auto
        if band == "dfa":
            exp = "exit 0, engine dfa"
            ok = ca.rc == 0 and ca.engine == "dfa"
        elif band == "size":
            exp = ("exit 0, engine vm, RX_ENGINE_SEL size-cap-retry, RX_VM_PREFILTER none, why 'dfa over the emitted-size cap: N bytes "
                   "(limit 1000000) at pattern offset 0' with N > 1000000")
            m = sizere.match(ca.why or "")
            ok = bool(ca.rc == 0 and ca.engine == "vm" and ca.sel == "size-cap-retry" and ca.prefilter == "none" and m
                      and int(m.group(2)) == SIZE_CAP and int(m.group(1)) > SIZE_CAP)
        else:
            exp = "exit 0, engine vm, why '%s'" % statewhy
            ok = ca.rc == 0 and ca.engine == "vm" and ca.why == statewhy
        obs = ("refuse: " + ca.err.split("\n")[-1][:160]) if ca.rc else "%s sel=%s prefilter=%s why=%s" % (ca.engine, ca.sel, ca.prefilter, ca.why)
        rows.append(row("P9", pat, ["--engine=auto"], "<engine>", "-", "lever", exp, obs, ca.engine, ok, "N=%d band=%s" % (N, band)))
        # ---- --engine=dfa
        last = cd.err.strip().split("\n")[-1]
        rm = refre.match(last)
        if band == "dfa":
            exp = "exit 0, engine dfa"
            ok = cd.rc == 0 and cd.engine == "dfa"
        elif band == "size":
            exp = "refused exit 1: pcrec: pattern too large: N bytes of emitted C source (limit 1000000, ...) ... (pattern offset 0), N > 1000000"
            ok = cd.rc == 1 and not cd.outfile and bool(rm) and int(rm.group(2)) == SIZE_CAP and int(rm.group(1)) > SIZE_CAP
        else:
            exp = "refused exit 1: " + staterefuse
            ok = cd.rc == 1 and not cd.outfile and last == staterefuse
        obs = ("refuse(rc=%d): " % cd.rc + last[:200]) if cd.rc else "%s" % cd.engine
        rows.append(row("P9", pat, ["--engine=dfa"], "<engine/refusal>", "-", "lever", exp, obs, cd.engine, ok, "N=%d band=%s" % (N, band)))
        # ---- answers on every artifact that exists
        for tag, c in (("auto", ca), ("dfa", cd)):
            if c.binary is None:
                continue
            giveup_ok = (tag == "auto" and band == "size" and c.engine == "vm")
            p2 = lib.P2(pat)
            rnd = random.Random(N)
            subj = []
            for _ in range(25):
                n = rnd.randint(max(0, N - 3), N + 6)
                subj.append("".join(rnd.choice("abcdxz") for _ in range(n)))
            subj += ["x" * (N + 1) + "b", "x" * (N - 1) + "bd", "x" * N + "a", "x" * (N - 1) + "a", "x" * N + "c",
                     "x" * (N + 5) + "d", "x" * N + "bd", "a" + "x" * N + "b", "ab" * N]
            items = [(s.encode(), f) for s in subj for f in (0, len(s) // 2, len(s))]
            exp = [p2.match(b, f) for b, f in items]
            obs = lib.run_subjects(c, items)
            for (b, f), e, o in zip(items, exp, obs):
                if giveup_ok:
                    GIVEUPS["cells"] += 1
                    GIVEUPS["giveups"] += o.startswith("g")
                good = e == o or (giveup_ok and o.startswith("g") and not e.startswith("e"))
                rows.append(row("P9", pat, ["--engine=" + tag], esc(b), f, "lever", e, o, c.engine, good,
                                "N=%d%s" % (N, " (size-band vm: give-up allowed)" if giveup_ok and o.startswith("g") else "")))
            p2.free()
    # default (no lever) contrast, size band and state band
    for N in (24, 32):
        pat = cases.SIZE_TMPL % (N, N, N)
        c = lib.compile_case(BUILD, WORK, "p9d%d" % N, pat, [], "default", None, timeout=300)
        p2 = lib.P2(pat)
        items = [(b"x" * (N + 1) + b"b", 0), (b"x" * (N - 1) + b"bd", 0)]
        exp = [p2.match(b, f) for b, f in items]
        obs = lib.run_subjects(c, items) if c.binary else ["refused"] * 2
        for (b, f), e, o in zip(items, exp, obs):
            good = e == o
            rows.append(row("P9", pat, [], esc(b), f, "default", e, o, c.engine, good, "N=%d default contrast" % N))
        p2.free()
    return rows


def read_floor():
    """{promise: cells} from the committed summary.txt (the pin); {} if there is none yet. Comment lines and the
    TOTAL line are not groups."""
    fl = {}
    try:
        for ln in open(os.path.join(HERE, "summary.txt")):
            f = ln.rstrip("\n").split("\t")
            if len(f) >= 2 and f[0] != "TOTAL" and not f[0].startswith("#"):
                fl[f[0]] = int(f[1])
    except FileNotFoundError:
        pass
    return fl


def pool_map(units):
    """units: list of (promise, pat, flags, fn). Runs them on the pool; on ANY abort (an exception that escapes
    guarded(), KeyboardInterrupt) the queued units are cancelled at once rather than all run to completion."""
    out = []
    ex = ThreadPoolExecutor(jobs)
    try:
        futs = [ex.submit(guarded, pr, pt, fl, fn) for pr, pt, fl, fn in units]
        for f in futs:
            out += f.result()
    finally:
        ex.shutdown(wait=True, cancel_futures=True)
    return out


def main():
    selected = [(i, c) for i, c in enumerate(cases.C) if only is None or c["p"].startswith(only)]
    allrows = pool_map([(c["p"], c["pat"], c["fl"], (lambda i=i, c=c: run_case(i, c))) for i, c in selected])
    if only is None or only.startswith("P8"):
        allrows += guarded("P8", "<p8_extra>", [], p8_extra)
    if only is None or only.startswith("P1"):
        allrows += guarded("P1", "<p1_rows>", [], p1_rows)
    if only is None or only.startswith("P9"):
        allrows += guarded("P9", "<p9_rows>", [], p9_rows)
    hdr = ["promise", "pattern", "flags", "subject", "from", "mode", "expected", "observed", "engine", "holds", "note"]
    bad = [r for r in allrows if r[9] == "N"]
    cnt = {}
    for r in allrows:
        k = r[0]
        cnt.setdefault(k, [0, 0])
        cnt[k][0] += 1
        cnt[k][1] += (r[9] == "N")
    # the cell-count floor: a group with FEWER cells than the committed summary.txt pins is red, so a group
    # (or part of one) that silently vanished -- cells dropped by a refusal, a skipped compile -- cannot pass.
    # More cells than pinned is fine; re-pin deliberately with --record.
    floorrows = []
    if not record and not ABORT.is_set():
        for k, n in sorted(read_floor().items()):
            if only is not None and not k.startswith(only):
                continue
            got = cnt.get(k, [0, 0])[0]
            if got < n:
                floorrows.append(row(k, "<cell-count floor>", [], "-", "-", "-", ">= %d cells (summary.txt)" % n,
                                     "%d cells" % got, None, False, "cells vanished; re-pin only after reading why"))
    bad += floorrows
    with open(os.path.join(OUT, "cells.tsv"), "w") as f:
        f.write("\t".join(hdr) + "\n")
        for r in allrows:
            f.write("\t".join(x.replace("\t", "\\t") for x in r) + "\n")
    with open(os.path.join(OUT, "findings.tsv"), "w") as f:
        f.write("\t".join(hdr) + "\n")
        for r in bad:
            f.write("\t".join(x.replace("\t", "\\t") for x in r) + "\n")
    if record and bad:
        sys.stderr.write("gen.py: --record refused to be believed: %d cells not holding; summary.txt written anyway "
                         "for inspection, DO NOT commit it\n" % len(bad))
    with open(os.path.join(OUT, "summary.txt"), "w") as f:
        for k, (n, b) in sorted(cnt.items()):
            f.write("%s\t%d\t%d\n" % (k, n, b))
        f.write("TOTAL\t%d\t%d\n" % (len(allrows), sum(b for _, b in cnt.values())))
        if GIVEUPS["cells"]:
            f.write("# P9 size-band vm answer cells that were a give-up: %d of %d (a give-up is allowed per subject; "
                    "all of them is not a floor yet -- the extract states none)\n" % (GIVEUPS["giveups"], GIVEUPS["cells"]))
    print("cells %d, not holding %d%s" % (len(allrows), len(bad),
          ", harness errors %d%s" % (len(HARNESS_ROWS), " (ABORTED early)" if ABORT.is_set() else "")
          if HARNESS_ROWS else ""))
    if HARNESS_ROWS:
        return 2
    return 0 if not bad else 1


rc = 2
try:
    rc = main()
except BaseException:
    traceback.print_exc()
    sys.stderr.write("gen.py: HARNESS ERROR outside any unit (exit 2)\n")
finally:
    shutil.rmtree(WORK, ignore_errors=True)
sys.exit(rc)

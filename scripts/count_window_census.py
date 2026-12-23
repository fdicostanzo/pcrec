#!/usr/bin/env python3
"""Count-window / read-window margin census (lane mechrot, class B of the 2026-12-09/10
mech-rot finds; the S3909 shape).

THE CLASS: a mech row whose witness is a COUNT row (a charge window `lo..hi`) or a READ row
(a doubling ratio `max`) of tests/core/product_check.c. The row's SAB_REACH_POP only proves
the case EXISTS; it never proves the PLANT moves the measured value out of the window. After
U3 step 1 R1 the S3909 plant's effect on its K=512 row fell to +2 on 1,323,030 against a
+-7% window: the row read UNDETECTED. The effect is a function of (clean build, plant build),
so it needs two BUILDS of product_check; nothing static can know it.

THIS TOOL, two parts:
  (none) | --list   STATIC (a pure parse, seconds, no build): every count row with a window and
                    every read row of product_check.c, its window half-width as a percent of its
                    midpoint, and the mech rows whose SAB_REACH_POP lands on it (matched by
                    searching the row's REACH_POP regex in the entry's source text and in its
                    joined pattern). A population ratchet: exit 1 if fewer window rows, fewer window
                    rows with a reaching mech row, or fewer distinct mech rows reaching a window
                    are read than the floors below (the parse broke, or a row lost its witness),
                    or if a row's window is wider than --max-halfwidth (default 100 = no limit).
  --margin ROW CLEAN_LOG PLANT_LOG
                    MEASURED (inputs need box builds): CLEAN_LOG and PLANT_LOG are the outputs of
                    `build/.../product_check counts` run on the clean tree and on the tree with
                    ROW's plant applied (`tests/mech/run_sabotage_matrix.sh` keeps the plant's
                    build; or apply the row by hand in a scratch worktree). For every window row
                    ROW reaches it prints clean value, plant value, the window, and the plant's
                    DISTANCE PAST THE NEAREST EDGE (units and percent of the window width);
                    verdict MARGIN-OK when the plant is outside the window by at least
                    --min-margin-pct (default 1) of the window width, THIN when outside by less,
                    INSIDE when inside (the row would read UNDETECTED), and a clean value near
                    an edge is reported as CLEAN-NEAR-EDGE. Exit 1 on any INSIDE or THIN.

Run the margin mode on a row only when the box is free (it needs two builds and a `counts` run,
~10-60 s each); do NOT sweep all rows without the owner's go -- the matrix does that. A
per-PR form that is cheap: --list alone (the population ratchet) is wired nowhere per PR
because its only judgement would be the window width, which says nothing about the plant's
effect; the measured form is the only one that can see S3909's class. Recommendation: run
`--margin` on every row that names a count/read window in the same change that re-pins the
window or lands an effect-shrinking change (RUNS.md names the matrix command), and cite its
output in the report.

Blind spots: a reverse row's window is read from its `charged` figure only (its interned /
resolve / minimized pins are exact and need no margin); a case reaching a `cases[]` row (not a
count/read row) is out of scope (its pin is exact); the REACH_POP-to-entry match is textual.
Exit 0 green, 1 flagged, 2 cannot read. `--selftest` holds the parser and the verdicts."""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PC = os.path.join(HERE, "tests/core/product_check.c")
SABDIR = os.path.join(HERE, "tests/mech/sabotages")
FLOOR_WINDOWS = 7    # measured 2026-12-10 on main: 6 count + 1 read; the parse collapsing is the failure
# Window rows with a reaching mech row. Was 5 while S3909 and S3911 sat on two rows; the ruled re-aims 9b47aaa12
# (S3909) and 8b4d5cd87 (S3911) put both on the 8-node row, so 4 rows. No mech row lost its witness.
FLOOR_REACHING = 4
FLOOR_MECH = 5       # distinct mech rows reaching a window row: S3866 S3904 S3909 S3911 S3912 (one losing its row is red)


def parse_entries(src, array_re):
    """Entries of the C array whose declaration matches array_re: a list of
    (joined_string_fields, other_tokens, raw_text). Comments are skipped; strings are
    concatenated while adjacent; braces inside strings do not count."""
    m = re.search(array_re, src)
    if not m:
        return None
    i, n = m.end(), len(src)
    depth, ents, cur = 0, [], None
    while i < n:
        c = src[i]
        if src.startswith("/*", i):
            i = src.index("*/", i) + 2
            continue
        if src.startswith("//", i):
            i = src.index("\n", i)
            continue
        if c == '"':
            j = i + 1
            while src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            if cur is not None:
                cur["strs"].append(src[i + 1:j])
                cur["raw"].append(src[i:j + 1])
            i = j + 1
            continue
        if c == "{":
            depth += 1
            if depth == 1:
                cur = {"strs": [], "toks": "", "raw": [], "start": i}
            i += 1
            continue
        if c == "}":
            depth -= 1
            i += 1
            if depth == 0 and cur is not None:
                cur["span"] = src[cur["start"]:i]
                ents.append(cur)
                cur = None
            elif depth < 0:
                break
            continue
        if cur is not None:
            cur["toks"] += c
        i += 1
    return ents


def unescape(s):
    return s.replace('\\\\', '\\').replace('\\"', '"')


def read_bound(toks, defines):
    """The ratio bound of a reads[] entry from its non-string tokens: a READ_RATIO* #define or a number.
    None when neither (never a placeholder: a bound of -1 made --margin call every plant outside it)."""
    words = re.findall(r"[A-Za-z_]\w*|\d+(?:\.\d+)?", toks)
    for w in words:
        if w in defines:
            return float(defines[w])
        if w[0].isdigit():
            return float(w)
    return None


def rows_of_source():
    src = open(PC, errors="replace").read()
    counts = parse_entries(src, r"static const CountCase counts\[\]\s*=\s*\{")
    reads = parse_entries(src, r"static const ReadCase reads\[\]\s*=\s*\{")
    if counts is None or reads is None:
        print("count-window census: CANNOT READ: counts[] or reads[] not found in product_check.c")
        sys.exit(2)
    out = []
    for e in counts:
        strs = [unescape(x) for x in e["strs"]]
        # a refusal row carries its message as a LAST string and no NULL token
        has_refuse = "NULL" not in e["toks"] and len(strs) >= 2
        nums = re.findall(r"-?\d+", re.sub(r"\btrue\b|\bfalse\b", "", e["toks"]))
        lo, hi = (int(nums[0]), int(nums[1])) if len(nums) >= 2 else (-1, -1)
        out.append({"kind": "count", "lo": lo, "hi": hi, "text": e["span"],
                    "pat": "".join(strs[:-1] if has_refuse else strs),
                    "refuse": strs[-1] if has_refuse else None})
    rd = []
    defines = dict(re.findall(r"^#define\s+(READ_RATIO\w*)\s+([\d.]+)", src, re.M))
    for e in reads:
        strs = [unescape(s) for s in e["strs"]]
        mx = read_bound(e["toks"], defines)
        if mx is None:
            print("count-window census: CANNOT READ: the ratio bound of read row %.46s" % (strs[0] if strs else "?"))
            sys.exit(2)
        rd.append({"kind": "read", "pat": strs[0] if strs else "", "pat2": strs[1] if len(strs) > 1 else "",
                   "max": mx,
                   "lo": -1, "hi": -1, "text": e["span"], "refuse": None})
    return out, rd


def mech_rows():
    """[(file, reach_regex)] for rows whose SAB_REACH_POP names product_check.c."""
    res = []
    for fn in sorted(os.listdir(SABDIR)):
        if not fn.endswith(".sh"):
            continue
        r = subprocess.run(["bash", "-c", 'SAB_REACH_POP=; . "$1" >/dev/null 2>&1; printf %s "$SAB_REACH_POP"',
                            "_", os.path.join(SABDIR, fn)], capture_output=True, text=True)
        p = r.stdout
        if p.startswith("tests/core/product_check.c|"):
            parts = p.split("|")
            res.append((fn, "|".join(parts[1:-1])))
    return res


def reaches(rx, row):
    try:
        cre = re.compile(rx)
    except re.error:
        return False
    return bool(cre.search(row["pat"]) or any(cre.search(l) for l in row["text"].split("\n")) or
                cre.search(row["text"]))


def window_rows(counts, reads):
    return [c for c in counts if c["lo"] >= 0 and c["refuse"] is None] + reads


def list_mode(max_half):
    counts, reads = rows_of_source()
    wins = window_rows(counts, reads)
    mrows = mech_rows()
    nreach = 0
    mech = set()
    bad = 0
    print("kind\twindow\thalfwidth%\tpattern\treaching mech rows")
    for w in wins:
        rs = [fn[:-3] for fn, rx in mrows if reaches(rx, w)]
        nreach += bool(rs)
        mech.update(rs)
        if w["kind"] == "count":
            mid = (w["lo"] + w["hi"]) / 2.0
            half = 100.0 * (w["hi"] - w["lo"]) / 2.0 / mid if mid else 0.0
            win = "%d..%d" % (w["lo"], w["hi"])
        else:
            half, win = 0.0, "ratio<=%.1f" % w["max"]
        if half > max_half:
            bad += 1
        print("%s\t%s\t%.2f\t%.50s\t%s" % (w["kind"], win, half, w["pat"].replace("\t", " "), " ".join(rs) or "-"))
    print("count-window census: %d window rows (%d count, %d read), %d with a reaching mech row, "
          "%d mech rows name product_check.c" % (len(wins), len(wins) - len(reads), len(reads), nreach, len(mrows)))
    if len(wins) < FLOOR_WINDOWS or nreach < FLOOR_REACHING or len(mech) < FLOOR_MECH:
        print("FLOOR: window rows %d (floor %d), reaching %d (floor %d), mech rows on a window %d (floor %d): "
              "the parse broke or a row lost its witness"
              % (len(wins), FLOOR_WINDOWS, nreach, FLOOR_REACHING, len(mech), FLOOR_MECH))
        return 1
    if bad:
        print("WIDE WINDOWS: %d row(s) wider than +-%.1f%%" % (bad, max_half))
        return 1
    return 0


LOG_PASS = re.compile(r"^PASS: (.{1,46}?)\s+count: .*?charged (\d+)")
LOG_FAIL = re.compile(r"^FAIL: (.{1,46}?): count row: .*?charged (\d+)")
LOG_RPASS = re.compile(r"^PASS: (.{1,46}?)\s+reads: x([\d.]+)")
LOG_RFAIL = re.compile(r"^FAIL: (.{1,46}?): read row: .*?\(x([\d.]+)\)")


def parse_log(text):
    """{(pat46, occurrence): value} for count and read rows (charged / ratio)."""
    seen, out = {}, {}
    for l in text.split("\n"):
        for rx in (LOG_PASS, LOG_FAIL, LOG_RPASS, LOG_RFAIL):
            m = rx.match(l)
            if m:
                p = m.group(1).strip()
                k = (p, seen.get(p, 0))
                seen[p] = seen.get(p, 0) + 1
                out[k] = float(m.group(2))
                break
    return out


def verdict(clean, plant, lo, hi, min_pct):
    w = hi - lo
    if lo <= plant <= hi:
        return "INSIDE", 0.0, 0.0, "the plant stays in the window: the row reads UNDETECTED"
    dist = (lo - plant) if plant < lo else (plant - hi)
    pct = 100.0 * dist / w if w else 100.0
    note = ""
    if not (lo <= clean <= hi):
        note = " (clean is OUTSIDE the window: the clean tree is red)"
    elif min(clean - lo, hi - clean) < 0.01 * w:
        note = " CLEAN-NEAR-EDGE"
    return ("MARGIN-OK" if pct >= min_pct else "THIN"), dist, pct, note


def margin_mode(row, clean_log, plant_log, min_pct):
    counts, reads = rows_of_source()
    wins = window_rows(counts, reads)
    rx = next((r for fn, r in mech_rows() if fn[:-3] == row or fn[:-3].startswith(row + "_")), None)
    if rx is None:
        print("count-window margin: row %s not found or its REACH_POP is not on product_check.c" % row)
        return 2
    cl, pl = parse_log(open(clean_log, errors="replace").read()), parse_log(open(plant_log, errors="replace").read())
    bad, n = 0, 0
    occ = {}
    for w in wins:
        key46 = w["pat"][:46]
        k = (key46, occ.get(key46, 0))
        occ[key46] = occ.get(key46, 0) + 1
        if not reaches(rx, w):
            continue
        n += 1
        if k not in cl or k not in pl:
            print("%.46s: NOT IN LOGS (clean %s, plant %s)" % (w["pat"], k in cl, k in pl))
            bad += 1
            continue
        c, p = cl[k], pl[k]
        if w["kind"] == "count":
            v, d, pct, note = verdict(c, p, w["lo"], w["hi"], min_pct)
            print("%-8s %.46s clean %d plant %d window [%d, %d] past-edge %d (%.2f%% of width)%s"
                  % (v, w["pat"], c, p, w["lo"], w["hi"], d, pct, note))
        else:
            v = "INSIDE" if p <= w["max"] else ("MARGIN-OK" if (p - w["max"]) / w["max"] * 100 >= min_pct else "THIN")
            print("%-8s %.46s clean x%.2f plant x%.2f max x%.1f" % (v, w["pat"], c, p, w["max"]))
        bad += v in ("INSIDE", "THIN")
    print("count-window margin: row %s reaches %d window row(s), %d flagged" % (row, n, bad))
    return 1 if bad or n == 0 else 0


def selftest():
    bad = 0

    def chk(name, got, want):
        nonlocal bad
        ok = got == want
        print("selftest %-34s %s%s" % (name, "ok" if ok else "FAIL", "" if ok else "  got %r want %r" % (got, want)))
        bad += not ok
    chk("inside = undetected", verdict(1323030, 1323032, 1230000, 1420000, 1)[0], "INSIDE")
    chk("far past = ok", verdict(5333, 5400, 5290, 5360, 1)[0], "MARGIN-OK")
    chk("barely past = thin", verdict(5000, 10001, 0, 10000, 1)[0], "THIN")
    chk("clean outside noted", "OUTSIDE" in verdict(9000, 9500, 5290, 5360, 1)[3], True)
    sample = ("PASS: (?:ab(?<=ab)){512}                          count: charged 1323030 in [1230000, 1420000], 3 priming rows\n"
              "FAIL: xy(?:(?<=xy)){1000}z: count row: compiled; charged 99, window [1930, 2220]\n"
              "PASS: (?:ab(?<=ab)){1024}                         reads: x4.00 per doubling (1 -> 4), at most x6.0\n")
    p = parse_log(sample)
    chk("log count pass", p.get(("(?:ab(?<=ab)){512}", 0)), 1323030.0)
    chk("log count fail", p.get(("xy(?:(?<=xy)){1000}z", 0)), 99.0)
    chk("log read ratio", p.get(("(?:ab(?<=ab)){1024}", 0)), 4.0)
    ents = parse_entries('static const X xs[] = {\n { "a{2}" "b", NULL, 1, 2 },\n /* } */ { "c", "r", -1, -1 },\n};',
                         r"static const X xs\[\]\s*=\s*\{")
    chk("parse entries (braces in strings)", [(e["strs"]) for e in ents], [["a{2}", "b"], ["c", "r"]])
    chk("read bound by define name", read_bound(", , READ_RATIO_PROBE_MAX ", {"READ_RATIO_PROBE_MAX": "5.0"}), 5.0)
    chk("read bound literal", read_bound(", , 4.5 ", {}), 4.5)
    chk("read bound unknown name", read_bound(", , OTHER_MAX ", {}), None)
    print("count-window selftest: %d failed" % bad)
    return bad != 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        sys.exit(1 if selftest() else 0)
    mp, mh = 1.0, 100.0
    for i, x in enumerate(a):
        if x == "--min-margin-pct":
            mp = float(a[i + 1])
        if x == "--max-halfwidth":
            mh = float(a[i + 1])
    if a[:1] == ["--margin"] and len(a) >= 4:
        sys.exit(margin_mode(a[1], a[2], a[3], mp))
    if a in ([], ["--list"]) or all(x.startswith("--") or re.match(r"[\d.]+$", x) for x in a):
        sys.exit(list_mode(mh))
    print("usage: count_window_census.py [--list [--max-halfwidth PCT]] | --margin ROW CLEAN_LOG PLANT_LOG [--min-margin-pct P] | --selftest")
    sys.exit(2)

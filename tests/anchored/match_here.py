#!/usr/bin/env python3
"""tests/anchored/match_here.py -- match-here asked at every position (K243).

  match_here.py PCREC TREE WORKDIR [--jobs N] [--every K] [--only splits|corpus]

Two populations, each compiled by PCREC (`--features all`), many artifacts to
one translation unit with match_here_drv.c, and run on short texts made from
the pattern's own characters:
  splits   a generated pool aimed at the split compound: a start anchor in one
           arm beside an arm pinned to the end, bounded and not, `$` `\\z`
           `\\Z`, `(?m)`, `(?<=\\n)`, `\\b`, groups, `\\K`, both encodings, and
           a short hand list (HAND). Always whole.
  corpus   every K-th distinct corpus pattern (`--every`), both encodings.
What each cell asks is match_here_drv.c's header. The oracle arm needs
libpcre2 (PCRE2_CFLAGS/PCRE2_LIBS, tests/lib/resolve_pcre2.sh); without it the
artifact's own search is the only witness, and the report says so.

Floors: rows run, cells, matches, and, of the generated splits, the artifacts
the compiler made a split, the positions with no match here but one further on
(the question K243 answered wrong), and the split artifacts of each form in
split_forms, read off the emitted text. Exit 1 on any difference, an
artifact that does not build, or a floor missed."""
import concurrent.futures as cf, itertools, os, random, re, shlex, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import emit_sweep  # noqa: E402

CC = os.environ.get("CC", "gcc")
P2C = shlex.split(os.environ.get("PCRE2_CFLAGS", ""))
P2L = shlex.split(os.environ.get("PCRE2_LIBS", ""))
ORACLE = os.environ.get("PCRE2_AVAILABLE") == "1"
# The sanitizer runs' flags; everywhere else -O0, for the build time.
GEN = os.environ.get("GENCFLAGS", "")
CFLAGS = shlex.split(GEN) + ["-w"] if "-fsanitize" in GEN else ["-O0", "-std=gnu11", "-w"]
BATCH = 24
ARMS = (("byte", []), ("utf8", ["-e", "utf8"]))

# Corpus patterns libpcre2 10.46 itself answers wrongly (docs/dev/upstream_issues.md).
# Only a difference with libpcre2 is set aside, and it must still be there.
# List a pattern when it joins the corpus: `make test` samples every 10th, so an
# unlisted one turns the check red at some later, unrelated change (EVERY=1 shows all).
KNOWN = {("utf8", rb"(?<!\bb)a"): "U29", ("utf8", rb"(?<=\ba)b"): "U29",
         **{(enc, pat): "U31" for enc in ("byte", "utf8") for pat in (rb"((?:a|\1*)b)", rb"(a|\1?)x")}}

HEADS = ["^", r"\A", r"\G", "(?m:^)"]
MIDS = ["b", "ab", "[bc]", "b?", "b{0,3}", "b+", "(b)", "\u00e9", r"(?<=\n)", r"\b"]
TAILS = ["a$", r"a\z", r"a\Z", "$", r"\z", "(a)$", "a{1,2}$", "[ab]*$", "(?m:a$)"]
# Splits the product does not make: only the start-of-text floor, no search
# part; `\b` before the end, and as the start's own end; and a group (one that never takes part, so the split keeps the DFA).
HAND = [r"a{0,4}\A", r"a{0,4}^", r"(?:\Aa|b\A)", r"(?:^b?a|b^)", r"(?:\Aa{0,4}|b\A)", r"\n?\Aa",
        r"(?:^|b)a\b$", "(?:^|b)a$(z){0}", r"(?:^|b)a\z(z){0}", r"(?:\A|[bc])a{1,3}$(z){0}(y){0}",
        r"(?:^a+\b|b$)", r"(?:^a*\B|b$)"]      # the start's part ends by the next byte


def split_pool():
    """Every head, middle and tail in three shapes: the head as one way into a
    shared tail, a headed arm beside a tail, and that with the arms swapped;
    then the first shape again with `\\K` before the tail."""
    out = []
    for h, m, t in itertools.product(HEADS, MIDS, TAILS):
        out += ["(?:%s|%s)%s" % (h, m, t), "%s%s%s|%s" % (h, m, t, t), "%s%s|%s%s" % (m, t, h, t)]
    for h, t in itertools.product(HEADS, TAILS):
        out.append(r"(?:%s|b)\K%s" % (h, t))
    out += HAND
    return [p.encode() for p in dict.fromkeys(out)]


LAST_NL = rb"\n *if \(at \+ 1 == end .* last = .*"


def split_forms(body, head):
    """The forms of a split artifact, by what its text shows: `floor-only` (no
    search part), `seeded` (the one attempt's start state chosen by the byte
    before), `last-newline` (an end before the text's last newline), `next-byte` (an
    end that the next byte decides, written on that byte's way), `groups`."""
    f = body[body.find(b"__f_search("):]      # the start's part stands before the other one
    f = f[:f.find(b"__q_")] if b"__q_" in f else f
    caps = re.search(rb"\bM\d+_NCAPS\s*=?\s*(\d+)", body + head)
    return {name for name, on in (
        ("floor-only", b"__Q_DFA_SCAN" not in body), ("seeded", b"subject[at - 1]" in f),
        ("last-newline", re.search(LAST_NL, f) is not None),
        ("next-byte", re.search(rb"last = at - ", re.sub(LAST_NL, b"", f)) is not None), ("groups", int(caps.group(1)) > 1)) if on}


def subjects(pat, enc, count):
    """Short texts over the pattern's own characters, a stranger and a
    newline. Half end in characters the pattern names, after a run of
    strangers: a match near the end, with room before it."""
    text = pat.decode("utf-8", "replace")
    bare = re.sub(r"\\[a-zA-Z]|\(\?[a-zA-Z^-]*[:)]|\(\?[<P]?[=!>|]|\{\d*,?\d*\}", "", text)
    own = [c for c in dict.fromkeys(bare) if c.isalnum() or c in " ,;:=@#-_/<>\"'"][:5]
    alpha = list(dict.fromkeys(own + ["x", "\n"]))
    rnd = random.Random(pat)
    out = ["", "\n", "x"] + own
    while len(out) < count:
        k = len(out) % 2
        body = "".join(rnd.choice(alpha) for _ in range(rnd.randint(1, 4 if k else 9)))
        out.append("x" * rnd.randint(1, 5) + body + rnd.choice(["", "\n"]) if k else body)
    code = "utf-8" if enc == "utf8" else "latin-1"
    return [s.encode(code, "replace") for s in dict.fromkeys(out)]


def run_batch(job):
    """One translation unit. (rows, refused, outside, failures); a row is (pop,
    enc, pattern, split_forms or None, the driver's seven counts); `outside` counts the
    artifacts that need the caller's own functions or variables."""
    pcrec, d, items = job
    os.makedirs(d)
    kept, inc, table, feed = [], [], [], []
    refused = outside = 0
    for pop, enc, pat in items:
        n = len(kept)
        r = subprocess.run([pcrec, "-p", "m%d" % n, "--features", "all"] + dict(ARMS)[enc] +
                           ["-o", os.path.join(d, "m%d.c" % n), "--pattern", pat],
                           capture_output=True, timeout=300)
        if r.returncode:
            refused += 1
            continue
        body = open(os.path.join(d, "m%d.c" % n), "rb").read()
        if re.search(rb"\brx_callout_[a-z0-9]|\bm\d+_search\([^;{]*\brx_var \*", body):
            outside += 1
            continue
        kept.append((pop, enc, pat, split_forms(body, open(os.path.join(d, "m%d.h" % n), "rb").read())
                     if b'_COMPOUND "split"' in body else None))
        # `_match_in`'s second argument is a type of the artifact's own prefix
        inc.append('#include "m%d.c"\nstatic ptrdiff_t mi%d(const rx_ctx *c) { return m%d_match_in(c, NULL); }\n' % (n, n, n))
        table.append('  { m%d_search, m%d_match, m%d_match_caps, mi%d, M%d_NCAPS, %d, %d, "%s" },\n'
                     % (n, n, n, n, n, enc == "utf8", b"\\K" in pat, pat.hex()))
        feed.append("P\t%d\n" % n + "".join(s.hex() + "\n" for s in subjects(pat, enc, 60 if pop == "splits" else 36)))
    if not kept:
        return [], refused, outside, []
    tu, exe = os.path.join(d, "batch.c"), os.path.join(d, "batch")
    with open(tu, "w") as f:
        f.write("".join(inc) + "typedef struct {\n"
                "  int (*search)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);\n"
                "  ptrdiff_t (*match)(const rx_ctx *);\n"
                "  ptrdiff_t (*caps)(const rx_ctx *, ptrdiff_t (*)[2]);\n"
                "  ptrdiff_t (*in)(const rx_ctx *);\n"
                "  int ncaps, utf, kreset;\n  const char *pat;\n} MhRow;\n"
                "static const MhRow mh_rows[] = {\n" + "".join(table) + "};\n"
                '#include "match_here_drv.c"\n')
    r = subprocess.run([CC] + CFLAGS + (["-DMH_PCRE2"] + P2C if ORACLE else []) +
                       ["-I", d, "-I", HERE, "-o", exe, tu] + (P2L if ORACLE else []),
                       capture_output=True, text=True, timeout=600)
    if r.returncode:
        return [], refused, outside, ["%s: the batch did not build: %s" % (d, " ".join(r.stderr.split())[:400])]
    try:
        r = subprocess.run([exe], input="".join(feed), capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return [], refused, outside, ["%s: the batch ran out of time" % d]
    rows, fails = [], []
    for ln in r.stdout.splitlines():
        f = ln.split(" ", 2)
        k = kept[int(f[1])]
        if f[0] == "R":
            rows.append(k + (list(map(int, f[2].split())),))
        else:
            known = KNOWN.get(k[1:3])
            if known and "against libpcre2: subject" in f[2]:
                continue
            fails.append("%s %s %s: %s" % (k[0], k[1], k[2].decode("utf-8", "replace"), f[2]))
    if r.returncode or len(rows) != len(kept):
        fails.append("%s: the driver exited %d after %d of %d rows (row %s) %s" % (
            d, r.returncode, len(rows), len(kept),
            kept[len(rows)][2] if len(rows) < len(kept) else "-", " ".join(r.stderr.split())[:600]))
    return rows, refused, outside, fails


FORMS = ("floor-only", "seeded", "last-newline", "next-byte", "groups")


def main():
    a = sys.argv[1:]
    opt = {k: a[a.index(k) + 1] for k in ("--jobs", "--every", "--only") if k in a}
    pcrec, tree, wd = a[:3]
    every, only = int(opt.get("--every", 1)), opt.get("--only")
    pats = []
    if only != "corpus":
        pats += [("splits", p) for p in split_pool()]
    if only != "splits":
        pats += [("corpus", p) for p in emit_sweep.distinct_patterns(
            [x for x in emit_sweep.enumerate_corpus(pcrec, tree, 120) if x[2] and b"\0" not in x[2]], every)]
    items = [(pop, enc, p) for pop, p in pats for enc, _ in ARMS]
    jobs = [(pcrec, os.path.join(wd, "b%d" % i), items[i:i + BATCH]) for i in range(0, len(items), BATCH)]
    rows, refused, outside, fails = [], 0, 0, []
    with cf.ThreadPoolExecutor(int(opt.get("--jobs", 4))) as ex:
        for r, n, o, f in ex.map(run_batch, jobs):
            rows += r
            refused += n
            outside += o
            fails += f
    if ORACLE:
        fails += ["%s %s: libpcre2 answers right now (%s): drop its KNOWN line" % (r[1], r[2], KNOWN[r[1:3]])
                  for r in rows if r[1:3] in KNOWN and not r[4][6]]
    for f in fails[:25]:
        print("FAIL: match-here: " + f)
    low = []
    for pop in ("splits", "corpus"):
        got = [r for r in rows if r[0] == pop]
        if not got:
            continue
        cells, matches, elsewhere, asked, skipped, gaveup, bad = (sum(r[4][i] for r in got) for i in range(7))
        sp = [r for r in got if r[3] is not None]
        forms = {k: sum(k in r[3] for r in sp) for k in FORMS}
        reach = sum(r[4][2] for r in sp)
        live = sum(r[4][1] > 0 for r in got)
        print("match-here %s: %d artifacts (%d with a match), %d cells, %d matches, %d with a match further on, "
              "%d asked of libpcre2 (%d without an answer), %d gave up, %d wrong; splits: %d, %d further on (%s)"
              % (pop, len(got), live, cells, matches, elsewhere, asked, skipped, gaveup, bad, len(sp), reach,
                 ", ".join("%s %d" % x for x in forms.items())))
        want = FLOORS[pop]
        have = dict(artifacts=len(got) * (every if pop == "corpus" else 1), live=live * (every if pop == "corpus" else 1),
                    splits=len(sp), reach=reach, asked=asked / max(cells, 1) if ORACLE else 1,
                    settled=1 - gaveup / max(cells, 1), **forms)
        low += ["%s: %s is %s, below its floor %s" % (pop, k, have[k], v) for k, v in want.items() if have[k] < v]
    for m in low:
        print("FAIL: match-here: " + m)
    print("%s: match-here at every position: %d artifacts, %d refused by the compiler, %d outside (caller's functions or variables), %d failures%s" % (
        "FAIL" if fails or low or not rows else "PASS", len(rows), refused, outside, len(fails),
        "" if ORACLE else " (NO ORACLE: the artifact's own search only)"))
    return 1 if fails or low or not rows else 0


# `asked` is the share of cells libpcre2 answered. The corpus counts are for
# the whole corpus: a sample is scaled up by `--every`.
# Measured 2026-12-24: splits 2252, 2252, 1154, 103743 and 0.86, floor-only 12,
# seeded 112, last-newline 820, next-byte 4 (2027-01-01), groups 6 (HAND makes the
# first and the last two). Corpus 11724
# artifacts, 7021 with a match, 0.84. `settled` is the share that did not give
# up (0.998 on the corpus: recursion with no way out).
FLOORS = {"splits": dict(artifacts=2200, live=2200, splits=1100, reach=95000, asked=0.8, settled=1,
                         **{"floor-only": 12, "seeded": 100, "last-newline": 700, "next-byte": 4, "groups": 6}),
          "corpus": dict(artifacts=11000, live=6500, asked=0.8, settled=0.995)}

if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""tests/findings/analyzer_forms.py ROOT PCREC ANALYZE WORKDIR CC

EVERY FORM OF pcrec-analyze THAT ENDS rc 0 AND WRITES A BUNDLE, RUN THROUGH
THE COMPILER (K230's class: a program whose output its only reader refuses).
run_findings_tests.sh §16 runs it and counts its PASS/FAIL lines.

Three outcomes, one per row:
  LOADS    rc 0, and `pcrec -I d --analysis NAME` compiles under -e byte and
           -e utf8. The row states, by hand from design.md §10.2's table, the
           `encoding` the file must carry and which compiles it answers (the
           stamp names it there and does not elsewhere). A merge must also
           equal the whole file's own scan byte for byte.
  EXCEPT   rc 0, the compiler refuses it, and the USAGE TEXT names the case.
  REFUSED  rc 2, nothing on stdout, the message named.
Two controls hold the analyzer's own rules to the compiler's: every value it
refuses is put into a good bundle by hand and the compiler must refuse it too,
and a list of names must be accepted or refused by both alike.

Every analyzer run is repeated with a build under -fsanitize=address,undefined
(K231: a merge read a dead stack object and still ended rc 0); its rc and
output must be the plain binary's. The number of rows is pinned (POPULATION).
"""
import os
import subprocess
import sys

ROOT, PCREC, ANALYZE, WORK, CC = sys.argv[1:6]
D = os.path.join(WORK, "d")
os.makedirs(D, exist_ok=True)
POPULATION = {"LOADS": 39, "EXCEPT": 5, "REFUSED": 54, "NAMES": 12}
ran = dict.fromkeys(POPULATION, 0)
SAN = os.path.join(WORK, "analyze_san")
SAN_ENV = dict(os.environ, ASAN_OPTIONS="detect_leaks=0", UBSAN_OPTIONS="halt_on_error=1")


def ok(m):
    print("PASS: " + m)


def bad(m):
    print("FAIL: " + m)


def run(cmd, stdin=b"", env=None):
    return subprocess.run(cmd, input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          env=env, timeout=120)


def ana(args, stdin=b""):
    """One analyzer run, repeated under the sanitizers."""
    r = run([ANALYZE] + args, stdin)
    if SAN:
        s = run([SAN] + args, stdin, SAN_ENV)
        if (s.returncode, s.stdout) != (r.returncode, r.stdout):
            err = [ln for ln in s.stderr.decode(errors="replace").split("\n") if "ERROR" in ln or "runtime error" in ln]
            bad(f"sanitized run differs, rc {s.returncode} against {r.returncode}: {args} {err[:1]}")
    return r


def pcrec(name, enc):
    """(rc, stderr, does the stamp name the analysis)"""
    c = os.path.join(WORK, "o.c")
    r = run([PCREC, "-p", "rx", "-e", enc, "-I", D, "--analysis", name, "-o", c, "--pattern", r"NULL\)"])
    stamp = ""
    if r.returncode == 0:
        stamp = next(ln for ln in open(c) if ln.startswith("#define RX_FINDINGS "))
    return r.returncode, r.stderr.decode(errors="replace"), f'byte-rate={name}:' in stamp


def put(name, data):
    p = os.path.join(WORK, name)
    with open(p, "wb") as f:
        f.write(data)
    return p


def bundle(name, data):
    with open(os.path.join(D, name + ".rxt"), "wb") as f:
        f.write(data)


ASCII = put("ascii.txt", b"f(a); g(b(c)); NULL; (((x)))\n" * 20)
UTF8 = put("utf8.txt", b"\xc3\xa9" * 4 + b"abcdefgh")          # cut in 2: utf8, ascii
BYTES = put("bytes.bin", b"\xff" * 4 + b"abcd")                # cut in 2: bytes, ascii
MIXED = put("mixed.bin", b"\xc3\xa9" * 3 + b"abcdef" + b"\xff" * 6)  # cut in 3: utf8, ascii, bytes
STRAY = put("stray.bin", b"\x80abcdefg")                       # a stray continuation byte first
WIDE = put("wide.txt", b"ab" + b"\xf0\x9f\x98\x80" * 2 + b"c")     # cut in 11: shards inside a character
EMPTY = put("empty", b"")
ONE = put("one", b"a")
MANY = put("many.txt", "".join(chr(c) for c in range(0x4E00, 0x4E00 + 20000)).encode()
           + "".join(chr(c) for c in range(0x20000, 0x20000 + 36000)).encode())
BASE = ["--name", "f", "--retrieved", "2026-12-23"]
FULL = ["--source", "sample", "--url", "http://x/y", "--ref", "v1", "--license", "MIT",
        "--fidelity", "adapted", "--adaptation", "cut at 1 MB"]

r = run([CC, "-std=gnu11", "-O0", "-g", "-fsanitize=address,undefined", "-o", SAN] +
        [os.path.join(ROOT, p) for p in ("analyze/main.c", "analyze/count.c", "shared/sha256.c", "shared/message.c")])
if r.returncode or run([SAN, "--help"], env=SAN_ENV).returncode:
    print("SKIP: this compiler builds no sanitized analyzer; the forms run plain only")
    SAN = None
else:
    ok("the analyzer builds under -fsanitize=address,undefined")

usage = ana(["--help"]).stdout.decode()


# ---- LOADS -----------------------------------------------------------------

def loads(what, out, encoding, serves, whole=None):
    """`serves`: the compiles ('byte', 'utf8') the bundle must answer."""
    ran["LOADS"] += 1
    why = []
    if out.returncode:
        why.append(f"analyzer rc {out.returncode}: {out.stderr.decode(errors='replace').strip()}")
    else:
        bundle("f", out.stdout)
        encs = {ln.split()[1] if len(ln.split()) > 1 else "" for ln in
                out.stdout.decode(errors="replace").split("\n") if ln.startswith("        encoding")}
        if encs != {encoding}:
            why.append(f"encoding {sorted(encs)}, want {encoding}")
        for enc in ("byte", "utf8"):
            rc, err, named = pcrec("f", enc)
            if rc:
                why.append(f"pcrec -e {enc} refuses it: {err.strip()[-160:]}")
            elif named != (enc in serves):
                why.append(f"-e {enc}: the stamp {'names' if named else 'does not name'} it")
        if whole is not None and out.stdout != whole.stdout:
            why.append("differs from the whole file's scan")
    (bad if why else ok)(f"loads: {what}" + (": " + "; ".join(why) if why else ""))


BOTH = ("byte", "utf8")
loads("the default scan", ana(BASE + [ASCII]), "ascii", BOTH)
loads("the default scan of stdin", ana(BASE, open(ASCII, "rb").read()), "ascii", BOTH)
loads("every provenance option", ana(BASE + FULL + [ASCII]), "ascii", BOTH)
loads("--source authored", ana(BASE + ["--source", "authored", ASCII]), "ascii", BOTH)
loads("the default scan of UTF-8", ana(BASE + [UTF8]), "utf8", BOTH)
loads("the default scan of data that is not UTF-8", ana(BASE + [BYTES]), "bytes", ("byte",))
loads("--scan cpfreq", ana(BASE + ["--scan", "cpfreq", UTF8]), "utf8", ("utf8",))
loads("--scan freq,cpfreq", ana(BASE + ["--scan", "freq,cpfreq", UTF8]), "utf8", BOTH)
# a part on its own; its class is its own window's
for k, cls in ((1, "utf8"), (2, "ascii")):
    loads(f"shard {k}/2 on its own", ana(BASE + ["--shard", f"{k}/2", UTF8]), cls, BOTH)


def part(tag, args):
    r = ana(BASE + args)
    if r.returncode:
        bad(f"part {tag}: rc {r.returncode} {r.stderr!r}")
    return put(tag + ".part", r.stdout)


def merge(parts, *opts):
    return ana(["--merge", "--name", "f"] + list(opts) + parts)


def orders(p):
    return [p, p[::-1]] + ([p[1:] + p[:1]] if len(p) > 2 else [])


for path, scan, n, cls, serves in (
        (ASCII, "freq", 2, "ascii", BOTH), (UTF8, "freq", 2, "utf8", BOTH),
        (BYTES, "freq", 2, "bytes", ("byte",)), (MIXED, "freq", 3, "bytes", ("byte",)),
        (UTF8, "cpfreq", 2, "utf8", ("utf8",)), (UTF8, "freq,cpfreq", 2, "utf8", BOTH),
        (STRAY, "freq", 2, "bytes", ("byte",)), (WIDE, "freq,cpfreq", 11, "utf8", BOTH),
        # more shards than bytes: some parts count nothing, the joined file counts all
        (UTF8, "freq,cpfreq", 23, "utf8", BOTH)):
    whole = ana(BASE + ["--scan", scan, path])
    ps = [part(f"s{k}", ["--scan", scan, "--shard", f"{k}/{n}", path]) for k in range(1, n + 1)]
    for i, o in enumerate(orders(ps)):
        loads(f"merge of {n} shards of {os.path.basename(path)} ({scan}), order {i + 1}",
              merge(o), cls, serves, whole)

whole = ana(BASE + ["--scan", "freq,cpfreq", UTF8])
u = [part("u_freq", ["--scan", "freq", UTF8]), part("u_cp", ["--scan", "cpfreq", UTF8])]
for i, o in enumerate(orders(u)):
    loads(f"merge of one part per scan kind, order {i + 1}", merge(o), "utf8", BOTH, whole)
m = [part("m_f1", ["--shard", "1/2", UTF8]), u[1], part("m_f2", ["--shard", "2/2", UTF8])]
for i, o in enumerate(orders(m)):
    loads(f"merge of shards of one kind and the whole of another, order {i + 1}", merge(o), "utf8", BOTH, whole)
loads("merge of one whole part", merge([u[0]]), "utf8", BOTH, ana(BASE + [UTF8]))
dig = dict(ln.split() for ln in ana(["--digest-only", UTF8]).stdout.decode().split("\n") if ln)
loads("merge with --bytes and --sha256 from --digest-only",
      merge(u, "--bytes", dig["bytes"], "--sha256", dig["sha256"]), "utf8", BOTH, whole)
pf = [part(f"pf{k}", FULL + ["--shard", f"{k}/2", ASCII]) for k in (1, 2)]
loads("merge keeps every provenance field", merge(pf), "ascii", BOTH, ana(BASE + FULL + [ASCII]))


# ---- EXCEPT ----------------------------------------------------------------

def excepted(what, out, message, phrase):
    ran["EXCEPT"] += 1
    why = []
    if out.returncode:
        why.append(f"analyzer rc {out.returncode}")
    bundle("f", out.stdout)
    for enc in BOTH:
        rc, err, _ = pcrec("f", enc)
        if rc == 0 or message not in err:
            why.append(f"pcrec -e {enc} rc {rc}: {err.strip()[-160:]}")
    if phrase not in " ".join(usage.split()):
        why.append(f"the usage text does not say '{phrase}'")
    (bad if why else ok)(f"named exception: {what}" + (": " + "; ".join(why) if why else ""))


BIGRAM = ("'bigram' is not an analysis-bundle directive",
          "pcrec does NOT read bigram yet and refuses a bundle that holds one")
NOTHING = ("counts nothing", "refuses an analysis that counted nothing (an empty input, or an empty shard")
excepted("--scan bigram", ana(BASE + ["--scan", "freq,bigram", ASCII]), *BIGRAM)
excepted("a merge of bigram parts",
         merge([part(f"b{k}", ["--scan", "bigram", "--shard", f"{k}/2", ASCII]) for k in (1, 2)]), *BIGRAM)
excepted("an empty input", ana(BASE + [EMPTY]), *NOTHING)
excepted("an empty shard", ana(BASE + ["--shard", "1/2", ONE]), *NOTHING)
excepted("56,000 different characters", ana(BASE + ["--scan", "cpfreq", MANY]),
         "PCREC_MAX_FIND_BUNDLE_BYTES", "over its size limits (more than 1 MiB")


# ---- REFUSED ---------------------------------------------------------------

def refused(what, out, message):
    ran["REFUSED"] += 1
    err = out.stderr.decode(errors="replace")
    if out.returncode == 2 and not out.stdout and message in err:
        ok(f"refused: {what}")
    else:
        bad(f"refused: {what}: rc {out.returncode}, {len(out.stdout)} bytes on stdout, {err.strip()[:160]!r}")


GOOD = ana(BASE + [ASCII]).stdout.decode()


def by_hand(what, lines):
    """The compiler's own verdict on `lines` in a good bundle's provenance."""
    keys = [ln.split(" ")[0] for ln in lines]
    keep = [ln for ln in GOOD.rstrip("\n").split("\n") if not (ln.startswith(" " * 12) and ln.split()[0] in keys)]
    bundle("f", ("\n".join(keep + [" " * 12 + ln for ln in lines]) + "\n").encode())
    rc, err, _ = pcrec("f", "byte")
    (ok if rc else bad)(f"the compiler refuses it too: {what}")


for field in ("retrieved", "source", "url", "ref", "license"):
    for v, msg in (("", "needs a value"), (" \t", "needs a value"), ("a\nb", "must be one line")):
        opts = [ASCII, "--name", "f"] + ([] if field == "retrieved" else ["--retrieved", "d"])
        refused(f"--{field} {v!r}", ana(opts + ["--" + field, v]), msg)
        by_hand(f"{field} {v!r}", [f"{field} {v}"])
for what, opts, msg, lines in (
        ("--fidelity adapted alone", ["--fidelity", "adapted"], "needs --adaptation", ["fidelity adapted"]),
        ("--fidelity synthesized alone", ["--fidelity", "synthesized"], "needs --adaptation", ["fidelity synthesized"]),
        ("--fidelity other", ["--fidelity", "other", "--adaptation", "x"], "invalid choice",
         ["fidelity other", "adaptation x"]),
        ("--adaptation '|'", ["--adaptation", "|"], "lone '|'", ["adaptation |"]),
        ("--adaptation of two lines", ["--adaptation", "a\nb"], "must be one line", ["adaptation a\nb"]),
        ("authored with a url", ["--source", "authored", "--url", "u"], "takes no url", ["source authored", "url u"]),
        ("authored with a ref", ["--source", "authored", "--ref", "r"], "takes no url", ["source authored", "ref r"])):
    refused(what, ana(BASE + opts + [ASCII]), msg)
    by_hand(what, lines)
for o in ("check", "name", "retrieved", "scan", "source", "url", "ref", "license", "fidelity",
          "adaptation", "shard", "bytes", "sha256"):
    refused(f"--{o} with no value", ana(BASE + [ASCII, "--" + o]), f"missing value for --{o}")
for o in ("-x", "--no-such"):
    refused(f"the unknown option {o}", ana(BASE + [o, ASCII]), f"unknown option '{o}'")
for v in ("", "1/2x", "0/2", "3/2"):
    refused(f"--shard {v!r}", ana(BASE + ["--shard", v, ASCII]), "is not K/N")
other = part("other", ["--scan", "cpfreq", ASCII])
old = put("old.part", b"".join(ln for ln in open(u[0], "rb") if b" sha256 " not in ln))
latin = put("latin.part", open(u[0], "rb").read().replace(b"encoding utf8", b"encoding latin1"))
for what, out, msg in (
        ("a merge with a shard missing", merge([m[0]]), "a part is missing, or given twice"),
        ("a merge with a shard given twice", merge([m[0], m[2], m[2]]), "a part is missing, or given twice"),
        ("a merge of the whole and a shard", merge([u[0], m[2]]), "a part is missing, or given twice"),
        ("a merge of parts of two files", merge([u[0], other]), "not a part of the same file"),
        ("a merge of a part with no sha256", merge([old, u[1]]), "does not name its file"),
        ("a merge of a class this tool does not write", merge([latin]), "is not ascii, utf8 or bytes"),
        ("a merge with another --sha256", merge(u, "--sha256", "0" * 64), "not --sha256"),
        ("a merge with another --bytes", merge(u, "--bytes", "15"), "not --bytes"),
        ("a merge with --bytes that is no number", merge(u, "--bytes", "16x"), "not --bytes"),
        ("a merge of no parts", merge([]), "at least one PART"),
        ("a merge under a name the compiler refuses", ana(["--merge", "--name", "F"] + u), "an analysis name is"),
        ("a merge of parts of different dates", merge(
            [m[0], put("date.part", open(m[2], "rb").read().replace(b"retrieved 2026-12-23", b"retrieved x"))]),
         "disagree on provenance 'retrieved'"),
        ("a merge of a two-line adaptation", merge(
            [put("two.part", open(u[0], "rb").read() + b"            adaptation |\n                a\n                b\n")]),
         "must be one line")):
    refused(what, out, msg)

# ---- NAMES: both programs, one verdict -------------------------------------

for name, good in (("a", 1), ("my-text_2", 1), ("z9", 1), ("a-", 1), ("MyText", 0), ("my.text", 0), ("2024logs", 0),
                   ("a b", 0), ("_x", 0), ("-x", 0), ("caf\u00e9", 0), ("", 0)):
    ran["NAMES"] += 1
    a = ana(["--retrieved", "d", ASCII, "--name", name]).returncode == 0
    bundle(name, GOOD.replace("analysis f\n", f"analysis {name}\n", 1).encode())
    p = pcrec(name, "byte")[0] == 0
    (ok if a == p == bool(good) else bad)(f"the name {name!r}: analyzer {a}, compiler {p}, want {bool(good)}")

if os.path.exists("/dev/full"):
    whole = put("whole.rxt", ana(BASE + [ASCII]).stdout)
    for args in (BASE + [ASCII], ["--merge", "--name", "f", whole], ["--check", whole, ASCII],
                 ["--digest-only", ASCII], ["--dump-doc", whole]):
        with open("/dev/full", "wb") as full:
            r = subprocess.run([ANALYZE] + args, stdout=full, stderr=subprocess.PIPE)
        (ok if r.returncode == 2 and b"writing the output failed" in r.stderr else bad)(
            f"{args[0]}: an answer cut short by a full disk ends rc 2 and says so (got {r.returncode})")

(ok if ran == POPULATION else bad)(f"rows run {ran}, pinned {POPULATION}")

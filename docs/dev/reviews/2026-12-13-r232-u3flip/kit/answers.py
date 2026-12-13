#!/usr/bin/env python3
"""kit/answers.py ARM PATTERN [--utf8] [--ucp] [--flags "..."] [--subjects FILE | SUBJ...]

Compiles PATTERN on ARM (kit/arm.sh), links kit/drv.c, runs every subject at
EVERY start offset and the find-all loop (rx_next), and compares with libpcre2
(the project's pcre2_ctypes; find-all = PCRE2's standard loop: after an empty
match retry at the same offset with NOTEMPTY_ATSTART|ANCHORED, else advance one
character). Subjects: python escapes allowed (\\x80, \\n); in a --subjects file
one per line. Prints the engine stamps, one DIFF line per disagreeing cell,
then 'cells=N wrong=M'. Exit 1 if wrong>0, 2 on a refusal/gcc failure.
Scratch: $CRIT_SCRATCH (default: cwd) / ans_<hash>.
"""
import sys, os, subprocess, hashlib, argparse
R = "/var/tmp/pcrec-pcrec/scratch/crit-u3flip"
sys.path.insert(0, "/home/pcrec/projects/pcrec/docs/design/eng_brep_measurements/probes")
import pcre2_ctypes as P

ap = argparse.ArgumentParser()
ap.add_argument("arm"); ap.add_argument("pattern")
ap.add_argument("--utf8", action="store_true")
ap.add_argument("--ucp", action="store_true")
ap.add_argument("--flags", default="")
ap.add_argument("--subjects")
ap.add_argument("subj", nargs="*")
a = ap.parse_args()

raw = []
if a.subjects:
    raw += [l.rstrip("\n") for l in open(a.subjects, encoding="utf-8", errors="surrogateescape") if l.strip("\n")]
raw += a.subj
def conv(s):
    if "\\" in s:
        return s.encode("utf-8", "surrogateescape").decode("unicode_escape").encode("latin-1")
    return s.encode("utf-8", "surrogateescape")
subs = [conv(s) for s in raw]

scr = os.environ.get("CRIT_SCRATCH", os.getcwd())
h = hashlib.sha1((a.arm + "\0" + a.pattern + "\0" + a.flags + str(a.utf8) + str(a.ucp)).encode("utf-8", "surrogateescape")).hexdigest()[:12]
d = os.path.join(scr, "ans_" + h); os.makedirs(d, exist_ok=True)
flags = a.flags.split() + (["-e", "utf8"] if a.utf8 else []) + (["--ucp"] if a.ucp else [])
cp = subprocess.run([R + "/kit/emit.sh", a.arm, d, a.pattern] + flags, capture_output=True, text=True)
if not os.path.exists(d + "/rx.c"):
    print("COMPILE-REFUSED", cp.stdout.strip(), open(d + "/stderr").read().strip()); sys.exit(2)
eng = [l for l in open(d + "/rx.c", errors="replace") if l.startswith("#define RX_ENGINE")]
print("".join(eng).strip())
r = subprocess.run(["gcc", "-O1", "-w", "-I", d, "-o", d + "/drv", R + "/kit/drv.c", d + "/rx.c"], capture_output=True, text=True)
if r.returncode:
    print("GCC-FAILED", r.stderr[:2000]); sys.exit(2)
inp = "".join(s.hex() + "\n" for s in subs)
out = subprocess.run([d + "/drv"], input=inp, capture_output=True, text=True, timeout=120).stdout.split("\n")

opts = (P.PCRE2_UTF if a.utf8 else 0) | (0x00020000 if a.ucp else 0)
rx = P.compile(a.pattern.encode("utf-8", "surrogateescape"), opts)
ANCH, NEA = 0x80000000, 0x00000008
lib = P._lib
def m(s, st, o):
    md = lib.pcre2_match_data_create_from_pattern_8(rx._code, None)
    try:
        rc = lib.pcre2_match_8(rx._code, s, len(s), st, o, md, None)
        if rc < 0:
            return None
        ov = lib.pcre2_get_ovector_pointer_8(md)
        return (ov[0], ov[1])
    finally:
        lib.pcre2_match_data_free_8(md)
def nextchar(s, p):
    p += 1
    if a.utf8:
        while p < len(s) and (s[p] & 0xC0) == 0x80:
            p += 1
    return p
cells = wrong = 0; i = 0
for s in subs:
    exp = []
    for st in range(len(s) + 1):
        if a.utf8 and st < len(s) and (s[st] & 0xC0) == 0x80:
            exp.append(None); continue
        r_ = m(s, st, 0); exp.append("%d %d" % r_ if r_ else "nomatch")
    fa = []; p = 0; o = 0
    while p <= len(s) and len(fa) < 10000:
        r_ = m(s, p, o)
        if r_ is None:
            if o == 0:
                break
            p = nextchar(s, p); o = 0; continue
        fa.append("%d %d" % r_)
        p = r_[1]; o = (ANCH | NEA) if r_[0] == r_[1] else 0
    got_s = []; got_f = []
    while i < len(out) and out[i] != "E":
        l = out[i]; i += 1
        if l.startswith("S "):
            got_s.append(l.split(" ", 2)[2])
        elif l.startswith("F "):
            got_f.append(l[2:])
    i += 1
    for st, e in enumerate(exp):
        if e is None:
            continue
        cells += 1
        g = got_s[st] if st < len(got_s) else "MISSING"
        if g != e:
            wrong += 1; print("DIFF search subj=%r start=%d pcrec=%s pcre2=%s" % (s, st, g, e))
    cells += 1
    if got_f != fa:
        wrong += 1; print("DIFF findall subj=%r pcrec=%s pcre2=%s" % (s, got_f[:20], fa[:20]))
print("cells=%d wrong=%d" % (cells, wrong))
sys.exit(1 if wrong else 0)

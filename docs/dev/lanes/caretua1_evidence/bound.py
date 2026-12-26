#!/usr/bin/env python3
"""bound.py BASE NEW POP OUT.tsv ARM.. -- BASE's `pcrec` against NEW's `pcrec-harness --harness=scan-choice`, pattern by pattern.

ARM is `ENC[,OPTION..]` (`byte,--engine=dfa`; with `--emit-facts` or `--emit-ir` the listing is compared, not C text). For each pattern of POP (hex, one a line):
  bytes   C text, exit code and stderr (without the lever's lines) are BASE's; a mover is a line of OUT. `named` is a
          mover whose ONE difference is which construct is named as needing the VM (same engine, same code): counted
          apart, not a failure;
  bound   the forecast's row against the table's (the lever's lines, parts included), and both against the search the
          artifact states (<PREFIX>_DFA_SCAN): a forecast on the ordinary scan with an attempt scan built is TOO SMALL;
  rows    where the row is `pinned` or `one-byte-before`, libpcre2 is asked for every match of 60 random subjects from every
          start: `pinned` matches begin at 0, and past 0 `one-byte-before` ones follow one byte value.
Prints a count for each (forecast, table) pair. Exit 1 on a mover, a small bound or a false row."""
import collections, ctypes as C, random, re, subprocess, sys
base, new, pop, out = sys.argv[1:5]
arms = sys.argv[5:]
SAY = re.compile(rb"^SCANCHOICE\t(\S+)\t(\w+)\t(\S+)\n", re.M)
ORDINARY = {"no-anchor", "ordinary"}
P = C.CDLL("libpcre2-8.so.0")
P.pcre2_compile_8.restype = P.pcre2_match_data_create_from_pattern_8.restype = C.c_void_p
P.pcre2_get_ovector_pointer_8.restype = C.POINTER(C.c_size_t)
P.pcre2_compile_8.argtypes = [C.c_char_p, C.c_size_t, C.c_uint32, C.POINTER(C.c_int), C.POINTER(C.c_size_t), C.c_void_p]
P.pcre2_match_data_create_from_pattern_8.argtypes = [C.c_void_p, C.c_void_p]
P.pcre2_match_8.argtypes = [C.c_void_p, C.c_char_p, C.c_size_t, C.c_size_t, C.c_uint32, C.c_void_p, C.c_void_p]
P.pcre2_get_ovector_pointer_8.argtypes = P.pcre2_match_data_free_8.argtypes = P.pcre2_code_free_8.argtypes = [C.c_void_p]
R = random.Random(7)
SUBJ = [bytes(R.choice(b"aabbxxc\n ") for _ in range(R.randint(1, 9))) for _ in range(60)]


def starts(p, utf):
    """(position, byte before) of every match, or None where libpcre2 does not take the pattern."""
    e, o = C.c_int(), C.c_size_t()
    code = P.pcre2_compile_8(p, len(p), 0x00080000 if utf else 0, C.byref(e), C.byref(o), None)
    if not code: return None
    md = P.pcre2_match_data_create_from_pattern_8(code, None)
    got = []
    for s in SUBJ:
        for at in range(len(s) + 1):
            if P.pcre2_match_8(code, s, len(s), at, 0, md, None) > 0:
                b = P.pcre2_get_ovector_pointer_8(md)[0]
                got.append((b, s[b - 1] if b else None))
    P.pcre2_match_data_free_8(md); P.pcre2_code_free_8(code)
    return got


WHY = (re.compile(rb'(ENGINE_WHY "|engine_why = ")[^\n]*'),
       re.compile(rb"^pcrec: .* requires the VM engine, which --engine=dfa excludes \(pattern offset \d+\)$", re.M))


def unnamed(r):
    return r[0], WHY[0].sub(rb"\1", r[1]), WHY[1].sub(b"pcrec: X requires the VM engine", r[2])


def run(b, a, p):
    text = [] if any(x.startswith("--emit-") for x in a) else ["-p", "rx", "-o", "-"]
    r = subprocess.run(["/usr/bin/gnutimeout", "120", b] + text + a + ["--pattern", p], capture_output=True)
    return r.returncode, r.stdout, r.stderr.replace(b.encode() + b":", b"pcrec:").replace(b"pcrec-harness:", b"pcrec:")


pats = [bytes.fromhex(l.strip()) for l in open(pop) if l.strip()]
pats = [p for p in pats if b"\0" not in p]
moved = small = false = 0
with open(out, "w", encoding="latin1") as f:
    for arm in arms:
        enc, *opts = arm.split(",")
        n, pairs, asked = collections.Counter(), collections.Counter(), collections.Counter()
        for p in pats:
            a = ["-e", enc, "--features", "all,bool-ops"] + opts
            o, w = run(base, a, p), run(new, a + ["--harness=scan-choice"], p)
            said = [tuple(x.decode() for x in m) for m in SAY.findall(w[2])]
            w = (w[0], w[1], SAY.sub(b"", w[2]))
            n["compiled" if o[0] == 0 else "refused"] += 1
            if o != w:
                kind = "named" if unnamed(o) == unnamed(w) else "MOVED"
                n[kind] += 1; moved += kind == "MOVED"
                d = [l for l in w[1].split(b"\n") if l not in set(o[1].split(b"\n"))][:3]
                f.write("\t".join((arm, kind, "rc%d-%d" % (o[0], w[0]), p.decode("latin1"), repr(o[2][-140:]), repr(w[2][-140:]), repr(d)[:400])) + "\n")
            last = {}
            for part, when, row in said:
                if when == "bound": last[part] = row; continue
                pairs[(last.get(part, "NONE"), row)] += 1
                if last.get(part) in ORDINARY | {None} and row not in ORDINARY:
                    small += 1; f.write("\t".join((arm, "SMALL", part, last.get(part, "NONE"), row, p.decode("latin1"))) + "\n")
            m = re.search(rb'#define RX_DFA_SCAN "(\w+)', w[1])
            if m and m.group(1) == b"attempt" and last.get("-") == "no-anchor":
                small += 1; f.write("\t".join((arm, "SMALL-artifact", p.decode("latin1"))) + "\n")
            row = next((r for part, when, r in said if part == "-" and when == "table"), None)
            if row in ("pinned", "one-byte-before") and b"\\K" not in p and b"&" not in p:
                got = starts(p, enc == "utf8")
                if got is None: asked["not taken by libpcre2"] += 1; continue
                asked[row] += 1
                late = {b for s, b in got if s}
                if late: asked[row + " with a later match"] += 1
                if len(late) > (row == "one-byte-before"):
                    false += 1; f.write("\t".join((arm, "FALSE-ROW", row, repr(late), p.decode("latin1"))) + "\n")
        print("ARM %s: %d patterns, %s" % (arm, len(pats), dict(n)))
        print("  forecast, table: " + "; ".join("%s, %s %d" % (*k, v) for k, v in sorted(pairs.items())))
        print("  asked of libpcre2: %s" % dict(asked), flush=True)
print("== BOUND COMPLETE: %d moved, %d too small, %d false rows over %d arms" % (moved, small, false, len(arms)))
sys.exit(1 if moved or small or false else 0)

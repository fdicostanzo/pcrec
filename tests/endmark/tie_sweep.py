#!/usr/bin/env python3
"""tests/endmark/tie_sweep.py -- K261: a generated population of end-pinned
alternations, compiled one by one. A pattern PCRE2 accepts must never end in
an internal error: that is two constructions of the compiler disagreeing
(K261: the tie fact counted a tie in a context no text produces).

An arm is a few atoms (letters, `\\s`, `\\w`, `\\n`, classes, short repeats),
assertions (`\\b`, `\\B`, one- and two-character look-behinds, a look-ahead at
the newline) and a line end (`$`, `\\Z`, `\\z`); a pattern is one to four arms.
`--family anchored` puts `^`, `\\A`, `\\G` or `(?m)^` on some arms and leaves the
line end off some: the population for the compiler's other
construction-against-construction checks (docs/dev/known_issues.md K261).

Usage: tie_sweep.py PCREC [--n N] [--seed S] [--jobs J] [--enc byte|utf8]
                    [--family end|anchored] [--ref REFPCREC] [--sample K FILE]
                    [-- PCREC-FLAGS...]
  --ref     also compile with another pcrec and list the patterns whose
            artifact differs (movers) and those only it refuses.
  --sample  write K of the compiled patterns to FILE in b3diff.py's format
            (every tagged and two-seed one first), for the answer check:
            b3diff.py PCREC FILE SCRATCH.
Not a `make test` section (minutes): a lane and review instrument, its
witnesses are rows of b3_rows.rxt. Exit 1 on an internal error, or where
fewer than 90 % of the patterns compiled (K35: a population that is refused
tests nothing)."""
import concurrent.futures, random, subprocess, sys

ATOMS = ["a", "b", "x", r"\w", r"\s", r"\n", "[ab]", r"[a\n]", ".", r"\w+", "a+", r"\s*",
         r"\s+?", "x?", r"\n?", r"[^a]"]
ASSERTS = [r"\b", r"\B", "(?<=ab)", "(?<=a)", "(?<!b)", "(?<!a)", r"(?<=\n)", r"(?<!\s)",
           r"(?<!\n)", r"(?=\n)", r"(?!\w)"]
ENDS = ["$", "$", r"\Z", r"\z"]
STARTS = ["^", r"\A", r"\G", "(?m:^)", r"\b^", r"^\B"]
WIDE = ["é", r"\x{e9}", "[é ]", r"\p{L}"]

def arm(r, atoms, family):
    s = "".join(r.choice(ASSERTS) if r.random() < .4 else r.choice(atoms)
                for _ in range(r.randrange(1, 5)))
    if family == "end":
        return s + r.choice(ENDS)
    if r.random() < .8: s = r.choice(STARTS) + s
    return s + (r.choice(ENDS) if r.random() < .4 else "")

def patterns(n, seed, enc, family):
    r, seen = random.Random(seed), {}
    atoms = ATOMS + (WIDE if enc == "utf8" else [])
    while len(seen) < n:
        p = "|".join(arm(r, atoms, family) for _ in range(r.randrange(1, 5)))
        if r.random() < .1: p = "(" + p + ")"
        seen.setdefault(p)
    return list(seen)

def main():
    a = sys.argv[1:]
    flags = []
    if "--" in a: flags = a[a.index("--") + 1:]; a = a[:a.index("--")]
    pcrec, a = a[0], a[1:]
    o = {"--n": "50000", "--seed": "1", "--jobs": "4", "--enc": "byte",
         "--family": "end", "--ref": None}
    sample = None
    while a:
        if a[0] == "--sample": sample = (int(a[1]), a[2]); a = a[3:]
        elif a[0] in o: o[a[0]] = a[1]; a = a[2:]
        else: sys.exit("unknown argument " + a[0])
    enc = o["--enc"]

    def comp(binary, p, *extra):
        return subprocess.run([binary, "-p", "rx", "--features", "all", "-e", enc, *flags,
                               *(extra or ("-o", "-")), "--pattern", p],
                              capture_output=True, timeout=120)
    def one(p):
        r = comp(pcrec, p)
        form = "-"
        if sample and r.returncode == 0:
            for line in comp(pcrec, p, "--emit-facts").stdout.decode().split("\n"):
                f = line.split("\t")
                if len(f) > 6 and f[1] == "end_mark" and "form=" in f[6]:
                    form = f[6].split("form=")[1].split(",")[0]
        ref = comp(o["--ref"], p) if o["--ref"] else None
        return p, r, form, ref

    pats = patterns(int(o["--n"]), int(o["--seed"]), enc, o["--family"])
    ok, internal, refused, movers, only_ref, forms = 0, [], {}, [], [], {}
    with concurrent.futures.ThreadPoolExecutor(int(o["--jobs"])) as ex:
        for p, r, form, ref in ex.map(one, pats):
            err = r.stderr.decode(errors="replace").strip()
            if r.returncode == 0: ok += 1; forms.setdefault(form, []).append(p)
            elif "internal error" in err or r.returncode < 0: internal.append((p, err))
            else: refused[err[:60]] = refused.get(err[:60], 0) + 1
            if ref is not None:
                if ref.returncode and not r.returncode:
                    only_ref.append((p, ref.stderr.decode(errors="replace").strip()))
                elif ref.stdout != r.stdout or ref.returncode != r.returncode:
                    movers.append(p)
    for p, e in internal[:20]: print("INTERNAL %r: %s" % (p, e))
    for p in movers[:40]: print("MOVED %r" % p)
    for p, e in only_ref[:40]: print("REF-REFUSED %r: %s" % (p, e[:110]))
    for e, k in sorted(refused.items(), key=lambda x: -x[1])[:5]: print("refused %d: %s" % (k, e))
    print("tie_sweep %s %s seed %s %s: patterns %d compiled %d internal %d refused %d%s forms %s"
          % (o["--family"], enc, o["--seed"], " ".join(flags) or "-", len(pats), ok, len(internal),
             sum(refused.values()),
             " movers %d ref-refused %d" % (len(movers), len(only_ref)) if o["--ref"] else "",
             {k: len(v) for k, v in sorted(forms.items())} if sample else "not asked"))
    if sample:
        r = random.Random(7)
        pick = []
        for f in sorted(forms, key=lambda f: (f != "two-seed", f != "tagged", f)):
            v = forms[f][:]; r.shuffle(v)
            pick += v[:max(1, (sample[0] - len(pick)) // 2 if f in ("two-seed", "tagged")
                           else sample[0] - len(pick))]
        with open(sample[1], "w", encoding="utf-8") as h:
            for p in pick[:sample[0]]: h.write("%s\t%s\n" % (p, enc))
    sys.exit(1 if internal or ok < .9 * len(pats) else 0)

if __name__ == "__main__":
    main()

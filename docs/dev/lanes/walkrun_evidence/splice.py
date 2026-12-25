#!/usr/bin/env python3
"""splice.py: a stand-in compiler (BINS, FORM) whose landmark walk tests the needed byte (main's text) and then the
needed run (v1's text), for price3.py. FORM: v2 the run at both places of the walk's test; v3 at the count's place only;
v4, v5 as v3, once n/4, n bytes are walked; v6, v7 a run search that stops after as many false candidates as the walk has
paid for (paid/8, paid/4) and resumes when the paid doubles; v8 one such search a call, no stop where the run's scan byte
is the landmark's; v9 the run only there; v10 v8 with the trigger on walked bytes alone; v11 v3 with the run search out of
line; v12 v10 with it out of line."""
import os, re, subprocess, sys
S = os.environ["BINS"] + "/"      # holds main and v1 (v1 = main with run_stated.patch)
form = os.environ["FORM"]
FORM0 = form
if form == "v10": form = "v8"
if form == "v11": form = "v3"
if form == "v12": form = "v8"
a = sys.argv[1:]
if "-o" in a:
    i = a.index("-o"); out = a[i + 1]; a = a[:i] + a[i + 2:]
else: out = "-"
r = [subprocess.run([S + b] + a + ["-o", "-"], capture_output=True) for b in ("main", "v1")]
if r[0].returncode: sys.stderr.buffer.write(r[0].stderr); sys.exit(r[0].returncode)
m, v = (x.stdout.decode("latin1") for x in r)
P1 = re.compile(r"(            lmwalk_pays = \(size_t\)-1;   // once a call\n)(.*?)(        \}\n)", re.S)
P2 = re.compile(r"(            if \(lmwalk_pays != \(size_t\)-1\) \{\n)(.*?)(            \}\n            break;\n)", re.S)
if P1.search(v):
    b1 = P1.search(m)[2] if P1.search(m) else ""
    b2 = P2.search(m)[2] if P2.search(m) else ""
    r1 = P1.search(v)[2]; r2 = P2.search(v)[2]
    if form in ("v8", "v9"):
        # the run's scan byte is the landmark's: each false candidate is a landmark the walk would pay for (v3);
        # else (v8) ONE search that stops after as many false candidates as the walk has paid for; v9: no run there
        lm = re.search(r"memchr\(subject \+ landmark_position, (\d+)", v)
        sc = re.search(r"size_t rx_reqrun__body.*?memchr\(subject \+ pos[^,]*, (\d+)", v, re.S)
        same = lm and sc and lm[1] == sc[1]
        form = "v3" if same else "v6" if form == "v8" else "none"
        one = True
        if form == "none": v = m
    else: one = False
    if form != "none" and b1 != r1:
        if form == "v2":
            v = P1.sub(lambda x: x[1] + b1 + r1 + x[3], v); v = P2.sub(lambda x: x[1] + b2 + r2 + x[3], v)
        elif form == "v3":
            v = P1.sub(lambda x: x[1] + b1 + r1 + x[3], v); v = P2.sub(lambda x: x[1] + b2 + x[3], v)
        elif form in ("v6", "v7"):
            # the run search bails out after as many false candidates as the walk has paid for, and resumes there
            fn = re.search(r"static inline size_t rx_reqrun__body\(.*?\n\}\n", v, re.S)[0]
            assert fn.count("pos = cand + 1;") == 1, fn
            nf = fn.replace("rx_reqrun__body(const unsigned char *subject, size_t n, size_t pos)",
                            "rx_reqrunb(const unsigned char *subject, size_t n, size_t *from, size_t budget)\n")
            nf = nf.replace("{", "{\n    size_t pos = *from;", 1).replace("pos = cand + 1;",
                            "{ pos = cand + 1; if (!budget--) { *from = pos; return n + 1; } }")
            v = v.replace(fn, fn + nf, 1)
            div = {"v6": 8, "v7": 4}[form]
            v = P1.sub(lambda x: x[1] + b1 + x[3] + ("""        if (lmwalk_read + 8 * lmrun_hits > lmrun_due) {
            size_t cost = lmwalk_read + 8 * lmrun_hits;
            size_t r = rx_reqrunb(subject, subject_length, &lmrun_from, (cost - lmrun_spent) / %d);
            if (r == subject_length) return 0;
            lmrun_spent = cost;
            lmrun_due = r < subject_length ? (size_t)-1 : 2 * cost;
        }
        lmrun_hits++;
""" % div).replace("(size_t)-1 : 2 * cost", "(size_t)-1 : (size_t)-1" if one else "(size_t)-1 : 2 * cost"), v)
            v = P2.sub(lambda x: x[1] + b2 + x[3], v)
            v = v.replace("    size_t lmwalk_read = 0;\n", """    size_t lmwalk_read = 0;
    size_t lmrun_from = search_from, lmrun_spent = 0, lmrun_hits = 0, lmrun_due = (subject_length - search_from) / 32;
""")
        else:
            div = {"v4": "/ 4", "v5": ""}[form]
            v = P1.sub(lambda x: x[1] + b1 + x[3] + "        if (lmwalk_read > lmrun_pays) {\n            lmrun_pays = (size_t)-1;\n" + r1 + "        }\n", v)
            v = P2.sub(lambda x: x[1] + b2 + x[3], v)
            v = v.replace("    size_t lmwalk_read = 0;\n", "    size_t lmwalk_read = 0;\n    size_t lmrun_pays = (subject_length - search_from) %s;\n" % div)
if FORM0 in ("v10", "v12"):      # the trigger counts walked bytes alone; the budget also counts the landmarks
    v = v.replace("if (lmwalk_read + 8 * lmrun_hits > lmrun_due) {", "if (lmwalk_read > lmrun_due) {")
if FORM0 in ("v11", "v12"):      # the run search out of line
    v = v.replace("static inline size_t rx_reqrunb", "static __attribute__((noinline, cold)) size_t rx_reqrunb")
    v = v.replace("static inline size_t rx_reqrun__body", "static __attribute__((noinline, cold)) size_t rx_reqrun__body")
if out == "-": sys.stdout.buffer.write(v.encode("latin1"))
else:
    subprocess.run([S + "v1"] + a + ["-o", out], check=True, capture_output=True)   # the header beside it
    open(out, "w", encoding="latin1").write(v)

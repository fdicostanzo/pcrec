#!/usr/bin/env python3
"""growth.py OLD NEW -- instructions of one find-all and one match-here at 4, 16 and 64 KiB, today and with the trial: the quadratic witnesses
(K199, K202, K238), the `\\G` shapes the feature leaves alone, the splits a missing fallback would lose, and the ModSecurity pattern."""
import os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); A = H + "/../caretarch_evidence"; sys.path.insert(0, H + "/../reread_evidence"); import census
sqli = next(p for p, t in census.population("wild") if "group_concat|load_file" in p and "^(?:json" in p)
W = [(r"(?<=key=)[a-z]+[^#]*d(?:$|^)", "6b65793d616220", "6423"), (r"(?:^|b)[a-c]+\d", "62", "-"), (r"(?:\G|b)[a-c]+\d", "62", "-"), (r"(?m)^a[^q]*q$", "610a", "7178"), (r"(?m)^a|\Gb", "6320", "-"),
     (r"^\w{16}\d\w*:|d$", "61", "-"), (r"^\w{16}\d\w*:|d$", "612031", "-"), (sqli, "616220", "-")]
for enc in ("byte", "utf8"):
    for p, u, s in W:
        d = tempfile.mkdtemp(prefix="caret2g."); os.mkdir(d + "/o"); st = []
        for cc, o in ((sys.argv[1], d + "/o/rx.c"), (sys.argv[2], d + "/rx.c")):
            subprocess.run([cc, "-p", "rx", "--features", "all", "-fno-comments", "-e", enc, "-o", o, "--pattern", p.encode("latin1")], check=True)
            st.append("/".join(re.findall(r'#define RX_(?:ENGINE|DFA_SCAN|DFA_MATCH|ENGINE_SEL|DFA_PREFILTER) "([^"]*)"', open(o, encoding="latin1").read())))
        subprocess.run(["sh", "-c", 'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp', "sh", d, A + "/two_drv.c"], check=True)
        print("==", enc, p[:70], "unit", u, "suffix", s, "|", st[0], "->", st[1])
        for m in (["find", "-", u, s], ["match", "78"]):
            r = [re.search(r"before (\d+) after (\d+)(.*)", subprocess.run(["timeout", "200", d + "/cmp", *m, str(n)], capture_output=True, text=True).stdout) for n in (4096, 16384, 65536)]
            print("  %-5s today %s | trial %s %s" % (m[0], " ".join(x[1] for x in r), " ".join(x[2] for x in r), " ".join(x[3] for x in r).strip()))

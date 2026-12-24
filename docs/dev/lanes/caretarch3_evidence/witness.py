#!/usr/bin/env python3
"""witness.py OLD CURED -- (1) the limit and mix witnesses of r332 G2, G3, G6: stamps today and with the feature, `same` when the C is byte-identical,
LOSS when the DFA, a prefilter or acceptance is lost; (2) the costs quoted outside the 54 patterns: find-all instructions today and with the feature."""
import os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); A = H + "/../caretarch_evidence"; sys.path.insert(0, H + "/../reread_evidence"); import census
OLD, NEW = sys.argv[1:3]; SR = "--size-cap=refuse"; big = r"(^[ab]{14}a[ab]*c|d)(e|f)"
W = [("byte", r"(?:^|a)(?=[ab]{10}\d)\w+z"), ("utf8", r"(?:^|\s)(\p{L}+)\d\p{L}+"), ("utf8", r"(?:^|\s)\p{L}+\d"), ("utf8", r"(?:^|\s)\p{L}+\d", SR),
     ("byte", big), ("byte", big, "-fprefilter"), ("byte", big, "--engine=vm", "-fprefilter"), ("byte", r"^[ab]{14}a[ab]*c|d"), ("byte", r"^[ab]{14}a[ab]*c|d", "--engine=dfa"),
     ("byte", r"^z|(?<=[bdfhjlnp])1|(?<=[cdghklop])2|(?<=[efghmnop])3|(?<=[i-p])4"), ("byte", r"(?:^|\G)a+"), ("byte", r"^a+|\Gb$"), ("byte", r"(?:^|(?<=a))[a-c]+\d"),
     ("byte", r"(?:^)?[a-c]+\d"), ("byte", r"ab\A"), ("byte", r"(?<=key=)[a-z]+[^#]*d(?:$|^)")]
def emit(cc, e, p, o, f):
    r = subprocess.run(["timeout", "60", cc, "-p", "rx", "--features", "all", "-fno-comments", "-e", e, *o, "-o", f, "--pattern", p], capture_output=True, text=True)
    if r.returncode: return {"ENGINE": "refused"}, None
    c = open(f, encoding="latin1").read(); return dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', c)), c
sh = lambda s: "/".join(s.get(k, "-") for k in ("ENGINE", "VM_PREFILTER", "DFA_SCAN", "COMPOUND", "DFA_SCAN_EDGE"))
for e, p, *o in W:
    d = tempfile.mkdtemp(prefix="caret3w."); a, ca = emit(OLD, e, p, o, d + "/rx.c"); b, cb = emit(NEW, e, p, o, d + "/rx.c")
    loss = (a["ENGINE"] != "refused" and b["ENGINE"] == "refused") or (a["ENGINE"] == "dfa" and b["ENGINE"] == "vm") or (a.get("VM_PREFILTER", "none") != "none" and b["ENGINE"] == "vm" and b.get("VM_PREFILTER", "none") == "none")
    print(e, p, *o, "|", sh(a), "->", sh(b), "|", "LOSS" if loss else "same" if ca == cb else "moved")
T = tempfile.mkdtemp(prefix="caret3w.")
def put(n, b): open(T + "/" + n, "wb").write(b); return T + "/" + n
dec = subprocess.run(["git", "-C", census.ROOT, "show", "2445eaca0:docs/dev/decisions.md"], capture_output=True).stdout.replace(b"#", b"")[:200000]
csv = b"".join(b"%d,Smith,John,%d Main Street,Springfield,2026-12-%02d,%d.%02d\n" % (i, i * 7 % 900, i % 28 + 1, i * 13 % 5000, i % 100) for i in range(4000))[:262144]
K = r"(?<=key=)[a-z]+[^#]*d(?:$|^)"
C = [(K, "d and newline, 256 KiB", put("dn", b"d\n" * 131072)), (K, "prose without #, no match", put("pn", dec)), (K, "prose without #, one match at the end", put("pm", dec + b"key=ad")), (K, "d and newline, 256 KiB, one match at the end", put("dm", b"d\n" * 131072 + b"key=ad")),
     (r"(?:^|,)[^,\n]*", "a CSV file", put("csv", csv)), (r"(?:^|\n)\s*(?:\n|$)", "newlines, 256 KiB", put("nl", b"\n" * 262144)),
     (r"(?:^|\n)\s*(?:\n|$)", "newlines, 8 KiB", put("nl8", b"\n" * 8192)), (r"(?:^|(?<=a))[a-c]+\d", "a, 4 KiB", put("a4", b"a" * 4096)),
     (r"(?:^|(?<=a))[a-c]+\d", "a, 16 KiB", put("a16", b"a" * 16384))]
for p, n, f in C:
    d = tempfile.mkdtemp(prefix="caret3w."); os.mkdir(d + "/o"); emit(OLD, "byte", p, [], d + "/o/rx.c"); emit(NEW, "byte", p, [], d + "/rx.c")
    subprocess.run(["sh", "-c", 'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp', "sh", d, A + "/two_drv.c"], check=True)
    r = subprocess.run(["timeout", "200", d + "/cmp", "file", f], capture_output=True, text=True).stdout.split("\n")[0]; m = re.search(r"matches (\d+) before (\d+) after (\d+)(.*)", r)
    print("%s on %s: %s matches, today %s, trial %s, %.2f times%s" % (p, n, m[1], m[2], m[3], int(m[3]) / max(1, int(m[2])), m[4]))

"""lane capdesign: programs pcrec REFUSES today and the trial compiles (`&` with fixed groups; a UCP word boundary with fixed groups).
The trial's first match and every group against a brute-force model written from pattern_language.md 7.13p1a: leftmost start, the left
operand's ends longest first (every left operand here prefers its longest end), accepted when every filter matches exactly that stretch.
Python re gives the operands and the groups. TRIAL= SCR= BASE= python3 refused_today.py"""
import itertools, os, re, subprocess
S = os.environ["SCR"] + "/../hand"
CASES = [("(ab)c&[a-c]+", "(ab)c", ["[a-c]+"], [], "abcx"), ("(a+)b&a*b", "(a+)b", ["a*b"], [], "abx"), ("(a+)&aa", "(a+)", ["aa"], [], "ab"),
         ("x(a)&..", "x(a)", [".."], [], "xab"), ("(a*b)&~aab", "(a*b)", [], ["aab"], "ab"), ("a(b+)c&.{4}", "a(b+)c", [".{4}"], [], "abc"),
         ("(a)[ab]*(b)&~(?:ab)*", "(a)[ab]*(b)", [], ["(?:ab)*"], "ab")]
MAIN = '#include <stdio.h>\n#include <string.h>\nint main(void){static char s[256];while(fgets(s,256,stdin)){size_t n=strlen(s)-1;ptrdiff_t c[RX_NCAPS][2];int r=rx_search(s,n,0,c);printf("%d",r);if(r==1)for(int i=0;i<RX_NCAPS;i++)printf(" %td,%td",c[i][0],c[i][1]);puts("");}}\n'
def model(A, yes, no, s):
    for a in range(len(s) + 1):
        for b in range(len(s), a - 1, -1):
            m = re.fullmatch(A, s[a:b])
            if m and all(re.fullmatch(y, s[a:b]) for y in yes) and not any(re.fullmatch(x, s[a:b]) for x in no):
                return "1 " + " ".join("%d,%d" % (a + p, a + q) for p, q in m.regs)
    return "0"
bad = tot = 0
for pat, A, yes, no, alpha in CASES:
    b = subprocess.run([os.environ["BASE"], "--features", "all,bool-ops", "-p", "rx", "-o", S + "/b.c", "--pattern", pat], capture_output=True)
    subprocess.run([os.environ["TRIAL"], "--features", "all,bool-ops", "-p", "rx", "-o", S + "/r.c", "--pattern", pat], check=True)
    open(S + "/rm.c", "w").write('#include "r.c"\n' + MAIN)
    subprocess.run(["gcc", "-O1", "-w", S + "/rm.c", "-o", S + "/rm"], check=True)
    subj = ["".join(t) for n in range(0, 8) for t in itertools.product(alpha, repeat=n)][:30000]
    got = subprocess.run([S + "/rm"], input="".join(x + "\n" for x in subj).encode(), capture_output=True).stdout.decode().split("\n")
    d = [(x, g, model(A, yes, no, x)) for x, g in zip(subj, got) if g != model(A, yes, no, x)]
    hit = sum(g.startswith("1") for g in got)
    tot += len(subj); bad += len(d); print("%-24s today %s; trial: %d texts, %d matches, %d differ %s" % (pat, "REFUSED" if b.returncode else "compiles", len(subj), hit, len(d), d[:2]))
print("texts", tot, "differences", bad)

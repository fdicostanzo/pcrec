#!/usr/bin/env python3
"""pinned.py OLD NEW -- the rule "every interior start dead: answer from the match-here machine", tried without building it. For every
start-pinned pattern (today one attempt) on the DFA: today's search from 0 against the prototype's own `rx_match` at 0, on 256 KiB of
specification text and on 400 random texts. Prints same/different, whether the match-here machine exists, and the ratio of instructions."""
import collections, os, random, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "reread_evidence")); sys.path.insert(0, HERE)
import census
from forms import emit_src
DRV = r'''
#include <linux/perf_event.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>
#include "rx.h"
extern int o_rx_search(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
static ptrdiff_t c[4096][2]; static int fd; static long long ins(void){long long v=0;if(read(fd,&v,8)!=8)v=0;return v;}
static long new_(const unsigned char*s,size_t n){rx_ctx x={.subject=s,.len=n,.pos=0};return rx_match(&x);}
int main(int ac,char**v){struct perf_event_attr a;memset(&a,0,sizeof a);a.type=PERF_TYPE_HARDWARE;a.size=sizeof a;a.config=PERF_COUNT_HW_INSTRUCTIONS;a.exclude_kernel=1;a.exclude_hv=1;
fd=(int)syscall(SYS_perf_event_open,&a,0,-1,-1,0);long dif=0,hit=0;char l[1<<16];static unsigned char s[1<<22];
while(fgets(l,sizeof l,stdin)){size_t n=strcspn(l,"\n")/2;unsigned char*e=malloc(n+1);for(size_t i=0;i<n;i++){unsigned x;sscanf(l+2*i,"%2x",&x);e[i]=x;}
int g=o_rx_search(e,n,0,c);long m=new_(e,n);long w=g==1?(long)c[0][1]:-1;dif+=g==1&&c[0][0]!=0;dif+=w!=m;hit+=g==1;free(e);}
FILE*f=fopen(v[1],"rb");size_t n=fread(s,1,262144,f);int g=o_rx_search(s,n,0,c);long long i=ins();g=o_rx_search(s,n,0,c);long long j=ins();new_(s,n);long long k=ins();long m=new_(s,n);long long q=ins();dif+=(g==1?(long)c[0][1]:-1)!=m;
printf("%ld %ld %lld %lld\n",dif,hit,j-i,q-k);return 0;}'''
if __name__ == "__main__":
    text = tempfile.mkdtemp(prefix="caret.t.") + "/text"
    open(text, "wb").write(open(os.path.join(census.ROOT, "docs/spec/tuning.md"), "rb").read()[:262144])
    t = collections.Counter(); rat = []
    for p, tag in census.population(None):
        if "^" not in p and "\\A" not in p: continue
        d = tempfile.mkdtemp(prefix="caret.p."); os.mkdir(d + "/o")
        o = emit_src(sys.argv[1], p, d + "/o/rx.c")
        m = o and re.search(r"start_max = (0|search_from)\b", o)
        if not m or 'RX_ENGINE "dfa"' not in o or 'RX_COMPOUND "split"' in o: continue
        n = emit_src(sys.argv[2], p, d + "/rx.c")
        if n is None: t["refused by the prototype"] += 1; print("refused", p); continue
        have = 'RX_DFA_MATCH "unwrapped"' in n
        r = random.Random(p); ts = [x for y in census.texts(p, o, r)[0] for x in (y[1], y[1] * 2, y[2], y[1] + y[2])] + [bytes(r.choice(b"ab c1\n-xyz") for _ in range(r.randrange(12))) for _ in range(400)]
        open(d + "/d.c", "w").write(DRV)
        b = subprocess.run(["sh", "-c", 'gcc -O2 -w -I"$1/o" -c "$1/o/rx.c" -o "$1/o.o" && nm -g --defined-only "$1/o.o" | awk \'{print $3 " o_" $3}\' > "$1/sym" && objcopy --redefine-syms="$1/sym" "$1/o.o" && gcc -O2 -w -I"$1" "$1/d.c" "$1/rx.c" "$1/o.o" -o "$1/x"', "sh", d], capture_output=True)
        if b.returncode: t["nobuild"] += 1; print("nobuild", p, b.stderr[-200:]); continue
        q = subprocess.run([d + "/x", text], input="\n".join(x.hex() for x in ts) + "\n", capture_output=True, text=True, timeout=60).stdout.split()
        dif, hit, a, z = map(int, q); t["same" if not dif else "DIFFERENT", "match-here machine" if have else "no match-here machine"] += 1; t["patterns with a hit"] += hit > 0
        rat.append((z / max(a, 1), p)); print('row', a, z, p[:140], sep='\t')
        if dif or not have: print(q, have, p)
    for k, v in t.items(): print("#", v, k)
    v = sorted(rat); print("# ratio median %.2f min %.2f max %.2f; over 1.05: %d; over 1.25: %d of %d" % (v[len(v) // 2][0], v[0][0], v[-1][0], sum(x[0] > 1.05 for x in v), sum(x[0] > 1.25 for x in v), len(v)))

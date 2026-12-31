#!/usr/bin/env python3
"""vmtwin: which arms of the sabotage matrix, the corpus arm aside, read an artifact whose search left the VM. Every arm
named by a row that plants in the VM's, possessify's or the capture passes' code and does not have the `harness` arm: the scripts the arm runs (read from the matrix)
run once in COPY, whose build/pcrec and build/pcrec-harness are wrappers that note each output with RX_VM_SEARCH "dfa".
  python3 -I arms.py TREE COPY OUTDIR [JOBS]     prints: arm, its rows so planted, scripts, exit codes, compiles, moved compiles"""
import collections, glob, os, re, stat, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
T, C, OUT = sys.argv[1:4]
J = int(sys.argv[4]) if len(sys.argv) > 4 else 3
rows = collections.defaultdict(list)
for f in glob.glob(T + '/tests/mech/sabotages/S*.sh'):
    s = open(f, encoding='utf-8').read()
    g = lambda k: (re.findall(r'^%s=["\']?([^"\'\n]*)' % k, s, re.M) or [''])[-1]
    su = g('SAB_SUITES').split()
    if 'harness' not in su and re.match(r'src/(gen/(emit_vm|vm_stmt|emit_comb)|opt/(possessify|mark_|atomic|revdet|mrl|callgraph|select_engine)|core/cpset)', g('SAB_FILE')):
        for a in su:
            rows[a].append(os.path.basename(f).split('_')[0])
m = open(T + '/tests/mech/run_sabotage_matrix.sh', encoding='utf-8').read()
body = {}
for b in re.finditer(r'^            ([a-z0-9|-]+)\)\n(.*?)^                ;;', m, re.M | re.S):
    for a in b[1].split('|'):
        body[a] = [x for x in dict.fromkeys(re.findall(r'\$tree/((?:tests|memfn)/[\w./-]+\.(?:sh|py))', b[2]))]
WRAP = '''#!/usr/bin/env bash
"%s" "$@"; rc=$?
o=; p=; for a in "$@"; do [ "$p" = -o ] && o="$a"; p="$a"; done
echo c >> "$MOVED_LOG.n"
[ "$rc" = 0 ] && [ -f "$o" ] && grep -q '_VM_SEARCH *"dfa"$' "$o" && printf '%%q ' "$@" >> "$MOVED_LOG" && echo >> "$MOVED_LOG"
exit $rc
'''
for b in ('pcrec', 'pcrec-harness'):
    p = C + '/build/' + b
    if not os.path.exists(p + '.real'):
        os.rename(p, p + '.real')
        open(p, 'w').write(WRAP % (p + '.real'))
        os.chmod(p, 0o755)


def one(a):
    log = f'{OUT}/{a}'
    rcs = []
    for s in body.get(a, []):
        r = subprocess.run(['/usr/bin/gnutimeout', '1500', 'python3' if s.endswith('.py') else 'bash', f'{C}/{s}'], stdin=subprocess.DEVNULL,
                           stdout=open(log + '.out', 'a'), stderr=subprocess.STDOUT, cwd=C,
                           env=dict(os.environ, PCREC=C + '/build/pcrec', PCREC_HARNESS=C + '/build/pcrec-harness', PROCS='2', EVERY='8', MOVED_LOG=log))
        rcs.append(r.returncode)
    n = lambda f: sum(1 for _ in open(f, 'rb')) if os.path.exists(f) else 0
    print(a, len(rows[a]), ' '.join(body.get(a, [])) or '-', rcs, n(log + '.n'), n(log), sep='\t', flush=True)


with ThreadPoolExecutor(J) as ex:
    list(ex.map(one, sorted(rows, key=lambda a: -len(rows[a]))))

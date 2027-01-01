import glob, os, re, sys, collections
T, ARMS = sys.argv[1:3]
mv = {l.split('\t')[0]: int(l.split('\t')[5]) for l in open(ARMS)}
c = {}
for f in sorted(glob.glob(T + '/tests/mech/sabotages/S*.sh')):
    s = open(f, encoding='utf-8').read()
    g = lambda k: (re.findall(r'^%s=["\']?([^"\'\n]*)' % k, s, re.M) or [''])[-1]
    su = g('SAB_SUITES').split()
    if 'harness' in su or not re.match(r'src/(gen/(emit_vm|vm_stmt|emit_comb)|opt/(possessify|mark_|atomic|revdet|mrl|callgraph|select_engine)|core/cpset)', g('SAB_FILE')):
        continue
    hit = [a for a in su if mv.get(a)]
    if hit: c[os.path.basename(f).split('_')[0]] = (hit, [a for a in su if a not in hit])
print(len(c)); n = collections.Counter(' '.join(h) for h, _ in c.values()); print(n)
print(' '.join(f'{i}:{"/".join(h)}' for i, (h, _) in c.items()))

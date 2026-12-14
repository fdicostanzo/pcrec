import sys,codecs
W='/home/pcrec/projects/pcrec/worktrees/u3flip'
S='/var/tmp/pcrec-pcrec/scratch/u3flip/'
sys.path.insert(0,W+'/scripts'); import emit_sweep as es
D='/home/pcrec/projects/pcrec/worktrees/u3cmp/docs/dev/lanes/'
pats=es.enumerate_corpus(S+'bin/pcrec.4a',W,30)
print('enumerated rows',len(pats),'distinct',len({p for _,_,p in pats}))
key2pat={}
for f,kind,pat in pats: key2pat.setdefault(f"{f}:{kind}:{pat[:60]!r}",set()).add(pat)
bund=set()
for l in open(D+'u3s0a_inputs/tuples.tsv',encoding='latin1'):
    p=l.split('\t')
    if p[0]=='pattern_esc':continue
    bund.add(codecs.escape_decode(p[0].encode('latin1'))[0])
print('bundle distinct',len(bund))
allp={p if isinstance(p,bytes) else p.encode('latin1') for _,_,p in pats}
print('enum distinct bytes',len(allp),'in bundle',len(allp&bund),'enum-not-bundle',len(allp-bund),'bundle-not-enum',len(bund-allp))
for name,cls in (('M','mover'),('MU','mover'),('MD','asymmetric')):
    keys=[l.rstrip('\n').split('\t') for l in open(S+f'movers_{name}.tsv') if l.startswith('c-default\t'+cls)]
    ps=set();miss=0
    for k in keys:
        s=key2pat.get(k[2])
        if s is None: miss+=1;continue
        for p in s: ps.add(p if isinstance(p,bytes) else p.encode('latin1'))
    print(name,'rows',len(keys),'unmatched keys',miss,'distinct pats',len(ps),'in bundle',len(ps&bund),'outside',len(ps-bund))
    open(f'/var/tmp/pcrec-pcrec/scratch/u3cmp/movpats_{name}.txt','w').write('\n'.join(sorted(p.hex() for p in ps)))
keys=[l.rstrip('\n').split('\t') for l in open('/var/tmp/pcrec-pcrec/scratch/u3flip/movers_MD.tsv') if l.startswith('stderr\tmover')]
ps=set()
for k in keys:
    for p in key2pat[k[2]]: ps.add(p)
print('MD stderr rows',len(keys),'distinct',len(ps),'in bundle',len(ps&bund))

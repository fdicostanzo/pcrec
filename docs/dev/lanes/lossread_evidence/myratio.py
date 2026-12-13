# independent reduction: per (pattern,regime,form) per trial sum over common subjects of elapsed/iter; median of 5
import json,sys,statistics,glob,collections
R='/home/pcrec/projects/pcrec-bench/store/records/capability@0.4/'
recs={'pcrec':'pcrec_8ebbb8813_auto-caps-simdna/*20261213T102225Z*','jit':'libpcre2_10.46_jit-caps-simdna/*20261213T112515Z*',
 're2':'re2_11.0.0_default-caps-simdna/*20261213T123751Z*','rust':'rust_1.13.1_default-caps-simdna/*20261213T134804Z*',
 'vs':'vectorscan_5.4.11_block-som-nocaps-simd/*20261213T131013Z*'}
def load(p):
    f=glob.glob(R+p); assert len(f)==1,f
    sha={};pat={};cells=collections.defaultdict(lambda: collections.defaultdict(dict));out={}
    for l in open(f[0]):
        d=json.loads(l)
        if d['kind']=='setup':
            for s in d['subjects']: sha[s['subject_id']]=s['sha256']
            for p in d['patterns']: pat[p['pattern_id']]=p['canonical_sha256']
        elif d['kind']=='match':
            t=d.get('timing')
            if not t or not t.get('iterations'): continue
            k=(d['pattern_id'],d['regime'],d.get('form','plain'))
            cells[k][d['subject_id']][d['trial']]=t['elapsed_ns']/t['iterations']
            out[(k,d['subject_id'])]=d.get('match_outcome')
    return sha,pat,cells,out
D={e:load(p) for e,p in recs.items()}
def ratio(e,pid,reg,form='plain'):
    ps,pp,pc,po=D['pcrec']; es,ep,ec,eo=D[e]; k=(pid,reg,form)
    if k not in pc or k not in ec or pp.get(pid)!=ep.get(pid): return None
    subs=[s for s in pc[k] if s in ec[k] and ps[s]==es[s]]
    def sums(c): 
        tr=set.intersection(*[set(c[k][s]) for s in subs]); return [sum(c[k][s][t] for s in subs) for t in sorted(tr)]
    a=sums(pc); b=sums(ec)
    return statistics.median(a)/statistics.median(b), min(a)/max(b), max(a)/min(b), len(subs), statistics.median(a), statistics.median(b)
if __name__=='__main__':
    for e,pid,reg in [('re2','wild-datetime-moment-iso8601','large-subject-throughput'),('jit','wild-waf-crs-942270-union-select','large-subject-throughput'),('vs','wild-codegrammar-json-constant','large-subject-throughput'),('rust','wild-codegrammar-json-constant','large-subject-throughput')]:
        print(e,pid,ratio(e,pid,reg))

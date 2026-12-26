"""the count: every captures-only pattern of recount.tsv through tdfa_eval.md's own structure census (eval_census.one), unchanged but for the UCP
flag, which that script read as utf8; here a UCP pattern is outside the instrument.   count.py recount.tsv > count.tsv   (J processes)"""
import csv,os,sys
from multiprocessing import Pool
W=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../..')
os.environ.setdefault('SPIKE_DIR',W+'/studies/dfacap_spike');sys.path.insert(0,W+'/docs/design/dfa_engine/dfa_captures')
import eval_census as E
csv.field_size_limit(1<<24)
def rows(f):return [r for r in csv.DictReader(open(f),delimiter='\t',quoting=csv.QUOTE_NONE) if r['engine']=='vm' and r['why'].startswith('capture group') and r['engine_nc']=='dfa']
def f(r):
    if 'u' in r['flags']:o={c:'' for c in E.COLS};o.update(cls='out',why='UCP',pattern_esc=r['pattern_esc'])
    else:o=E.one(r)
    o.update(src=r['src'],name=r['name'],enc=r['enc'],flags=r['flags'],ncaps=r['ncaps'],prefilter=r['prefilter'],tracked=int('tracked' in r['offsets']));return o
C='src name enc flags ncaps prefilter tracked'.split()+E.COLS
if __name__=='__main__':
    print('\t'.join(C))
    with Pool(int(os.environ.get('J','3'))) as p:
        for o in p.imap(f,rows(sys.argv[1]),chunksize=1):print('\t'.join(str(o[c]) for c in C),flush=True)

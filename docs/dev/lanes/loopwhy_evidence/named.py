import os,sys
D='/var/tmp/pcrec-pcrec/scratch/loopwhy';T=D+'/fresh3/b0';sys.path.insert(0,D+'/tm')
for x in('tmp','b'):os.makedirs(T+'/'+x,exist_ok=True)
for a,b in((D+'/fresh3/o',T+'/o'),(D+'/fresh2/b0/t',T+'/t')):
    if not os.path.exists(b):os.symlink(a,b)
os.environ['TRACE']='/var/tmp/pcrec-pcrec/scratch/u2time/run-e280d2219/trace/pcrec';sys.argv=['x','x',T]
import u2time_bundle as B
k=B.made(dict(id='d4',args='--no-captures'),rb'\b(\d{4})\b',open(D+'/fresh3/o/d4.c').read())
open(D+'/fresh3_texts.tsv','w').write('d4\t'+' '.join(['t/'+x for x in('prose','log','source','records','short')]+k)+'\n');open(D+'/fresh3.tsv','w').write('d4\tnamed\t2\t\\\\b(\\\\d{4})\\\\b\n');print(k)

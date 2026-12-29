"""loopmend: the timed list. python3 -B select.py pop_all.tsv > sel.tsv    From the whole population: up to 30 patterns at each of
3, 4, 5, 6 and 7-or-more compares and 20 controls at 1 or 2, the lowest by sha256 of 'sel:'+flags+pattern, first up to 14 whose
match can fail after the stop byte is found (a width over 1, or a condition beside it), then the rest; no pattern findwhy timed."""
import hashlib,os,re,sys
E=os.path.dirname(os.path.abspath(__file__));h=lambda s:int(hashlib.sha256(s.encode()).hexdigest(),16)
norm=lambda s:s.encode().decode('unicode_escape')
used={norm(l.rstrip('\n').split('\t')[8]) for l in open(E+'/../findwhy_evidence/man.tsv') if l.split('\t')[1]=='walk'}
R=[l.rstrip('\n').split('\t') for l in open(sys.argv[1])][1:];R=[r for r in R if norm(r[7]) not in used];B={}
for r in R:n=int(r[3]);B.setdefault('ctl' if n<3 else str(min(n,7)),[]).append(r)
can=lambda r:not re.fullmatch(r'\[(\\.|\[:\^?\w+:\]|[^\]\\])+\]|\\[a-zA-Z]|\\[pP]\{[^}]*\}|.(\|.+)+',norm(r[7]),re.S)
print('id src flags cmps off setsize bucket half pattern'.replace(' ','\t'))
for b in('ctl','3','4','5','6','7'):
    y=sorted(B[b],key=lambda r:h('sel:'+r[2]+r[7]));t=20 if b=='ctl' else 30;x=[r for r in y if can(r)][:14];x+=[r for r in y if r not in x][:t-len(x)];print(b,'of',len(B[b]),'took',len(x),'can fail',sum(map(can,x)),'choosing half',sum(h(r[2]+r[7])%2==0 for r in x),file=sys.stderr)
    for r in sorted(x):print('\t'.join(r[:6]+[b,'choose' if h(r[2]+r[7])%2==0 else 'judge',r[7]]))

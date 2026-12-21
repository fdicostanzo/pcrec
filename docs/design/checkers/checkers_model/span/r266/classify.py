import json,re,sys
from collections import Counter
rows=json.load(open(sys.argv[1]))
def cls(r):
    L=r['lang']
    # mark label/array conditions as C, whole-match conditions ($0: ..) / (0: ..) as Z
    pats=[]
    s=L
    # operands following & (strip leading !)
    ops=[]
    for m in re.finditer(r'&\s*(!*)\s*([^&]*)',s):
        o=m.group(2).strip()
        if re.match(r'\(\s*\$?0\s*\??:',o) : ops.append('Z')
        elif re.match(r'\(\(?\s*[@\w.$\[\], ]+\)?\s*(\??:)',o) or re.match(r'(some|every|exactly|count|capture)\(',o) or m.group(1) or re.match(r'\(\s*(some|every|exactly|count|math|capture)',o): ops.append('C')
        else: ops.append('P:'+o[:30])
    return ops
for r in rows: r['ops']=cls(r)
c=Counter()
for r in rows:
    P=any(o.startswith('P') for o in r['ops']); Z='Z' in r['ops']; C='C' in r['ops']
    tag=('P' if P else '')+('Z' if Z else '')+('C' if C else '') or 'tilde-only'
    r['tag']=tag; c[r['file'],r['kind'],tag]+=1
for k,v in sorted(c.items()): print(k,v)
json.dump(rows,open(sys.argv[1].replace('rows','rows2'),'w'),indent=0)
for r in rows:
    if r['tag']!='C' or '--all' in sys.argv: print(r['file'],r['line'],r['kind'],r['tag'],r['sec'],'|',r['prog'],'|',' ;; '.join('%s := %s'%tuple(d) for d in r['defs']))

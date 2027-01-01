import random,json
g=random.Random(77); out={}
A=['a','b','\\n','[ab]','.','\\w','\\W','(?s:.)','[^a]','','']
Z=['(?m:^)','(?m:$)','$','\\b','\\B','^','(?<=a)','(?<!\\n)','(?=\\n)','(?!a)','\\Z','\\z','(?<=\\n)']
def r(d):
    k=g.random()
    if d<=0 or k<.25: return g.choice(A)
    if k<.55: return '('+r(d-1)+')'+g.choice(['','','*','?','+','*?','??','{0,2}'])
    if k<.72: return '(?:'+'|'.join(r(d-1) for _ in range(g.randint(2,3)))+')'+g.choice(['','*','?','*?','+?'])
    if k<.80: return '(?|('+r(d-1)+')|('+r(d-1)+'))'
    if k<.92: return g.choice(Z)+r(d-1)
    return r(d-1)+r(d-1)
while len(out)<12000:
    p=g.choice(['','','(?m)','(?s)','(?:^|,)','(?:\\b|\\n)','(|a)'])+''.join(r(3) for _ in range(g.randint(1,3)))+g.choice(['','$','(b*)$','(?m:$)'])
    if '(' in p and len(p)<110: out[p]=1
open('/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/ident/tgen.jsonl','w').write(''.join(json.dumps(p)+'\n' for p in out))

import re,sys
for f in sys.argv[1:]:
    for ln in open(f):
        p=ln.rstrip('\n').split('\t')
        if len(p)<3: continue
        m=re.search(r'K=(\S+).*fact=(\S+)',p[2])
        legs=re.findall(r'shape=(\S+) (pin|pinb)@(-?\d+) F\[matched (\d+) wrong (\d+) \| moves (\d+) retest (\d+) fallback (\d+)[^\]]*\] A\[matched (\d+) wrong (\d+)[^\]]*\](?: \{ctl (\w+): (IDENTICAL|wrong \d+)\})?',p[2])
        if not legs: continue
        print(f.split('/')[-1][:2],p[0],'K='+m.group(1),m.group(2),' '.join('%s/%s:F%s/%s,A%s/%s,mv%s,rt%s,fb%s,ctl %s=%s'%(l[1],l[0],l[4],l[3],l[9],l[8],l[5],l[6],l[7],l[10],l[11]) for l in legs))

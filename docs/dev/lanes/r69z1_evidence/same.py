import os, re, sys
ABI = re.compile(r'(abi |\.abi = |ABI_H \+ 0\) != |ABI_H )12[46]\b')
a, b = sys.argv[1:3]; n = bad = 0
for f in sorted(os.listdir(a)):
    n += 1
    x, y = (ABI.sub(r'\1N', open(os.path.join(d, f), encoding='latin-1').read()) for d in (a, b))
    if x != y: bad += 1; print('DIFF', f)
print(a, 'vs', b, ':', n, 'artifacts,', bad, 'differ (abi masked)')

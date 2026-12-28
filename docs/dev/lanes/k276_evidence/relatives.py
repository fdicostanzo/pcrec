import sys, random, re
N = int(sys.argv[1]); want = set(open(sys.argv[2]).read().split('\n')) if len(sys.argv) > 2 else None
sys.argv = ['x', 'a', 'b', 'c']
src = open('/home/pcrec/projects/pcrec/worktrees/k276/tests/vm/need_check.py').read().split("if __name__")[0]
exec(src.replace('range(60)', 'range(%d)' % N))
r = random.Random(78); seen = set()
while len(seen) < 5000:
    g = Gen(r); b = g.split(1, 'abcx'); m = r.choice([0,1,1,2,3]); n = m + r.choice([1,2,3,4,6]); tail = r.choice(['c','d','[a-c]d','a','(?:b|c)d'])
    t = '(?:%s){%d,%d}?%s' % (b.t, m, n, tail)
    if t in seen or not re.search(r'\{[123]\}', b.t): continue
    seen.add(t)
    if want is not None and t not in want: continue
    st = r.getstate()
    nd = Node(t, lambda: ''.join(b.f() for _ in range(r.randint(m, n))) + r.choice(['c','d','ad','cd','bd','a']))
    print(t, '', *texts(r, nd), sep='\t'); r.setstate(st)

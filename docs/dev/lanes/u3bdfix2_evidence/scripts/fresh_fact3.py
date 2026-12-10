"""fresh_fact2.py (u3bdplan: u3fixd3's fresh_fact.py, reading the pre-multiplied step the tree emits since; one line changed)
fresh_fact.py ART.c : the S0-IS-FRESH fact of an emitted primed forward machine, computed
from the artifact's own tables (EXPERIMENT ONLY; the build computes it in src/ir/dfa.c).

FACT: at every configuration the forward scan can reach in which its state is the start
state s0 (cell 0), the fresh primed start at that position -- the start-index column read at
(the priming row the bytes so far give, the class of the byte before) -- is also s0.
Configurations = (forward state, priming row, class of the last byte), explored from every
start the entry can take (row 0 at position 0; every reachable priming row with every class
after it, an over-approximation), stepped by every byte. Prints HOLDS or FAILS with the first
counter-configuration and a byte path reaching it."""
import re, sys
from collections import deque
t = open(sys.argv[1]).read()
def arr(name):
    m = re.search(r"static const (?:unsigned )?(?:char|short|int) %s\[(\d+)\] = \{(.*?)\};" % name, t, re.S)
    if not m: return None
    return [int(x) for x in re.findall(r"-?\d+", m.group(2))]
fcls = arr("rx_forward_byte_class"); fnext = arr("rx_forward_next_state")
pcls = arr("rx_prime_fwd_class"); pnext = arr("rx_prime_fwd_next")
seed = arr("rx_forward_primed_seed_state")
if pcls is None and seed is not None:
    mf = re.search(r"return at > (\d+) \? \1 : \(unsigned\)\(at\);", t)
    if mf:   # LENGTH-FOLD priming (no class table): row = min(at, W)
        W = int(mf.group(1)); pcls = [0]*256; pnext = [min(r+1, W) for r in range(W+1)]
        print("LENGTHFOLD W=%d" % W, file=sys.stderr)
if fnext is None or seed is None or pcls is None:
    print("NOT-PRIMED-OR-UNREAD (forward_next_state=%s primed_seed=%s prime_class=%s)" % (fnext is not None, seed is not None, pcls is not None)); sys.exit(0)
NF = max(fcls) + 1; NP = max(pcls) + 1; NR = len(pnext) // NP
DEAD = 65535 if max(fnext) == 65535 else -1
prem = ("PRE-MULTIPLIED" in t) or bool(re.search(r"rx_forward_step\(const[^)]*\)\s*\{ return transitions\[s \+ cl\]", t))
def step(s, b):
    c = fcls[b]
    return fnext[s + c] if prem else fnext[s * NF + c]
def seedat(r, c): return seed[r * NF + c]
# reachable priming rows
rows = {0}; dq = deque([0])
while dq:
    r = dq.popleft()
    for p in range(NP):
        r2 = pnext[r * NP + p]
        if r2 not in rows: rows.add(r2); dq.append(r2)
start = [((0, 0, -1), "")]
for r0 in rows:
    for b in range(256):
        # a past ending in byte b from priming row r0: the entry's primed start there
        r = pnext[r0 * NP + pcls[b]]
        start.append(((seedat(r, fcls[b]), r, fcls[b]), "<past at row %d, then byte 0x%02x>" % (r0, b)))
seen = {}; dq = deque()
for cfg, path in start:
    if cfg[0] == DEAD or cfg in seen: continue
    seen[cfg] = path; dq.append(cfg)
reps = {}
for b in range(256): reps.setdefault((fcls[b], pcls[b]), b)
while dq:
    s, r, last = dq.popleft()
    if s == 0 and last >= 0 and seedat(r, last) != 0:
        print("FAILS: s0 reached at priming row %d after a byte of class %d, where the fresh start is cell %d; path %s"
              % (r, last, seedat(r, last), seen[(s, r, last)])); sys.exit(0)
    for (fc, pc), b in reps.items():
        s2 = step(s, b)
        if s2 == DEAD: continue
        cfg = (s2, pnext[r * NP + pc], fc)
        if cfg not in seen:
            seen[cfg] = seen[(s, r, last)] + ("%c" % b if 32 < b < 127 else "\\x%02x" % b)
            dq.append(cfg)
print("HOLDS: %d configurations, %d priming rows, %d forward classes" % (len(seen), len(rows), NF))

"""hits.py -- what the first search meets, per cell: hits, refusals of the first test, how predictable, gaps between hits."""
import re, sys, collections, statistics
import common as c
def ent(bits, k=8):
    """mispredictions a k-bit local-history majority predictor makes over the outcome string (trained online)"""
    t = collections.defaultdict(int); h = 0; miss = 0
    for b in bits:
        miss += (t[h] > 0) != b; t[h] = max(-2, min(1, t[h] + (1 if b else -1))); h = (h << 1 | b) & ((1 << k) - 1)
    return miss
def gaps(d, s):
    p = [i for i, b in enumerate(d) if b in s]; g = [b - a for a, b in zip(p, p[1:])]
    return p, g
if __name__ == "__main__":
    x, f = c.cell(*c.B); d = open(f, "rb").read()
    p, g = gaps(d, b"c"); n = len(p)
    prev = [d[i-1] in b"bx" for i in p]; nxt = [d[i+1:i+2] == b"d" for i in p]
    print("B: file %d bytes, hits on 'c' %d" % (len(d), n))
    print("  before tests next=='d' first: true %d (%.2f%%), simple predictor misses %d" % (sum(nxt), 100*sum(nxt)/n, ent(nxt)))
    print("  after tests prev in {b,x} first: true %d (%.2f%%), simple predictor misses %d" % (sum(prev), 100*sum(prev)/n, ent(prev)))
    print("  both", sum(a and b for a, b in zip(prev, nxt)))

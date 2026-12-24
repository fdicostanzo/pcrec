"""common.py -- the timed cells, rebuilt from the timing run's own compiler and script; writes only under the scratch."""
import os, pickle, sys
S = "/var/tmp/pcrec-pcrec/scratch/pairwhy/"; HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
os.makedirs(S + "sl", exist_ok=True)
sys.path.insert(0, HERE + "/../pairprice_evidence")
import pair_timing as P
K = P.K
def cells():
    """[(kind, name, file, (exe before, exe after), (O, N, mO, mN, same), hashes)], files"""
    c = S + "cells.pickle"
    if not os.path.exists(c): C, _, F = P.cells(S + "pcrec", S + "work"); pickle.dump((C, F), open(c, "wb"))
    return pickle.load(open(c, "rb"))
def cell(name, file): C, F = cells(); return next((c, F[c[2]]) for c in C if (c[1], c[2]) == (name, file))
A = ("tr-phrase-4", "tr"); B = (r"(?:(?<=b)|(?<=x))cd", "csource"); D = (r"(?i)ab(?-i:c)", "csource")

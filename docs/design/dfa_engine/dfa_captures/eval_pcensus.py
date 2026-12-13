#!/usr/bin/env python3
"""Parallel driver over docs/design/dfa_engine/dfa_captures/census.py (same population,
same two compiles, same columns), J worker processes; lane tdfadesign, tdfa_design.md section 9."""
import os, sys
from multiprocessing import Pool
sys.path.insert(0, os.environ["CENSUS_DIR"])
import census as C

def one(item):
    (pat, fl, enc), (src, name) = item
    s = C.compile_facts(pat, fl, enc, False); n = 1
    eng, why = s.get("RX_ENGINE", ""), s.get("RX_ENGINE_WHY", "")
    e2 = w2 = ""
    if eng == "vm" and why.startswith("capture group"):
        s2 = C.compile_facts(pat, fl, enc, True); n += 1
        e2, w2 = s2.get("RX_ENGINE", ""), s2.get("RX_ENGINE_WHY", "")
    esc = pat.decode("latin-1").encode("unicode_escape").decode()
    return n, "\t".join([src, name, enc, fl, s.get("RX_NCAPS", ""), eng, why.replace("\t", " "),
                         s.get("RX_VM_PREFILTER", ""), e2, w2.replace("\t", " "), C.textscan(pat), esc])

if __name__ == "__main__":
    pop = C.population()
    print("\t".join("src name enc flags ncaps engine why prefilter engine_nc why_nc textscan pattern_esc".split()))
    n = 0
    with Pool(int(os.environ.get("J", "12"))) as p:
        for k, line in p.imap(one, list(pop.items()), chunksize=8):
            n += k; print(line)
    print("# compiles: %d, population: %d" % (n, len(pop)), file=sys.stderr)

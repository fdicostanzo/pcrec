"""interior_patch.py TREE -- on top of row_patch.py, scratch copy only: atom 0 now means "no character on the left", so it is not an
interior position. `pcrec_dfa_interior_dead` asks only the atoms a byte can produce."""
import sys
p=sys.argv[1]+"/src/ir/dfa.c"; s=open(p).read()
a="        for (int u = 0; u < d->natoms; u++)\n            if (seed_cell(d, row, u) >= 0) return false;\n    return true;"
assert s.count(a)==1
s=s.replace(a,"        for (int c = 0; c < d->ncls; c++)\n            if (seed_cell(d, row, upc_of_class(d, c)) >= 0) return false;\n    return true;")
i=s.index("bool pcrec_dfa_interior_dead(const Dfa *d)")
if "static int upc_of_class" in s and s.index("static int upc_of_class")>i: s=s[:i]+"static int upc_of_class(const Dfa *d, int cls);\n"+s[i:]
open(p,"w").write(s)
p=sys.argv[1]+"/src/gen/emit_dfa.c"; s=open(p).read()
i=s.index("bool dfa_gstart_dead(const Dfa *d)\n{"); j=s.index("\n}",i); b=s[i:j]
a="for (int u = 0; u < d->natoms; u++)"
assert b.count(a)==1,b
s=s[:i]+b.replace(a,"for (int c = 0, u; c < d->ncls && (u = d->catom[c], 1); c++)")+s[j:]   # the atoms a byte class maps to (NOT "skip atom 0": with no `present` row atom 0 is a byte's)
open(p,"w").write(s)

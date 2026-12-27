# usage: python3 -I rowcompile.py TREE ID [ID..] -- compile pass over named rows only
import os, sys, tempfile
tree = os.path.abspath(sys.argv[1]); ids = sys.argv[2:]
sys.path.insert(0, os.path.join(tree, "scripts"))
os.chdir(tree)
import m6read_check_sab_anchors as M
sab = os.path.join(tree, "tests/mech/sabotages")
rows = [os.path.join(sab, f) for f in sorted(os.listdir(sab)) if f.endswith(".sh") and f.split("_")[0] in ids]
files = [f for f in M.tree_files() if f.endswith(M.C_EXT) and os.path.isfile(os.path.join(tree, f))]
with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as top:
    v = M.compile_rows(tree, rows, files, 4, top)
for k in sorted(v): print(k, *v[k])
print("rows", len(rows), "red", sum(x[0] == "RED" for x in v.values()))

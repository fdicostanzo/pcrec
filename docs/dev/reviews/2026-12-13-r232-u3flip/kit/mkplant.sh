#!/bin/bash
# kit/mkplant.sh ROW_FILE_BASENAME  (e.g. S3898_product_lever_ungated.sh)
# Builds plants/<SID>/tree from the SUBJECT archive + the review tree's build/,
# applying EVERY SAB_FILE/SAB_BEFORE/SAB_AFTER (and numbered) pair with an
# EXACT SAB_COUNT match; deletes build/pcrec{,-harness} before make.
set -e
R=/var/tmp/pcrec-pcrec/scratch/crit-u3flip
REPO=/home/pcrec/projects/pcrec
SUBJ=e4117230db31a070eca6ac55290e716caa37b46c
row=$1
sid=${row%%_*}
P=$R/plants/$sid
rm -rf "$P"; mkdir -p "$P/tree"
git -C $REPO archive $SUBJ | tar -x -C "$P/tree"
find "$P/tree/docs/dev/lanes" -maxdepth 1 \( -name 'u3flip*' -o -name 'u3ctxtri*' -o -name 'u3cmp*' -o -name 'u3s0a*' \) -exec rm -rf {} +
cp -a $REPO/worktrees/crit-u3flip/build "$P/tree/build"
rm -f "$P/tree/build/pcrec" "$P/tree/build/pcrec-harness"
python3 -I - "$P/tree" "$P/tree/tests/mech/sabotages/$row" <<'EOF'
import sys, subprocess, os
tree, rowf = sys.argv[1], sys.argv[2]
# source the row in bash and dump the variables
out = subprocess.run(["bash", "-c", 'source "$1"; for v in SAB_FILE SAB_BEFORE SAB_AFTER SAB_COUNT; do printf "%s\\0%s\\0" "$v" "${!v}"; done; for n in 2 3 4 5 6; do for v in SAB_FILE SAB_BEFORE SAB_AFTER SAB_COUNT; do eval "x=\\${$v$n-__UNSET__}"; printf "%s\\0%s\\0" "$v$n" "$x"; done; done', "_", rowf], capture_output=True, check=True).stdout.decode("utf-8", "surrogateescape").split("\0")
d = dict(zip(out[0::2], out[1::2]))
pairs = [("", d)]
for n in "23456":
    if d.get("SAB_BEFORE" + n, "__UNSET__") != "__UNSET__":
        pairs.append((n, d))
for n, _ in pairs:
    f = d.get("SAB_FILE" + n) if d.get("SAB_FILE" + n, "__UNSET__") not in ("__UNSET__", "") else d["SAB_FILE"]
    b, a_ = d["SAB_BEFORE" + n], d["SAB_AFTER" + n]
    c = d.get("SAB_COUNT" + n, "__UNSET__")
    c = int(c) if c not in ("__UNSET__", "") else int(d.get("SAB_COUNT") or 1)
    p = os.path.join(tree, f); t = open(p, encoding="utf-8", errors="surrogateescape").read()
    k = t.count(b)
    if k != c:
        sys.exit("PLANT-FAIL %s pair%s: SAB_BEFORE occurs %d times, SAB_COUNT %d" % (f, n, k, c))
    open(p, "w", encoding="utf-8", errors="surrogateescape").write(t.replace(b, a_))
    print("planted pair%s in %s (%d)" % (n or "1", f, k))
EOF
( cd "$P/tree" && nice make -j2 build/pcrec build/pcrec-harness > "$P/build.log" 2>&1; echo "make rc=$?" >> "$P/build.log" )
tail -n 1 "$P/build.log"

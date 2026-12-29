#!/bin/bash
# plant.sh ROWFILE : apply the row to a borrowed tree, build, run the finish arm's populations
W=/home/pcrec/projects/pcrec/worktrees/tagt1fix; S=/var/tmp/pcrec-pcrec/scratch/tagt1fix
. "$1"; n=${SAB_ID%%-*}
python3 - "$W/$SAB_FILE" "$SAB_FILE" "$S/pl.$n.diff" "$SAB_BEFORE" "$SAB_AFTER" "$SAB_COUNT" <<'P'
import sys,difflib
p,rel,out,b,a,c=sys.argv[1:]
t=open(p).read(); assert t.count(b)==int(c),t.count(b)
u=t.replace(b,a)
open(out,'w').write(''.join(difflib.unified_diff(t.splitlines(1),u.splitlines(1),'a/'+rel,'b/'+rel)))
P
o=$("$W/scripts/borrowtree" --lane tagt1fix --patch $S/pl.$n.diff --paths ':!docs/dev' --paths ':!studies' --build --jobs 4 -- bash -c 'cp build/pcrec-harness build/pcrec "$BORROW_OUT/"' 2>&1)
d=$(echo "$o" | sed -n 's/^borrowtree: results: //p')
[ -n "$d" ] && [ -x "$d/pcrec-harness" ] || { echo "$n BUILD FAILED: $(echo "$o" | grep -m2 -i error)"; exit; }
J=4 $S/chk.sh $d named declined fields > $S/log/pl.$n 2>&1
echo "$n $(grep 'checks failed' $S/log/pl.$n) | $(grep -a '^WRONG' $S/log/pl.$n | cut -f2,5 | cut -c1-110 | head -3 | tr '\n' ';')"

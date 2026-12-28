# run inside a borrowed copy: each S582x plant, applied, built, tested, undone
set -u
for f in tests/mech/sabotages/S582[0-7]*.sh; do
  ( . "$f"; python3 - "$SAB_FILE" "$SAB_BEFORE" "$SAB_AFTER" <<'P'
import sys
f,b,a=sys.argv[1:]; s=open(f).read(); assert s.count(b)==1; open(f+'.orig','w').write(s); open(f,'w').write(s.replace(b,a))
P
    make -j4 build/pcrec build/pcrec-harness >/dev/null 2>&1 || echo "NO BUILD"
    r=$(PROCS=4 bash tests/harness/run.sh tests/possessify/twoways.rxt tests/callouts/shapes.rxt 2>&1 | grep '^cases failed')
    e=$(PROCS=4 bash tests/possessify/run_refempty.sh 2>&1 | grep -E '^checks failed|WRONG$|possessive$' | tr '\n' ';')
    echo "$SAB_ID | $r | $e"
    cat "$SAB_FILE.orig" > "$SAB_FILE" )
done

#!/bin/bash
# groups.sh SCRATCH FORM.. -- every group of an artifact whose walk is cut (cuts.py) against libpcre2's, by tests/captures/moving_check.py. FAIL lines about the walk's TEXT
# (`no artifact has:`, `the emitted walk of`) say only that another form has other text; any other FAIL is a wrong answer.
H=$(cd "$(dirname "$0")" && pwd); W=$(cd "$H/../../../.." && pwd); S=$1; shift
. "$W/tests/lib/resolve_pcre2.sh"; export PCRE2_CFLAGS PCRE2_LIBS GENCFLAGS='-O2 -std=gnu11 -w'
for f; do
    d=$(mktemp -d -p "$S"); printf '#!/bin/sh\nCUT=%s PCREC_REAL=%s/build/pcrec exec python3 -I %s/cutpcrec.py "$@"\n' "$f" "$W" "$H" > "$d/pcrec"; chmod +x "$d/pcrec"
    echo "== $f"; nice timeout 1200 python3 "$W/tests/captures/moving_check.py" "$d/pcrec" "$d" -j 4 ${POPS:-named big family corpus:1:4} 2>&1 | grep -E '^(PASS|FAIL|checks)|rror' | cut -c1-330
done

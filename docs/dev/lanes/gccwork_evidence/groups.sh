#!/bin/bash
# groups.sh SCRATCH FORM.. -- every group of an artifact whose walk is written in FORM (variant.py) against libpcre2's, by tests/captures/moving_check.py
# (named, big, family, and every 4th corpus pattern, or POPS; five ways of asking). Its FAIL lines about the walk's TEXT (`no artifact has:`, `the emitted walk of`)
# say only that another form has other text.
H=$(cd "$(dirname "$0")" && pwd); W=$(cd "$H/../../../.." && pwd); S=$1; shift
. "$W/tests/lib/resolve_pcre2.sh"; export PCRE2_CFLAGS PCRE2_LIBS GENCFLAGS='-O2 -std=gnu11 -w'
for f; do
    d=$(mktemp -d -p "$S"); printf '#!/bin/sh\nVARIANT=%s PCREC_REAL=%s/build/pcrec VARIANT_TMP=%s exec python3 %s/variant.py "$@"\n' "$f" "$W" "$d" "$H" > "$d/pcrec"; chmod +x "$d/pcrec"
    echo "== $f"; nice timeout 900 python3 "$W/tests/captures/moving_check.py" "$d/pcrec" "$d" -j 3 ${POPS:-named big family corpus:1:4} 2>&1 | grep -E '^(PASS|FAIL|checks)|rror' | cut -c1-330
done

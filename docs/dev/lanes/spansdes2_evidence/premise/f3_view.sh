#!/bin/sh
# PREMISE TEST F3 (r259 FORMS-1): a forward VIEW stay site is entered with c = n = end + 1.
# usage: f3_view.sh PCREC SCRATCHDIR
set -e
P=$1; D=$2; mkdir -p "$D"
"$P" -p rx --features all --emit-main -o "$D/v3m.c" --pattern 'a.*b\b'
head -1 "$D/v3m.c"
# probe: before the stay1 loop print the cursor, the subject length, rev 0's `end` (the view's n - 1)
# and the length rev 0's text-literal `memchr(s + c, e, end - c)` would be handed.
python3 -I - "$D/v3m.c" "$D/v3p.c" <<'PY'
import sys
t = open(sys.argv[1]).read()
k = "            while ((scan_position + 1 < subject_length) && (rx_forward_stay1[subject[scan_position]])) {"
assert t.count(k) == 1, "stay1 loop not found once"
probe = ('            { size_t end_ = subject_length - 1; fprintf(stderr, "ENTRY1 c=%zu n=%zu end=%zu '
         'rev0_memchr_len=%zu\\n", scan_position, subject_length, end_, end_ - scan_position); }\n')
open(sys.argv[2], "w").write(t.replace(k, probe + k))
PY
gcc-16 -O2 -w -o "$D/v3p" "$D/v3p.c"
for subj in abc ab abbbbbbbbbbbbbbbbbbbbc; do printf '%s: ' "$subj"; "$D/v3p" "$subj" 2>&1 | tr '\n' ' '; echo; done

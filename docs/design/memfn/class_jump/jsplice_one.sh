#!/bin/bash
# jsplice_one.sh DOC PATTERN ROW ALPHA TRIALS MAXN [jsplice options...] -- render, splice, build, run one case.
# Env: WIDTH (window search width), WD (work dir). Prints `<pattern> <row> <opts>: <admit/decline> | runs R mismatches M`.
H=$(cd "$(dirname "$0")" && pwd); P=${CJ_PCREC:-$H/../../../../build/pcrec}   # W's build/pcrec (the tree this file is in)

doc=$1 pat=$2 row=$3 alpha=$4 trials=$5 maxn=$6; shift 6
WD=${WD:?WD (a scratch work dir under $PCREC_TMPDIR) is required}; mkdir -p "$WD"
tag=$(printf '%s|%s|%s|%s' "$pat" "$row" "$*" "${WIDTH:-32}" | shasum | cut -c1-12)
wf=(); [ -n "$WIDTH" ] && wf=(--window-search-width="$WIDTH")
"$P" -p ro "${wf[@]}" -o "$WD/$tag.ro.c" --pattern "$pat" 2>"$WD/$tag.err" || { echo "$pat $row $*: ERR $(head -c 100 "$WD/$tag.err")"; exit 0; }
"$P" -p rj "${wf[@]}" -o "$WD/$tag.rj.c" --pattern "$pat" 2>>"$WD/$tag.err"
if ! grep -q 'ro_mf1_sh\[256\]' "$WD/$tag.ro.c"; then echo "$pat $row $*: not-D-hors | -"; exit 0; fi
v=$(python3 -I "$H/jsplice.py" "$doc" "$WD/$tag.rj.c" "$WD/$tag.sp.c" rj "$row" "$@" 2>"$WD/$tag.perr") || { echo "$pat $row $*: SPLICE-FAIL $(tail -1 "$WD/$tag.perr")"; exit 1; }
case "$v" in decline*) cp "$WD/$tag.rj.c" "$WD/$tag.sp.c";; esac
${CJ_CC:-gcc-16} -O1 -w -I"$WD" -o "$WD/$tag.t" "$H/jdrv.c" "$WD/$tag.ro.c" "$WD/$tag.sp.c" || { echo "$pat $row $*: $v | BUILD-FAIL"; exit 1; }
r=$(timeout 300 "$WD/$tag.t" "$alpha" "$trials" "$maxn" 2>&1); rc=$?
r=$(printf '%s\n' "$r" | tail -3 | tr '\n' ' '); [ $rc -ne 0 ] && r="CRASH rc=$rc $r"
echo "$pat $row $*: $v | $r"

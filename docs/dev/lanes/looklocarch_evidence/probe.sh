#!/bin/bash
# probe.sh BIN ENC EXTRA PATTERN...
B=$1; E=$2; X=$3; shift 3
for p in "$@"; do f=$(mktemp ${PCREC_TMPDIR:-/var/tmp/pcrec-$USER}/scratch/looklocarch/pXXXX.c); MF=$(PCREC_MF_ROUTE_TRACE=1 $B --features all $X -e $E -p rx -o $f --pattern "$p" 2>&1 | grep -E 'MFPRES|refus|error|require' | cut -c1-120|tr '\t' ' ')
printf '%-24s %-4s %s | ' "$p" $E "$X"; for s in REQ_BYTE REQ_RUN REQ_WHY REQ_HANDOFF ENGINE DFA_PREFILTER DFA_PREFILTER_OFFSETS VM_START_SCAN; do printf '%s=%s ' $s "$(grep -m1 "define RX_$s " $f | sed 's/.*RX_[A-Z_]* //')"; done; echo -n ' memchr:'; grep -oE 'memchr\([^;]*' $f | grep -oE ', *[0-9]+, ' | tr -d '\n'; echo " || $MF"; rm -f $f ${f%.c}.h; done

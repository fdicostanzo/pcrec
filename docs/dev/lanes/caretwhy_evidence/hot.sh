#!/bin/bash
# hot.sh PROGRAM CALL TEXT [N]: where the cycles go, by function and offset (all three arms run; the changed one is tb_, the new one zw_)
P=$(mktemp -p /var/tmp/pcrec-pcrec/scratch/caretwhy)
perf record -q -e cycles:u -c 20011 -o "$P" taskset -c 6 "$1" time 0 15 6000000 >/dev/null 2>&1 <<< "$2 $3"
perf script -i "$P" -F ip,sym,symoff 2>/dev/null | awk '{print $2}' | sort | uniq -c | sort -rn | head -"${4:-30}"

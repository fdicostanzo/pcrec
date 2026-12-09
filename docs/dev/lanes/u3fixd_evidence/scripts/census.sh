#!/bin/bash
# census.sh BIN OUTDIR LISTFILE [extra flags...]: compile each pattern (one per line,
# "label<TAB>flags<TAB>pattern"), build -O2 -fPIC -shared, list every call through the
# PLT to a symbol the same object DEFINES (an intra-artifact interposable call).
set -u
BIN=$1; OUT=$2; LIST=$3; shift 3
mkdir -p $OUT
while IFS=$'\t' read -r label flags pat; do
  [ -z "$label" ] && continue
  c=$OUT/$label.c; so=$OUT/$label.so
  if ! timeout 60 $BIN -p rx $flags "$@" -o $c --pattern "$pat" 2>$OUT/$label.err; then
    printf '%s\tCOMPILE-REFUSED\t%s\n' "$label" "$(head -c 120 $OUT/$label.err)"; continue; fi
  gcc -O2 -std=gnu11 -fPIC -shared -w -o $so $c || { printf '%s\tGCC-FAIL\n' $label; continue; }
  eng=$(grep -o 'RX_ENGINE "[a-z]*"' $c | head -1 | cut -d'"' -f2)
  defs=$(nm --defined-only -g $so | awk '{print $3}' | sort -u)
  calls=$(objdump -d --no-show-raw-insn $so | awk '/^[0-9a-f]+ <[^>]*>:$/{fn=$2} /call|jmp/ && /@plt>/{match($0,/<[^>]*@plt>/); t=substr($0,RSTART+1,RLENGTH-6); print fn" -> "t}' | sort | uniq -c)
  self=$(echo "$calls" | while read n f a t; do [ -z "$t" ] && continue; echo "$defs" | grep -qx "$t" && echo "$f$a$t(x$n)"; done | tr '\n' ' ')
  printf '%s\t%s\t%s\n' "$label" "$eng" "${self:-none}"
done < $LIST

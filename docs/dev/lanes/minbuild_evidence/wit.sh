#!/usr/bin/env bash
S=/var/tmp/pcrec-pcrec/scratch/minbuild
echo "# witness CPU (lane minbuild, 2026-12-01): /usr/bin/time -f '%U %S %x' BIN -p rx --engine=dfa -o wit.c --pattern P, 3 runs each; reach = the artifact's RX_ENGINE_SEL line. pcrec_base = build of main 5c9038e9e (Moore); pcrec_new = lane/minbuild B2 build; pcrec_sb = pcrec_new with src/ir/partition.c's split size test replaced by if (1) (sabotage S3664's plant). Load at start: $(cut -d' ' -f1-3 /proc/loadavg)"
printf 'pattern\tbinary\trun\tuser sys exit\treach\n'
for p in '[a-z]{0,30000}' '(?:a|b){1,30000}' '(?:a|b){1,31000}'; do
  for b in pcrec_base pcrec_new pcrec_sb; do
    bin=$S/$b; [ $b = pcrec_sb ] && bin=$S/sb/pcrec_sb
    for r in 1 2 3; do
      /usr/bin/time -o $S/t.out -f '%U %S %x' $bin -p rx --engine=dfa -o $S/wit.c --pattern "$p" >/dev/null 2>&1; t=$(tail -1 $S/t.out)
      printf '%s\t%s\t%s\t%s\t%s\n' "$p" "$b" $r "$t" "$(grep '_ENGINE_SEL' $S/wit.c)"
    done
  done
done
echo "# load at end: $(cut -d' ' -f1-3 /proc/loadavg)"

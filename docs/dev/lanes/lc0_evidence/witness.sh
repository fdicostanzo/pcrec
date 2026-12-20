#!/bin/bash
# LC-0 witness identity: T vs the branch, plain and -fcomments artifacts (.c + .h),
# and the MFTRACE stream (PCREC_MF_ROUTE_TRACE=1, trace build), per witness.
# usage: witness.sh TBIN TTRB NBIN NTRB OUTDIR
TB=$1; TT=$2; NB=$3; NT=$4; O=$5; mkdir -p $O/T $O/N
pats=('a.*z' '[a-c]z.{0,3}done' 'z\w*done' '(?<=item )done' '(?<=abc)z')
fail=0; i=0
for P in "${pats[@]}"; do
  i=$((i+1))
  for side in T N; do
    if [ $side = T ]; then B=$TB; R=$TT; else B=$NB; R=$NT; fi
    $B --features all -p rx -o $O/$side/$i.c --pattern "$P" 2>$O/$side/$i.err; echo "rc=$?" >> $O/$side/$i.err
    $B --features all -fcomments -p rx -o $O/$side/$i.cm.c --pattern "$P" 2>>$O/$side/$i.err; echo "rc=$?" >> $O/$side/$i.err
    PCREC_MF_ROUTE_TRACE=1 $R --features all -p rx -o $O/$side/$i.tr.c --pattern "$P" 2>&1 >/dev/null | grep '^MFTRACE' > $O/$side/$i.trace
  done
  for f in $i.c $i.h $i.cm.c $i.cm.h $i.err $i.trace; do
    if ! cmp -s $O/T/$f $O/N/$f; then echo "DIFF witness $i ($P): $f"; fail=1; fi
  done
  echo "witness $i '$P': rc $(tail -1 $O/N/$i.err) trace_records=$(wc -l < $O/N/$i.trace | tr -d ' ') bytes_c=$(wc -c < $O/N/$i.cm.c | tr -d ' ')"
done
echo "witness verdict: $([ $fail = 0 ] && echo IDENTICAL || echo MOVED)"
exit $fail

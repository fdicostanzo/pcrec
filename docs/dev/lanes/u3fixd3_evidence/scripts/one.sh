#!/bin/bash
# one.sh ART.c [first|all] SUBJECT... : build ART.c with drvM.c and print each subject's answer
S=/var/tmp/pcrec-pcrec/scratch/u3fixd3; art=$1; md=$2; shift 2
b=${art%.c}.$md; gcc -O1 -w -DART="\"$art\"" $([ $md = all ] && echo -DALL) -o $b $S/drvM.c || exit 1
printf '%s\n' "$@" | $b

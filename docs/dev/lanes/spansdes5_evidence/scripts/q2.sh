#!/bin/bash
S=/var/tmp/pcrec-claude/scratch/spansdes5; V=/var/tmp/pcrec-claude/scratch/spansdes5/var; B=/var/tmp/pcrec-claude/scratch/spansdes5/base/build/pcrec
$S/sweep.sh s3_u3_default $B $V/u3s3/pcrec byte c-default,c-vm
$S/sweep.sh s3_u1plant_body $B $V/u1r4_body/pcrec byte c-default,c-vm
$S/sweep.sh s3_u4_pairnever $V/u4s3/pcrec $V/u4s3_pairnever/pcrec byte c-default,c-vm,facts
$S/sweep.sh s3_u4_hazard $V/u4s3/pcrec $V/u4s3_hazard/pcrec byte c-default,c-vm,facts
$S/sweep.sh s3_u4_narrow $V/u3s3/pcrec $V/u4s3/pcrec byte ""
$S/sweep.sh s3_u3deny_byte $B $V/u3s3/pcrec-deny byte ""
$S/sweep.sh s3_u3deny_utf8 $B $V/u3s3/pcrec-deny utf8 ""
$S/sweep.sh s3_u1_byte $B $V/u1r4/pcrec byte ""
$S/sweep.sh s3_u1_utf8 $B $V/u1r4/pcrec utf8 ""
echo "Q2 FINISHED" >> $S/sw/STATUS

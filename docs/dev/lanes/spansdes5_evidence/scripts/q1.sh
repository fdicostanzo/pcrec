#!/bin/bash
S=/var/tmp/pcrec-claude/scratch/spansdes5
$S/sweep.sh p_u1lit $S/base/build/pcrec $S/var/u1lit/pcrec byte c-default,c-vm
$S/sweep.sh p_u3lit $S/base/build/pcrec $S/var/u3lit/pcrec byte c-default,c-vm
echo "Q1 FINISHED" >> $S/sw/STATUS

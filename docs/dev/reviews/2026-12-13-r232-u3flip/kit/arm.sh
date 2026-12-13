#!/bin/bash
# kit/arm.sh ARM -> prints the command prefix for ARM
R=/var/tmp/pcrec-pcrec/scratch/crit-u3flip
case "$1" in
  base) echo "$R/base/build/pcrec";;
  base-lever) echo "$R/base/build/pcrec-harness --harness=product";;
  base-harness) echo "$R/base/build/pcrec-harness";;
  subject) echo "/home/pcrec/projects/pcrec/worktrees/crit-u3flip/build/pcrec";;
  subject-harness) echo "/home/pcrec/projects/pcrec/worktrees/crit-u3flip/build/pcrec-harness";;
  plant:*) echo "$R/plants/${1#plant:}/tree/build/pcrec-harness";;
  *) echo "unknown arm $1" >&2; exit 2;;
esac

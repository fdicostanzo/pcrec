#!/bin/bash
# waitbox.sh [SECONDS] : returns 0 once no timing job runs or waits, 1 after SECONDS (580)
for ((i = 0; i < ${1:-580}; i += 5)); do compgen -G '/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*' >/dev/null || { sleep 2; compgen -G '/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*' >/dev/null || exit 0; }; sleep 5; done; echo "still a timing job"; exit 1

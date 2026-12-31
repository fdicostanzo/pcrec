#!/bin/bash
# cmp.sh SUITE -- FAIL lines only at the tip / only at BASE (paths normalized)
S=/var/tmp/pcrec-claude/scratch/r64u3rb2; t=$1
norm() { command grep -E 'FAIL|\*\*\* \[' "$1" | sed -e "s#/Users/claude/pcrec/worktrees/r64u3#ROOT#g" -e "s#$S/base#ROOT#g" -e 's/[0-9][0-9]*\.[0-9]*s//g' | sort -u; }
norm $S/suites/tip/$t.log > $S/cmp_tip_$t.txt; norm $S/suites/base/$t.log > $S/cmp_base_$t.txt
echo "== $t only-at-tip:"; comm -23 $S/cmp_tip_$t.txt $S/cmp_base_$t.txt | cut -c1-220
echo "== $t only-at-base:"; comm -13 $S/cmp_tip_$t.txt $S/cmp_base_$t.txt | cut -c1-220

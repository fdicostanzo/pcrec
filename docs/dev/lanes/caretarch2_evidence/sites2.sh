#!/bin/sh
# sites2.sh WORKTREE COMMIT -- the greps revision 2 adds to caretarch_evidence/sites.sh; run at T and at the merged tree, compared without line numbers.
W=$1; T=$2
g() { n=$1; shift; echo "## $n: git grep -nE $*"; git -C "$W" grep -nE "$1" "$T" -- $2 | sed "s/^$T://" | cut -c1-170; }
g D-1 'CTXROW_' src
g D-2 'left_abs|up_abs' src
g D-3 'UPC_PLAIN' src
g D-4 'fit_walk\(|fit_rungs\[' src
g D-5 'pcrec_scanedge_dfa\(|build_anchored_dfa\(|revend_choose_form\(|lmwalk_build\(' src
g D-6 'strcmp\([^;]*"all"' src
g D-7 'PCREC_ENG_(ATTEMPT|UNANCH)' src
g D-8 'pred-memchr|MLINE\b' 'src/gen/memfn_sites.def tests/memfn tests/codegen'
g D-9 '^SAB_ID=.*S(223|306|341|1157|1160|3032|3685|3794|3896|4006|4022|4193|4413|4530)\b|^[^#]*\bS(223|306|341|1157|1160|3032|3685|3794|3896|4006|4022|4193|4413|4530)[^0-9]' tests/mech
g D-10 'PCREC_XKEY\(VM_ANCHOR_BOUND\)' src
g D-11 'pcrec_start_anchor\(|pcrec_fact_start_anchor\(' src

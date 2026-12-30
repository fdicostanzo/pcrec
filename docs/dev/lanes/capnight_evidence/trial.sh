#!/bin/sh
# capnight: stands in for the design's trial binary, so that recount.py, classes.py, split3.py and timeset.py of the
# capdesign lanes run unchanged on today's tree (TREE=..). CAPMODE unset or `move`: today. `splitb`: the split, by the
# harness lever. `recount`: --emit-facts under the lever, RX_ENGINE reading "dfa" where the search is the DFA's
# (recount.py asks that column "does the trial move it").
B=${TREE:?}/build/pcrec-harness
case "${CAPMODE:-}" in
  splitb) exec "$B" --harness=vm-free-search "$@" ;;
  recount) o=$("$B" --harness=vm-free-search "$@") || exit $?
    case "$o" in *'	RX_VM_SEARCH	"dfa"'*) printf '%s\n' "$o" | sed 's/^\([^	]*	RX_ENGINE	\)"vm"/\1"dfa"/' ;; *) printf '%s\n' "$o" ;; esac ;;
  *) exec "$B" "$@" ;;
esac

#!/usr/bin/env bash
# sites.sh TREE -- the note's site-map commands: one line per command, `C-n  hits  where`. Hits are LINES (comments included).
t=$1; c() { local n=$1 p=$2; shift 2; local f=(); for x in "$@"; do f+=("$t/$x"); done
  printf '%-5s %4s  %-46s %s\n' "$n" "$(grep -rIhE -- "$p" "${f[@]}" | wc -l)" "$p" "$(grep -rIlE -- "$p" "${f[@]}" | sed "s#$t/##" | sort | tr '\n' ' ')"; }
c C-1  'pcrec_bot_node\(' src
c C-2  'pcrec_nfa_has_bot\(' src
c C-3  'pcrec_start_anchor_of\(' src
c C-4  'bot_outside_looks\(' src
c C-5  'ctx_rows\[' src
c C-6  'left_abs' src/ir/dfa.c
c C-7  'ctxfn_reads_absent_prev\(' src
c C-8  'pcrec_dfa_interior_dead\(' src
c C-9  'dfa_gstart_dead\(' src
c C-10 'CAND_ROUTE_ATTEMPT' src
c C-11 'emit_attempt\(' src
c C-12 'pred-memchr' src
c C-13 'mline_find_of' src
c C-14 'DELEG_SITE\(MLINE' src
c C-15 'cand_bound_bot_applies' src
c C-16 'unanch_start\(' src
c C-17 'dfa_s0_cell\(' src
c C-18 'dfa_s0_reentered\(' src
c C-19 'pick_skip_states\(' src
c C-20 'a1_attempt_all|"all"' src/core/compound.c
c C-21 'PCREC_PB_ONE_ATTEMPT' src
c C-22 'ix_start_anchor|attempt-look' src/opt/select_engine.c
c C-23 'start_pinned_assert_routing\(' src
c C-24 'cc_entry' src/gen/known.c
c C-25 'pcrec_fact_start_anchor\(' src
c C-26 'build_anchored_dfa\(' src
c C-27 'pcrec_emit_one_attempt\(' src
c C-28 'dir_rev_bound_accept\(' src
c C-29 'PCREC_MAX_CTX_(SETS|ATOMS)' src
c C-30 '"attempt"|attempt-start|search-filter' docs/spec
c C-31 'CTX_PIN_START' src

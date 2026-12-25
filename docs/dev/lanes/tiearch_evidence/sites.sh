#!/bin/sh
# sites.sh REPO [REV]: the commands C-1..C-9 of choice_ties_arch.md, run at REV.
R=$1; T=${2:-d44fb7398}
nc() { grep -vE ':[0-9]+: *(\*|/\*|//)' | grep -v NOTES; }
g() { git -C "$R" grep -nE "$1" "$T" -- src | nc; }
echo "C-1 names of an engine, a loop or a finisher read in src/, lines:"
g 'cand_finish_of\(|cand_route_of\(|fit(\.|->)(chosen|prefilter)|pcrec_artifact_has_dfa_scan|pcrec_cand_finisher_dfa' | wc -l
echo "C-2 of them fit.chosen alone, by file:"; g 'fit(\.|->)chosen' | cut -d: -f2 | sort | uniq -c
echo "C-3 a decision that compares a row's NAME:"; g 'strcmp\((lw->cf_tok|pcrec_cand_plain_selection)' | cut -d: -f2,3
echo "C-4 the tables:"; g '^static const [A-Za-z]+ +(cand_rows|cand_nodes|cover_conj|lmwalk_conj|split_conj|pf_admits|analyses|revend_forms|site_kinds|iter_retry_rows|st_whys|pflw_rows)\[|lm_next_declines\[\]' | cut -d: -f2-4 | cut -c1-110
echo "C-5 the accessors that already ask a property:"; g '^(static )?[A-Za-z].*(pcrec_cand_lang_exact|cand_project|vm_frameless|dfa_writes_entries|pcrec_cand_finish_needs|cand_min_width|pcrec_nullable)\(' | grep -v ';$' | cut -d: -f2-4 | cut -c1-130
echo "C-6 VM text among the NEXT rows (.emit_vm):"; g '\.emit_vm = ' | cut -d: -f2,3
echo "C-7 the match-here machine's builder and its ask:"; g 'build_anchored_dfa\(|pcrec_cand_finish_needs\(' | cut -d: -f2-4 | cut -c1-130
echo "C-8 the raising sites:"; g 'cc_finisher|cand_finisher_dfa|MF_USE_REPORT|USE_REPORT' | cut -d: -f2-4 | cut -c1-120
echo "C-9 declared tables of rows in src/ (static const X y[] = {):"; g '^static const [A-Za-z_]+ +\*?[a-z_]+\[[A-Z_a-z0-9]*\] *= *\{' | wc -l
W10='cand_finish_of\(|cand_route_of\(|fit(\.|->)(chosen|prefilter)|pcrec_artifact_has_dfa_scan|pcrec_cand_finisher_dfa|CAND_ROUTE_(VM|DFA|ATTEMPT)|\.routes *=|opts?(\.|->)engine|PCREC_ENGINE_|ENGM_(DFA|VM)|->route *[=!]='
echo "C-10 the wider pattern (C-1 plus route, engine and mask words), lines:"; g "$W10" | wc -l
echo "C-11 a row picked out by its function pointer:"; g '(==|!=) *(emit_|lmwalk_)[a-z_]+ *(\)|;|&|\|)' | cut -d: -f2,3
echo "C-12 RETRY is asked on one route only (its node's own word):"; g 'CAND_SLOT_RETRY\] *= \{' | cut -d: -f2-4 | cut -c1-120
echo "C-13 an optimizing pass that runs for one engine only:"; g 'if \(fit->chosen != ENGM_VM\) return' | cut -d: -f2,3
echo "C-14 the bits that record what a build widened:"; g 'NFA_ERASED_[A-Z]+ *= 1u' | cut -d: -f2-4 | cut -c1-120

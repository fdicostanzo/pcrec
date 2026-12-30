#!/bin/bash
# The commands docs/design/state_code_arch.md cites as C-1 .. C-19. Usage: commands.sh ROOT [PCREC]
# ROOT: a tree at the note's T, read only. PCREC: a binary built from the same sources; C-19 needs it.
W=$1; S=$W/src
c(){ echo "== $1"; }
c C-1;  grep -nE '^(static |_Noreturn )?void (pcrec_emit_finish|emit_attempt|emit_scan_loop|emit_scan_edge|vm_isl_emit|vm_rev_emit)\(|^static int pick_skip_states' $S/gen/*.c | sed "s#$S/##"
c 'C-2 indirect jumps written'; grep -rnE '"[^"]*goto \*' $S/gen --include=*.c | sed "s#$S/##" | cut -c1-80
c 'C-3 calls of the table walk'; grep -nE '^ +emit_scan_loop\(' $S/gen/emit_dfa.c | wc -l
c 'C-4 the captures verdict: who reads it'; grep -rnE 'caps_verdict|CAPV_(FIXED|MOVING|LIVE|DEAD|NONE)|pcrec_capv_tracked\(' $S --include=*.c | sed "s#$S/##" | cut -c1-130
c 'C-5 a state that stays on a byte: the spellings'; grep -nE 'dfa_edge_stays\(|stay_set\(' $S/gen/emit_dfa.c; grep -nE 'define STAYS' $S/opt/mark_regs.c; grep -nE 'nx == s|t == p|t == s' $S/opt/scanedge.c
c 'C-6 the text of a walk goes back to the driver'; grep -rnE 'finish_len|stop_if_too_long' $S --include=*.[ch] | sed "s#$S/##"
c 'C-7 rows written for the attempt scan'; grep -nE '\.routes = [^,]*CR_ATTEMPT' $S/gen/emit_dfa.c
c 'C-8 the fallback list'; awk '/^static const FitRung fit_rungs/{f=1} f&&/\.name = /{print FNR": "$0} f&&/^};/{exit}' $S/core/compile.c | grep -oE '^[0-9]+|"[a-z0-9-]+"' | paste - - 
c 'C-9 sabotage rows that name the code'; for p in emit_attempt emit_finish.c emit_scan_edge vm_isl_ mark_finish.c; do echo "$p $(grep -rlF "$p" $W/tests/mech/sabotages | wc -l)"; done
c 'C-10 declared tables (a floor: found by shape, one line each)'
grep -rnE '^(static )?const (struct )?[A-Za-z_]+ +\*?(const )?[a-zA-Z_0-9]+\[[^]]*\](\[[^]]*\])* *=' $S/{gen,opt,ir,core,facts} --include=*.c | grep -vE 'uint8_t|const char |const int ' | sed "s#$S/##" | grep -oE '^[^:]+:[0-9]+|[A-Za-z_0-9]+\[' | paste - - | tr -d '['
grep -nE '^\} (group_fill_rows|ir_refusals)\[\]' $S/gen/emit_dfa.c $S/core/compile.c | sed "s#$S/##"
c 'C-11 kit sites and hit kinds'; grep -oE '^DELEG_SITE\([A-Z0-9]+' $S/gen/memfn_sites.def; grep -hoE '\bMF_H_[A-Z_]+' $W/memfn/include/memfn.h | sort -u
c 'C-12 readers of vm_stmt.h'; grep -rln 'vm_stmt.h' $S --include=*.c | sed "s#$S/##"
c 'C-13 who finishes: the places that write it'; grep -rnE '(fit|job->fit)\.(search|chosen) *=[^=]' $S --include=*.c | sed "s#$S/##"
c 'C-14 readers of the finish and of the split'; grep -rnE 'job->finish\b|pcrec_fit_split\(' $S --include=*.c | grep -vE 'opt/mark_finish.c|emit_finish.c' | sed "s#$S/##" | cut -d: -f1 | sort | uniq -c
c 'C-15 the character-stepped walk and the priming walk'; grep -nE '^static void (isl_forward|emit_island|emit_island_retry|prime_walk_emit)\(.*[^;]$' $S/gen/emit_dfa.c; grep -nE '"    while \((st >= 0|a < b)\)' $S/gen/emit_dfa.c
c 'C-16 "do not copy me"'; grep -rnE 'uncopyable' $S --include=*.c | sed "s#$S/##"
c 'C-17 callers of the backward walk over a repeat'; grep -nE '^ .*vm_rev_emit\(|^static void vm_revdet_rep' $S/gen/emit_vm.c
c 'C-18 sabotage rows whose anchor lies in the code R moves'; python3 -I $W/scripts/anchor_map.py --tree $W src/opt/select_engine.c:pcrec_select_engine src/opt/select_engine.c:split_open src/opt/mark_finish.c:pcrec_mark_finish_attach src/core/compile.c:4440-4470 src/core/compile.c:4636-4650 src/opt/select_engine.c:564-564 src/core/compile.c:3682-3682 src/core/compile.c:4776-4776 src/gen/emit_dfa.c:cand_finish_of | cut -f1 | sort -u
P=${2:-}; [ -n "$P" ] || exit 0
c 'C-19 the examples'
D=$(mktemp -d); e(){ echo "-- $*"; "$P" -p rx --features all,bool-ops -o "$D/x.c" "$@" 2>&1 | cut -c1-150; }
g(){ grep -E "$1" "$D/x.c" | cut -c1-110; }
e --engine=dfa --pattern '(?:^|,)(\w*)(;*)$'; g '^static .*groups\(const'
e --engine=dfa --pattern '(a+)b(c+)(?=de)'
e --engine=dfa --pattern '\G(a+)b(c+)'
e --engine=dfa --pattern '(a+)b(?!)'; grep -c '__groups' "$D/x.c"
e --engine=dfa --pattern '(a+)b(c+)'; g '__groups\(const|while \(at'
e --engine=dfa --pattern '((a)|ab){0,2047}c'
e --pattern '((a)|ab){0,2047}c'; g 'define RX_ENGINE '
e --engine=vm --pattern '(ab)c'; g 'VM_FRAMELESS|^    RX_(SET|PUSH)|^        RX_TRAIL'
e -e utf8 --ucp --pattern '\bfoo\w+'; g 'DFA_SCAN "'
e --pattern '^(?:ab|cd)+x'; g 'RX_ENGINE |RX_DFA_SCAN |goto \*'
e --engine=vm --pattern 'a&b'
e --pattern '(?:a|b)*a(?:a|b){16}&.*'
e --pattern '(?<=ab)x\w+'; g 'RX_ENGINE |^static inline unsigned rx_prime'
e --pattern '[a-z]{3,10};'; g 'DFA_SCAN_EDGE|scan_run_length <'
e --pattern '(a+)(b+)&.{3}'

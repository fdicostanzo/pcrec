#!/bin/bash
# The commands docs/design/state_code_arch.md cites as C-1 .. C-12. Usage: commands.sh ROOT   (a tree at the note's T; read only)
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

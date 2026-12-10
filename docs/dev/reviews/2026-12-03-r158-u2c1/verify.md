# verify (coordinator inline; every CONFIRMED item is a one-call repro or a quote)
## IDENTITY-1 — HOLDS
`$R/base/build/pcrec` vs review-tree `build/pcrec`, `-p rx --features all --pattern '(?:(?:a*b*)*c?){1825}d'` (ulimit -v 6000000): BASE `#define RX_ENGINE "dfa"`; SUBJECT `#define RX_ENGINE "vm"` + stderr "auto route's DFA attempt exceeded the work budget (--max-auto-dfa-elems); falling back to the VM". Both rc 0.
## IDENTITY-2 — HOLDS
`taskset -c 7 perf stat -x, -e instructions:u <pcrec> -p rx --features all -o p.c --pattern '(?:(?:a*b*)*c?){100}d'`, 3 reps: BASE 408,314,721 / 408,324,461 / 408,324,606; SUBJECT 484,697,979 / 484,698,015 / 484,698,783 (+18.7%).
## CHECKS-1 — HOLDS
plants/S3797/build.log: `src/ir/dfa.c:833:11: error: implicit declaration of function 'SABOTAGE_S3797_ADD_ONLY'`, rc=2 (coordinator's own plant build).
## CHECKS-2 — HOLDS
The row's SAB_REACH grep prints REACH-RAISED-WITNESS on the review tree AND plants/S3821/tree.
## SLOTS-2 — HOLDS
Hand `opt->X ? opt->X : PCREC_X` reads at src/ir/nfa.c:162, src/gen/emit_vm.c:11813, :11817, src/gen/emit_dfa.c:17249; cli/main.c:224-237 `raise_only_limits[]` maps the same six rows to the same offsets as limits.c's `limit_reads[]` (three of them), unchecked.
## SLOTS-4 — HOLDS
src/ir/dfa.c:1218 `return -1;   /* unreachable: the switch is exhaustive */`.
## SLOTS-6 — HOLDS
src/gen/emit_dfa.c:4017-4018 "Asked by NAME (not `&dfa_edges[0]`)".
## SLOTS-1, -3, -5, -7 — not re-run (reading claims; SLOTS-3's measurement is the same mechanism as IDENTITY-1, which HOLDS)
VERIFY COMPLETE

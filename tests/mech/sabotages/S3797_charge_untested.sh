# S3797 -- [GRAPH-FORM] U2b r153 (lane gfu2bfix, 2026-12-03): every mid-closure charge site (payload and gchk interning, the closure buffer, tmemo_grow) ADDS to the subset budget without testing it (r153 CHARGE-UNTESTED, U2b's shape): only intern tests, so a closure grows without bound before any state interns.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Drilled on a scratch copy of the lane's tree
# (lane gfu2bfix, 2026-12-03): the k = 26 decline row red (out of memory under the check's ulimit, 2.1 s, ~2 GB) instead of the K7 refusal. One site alone is masked by the other three.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3797
#
# TWO EDITS, one defect: SAB_BEFORE replaces all three mid-closure calls
# (SAB_COUNT=3 since lane u2c1's INTERN-FAMILY: the one IdTab charge hook
# serves the charged tables, payload and gchk interning (lctx is uncharged,
# r158 CTX-CHARGE); memo_grow; clo_emit) with an add-only macro;
# SAB_BEFORE2 defines it, on subset_charge's PROTOTYPE, which precedes every
# planted use (r158 S3797-UNBUILT: anchored on the definition, the macro
# landed after two uses and the plant did not compile).
SAB_ID="S3797-charge-untested"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the three mid-closure charge sites add to cx->subset_elems without the one charge-and-test helper: only intern tests the budget, so the k optional lookaheads family grows inside one closure until the allocator fails (under ulimit) instead of declining on K7'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3797."
SAB_REACH_POP="tests/core/product_check.c|\(\?:\(\?=a\{25\}b\)\|\)|1"
SAB_COUNT=3
SAB_BEFORE='(void)subset_charge('
SAB_AFTER='(void)SABOTAGE_S3797_ADD_ONLY('
SAB_FILE2="src/ir/dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='static bool subset_charge(Ctx *cx, const Dfa *d, long long n);
'
SAB_AFTER2='#define SABOTAGE_S3797_ADD_ONLY(c, d, n) ((c)->subset_elems += (n))
static bool subset_charge(Ctx *cx, const Dfa *d, long long n);
'

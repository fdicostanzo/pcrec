# house

## Findings

### HOUSE-1 — CONFIRMED. STEP_MEMO_SHARE moves outcomes and emitted bytes; the allowlist says it never does
Severity: design/doc (a policy constant outside limits.def). Effort: small.
tests/registry/limits_check.sh:381-382 ("A CACHE SIZE ... it moves compile time and memory, never an outcome"); src/ir/dfa.c:3296.
Since K200 charges WORK, how many pre-sets the memo keeps sets `walked`, so it sets the charge, so it sets the auto route's engine and `--engine=dfa`'s refusal.
Input: `pat.py cls 3000`, `--max-emit-bytes=200000000 --max-emit-code-bytes=200000000`; SUBJECT vs SUBJECT relinked with STEP_MEMO_SHARE 1000000 (R/house/pcrec_share).
Observed: SUBJECT emits the DFA artifact (983,232 B, sha c730bf633748, search charged 19.49M, walked 40M). The variant says "auto route's DFA attempt exceeded the work budget" and emits the VM one (3,423,463 B, sha 7a25fcd37a42). At n=2000 both keep the DFA, search charged 8.6M vs 17.7M (walked 17.9M vs 359.8M).
Expected: the allowlist entry's claim holds, or the constant is a declared limit.
Fix: a limits.def row (override NONE) beside PCREC_SUBSET_WORK_PER_ELEM with its derivation; the D94-style readers are the count pin (limits_check.sh:186, 84 -> 85) and run_registry_tests.sh:881. At the least, reword the allowlist note and say in limits.h that the two constants set the charge together.

### HOUSE-2 — CONFIRMED (read). The r162 comment says the opposite of what the code now does
Severity: doc. Effort: trivial. src/ir/dfa.c:4081-4083: "a checker-free build does not [charge its stepping]: there it would move default declines and bytes: checkers.md's carried row STEP-CHARGE-ALL". A checker-free build now charges stepped+walked at 1/32 (`work_charge`, called 13 lines below). Fix: say a product charges every stepped entry at weight 1 and every build at least work/32.

### HOUSE-3 — CONFIRMED (read). The carried row is marked built but its text and section 3.11 still say it is not
Severity: doc. Effort: small. docs/design/checkers/checkers.md:832: the first cell says "FIRED and BUILT as K200"; the second cell still says "charged on a checker product only ... a checker-free build steps uncharged ... General form: every build charges its stepping. Charging it there moves default declines"; the trigger cell is still live. Line 584 (the RESOLVE-phase row) still says "a checker-free build does not: the carried row STEP-CHARGE-ALL".
Also the general form is only partly built: there are now two step weights (product 1, others 1/32). Fix: rewrite the row to the residual (or retire it with that sentence) and update line 584.

### HOUSE-4 — CONFIRMED (read). The step memo is a fifth IdTab user that the table's contract does not cover
Severity: maintenance. Effort: small. src/ir/dfa.c:953-960, 3332-3335, 3918-3919 (`sc.steps.keys.cx/d`).
(a) The header lists the users (lctx, payloads, gchk, "priming is the next", already stale before this change at :1877) and omits the step memo. (b) It says "Id 0 is RESERVED: the tuple idtab_open interns first"; the step memo skips idtab_open (fields set by hand over the memset), so its id 0 is a real pre-set. (c) `len <= sm->longest` is also the only thing stopping `idtab_slot` on an unopened table (tabcap 0: mask SIZE_MAX, NULL tab), and `longest`'s comment does not say so.
General form: `idtab_find(t, v, len)` returning -1 on an empty table. Sites with the open-coded find today: 2 (step_target :3333, idtab_intern2 :1082-1084; grep `tab[idtab_slot`). Fix: add it, use it at both, update the header. The `tgt` parallel array is the only id-indexed value array on an IdTab (grep of idtab_open/intern sites: 5 users), so no value slot is warranted yet.

### HOUSE-5 — CONFIRMED (read). Stale or dangling comments near the edit
Severity: doc. Effort: trivial.
- src/ir/dfa.c:12-13 (file header): "every pre-set is closed twice": now one closure on a machine with no `$`, and once per distinct pre-set (`step_target`).
- make_state_t's guard comment (:3154-3161): "worst case is nine closures and the pre-wave corpus is still two". The pre-wave corpus without `$` is now one.
- same list, new `has_eol` bullet: "equals the first in the same way" comes BEFORE the `has_end` bullet it refers back to.

### HOUSE-6 — CONFIRMED shape, low. The work charge sits at the callers, not in the one place
Severity: maintenance. Effort: small. src/ir/dfa.c:3431-3433 and :4128-4141.
Both transition sites repeat `sc.stepped += n; tgt = step_target(..); work_charge(..)` (2 sites; a third transition site that forgets one of the three is uncharged). Fix: `step_target` takes the source count and does the add and the charge itself.
The same placement leaves the start closures and the priming seed column (:4060-4079, rows x atoms make_state calls) with their `walked` uncharged until the first transition: the budget cannot stop that loop part way (bounded by rows x atoms x closure; not measured). `step_charged = sc.pr != NULL` (:4084) is also a per-kind fact kept outside the `build_kinds` table that holds step/make/payloads/notempty/edge.

### General form: what it unlocks (with triggers)
- `idtab_find` + memo over (root, gchk, flags) would cover the start states and seed column, which call make_state unmemoised; trigger: a measured seed-column cost on a primed (lookbehind) build.
- A per-kind step weight column in `build_kinds` would fold `step_charged` and `work_charge` into one charge; trigger: the next charge-weight change.
- Same class elsewhere (a budget on what is stored read as a bound on work): the lctx contexts and the K18 memos are uncharged (lctx ruled, r158), K166 is open, K198 (altnf) is fixed. None is made worse here.
- Rows: [SUBSET-WIDE] updated correctly (started; review/landing/close next); K193/K200 headings read FIXED; STEP-CHARGE-ALL is HOUSE-3.

## PROBED-AND-HELD

- dfamemo.c THE KEY: the change adds no construction input (the step memo is per build; its cap reads `subset_elems`, already keyed); `dfa_copy` is `*dst = *src`, so `stepped`/`walked` travel as the trace comment says.
- Overflow: `len` is bounded by 4 + 2 x NFA states + pending pairs; `stepped`, `walked`, `owed` are long long; the IdTab `off[]` int would need over 2^31 kept cells (over 3e10 charged elements): not reachable in memory.
- Length/altitude: `step_target` 45 lines; enum K_* local to its one user; `work_charge`/`view_same` inline as their neighbours; new headers open in plain words (HDR-1); limits.h's dated measurement follows that file's existing style.
- No D94 reader: no emitted byte or abi change claimed by the diff; the limit count pin moved with its reason. src/ir/CLAUDE.md is 12,153 bytes, under 12,288 (135 to spare); tests/assertions/CLAUDE.md lists the new files.
- Spec limits.md 3.3.1¶3 matches `work_charge` (per machine, unit, both budgets).


## End
CRITIC COMPLETE

# SOUND

## Findings

### SOUND-1 CONFIRMED: the gate limit binds inside the default size limits; there it moves the engine and makes an accepted `--engine=dfa` compile a refusal (severity: speed + doc, no answer moved; effort: small; blast radius: patterns with more than 4,096 distinct gates in text that emits no code; src/opt/possessify.c:1448 and :1525, src/core/limits.def:174)

- Input: `(?>a+)(?:G1|G2|...|G4200){0}b`, each Gi a different `(?<=[set])c`, sets over b..p (56,163 characters). A `{0}` body emits nothing, but its gates are still in the tree, so `ps_node` lists them. The artifact is about 210 KB, most of it the pattern echoed in comments; no size flag was raised.
- Command: `R/kit.sh run -- python3 -I R/SOUND/z.py`, then the same with `z2.py`.
- Observed (4,000 gates: BASE and SUBJECT agree on engine and stamps; 4,200 gates: they differ):

| compile, 4,200 gates | BASE | SUBJECT |
|---|---|---|
| `(?>a+)(?:..){0}b`, auto | rc 0, engine "dfa" | rc 0, engine "vm" |
| same, `--engine=dfa` | rc 0 | rc 1, "(?>...) requires the VM engine, which --engine=dfa excludes" |
| `a+(?:..){0}b`, `--engine=vm` | possessive (STRATS 0x1, POSS_ARMS 0x2) | backtracking (0x2, 0x0) |

- Expected by the code's text: "no artifact within the default size limits holds that many" (possessify.c:1448) and "only raised size limits can reach it" (limits.def row). Both are false. The promise's "a quantifier keeps its backtracking: same answer, more work" also leaves out that the survey feeds the atomic discharge, so the ENGINE and a refusal move too.
- Small form of the second half: on R/lowgate, `(?>a+)(?:(?<=b)c|(?<=c)c|(?<=d)c)` with `--engine=dfa` is refused; SUBJECT compiles it.
- Answers held: both patterns gave the same results on BASE and SUBJECT over 9 subjects, up to 100,001 characters. No give-up seen.
- Smallest fix: correct the two sentences, and say in both that past the limit an atomic group may stay undischarged (engine "vm", `--engine=dfa` refused). Sibling sites of the claim: 2 (the two above), from a grep of SUBJECT for `default size limits|MAX_POSS_GATES`, planning and journal files excluded.
- Possible unlock, not needed for the fix: read a `{0}` body as empty in both `first_eval` and `ps_node` (they must move together, R-5). That would stop dead gates from counting, but it changes verdicts, so it is a separate change.
- Not found: a pattern whose gates do emit code and that binds at default limits. The same 4,200 gates outside the `{0}` are refused at 500,000 bytes on both trees, and the DFA stops at 32 context sets.

No wrong verdict and no wrong answer found. No case where BASE and SUBJECT agree and libpcre2 differs.

## PROBED-AND-HELD

**By reading** (whole pass at SUBJECT, plus both survey readers):
- `P->hard`: each `A_REP` saves, clears and ORs it back; `pss_atomic` does the same around both verdicts. A model failure or a link conflict in an inner body recurs in any body holding it, because `gk_build` builds the inner fragment whatever the bounds are, `{0}` included. An initial-set overlap (U1a) and a prefix-free failure (U2) do not set it, which is right: those are not inherited.
- Call contexts: every arm that changes `P->dep` restores it. `encl` only grows on the way down, and each reader of a follow (`pss_verdict`, A1's `cf`, `ps_chain` and `cont_fold` at a group end, `ps_root`, `cc_widen` with the verdict after it) also joins `encl`; the atomic arm drops follow and keeps `encl`. So the unrecorded `encl` part of a loop body's follow is always supplied.
- `gk_link`: same `hasfollow`, `funion` and conflict as the pairwise form, empty classes and empty `lasts` included.
- Gates: a gate with S(1)=S(2)=S(3) goes to `gu` with the value it had. The key (function, set) splits the old group by set, and the union is the same. Cells are never written after they are linked. The empty-LAST return equals the old `pm == 0` skip.
- Order: arm B's memo. FIRST of a body is still asked before the descent, and every chain item was already asked by `pss_cat_step`, so the later order meets only resolved groups.
- Survey callbacks: `ds_add`/`ds_has` (atomic.c) use a set, `co_seal_hit` (callout.c) compares one node. Neither reads order.

**R/dual**, my generators (R/SOUND/gen.py), `--engine=vm`: 19,100 patterns, 0 differences, 0 internal errors, 0 timeouts.
- Reach from DUAL_LOG: 17,450 marking calls and 12,809 survey calls.
- Includes 2,000 with `-e utf8`, 1,500 with `-i --ucp`, and one in eight as `--emit-ir` (turns on the summary-against-fold checks).
- Longest pattern that reached the pass: 2,164 characters.

**Answers against libpcre2** (all group spans; expected values from the system libpcre2-8 through ctypes): 0 wrong.
- SUBJECT: 2,248 patterns, 669,794 cells; 1,299 of the patterns hold a possessive loop.
- lowgate: 1,160 patterns, 265,946 cells. In the 260-pattern gate family, 201 patterns are possessive on SUBJECT and 113 on lowgate, so the bound arm was reached. "Only ever declines" rests on reading plus these totals; I did not compare it loop by loop.
- Give-ups (2,174 cells) and libpcre2 errors (9,974) are left out of the cell counts. Longest pattern: 135 characters.

**Can this pool see a broken edge?** Compared C text of planted compilers with SUBJECT:
- First pool (500 patterns): S4972 seen 124 times and S4980 3 times, but S4973-S4976 never. So the earlier random dual runs say little about those edges.
- I then wrote `chain` and `chain2` (groups linked by calls, literal lexical follows). `chain2`, 160 patterns: S4973 18, S4974 12, S4976 1, S4980 4, S587 18, S4975 0.
- `chain2` had 950 dual patterns and 900 answer patterns; `chain` had 475 dual patterns.
- Five hand patterns (R/SOUND/hand.txt): the answer check goes red on S4973, S4975 and S4976, and is clean on SUBJECT. S4980 was not red there. S4975 is reached only by one of these.

**Not reached:**
- Duplicate group NUMBERS: this build refuses `(?|` ("not implemented yet"), so that part of the question was checked by reading only.
- Arm B in the answer runs: 6 patterns needed it.

About 29,700 pcrec compiles used, just under the cap.

## End
CRITIC COMPLETE

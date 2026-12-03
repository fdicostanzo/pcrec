# gfu2b report: [GRAPH-FORM] U2b, the forward checker-product mechanism (dark)

## STATE AT HANDOFF

Branch `lane/gfu2b` (cut from main `adec08455`). Code commit `cd6a8cd0c` (four WIP commits: 0313d39bb, 01f91cf3c, 3cccb7ce8, cd6a8cd0c), this report on top. Owner build go: graph-build-go (2026-12-01). The rulings file `docs/dev/lanes/gfu2b_rulings.md` was empty at every re-read (before each commit, before the queue, before this report): last R-n applied = none.

DARK, as briefed: no row of `pcrec_look_rows[]` names the new host `LOOK_DFA_CHECKER`, so no compile reaches the product. Only `tests/core/product_check.c` reaches it, through a compose hook. No emitted byte should move. This is checked by local spot checks (42 pattern x engine cells, byte-identical) and by the queued emit_sweep jobs. No abi bump. No spec hunk: nothing a caller can observe changed (D80).

SUBSET, with a proposed split for the rest (as gfu2 did). Everything in the brief's SCOPE landed except these:
- the `gchk` PROJECTION. The tuple is exact without it, only larger. It goes with U2c, because the priming walk reads the same per-checker byte reach.
- SUBSUMPTION (3.4). It only saves size. Its row is U6's.
- the UTF-8 start gate of a checker build (3.1's `gate`). A start-gated encoding is refused loudly at `checker_build`. Its trigger is the first UTF-8 checker, with the `(?<=éé)x` witness (3.10's BYTES columns).
- the `tests/resource` CPU pin on `(?<=(?s).{N})x` (graph_form.md "Minimization cost"). It needs the lever (U2's flag hook) to compile a product through the CLI. I propose it with U2c/U3's lever.
- ISLAND-VARIANT (below).
- r147 LATER-ROWS-FIT (iii) (the priming caps): U2c.

OWED: none by the deliver file. The queued gate jobs and cloud runs below are the manager's to read; no lane waits on them.

## WHAT LANDED

- **internal.h**:
  - `LOOK_DFA_CHECKER` (dark).
  - `pcrec_look_erased` gains its CHECKER arm, so PRODUCT lowers it.
  - `PcrecChkMachine` (a flat checker DFA: classes, table, accept bits) and `PcrecChk` (look, side, pol, machine).
  - `Nfa.chks`.
  - `DView.pay` / `DView.adist`; `DState.gchk`.
  - Job scratch `chknfa`/`chkdfa`, freed by `job_cleanup`.
  - `PcrecBuildSite.memo` and the two checker rows.
  - PR-4's accessors `pcrec_dfa_view_accept` / `pcrec_dfa_view_adist`.
- **nfa.c**:
  - `nfa_chk` lowers a checker-hosted A_LOOK to one `N_CHK` plus a `Nfa.chks` entry. The side is relative to the build direction; the polarity is the node's.
  - `pcrec_build_nfa_marked` refuses PRODUCT together with end-mark tails (§3.1's non-combination, now held at the record).
  - `pcrec_nfa_mark_distances`' N_CHK arm is real: zero-width, so the pair keeps `d`.
- **dfamemo.c**:
  - `checker_build` builds each checker before its host build. It builds the body's NFA in the direction's form: SUFFIX (wrapped) when CONSUMED, ANCHORED when UPCOMING. It goes through the `checker-forward` / `checker-reverse` rows (prune off, TABLE cap, mandatory, `memo` false) and is copied into the arena.
  - Its admission is a first-match switch over NKind. A body holding an assertion, a context node, a nested lookaround or a wide char is refused loudly. Product's admission leaves none of these.
  - The memo bypass is `!site->memo || island || nchk`.
  - `cx->build_site` is saved and restored, so a nested checker build's trace line names its own site.
  - NEXT-PROSE (below).
- **dfa.c**: the product. It is one block before "state interning", plus arms in the existing walk.
  - The payload member table. A payload is a sorted set of (checker, checker state) obligations plus `dist`, interned per build; id 0 is empty. Its entries are charged `2*nobl+3` to the subset budget.
  - The resolution table `chk_resolve[pol][state]` and the accept table `acc_effect[admission][prune][pending]`, both declared.
  - `gchk` tuples, interned, id 0 = the start tuple, each charged its width.
  - `clo_walk` takes a payload. A path with a payload is keyed (state, ctx, payload) in its own memo, and the output is deduplicated on (state, payload). N_CHK CONSUMED reads `gchk`; N_CHK UPCOMING adds an obligation resolved at once.
  - N_ACCEPT: a CERTAIN accept records `adist` (the first in priority order forward, the minimum in reverse). A TENTATIVE accept keeps an (N_ACCEPT, payload) entry that ages in place.
  - At the END view, pending obligations resolve as dead.
  - The closure output buffer grows, with the growth charged first (§3.2 item 2).
  - `intern` keys on `gchk` and the payload column. `view_same` and `dhash` go through the one compare and one hash (`accept_same` / `accept_hash`). Their extra mixes are skipped when zero or NULL, so a checker-free machine's probe sequences are unchanged.
  - The worklist steps the payloads, ages tentative entries and steps `gchk` (`prod_pre`).
  - The fourth `refine_by` call kind (each checker's byte classes, §3.5).
  - `Mach.noacc` became `Mach.adm` (ADMIT / ZERO_AFTER / NO_NEW). The notempty root's value is the declared `notempty_adm[upcoming]` (NO_NEW when an upcoming checker exists, r133 SEEDS-1).
  - The build entry's N_CHK arm is the NCHK invariant (below). It also checks the non-combinations with `tagged` and island.
- **minimize.c**: the initial partition is refined by `adist` value (sorted, one refining set per value per atom; none on a checker-free machine). The rebuild copies `adist`.
- **kset.c**: `wstart`'s loud refusal is gone. `wdrain` passes an N_CHK as an assertion, so the frontier is the ERASE superset.
- **tests/core/product_check.c**, in `run_core_tests.sh`: see CHECKS AND PLANTS.
- **docs/design/graph_form.md**: an "As built (U2b)" paragraph after §3.2, naming what was built and what was not.
- Orientation: src/ir, src/opt and tests/core CLAUDE.md lines.

## R147 ITEMS

- **LATER-ROWS-FIT (i)**: two row objects, `checker-forward` and `checker-reverse`. Direction stays a column, not an argument.
- **LATER-ROWS-FIT (ii)**: the explicit `memo` column. All nine existing rows say true and both checker rows say false. The bypass reads it before `nchk`. A plant on the column does not move answers: a hit on an identical checker restores an identical machine. So the column is unplanted, and recorded as such here.
- **LATER-ROWS-FIT (iii)**: the priming caps, left to U2c (the priming row is the 4th cap, which is also CAP-NARROWED's trigger).
- **NCHK assert**: at `pcrec_build_dfa`'s entry, two checks. Every N_CHK's index names an entry of `Nfa.chks`, and the count of N_CHK nodes is nonzero iff `nchk` is nonzero. Plant S3789 (the writer stops counting) is caught by this assert.
- **NEXT-PROSE**: the comment form. `next` is documented as unread prose; the "named next row" claim is dropped until an outcome-column reader exists (D77). The one bit it shares with `optional` is checked at `pcrec_build_min_dfa`'s entry (internal error if they disagree). Plant S3792.
- **ISLAND-VARIANT**: NOT done. Handed on, with its trigger. The checker build calls the EXISTING `pcrec_build_nfa` and adds no builder and no per-build field, so the general form (`NfaLower.island` with one builder, `*q = *o` in mark_distances) would be a refactor riding this lane for no reader. The mark_distances half moves fields the copy omits today (`wiv/wn/bot`), which needs its own identity sweep. Proposed: the next per-build field or builder caller (U2c's priming NFA, if it needs one).
- **UNGUARDED (2)** (a wrong CAP on a non-S189/S889 row): the checker rows' cap is TABLE. A wrong cap there moves no answer below the cap, and product_check never reaches one. Left plantable at U2c/U3, where a checker can hit its cap through the lever.
- **UNGUARDED (3)** (the loud N_CHK arms had no REACH): all three arms are now real, each with a planted REACH:
  - the dfa.c entry: S3789;
  - kset `wdrain`: S3791, through the width-walk equality;
  - `mark_distances`: S3790, the loud arm restored.
  The closure's N_CHK arm keeps one assertion (`pr != NULL`). S3789's wrong nchk reaches the entry assert first.
- **UNGUARDED (5)** (per-site `look` values had no check): product_check builds every site it reaches (search, match-here, retry, reverse, marked) with `look = PRODUCT` and compares answers with libpcre2. The per-site VALUE written by compile.c stays ERASE everywhere (dark). Its check lands with the lever that writes PRODUCT (U2c/U3).
- **CAND-NAMED-WALKER**: handed to U2c (register row 19, triggered by the stage that prepends `primed`). This lane did not edit `dfa_cand_named` or the axis lists.

## SOURCE ORIGIN

P-79 ("every node keeps its source origin ... a merged state keeps the SET of its sources"). What was built, and the shape left for the rest:
- **The origin is already carried.** An obligation in a payload is (checker index c, checker state). The index names `Nfa.chks[c].look`, the A_LOOK node that made it, so the AST node, its span and its binding are reachable from every pending obligation with no new field. A `gchk` tuple is indexed by consumed-side checker the same way (`Prod.slot[c]`).
- **A merged state already keeps the set.** A DFA state's views hold the sorted payload ids of all their threads. The union of those obligations' checker indices IS the state's source set for the lookaround sources, and it survives interning because the payload column is part of the key.
- **Through minimization: the hook, not the column.** The minimizer's initial partition is keyed by (`accept` bits, `adist` value) through two accessors. A source-set column would ride the same way: an accessor `pcrec_dfa_view_srcset(d, s, u)` returning an interned id, refined exactly as `adist` is (the sorted value loop in `accept_partition`). This was not built. Nothing reads it yet, and keying it would split states that answer identically, which costs state count. Building it would be a measured-need decision (D77).
- **Register row proposed** (for the manager to file): SRC-ORIGIN-COLUMN. Trigger: the first reader of a state's source set (P-79's consumer: a diagnostic, an explain dump or the predicate front end). Shape: an interned source-set id per view, computed from the payload's checker indices plus (later) the NFA states' own AST origins, which the NFA does not carry today; joined to `accept_same`/`accept_hash` only if it must survive minimization unmerged.

## GATES

Local, on this tree (`cd6a8cd0c`), before queueing:
- `make -j16` clean; `make strict` clean ("whole tree compiles clean with -Werror -Wshadow").
- `bash tests/core/run_core_tests.sh`: rc 0. `PASS: product_check: 195 sub-checks green`, and every other core section green.
- Byte identity, a spot check (not the gate): 14 patterns x `--engine auto|dfa|vm` against main `adec08455`'s `build/pcrec`, `.c` and stderr, 42 cells, 0 diff.
- `python3 scripts/m6read_check_sab_anchors.py`: 3 stale anchors found and re-anchored (S1151, S1307, S746; same intent, the moved text only). Then 0 stale; 81 runner plants apply, 39 twins equal.
- `scripts/check_claudemd_size.sh --all`: 483 files within limits.
- Mech VALIDATE_ONLY on S3781-S3791: 11 definitions valid (S3792 was added after, validated by the queue's dry run).

Queued (owner gfu2b, batch `b2026120302011663249`; each job exits nonzero on red and waits for the previous one to go green):
- `200-gfu2b-b2026120302011663249.strict`: make strict
- `201-gfu2b-b2026120302011663249.sweep1`: emit_sweep `--ref adec08455`, corpus plus witness lines. The 77 lines are gfu2's `w.txt`, plus 8 checker witnesses, which are VM-hosted today and so must be 0 movers.
- `202-gfu2b-b2026120302011663249.sweep2`: the same with `--no-captures`
- `203-gfu2b-b2026120302011663249.mech1`: S3781-S3792 (core)
- `204-gfu2b-b2026120302011663249.mech2`: S1151 S1307 S746 S189 S262 S69 S882. These are the rows whose anchors lie within 6 lines of a changed hunk, found by a script over `git diff -U0 adec08455`, not by hand. S3781-S3792 also matched.
- `205-gfu2b-b2026120302011663249.test`: make test through perfrun

The expected verdicts are 0 movers on both sweeps, all 19 rows DETECTED, and make test green.

Named DEPARTURE in the unit check: the brief named an "erase-plus-VM reference". The reference is libpcre2 (D26's source of truth, dlopen'd as tests/parse/branch_count_check.c does, exit 77 = a loud SKIP). Running the VM needs a gcc per case, which tests/core's cost budget (one gcc invocation per SUBJECT, R0.4) forbids. libpcre2 is also the stronger control: it shares no source with either engine.

## CHECKS AND PLANTS

**tests/core/product_check.c** (195 sub-checks, ~0.13 s):
- 29 patterns. They are §3.4's bounded controls, the §3.9/§3.10 witnesses (`a+?(?=a?b)`, `(?=ab)|a`, `(?:ab(?<=ab)){3}`), and §3.11's families at small sizes. Every body is longer than one character: a one-character body is the `ctx-node` row's A_CTX, and the check FAILS a multi-atom machine so the list cannot drift into it.
- Each pattern runs over its own alphabet, exhaustively up to ~20,000 subjects, plus 300 seeded longer ones.
- Per pattern, it builds and checks against libpcre2 (from 0):
  - the search (wrapped, pruned, minimized AND the same build unminimized, which isolates the minimizer's `adist` split);
  - the reverse machine (start = least `pos + adist` from libpcre2's end). This runs only where no checker is CONSUMED-side in reverse, or where the end is the subject end; otherwise it is a NOTE (8 patterns), because reverse priming is U2c/U2d's;
  - match-here vs ANCHORED;
  - retry vs ANCHORED|NOTEMPTY_ATSTART;
  - the marked walk vs ANCHORED;
  - `pcrec_width_walk` over the product NFA equal to the ERASE NFA's.
- What it cannot see: priming, RESOLVE, from > 0, UTF-8, emitted code, and `view_same`'s payload compare on its own (below).

**Plants** (S3781-S3792, all SAB_SUITES="core", REACH_POP on the witness line in product_check.c). Drilled on a scratch copy of this tree before queueing: apply via replace.py, rebuild, run the check. All 12 are DETECTED:

| row | plant | drill |
|---|---|---|
| S3781 | no fourth refine_by call kind | 87 FAIL |
| S3782 | HOLDS_OUT row = HOLDS_IN row | 21 FAIL |
| S3783 | a pending accept is certain | 73 FAIL |
| S3784 | minimizer drops the adist split | 27 FAIL (unminimized stays green) |
| S3785 | no END-view resolution | 15 FAIL |
| S3786 | gchk not stepped | 20 FAIL |
| S3787 | make_state drops the payload column | 81 FAIL |
| S3788 | notempty root ZERO_AFTER instead of NO_NEW | 2 FAIL (`(?=ab)|a` retry, the §3.10 family) |
| S3789 | nchk not counted | every case, the NCHK assert |
| S3790 | mark_distances refuses N_CHK | 76 FAIL |
| S3791 | wdrain treats N_CHK as dead | 24 FAIL (width walk) |
| S3792 | retry row optional with no `next` | every case, the NEXT-PROSE check |

MEASURED EQUIVALENT, and recorded in S3787's header: the first S3787 plant (`view_same` ignores the payload) was NOT detected (195/195). `dhash` mixes the payload, so two views that differ only in payload never share a probe chain, and the compare is reached only on a hash collision. The row now plants the view itself. The compare is kept for collisions; its mutant would need a forced collision, which no check plants.

## CLOUD RUNS

Dispatched as the lane's last act, with an explicit ref (`cd6a8cd0c`, owner main): kinds test, mech and axes, as briefed. RUNS.md's default is test first and axes only after test is green; the brief asked for all three. `git ls-remote origin 'refs/heads/cloud/main/*/gfu2b*'`:

```
cd6a8cd0c307036e18c90a1945a45c906bc24caa	refs/heads/cloud/main/axes/gfu2b-cd6a8cd
cd6a8cd0c307036e18c90a1945a45c906bc24caa	refs/heads/cloud/main/mech/gfu2b-cd6a8cd
cd6a8cd0c307036e18c90a1945a45c906bc24caa	refs/heads/cloud/main/test/gfu2b-cd6a8cd
```

Each `cloudrun` printed `DONE rc=0 pushed cd6a8cd0c -> cloud/main/KIND/gfu2b-cd6a8cd owner=main`; verdicts arrive to main as CLOUD-DONE via queuewatch.

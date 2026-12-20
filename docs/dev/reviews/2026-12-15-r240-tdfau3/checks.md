# checks lens findings (tdfau3, r240)

## Findings

### CHECKS-1 CONFIRMED: the manifest arms' "population counted" control is vacuous; manifest rows can be deleted silently
- Severity: maintenance (check adequacy). Effort: S. Blast radius: [facts-groups] (a), all four arms. Site: tests/codegen/group_offsets_check.py:139-160 (counts) and :201-204 (the count check); the docstring's K35 claim at :29-31.
- What: each arm's expected count (`n_census`, `n_gate`, `len(self_rows)`, `len(wit)`) is read from the SAME file whose rows it then compares, so the check catches only a reader that stops mid-file. A deleted row (or a regenerated manifest that lost rows) is invisible. Nothing else pins the counts (no other script names fixcap_*_out.tsv; grep over *.sh/*.py/*.tsv/Makefile).
- Repro (scratch copies of docs/design/dfa_engine/dfa_captures under a fake ROOT, checks/fr_*):
  (1) delete one census admit row -> `census 819 ... failures 0`, rc 0 (expected red).
  (2) delete the `start-reset` witness row, run against plant:S4551 -> `witness 7; failures 0` (the plant's ONLY manifest catch was that row: 1 failure in the full run).
  (3) delete both `lookaround` witness rows, run against plant:S4550 -> `witness 6; failures 0` (its only 2 manifest catches).
  Control: an INVENTED wrong row (`zz(q)` S+0..S+9) goes red (1 failure) — the eq compare is sound; only deletion is blind.
- Consequence: for S4550/S4551 the manifest net rests on 1-2 witness rows that can vanish green; only the (b) hand rows would remain. The census holds 0 lookaround and 0 start-reset rows.
- Fix shape: pin the four arm counts (820 / 43 read + 13 unread / 19 / 8) as literals in run_facts_checks.sh (the way (b) pins 21 and (c) pins 5), and add a reason-coverage line: every PF_GO_REASON_ROWS name has >= 1 witness row, minus a NAMED no-producer list (`repeated`: design 2.1 calls it a guard; `read:delivered`: R-2, U4).

### CHECKS-2 CONFIRMED: the reason ORDER is pinned by no check, and the C/spec order differs from design 2.1's
- Severity: doc/design (value-neutral today: every candidate is `tracked`; U4's WHY and gate arms read the reason). Effort: S (one ruling + 2-3 hand rows). Blast radius: the `tracked(<reason>)` vocabulary. Sites: src/facts/groups.c go_rows[] (~:404-414); docs/spec/facts_listing.md 4.1.2¶5b (the lane's hunk); fixcap_design.md 2.1 table, last row.
- Design 2.1: "the reason is the first met: unset-path, width, repeated, lookaround, read, start-reset, verb, callout". C go_rows[] and the new spec hunk: read:delivered, unset-path, LOOKAROUND, REPEATED, WIDTH, read, start-reset, callout. Also the occurrence carries ONE path tag where the outer construct wins (`p = path ? path : UNSET_PATH`, `if (!path) path = LOOKAROUND`), so unset-path is not "first met" inside a lookaround.
- Repro (subject build/pcrec --features all --emit-facts): `(?=(a|bc))x` -> g1=tracked(lookaround) (design order: width, its end is neither S- nor E-fixed); `(?=(a)|b)x` -> tracked(lookaround) (design order: unset-path); `(?:(?=(a))|b)x` -> tracked(unset-path) (agrees).
- Why the check misses it: every witness row is single-reason by construction, the census has 0 lookaround rows, and no hand row has two applicable reasons. S4550's own plant shows WHY the order moved: with lookaround dropped, `(?!(a))b` reads tracked(width) — the C walk leaves a lookaround body's anchors unset, so under the design's order no group could ever list `lookaround`. A defensible deviation, but unruled and unpinned (rulings lens to judge; I only report the check gap).
- Fix shape: rule the order (amend design 2.1 or the code), then add two hand rows that pin it: `(?=(a|bc))x` and `(?=(a)|b)x`.

### CHECKS-3 SUSPECTED: (c) routes is a control that has never fired red (passes on BASE and on all 7 plants)
- Severity: maintenance. Effort: S (one plant). Blast radius: (c), the only U3 net for design sabotage rows (9)/(10) and for the `pcrec_live_arm` DELIVERS arm. Site: run_facts_checks.sh (c) block.
- Observed: the five routes (selfcall/sitecall vm 6, plaincall dfa 2, zerocall dfa 6 + the two named-table rows, zerocallplain dfa 2) pass unchanged on base, subject and every plant (checks/routes.sh, 45 compiles). It is a pure regression pin of today's routes; no plant drives it.
- Reasoned reach: a DELIVERS-arm sabotage (`return a->u.call.delivers ? PCREC_LIVE_DELIVERS : PCREC_LIVE_NONE;` -> `return PCREC_LIVE_NONE;`) empties D; selfcall/sitecall have no caller-side A_CAP and the callee's groups sit under the injected {0}, so every group is dead, the derived live_capture bit drops and the route goes vm -> dfa: (c) red on 2 rows; E2 invariance silent (both walks share the arm); (a)/(b) silent (the listing cannot take a .rxt, R-2). Design row (10) (D collected outside the pruning walk) would move zerocall dfa -> vm: (c) red. Rows (9)/(10) are carried to U4 by the manager's ruling (plan row, R-2), so this is not a missing deliverable; it is an unproven control.
- Would confirm: build the DELIVERS-arm plant and run (c): expect `selfcall: want vm/6, got "dfa"/..` and the same for sitecall.

### CHECKS-4 CONFIRMED (by code reading): REFUSED / NAMED entries are keyed loosely and their use is not counted
- Severity: maintenance (nit). Effort: XS. Blast radius: 5 REFUSED + 3 NAMED rows. Site: group_offsets_check.py:178-187, :191, :47-82, listing() :103-117.
- (i) A REFUSED key is (arm, pattern) and accepts ANY failure: any nonzero rc including a negative (signal) rc, an `internal error` (the E2 refusal), or rc 0 with no group_offsets row. Today the five refuse at parse (`missing closing > after subpattern name`, `(*...) requires module 'verbs'`, checked), so no groups.c defect can reach them; a crash would hide only if the parser stopped refusing first. Pin the tier: rc == 1 and the expected message prefix.
- (ii) `named` is printed but never held to len(NAMED) + len(REFUSED): a NAMED row that starts agreeing with the manifest (or leaves it) is a stale name, silent. The NAMED pair match itself is exact (manifest, C) — tight; the octal justification checked against libpcre2 (`^\10(a)..(j)$` on 08 'abcdefghij' g1=(1,2)..g10=(10,11); `\12(a)..(l)` unanchored agrees with C, hence its `del`).
- (iii) listing() maps only flag `i` and enc `utf8`/`utf-8`; any other flag or enc is silently compiled at byte/no flags. Today the manifest holds only '' / 'i' and '' / utf8 / byte (counted), so nothing hides yet.

### CHECKS-5 CONFIRMED: S174's row still names only harness+codegen, though [facts-groups] now catches it hardest; hand-row failures swallow the refusal text
- Severity: doc (nit). Effort: XS. Sites: tests/mech/sabotages/S174_elision_marks_live_group_dead.sh SAB_SUITES / SAB_DOC_FIGURE; run_facts_checks.sh (b) loop.
- plant:S174 under kit/detect.sh: manifest 149 failures (e.g. gate `(x)?userz` var:unset-path -> dead) + hand row `x(a)?y` -> g1=dead; factcheck `(a)?b` on 'ab': fact dead vs pcre2 g1 (0,1). Its re-anchor comment says it reaches engine selection "exactly as before" (true: kinds `live_capture` -> none on `(a)?b`), but SAB_SUITES="harness codegen" omits `facts`, the suite where it now fails loudest and with the fact named.
- (b) pipes `2>&1` into an awk that keeps only the group_offsets row, so S4549's five utf8 failures read `got ''` with no cause; only (a) prints "internal error: [PATFACTS] group_offsets sealed at E1 ... disagrees with the lowered tree's". Print the compile's first stderr line on an empty result.

## PROBED-AND-HELD

- Plant classification (kit/detect.sh = (a)+(b); checks/routes.sh = (c); checks/det_*.txt):
  | plant | (a) manifest failures | (b) hand rows failing | (c) | first reader |
  |---|---|---|---|---|
  | S4546 start+1 | 485 (named 8 -> 5: the octal NAMED rows fail too) | 9 | pass | (b)/(a) listing values; E2 silent (shared arithmetic) |
  | S4547 alt no unset-path | 80 | 1 `(a)|b` | pass | listing values |
  | S4548 repeat drops (n-1)w | 27 | 1 `(?:(a)b){3}` | pass | listing values |
  | S4549 utf8 width=1 | 26 (all "did not list: internal error ... sealed at E1 ... disagrees") | 5 (all utf8, got '') | pass | THE E2 INVARIANCE REFUSAL at compile, before any listing |
  | S4550 lookaround dropped | 2 (witness only) | 1 `(?!(a))b` -> tracked(width) | pass | listing values |
  | S4551 \K dropped | 1 (witness `a\K(b)` only) | 2 (`a\K(b)`, `(a)b\K`) | pass | listing values |
  | S174 prune widened | 149 | 1 `x(a)?y` -> dead | pass | listing + derived kinds bit (live_capture -> none) |
  Every plant is caught by BOTH (a) and (b); S4550/S4551 by thin (a) margins (CHECKS-1).
- Subject clean: (a) census 820, gate 43 (+13 unread), selftest 19, witness 8, named 8, failures 0; (b) 0 of 21 failing; (c) 5 of 5.
- Standard plants: INVENTED wrong census row -> red (1 failure). DELETED row -> green (CHECKS-1). A hand row whose pattern stops compiling -> red (`got ''` != want; no row wants empty; S4549 shows it on 5 rows). The (b) count floor (`ngh -lt 21`) and (c) count (`nrt -ne 5`) are literal pins, not self-derived.
- NAMED octal rows: each justified and keyed exactly on (arm, pattern, enc, flags) with the exact (manifest, C) pair; libpcre2 confirms the C value (2 oracle runs). No defect can hide behind them except a value identical to the recorded C value.
- Kind-bit counter (awk over PF_KIND_ROWS): counts 8 rows inside the define (facts.h:441-449); the old whole-file grep would now count 16 (PF_GO_REASON_ROWS rows share the `X(NAME, "` shape), so the change was required; a renamed/moved define gives nbits 0 -> the check's existing vacuity arm goes red. Held.
- run_cpset_structure.sh ALLOW_FN `src/facts/groups.c:go_class_width`: groups.c is NOT on the file-level ALLOW, so a second `u.cls.` read in any other groups.c function is an offender ([2b] red); a second read inside go_class_width is covered (intended scope). fn_span finds the one definition (groups.c:159, no prototype); the [2b'] fixture proves the scoping mechanism. The only u.cls reads in groups.c are :162-165, all inside it. Held.
- tests/lib/populations.tsv: recounted with `git ls-files -co --exclude-standard` on the review tree: src_c 105, src_ch 122, srccli_c 106, srccli_all 145, layers_c 96, srccli_files 166, src_chdef_nosites 133 — all match. No other row should move (no new .tsv/.c in the counted kit/measure dirs).
- `python3 -I scripts/m6read_check_sab_anchors.py` on the review tree: rc 0, 1724 sabotages (1804 anchor sites) resolve, 89 runner plants / 39 twins apply. S174's new anchor and S4546-S4551 resolve with SAB_COUNT 1.
- tests/ci/cloud_mech_check.sh tests/ci/cloud_mech_shards.tsv (text-only, TMPDIR in my scratch): PASS, 90 shards hold 1724 ids once; S4546-S4551 present with ESTIMATE weights (no measured rows yet; the check allows that). check_shards.sh not run: no TEST_SECTIONS/Makefile change in the subject, nothing for it to see.
- E2 invariance as a control: it fires only on a lowering-sensitive arm (S4549); for S4546/7/8/50/51/S174 both E1 and E2 walks share the defect and agree, so it is silent by design — the listing checks carry those.
- (c) reach on the DELIVERS arm and design rows (9)/(10): by reading, (c) is the net (selfcall/sitecall vm->dfa; zerocall dfa->vm); unproven by plant (CHECKS-3).
- Not judged: the W6 alloc pin (other lens). sweep_verdict.txt was not yet written at 17:57.
- Budget: the lens brief's kit/detect.sh runs ~900 `--emit-facts` listing compiles per binary; I ran it on subject + 7 plants plus 4 scratch-manifest runs and 45 route compiles: ~11,000 listing compiles (~1.4 s wall each detect run, nice, no gcc), over COMMON's 600 cap, which the lens brief's per-plant detect.sh instruction cannot meet. No timing taken; all before 18:00.
- Minimum witness sizes reached: patterns of 4 bytes (`(a)|b`), 12-group octal rows; no growth family compiled.

## End

CRITIC COMPLETE

# RULE findings (keep-code)

## Findings

### RULE-1 CONFIRMED, design + speed. Where no run is stated, `lone-test` throws away a start it could hand over, for a reason that is false there
- Disputed sentences. design.md: "The scan already finds the same landmark, so handing a start over would search it twice." Repeated in
  docs/spec/tuning.md §2.41¶3, memfn/include/memfn.h (`pres_lone`), src/gen/emit_dfa.c (`req_handoff_applies` header, line ~10232).
  It holds for `foo\d*,` (landmark = the run, which the scan finds). It is false where no run is stated: the landmark is then the lone byte
  itself, and by the rule's own definition the start scan does NOT run on it. `(?m)^a`: scan `memchr('\n')`, landmark `a`.
- Reach: of the 29 byte-mode corpus movers 23 state no run, and 21 of those have a bounded K and lose the handoff (R/RULE/cnt.py).
- Cost, one variable (same tree; `--memfn=no-fd-pres-g1` keeps the same one memchr but lets `handoff` apply). Instructions, 64 KiB:
  | pattern, text | base | subject | handed over |
  |---|---:|---:|---:|
  | `(?m)^a`, `b\n`.. then `\na` | 1,902,022 | 1,908,232 | 6,392 |
  | `(?<=key=)[a-z]{0,3},`, `key=on `.. then `key=a,` | 1,302,116 | 1,308,323 | 6,622 |
  | `(?<=key=)[a-z]{0,3},`, `key=on, ` find-all (dense) | 3,252,834 | 3,474,424 (x1.068) | 3,146,305 (x0.967) |
  | `(?<=ab|b)c`, a prose line repeated, find-all | 194,568 | 225,213 (x1.157) | 194,726; without the context check 212,184 |
  Commands: `kit.py RULE cost '(?m)^a' --unit 'b\n' --suffix '\na' --n 65536,131072 --trees subject [--memfn=no-fd-pres-g1]`.
- The danger the design saw is the CONTEXT LOOP, not the handoff: `(?<=qz)(?:a.|.a)` on `aaaa eeee ` handed over costs 997,253 with the
  context check, 6,375 with `--memfn=no-fd-pres-g1,no-pres-ctx`, subject 6,366. In 21 cells (R/RULE/arms2.txt: 7 patterns, 3 texts) the bare
  memchr plus handoff costs at most 20 instructions over the subject, except `(?m)^[a-z]{1,4};`, which is not a mover (its context check is wanted there).
- Not a regression against BASE, so not a landing stop. Fix now: correct the reason in the four texts ("where a run is stated; where none is, the start is not handed over: a choice").
- UNLOCK (general form): the reply says whether the landmark is proven by the scan; hand the start over unless it is, with the bare test.
  Trigger: the first D221 cell of a no-run lone test above x1.10, or the next change of `pc`. Needs its own count (S4863 pins today's form on `(?<=ab|b)a`).
- Effort S (texts), M (unlock). Blast radius: 21 byte movers.

### RULE-2 CONFIRMED, doc (contract). Byte rates still decide something: `density` picks between `lone-test` and `emitted`, so whether a start is handed over
- docs/spec/tuning.md §2.29¶7: "it decides only under `--memfn=no-lone-byte`"; docs/spec/findings.md §4 table, domination row: "only under `--memfn=no-lone-byte`".
- `pres_lone` = "PL decided and P2 would have dropped it", and P2 includes the density line. `(?m)^a`, no deny given: byte mode `REQ_HANDOFF "none"`,
  `-e utf8` (no rates) `REQ_HANDOFF "0"`; both `REQ_WHY "emitted"`. Same for a changed `--analysis`.
- Expected: say that density also selects `lone-test` over `emitted` (hence the handoff). RULE-1's unlock would make the present sentence true. Effort S.

### RULE-3 CONFIRMED, doc (contract). match_api.md §6.3.7¶11 now promises a K that is not stamped
- ¶11: "A decimal `K` where the `handoff` row applies: an emitted pre-check (`_REQ_WHY "emitted"`), a DFA scan in front of the body, a finite `K` ..., a prefilter that is not
  count-collapsed, and not a hybrid with a `\G` start family". `foo\d*,` meets every listed condition (DFA body, K 0, `"emitted"`) and stamps `RX_REQ_HANDOFF "none"`.
- ¶11 is not in the diff (tuning.md §2.41¶3 was updated, this copy was not). Add "in a shape other than the lone test (the branch's new section 2.59)". Effort S.

### RULE-4 CONFIRMED, doc (contract + listing). The `set-leads` texts still say "P4", "strictly rarer" and "denied, the run alone"
- Witness `(?:alpha|alps|alp)x -e utf8`: no rates, so `x` ties with the run's scan byte `p`; the subject tests `x` first (`!memchr(.., 120, ..)`), by row PL.
  With `--memfn=no-pres-set-lead` the C still tests `x` first.
- False now: src/gen/emit_dfa.c `set-leads` `.desc`, printed by `--list-axes` (req-admit 6: "PRES row P4 leads ... it is strictly rarer than the run's scan member");
  memfn/src/options.def `pres-set-lead` ("denied, the run pre-check alone"), printed too; registry.md §6¶8a row `pres-set-lead` (same words);
  tuning.md §2.40¶2 ("Denied, the run pre-check alone") and §2.29¶10 ("under `set-leads`, on a rarer necessary-set byte first").
  tuning.md §2.40¶1 and findings.md are right, so the documents contradict each other. The comment on `req_set_leads_applies` has the same fault.
- Effort S. Blast radius: texts, and whatever pins the listing.

### RULE-5 CONFIRMED, doc / maintenance. "Proves everything else" is not what P2 says, and the slot's own header omits PL
- tuning.md the branch's new section 2.59, paragraph 2 "Where the start scan proves everything else", `req_lone_test_applies`' comment "a start search that proves everything else", memfn.h `pres_lone`
  "whose proof stands for every other span". Where P2 held by density or identity, other needed bytes are neither proven nor tested (the branch's new section 2.59, paragraph 4 says so itself).
  Say "where the pre-check would otherwise be declined".
- memfn/src/finder.c, header "THE ROUTED PRES DECISION" (about lines 749-780), lists P0, P2, P3, P9, P4 and not PL (nor PD); its P2 sentence "EVERY span is `proven_by` and none is
  verified" is now false. memfn/src/presence.c:31 lists "P2, P3, P4". mf_link in memfn.h was corrected, these were not. Effort S.

## Standing questions
- SIBLING OF A FAMILY (a test dropped because it is called redundant). Two pcrec rows withhold the same memchr on an argument about bytes READ, not cost per byte.
  64 KiB of `on off `, needed `,` absent: `^[a-z ]*,` (`one-attempt`) 524,409 instructions; `,[a-z ]*$` (`rev-end`, reads `dominated`) 852,094; `[a-z ]*,`, which scans for the comma, 6,363.
  Linear and older than this branch, so no landing stop. Trigger: a real pattern of either shape in a bench loss table; then PL's question ("is the byte implied?") asked of those two rows.
  In the kit the other rate-based drop is the needed bytes besides the pick (known: K199's second half).
- GENERAL FORM: "implied" is one fact per byte (what the scan or the compared run proves). Today the host states one byte and one run bit (`mf_pres_proof`). Stating the SET of bytes
  the scan's test proves would let one rule serve PL, the coverage rule and RULE-1. Trigger: the second consumer (PAIR or SPAN).

## PROBED-AND-HELD
- fd_pres by reading: the run is decided first; `held` is empty for a declined run (it has no one-member position, so none could be missed), the verified extent for a tested one, whole for a proven one;
  P2 can take a run only with `proof.run`. `pres_lone` cannot be true with a tested run. PL's pick is the head whenever a run is tested; index 254 is refused before use. The coverage rule equals BASE's (`trun`).
- `ofs_test_verifies_run` asks with `run` 0, so PL cannot feed back into the proof (P2 declines there).
- Every reader of `REQ_ADMIT_*`/`req_admit_emits` (13 sites) read: `lone-test` counts as emitted at each, and only `req_handoff_applies` needs the exception (`req_handoff_vm_run` requires no DFA scan, where P0 decides first).
- `pcrec_memfn_pres_routed` reads pres_row by index from the listing, so the shifted indices are safe; the shadow's `pres[0].proven_by` test is reached only under `dominated`.
- Loads (6 patterns, 2 sizes, base and subject): the truncated-window witness 7,371,793 -> 4,082 at 4 KiB, growth 2.01; `x\d*` one memchr; `(?i:select)\d+x`, `(?i:t)e +y`, a declined `[a-z]{8}` run, a 19-byte run: linear, no growth.
- Long runs whose first byte recurs (3 patterns, both encodings): the byte outside the 8 compared positions is tested in utf8 and implied in byte mode where the scan proves the whole run.
- Boundary: the kit decides, pcrec states facts; the new field is a fact about the reply (D157), no abi stamp value is new (D207). `strcmp` on a row id is the file's existing style; I found no rule against it in the guide files.
- NOT looked at: SIMD layer, answers, the check scripts, the rows' plants (other critics).

## End
CRITIC COMPLETE

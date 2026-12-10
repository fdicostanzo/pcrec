# CRITIC respelled — u3s1 (r195)

## Findings

### RESPELLED-1 (SUSPECTED, maintenance, effort small, blast radius one mech row): S1140's plant is byte-dead on every witness I could reach at SUBJECT
- Site: tests/mech/sabotages/S1140_cover_entry_row0.sh; src/gen/known.c:304 (cc_entry unseeded arm, row now spelled `pcrec_dfa_boundary_start(d)`; plant writes row 0 by hand, same text as BASE).
- Observed: planted compiler (plants/S1140) vs subject, emitted .c/.h/stderr compared under default, `--harness=product`, `--harness=kit-proof`, 29 patterns x 3 arms = 87 pairs (incl. the row's `\Zx`, `x\Z`, `(?<!xy)a`, `(?<!ab)c`, `^ab`, `(?m)^ab`, `\bab`, `\Gab`, ...): ZERO byte moves. `--emit-facts` `cover` section for `\Zx` is `unasked` on base, subject AND plant (RX_DFA_SCAN "empty"), so the row's REACH (`REACH-DECLINE`, satisfied by "unasked" just as well as by a real decline) does not prove cc_entry is asked. The plant (`kn_live(0)`, `s1u[PLAIN] != 0`) equals the clean test wherever s0 == s1u[PLAIN] == 0, i.e. every ordinary machine.
- Not attributable to the accessor move by what I can run (base `\Zx` is also `unasked`; the plant text's semantics are unchanged from BASE and the 4f05cdaf7 fix keeps the boundary term alone), but I had no BASE plant tree to prove S1140 was live at BASE. Confirm: build S1140 on the base tree and cmp on the same pool; if BASE also never moves, the row is a pre-existing dead plant, declared DETECTED only by an unseen kitproof cell. If BASE moved, the accessor respelling lost the reach.
- Suites listed: kitproof (not run by me; critics never run suites).

### RESPELLED-2 (CONFIRMED, maintenance, effort small, blast radius one mech row's witness): S3998's named lever witness does not move under the plant
- tests/mech/sabotages/S3998_landmark_row_empty.sh; its SAB_REACH_POP only counts the line `lever [a-z]+@(?<=ab@)x$ landmark-walk any` in tests/core/run_core_tests.sh (a count of text, not a reach).
- Repro: `kit/run.sh cmp subject plant:S3998 '[a-z]+@(?<=ab@)x$' --harness=product` -> IDENTICAL (RX_DFA_SCAN "rev-end" on both); the lever row's rule is "not landmark-walk", so it passes with the row emptied. A pattern that DOES move: `kit/run.sh cmp subject plant:S3998 '[a-z]+@(?<=ab@)x' --harness=product` -> RX_DFA_SCAN "unanchored" -> "landmark-walk" (answers equal, 0,5 = oracle): a SILENT-MOVE the core suite can see only through whatever other cell asks the landmark fact.
- Same on `base` vs `subject` for the unplanted compiler (IDENTICAL), and the decline site is read from the same call (src/gen/lmwalk.c:412, unchanged), so this is pre-existing not caused by SEED-FACT-ACCESSORS; the table-row respelling (`{ "landmark", 0,` + the `"cost"` witness column) is correct and the plant applies exactly once. Reported because r195 asks whether each respelled row still plants a decision that its witness sees.

### RESPELLED-3 (CONFIRMED, design/nit, effort small): the start-readers census pins accessor USE only where a row lists it, never accessor semantics
- tests/core/start_readers_check.py (2c) + start_readers.tsv. On copies under respelled/census/ (clean copy PASS x5; restored copy PASS):
  deleted `cc_entry` row -> FAIL; deleted `pcrec_dfa_needs_seed` row -> FAIL; invented `invented_fn` row -> FAIL; invented non-reading `pcrec_dfa_interior_seeded` row -> FAIL; known.c boundary term hand-spelled again -> FAIL; known.c needs_seed loop hand-spelled -> FAIL (2); emit_dfa.c gseed and S186-site hand copies -> FAIL (2 each); a second static definition of `pcrec_dfa_interior_seeded` in emit_dfa.c -> FAIL (2). All red as intended.
  Green where the census is silent by design: dropping `+pcrec_dfa_boundary_start` from cc_entry's row while the call stays (0 FAIL: only a listed call is required, an extra call is not red); the accessor BODY changed (`return d->s0 != d->s1u[1];` in src/ir/dfa.c): 0 FAIL (semantics belong to the mech plants S83/S3912 family, not the census); `interior_seeded` re-spelled as `needs_seed || seed_rows > 1` at emit_dfa.c:4979: 0 FAIL (composition of accessors is not a raw-field hand copy). Only `pcrec_dfa_interior_seeded` (one caller) has no sabotage row (grep tests/mech/sabotages: 0 files name it); the emit_dfa.c comment already declares that ("ships NO sabotage row"). No action required unless the owner wants the new accessor planted.

## PROBED-AND-HELD

- Plant apply: every row in my list has its `applied pair` line(s) in plants/<ID>/apply.log (exact-count apply of BEFORE/AFTER at SUBJECT), so no anchor is stale. I did NOT run scripts/m6read_check_sab_anchors.py (its --selftest/--plant-only modes build temp copies of the tracked tree via tempfile, outside my scratch mandate; the apply logs give the same fact).
- Caller counts: accessors read by the SAME sites as BASE's statics: needs_gseed 6 callers at BASE (emit_dfa.c 9719,10647,10653,10678,14785,16582) vs 6 at SUBJECT (9664,10592,10598,10623,14730,16527); needs_seed/start_from_context likewise unchanged in emit_dfa.c; known.c's hand loop (BASE 3 lines) is now `pcrec_dfa_needs_seed(d)` (one reader added to the accessor's population, cc_entry, the intended move). So S83 (now planted INSIDE the accessor, file src/ir/dfa.c) breaks the same 6 sites as at BASE and, by the same token, does not newly break known.c (it reads needs_seed/boundary_start, not needs_gseed).
- Classification vs subject on witnesses (answers via kit search vs oracle; flags as listed):
  - S83: SILENT-MOVE (`(?m)^ab` default: adds rx_gstart_seed_state, start dispatch; `ab+c` IDENTICAL); suite gstartidentity (a byte-identity sweep, sees it).
  - S186: SILENT-MOVE on `\bxy+z` (the two reseed lines deleted; `\bfoo(?:bar|baz)` IDENTICAL); suites harness+offsetskip (a false match needs the n-row subjects).
  - S219, S487, S490: SAME on their REACH patterns (`\bx*`, `\ba|c*`, `a+|b+`, `(?m)^(?:ab|\bcd)`, `\b(?:true|false|null)\b`), and all three rows declare SAB_EXPECT=UNDETECTED (their headers say so), so SAME is the declared answer.
  - S476: SILENT-MOVE (`(?:\Gab|x)(cat)\w{0,3}dog`: RX_REQ_HANDOFF "none" -> "1"), suite prechecks; EXPECT=DETECTED holds by the stamp.
  - S4412 (landing) and S4413 (pinned): SILENT-MOVE (RX_DFA_START "reverse-pass" -> "landing"/"pinned") on their REACH patterns; suite prodemit.
  - S3884 (reseed): SILENT-MOVE (`(?<=ab)c\b`, memchr-bounded -> handoff; answer plant `-` vs oracle 4,5: WRONG ANSWER, red in core's lever cells).
  - S3885 (window-reseed), S3886 (pinned), S3887 (landing), S3999 (rev-end + compile.c): LOUD (internal-error at compile; messages name the premise: dfa_form_derive reseed/NEXT, start_pinned_assert_routing P0, landing seeded/primed, prime_pool_emit); suite core.
  - S3888 (scan-head): SILENT-MOVE, answers equal (`(?<=ab)x{8}` 2,10 = oracle); S3890 (cover-entry): SILENT-MOVE and a WRONG ANSWER (`(?<!xy)a` on xya: plant 2,3, oracle N; same for `(?<!ab)c`); S3891 (cover-accept): WRONG ANSWER (`a(?=bc)b?` plant 1,4, oracle 1,3); S3997 (rev-end): SILENT-MOVE (RX_END_WINDOW "3" -> "none"); S3998: see RESPELLED-2.
  - No plant of mine became LOUD that was not LOUD before by construction: the LOUD ones sit on internal-error assertions that read the same accessor expressions as at BASE (emit_dfa.c:10592/10623 vs BASE 10647/10678, identical text modulo the pcrec_ prefix).
- REACH files: S219/S476/S487/S490/S4412/S4413 REACH commands name the unmoved patterns/stamps and still hold (same site texts); S1140's REACH is weak (RESPELLED-1); S3884..S3999 use SAB_REACH_POP (line-count probes, no site reach).
- Kit caveat noted, not a finding: `kit/run.sh search` strips a trailing newline from the subject (`$(printf %b ...)`), so witnesses whose subject ends in `\n` (S3997's `xxa\n`) answer `-` on every tree; do not read that as a pcrec bug.
- Pool size: about 520 pcrec compiles (23 patterns x plants + 87 S1140 pairs + 8 + facts runs); min witness length: `\bxy+z` (S186, 6 chars), `(?<!ab)c` (8), `a(?=bc)b?` (9).

## End
CRITIC COMPLETE

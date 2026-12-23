# Critic check, round revend r311

## Findings

CHECK-1 CONFIRMED (new in SUBJECT; maintenance; small fix) tests/codegen/scan_set_check.py state_writes: `is_stop(v)` counts as the dead test, but is_stop is true for dead. Mutant of subject emitted text for `(?:\W{0,2}\b\w)+` (dfa): delete only `if (rx0_forward_is_dead(forward_state)) break;` after `if (!..is_stop..) continue;` (same for reverse) -> checker says `ok 1 2 0 0 - 3`; expected bad (dead state then reaches the accept/edge code and next step). Deleting both lines is caught. Also the docstring's own rule admits it.
CHECK-2 CONFIRMED (new; maintenance) same function, blind forms (mutants of subject `[^a]..` / fwd artifact, all `ok`): (a) `} else {` arm is skipped even when the write is BEFORE the `if` (read of the state in the else arm passes); (b) a `while (1)` / `do {` loop: 0 writes counted, passes (only the total floor would notice); (c) a state variable whose name has `_` or a digit (`anchored_next_state = 65535`) is not matched; (d) `is_dead(v)` in a comment satisfies the test; (e) `v += 65535` unseen. Also `var.endswith('view_state')` is dead code (WRITE cannot match `x_view_state`). None occurs in today's emitted text (sampled).
CHECK-3 CONFIRMED (new; maintenance; one line) S5151 SAB_REACH is vacuous: it greps `break;   // dead: no match can continue`, which the generic path also emits: 3 lines on clean subject for `[^a]aa?$`, 3 lines for edge-free `ab+c --engine=dfa`, 2 on the S5151 plant. The probe holds even if no bounded dead-fall-through edge is emitted (the mutated site unreached). Expect e.g. a grep tied to the edge block (`scan_run_length == N` followed by break).

CHECK-4 SUSPECTED (new; maintenance; low) tests/anchored/run_anchored_dead_entry.sh run witnesses: REACH is `scan_run_length = 1` inside on__match, i.e. any bounded edge, not one whose fall-through is dead. Confirm by a pattern with a live-exit bounded edge passing the reach. The witnesses do stop reaching nothing today (plant S5151 gives DEAD in anchored_step on a{1,3}[^a] and a{0,3}[^a], subject ok). Old 3 witnesses unchanged.

## PROBED-AND-HELD

- S5151 harness arm: plain gcc -O1, no sanitizer, emulated search cells of dead_edge.rxt (90 blocks, 373 m/n cells, mg not run): plant 36 blocks / 97 cells fail, all crashes; subject 0.
- S5151 scanedge: checker says bad on rev, fwd, fwdacc, anchored, landmark, retry, a{1,3}[^a] artifacts (auto and dfa). S5152: bad on `(?<=[^a]a)a{1,2}$` with and without --engine=dfa (census uses no --engine); REACH grep holds on clean subject.
- Mutants caught: non-premultiplied -1 const; premultiplied const; dropped dead test after a plain step (anchored, premult and s<0); cast/named-const/seed-with-dead-cell/`?:` dead fallback without a test.
- Sample every 3rd of 6532 corpus patterns (2178): 0 checker bad; 0 artifacts with SCAN EDGE but no `_is_dead(` (older edge check's population unchanged); 3616 writes counted (x3 = ~10.8k, consistent with 10,444). Every `*state =` line in a loop not counted is a declaration or a view_state.
- Answer-line: only reader of scan_set_check.py is run_scan_edge_census.sh (grep); extra field `w` read correctly.

- p2gen/p2probe: the only new path is an empty match, which used to assert, so no existing generated file can change (by reading; BASE/SUBJECT probes not rebuilt). Probe `r` prefix collides with no caller (others pass `pos:hex`). dead_edge.rxt's 12 mg cells: pcrec _next count == file, 12/12. Latent: retry advances 1 byte (utf8 refused; a (*CRLF)-style pattern would not be refused and pcre2demo advances 2); no such input exists.
- Pins: nothing counts less. d3_census +1/+2/+1/+2 rows, none removed, matches floor deltas; rxtsource +1 file/+90 blocks/+385 lines = dead_edge (373 m/n + 12 mg), skip pins +385; startset s2 +49, s3 +1, -0; e5746f0bd is an ancestor of 4c642fe73 and src/lib/cli diff is empty; cloud shards: same ids plus exactly S5151, S5152, no dups. WRITE_FLOOR 5200 trips only on a wholesale loss (half of ~10.4k; one walk's writes vanishing passes).

## End
CRITIC COMPLETE

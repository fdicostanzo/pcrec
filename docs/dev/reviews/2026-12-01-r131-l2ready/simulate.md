# CRITIC SIMULATE: r131 l2ready

## Findings

### SIMULATE-1 — the L2 text gives AHEAD no `displaces`; with BACK's (the only one built) NO predicted mover moves on the default route, and `(?<=foo)bar(?=baz)` cannot reach `foobarbaz` at -3 by default under either choice
CONFIRMED (hand execution of `rb_top`, src/facts/req.c:1739-1758 at ad8297a11, + today's listing). Severity: design (census
expectations and a listing test row are wrong as written; a build lane will either STOP "no mover" or silently pick a
`displaces`). Effort: small (one declared cell + re-derived expectations). Blast radius: §14.4 L2 Census/Tests, D-4's table, D-13's L2 row.
- `RbTopRow` (req.c:1654-1666) has a MANDATORY `displaces` column (called unconditionally at :1752, with `&root->best`,
  not the running best). D-4's table and §14.4 L2 were written at REV 3.1 (before REV 3.4/3.5 added the column) and
  name no `displaces` for AHEAD. Three readings: (a) reuse `rb_top_back_displaces`; (b) always-true; (c) a new function.
- (a) BACK's function on a default compile (`fwd_reentry` = true: facts.c:259 reads OPTIONS, and a lookahead pattern's
  default compile is the VM hybrid, not `--engine=vm`): displaces only an EMPTY best with no bounded set landmark, or an
  UNBOUNDED best. Every predicted mover has a non-empty bounded best: `bar(?=baz)` best `bar`@0, `xyz(?=abc)` `xyz`@0,
  `[a-z]?[a-z]a(?=bc)` best `[a-z]a`@1 (n 2, sub-floor so ReqRun lists none, but the RbRun best is non-empty: the
  `best->n == 0` test reads the RbRun, not the floored fact). So under (a) NONE moves by default; they move only under
  `--engine=vm` / `-fno-req-handoff`. The census as written ("STOP if the MODEL predicts no mover") would see its
  default-stream predictions all fail.
- (b) is what the K >= 0 argument supports (see SIMULATE-2/PROBED: an AHEAD run's off is `rn_tail_off(...) >= 0`, its
  rg bytes depend on the match END, which the in-flight thread and the fresh match share; the BACK failure W-L17 came
  from bytes tied to the START). Under (b) the four predicted runs come out as the design says EXCEPT the fourth.
- `(?<=foo)bar(?=baz)` (BACK's `++ rg` clause): BACK's own `displaces` already refuses `foobar`@-3 by default TODAY:
  `kit/facts.sh '(?<=foo)bar(?=baz)'` -> `req_whole_run 626172`, `RX_REQ_RUN "626172@0"`, WHY `dominated`; with
  `--engine=vm` or `-fno-req-handoff` -> `666f6f626172`, K -3, WHY `emitted`. The clause does not change BACK's
  `displaces` inputs (best `bar`, bounded), so by default BACK stays refused and the run is AHEAD's `barbaz`@0 under (b)
  (unchanged `bar` under (a)); `foobarbaz` at -3, consumed [3,6) is reached ONLY under `--engine=vm`/`-fno-req-handoff`.
  §14.4 L2's census row ("`foobarbaz` at -3") and its Tests row ("listing `foobarbaz` at -3") are stale against REV
  3.4/3.5's pick rule and must be per-route (as §14.2's W-D2 row already is, REV 3.4).
- FIX SHAPE: D-4's table gains AHEAD's `displaces` cell explicitly (recommend (b) "always", argued from K >= 0 with the
  W-L17 mechanism named; or a K >= 0-keyed predicate shared with BACK's (3), i.e. "anything where the candidate's K >= 0
  keeps the re-entry"), and every L2 census/test expectation states its route.

### SIMULATE-2 — reading (b) "AHEAD always displaces" re-opens REV 3.4's EMIT-1 shape: an AHEAD candidate at UNBOUNDED K displaces a bounded K >= 0 landmark the forward re-entry keeps; and the built `displaces` signature cannot express the fix
SUSPECTED (speed; hand-executed, not measured). Effort: small-medium (a declared cell + a signature change). Blast radius: D-4 AHEAD
row, `RbTopRow.displaces` (req.c:1663-1664), §14.4 L2 census.
- AHEAD's candidate is `tail ++ rg` at `rn_tail_off(maxw, tail.n)`, UNBOUNDED wherever the root's maxw is; it carries more
  information than the tail, so `rn_cmp`'s first row (`rn_more_info`) can prefer it to a bounded consumed best.
  `qz\w*x(?=yz)`: today (`simulate/fx.sh`) run `qz`@0, `RX_REQ_HANDOFF "0"`, `RX_DFA_PREFILTER "handoff"` (the forward
  re-entry on the rare `qz`). Hand-executed: best `qz`@0 (16 bits) vs AHEAD `xyz`@UNBOUNDED (24 bits) -> under (b) the run
  becomes `xyz` at unbounded K: the `handoff` row has no move at unbounded K ([REQ-PAST-LAST]), so the artifact trades a
  K-0 re-entry for a presence stop: exactly the trade REV 3.4 measured at x10.3 for BACK (`(?<=qz)x?a:` handoff ->
  memchr) and ruled out with the `displaces` column. Same shape: `(?:a(?=b))+` (best `a`@0 sub-floor, landmark K 0
  today -> run `ab` at unbounded K under (b); its default route is the DFA `cover`, so a speed change shows only on the
  VM/hybrid streams). Under (a) both keep today's run (best bounded, clause (2) needs an unbounded best).
- So neither available reading is right: (a) blocks every predicted mover (SIMULATE-1), (b) admits this loss. The rule
  REV 3.4 states in words ("a K >= 0 run at a bounded offset is the one the re-entry keeps") generalises to: on
  `fwd_reentry`, a candidate displaces a bounded best only if the CANDIDATE's K is bounded (an AHEAD candidate at bounded
  K keeps the re-entry, see the soundness note in PROBED-AND-HELD), plus BACK's clauses (1)/(2).
- The built signature `displaces(w, best, set, lo, hi)` (req.c:1663) does NOT receive the candidate run or its offset, so
  "the candidate's K is bounded" cannot be written as a `displaces` cell without widening the column's signature (or
  smuggling `off` via `lo`/`hi`). The design must say which, since it is the column's first second user.
- CONFIRM BY: the L2 build's census listing every default-stream mover whose `req_landmark_maxoff` goes bounded ->
  unbounded, and REV 3.4's perf cells (absent/rare/common/decoy, `instructions:u`) on `qz\w*x(?=yz)`.

### SIMULATE-3 — §14.4 L2 owes REV 3.3's forward re-entry re-check and does not carry it; and AHEAD makes a population D-6 never names: K >= 0 runs with an EMPTY consumed extent (tail.n = 0)
CONFIRMED as a text gap (read: §14.4 L2 has only the one-line REV 3.3 note, no argument; D-6's empty-extent paragraph names
"a BACK run with `head.n = 0`" only). Severity: doc/design. Effort: small (one paragraph each). Blast radius: §14.4 L2, D-6.
- The re-check, as hand-derived here (offered for the text; it is why no answer moved in the emulations below): the
  forward scan's re-entry fires only where the DFA is in its START state with no accept pending. A thread begun before
  the scan position can be alive in the start state only if the machine has a byte-consuming cycle back into the start
  closure, i.e. the pattern's maxw is UNBOUNDED (W-L17's `\d*`). An AHEAD candidate's K is `rn_tail_off(maxw, tail.n)`
  (or 0 where `all`, maxw = head.n), so a BOUNDED AHEAD K implies a bounded maxw, and then no in-flight thread exists at
  the re-entry: the move to `c - K` can pass no match start (any match starting in [q, c-K) would put its run, whose
  rg bytes are in the subject by the lookahead, at an occurrence >= q and < c). At UNBOUNDED K there is no move
  ([REQ-PAST-LAST]). BACK failed because its K is bounded while maxw is not (K comes from the START side). AHEAD's rg
  bytes depend on the match END only, which an in-flight thread and a fresh match share. So the decline
  (`req_k_reentry_sound`, emit_dfa.c:9452) needs no AHEAD row; the text should say so with this argument, or the build
  lane will have to re-derive it.
- EMPTY extent at K >= 0: wherever the root's tail is empty, AHEAD's candidate has `[0, 0)`: `(?=abc)` (no run today ->
  `abc`@0), `a*(?=bc)` (none -> `bc`@unbounded), `[a-c]?(?=qz)` (none -> `qz` at K 1). And BACK's `++ rg` clause gives
  `(?<=foo)(?=bar)` `foo`@-3 -> `foobar`@-3, extent [3,3), on EVERY route (best empty and set empty, so BACK's clause (1)
  displaces by default too). D-6's rule (no run pick, `req_byte` to the set's pick, no pin) covers them as built
  (`pcrec_run_cons` + `pcrec_run_pin`'s empty loop, kset.c:372-375), but the text, the census's expected movers and the
  test list name none of them; they are the "WHY none -> emitted" movers L2 will actually show, ahead of the four listed.

### SIMULATE-4 — the BACK `++ rg` clause lands on a built line that computes the extent as `*hi = r.n`; written "as the text says" without touching it, `(?<=foo)bar(?=baz)` lists consumed [3,9), not [3,6)
SUSPECTED (implementation hazard at a cited site; read, not built). Severity: maintenance (answer-adjacent: the extent
feeds `req_byte`, whose invariant is "a member of `req_set`, consumed by every match"). Effort: trivial. Blast radius:
`rb_top_back` (req.c:1691-1698) and the AHEAD builder.
- Built: `RbRun r = rn_app(root->lg, root->head); ... *lo = root->lg.n; *hi = r.n;` (req.c:1693-1697), correct only while
  the candidate ends at the head. D-4's table states the extent `[lg.n, lg.n + head.n)` (clipped), but §14.4 L2's
  Feature line says only "the BACK row's `where all, lg ++ head ++ rg` clause; the pin reads the consumed extent
  (already, from L3)": nothing names the `hi` line, and the function's own comment ("`[lg.n, n)` after the join") is
  the spelling a build lane will extend. With `hi = r.n`, `(?<=foo)bar(?=baz)` under `--engine=vm` gets [3,9), so
  `pcrec_req_pick` (req.c:1840-1846) may pick `z` (rarest of the extent), a byte NOT in `req_set` (`97,98,114` today):
  `req_byte` leaves the set, breaking the "every value here stays a member of `req_set`" premise its readers rely on.
  The same trap for AHEAD: its extent is `[0, tail.n)`, never the candidate's `n`.
- FIX: the L2 Feature line names the `hi` computation for both rows (hi = lg.n + head.n clipped; AHEAD hi = tail.n /
  head.n clipped), and a plant on it (`hi = r.n`) is red on `(?<=foo)bar(?=baz) --engine=vm`'s listing (`req_byte` 98).

## PROBED-AND-HELD

**(a) TOP hand-executed with the AHEAD row added as written** (req.c:1739-1758 at ad8297a11; root runs derived by
hand from `rr_cat`/`rr_rep_split`/`rb_look_item`/`rb_ctx_item`, today's values from `kit/facts.sh`). Columns: new run @ K,
consumed extent, `req_byte`; under (b) = AHEAD displaces always; (a) = BACK's `displaces` reused, default route.
| pattern | today | AHEAD (b) | (a) default |
|---|---|---|---|
| `bar(?=baz)` | `bar`@0, WHY dominated | `barbaz`@0, [0,3), 98 | today |
| `xyz(?=abc)` | `xyz`@0, handoff K 0 | `xyzabc`@0, [0,3), 122 | today |
| `[a-z]?[a-z]a(?=bc)` | none, landmark `a` K 2 | `[a-z]abc`@1, [0,2), 97 (design's K 1 HOLDS) | today |
| `(?<=foo)bar(?=baz)` | `bar`@0 (BACK refused, SIMULATE-1); `--engine=vm` `foobar`@-3 | `barbaz`@0; vm: `foobarbaz`@-3 [3,6) | today; vm as (b) |
| `ab(?=b)` / `a(?=ab)` | `ab`@0 / none | `abb`@0 [0,2) / `aab`@0 [0,1) | today |
| `x(?=a\|b)` (CTX NEXT) | none | `x[ab]` 15 bits < floor 16: run stays none | same |
| `(?=abc)` / `a*(?=bc)` / `[a-c]?(?=qz)` | none | `abc`@0 / `bc`@unb / `qz`@1, all EXTENT EMPTY (SIMULATE-3) | same (best empty) |
| `(?=abc)abc`, `bar(?=baz)\|qux`, `a(?=b)c*` | — | root rg empty (CAT-R consumed it / ALT common head empty / right factor not `all`): no AHEAD | same |
| `a(?=b(?=c))` | none | item rg = body head `b` ++ body rg `c` (body `all`, covered): `abc`@0 [0,1) | today |
| `a(?=bc)b` | `ab` | CAT-EDGE leftover `c`: `abc`@0 [0,2) | today |
| `(?:a(?=b))+` | none, landmark K 0 | `ab`@UNBOUNDED [0,1) (SIMULATE-2) | today |
| `(a(?=bc))`, `x(?<=x(?=y))` | none | `abc`@0 [0,1); `xy`@0 [0,1) (lookbehind item's rg = body's) | today |
| `(?i)bar(?=baz)` | cube `bar`@0 | cube `barbaz`@0 [0,3) | today |
| `\bbar(?=baz)`, `bar(?=baz)$` | `bar`@0 | `barbaz`@0 (the `$` one never matches; harmless) | today |
| `(?<=foo)(?=bar)` | `foo`@-3 | `foobar`@-3, [3,3) every route | same |
| 30-byte literal`(?=XYZW)` | 30-byte run@0 | 32 kept (`..0123XY`, trunc), [0,30) | today |
| 32-byte literal`(?=XYZ)` / 36-byte`(?=XY)` | head@0 | candidate = stored bytes + trunc bit: loses `rn_content`/`rn_nearer` ties: NO move | same |
| `a(?=é)`, `é(?=ü)` `-e utf8` | none / `c3a9`@0 | `a c3 a9`@0 / `c3a9c3bc`@0 [0,2) | today |
| `q\d?bar(?=z)` (DFA route, CTX) | `bar`@2 handoff | `barz`@2 [0,3) | today |
Quantified lookaheads checked: `rb_rep_unit_val` drops guards at `m == 0` (`a(?=bc)?`, `xa(?=bc)*`, `{0}` carry no rg),
`rr_rep_split` takes rg from `gap . X^m` (the last copy): sound. `(*ACCEPT)` inside a lookahead is refused (`(*...)
requires module`), so the early-success body cannot reach a guard. A_CTX `NEXT` is produced only by positive `(?=C)`
(ctxnode.c:97), never by `(?!C)`, so no end-of-subject-admitting set becomes an rg byte.

**(b) answers, today's tree** (`simulate/today.sh`: default + `--engine=vm` compiled once each, every subject x every
start 0..n vs `kit/pcre2_oracle`): 27 patterns x 2 engines, 105,018 cells, 0 DIFF (UTF-8 cells starting inside a
character excluded: rc -7 is a harness artifact, the oracle runs without UTF). Pools: 250 random subjects of length
1..12 over each pattern's alphabet + crafted (match ends before the lookahead; lookahead bytes only past the match end;
every truncation of each crafted subject, i.e. truncated inside rg; overlapping occurrences `aaab`, `barbarbaz`,
`foobarbarbaz`, `xyzxyzabc`).

**(b) answers, AHEAD EMULATED** (`simulate/emu.py`: the emitted run/landmark finder replaced by the AHEAD run's least
occurrence >= pos, K edited where AHEAD changes it; sabotage control `r|b|a|z` at K 2 on `q\d?bar(?=baz)`: 23 DIFF, so the
harness sees a wrong run): forward-scan `handoff` re-entry on the VM hybrid: `q\d?bar(?=baz)` `barbaz`@2 (3,552 cells),
`\w\d?zq(?=jv)` `zqjv`@2 (2,174), `xyz(?=abc)` `xyzabc`@0 (2,309), `a.?b(?=cd)` landmark `b` K2 -> run `bcd` K2 (2,275),
`[a-z]?[a-z]a(?=bc)` landmark `a` K2 -> `[a-z]abc` K1 at BOTH the entry and re-entry moves (2,250); on the DFA route
`q\d?bar(?=z)` `barz`@2 (2,166), `q\d?bar(?=z|y)` `bar[yz]`@2 (2,142); `(?i)bar(?=baz)` cube run, both routes (4,064);
`a(?=bc)b` `abc` vm (1,835); VM attempt loop + re-entry: `bar(?=baz) --engine=vm` `barbaz` (2,285),
`(?<=foo)bar(?=baz) --engine=vm` `foobarbaz`@-3 (2,352), `(?<=foo)(?=bar)` `foobar`@-3 both routes (3,988); 30-byte
literal + `(?=XYZW)` 32-byte clipped run both routes (9,838); presence pre-check only: `a(?=ab)`, `x(?=a|b)`,
`a(?=b(?=c))`, `(a(?=bc))`, `x(?<=x(?=y))`, `a(?=bc|b)`, `a(?=é)` utf8 (12,746). ALL 0 DIFF (~56,000 emulated cells).
The run pin and walk_proves widening cannot claim an rg byte: the pin reads `pcrec_run_cons` (kset.c:304, :372) and
`walk_proves` refuses offsets >= `nwalk`, which stops before any match can end (emit_dfa.c:6950-6956), so a fixed-offset
run position past the consumed end is never proved. No answer change found; mechanism argued in SIMULATE-3.
One emulation was inconsistent and DISCARDED (36-byte literal: my spec used the tail at K 0, but the hand result is "no
move"; its 1 DIFF was my mis-specified run, not a finding).

MINIMUM WITNESS LENGTH reached: subjects of length 1 (every pool includes 1..12 random lengths and every prefix of each
crafted subject); starts 0..n inclusive. Compiles used: ~135 of 500.

CRITIC COMPLETE

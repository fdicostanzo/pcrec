# r255 memfn-lc0 (code) -- coordinator process log
- 20:25 freeze: SUBJECT a4485c62e (lane/lc0), BASE b35bbf85c (lane parent, kit branch tip), main 6c2473822.
  Rulings at freeze: decisions.md 2f218a41d, plan.md 22234cd43; requests.md at subject 75bb632b3.
- 20:27 review tree + BASE archive built (gcc-16, -j2, ~1 min each, 0 warnings both). Lane report removed from review tree copy.
- 20:28 trace pair (MF_TRACE+PCREC_CAND_TRACE) built: trs/, trb/.
- 20:28 MFTRACE/CANDTRACE witness compare: 10 patterns x 4 flag sets = 40 cases, 0 diffs (stdout, C, stderr).
- 20:29 coordinator sweeps launched (.coord/sweep.sh): 5 SUBJECT-vs-BASE arms, 3 TRIP-vs-BASE arms, plant S4651 vs SUBJECT (-fcomments).
- 20:29 plants: 9 rows the subject moves/adds (subject side) + 7 BASE-side old shapes; then all 42 rows anchored in a touched function (anchor_map).
  COORD-1 (setup): S687's plant no longer compiles at SUBJECT ('prefix' undeclared: its SAB_AFTER names a local that moved to ofs_fn_decide; anchor still matches, count 1). Not re-aimed by the subject; m6read_check_sab_anchors is clean on it (it checks anchors, not compiles).
- 20:33 G2 pres + win launched against the TRIP library (trip census over G2's generated sites).
- Suite lock worktrees/.mac-suite.lock taken: "owner crit-memfn-lc0".
- ~20:41-20:47 four critics launched in one message (ident opus, checks opus, readers sonnet, house sonnet); all
  returned in the launch turn (foreground-like), files complete, lanecheck DONE rc=0 for all four (re-run by coordinator).
  Durations: ident 6.1 min (279 compiles), checks 5.4 min (280), readers 3.0 min (0), house 1.7 min (0).
  No resends, no nudges, no blinding leaks noticed. Final replies undeliverable (expected); files are the delivery.
- checks filed one optional REQUEST.md (mech S687 S4651 S4650): NOT run; CHECK-1 rests on the plant build + the
  mech header's ANOMALY rule, S4650/S4651 verdicts on the coordinator's plants.
- Verification inline (no verifier agent): S3064 plant built both sides (SUBJECT fails ->len on by-value; BASE builds);
  whole-ledger plant syntax census .coord/synall.py: BASE 237/0 failing, SUBJECT 239/2 failing (S687, S3064);
  S4651 awk detector re-run on subject (pass) and plant (fail); quotes for READERS-1/3, HOUSE-1/4/6 re-read; fn_rungs
  read for F1's `nr` equivalence.
- G2 pres vs TRIP library GREEN; G2 win 2 failures (floor loops report 5 < 7) -> BASE run launched to compare.
- G2 trip census: only BACKBOUND (584) and BACKBOUND_FL (580) reaches; no RUNVIEW/MEMBERTERM/SETIDX_NEG/DECIDE_FAIL.

## Process observations
- The anchor map scoped the checks lens to rows anchored in touched functions; S3064 (anchored in an UNTOUCHED
  function, its AFTER reading the changed signature) was outside that population. Only ident (by grepping the changed
  declaration's name over tests) and the coordinator's whole-ledger compile census reached it. The skill's plant steps
  are all anchor-driven.
- Critics finished in 2-6 min with a prebuilt kit + plants + trip tree; the coordinator's setup (builds, 49 plants,
  sweeps) dominated wall time (~25 min), as intended.
- Critics never used REQUEST.md except once (optional); the coordinator did not have a SendMessage address to give
  critics (its own name is not known to it), so the file protocol was used.

## Proposed changes
1. Skill §3 step 2 (code mode), after the anchor-map sentence: "When the subject changes a DECLARATION (a return
   type, a signature, a struct field) or SPLITS/MOVES a function, the coordinator also runs a WHOLE-LEDGER plant
   COMPILE census at setup (apply every row whose edits lie in the changed directory, `gcc-16 -fsyntax-only` the edited
   file; the kit's 239 rows took about a minute): a plant's AFTER text is a reader of the old shape that no anchor map
   sees (r255: S3064 anchored in an untouched function, S687 anchored in moved code, both no longer compile)."
2. Check-adequacy lens text: add "For a row declared UNDETECTED whose only detector is a one-time unit gate, ask what
   standing check reads the invariant until the unit named to flip it, and whether that unit's check targets the same
   defect (r255 F4)."
3. COMMON template: a REQUEST.md file protocol for suite requests (the coordinator cannot give a SendMessage address).

## Framework notes
- A coordinator with a prebuilt tripwire tree (log-only trips at each population-claim site) answered "does any
  admitted input break the identity premise?" over corpus + G2 in one sweep, freeing the identity critic to read code;
  ident's PROBED-AND-HELD and the trip census agree. Fits any identity refactor whose equivalence rests on "today the
  composer refuses X".
- 21:04 all sweeps done: SUBJECT vs BASE 5 arms 0 movers; TRIP 3 arms 0 movers, 0 corpus trips (G2: BACKBOUND only); plant S4651 -fcomments red 771/2136/4; G2 win 2 fails identical at BASE.

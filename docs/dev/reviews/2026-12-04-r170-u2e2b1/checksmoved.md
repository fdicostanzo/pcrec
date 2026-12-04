# checksmoved findings — round u2e2b1 (r170)

## Findings

(started 2026-12-04: reading the 21 re-anchored row diffs)

### CHECKSMOVED-1 (CONFIRMED; severity maintenance, nit; effort 2 one-line row edits; blast radius 2 rows)
Two re-anchored plants now plant a SUPERSET of their old defect: the remodel added a sibling member to the anchored
line, and the new SAB_AFTER deletes it too.
- S3685 (tests/mech/sabotages/S3685_island_anchor_outcome_dropped.sh; src/opt/select_engine.c:540
  `return x ? 0u : ENGM_DFA;`). BASE plant dropped only the start-anchor exclusion; SUBJECT's `return ENGM_DFA;`
  also drops R10's NEW product exclusion (`island_excls[]` row 2, which S4006 owns). Repro:
  `HARN=1 kit/cc.sh plant:S3685 OUT '(*UCP)(?<=ab)\bc' -e utf8 --features all --harness=product` gives a different
  refusal ("... needs the character-stepped DFA, and a lookaround hosted as a checker product (its emitter is not
  built) ...") than subject ("... beside a word boundary over the Unicode word set is not supported yet ..."). The
  row's own witness still reds the same way on both shapes (`(*UCP)^\bfoo -e utf8`: internal error "a start anchor
  reached the character-stepped DFA past selection's `island` row" on plant:S3685 AND plant:BS3685).
- S3891 (src/ir/dfa.c:3928). BASE: `{DIST_ACCEPTS}` -> `{PRIMED}`. SUBJECT: `{DIST_ACCEPTS | TAGGED}` -> `{PRIMED}`,
  also dropping R7's `tagged` (cc_unmarked's moved hand test). Red still comes from the dist_accepts arm (core:
  "decline site cover-accept reads the wrong fact" on a(?=bc)b?, (?:a(?=a{0,3}b))*, a+(?=a?b) ... untagged
  machines; identical failing-pattern list on plant:BS3891).
Why it matters: a row that plants two defects goes red if EITHER witness survives, so a lost witness of the row's
named class is masked by the sibling's (learnings §3: controls sharing a source). Neither is masking today.
Narrower spellings: S3891 SAB_AFTER `DFACT_PRIMED | DFACT_TAGGED`; S3685 keep the product row, e.g.
`return x && e != &island_excls[0] ? 0u : ENGM_DFA;` (or plant `ix_start_anchor` returning NULL).

## PROBED-AND-HELD

(a) THE 21 RE-ANCHORED ROWS, each plant:S<ID> vs subject AND plant:BS<ID> vs base (about 300 runs, 4 plant builds).
Per-row verdict SUBJECT/BASE. LOUD = red on its witness. SAME = moves the same way as the old shape did.
- core rows, kit/core.sh on both plant trees (16 runs). All red on both shapes:
  S3840 (dr_dist_read -> false: dist_accepts 0 on a(?=bc)b?, a+(?=a?b) ...; failures on the base plant are a subset
  of the subject plant's, +5 from K174's run walk), S3889 (rev-end {p,r}->{p}: red where upcoming and not primed;
  the base plant also read primed where the row lacked it, R5 explains the different set, 24 base-only / 29
  subject-only lines), S3891 (see CHECKSMOVED-1), S3895 (4 lever rows + 2 R2 attempt-look; base 4), S3897
  (pcrec_look_is_product is exactly `dfa_host == LOOK_DFA_CHECKER` on an A_LOOK: same predicate; 0 base-only),
  S3898 (lever-off + R10 island + harness_levers dead lever; base 1), S3907 (pcrec_nfa_side_reach's fold equals
  the old inline max with -1 sticky, so the plant is the same; answers wrong vs libpcre2 on
  xa+(?=bc)|ya+(?=bb) 203/203 on BOTH shapes).
- S3952: in the kit's plant trees core is red ONLY through a start_readers_check.py traceback (the plant trees are
  not git checkouts: `git ls-files` exits 128) -- a kit artifact, not the row. Re-run on git-initialised copies of
  src/ + the check: plant:S3952 "PCREC_DSITE_PINNED x0" (the R7 DECL_INIT rule), plant:BS3952 "start_pinned_applies
  calls pcrec_dfa_site_declines 0 time(s)", unplanted subject rc 0. LOUD/LOUD. The deleted initializer leaves
  `.decline` zeroed = CDR_NONE (not RESEED/0), so the plant is "pinned asks no decline": the same defect.
  CAVEAT for every lens using kit/core.sh on plant trees: subtract the start_readers traceback lines.
- S1080 (memfnfinder): `x+y` under pcrec-harness with NO lever vs build/pcrec: DIFF (1 reach counter) on both
  plants, SAME on both clean trees.
- S126: `a(?=b+c)|ab --features all` RX_ENGINE dfa on both plants, vm on both clean trees (text-only rename).
- S3286/S3302/S3312 (code moved cli_parse -> lever_parse_span_head, byte-same logic): empty value rc 0 on
  S3286/BS3286 (refused rc 1 on clean); head-8 `_j = 8; for (` loop absent on S3302/BS3302/S3312/BS3312, present
  on clean.
- S3685: `(*UCP)^\bfoo -e utf8` internal error on both plants vs the anchor refusal on both clean trees. REACH
  literal now also a suffix of R10's ISLAND_PRODUCT_WHY; the reach pattern has no lookaround so it cannot hit that
  row (held).
- S615: `.*` delta identical on both shapes (3 loops lose `scan_position < subject_length`; subject==base clean).
- S72: `.*\b.* -fno-scan-edge` (the codegen rule's own fixture) +1 blind `match_start_position = rewind_position;`
  on both shapes; 0 movement on the 36 wordb_basic/wordb_empty_compose patterns on either shape (the site needs
  scan-edge off, as the codegen rule says).
- S73: 27 of 36 wordb patterns move on BOTH shapes, same 27; deltas byte-identical where subject==base.
- S768: `^\w+$` segfaults (rc 139) on both plants; REACH holds on subject (RX_DFA_SCAN "attempt").
- S881 `\s*?$` / S887 `(?:\Bx\n|x)$`: plant deltas byte-identical on both shapes (8 / 4 diff lines); REACH
  holds on both clean trees. Both value kinds' cell rule is `(int)v->accept`, so S887's raw `.accept` OR equals
  the kind's cell: same meaning.
- S3953: --list-axes loses `harness-only:` on both plants, same line.
- REACH_POP counts on subject all meet their floors (S3840 1/1, S3889/91/97 65/40, S3898 1, S3907 1, S3952 1+1,
  S3953 1; S3895's row text present at line 452).
(b) ROWS NOT RE-ANCHORED. 126 row-anchors sit in a top-level block this subject changed (string/comment-stripped
brace scan, scripts in $R/checksmoved/scripts/). Enclosing function of every anchor in a touched file, BASE vs
SUBJECT: only S3321 moved function with the same text (cli_parse -> lever_parse_span_head, byte-same check: held);
the decline_rows rows are the same table. Reasoned held: S218/S219/S220 (start_pinned_applies' P1/P2/P3 untouched;
the decline left for the column), S1825 (dfa_dir_landmark posv string untouched by R9), S3843/S3908 (prime_walk_body
lines R4 did not touch), S889 (R5's erasure test precedes the anchored build: an overflow witness carries no
erasure), S40, S3884/85/87/88/90 (singleton masks: same meaning under R5 sets).
Built and run (4 of 6 builds): S284 (R7 moved the reseed decline OFF `.reseeds` onto CAND_DECLINE_RESEED, so the
subject plant no longer also drops the run rows' reseed decline the base plant dropped; the row never claimed it):
internal error "window family's reply sets RE-SEED ... `run-pinned` does not re-seed" on a\K/user,
\bat /user[0-9]{2,50}x, (foo\B); clean rc 0: LOUD. S3886 (pinned row reads resolves, read via the R7 column):
core 116 real FAIL lines "decline site pinned reads the wrong fact": LOUD. S3896 (product-unemitted opened; R3's
product-emit lever now precedes the anchor): core lever rows answer dfa, want product (4): LOUD. S769 (rev-end
predicate after the decline moved to the column): `(\d+)$` artifact moves (153 diff lines) vs clean: reaches.
Witness lengths: core/product_check generated subjects (its own alphabets, up to its case maxima); emitted-text
probes are length-free.

## End

CRITIC COMPLETE

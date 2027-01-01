# CONTRACT

## Findings

### CONTRACT-1 — "up to 1.27 times today's cycles on natural text" is not what the cited file shows (comment + tuning §2.67¶2)
CONFIRMED. Severity: doc. Effort: S (one clause, two sites). Blast radius: the owner's comment (memfn/src/window_find.c
wf_loop_define, the "up to 1.27 ... (R-67's night, docs/dev/lanes/r67time_result/cells.tsv)" clause) and tuning.md §2.67¶2
(same figure, same citation); walk_bound.md §6.1 carries it too (design text, already ruled; the build copied it word for word).
- Repro: cells.tsv's figure per R-67's rule (walk_bound.md App. A "Placements, rounds, figure": per placement the lowest round,
  then the mean of the four), N over O, natural texts (`prose log source records`): the maximum is 1.533 (g0075 log); 20 natural
  cells are above 1.27 (g0075, g0088, g0109, g0074, g0085, g0070; script: mean of the 4 placement columns, N/O, rank).
  1.27 is the maximum over the 13 LOSER cells at one and two compares only (g0018 prose 1.266, g0023 prose 1.266, g0034 log
  1.262), i.e. r69why's subset, whose night figures are cause.md's RESULTS table column "N/O now (night)".
- Why it matters: the comment says "that form ... up to 1.27 times" and points at cells.tsv. R-67's first form at the night was
  the bound folded AND the bit test at 3-4 compares; the cells above 1.27 are the bit-test cells (r67time_result/README.md's
  second table), so the true statement is "up to 1.27 on the 13 chain cells r69why read". A maintainer who opens cells.tsv to
  check the number finds 1.53 and cannot tell which cells the note means; the one number the owner's note quotes as the
  consequence is not reproducible from its citation.
- Fix shape: cite cause.md's RESULTS table (the night column) for 1.27, or say "on the 13 cells at one and two compares" next to
  cells.tsv. Same edit in tuning.md §2.67¶2 (where "on the 13 cells that lost" is already said, but of the mend, not of the 1.27).
- The comment's other figure, "0.15 to 1.84 more wrong branch guesses a stop", DOES match: cause.md RESULTS, N minus O misses a
  stop over the 13 cells: least 0.15 (g0018 source 0.88-0.73), most 1.84 (g0034 log 2.81-0.97).

### CONTRACT-2 — tuning §2.67¶3's cost "649 to 718 bytes ... grows with the chosen position's byte set only" is a census range, not the cost; sites the rule covers cost more, and d and RAISE add bytes
CONFIRMED. Severity: doc (size contract). Effort: S. Blast radius: tuning.md §2.67¶3 only (the size a caller reads before a cap).
- Repro (subject build/pcrec, `-p rx --features all --no-captures`, default minus `--memfn=no-walk-loop`, bytes of rx.c):
  `[a-z][QXZ][a-z][a-z]` (the shape check's OWN added witness, d = 1, w = 3, 3 compares) = 723; `[a-z][QXZ_][a-z][a-z]`
  (d = 1, 4 compares, inside ¶1's rule: one to four compares, d >= 0) = 744. Both above "718". The census itself reproduces:
  123 rows of R-67's 365 (every d > 0 row, every 4-compare row, every 3-compare bit row; u2time_pop args, r67_census's
  flags; 246 compiles) give 687..718, median 709 (script CONTRACT/scripts/sizes.py, output CONTRACT/w/sizes.txt), so the
  lane's figure is right FOR THE CENSUS — R-67's census has no d > 0 site above 2 compares (census_movers.tsv: 9 d > 0 rows,
  all band 2).
- "it grows with the chosen position's byte set only, never with the window's width": the d > 0 LIM adds bytes by itself
  (2 compares: `\d{8}` d = 0 675 bytes vs the nine d > 0 two-compare rows 704 each), and RAISE's START clamp adds ~36
  (r67loop1_report.md). Those depend on the position's offset and the window's lower reach, not on the byte set.
- Fix shape: say the range is the census's and give the rule (about 650 + ~14 a compare + ~29 at d > 0 + ~36 at a RAISE site),
  or widen to a bound that covers ¶1's population (d > 0 with 4 compares).

### CONTRACT-3 — walk_bound.md §6.5's "a later compiler owes a timing" is carried by none of the three places §6.5 names
CONFIRMED (by reading). Severity: doc. Effort: S (one clause in three places). Blast radius: the comment in wf_loop_define,
wrap_shape_check.py's walk-loop header ("THE LIMIT: ..."), tuning.md §2.67¶2.
- §6.5 (heading "said in the comment, the check, the spec"): the checks "cannot see a gcc that folds the bound itself, lays the
  loop out otherwise, or a new Zen predictor: §4.3's listing is a one-time reading ... and a later compiler owes a timing".
- What landed: the comment and the check header say "they read OUR TEXT, not what a later compiler does with it; a gcc that folds
  the test itself turns nothing red (... §4.3, only reads it once)"; §2.67¶2 says "read the text, not what a later compiler makes
  of it". The owed-timing sentence everywhere (comment, §2.67¶2, §2.66¶2, pffind.c) is triggered only by "a change to its loops,
  their bounds, the hint, the #if or the macro" — a change of OUR text. No landed sentence says a compiler upgrade (gcc past
  15.2, or another x86 core) owes a new timing, which is the one situation the LIMIT exists to flag.
- The request's own LIMIT ("the check reads our text, not what a later compiler does with it") IS met word for word; this is the
  design's §6.5 addition, lost at the build (§6.1's comment text did not carry it either, so the design is internally
  inconsistent and the build followed §6.1).
- Fix shape: append "; a later compiler owes a timing" (note form) / "a new compiler owes one too" (spec form) in the three
  places, or rule §6.5's clause out.

## PROBED-AND-HELD

- Owner's comment vs walk_bound.md §6.1: word for word equal (token diff) except "tuning.md, the section R-69 adds" -> "tuning.md
  §2.67" (the build taking the number, as §5.2 says). Owner quote "Add notes around that loop code if it passes so it doesn't get
  edited away in the future" equals R/R69_request.md's byte for byte. Request's NEED items all present: looks redundant/is not
  ("looks like a compare saved a stop. It is not"), what goes wrong (0.15 to 1.84 wrong guesses a stop, Zen 4, equal
  instructions a byte), new timing owed, evidence location, the LIMIT. The evidence is cited as "lane r69why,
  .../r69why_evidence/cause.md" rather than the request's "lane r69why's report" — as §6.1 ruled; r69why_report.md is in the tree.
- Every path the comment cites resolves at the SUBJECT: tuning.md §2.67, r69why_evidence/cause.md with heading "The cause, as
  checked" (line 128), r67time_result/cells.tsv, tests/memfn/wrap_shape_check.py walk-loop form, S6075
  (tests/mech/sabotages/S6075_walk_loop_bound_folded.sh), walk_bound.md §4.3. r69time_result/README.md does not exist — staged:
  §12 unit T names it as the file the timing writes.
- Figures: 0.15..1.84 = cause.md RESULTS N-O over 13 cells (min g0018 source, max g0034 log). "equal instructions a byte": hot
  loop the same 7 instructions in O and N on all five losers (cause.md x86 read). 1.27: see CONTRACT-1.
- Shared sentences (§6.5/§6.6): note form in window_find.c and pffind.c (pffind spells `#if` in backticks, window_find.c bare,
  as §6.1's text does — cosmetic); spec form in §2.67¶2 and §2.66¶2 (anchor s2-66-p2 kept); check header's LIMIT equals the
  comment's. run_landmark_walk.sh §5's LIMIT unchanged (R-72's, §6.6 discharge).
- Deny restores BASE: `\d{8}`, `[a-z][QXZ][a-z][a-z]` (default layer) and `\d{8}` at armv8-a and x86-64-v3: subject
  `--memfn=no-walk-loop` == BASE default except the two abi digit sites (header line, `.abi =`). Spec says "bytes of the build
  before" without the abi caveat (abi_changelog has it) — the same wording R-72's §2.66¶3 landed with; not filed.
- PLACE CLAUSE: at armv8-a and x86-64-v3 (`\d{8}`) the `#undef RX_MF1_WL` + one-arm define stand directly after the WL
  `#endif`, the define byte-identical to the `#else` line; WV pair (bracket B) stays before WT. SIMD_GUARDED_BYTES 2509 =
  on-minus-off 2521 less the two stamp values' 12: the pair is counted guarded, as limits.md §8.3¶1 says. Matches
  match_api §6.3.10¶15, tuning §2.43¶4, §2.67¶1a, abi_changelog.
- Gcc arm text vs §2.67¶1 / registry row: LIM `S + N` at d = 0, `S + (N > d ? N - d : 0)` at d > 0; stop `*P` / `P[d]`; bound
  `C < N` at w = 0 (`[ab]|[cd]`), `C + 2 < N` at w = d = 2 (`[a-z]{2}[A-Z]`): written at w = d as the comment says.
- Registry/--list-axes: walk-loop row present, deny, any, scalar; doc string names no compiler; `--list-cpu-targets` names no
  compiler (cli §2.4¶1/§2.16¶1 new sentences hold; the gcc words in --list-axes are pcrec's part-layout/wrapper rows, outside the
  sentence's scope); memfn section 27 rows = registry §6¶8b floor 27; scalar list names walk-loop.
- §2.43¶3c: the one added sentence (walk-loop among scalar rows) as §5.2 says; §2.43¶4 PLACE CLAUSE clause added; TOC line added.
- abi ritual: readers of the number at BASE (git grep abi-context 124 over the tree minus history/lanes/reviews) = emit_dfa.c
  PCREC_ARTIFACT_ABI, run_codegen_tests.sh ABI_EXPECT, match_api guard sample (3 lines), stamp table row 1, §6¶17,
  S693 anchors, abi_changelog; plus tuning §2.67¶5 (new). All moved to 126 in 2449bb2f3 and in no other commit of the range
  (git log per file; -G over the tree finds only 2449bb2f3, the design and the denied report). tuning §2.66¶3's "abi 124 (R-72)"
  is R-72's historical bump, correctly unmoved. R-67's "no abi event" sentence not carried (§5.3). limits_check EMITTED_BYTES
  cite no digit and the digit width is unchanged. NOT MOVED: run_recursion_identity.sh FILEPIN/ABASEPIN (still "abi 124",
  8972998f1) — the Linux-sha pins R-6 makes OWED; whether the OWED line names the exact command lives only in the denylisted
  report, so this lens did not verify it. (Disclosure: `git show 2449bb2f3` printed that commit's body, which says the pins are
  OWED; nothing else was read from log bodies.)
- R-7's rev 3.1 note in §2.3 present, 5 lines, the only walk_bound.md edit after rev 3 (diff b100ce22b..SUBJECT). R-6: the one
  abi commit holds every reader. R-8 (b) evidence vecans/ exists (not re-run).
- §2.67¶3 census figure reproduced on 123 of the 365 rows (687..718, median 709): the lane's range is right for the census
  (CONTRACT-2 is about scope, not the arithmetic).
- Budget: compiles used 6+246+2+6+2+4+1+2 = 269 of 800 (sizes sweep 123 rows x 2 arms = 246); C builds 0.

## End

CRITIC COMPLETE

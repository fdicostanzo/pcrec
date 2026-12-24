# r335 charstart code round (one critic)
subject a00fbdb91, base 8a9ebf437; compilers built from git archive in new/ and base/.
Blinding note: one history line of charstart_report.md was seen through a diff of docs/dev/history; its text only names the fix.

## CS-1 (check adequacy, CONFIRMED) "a new row without a witness is red" holds only for LISTED rows; both fixed bugs were in unlisted ones
Repro: plant.py r1 / r2 (pl/). r1 adds a never-taken row `memchr-zz` with a `.list` entry to the prefilter table: red ("row prefilter:memchr-zz has no witness here"). r2 adds the same row beside `pred-memchr` on the attempt route, as `pred-memchr` itself is written (no `.list`): section 7 rc 0, 0 bad.
K242's row (`pred-memchr`) and K245's form (`char-step`) are both unlisted; start_moves.py holds them in the hand list UNLISTED.
Expected by known_issues.md K242 ("a new row without one is red") and the module header ("every row --list-axes lists") - the first over-claims, the second is right.
## CS-2 (check adequacy) the split (compound) controller's start move has no witness
Repro: plant s6 (`lower = search_from + 1` for `next_pos`): section 7 rc 0. Whether an answer can move is measured below.
CS-1 proposed: DOC (cheap form: known_issues.md K242 and the header of run_startbnd_diff.sh section 7 say "a new LISTED row"), or PLAN: give `pred-memchr` and `char-step` a listing, or have the check count the stamp values, so the hand list goes away.
CS-2 result: over 77 split patterns the plant could not be made to move an answer (60 patterns of the split pool run with the plant, 0 differences). Every split artifact seen was end-anchored, where a start inside a character can hold no empty match. Not a proof for a future split client. Proposed: NOTED (add one split witness, a stamp value `compound`, when a second client of the combinator lands).

## CS-3 (DOC, CONFIRMED) run_startbnd_diff.sh: the header paragraph for section 7 is written twice, word for word
Repro: `git diff 8a9ebf437 a00fbdb91 -- tests/utf8/run_startbnd_diff.sh`, first hunk. Proposed: FIX-NOW (delete one copy).

## CS-4 (DOC, CONFIRMED, older than the branch) match_api.md 9.5 p1 is false for \K, and the changed sentence keeps it
Text: "A reported match span never begins inside a character, on any subject."
Repro: -e utf8, `a\K` over 61 a9 from 0: (1,1), byte 1 is a stray continuation byte. Base, new, DFA, VM, all guards; `[^\n]+\K`, `\w\K|(?m)^[^a]\K` too. libpcre2 (UTF | MATCH_INVALID_UTF) also answers (1,1), so the ANSWER is right and the sentence is wrong. The attempt began at 0, a character start.
It is an act that moves a reported start, and neither the check nor its --fuzz pool has a \K pattern; R1 as written would call it red.
Proposed: FIX-NOW as one clause in 9.5 p1 ("but for \K, which reports where the path crossed it"); no code change.

## CS-5 (DOC nit) match_api.md 9.2 p7, "reads the bytes left of the cut character as stray bytes"
Reads as "the bytes to the left of" it. Meant: what remains of it from the caller's position on. The behaviour itself was checked (below) and is as meant. Proposed: DOC.

# Acts that move or recover a start (own reading), and what makes each a character start at or after the caller's
- entry guard / align / offset-0 seek (all bodies, both engines): refuse, round up, seek (K50, D133, K73).
- unanchored forward scan and its skips (prefilter rows): the start-class gate node in the NFA when nullable; else the first consumed byte is a lead. Reverse walks by byte: bound tested at each byte.
- char-step (island) reverse walk: isl_back_floor under -fno-startpos-guard; otherwise search_from is a character start.
- attempt loop: step and newline jump, both above the one test now; offset-0 skip after it. The jump reads subject[start - 1] with 0 < start <= n; nothing between the loop head and the test reads subject[start]. \G compares start with search_from after the test, unchanged.
- VM retry: the encoding's advance, then handoff re-entry (rounded up), then start-set seek (lead bytes; non-nullable only); hybrid re-seed takes the DFA's start.
- required-byte/run handoff: rounded up when it moved. End-window clamp: declined for any encoding with start_cls (facts/endwin.c), so no unrounded move under utf8.
- split controller: next_pos. Iterator, next_n, substitution (through the iterator): next_pos from the end, retry anchored at the empty match.
- \K: see CS-4.

# Probed and held
- Own differential (fz/drv.c: 7 artifacts per pattern: new default / none / align, new VM default / none, base default / none; every text of up to 3 of 9 tokens incl. strays, cut leads, 3 and 4 byte characters, from every byte position, plus 1500 random texts of up to 44 tokens; search, match, match_caps, next, next_n): 1,610 patterns ran outside the \K pool (split 387, step2 343, general 389, caret 377, step 114), about 2.5e9 calls. Differences: only the intended moves against base, all on ill-formed text or from inside a character. On well-formed text from a boundary: 0 against base, 0 against libpcre2; DFA = VM 0 differences.
- Character-stepped form, 457 patterns: equal to the same search with the cut character's lead replaced by FF, from every inside position, several cut characters and last byte included. Limit: no second engine exists for a Unicode word boundary (the VM refuses it), so this control is the same artifact on another text.
- The differential can fail: run on base (NEW=base, 40 patterns) 17 patterns report a start before the caller's or inside a character.
- ASan + UBSan, exact-size heap texts: 71 patterns, 0 reports.
- The 16 new rows of k73_startskip.rxt: 16 agree with libpcre2 and new; 16 red on base.
- Section 7 on the subject: 43 of 43, 0 bad, about 5 s. S5294, S5295, S5296 each red. All six rules seen red over the plants. Own plants: iterator step by one byte red (R5); a second jump below the test red (R1, R2, R5, R6); split controller step not red (CS-2). Row plants: listed red, unlisted not (CS-1).
- Speed (perf instructions:u, 1 MB, find-all plus one search, 6 texts x 8 patterns): attempt loop from -16% to +2.4% (+2.4% on all-newline text with no match, `(?m)^(?=q)`); text of multi-byte characters equal; default char-step artifacts and `(?m)^|\B` byte-identical; char-step under -fno-startpos-guard at most +1.0%.
Not run: make test, mech, test-codegen (CHECK-19: the launcher runs test-codegen before landing). -futf-check combinations not probed.

# Verdict
No wrong answer found in the two fixes. IT MAY LAND, with CS-3 and CS-4 (text only) first.
CRITIC COMPLETE

## Rulings (main, 2026-12-24)

- CS-3, CS-4, CS-5: FIXED by main on the branch (text only).
- CS-1: DOC, fixed: the check's header, the module header and K242 say "a listed row", and that both bugs were in unlisted ones. Listing `pred-memchr` and `char-step` would change what `--list-axes` prints; it waits for the next change of that table.
- CS-2: NOTED: a split witness is due when a second client of the split controller lands.
- No second round. Main runs test-codegen at the landing.

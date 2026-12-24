# r338: reading libraries, includes and samples; caller text in refusals (critic round inputfix-code)

STATUS: RULED by main, 2026-12-24 (last section).

**Subject.** lane/inputfix, code at 80d322122, BASE 6cbedcd2e; the later tip 8b259a33f merges main and changes no file under src/, cli/, analyze/ or tests/ except the shard table. Claims K246, K247, K239, K240 fixed.
**Freeze.** Main moved from 046d39707 to f61ea30f1 during the round, in documents only; the lane tip merges into it without a conflict.
**Verdict.** The four recorded repros are fixed, and no critic got code past a pin or the gate through the new reading (20 layouts). The subject may land after the FIX-NOW items (three corrections of the record and the spec, F8 to F10, and seven small test repairs, F11 to F17). The round's largest find is older than the branch: a wrong pin on a broken include is accepted (F1).

## Lenses

| lens | model | question | why chosen | raised |
|---|---|---|---|---|
| adversary (with contract, complexity) | opus | what can an untrusted library, include or directory layout make the new reading do? | trust boundary, a walk the user sizes | 6 |
| general form (with house rules, standing questions) | sonnet | where else does each defect still occur? | four bug fixes | 7 |
| check adequacy | opus | what wrong code passes each new check? | 7 sabotage rows added or moved | 8 |

"Verified" = the coordinator ran it again on BASE and SUBJECT, or opened the quoted lines. "Critic only" = not repeated.

## A. Found, not caused by the branch

**F1. A wrong pin on an `include` line is accepted when the included file does not parse.** (GENERAL-2) Verified, wider than the critic said.
`include "frag.rxt" sha256 000..0`, frag.rxt = one good block: refused, pin mismatch. Add a line `bogus` to frag.rxt: exit 0, on BASE and SUBJECT, both for a library's include and for the ENTRY's own.
`reach_includes` gives a failed fragment's edge no digest, and `reach_verify` passes an edge with no digest (src/parse/rxt_source.c). rxt_format.md 1.1.1 par. 2 says a pin is verified whenever the file is read for a build. That the broken fragment itself does not stop the build is documented (1.1 `include` row); that its pin is skipped is not. No code gets in this way: a failed fragment gives none.
Class: K246's, a failure left to someone who never looks. **PROPOSED: BUG, a new K entry, next fix lane;** shape: a pinned edge with no digest refuses, or the digest is kept when the parse fails.

**F2. An output name holding the placeholder's bytes gives an artifact that does not compile.** (GENERAL-1) Verified, BASE the same.
`-p myfn -o $'\x01qx.c'` writes `\x01qx.h` and `#include "myfnx.h"`. This is K240's class (caller text through the prefix pass), and K240's "no artifact is affected" is wrong. **PROPOSED: BUG, a new K entry;** K240's sentence corrected now (F8).

**F3. Listings to a full disk exit 0.** (GENERAL-6) Verified for `--help`, `--version`, `--list-source`; critic only for `--list-axes`, `--list-limits`, `--emit-facts`, `pcrec-analyze --check`. K239's class on the write side. The analyzer's `output_done` is the form to share. **PROPOSED: BUG, a new K entry.**

**F4. A library's own text reaches the terminal raw.** (ADVERSARY-4) Verified. `lib "<CR>pcrec: ok<ESC>[K"` in a library overwrites the refusal's location on screen. The two new refusals open one more way; a library's parse error already did it on BASE (critic only). **PROPOSED: BUG, a new K entry;** shape: escape where `rxt_fail` composes or `cli_err` prints, as code-header echoes do.

**F5. The path that is opened still grows with each `lib` line.** (ADVERSARY-1) Verified.
A chain of 800 libraries, each naming `../d<i+1>/x.rxt`: BASE exit 0 (it dropped the libraries past about 525 silently); SUBJECT refuses a file that exists as "no readable file", because the spelling passes the system's path limit. Honest but false, and new as a refusal. At 40 levels a truly missing file is refused with neither its name nor its line: the message holds 256 bytes. **PROPOSED: BUG, a new K entry, low;** shape: resolve a library's lines beside the real directory and keep the spelling for messages. The same change removes a factor of F6.

**F6. Cost of the walk.** (ADVERSARY-2) Partly verified. Links that name each other: 50 links 0.33 s, 100 links 2.38 s (coordinator; the critic's 200 took 20.5 s), between square and cube. BASE does not finish on 2 such links (critic only; SUBJECT under 0.01 s), so the branch is a large gain here. Flat layout: same growth as BASE, 1.4 to 1.5 times its CPU from n = 500 (critic only). **PROPOSED: NOTED,** with F5.

**F7. Two names of one file that a real path cannot join.** (GENERAL-4, ADVERSARY-5) Verified for the hard link. A hard link, and any two spellings below a directory that cannot be read, still give "'dd' dup", BASE the same. Both fail closed. **PROPOSED: DOC** with F9 (the sentence says real path); device and inode as the key only on a report from use.

## B. FIX-NOW, the record

**F8. K240 and K239 as closed.** (GENERAL-1, GENERAL-3) K240 keeps "no artifact is affected" (F2 refutes it). K239 is FIXED but holds a "STILL OPEN" paragraph (three refusals of an unreadable file do not name the line that asks), which no search for open entries finds. Verified: a mode-000 library is refused by its own name alone. **FIX-NOW:** correct the first; give the second its own entry.

**F9. The changed `lib` sentence of rxt_format.md 1.1 says too much.** (ADVERSARY-3, GENERAL-3, -4) **FIX-NOW,** text:
- "when the file is read for a build": 1.1.1 par. 2 uses those words for `--include-block` too, where a missing `lib` file passes, exit 0 on both trees. Verified. It was "when a target is built".
- "the refusal names the file and line that hold the bad one": not for a library that exists and cannot be read (F8).
- "one library is one file, whatever spelling": by real path; a hard link is another file (F7).
Also for the ruling: on the same route a wrong pin on the entry's `lib` line passes; 1.1.1 par. 2 says it is verified, cli.md 1.23 says only include pins are. Exit 0 verified; the cli.md reading is the critic's. One of the two must change.

**F10. src/parse/NOTES.md, definition-closure line, still says "keyed on resolved path".** (GENERAL-5) Verified. **FIX-NOW.**

## C. The checks

Every sabotage row goes red on its own suite, by the coordinator's whole-suite runs on the planted trees: S5078 code 1, S5310 rxtsource 2, S5311 2, S5312 1, S5313 1, S5314 file_calls_check 1 (and 13 analyzer rows), S5315 cli 2. No two rows give the same evidence. Subject suites green: analyzer 50, measures 17, rxtsource 324, code 131, cli 299, file_calls_check, and the allocation sweep `--w5-only`.

| id | finding | proposed |
|---|---|---|
| F11 (checks-1) | S5312's reach floor counts five `lp_same` rows; none goes red on its plant. The one row that does (the link in another directory) is not counted. Verified from the plant's log | FIX-NOW |
| F12 (checks-2) | Every K239 witness fails on its first read. The recorded case, a read that fails HALF WAY, has no row, and `ferror(f) && n == 0` would pass them all (by reading). `checks/half.py` is a cheap witness: BASE prints a bundle of 4096 bytes, SUBJECT refuses. Verified | FIX-NOW |
| F13 (checks-3) | file_calls_check asks only that the word `ferror(` follows the last read; a plant that asks it after `fclose` and for stdin only passes. No matrix arm runs the analyzer suite, which would catch it (critic only) | FIX-NOW: say it in the header; an analyzer arm in the matrix is main's call |
| F14 (checks-4) | "K247 the absolute path" cannot fail: both lines already resolve to the same absolute text. The entry must be given by a relative path (critic only) | FIX-NOW |
| F15 (checks-5) | Nothing holds that an internal error is STILL shown with the caller's prefix: a plant that never renders is green on the whole tests/cli suite (299). Verified there; the other suites were not run on it | FIX-NOW, one row |
| F16 (checks-7) | run_part_measures.sh: the floor is 17, its failure text says 16. Verified | FIX-NOW |
| F17 (checks-8) | the reach-graph row's `*n=3*` also accepts 30 to 39 and 300 to 399 | FIX-NOW |
| F18 (checks-6) | the `real_at` memo has a stated reason and no row that misses it | Verified as far as it was run: the allocation sweep `--w5-only` is green on the plant without it, as are the 13 rows. NOTED: say so beside the memo, or find its witness |

## D. Suspected and proposals

**F19. A linked library is parsed twice, so its definitions and its `lib` lines can come from different bytes if the file changes between.** (ADVERSARY-6) Not raced; by reading each line's pin is held to the bytes that parse saw. **PROPOSED: NOTED,** with F5: reuse the first parse.
**F20. One shared whole-file reader** (bytes, or the reason, or not a file) in shared/ in place of five private ones. (GENERAL-7) **PROPOSED: PLAN;** trigger: the next bug in a reader, or a sixth reader. K234, K239 and K250 are three in this family already.

## Probed and held
- 20 trust layouts on both trees: pins in either order, through links, directory links and `./`, an unpinned line beside the link, a library linking back to the entry: refused each time at the right line.
- Missing file at depth 2 and 3, store line in a library, dangling link, directory, FIFO, /dev/zero, link cycles, `--lib-path` from a library, `--list-source` opening no library.
- No refusal names an emitted identifier with the placeholder: 455 calls read, 110 not internal errors; no internal error holds caller text.
- Sabotage anchors all resolve (2202 rows); the cloud shards hold S5310 to S5315 once each.

## Lessons for the guide
- A fix that closes a K entry reads its class sentence against the WRITE side and the artifact too: F2 and F3 are K240's and K239's classes one step over.
- A reach floor counts the row that goes red, not its neighbours (F11).
- A failed-read witness needs one good read first (F12).

## Rulings (main, 2026-12-24)

F1 BUG K251 (repeated by main). F2 BUG K252 (repeated). F3 BUG K253 (repeated). F4 BUG K254. F5, F6 and F19 BUG K255, one shape. F8: K240's sentence is corrected and K239's open part becomes K256.
F7 DOC with F9. F9 FIX-NOW, all three clauses. The two sections that disagree: cli.md §1.23 is right. `--include-block` reads ENTRY's include closure and opens no library, so there is no library file whose digest it could check; [1.1.1¶2] says "a pin is verified when the build reads its file" and names what that route reads.
F10 to F17 FIX-NOW as proposed; for F13 the header says it, and no matrix arm is added. F18 NOTED: one clause beside the memo.
F20 REGISTER at the next landing that touches a reader: one whole-file reader in shared/; its event is the next reader bug, and K253 is on the write side, so it does not fire.
Lessons: the first two are taken into critics.md at the landing. "Launch the check critic after the plant suites have landed" is taken as a note to coordinators, not a rule: it costs the round its parallel start.

# r342 readfix-code (code, one critic)

SUBJECT c4d9dcf56, BASE de8f99204. FREEZE NOTE: lane/readfix is now 918e989b4 (a merge of main on top); the merge was not reviewed.
Lenses run by one opus critic: general form, contract, adversary (pins, message text), check adequacy (21 plants), complexity, allocation failure.

VERDICT: K251, K252, K253 and K256 are closed as classes for `pcrec` on every route probed. K254 is closed on stderr; ONE route is left, on stdout (F1). No wrong pin on a line the reader reached passes, no right pin is refused. Nothing blocks landing except F1, which is one line; F2 and F3 are small tests worth taking with it.

## Findings

F1 (medium-low, CONFIRMED) K254 is still open in `pcrec-analyze --check`'s success line (analyze/main.c:526): a `printf` to stdout of the bundle's analysis name and the FILE path, both raw. The name comes from the bundle, which is the hostile text, and is not held to the name rule there.
  Repro: a valid bundle whose first line is `analysis n` + CR ESC `[K`; `pcrec-analyze --check b.rxt t.txt` exits 0 and prints the bytes. The same with the bytes in t.txt's directory name.
  It breaks cli.md 3.1¶2 (a message "of `pcrec-analyze`" that quotes a file's text or a path), and K254's record says "every message of `pcrec-analyze`".
  PROPOSED: FIX-NOW: print both through `pcrec_message_text(stdout, ..)`; add the row to message_check.py, which discards stdout today.

F2 (low, CONFIRMED by plant P13) nothing in tests/ makes a `-o FILE` write fail on a regular file. With `write_file`'s `if (w <= 0)` branch replaced by a `break`, a 4 KB file-size limit gives exit 0 and a 4,096-byte `.c`, renamed into place; cli, code and findings stay green, and a grep of tests/ for FSIZE, `ulimit -f` and `/dev/full` finds no other witness. The subject's code is right (refused, no file left). This is K253's class on the file side.
  PROPOSED: FIX-NOW (test only): `(ulimit -f 4; trap '' XFSZ; pcrec --pattern 'a+b(c|d)' -o big.c)` must exit 1 and leave no big.c; one sabotage row.

F3 (low, CONFIRMED by plant P12) the asking line at the `include` line's own `realpath` (rxt_source.c, `rxt_realpath(&src->arena, &here, cand)`) has no witness: passing NULL there leaves cli, code and findings green. The site is reachable: `include "l.rxt"`, l.rxt a link to an absolute path, run below a directory that may not be searched. Subject: `i.rxt:2: l.rxt: cannot be read`; planted: `l.rxt: cannot be read`.
  P08 and P09 (the two `file_key` calls given NULL) are also green. I found no input that reaches either: the file was looked up just before, so only a failure between two calls gets there.
  PROPOSED: FIX-NOW: one row in the K234 `shut` block with an `include` entry; NOTED for P08, P09.

F4 (low, CONFIRMED) valid UTF-8 text is shown partly as escapes where a fixed buffer cut a character: the head of a `...` path (`[value-shape] ...\xa8\xa1` then the text), the end of a message past 255 bytes, the end at 8191 (`\xe6 ...`). Safe for the terminal, but 3.1¶2 says such bytes are "not part of well-formed UTF-8", and the user's path is.
  PROPOSED: DOC: one clause in 3.1¶2 (a character cut by a length limit shows as escapes). Moving three cuts to a character boundary is not worth code.

F5 (low, CONFIRMED) `lib/pcrec.h` was not touched. The `header_name` comment does not say that a name with a `"`, LF or CR is now refused (-1; BASE returned 0 and a `.c` that does not compile). match_api.md 8.2¶5 does say it.
  Also, `header_name = ""` from a library caller still returns 0 and writes `#include ""`, which cannot compile: the same class as K252's second half. The command line cannot make an empty name.
  PROPOSED: FIX-NOW: refuse `""` in `pcrec_header_name_acceptable`, and one line in pcrec.h.

F6 (low, by reading) `pcrec_error.msg` stays raw for a library caller. K254's record says so; I found it in neither match_api.md section 8 nor pcrec.h. Section 8's example prints `err.msg` straight to stderr, which is K254's defect in a caller's program.
  PROPOSED: DOC: one sentence at `pcrec_error` in match_api.md section 8 and in pcrec.h.

F7 (low, by reading) where there is no /dev/full (macOS), stdout_full_check.py exits 0 with `SKIP: ..` and run_cli_tests.sh hands that to `pass`, so the log reads `PASS: K253 SKIP: ..` and counts a pass.
  PROPOSED: FIX-NOW if the file is open anyway (print the SKIP, no `pass`), else NOTED.

F8 (note) output names with trigraphs: `-o 'a??-b.c'` compiles under gnu11; under `-std=c11` gcc looks for `a~b.h`. The generated code is gcc-dialect.
  PROPOSED: NOTED.

## Behaviour changes main should know (all as the spec now says)
- Code pinned on the entry's own line but also reached through an UNPINNED fragment that does not parse compiled at BASE and is refused now, as with a fragment that parses.
- `--list-callouts` and `--include-block` now refuse a wrong pin on a broken sibling fragment. `--list-source` still verifies no pin.
- A pin after the line where a fragment is refused, or a malformed pin inside a fragment, is still passed over with the fragment (rxt_format 1.1.1¶2: "before the refusal").

## Plants (21; cli + code + findings suites each; rxtsource and alloc not run on plants)
RED: P01 a broken file's own include lines not walked (code K251); P02 case-sensitive pin (code); P04 CR allowed, P05 template header unchecked (cli K252); P06 no fflush (cli K253); P07 C1 controls printed, P15 no ` ...`, P19 analyzer raw (cli K254); P10 library read, P11 root's path for the asker, P21 include read (cli K234/K256); P20 lone lead byte (cli K252).
GREEN: P12 (F3); P13 (F2); P08, P09 (F3, no reaching input found); P03 no-digest pass on a `lib` line (I see no way there by reading: a library without a digest does not parse and refuses first); P14 device `fclose` ignored (not pursued); P16, P17, P18 raw path in the many-targets, no-target-owner and rename messages. The last three are printers K254 changed that these suites do not cover: add to message_check.py with F1.

## Probed and held
- Pins, BASE against SUBJECT, 38 cases: broken, NUL-holding, empty and good files; right (upper case), wrong and no pin; a file reached twice in both orders; cycles, one back to the entry; links; `lib` twice and `lib` of itself; /proc/version.
- Header names: every byte 1 to 255 but `/`, plus 16 shapes, on default, VM and template: 810 runs, each `.c` compiled by gcc. Only `"`, LF and CR are refused.
- stdout full and closed: 9 `pcrec` forms and 6 `pcrec-analyze` forms, all nonzero with a message; the lane's own check covers 287 runs. `-o FILE` with stdout closed still works.
- Messages: 3,430 runs with hostile bytes in every option value, 34 line keywords at 3 positions (direct, listed, through a library), every line of a bundle, paths and patterns: no raw control byte on stderr, and no line break of our own printed as `\n`.
- Asking line: 8 shapes, links in another directory and a broken fragment included: file and line right each time, and K234's refusal never passed over.
- Cost, instructions at 500/1000/2000: broken chains, fans and shared lists of broken files grow linearly (at most about +16% on BASE); library chains unchanged.
- Allocation failure: run_alloc_tests.sh green on the subject (library and command line). file_calls_check and alloc_calls_check pass.
- Subject suites green: cli 27 s, code 27 s, rxtsource 125 s, findings 1 s. The two new scripts take 1.6 s and 0.1 s serially, so they need no pool. Mech shards hold 2,211 ids once each; the SAB_BEFORE text of 298 rows on touched files still matches.
- Root and macOS, by reading only: permission rows sit under the non-root test; hostile file names are ASCII controls, invalid UTF-8 is only in file contents.
NOT RUN: full `make test`, mech, test-codegen, sanitizers, macOS, root.

## Rulings (main, 2026-12-24)

F1 FIXED: `--check`'s success line prints the name and the path through `pcrec_message_text`; message_check.py has the row.
F2 FIXED (test): tests/cli cuts an output file at a size limit; sabotage S5350. F3 FIXED (test): the `include` line below a directory that may not be searched; S5351. P08 and P09 NOTED: no input reaches them.
F4 DOC, done (cli.md 3.1). F5 FIXED: an empty header name is refused, pcrec.h and match_api.md 8.2 say so, tests/core has the library caller's rows, S5352. F6 DOC, done (match_api.md 8, pcrec.h).
F7 FIXED: the SKIP is printed and is no pass. F8 NOTED.
P14, and the printers of P16 to P18 (many targets, a target without an owner, a failed rename): NOTED, to be added to message_check.py at the next change of cli/main.c's messages.
K256's shape (main read it): accepted. The refusal stays the read's failure, which a reader of fragments cannot pass over, and names the asking line.
Found by the cloud run on the merge, not by this round: both new scripts made temporary folders outside the project's root (tests/lib's census); fixed.

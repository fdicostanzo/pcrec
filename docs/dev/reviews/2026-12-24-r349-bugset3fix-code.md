# Review r349: bugset3fix-code (one critic, code)

Subject 9d4dbbfc8; BASE 4c5259fb9. `git archive` exports S and B, both built with 0 warnings; M = S with sabotages S5372-S5376 planted. Scripts are in w/.

**VERDICT: LAND after F1 (one test). r345's F1 to F6 are FIXED.** The composer gave snprintf's text for every message that fits in 128,711 random cases that use the formats the tree uses. The one real loss is in an older check that this change made blind.

## r345's findings, run on BASE and SUBJECT
| id | BASE | SUBJECT | verdict |
|---|---|---|---|
| F1 real path not usable (`../`, `./` below mode 000) | rc 1, Permission denied | rc 0, builds (both forms) | FIXED; a narrower case is F2 below |
| F2 long value (missing lib / include, wrong pin, does not parse, code gate, unreadable file) | what is wrong is cut off, or a cut inside a character | what is wrong is whole, characters whole, in all 7 inputs | FIXED |
| F3 `--list-callouts` minus compile, M instructions, n = 1,000 / 2,000 / 4,000 | 210 / 786 / 3,062 | 29 / 57 / 112 | FIXED |
| F4 six plants without a test | - | four planted in M, each changes the result its new row looks for; the tail step (S5377) turns message_fit_check red; the "'x' dup" path has a row (lp_fit e_v5; by reading) | FIXED |
| F5 advice against location | path cut to keep the advice | advice gone first, digest whole; a short message keeps its advice | FIXED |
| F6 two contract sentences | missing | match_api.md 11.9¶4b, limits.md 3.5¶5, cli.md 1.1.2¶1a | FIXED (read) |

## Findings

**F1 (medium-low, CONFIRMED; checks): the class check "NO REFUSAL MAY BE TRUNCATED" can no longer see a cut.** tests/rxtsource/run_rxtsource_tests.sh:3995 fails a refusal of 263 bytes or more on stderr. BASE's cut always filled the buffer, so it gave 263. The composer cuts all long texts to one length, so with two of them the result can be a byte short.
Repro: w/len.py, an `include` of a missing file with a 190-byte directory and a name of 90 to 199 bytes, 110 lengths. BASE: 263 bytes, 110 of 110. SUBJECT: 262 bytes, 110 of 110, all cut and all passing the check's limit. The check guards the definition's name and the `lib` chain searched, and those are now what gives way. Its comment and its failure text ("rxt_fail truncates the TAIL") are out of date too.
Proposed FIX-NOW: also fail on `...` in the four fixtures' messages, and correct the two texts. A sabotage row, or a control with a long value, shows that it can fail.

**F2 (low, CONFIRMED): the real path is asked about without the file.** `usable_real` stats the directory. If the directory is usable but directory + value passes the system's path limit, the library is refused though its spelling opens.
Repro: w/pm.py. Working directory 3,940 bytes deep, `pcrec ./long.rxt` whose `lib` value is 377 bytes (`./` 110 times, a 150-byte name, `/dd.rxt`): "names no readable file" on both trees; the spelled path, 379 bytes, exists, and the value without the `./` run builds on both. match_api.md 11.9¶4b does not mention it.
Proposed NOTED, or one line in `line_dir`: keep the spelling when real path + value reaches PATH_MAX.

**F3 (low, CONFIRMED; siblings): the CPU list refusal still cuts blindly.** `pcrec -fmemfn-simd=<300 q> -o - --pattern a` prints "unknown CPU target 'qqq..." to the buffer's end: the closing quote and whatever follows are lost (same on BASE). The writers are the kit's parsers and src/gen/memfn_targets.c:70. shared/CLAUDE.md says EVERY writer of `pcrec_error.msg` that quotes a caller's value uses the composer.
By grep and reading, the other `snprintf` / `vsnprintf` writers into a message in src/, cli/, shared/ quote numbers, the compiler's own words, or a message already fitted.
Proposed PLAN (a kit request), and "every writer but the kit's CPU list" in shared/CLAUDE.md now.

**F4 (low, CONFIRMED by a unit drive; latent): the composer is not printf outside today's formats, and nothing says so or stops it.** The header excludes only a width on `%s`. No call site found uses any of these:
- `%.3s` of a longer text that fits prints the WHOLE text (printf: 3 bytes). It is by design for the digest, but it also reads past an unterminated buffer. The header says "A message that fits is what `snprintf` writes", which is false here.
- A number over 39 bytes is cut in silence (`%60d`, `%f` of 1e60); `%.*d` with a negative precision prints `%.0-1d`.
- Past 48 parts the rest is lost in silence (25 numbers and a `%s`: the `%s` is gone). Today's largest is about 39, by counting: a quoted message of 14 long words inside "does not parse".
- A second ADVICE mark, a SAID mark not right before a conversion, or SAID before ADVICE puts a raw 0x0c or 0x0b into the message. The five uses in the tree are placed right.
Proposed: DOC in message_fit.h (the exact subset, the two exceptions), and `assert`-like handling for a full part array if cheap. No behaviour change needed to land.

**F5 (low, CONFIRMED; checks): five plants in the composer leave message_fit_check green.** Of 17 plants (w/pl.py), 12 go red, S5357 and S5377 among them. Green: 48 parts reduced to 20; LEAST 16 -> 4; `%lld` / `%llu` read as int; `full` not sticky; the NULL guard removed. The `ll` plant is equivalent on x86-64 (the `l` branch reads the same 8 bytes); only a 32-bit target would show it.
Proposed FIX-NOW if small: one row with a quoted message of 14 long words that must keep its last word, one with a 16-byte name at the least, one with NULL.

**F6 (NOTED, older): one sentence does not fit by itself.** rxt_compose.c:641 (whole-pattern recursion in a definition) has 253 bytes of its own words, so it always ends in "is not writt". Of 771 calls with a literal format, it is the only one whose words plus 16 bytes for each quoted text pass 255 (45 bytes allowed for the `.rxt` prefix). Shorten it.

## Probed and held
- **Composer, ASan + UBSan** (w/fz.c, 400,000 messages, caps 1 to 300, valid and broken UTF-8): 128,711 fit, 0 differ from snprintf; 271,289 cut, 0 writes past the buffer, always ended by a NUL. Conversions: d u x X o c p e f g, hh h l ll j z t L, flags, widths, `*` as width and precision. One message lost a character's end: a character split over two arguments, not possible from whole texts. Text holding 0x0b / 0x0c is printed as it is, never read as a mark. The sanitizers reported nothing in message_fit.c.
- **Marks:** all five uses reach the composer; no path to plain vsnprintf.
- **Formats in use:** `%s %d %zu %.*s %c %u %lld %llu %04X %x %02x %02X %.64s %ld`; all read right. `%.64s` is the only written precision, on a digest that ends in a NUL.
- **Openings:** `fail_is_internal` reads the format or the text before the cut; tags and "internal error" are the format's own words or the head of the quoted text, which stays. The one reader of a message in src/ (`msg_module`, syntax_dump.c) takes fixed module names.
- **Patterns, B against S:** 7,592 (corpus, cut and mutated, long names): 0 differences in exit code or in the C; 143 messages differ, those I read by a name now whole (`\k<name>`, closing bracket back). 149 hostile command lines (values of 40 to 2,000 characters, long paths): exit code and stdout equal, no broken UTF-8, no mark on the screen, none of the 26 long differing messages says less.
- **Segments:** 500 random files with nested definitions, `pattern-esc`, tabs, non-ASCII and line breaks; C and listing byte-identical on B and S.
- **Speed:** the composer is linear (1 to 16 MB of quoted text: 2.0 to 31.8 ms, x2 each step); the level search is at most 256 steps over 48 parts. The compile above grows x2.0 and x2.1.
- **Rows S5339, S5355, S5357, S5372-S5377:** each SAB_BEFORE checked (S5357, S5372-S5377) occurs once; each reach population is met (S5339 4 for 3, S5372 3 for 2, S5373 2 for 1, the rest exact); S5372-S5377 are in the shard table once each.

## Not run
`make test`, mech, any suite, the 32-bit and macOS builds, out-of-memory paths. S5339 and S5355 were read, not planted.

## Rulings (main, 2026-12-24)
- F1 FIXED: the check asks whether the refusal is cut, names its files without a directory (one length everywhere), and has a control that is cut; sabotage S5382.
- F2 NOTED: a value of hundreds of `./` near the system's path limit; the base refuses it too.
- F3: shared/CLAUDE.md names the exception; the kit's texts go to a kit request with R-61.
- F4 DOC, done: message_fit.h states the subset.
- F5 FIXED: rows for 14 long words, the 16-byte least, and NULL. `full` not sticky: NOTED, no input is known.
- F6 FIXED: the sentence is shorter.

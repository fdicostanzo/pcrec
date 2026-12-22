# CRITIC TABLE: looklocdes-design (r275)

## Findings

### TABLE-1 The table makes the search pick a script's shared MIDDLE byte: Thai, Hebrew, emoji and others get slower on ordinary text
CONFIRMED. Severity: speed, design. Unit TABLE. Sections: Goals row 4; TABLE "Data" (G1, G2); "Timing verdicts".
Goal 4 says the first searched byte "is no longer a script's shared lead or continuation byte". G2 raises lead bytes only. A continuation byte that is the second byte of a whole block (0xB8/0xB9 for Thai, 0x9F for emoji) keeps a rate that counts code points, and those counts are often lower than the last byte's. Today (no rate) the pick is the last byte. With the table it is the shared one.
Command: `python3 -I R/TABLE/words.py` (kit `ins`, M:utf8 against TB:utf8, 1 MiB, 20 searches, no match; text = article 1 of the Declaration of Human Rights in that language, repeated).

| pattern, `-e utf8` | text | byte M -> TB | instructions, M -> TB (millions) |
|---|---|---|---|
| `ข้าว` | Thai | A7 -> B9 | 8.4 -> 43.6 (x5.2) |
| `ภาษาไทย` | Thai | A2 -> B9 | 14.0 -> 49.0 (x3.5) |
| `שלום` | Hebrew | 9D -> 95 | 24.6 -> 74.0 (x3.0) |
| `Москва` | Russian | B0 -> BE | 30.2 -> 36.7 (x1.2) |
| `カメラ` | Japanese | A9 -> 83 | 11.1 -> 11.2 |
| `Αθήνα` | Greek | B1 -> BD | 38.6 -> 32.5 (x0.84) |
| `ください` | Japanese | 84 -> 8F | 13.7 -> 2.2 (x0.16) |
| `😡` | English with other emoji (R/TABLE/meas.py) | A1 -> 9F | 2.0 -> 77.8 (x39) |

By count over the words of those texts (the pick modelled from the table; the model agreed with the compiled `memchr` on all 7 literals it was checked on): share of the text's bytes equal to the searched byte, summed, table over today: Thai x10.6 (worse on 120 of 122 three-character pieces), Hebrew x1.96 (14 of 19), Japanese x1.75, Chinese x1.42, Russian x1.06, Arabic x0.84, Greek x0.62, Hindi x0.33, French x0.27. For single letters the pick is not the last byte for 100% of Thai and Tibetan, 98% of Lao, 90% of Sinhala (R/TABLE/shared.py).
Why nobody saw it: u8rules' per-block check calls a scan BAD only when it lands on a LEAD byte and counts any continuation byte as GOOD (`docs/dev/lanes/u8rules_report.md:100`). "0 bad at 30%" is that measure. The design's timing cells are French and English only, so its own rule "STOP: a common text loses more than 5%" cannot fire on Thai. This also misses the owner's "based on all utf".
A lead byte is still searched too: `(?<=é)e` on French text searches 0xC3 (x0.50, not "under 0.5" with room). On a second French sentence with more accents (`R/TABLE/flat.py`, "le texte été écrit en français près de la fenêtre") it goes from 91.9 to 158.6, x1.7 worse, against the design's predicted "under 0.5".
Smallest fix: rate every continuation byte the same, at the present maximum (18199244845), with leads just above. Ties then go to the last byte, which is today's pick, and ASCII stays rarer than any non-ASCII byte. Probe (`R/TABLE/flat.py`, `flat2.py`): Thai 2.1 against 62.9, `😡` 2.0 against 77.8, `Straße` 20.3 and `(?<=é)e` 158.6, both equal to the table's. It gives up the table's Greek, Hindi and Chinese gains. It is also D160's text ("continuation bytes rated common"). The numbers are the owner's ruling, so this goes to the owner with the Thai cell. In any case: add one timing cell each for Thai, Hebrew, Japanese and emoji, and correct goal 4.

### TABLE-2 The marked region cannot be written: a comment inside a bundle is a parse error
CONFIRMED. Severity: design. Unit TABLE. Section "Generator" ("the text between two marker comments in `default.rxt`").
The `.rxt` reader refuses an indented comment, and a column-1 comment closes the bundle. A copy of the block with `# BEGIN GENERATED x` between `analysis marked` and `freq` gives: `[structure-attachment] ...marked.rxt:5: this line is indented and nothing above it is open to attach it to (a blank line, a comment or the start of the file closes every attachment)` (file `R/TABLE/an/marked.rxt`, M, `-e utf8 --analysis marked`). The marker must sit between the byte block and the utf8 `freq`, so the shipped default would not parse.
Smallest fix: no opening marker. The generator replaces everything from the second `freq` line to the end of the file (the block is last), and refuses if the file does not hold exactly two.

### TABLE-3 The "declares no query" note dies, and the switch does not bring it back
CONFIRMED. Severity: design (a caller-visible message), tests. Unit TABLE. Sections "Off switch", "Tests" row "§6 (1)".
`R/TABLE/sw.py`, a bundle that serves `byte` only, `-e utf8 --analysis byteonly`: M prints the note and stamps `none`. TB prints nothing and stamps `default:dfd2...`. TB with the switch stamps `none` and STILL prints nothing. The design's cure ("the case takes the switch") therefore stays red. Cause: the note asks `chain_serves_enc` -> `pcrec_find_chain_answer` (`src/parse/rxt_find.c:290-300, 340-350`), and the switch is one test in `find_derive_byte_rate_status` only. With `default` serving both encodings the note can never print again, so a caller who names a byte-only analysis under utf8 silently gets the default's rates.
Smallest fix: make the note ask whether a link OTHER than the built-in default answers, and reword it. It then prints with and without the switch. Add findings.md §9's table row (line 183) to the spec hunks.

### TABLE-4 "The answering link is the built-in one" has two readings, and the prototype's is wrong
CONFIRMED on the prototype. Severity: design. Unit TABLE. Section "Off switch".
The prototype compares the bundle NAME with "default" (`table.diff`, findings.c). A user's own `-I DIR/default.rxt` named by `--analysis default` is then silenced by the switch: TB stamps `none` (`R/TABLE/sw.py`). That breaks "a named analysis still answers" and findings.md §7¶6 ("by identity, never by name"). Testing the link's stop for `PCREC_FIND_STOP_DEFAULT` is not enough either: `--analysis default` or `include <default>` reaches the store's default with stop STORE, and the terminal is then not added (`rxt_find.c:278-287`), so the switch would do nothing.
Smallest fix: state the rule: the store's `default`, by the terminal or by name (stop DEFAULT, or stop STORE with that name). Add two cases: `-I` `default.rxt` with the switch answers; `--analysis default` with the switch is `none`.

### TABLE-5 D160 is not "amended in form": its shape and its acceptance floor are dropped without a word
CONFIRMED by reading. Severity: doc, design. Unit TABLE. Section "Spec hunks", "Decision".
D160 rates continuation bytes common and script-neutral. Its addendum 1 orders "2-byte lead > continuation > 4-byte lead" and names an acceptance floor for any build, `docs/dev/optloop/lossreview/misc.md` §3.1's table of stops. The proposed table spreads continuation bytes by code-point count (0.85% to 1.8%), sets 2-byte leads equal to the top continuation byte, and makes 0xF0 the commonest byte of all (76,255 ppm, over twice the space). The owner's later choice of G1+G2 at 30% supersedes the shape, but the design calls the change one of form, and neither cites nor runs the floor.
Smallest fix: write the amendment as a change of shape with the 2026-12-15 ruling as its ground, and add the floor's cells to the census.

### TABLE-6 The text does not define the table: rounding, scale and what the 30% is a share of are missing
CONFIRMED. Severity: doc. Unit TABLE. Section "Data" and "Generator".
My integer generator (`R/TABLE/gen.py`) reproduces all 256 rows and the digest `dfd200e9f5675d8f`, but only with three choices the text does not state: scale 10^12, round half up, and 30% meaning 30% of CHARACTERS before G2. Rounding down changes 120 rows; reading the share as bytes changes 111. "Assigned" also has to include the 32 C1 controls (`mkanalyses.py`'s own header says "non-control" while its code keeps them; leaving them out changes 111 rows).
After G2 and normalization, non-ASCII bytes hold 72.2% of the mass and all ASCII 27.8%. A reader who takes "30% non-ASCII share" at its word is far off.
Smallest fix: one sentence with the three choices and the C1 controls, and the 72% figure beside the 30%.

### TABLE-7 Moving the block's source to the UCD directory changes its kind, and one more suite goes red
Part CONFIRMED, part SUSPECTED. Severity: design, tests. Unit TABLE. Section "Generator".
The stand-in says `source authored`. The design does not say what the generated block's provenance is.
- `source ucd-16.0.0` is refused without a `bytes` field (CONFIRMED: "must carry 'bytes' when parent == data and source != authored"). With one, `find_block_prior` (`src/core/findings.c`) is false, so the kit is told the rates are MEASURED, which they are not.
- `source authored` keeps the kind right, but then `run_findings_tests.sh` §12 (a), which finds each generator by its bundle's source name, never checks this block.
- SUSPECTED: `tests/uprops/run_uprops_tests.sh:485-497` copies the generator's products into a sandbox that has only `src/parse`, `src/core` and `src/enc`. `src/findings/default.rxt` cannot be copied there, so the undamaged control fails. The design does not list test-uprops. A build would confirm it.
Smallest fix: keep `source authored`; name the uprops `--check` as the drift gate; add `src/findings` to that sandbox.

### TABLE-8 The design has no list of rate readers; the mass readers read ASCII as 3.6 times rarer
Reader list CONFIRMED by grep; the effect of the thresholds SUSPECTED. Severity: design, speed. Unit TABLE. Section "What moves".
The design shows three changed picks and a count of 936. Readers that begin to use a rate under utf8:

| reader | what changes |
|---|---|
| `facts/facts.c:275`, `req.c:478-490` run choice | ties broken by mass, not member count |
| `req.c:1952` `req_byte`; `emit_dfa.c:9993`, `10001` dominated-by and set pick; `12791`, `12794` run or byte leads | rarest member, not the rightmost |
| `facts.c:469` run pin (`kset.c:389`) | the pinned byte |
| `emit_dfa.c:10561` landmark admission; `gen/lmwalk.c:268` landmark walk's rarity row | mass, not member count |
| `emit_dfa.c:9895` -> `11801` hybrid retry `adaptive-dense` | mass times a fixed gap (64 or 16) against 1,000,000 |
| `memfn` through `memfn_sites.c:360`: `presence.c:337`, `finder.c:679` and `884`, `window_decide.c:63`, `window_stop.c:54`, `window_parts.c:198`, `window_verify.c:92` | picks, ranks, and the fixed threshold `HORS_MIN` = 145,822 ppm |
| `<PREFIX>_FINDINGS`, `rx_info.findings`, `--emit-facts` `why`, both listings | text |

The last two groups of thresholds were fitted to byte-mode masses. In the table all of ASCII is 27.8%, so on ASCII text every mass is 3.6 times too low. `[a-z]` is 184,466 ppm, against 101,562 with no rate: it crosses `HORS_MIN`. I compiled 12 patterns and saw no stamp other than the picks move, so I have no witness that a threshold flips. What would confirm it: over the 936 movers, count which stamps other than `REQ_*` change.
Smallest fix: put this table in the design with a mover count per row.

### TABLE-9 Texts that become false and are not in the hunk list
CONFIRMED by grep. Severity: doc. Unit TABLE. Section "Spec hunks".
`lib/pcrec.h:520` (public header: "the shipped default's static prior, `-e byte` only"); the `adaptive-dense` row's description printed by the axis listing (`emit_dfa.c:12282`, "the built-in default under -e byte"); `src/findings/default.rxt` lines 6 and 40-44 ("the one bundle with no generator", "answers NONE"); `src/core/findings.c:17-19`; `src/findings/CLAUDE.md:14`; `src/opt/NOTES.md:45`; `docs/spec/findings.md:183`; `third_party/README.md:13` (the products column). The two listings also ignore the switch: `--list-analysis` will print the utf8 digest for a compile that stamps `none`. That is right for a listing, but the spec should say it.
Smallest fix: add them to the list.

### TABLE-10 Private-use characters still search their shared lead byte
CONFIRMED. Severity: speed (small). Unit TABLE. Section "Data" (G1's exception).
0xEE and 0xF4 get no row, so they are served at the 2 ppm floor as the rarest bytes there are. U+E0A0, an icon-font character, searches 0xEE with the table and 0xA0 without (`R/TABLE/last.py`). On text with many such icons the shared lead is the worst choice. The property check cannot see it, because it only covers leads of assigned, non-private characters.
Smallest fix: let G2 raise every lead byte valid in UTF-8, private use included. This moves the digest, so decide it before pins land.

## PROBED-AND-HELD

- The committed table is what the script makes: 256 of 256 rows equal to my own integer build; digest `dfd200e9f5675d8f` recomputed from the rows. Range entries (First/Last) expand correctly; surrogates never enter; unassigned code points and noncharacters are absent from `UnicodeData.txt` and so are left out. 154,935 characters, 562,349 bytes.
- Bytes without a row (C0, C1, EE, F1, F2, F4 to FF) are read at the 2 ppm floor and cause no failure; the normalization does not overflow (largest product about 1.9e17).
- With the table no single letter of 160 scripts and groups picks its lead byte (modelled, private use left out). TABLE-1 is about the middle byte; the restart scan of `(?<=é)e` does land on the lead.
- The G2 check can fail: without G2, 46 of 47 lead bytes break it. It cannot see a wrong share or wrong weights; only the digest pin and `--check` do.
- `make gen-tables` runs every `generate.py` and then `gen-findings`, so the store and the pre-parsed table follow `default.rxt`. A product that is a whole file with a rewritten region fits `main()`'s compare-and-write loop. Only the markers fail (TABLE-2).
- The switch reaches every compile-time rate reader, because all go through `find_derive_byte_rate_status` (the accessor, the kit's offer, the stamp). Two texts do not go through it: the note (TABLE-3) and the listings.
- Two `freq` blocks need no change in the chain answer, the digest or the limits: the answer is chosen per block, and each stamp folds only the block it used. `--list-analyses`' `rows_digest` for `default` moves.
- "Abi: none": the stamp's form and value set are unchanged, listings are not artifacts, and a never-used flag bit fits D207 and D195 addendum 1. The bit must join `PCREC_FLAGS_KNOWN` and have its masked-or-kept status in `rx_info.flags` stated; the design does not state it.

## Not checked

- Timing. Instruction counts only, one run each, on one short text per language repeated to 1 MiB.
- Which of the 936 movers change something other than the pick (needs up to 1,872 compiles; my cap is 170).
- A run of generate.py with the new product, test-uprops, and the pcrec-analyze suites.
- The bench's result for the six tables: the design says none is recorded, and I did not look for one.

## End

CRITIC COMPLETE

# r443 narrow-place (code): the temporary search row and the merge under it

Drafted by the coordinator; RULED by main, 2026-12-31: every proposed disposition is accepted. FIX-NOW: F1, F3, F4, F5, F6 (the sentence), F7, F8, F9, F11, by lane capu4d8. F2: main, in D257. F1 is told to the owner. F10 noted, F12 rejected.

**Subject.** lane/capu4d4 at 042413813 (code 7721c7972) against 1c05dc69a, and the merge 1c05dc69a (parents af1d06e55, 190e82816). Main at the freeze 3e6e07fd0, unchanged at hand-back; trial merge clean. D257 unchanged.

**Verdict.** No wrong answer, no pattern on a search the spec does not give it, no fault in the merge. What is left is wording and four small gaps in the checks. The branch can land once FIX-NOW is in.

## Lenses
| lens | model | question | why |
|---|---|---|---|
| contract (with emitted behaviour, ruling check, sibling and general form) | opus | does the code do what D257 and the changed spec say, in both directions | a selection row with a spec text |
| merge | opus | is everything after `decline-split` as if the split had never been tried | nobody had read the two sides together |
| checks | sonnet | what wrong compiler would the new checks let through | a new model, five sabotage rows |

## Findings
| id | from | kind | what | ruled |
|---|---|---|---|---|
| F1 | CONTRACT-1 | doc; a speed fact for the owner | tuning.md 2.63p2a and `cc_narrow`'s comment say the search "would then test each position in turn". For wide class windows it skips by a table: `([a-z]{8})`. There the row gives up a search that runs about 5.9 fewer instructions a byte (400,000 bytes, no match). Against main it is no loss: main has the forward scan too. Among the corpus movers only `\b(\w\w)\b` has a skip, of width 2 | FIX-NOW the two sentences; NOTED for the owner: D257's words include these patterns, its reason does not. Not timed |
| F2 | CONTRACT-2 | doc | D257 item 1 is wider than spec and code, which add "where the window search would take the pattern". `([abc]{33})[xyz]` and `([abc]+)[xyz]` have no narrow place and take the landmark walk | DOC: one clause in D257 (manager's file) |
| F3 | CONTRACT-3 | doc | facts_listing.md 4.5p2's new sentence is too wide: `(ab)$` and `x(a)b$` are such patterns and read `unasked` | FIX-NOW, words |
| F4 | CONTRACT-4 | doc | the same missing condition in lmwalk.c's row description, internal.h, known.h, known.c (`pcrec_wide_groups`) | FIX-NOW, words |
| F5 | CONTRACT-5 | doc, older than the subject | match_api.md 6.3.4p2 and tuning.md 2.43p3d: without the window search the artifact "is then the unanchored one"; `[a-y][a-y][a-y][Z#Q]` becomes `landmark-walk` | FIX-NOW, words (the row is edited here anyway) |
| F6 | MERGE-1 | doc | a pattern that can never match is a DFA artifact, not a split, so past a byte limit it is refused with its own figure (22465 against 22388 for `((?=abc)z)`). Seen only with limits lowered below what the CLI allows; both builds refuse | DOC: one sentence at tuning.md 2.63p4. No code |
| F7 | CHECKS-3 | check | split_check.py `text_of`: if the twin with both searches denied is refused, its stamps are silently not compared and the pattern still counts as kept | FIX-NOW, one line |
| F8 | CHECKS-1 | check | the `kept-scan --window-search-width=2` row cannot fail with the new row gone (`width-limit` declines first); `(\p{Lowercase}+)\p{Uppercase}` never reaches the model | FIX-NOW: relabel both |
| F9 | CHECKS-4 | check | without libpcre2 pcrec's own stamp picks the twin, so a wrong edge (S6022, S6023) passes; the SKIP line does not say so | FIX-NOW: say it in the SKIP line |
| F10 | CHECKS-2 | check | place_model.py finds no match for `(\x{4e00})` or `([\x{800}-\x{fff}])x` in utf8: a false red when such a pattern joins the corpus. None today | NOTED: the check is temporary and its message names the model |
| F11 | CHECKS-5 | check | S6024's reach probe uses a pattern with groups; its effect is on one without | FIX-NOW: probe `[abc][cde]` for `cover` |
| F12 | CHECKS-6 | check | "a narrow place at index 3 or later is not covered" | REJECTED: planted, 6 FAIL lines |

General form (contract lens): a price between the searches, from the kit's chosen plan and byte rates, asked for every finisher. Trigger: a second exception of this kind, or R-69 landing without closing the loss. NOTED.

## Probed and held
- Corpus, 8,004 patterns, whole output: base to subject 18 movers, all window search to forward scan. Main's side equals base with `-fno-vm-free-search`, and equals the subject with it: 0 movers each. The branch before the merge equals the merge: 0 movers.
- Contract: 150 generated patterns with known place sets, 0 against the text; 10 moved patterns, 1,500 subjects, equal to libpcre2.
- Merge: read whole, state by state; the attempt bound is 93 both ways. 13 lowered-limit settings, 20,700 pairs: 557 dropped splits seen, all byte-equal to the denied build in exit code, stdout and stderr. At the shipped limits 45 of 46 pairs equal; the other is a split that fits, as the contract allows.
- run_split.sh: green on the clean tree, red on S6020 to S6024 and on four plants of ours (first place skipped, only the first read, last skipped, only three read).

## Not covered
The VM node limit alone, a caller's measures set that a reader consults, `--emit-facts` after a dropped split, `--source` files. The comment "the most ever counted is 47" was not re-measured with the split on. No timing.

## By id
CONTRACT-1..5 = F1..F5; MERGE-1 = F6; CHECKS-1 F8, 2 F10, 3 F7, 4 F9, 5 F11, 6 F12.

## Lessons
- A reason in a spec sentence ("it would test each position") needs its own probe: the population was right and the reason was not.
- A ruling and its spec text stated different populations; diff them clause by clause when the row is built.

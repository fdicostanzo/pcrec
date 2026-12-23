# contract critic, r313 pairprice (code)

## Findings

All commands: `build/pcrec -p rx --features all --pattern PAT` of R/base, R/subject, and R/subject with `--memfn=no-pair-price`; byte mode and the default rates unless said. Line numbers are R/subject's.

### CONTRACT-1 CONFIRMED (doc, medium): the spec's list of what the switch can move is short; `DFA_SCAN` and six other stamps move
- Text: docs/spec/tuning.md:175 (table row 2.60) lists `<PREFIX>_REQ_RUN`'s `@`, `<PREFIX>_REQ_BYTE`, "else none (the emitted text)".
- Input: `(?:(?<=b)|(?<=x))cd` (a corpus pattern, in R/sweep/byte.movers). Observed, base -> subject: `RX_DFA_SCAN` "unanchored" -> "cover"; `RX_DFA_PREFILTER` "offset-set-bounded" -> "none"; `RX_DFA_PREFILTER_OFFSETS` "0,1*" -> "none"; `RX_DFA_START` "end-minus-width" -> "attempt-start"; `RX_DFA_TABLE` "mixed" -> "indexed"; `RX_REQ_WHY` "emitted" -> "dominated"; `RX_REQ_HANDOFF` "0" -> "none". `REQ_RUN` and `REQ_BYTE`, the only two named, do NOT move.
- Also `RX_MEMFN_LIBC` moves on `(ab|cd)e` ("memchr" -> "memchr,memcmp") and `x[\x{e0}-\x{ff}]y`.
- Why it matters: the window's stop can change which scan the artifact has at all (a two-byte stop before the match start is not searched this way, a one-byte stop is: registry.md §6¶8a `window-search`). A reader using the table to tell whether the rule acted is misled.
- Fix: name `DFA_SCAN` and the stamps that follow it, or say "any search stamp"; one sentence in §2.60¶2 that the search form can change with the stop. Effort small; blast radius: spec only.

### CONTRACT-2 CONFIRMED (doc, medium): the price also chooses WHICH necessary run is stated, and the spec says the opposite rule
- Text: tuning.md:688 (§2.28¶4, not touched by the change): runs of equal information are ranked by "the one whose scan member (¶5) has the lower rate mass". §2.60¶2 lists the askers and says only that pcrec's estimate "of the run's position" follows; tuning.md:175 says the `@` moves.
- Input: `(?i:zz)ee.*jj(?i:ee)`. Rates: `Z`+`z` 50+498 = 548, `j` 1080. By the written rule the `zz` run wins. Observed: base `REQ_RUN "5a5a6565@1/dfdfffff"`, subject `"6a6a4545@1/ffffdfdf"`, the other run, and `REQ_HANDOFF` "0" -> "none". Same with `(?i:z)ee.*jj(?i:e)`. Corpus witness: `(dog|cat|bird|fish)`, whose whole `REQ_RUN` value changes and has no `@`.
- Cause: `rn_rarer` (src/facts/req.c:558) compares `pcrec_find_pos_mass` at the price. The design intends it ("the run choice ... ask that estimate"); the spec does not say it.
- Fix: §2.28¶4 "the lower rate mass" -> "the cheaper scan member (§2.60)"; add the run choice to §2.60¶2; table row "`REQ_RUN`", not "its `@`". Also src/facts/walk_arms.def:57 "the rarer run". Effort small.

### CONTRACT-3 CONFIRMED (doc, medium): "strictly rarer than the run's scan member" is now false, in the public listing and in the kit's interface
- Input: `(?i:zzz).*x --engine=vm`, no other option. `x` is 997 ppm, the pair `Z|z` 548: `x` is the COMMONER. Observed: base searches the run first and tests `x` after it; subject emits `memchr(.., 120, ..)` in FRONT of `rx_reqrun`. So a byte that is not rarer leads. (Also `(?i:zzz)[a-z]*?x`, `[Zz][Zz][Zz].*x`; and in front of a DFA scan with `--memfn=no-lone-byte`.)
- Sentences false of it, none touched by the change:
  - docs/spec/registry.md:177 (`pres-set-lead`: "a necessary-set member strictly rarer than the run's scan member is tested first")
  - memfn/src/options.def:98 and src/gen/emit_dfa.c:12151, both printed by `--list-axes` (rows `memfn pres-set-lead` and `req-admit set-leads`: "it is strictly rarer than the run's scan member")
  - memfn/include/memfn.h:2058 (the `set_leads` answer of the ports: "1 iff the set's pick is STRICTLY rarer"), an interface sentence, inside the step that claims to have corrected the ranking text
  - memfn/src/finder.c:101 and :367; memfn/src/presence.c:17; src/gen/emit_dfa.c:1711 and :10126.
  - tuning.md §2.40¶1 was half done: "strictly rarer" stays, and is then redefined as a cost compare.
- Fix: "strictly cheaper to search for (tuning.md §2.60)" at each. Effort small; no emitted byte (the listing's text moves, so its pins do).

### CONTRACT-4 CONFIRMED (doc, small): the bound in §2.60¶4 holds for the rate table, not for a text
- Text: tuning.md:1253, "it accepts a single byte that is up to twice as common as the pair it replaces", given as why it can be slower.
- Input: `a[\18]b`. By the table `b` (9886) is x1.32 of `[\18]` (7478). In the csource file `b` is 0.881% and the pair 0.035%, x25; in english 0.954% and 0.053%, x18. Observed cost: csource 0.218 -> 0.535 instructions a byte (x2.45), english 0.255 -> 0.570 (x2.24), which agrees with the design's accepted figures.
- So "up to twice" is by the compile's byte-rates; on a text those rates do not fit there is no such bound. The losses are ruled (D220 item 1, D221) and are NOT disputed; only the sentence is. The same paragraph and CHANGELOG ("up to x2.4 more") give a corpus maximum over three texts and read as a ceiling; the design itself records x8.5 on caseless words with the utf8 table.
- Fix: "up to twice as common by the compile's byte-rates; on a text they do not fit it can be commoner still". Effort: one line each.

### CONTRACT-5 CONFIRMED (doc, small): kit comments that still say the order is by rate or mass
The change edited the ranking text at `mf_pred.rank_*` and left its siblings:
- memfn/include/memfn.h:1827, the `run_stated` reply: for a verify-YES run "member the least-mass position of all of it, PICK's position mass". Since the change it is the cheapest (window_verify.c's own comment says so now). Witness `(ab|cd)e`: least mass is `[ac]`, the kit picks `e`.
- memfn/src/window_legacy.c:198-201 "least mass first ... rank_pos[0] is the plan term's least-mass position".
- memfn/src/vrun.c:44 "ordered by pcrec's prior rate, rarest first", at the one consumer of the ranking.
- memfn/src/kit.h:517-519: for three members or more "the product only orders them behind the smaller sets". False: `x[\x01-\x08]y` stamps `78[01-08]79@1`, an eight-member set (16 ppm x 8 = 128) ahead of `x` (997). tuning.md's "a rough guide" is right; this comment is not.
- memfn.h:1823 (the verify-NO member, exact positions only) stays true.
Effort small, comments only.

### CONTRACT-6 CONFIRMED (doc, small): "13 patterns of the test corpus" is 16 in the tree that ships it
- tuning.md:1253 says 13 under `-e byte`. R/STATUS.md's sweep of the subject's corpus gives 16, and the change's own pin says 16 (scripts/emit_sweep.py `DIFFER_PINS`, `("byte", "--memfn=no-pair-price", "c-default")`). The three extra are the change's own additions: `(?i)ab(?-i:c)`, `(ab|cd)e`, `e(?i:t)(\d+)y` are absent from BASE's `.rxt` files. memfn/docs/finder_history.md:77 has 13 and 11 where the pins have 16 and 14.
- Fix: say "13 patterns of the corpus before this change", or drop the count from the spec. Effort: one line.

### CONTRACT-7 CONFIRMED (doc, small): findings.md §4 has no row for the window search's stop
- §4's table is the list of readers of the byte-rate. §2.60¶2 names four askers; three have a row or share one, the window search's stop has none: the rows cover the run's scan member (:110) and the offset-k selection (:115, kind MASS, a different choice). Witness that it reads the rate and the price: `[0-9]e`, `REQ_RUN "none"`, `DFA_SCAN "cover"`, stop `e` as built and a digit walk with the switch (the change's own test, pair_price.py). §4¶1's PICK row sends the reader to "each consumer's row says which it reads", and there is no row to read.
- The gap is older than this change; the change makes it a broken pointer. Effort: one row.

### CONTRACT-8 CONFIRMED (maintenance, small): R-60's register row is not in the tree
- R-60: "Register row, not built (D77): the general form is the cost of the search that will run ... Trigger: a real pattern whose window stops on a class beside a single byte." The subject has the "not built" half in memfn/src/kit.h:519 and in the design. The TRIGGER is in no plan row, no kit ledger and no NOTES: a grep of docs/dev/plan.md, decisions.md, memfn/docs and memfn/NOTES.md for its words finds nothing. The request itself lives on main and may count as the row; if so, say it at kit.h:519.
- Nothing else R-60 asks for is missing (see held).

### CONTRACT-9 CONFIRMED (doc, small): new caller-facing prose names the architecture (D174)
- D174 binds new spec sentences: behaviour, "never an internal module or mechanism (kit, memfn, proof, family letters, lane or row ids)". New text: tuning.md §2.60¶2 "The memfn kit, at four places ... pcrec's own estimate ... reads the same switch"; registry.md:178 "PAIR; R-60 ... Read on both sides: pcrec's own estimate asks the kit". The neighbours §2.59 and `lone-byte` do the same, so this is a habit, not a slip. The CHANGELOG entry and the option's `--list-axes` text are in caller words and are good.
- The option's NAME is fixed by R-60 and D221 and is not disputed.


## PROBED-AND-HELD
- **Switch exact:** cited, R/STATUS.md: 0 differences between SUBJECT with the switch and BASE over 6,411 patterns in 11 arms.
- **Without a byte-rate nothing moves:** cited, 0 movers in `utf8` and `utf8-vm`. Own: `(?i:zz)ee.*jj(?i:ee)` and `(?i:z)ee.*jj(?i:e)` under `-e utf8` SAME. By reading: the uniform mass floor(k*10^6/256) is strictly increasing in k, so times k keeps the order. Under `--analysis=uniform` 5 of 5 patterns that move by default are SAME.
- **Integer limits:** findings.md §3.1¶6 normalises every table to a sum of exactly 1,000,000, so a cost is at most 256 x 10^6, inside uint32 on both sides. By reading; no extreme table was run.
- **The seam, one string on both sides:** the estimate reads `cx->opt->memfn`, and `pcrec_memfn_site` puts the same pointer in every site (src/gen/memfn_sites.c:516); part, define and form-hash sites copy a site's own. Library API without the CLI, 9 strings on `(ab|cd)e`: NULL and "" give `@2`; the switch alone, repeated, and after another option give `@0`; `pair`, `no-pair`, a trailing space and a trailing comma are refused with the kit's text. A repeated FLAG keeps the later one (cli.md §1.16¶4), and both sides see that one. A `.rxt` with two targets, one under a config with the switch: `@0` and `@2`; with the flag on the command line too, `@0` and `@0`.
- **A retry:** the price is derived on every attempt, before any fact, from the same string (compile.c:3579); a read before that is refused as an internal error. By reading; no retrying pattern was compared.
- **"At four places":** grep of memfn/src: `kit_find_cost` is read by the run member, its `after` member, the lead compare and the window's mass pick, and by nothing else. The offset-set model (`a_model_choose`) reads the plain mass, and its scan candidates are one-byte sets only (`scan_ok`), so the price could not change it.
- **"Questions about how dense a set is keep the summed rate":** the remaining `kit_mass` readers are the skip threshold, the landmark's hit, the pre-check's window, the model's verify cost and `rank_ppm`. Held.
- **`REQ_BYTE` sentences** (tuning.md §2.27¶4, §2.28¶5 and ¶7, match_api.md §6.3.7¶5): `e(?i:t)(\d+)y` 121 -> 101, and every value seen is a member of the necessary set.
- **"No abi event" (D207):** the stamps that move take values already in their sets; no entry, `rx_info` member, stamp name or scaffolding moves in the 16 movers' stamp diffs. Right. The same rule makes CONTRACT-1 a spec gap and not an abi miss.
- **`MF_CLASS_V` 13:** readers of the number by grep: the define, its history note, memfn/NOTES.md:97. compose.c writes the macro. No stale 12 is left as the current value. The step is complete but for the sentences in CONTRACT-3 and CONTRACT-5.
- **R-60's list:** one cost function at the four sites, the deny row, `mf_opt_denied` asked at intake, `rank_ppm` the raw sum, ranking text, interface step: all present. "Once at intake" is once per attempt, with one answer. D195 (a public deny for a rule that can be slower) and D221 addendum 1 (a named cell above x1.65 goes to the owner: a timing matter, not looked at) do not conflict with what was built.
- **Guides:** docs/guide has no sentence about which byte is searched for.
- Counts: about 125 pcrec compiles and 9 library compiles. Longest pattern: `(?:(?<=b)|(?<=x))cd` of the corpus movers; own pool, `(?i:zz)ee.*jj(?i:ee)`, 20 characters. The pool is short patterns; no long alternation was tried.
- Not covered: `docs/design` texts other than the design of record, and the SIMD arm's own text. No denied file was opened; two greps listed plan.md and review paths by name only.

## End
CRITIC COMPLETE

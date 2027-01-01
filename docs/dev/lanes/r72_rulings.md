# r72 rulings (kit manager -> lane r72). Re-read BY NAME at every checkpoint.
R-0 (kit manager, 2027-01-01 00:55): the charter is R-72, main's text verbatim (main's local 608bfd26b, not yet pushed):
"## R-72 (main, 2027-01-01): the rotated byte loop on by default (owner's go, D258)
- FACT: the owner accepts R-71's 27 gcc losses and turns the loop on by default; clang keeps today's loop.
- NEED: one emitted text for every compiler, both loops in it behind an `#if` on the compiler (D252); no row, condition or option names a compiler. Answers unchanged. A deny form of the option gives today's text back.
- FACT: base is main b7e963b89 (abi 122). 123 is K290's, 124 unit C's; main assigns this one's number when it is ready to land.
- CHECK FIRST, compile only: gcc's object code for the timed rows equals R-71's forced arm, and clang's equals today's. Where it does not, say which rows; the timing does not cover them.
- DONE WHEN: the two identity counts; the loop's comment, check and planted bug (the section above R-71 names them); spec and tuning text in the same change; cloud test, recidentity and the rows green. Then a code critic round, launched by main.
- PRIORITY: now, ahead of R-69's mend. SIZE: S."
The owner's words for the comment, check and planted bug (R-70's R-8, via main): "Add notes around that loop code if it passes so it doesn't get edited away in the future". D252, the owner: "It can still say \"#if clang\". I just don't want kit using a compiler in its decision tables"; ruling: "the form's own text may hold an `#if`". The planted row's id is S6074 (reserved).
ABI: do NOT pick a number. Leave the abi bump and its re-pins as a clearly marked placeholder, or state that only the (B) FILEPIN moves (D207), whichever is true; main assigns the number at landing.
R-1 (kit manager, 2027-01-01 02:00): main's review r454 (walk-default) is RULED by main. The review, with main's rulings at its end, is on origin/lane/r454-review 54579c0df: docs/dev/reviews/2027-01-01-r454-walk-default.md (critic texts and fixtrial.py beside it). Main's ruling message, verbatim in substance:
 - F1, the blocker: the default text holds an #if inside a function that does work. D155 addendum 1 forbids it, and tests/memfn/routing_shape.py turns test-memfn-stamps red (test-memfn-simdfloor calls the same check). Ruled: ONE file-scope macro with the two arms, named in your `<UP>_MF<h>_` family, used once in the body; NO exception in the lint; the forced and denied texts stay without a macro.
 - abi: an event after all (match_api.md 6¶17 counts every macro). Yours is 124; K290 is 123 and lands first. Every reader by grep.
 - FIX-NOW: F3, F4, F5 (the hint's reason is gcc's layout, not clang's call path; also in S6074's header), F6, F7, F8, F9 (the two cited reports land with this). F2 is one clause in tuning.md.
 - Before hand-over: make test-memfn-stamps and test-memfn-simdfloor green; then main re-runs the 684-row comparison. The timing holds only if gcc's code stays equal to R-71's forced arm.
R-2 (kit manager, 2027-01-01 03:40): merge main d1e7c3b83 (K290, abi 123) ONCE into lane/memfn-r72. Main's text, in substance:
 - abi 124 stays R-72's;
 - the identity pins go to the last commit that moves src or the kit;
 - the shard files via `make cloud-reweight KIND=mech` and `KIND=axes`;
 - the count pins via scripts/regen_pins.py.
 Two moves your numbers meet: the range test now stands at the front of both default search bodies, and tests/codegen/manifests/m5_stage1_stamps.tsv has `^foo$` at 27549 bytes.
 After the merge: strict; test-memfn-stamps where the Mac can (test-codegen does NOT run on the Mac: K287); push. The manager sends the cloud test, recidentity and mechrows.
 The 684-row comparison is re-based on main d1e7c3b83. gcc against R-71's arm would now differ by K290's line, so the COMPARISON IS NEW-internal:
  - gcc: the default's object code == NEW's own forced arm (--memfn=walk-rotated, which is R-71's timed line in today's surroundings);
  - clang: the default == NEW's deny == main d1e7c3b83's default;
  - plus a TEXT check that NEW's forced line equals R-71's forced line after removing exactly K290's range-test line (count it per row).
 Make the script state this and why.

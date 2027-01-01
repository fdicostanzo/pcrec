# COMMON: critic round gstart-range (code), 2027-01-01

Mandate: read-only on /home/pcrec/projects/pcrec and /home/pcrec/projects/pcrec-bench; no other place. Write ONLY under R/<your lens>/ and
append to your findings file. R = /var/tmp/pcrec-pcrec/scratch/crit-gstart-range. No make, no suites, no commits, no git state changes.
No `rm` on a path holding a variable, a glob or `$(...)`, and never `rm -r` (use fresh directories). Kill only your own processes, by PID through
/home/pcrec/projects/pcrec/scripts/safekill. Nothing from the internet. Do not open PCRE2 source. Use absolute paths, never a bare `cd X && ...`.

SUBJECT 345d07208, BASE b7e963b89 (merge-base with main 608bfd26b, whose later commit touches documents only; trial merge is clean).
Read the diff: `git -C /home/pcrec/projects/pcrec diff b7e963b89 345d07208 -- src docs/spec docs/dev/history tests/base tests/codegen tests/mech/sabotages tests/rxtsource tests/memfn | cut -c1-900`
(some lines are very long; keep the cut). Everything else in the diff is denied or generated (tests/ci/cloud_mech_shards.tsv).

What it is for: docs/spec/match_api.md section 3.1 paragraph 6: "**`startpos > n` returns `0`.** Every position at or beyond `n` counts as a character
boundary." The change, in `emit_attempt` (src/gen/emit_dfa.c): where the BOUND row's `u.bound.one == CAND_ONE_FROM` (the `gstart` row: every branch
needs `\G`, or a compound part's one attempt) it emits `if (search_from > subject_length) return 0;` before the attempt loop. Its comment: "The loop's
own test sees to that where the bound is the subject's end or offset 0; `gstart`'s bound is the start itself, so it takes the range guard."
Plus abi 122 -> 123 and its readers, 8 blocks in tests/base/startpos.rxt, rows S6120 and S6121, moved census pins.

Trees (built, read-only): subject R/borrow.2dec4127, base R/borrow.ec2e0be7, S6120 planted R/borrow.9241026e, S6121 planted R/borrow.41006717.
Each has build/pcrec. Example: `R/borrow.2dec4127/build/pcrec -p rx --features all,bool-ops [flags] -o X.c --pattern 'PAT'` (single quotes).
Kit: `python3 -I R/kit/beyond.py PCREC FRESH_DIR PATTERNFILE --flags='-e utf8' --flags='' --jobs 3` (its header says what it asks; ASan+UBSan;
the digest covers starts 0..n; FRESH_DIR must not exist). R/kit/corpus_G.txt holds the 128 corpus patterns with \G, R/kit/corpus_all.txt all 7479.
Cap per critic: 900 pcrec compiles, 3 jobs at once, every batch under `/home/pcrec/projects/pcrec/scripts/watchdog -s 600 -m 4g -S <lens> -- ...`.
The coordinator itself runs the kit over corpus_G.txt with several flag sets and over a sample of corpus_all.txt: do not repeat that.

Rules to review against: docs/dev/guide/coding.md, critics.md, style.md; docs/spec/match_api.md section 3; src/gen/CLAUDE.md; docs/dev/learnings.md section 3.

DENIED (exclude from every read, grep and git diff): docs/dev/lanes/k290*, docs/dev/known_issues.md (its K290 entry), worktrees/ (all), branch lane/walkerc,
docs/dev/wake.md, docs/dev/owner.md, docs/dev/dev_journal.md, docs/dev/reviews files about this subject, commit message bodies (subject lines only),
box queue and job logs, R/.coord/, R/probe/, the other critic's folder, the session's task directory.

Findings file: R/<lens>/findings.md, already there with headings. APPEND findings under `## Findings` as you go (the first before your tenth tool call),
id <LENS>-n, CONFIRMED (input, command, observed vs expected) or SUSPECTED (what would confirm it), severity (answer / memory / speed / size /
maintenance / doc), effort, blast radius, file:line, whether the defect is NEW in the subject or OLD. Under `## PROBED-AND-HELD` say what held, with case
counts. Last act: a `CRITIC COMPLETE` line under `## End`. Then `/home/pcrec/projects/pcrec/scripts/lanecheck --dir R --deliver R/<lens>/deliver.txt <lens>`
must print DONE rc=0 (rc=1 is a failure; fix what it says). Final reply at most 150 words. Budget: about 25 minutes.
If you catch yourself confirming what this file says, test it instead: the comment quoted above is a claim, not a fact.

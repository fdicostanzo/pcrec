LANE freshtext (opus): unit C timed on texts the processor has not learnt by heart, and the word-list mend as a trial arm

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec (pcrec-bench read-only); scratch only under $PCREC_TMPDIR/scratch/freshtext/. Worktree: worktrees/freshtext (branch lane/freshtext, from lane/wordcause c6e4291ac, which holds unit C 24dba90f4).
WHY: wordcause_report.md. Unit C's evidence (onewriter_evidence, onewriter2_evidence, walkerc_evidence: arms.py, drv.c, time.py) times `M`, `L`, `E`: up to 64 short texts, called again and again. The processor learns their branches. On the word lists that hid a loss of 13 to 31 % on 21,000
different pieces of 31 bytes (P31). Nobody knows whether the same holds for the OTHER patterns unit C moves, and the go for unit C (D255) rests on those numbers. Job 110-walkerc-time-gcc stays queued as it is.
DO:
 1. THE JOB. The same population as job 110 (pop.json, 703 entries, 150 with `&`, the 12 lists), the same verdict classes, but texts that come once: for each pattern enough different short texts that the processor cannot learn them (derive the number: show on 3 patterns how cycles and wrong guesses a call rise with
    64, 1,024, 8,192, 32,768 texts until they stop rising), from the pattern's own walk and from prose, matching and failing kinds apart, in one shuffled order that is the same for every arm. Arms: main c51bc6c0a, unit C, a twin of each.
 2. THE THIRD ARM, a TRIAL in scratch (nothing under src/): unit C with wordcause's mend as a source patch applied in a borrowed tree: way_forms[] row `table`, stay_forms[] row `way` with the weighed condition (limit 0.9, 5 ways, default byte rates; no rates under -e utf8: today's text), entry by an address. Its answers
    checked as arms.py checks them. Count which patterns it moves beside the lists, the range (limits.py) and gcc's time. If the patch is not done by 17:30, queue the job without it and say so.
 3. THE RULE, committed before any cycle of the job: walkerc's VERDICT_RULE.md marks, by class, with the noise from the twins; what "unit C stands", "unit C with the mend stands" and "unit C falls" mean. The reader (ana) prints one verdict line a class and one in all.
 4. Queue it: building today in its own step; the timed part only measures, one core, `boxqueue: not-before 2027-01-02T01:45`, name 112-walkerc-fresh-gcc, cap 3600, estimate under 30 minutes, ready check as in job 110.
 5. LIST, reading only: which decisions of the last two weeks rest on a few short texts repeated (D253 to D258, the group step, K290, R-72)? One line each: the texts used, how many, whether a loss could hide. No re-timing.
NO BUILD GO. lane/walkerc is not touched.
BOX: shared by day; the kit's jobs 104 and 105 and lane r69pins use it. At most 8 cores, builds under scripts/boxlock. Nothing of yours runs after 19:45 but the queued job.
POPULATION: job 110's (it holds `A&B` and `&~`).
STOP RULE: a wrong answer in any arm: stop and report at once.
DELIVER: docs/dev/lanes/freshtext_deliver.txt (written). End only on `lanecheck: DONE rc=0`.
REPLY: under 1.5k chars, a SendMessage to the manager, complete on its own, then END.

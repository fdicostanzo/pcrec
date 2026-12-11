CRITIC L0JOB (harness fidelity; opus): r217 memfn-classjump2. URGENT LENS.
Read /var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/COMMON.md FIRST and obey it (scope mandate, denylist, append-only findings file, no make, no timing).
Your lens dir: /var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/l0job/ ; your findings file (exists; APPEND): /var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/l0job.md

CONTEXT: class_jump/linux_job.sh (job 300-classjump-dirtime, §4.2 L0, §4.4) is ALREADY QUEUED on the Linux box
(Zen 4, gcc, taskset) at c5f7a1bdf, to run at 01:00 on 2026-12-12. R-12: it must be FINAL. A defect you find in it
is URGENT: append it to your file AT ONCE, each defect its own append, with "URGENT-L0" in its title, before you go on.

ONE QUESTION: Run on the Linux box as queued, does the L0 job produce, for EVERY cell/arm/regime that decide.py and
poshead.py read, a timing of the thing the design gates, and FAIL LOUDLY (a "classjump-dirtime: DONE rc=1" last line
the queue can read) on anything missing, crashed, mis-built or answer-wrong?

Trace one cell end to end (e.g. c4ah4t at h32, and bp at d16): source -> splice/render -> x86 table injection ->
compile flags -> artcheck (does it check THIS binary against cases at THIS K? how many cases per cell?) -> time.sh
manifest -> decide.py/poshead.py parse. Check: the default TREE and what the queued job runs against; whether every
early-exit path ends with the expected DONE line; set -u / pipefail gaps; Linux-only commands and spellings
(taskset, timeout, sed, python3 -I, gcc vs gcc-16, bash version); EST/CAP vs the work; CPU_PIN; the REHEARSAL's
coverage (which paths it skipped: MODES=rand, one round, --min-rounds 1); counts on the box's libc (count/cjcount
argument lists vs decide.py's parse); every output file decide.py and poshead.py need.

You MAY run the rehearsal ONCE (plumbing only, under Rosetta), in the BACKGROUND (never a blocking foreground call),
polling its output:
  PCREC_TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/l0job CLASSJUMP_TREE=/Users/claude/pcrec/worktrees/crit-memfn-classjump2 CLASSJUMP_REHEARSE=1 CLASSJUMP_CC="clang -arch x86_64" timeout 3600 bash /Users/claude/pcrec/worktrees/crit-memfn-classjump2/docs/design/memfn/class_jump/linux_job.sh
and its --dry-run. Do not modify the job; to test a failure path, copy the job into your lens dir and plant there.
Cap: 50 extra compiles.

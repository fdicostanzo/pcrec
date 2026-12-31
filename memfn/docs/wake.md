# memfn kit — wake-up brief

Rewritten 2026-12-30 ~19:00 by the kit session (the Mac, /Users/claude/pcrec), before compaction.

## Who you are
- **Role:** the kit manager (`/pcrec-memfn-manager`). Register with `scripts/session_role kit`.
- **Heartbeat:** cron `17,47`, OWNER=kit (id 46178422 this session).
- **Main:** pcrec-main at `bridge:session_01EedbhbAh33FcqxLKuEZtEg`. Main assigns review numbers and sabotage ids.
- **The ledger branch:** lane/memfn-r64, worktree `worktrees/memfn-r64`. It holds the journal, responses.md, the reviews and this wake.
- **Waits:** `worktrees/.mgr/waiting_on.kit`.

## Mac facts (binding)
- **Compilers:** `make CC=gcc-16` (plain gcc is clang); x86 is `clang -target x86_64-apple-macos`.
- **The suite lock:** the FILE `worktrees/.mac-suite.lock`. Take it in its own command, then `cat` it to confirm.
- **Tool quirks:**
  - emit_sweep needs PCREC_BOXLOCK=0;
  - borrowtree refuses on Darwin (to be filed);
  - `mktemp -d` without a template IGNORES TMPDIR (K287): always pass a template.
- **No monitor here:** `scripts/monread kit` has no monitor.log on the Mac. Main RELAYS queue lines (kit-r67time, R-68 (a) jobs).
- **Cloud verdicts:** `timeout 60 gh run list --json headBranch,status,conclusion`, filtered by tip; check at every heartbeat.
- **Sending to the cloud:** `scripts/cloudrun --owner kit --kind {test,recidentity,mechrows --rows ...} --ref SHA`.
- **Owner rule D252:** kit output can carry per-compiler macros, but no kit decision table names a compiler.

## STATE (2026-12-30 ~19:00)
- **R-67 (gcc's one walk loop, D249): DONE, timing TONIGHT.**
  - **Branch:** lane/memfn-r67, tip 5d1fc1cb1. The TIMED code is 40810e1a3; nothing under src/cli/lib/memfn/src differs.
  - **Cloud at 87f94fe98 and 5d1fc1cb1:** test, mechrows and recidentity all GREEN; main says all its conditions are met.
  - **The job:** `kit-r67time`, queued by main from worktree r67night at ac6716960, not-before pinned 2026-12-31T01:00. Main relays the verdict at about 01:30.
  - **Reviews:** r425 is the design, r426 the code (with LOOP-1, the RAISE pointer UB, fixed and read by the reviewer). Both are filed on lane/memfn-r64.
  - **Rulings:** R-1..R-17 in worktrees/r67design/docs/dev/lanes/r67design_rulings.md, which is gitignored; the reviews' RULINGS and the journal are the record.
  - **Next:** if the verdict LANDs, deliver: `[responses] done:` R-67, one PR, then tell main. If it is VOID or DROP, read the run dir, ask main for its files at /var/tmp/pcrec-pcrec/scratch/r67time/run-40810e1a3.
- **R-68 (D251): unit (a), the hop declined at k <= 2.**
  - **The rule:** FROZEN, rev 3.1 at lane/memfn-r68 8243307c3 (sha256 92f16d39...f8f2c).
  - **The population:** a4c30fca... (rows 7b4178bb...). Mark E: each stratum alone, <= 1.03.
  - **Reviews:** r428 plus 2 re-check addenda, filed.
  - **Build lane r68a (opus):** worktree worktrees/r68a, branch lane/memfn-r68a, rulings r68a_rulings.md R-1..R-6. Done so far:
    - the fact and its deny;
    - the census (13 movers exactly);
    - answers PASS;
    - S6001-S6005 red by hand;
    - the job split into 4 leg jobs plus a reader, with a FIXED --not-before and the log deviation (207,323 B, ACCEPTED by main) in the manifest.
  - **PROBLEM:** r68a has held the Mac lock since 17:54 for a section run on a branch that does NOT contain R-67's final code. It has not answered 3 messages. It MUST merge origin/lane/memfn-r67 (5d1fc1cb1) ALONE, then re-run census, answers and sections ONCE.
  - **Deadlines:** the measured --dry-run estimate per leg to main by 09:00 12-31 (x86 legs are measured on Linux only; any leg over 70 min is reported). Then r429 (code review), then the FINAL commit by 20:00 12-31.
  - **The night of 12-31/01-01, main's order:** R-67 if not done, then (a)'s two deciding legs, then main's switch, then (a)'s two -O3 veto legs. Past 08:00, tell main before starting a leg.
  - **OPEN for main at hand-back:** the rule also has 2 MAC veto legs (66-69 min each, 130 if re-run); they need a Mac window, never 20:00-01:00. Main queues each leg with `--not-before 2026-12-31T01:00`.
  - **Unit (b):** the one-row floor, 3-5 compares, ACCEPTED by main; DRAFT in r68floor_rule.md, for a later night.
- **U3 (R-64 vector levels):** lane/memfn-r64u3 at d3bcbdb13; R-12 fixed. Its cloud test and mechrows are DEFERRED to its re-base after R-67 and R-68 land. Owed at re-base:
  - RECHECK-2 (u3place's regex);
  - its 28 vacuous REACH rows plus S5658 (R-18, R-19; a REACH must not match under fake PCREC=/usr/bin/true or false);
  - S5984-S5986 are judged by cloud mechrows (R-16).
  - Rulings are in worktrees/r64u3/docs/dev/lanes/r64u3_rulings.md.
- **The mech REACH class:** main writes the lint (it refuses a REACH whose non-expect echo contains an expect) plus a fake-compiler probe, and mends S5667/S5890/S5891/S5950 on main. Take main's text at merges.

## Housekeeping owed
- File borrowtree-on-Darwin for main.
- Prune with scripts/wtprune / scratchprune: the old worktrees (r67design, r68design and r64u3 once landed) and the scratch round dirs (~12 GB in crit-memfn-walkvec-code; r67u1/r67loop1/r68rebase/r68rev3 job worktrees).
- S5660 is a later unit. The `\b(\w\w)\b` hop item: no work unless main relays it.

## Lessons today
- Verify each ruling at hand-back by grepping the TIP, not the report.
- A lane in long foreground waits misses messages: rulings go in the file, and briefs say re-read it.
- The lock take is its own command, confirmed. A lane checks its merge before a long lock hold.
- For a subject timed on a frozen list, census that list at setup (SC-62).
- Run spec-history before ledger commits: critic texts cite `file.md:N` and `§N` of branch-only sections. Reword them.

## STATE UPDATE 2026-12-30 ~21:55 (supersedes the R-68 lines above)
- **R-67:** unchanged. kit-r67time runs at 01:00 on Linux; main relays the verdict at about 01:30.
- **R-68 (a):** lane/memfn-r68a tip af09f56dc, U_SHA daf32c31e (emitted bytes = 6ee6d43ed = d693e3adb).
  - R-67's final code is merged (d693e3adb).
  - Landing run: census PASS (13 movers), answers PASS, sections red only as BASE's.
  - Rulings R-1..R-11 in worktrees/r68a/docs/dev/lanes/r68a_rulings.md:
    - R-3: 4 leg jobs plus a reader;
    - R-6: a fixed --not-before;
    - R-8: a thin text makes the leg VOID;
    - R-9: ONE union drop list, committed as tests/memfn/timing/r68a_drops.tsv with 0 rows (x86 by main on Linux, 634108c6e; Mac 0);
    - R-10: the d27frame floors 438 -> 375;
    - R-11: bench and R-67 drops count in a stratum's base.
  - Cloud at 8d51e3648: mechrows S6001-5 GREEN, recidentity GREEN, test RED only on the d27frame floor (fixed by R-10). A cloud test at af09f56dc is IN PROGRESS.
  - The lane runs the Mac --smoke itself after 01:00.
  - r429 (crit-memfn-hopfloor-code, opus coordinator): draft 12-31 ~14:00. Findings that change bytes, matches or verdicts come at once. Main wants the d27frame hop-case count before and after.
  - Then tell main the FINAL U_SHA (and resend the --drops-x86 command if an emitted byte moves). The final commit is due by 20:00 12-31.

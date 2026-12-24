# Findings: measurement

## Findings

All made-up outcomes: `python3 M/synth.py SCRIPT [OUTCOME]` (M = this dir; the script's own main() with `go`, `make`, `cost` replaced).
Outputs: synth_orig.txt (as delivered), synth_edit.txt (edited copy). Instruction counts of the 72 real cells x 3 arms: instr.tsv (instr.py). No wall timing was done.

**MEASUREMENT-1 CONFIRMED, design (the job cannot be queued), effort: one line.** line_timing_job.sh:6 finds its scripts by `$(dirname "$0")`.
boxqueue copies the job file and runs the copy (scripts/boxqueue:1047 `inc=$Q/.incoming/...; cp "$f" "$inc"`; :729 the `.work` snapshot). Command: copy the original job
into another directory, `bash COPY --dry-run`. Expected the declarations, observed `missing script or prototype`, rc=1. From its own directory it passes, so the
lane's dry run could not see it. The sibling wclass_timing_job.sh uses an absolute E.

**MEASUREMENT-2 CONFIRMED, design (data lost), effort: small.** line_timing.py:80-81 opens the raw file only after the last of the 72 cells. Outcome `crash` (one
`go` fails at call 2000): exception, files in the work dir: none. A cap kill or a 300 s timeout ends the same way. Edited copy: 87,548 bytes kept.

**MEASUREMENT-3 CONFIRMED, design (no other rule can be read later), effort: small.** The raw tsv holds 3 medians and one absolute time a cell. Absent: every round's value, order,
repeats, absolute step/index/null times, C sizes (G is only in timing.txt), build hash, compiler hash, gcc version, load over time. Edited copy writes them, one line per run.

**MEASUREMENT-4 CONFIRMED, design (a stopped run reads as good), effort: small.** The job prints `tail -n 1`, the VERDICT line. With every class HELD (`allheld`, all 5x), with
3 CONTRADICTS lines, it says `VERDICT: good run; nulls in band 72 of 72`. Likewise `own6`, `nonmono`, `swappedC` (C sizes swapped, no line anywhere). HELD, CONTRADICTS and UNIT are not in it, and
LINES is computed from HELD classes with no mark, though section 3.3 says such a class's "verdict is held".

**MEASUREMENT-5 CONFIRMED, design, effort: one line.** The D227 check is one-sided. D227 add. 1: "`speed` ONLY the huge ones". Script line 34/87-89 (and section 3.3) test only that
speed steps `\p{L}` and `\p{Xwd}`. Outcomes `clean` (speed line 32), `own6` and `swapped` (4) step `\p{Lu}` and even `[^a]` (own6, swapped) at speed: no CONTRADICTS.

**MEASUREMENT-6 CONFIRMED, design: MAIN TO RULE BEFORE THE RUN.** L, the median over 4 texts, hides a loss on the class's own language. Model "own text 3.9x, other three 1x": L = 1.00 for
every class, all four lines are 4, nothing HELD (3.9 < 4). At 6x (`own6`) the stop catches it, the lines are still 4.
In the real cells 15 of 72 (text, class) pairs have step/today <= 1.05 in instructions (no member to step); `\p{Greek}`, both Han classes and `\p{M}` have two such texts of four.
So L depends on whether the class holds Cyrillic (ru is always a text): in counts `\p{Greek}` 2.0, Greek+Cyrillic 5.3, `\p{Han}` 2.3, Greek+Cyrillic+Arabic 6.1. At `balanced` that makes 26, 31, 48 accepted and 33, 56, 62 not.
Candidate replacement (tested, line_timing_ownloss.py), line 82:
  old: `Lo = {p: st.median(T[p, l][1] for q, l in cells if q == p) for p, _ in PT};`
  new: `Lo = {p: max(T[p, own][1], st.median(T[p, l][1] for q, l in cells if q == p)) for p, own in PT};`
Effect with counts as losses: min-size 12 -> 22, size 22 -> 28, balanced 68 and speed none unchanged. With the 3.9x model: lines 12, 22, 52, none.

**MEASUREMENT-7 CONFIRMED (counts), design: what known data already say.** Instruction ratios fed to the rule as stand-in losses: lines min-size 12, size 22, balanced 68, speed NONE;
CONTRADICTS D227 at `speed` for `\p{L}` and `\p{Xwd}`, at no other position; unit holds; all 18 patterns HELD (32 of 72 cells over 4).
`speed` needs L <= 4.11 for `\p{L}` (counts 7.5) and <= 3.40 for `\p{Xwd}` (counts 6.0). `\p{Xwd}` is last by cost, so if it alone is refused, `speed` has no line (outcome `xwddear`, 3.7x everywhere).
Not decided: time is not instructions, and the time ratio must be about 0.55 of the instruction ratio for `speed` to pass. But main should expect a STOPPED run and an owner question, not four numbers.
Alternative statistics on the same counts (alt.py): own text 22/28/68/none; worst text 22/40/104/none; without ru 12/22/68/none. `balanced` and `speed` barely depend on the choice; the size positions do.

**MEASUREMENT-8 SUSPECTED, maintenance, effort: one line.** The --ready gate searches the queue to depth 2 and does not exclude `.work`, where left-over files do occur (seen now: `805-rulepilot-time2.c07.plan.3878414`).
A left-over named for pair-timing or wclass-timing would hold the job for ever, and `patience none` reports nothing. Would confirm: such a file present. Also: a job NAMED `*wclass-timing*` or `*pair-timing*` waits for itself; use e.g. `wideline`.

**MEASUREMENT-9 CONFIRMED, doc.** Section 3.3 does not say what happens when every class is accepted, or when the dearest is not (the docstring does: half the cheapest cost; no line).
Half the cheapest gives 4, which steps classes of cost 5 to 7 that were never timed (premise.tsv has `\p{sc:Hebrew}`, cost 6: 38,077 to 35,687 bytes).

**MEASUREMENT-10 CONFIRMED (read), speed of the instrument, small.** Repeats come from ONE one-pass run (line 76), so a slow reading there gives runs far under the promised 15 ms, unseen. The edited copy records `reps` and `ms`, so it can be seen.

## PROBED-AND-HELD

- Rule from the text (rule_text.py, written before reading the script) against line_of: 400,000 random tables of 1 to 14 classes, cost 2 to 900: 386,730 same, 12,569 all accepted (text silent), 701 differ.
  The two differing cases printed both have equal costs (ties, where the text gives no order); I did not check the other 699. The 14 frozen classes have no equal costs. Lines never fell as the dial rose (0 of 100,000).
- 13 made-up outcomes on both scripts. One round x10 and one noisy cell: lines unchanged. Nulls at 12% noise: NO READING. Equal costs: no crash.
- Arms swapped: a wrong FORM is refused at build (line 49). Swapped times (`swapped`) were not noticed by the original; not reachable from the code as read.
- Time: 72 cells x 4 arms x 11 rounds from instr.tsv at an ASSUMED 1, 2 or 4 instructions a cycle: 80, 69, 63 s, plus about 4 s of builds when cached. Far inside 1200.
- Paths: keep_timing.py and keepverdict.py exist in main's tree and in the lane worktree; the needed sentence files exist. The evidence directory is NOT on main now. The job depends on scratch/wclassdesign and scratch/langtext/cv.
- --ready now answers `pair-timing goes first`, rc 75. A VOID or an exception reaches timing.txt (2>&1), and its last line is what the job shows.
- Edited copy --check: identical to line_check.txt but for the seconds. Edited job, copied elsewhere with E on the round's tree: --dry-run rc 0. The edited --run path ran only with made-up times.
- Witnesses: smallest `[^a]+` (cost 8), largest `\p{Lu}{1,20}` (sum 1480); 54 builds, all already cached.

## Verdict

**RUN AFTER THESE EDITS.** The protocol (one compiler, form the only difference, interleaved, nulls) is sound and it finishes. As delivered the queue refuses the job, a failure loses all data, and a stopped run reads as good.

MUST:
1. line_timing_job.sh line 6, absolute E (M-1). The evidence directory must be on main first; if it is not merged, use the lane worktree's path and keep that worktree.
2. line_timing.py: stream the raw file, per run (M-2, M-3).
3. line_timing.py: HELD, CONTRADICTS and UNIT in the VERDICT line (M-4).
4. line_timing.py: the upper side of D227 at `speed` (M-5).
5. A ruling by main on L (M-6), before the run: keep the median, or take the one-line replacement above. It is NOT in the edited copy.

NICE (in the edited files): name the null cells out of band; the wider --dry-run file check; the --ready search in pending/ and running/ only (M-8). Text of section 3.3 for M-5 and M-9.

Edited files: M/line_timing_edited.py, M/line_timing_job_edited.sh. Exact text, line_timing.py (`<` old, `>` new):

```diff
20c20
<   verdicts are printed as HELD; a line that contradicts the ruled direction (speed steps L and the word set; balanced also Lu and P) is
---
>   verdicts are printed as HELD; a line that contradicts the ruled direction (speed steps L and the word set; balanced also Lu and P; or speed steps Lu or P: D227 says ONLY the huge ones) is
22a23,24
>   The VERDICT line counts all three; while one is not zero the lines are printed as a READING, not as the numbers.
> RAW: every single run is one line of line_raw_<UTC>.tsv, written as it is taken; the medians go to line_cells_<UTC>.tsv.
34c36
< K = {"min-size": .25, "size": .5, "balanced": 1, "speed": 2}; WANT = {"speed": [r"\p{L}", r"\p{Xwd}"], "balanced": [r"\p{L}", r"\p{Xwd}", r"\p{Lu}", r"\p{P}"]}; SIZE = 1 << 19; OUT = 4.0
---
> K = {"min-size": .25, "size": .5, "balanced": 1, "speed": 2}; WANT = {"speed": [r"\p{L}", r"\p{Xwd}"], "balanced": [r"\p{L}", r"\p{Xwd}", r"\p{Lu}", r"\p{P}"]}; NOT = {"speed": [r"\p{Lu}", r"\p{P}"]}; SIZE = 1 << 19; OUT = 4.0
74c76,80
<     names = ("today", "step", "index", "today2"); T = {}; load0 = open("/proc/loadavg").read().split()[0]
---
>     names = ("today", "step", "index", "today2"); T = {}; load = lambda: open("/proc/loadavg").read().split()[0]; load0 = load()
>     stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()); out = work + "/line_raw_" + stamp + ".tsv"; raw = open(out, "w", buffering=1)
>     raw.write("# %s; compiler sha256 %s; cpus %s\n" % (subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0], hashlib.sha256(open(PROTO, "rb").read()).hexdigest()[:16], sorted(os.sched_getaffinity(0))))
>     for (p, a), (d, b) in X.items(): raw.write("# build\t%s\t%s\tcost %d\tC bytes %d\t%s\n" % (p, a, C[p], b, os.path.basename(d)))
>     raw.write("pattern\ttext\tround\tslot\tarm\treps\tms\tload\n")
78c84
<             for k in range(4): a = names[(i + k) % 4]; t[a].append(go(x[a], F[l], n[a])[0])
---
>             for k in range(4): a = names[(i + k) % 4]; t[a].append(go(x[a], F[l], n[a])[0]); raw.write("%s\t%s\t%d\t%d\t%s\t%d\t%.6f\t%s\n" % (p, l, i, k, a, n[a], t[a][-1], load()))
80,81c86,87
<     out = work + "/line_raw_" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + ".tsv"
<     open(out, "w").write("pattern\tcost\ttext\ttoday_ms\tstep/today\tindex/today\tnull\n" + "".join("%s\t%d\t%s\t%.4f\t%.3f\t%.3f\t%.3f\n" % (p, C[p], l, *T[p, l]) for p, l in cells))
---
>     raw.close()
>     open(work + "/line_cells_" + stamp + ".tsv", "w").write("pattern\tcost\ttext\ttoday_ms\tstep/today\tindex/today\tnull\n" + "".join("%s\t%d\t%s\t%.4f\t%.3f\t%.3f\t%.3f\n" % (p, C[p], l, *T[p, l]) for p, l in cells))
87,89c93,95
<     for n, w in WANT.items():
<         for c in w:
<             if lines[n] is None or C[c + "+"] <= lines[n]: print("CONTRADICTS D227: %s does not step %s" % (n, c))
---
>     con = ["%s does not step %s" % (n, c) for n, w in WANT.items() for c in w if lines[n] is None or C[c + "+"] <= lines[n]]
>     con += ["%s steps %s too" % (n, c) for n, w in NOT.items() for c in w if lines[n] is not None and C[c + "+"] > lines[n]]
>     for q in con: print("CONTRADICTS D227: " + q)
91,92c97,100
<     good = sum(.95 <= T[c][3] <= 1.05 for c in cells); ok = good >= .95 * len(cells) and not bad
<     print("VERDICT: %s; nulls in band %d of %d; load %s to %s; %.0f s; %s" % ("good run" if ok else "NO READING", good, len(cells), load0, open("/proc/loadavg").read().split()[0], time.time() - t0, out))
---
>     good = sum(.95 <= T[c][3] <= 1.05 for c in cells); ok = good >= .95 * len(cells) and not bad; held = len({q for q, _ in over}); stop = held or con or len(wrong) >= 2
>     for c in cells:
>         if not .95 <= T[c][3] <= 1.05: print("NULL OUT OF BAND: %s on %s %.3f" % (*c, T[c][3]))
>     print("VERDICT: %s; held %d of %d patterns, contradicts D227 %d, unit %s; nulls in band %d of %d; load %s to %s; %.0f s; %s" % ("NO READING" if not ok else "good run, STOPPED: the lines are a reading, not the numbers" if stop else "good run", held, len(PT), len(con), "WRONG" if len(wrong) >= 2 else "holds", good, len(cells), load0, load(), time.time() - t0, out))
```

line_timing_job.sh:

```diff
6c6
< E=$(cd "$(dirname "$0")" && pwd); S=/var/tmp/pcrec-pcrec/scratch/wclassdesign
---
> E=/home/pcrec/projects/pcrec/docs/dev/lanes/wclassdesign_evidence; S=/var/tmp/pcrec-pcrec/scratch/wclassdesign
10c10
<         [ -s "$E/line_timing.py" ] && [ -s "$E/wc_common.py" ] && [ -x "$S/proto/build/pcrec" ] || { echo "missing script or prototype"; exit 1; }
---
>         [ -s "$E/line_timing.py" ] && [ -s "$E/wc_common.py" ] && [ -s "$E/../keepbyte_evidence/keep_timing.py" ] && [ -s "$E/../looklocdes5_evidence/keepverdict.py" ] && [ -x "$S/proto/build/pcrec" ] || { echo "missing script or prototype"; exit 1; }
17c17
<             if [ -n "$(find "$Q" -maxdepth 2 -name "*$k*" -not -path '*/done/*' -not -path '*/failed/*' -not -path '*/.state/*' 2>/dev/null)" ]; then echo "$k goes first"; exit 75; fi
---
>             if [ -n "$(find "$Q/pending" "$Q/running" -maxdepth 1 -name "*$k*" 2>/dev/null)" ]; then echo "$k goes first"; exit 75; fi
```

## End
CRITIC COMPLETE

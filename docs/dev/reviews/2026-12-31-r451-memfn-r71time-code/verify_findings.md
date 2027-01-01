# verify r451

## Verdicts
### RULE-1 HOLDS
Read r71t_read.py l.120-200 (judge l.~118-140; fin fold l.176-178: `elif fin == 'HOLDS' and fin_f != 'HOLDS': fin = fin_f`, so a FRESH FAILS never reaches a non-HOLDS fin). Re-ran: `python3 -I rule/tools/craft.py verify/craft <r71t_read.py>`. C1 observed: `VERDICT r71 gcc-16 VOID prose` / `VERDICT r71 gcc-16 FRESH FAILS 1` / `VERDICT r71 FRESH FINAL FAILS 1` / `VERDICT r71 FINAL VOID gcc-16:prose`. Control C4 (loss on an old row): `FRESH FINAL HOLDS`, `FINAL VOID gcc-16:prose` (correct).
Rule text: §Marks 3 (l.112-115): "judged again ALONE by marks 1 and 2 and the VOID rule (their own VOID, over their own cells)... A loss on a fresh row is a loss of mark 1 as well (its rows include them), so the FRESH line can only add a VOID, never lift a FAIL." Mark 1 (l.110): "One loss on gcc (on a text that is not VOID) is a FAIL." Applied to the fresh rows alone (own VOID), the C1 loss is a FAIL on the FRESH line. Closing-line sentence (l.139-142) only says a FRESH STOP -> STOP and a FRESH VOID (no leg FAILS) -> VOID; silent on a FRESH FAILS. So the rule text as a whole (ALONE by mark 1 + PRECEDENCE FAIL > VOID, "never re-run") demands FAILS; the reader yields VOID. The sentence "can only add a VOID, never lift a FAIL" is false as a premise: the fresh line CAN carry a FAIL the whole leg lacks (the whole-leg loss is "on a VOID text"). Reader diverges from rule intent; rule is ambiguous at best.

### RULE-2 HOLDS
Re-ran same craft. C2 observed: `VERDICT r71 FRESH FINAL VOID gcc-16:shfox clang:source` then `VERDICT r71 FINAL VOID clang:source`. Reader l.176-178 folds fin_f only when fin == 'HOLDS'. Rule l.139-141 says closing VOID names `<leg>:<texts>` and "that leg is re-run once"; gcc's fresh VOID is dropped. Doc/procedure defect confirmed (rule l.141-142 says a FRESH VOID makes the closing VOID, but does not say the texts are named when another VOID exists).

### RULE-4 HOLDS
`git -C /Users/claude/pcrec show be94f8968:docs/dev/lanes/r70time_rule.md` (saved verify/r70rule.md) §Before the timing l.53-55: "Before the job (the lane, the Mac; main's compile-only command on Linux): the static count (`jumps.py`) gives N one taken jump a byte; answers equal in all arms under every compiler with guard pages and every subject of 0 to 3 tokens (`answers.sh`)."
R-71 (docs/dev/lanes/r71time_rule.md l.74-76): "Before the job (the lane, the Mac): the job's build over all 684 rows on gcc-16 and clang (census and answers, 0 not-ok; `r71_evidence/time/build.mac.txt`)."
The jumps.py / answers.sh pre-checks are gone. `grep -rl "answers.sh\|jumps.py"` over r71_evidence, the rule and jobs -> only r71_evidence/sread/sread.sh, which imports R-70's jumps.py for the exp1 stop CENSUS on the 556 rows (l.5,14), not a pre-check of the 684 timing rows; no R-71 evidence replaces the guard-page / 0-3-token answers check or the static taken-jump count, and the 128 fresh rows get neither. The rule's "What differs" list (l.190-198: items 1-5) does not name this, and l.197-198 "Everything else ... is R-70's frozen text" is false for that section (plus other diffs: `diff` after name normalisation shows 220 changed lines). Doc holds.

### RULE-3 HOLDS
Reused rule/st (copied to verify/st; no recompile). `python3 -I rule/tools/mut.py <r71t_read.py> verify/st no178` -> final line `selftest: 27 of 27` (l.178 deleted, selftest still all green). `... ownvoid` (FRESH VOID read over all cells) -> `selftest: 27 of 27`. Both mutants unreversed; matches the critic (original 27/27).

### RULE-5 HOLDS
`grep -n "R-10\|R-6\b\|R-11"` on r71time_rule.md / the jobs: rule l.101 "R-10", l.159 "R-6: no window", jobs l.12/19/23 "R-11", "R-6". `grep -c "^R-" r71_rulings.md` -> 1 (only R-0). In r70_rulings.md (be94f8968): l.17 R-6 "the owner lifts the 20:00-01:00 hold for THIS night only", l.37 R-10, l.38 R-11. So the bare ids are R-70's. Trivial doc.

### FORM-1 HOLDS
Read tests/mech/sabotages/S6030_hit_stream_at_pf.sh l.12: SAB_REACH compiles `\d[a-z]+\d` WITHOUT the lever and greps the plain `while (scan_position < ...) scan_position++;` loop. Ran kit/run.sh on pattern `\d[a-z]+\d`, counting that grep: `subject []: 1`, `subject [--memfn=walk-rotated]: 1`, `plant:S6030 []: 1`, `plant:S6030 [--memfn=walk-rotated]: 0`. The default-artifact probe prints on plant and clean alike; only the lever discriminates. S6034's probe (l.12) greps `!rx_landmark_bytes[subject[landmark_position]]`, which is in both loop forms (by reading, not run). Only S6030 compiled-and-grepped (4 compiles).

### FORM-3 HOLDS
Subject build, pattern `\p{Lowercase}+\p{Uppercase}`, count of `__builtin_expect(landmark_position < subject_length` lines: `--memfn=no-walk-rotated --memfn=walk-rotated` -> 1 (rotated); `--memfn=walk-rotated --memfn=no-walk-rotated` -> 0; `--memfn=no-walk-rotated,walk-rotated` -> 0; lone `--memfn=walk-rotated` -> 1. cli.md l.309 [1.16¶4]: "on the command line the later flag wins". registry.md l.188 says the deny wins over the force flatly (tuning.md section 2.66 of lane/memfn-r71 per the finding, not re-read). Doc-precision only; conforms to the cli.md contract.

### DRAW-1 HOLDS (minor, as graded)
gen_pop.py l.39-45 `seen` ignores the git rc, uses `':!' + own` with own = os.path.relpath(out, repo) (gen_pop71.py l.35). Ran `git -C drawrepo grep -F -l -e 'a(b|c)+d' HEAD -- . ':!../../../x/out.tsv'` -> `rc 128 stdout '' ... fatal: ... is outside repository`; same with `':!x/out.tsv'` -> rc 0, stdout `HEAD:CLAUDE.md...`. So OUT outside REPO makes seen() False for every pattern. The lane's draw had OUT in REPO (not re-verified here).

### FID-1 HOLDS (low, as graded)
r71t.py l.180-182: census/ta.c is compiled with LEVER under `-p ta`; `n_rot = len(ROT.findall(tn))` counts the TIMED tn.c (generated l.177 `gen('tn',[LEVER])`, prefix tn); `back == ta` compares the census file's written-back text to ta. tn.c is never compared byte-wise to census/ta.c; equal only by compiler determinism. Not re-run via compile (read-only confirmation of the code).

## End
VERIFY COMPLETE

# r70fix: review r444's fixes to kit R-70 (the rotated landmark walk and its timing job) (kit lane, opus)

Lane r70fix, 2026-12-31, in worktree `worktrees/r70`, branch `lane/memfn-r70` from tip 02ea6bf6a. Charter: R-9
(`r70_rulings.md`), review r444 (`docs/dev/reviews/2026-12-31-r444-memfn-lmrot-code.md`, filed at c6780d90e, with its
critic texts) and its RULINGS section. Rulings applied: R-0 to R-11. No figure was read: the selftest's figures are the
stub's, the copy proof runs no program. The rule stays DRAFT (only the kit writes FROZEN).

## Disposition table
| item | ruled | what landed | commit |
|---|---|---|---|
| TIMING-3 | FIX-NOW | Two LITERAL job files (`r70time-gcc.job`, `r70time-clang.job`; the symlink is gone), differing in the header's first line and `LEG=` only. Nothing from `$0` or the environment: `T=/home/pcrec/projects/pcrec/worktrees/r70`, `O=/var/tmp/pcrec-pcrec/scratch/r70time` (R-11), `LEG`/`CC` literal. `--smoke` prints every path and tool the leg reads. PROVED by `copyrun.sh` (below). | 0ee2e7a7c, 6a2902935 |
| TIMING-10 | FIX-NOW | `frozen()`: the rule's first line holds the token `FROZEN` and none of `NOT`, `DRAFT`, `UNFROZEN` (6 lines tested in copyrun); `s256` chooses its tool instead of `a \| cut \|\| b`. | 0ee2e7a7c |
| TIMING-4 | FIX-NOW | Reader: completeness from the EXPECTED key set (pop.tsv rows x the texts each row has BY ITS pop.tsv COLUMNS x ta/tb/tn x layouts); a missing row/key, an extra one, a duplicate or a wrong layout count is a STOP naming it. Groups by layout index. | 9bcda5fe9 |
| TIMING-5 | FIX-NOW (literal, agreed by main R-10) | No 3-of-4 clause: a loss at the median is a LOSS; the listing says `groups k/4` and `suspected placement` under 3. | 9bcda5fe9 |
| TIMING-6 | FIX-NOW | STOP > FAIL (a loss on a non-VOID text) > VOID > HOLDS per leg and on the closing line; a loss on a VOID text is listed, the text VOID. | 9bcda5fe9 |
| TIMING-7 | FIX-NOW | Exactly one gcc* and one clang* leg; any leg STOP makes the closing line STOP; a shared-field difference STOPs EVERY leg in either argv order; a VOID on either leg outranks HOLDS. Closing line renamed `VERDICT r70 FINAL ...` (the gcc leg's own line is `VERDICT r70 gcc ...`, which the old closing line duplicated). | 9bcda5fe9 |
| TIMING-8 | FIX-NOW | Medians rounded to 3 decimals and compared in integer thousandths. | 9bcda5fe9 |
| TIMING-9 | FIX-NOW | R70T_STUB per (arm, text, layout) (`tn@prose@0=1.5`, a later match wins; the writer's driver, read only when set); the selftest builds TWO rows with the REAL writer and runs 24 cases, one per rule and per precedence pair, incl. the BAD state a real leg reaches (no times: the STOP names the answers). **24 of 24** (`time/selftest.mac.txt`). | 9bcda5fe9 |
| TIMING-1 | FIX-NOW | `movers.py` gains `ncicbyte`, `ncicutf8` (and an arm filter); `timing1.sh` ran the census: **245 groups-off -i movers** over 7386 corpus patterns (byte 165, utf8 80; the critic's "tens" was low), appended to movers.tsv (428 rows). pop.tsv re-made: **556 rows** (was 314; the 314 come back unchanged, 3 of the 14 gain an `also` name, 242 added), sha256 `8d1a3012...cbc1b`, 4,752 cells a leg. The 242 new rows: answers equal in both arms under gcc-16, clang, clang x86-64 (guard pages, subjects of 0..3 tokens), 242 of 242; jumps NEW 1.00 on all 242 under every compiler (gcc-16 BASE 2.00 on 239, 1.00 on 3). Leg minutes scaled by rows (ESTIMATE): Linux ~17 min a leg, ~35 both. | 9bcda5fe9, the TIMING-1 commit |
| TIMING-2 | DOC | Rule: the fresh draws' commits (`9a30f1b95^`, `890c63c1e^`; checked 0 of 64 and 0 of 64 patterns tracked there), kept AS PINNED; Open item 1 answered. | 6f40dcf9f |
| CODE-1 | FIX-NOW, ids S6072, S6076 (R-10, R-11) | g2_win_gen.c: three window-site cases on the FIND/STMT/ASSIGN window control site (hit_stream 1 renders; 2 refused by the range rule; 1 on STMT/ON_MISS refused by the frame rule, each by its own message), held by EQUALITY in run_g2_win.sh (`G2WSTREAM`, 1 + 2). Rows: **S6072** plants wf_check's `kit_stream_check` call (window_check.c), detector g2win, SAB_REACH_POP; **S6076** plants window_legacy.c's `t->hit_stream` copy, detector landwalk §5 (review r444's V2: red). | 6f40dcf9f |
| CODE-2 | FIX-NOW, id S6073 (R-10) | `[M5-SEAM/DD-12(7)]` fixture `residlmwalk` (`[a-z]+[A-Z]`, `--no-captures`, next_pos:0) with its own guard (each artifact holds the rotated walk exactly once); row **S6073** plants `do lo = <prefix>_next_pos(...)` on the rotated arm; S68's comment corrected. | 6f40dcf9f |
| CODE-3 | DOC | Below, "The (B) re-pin". | this report |

## Validation (Mac, gcc-16 and clang)
- **Copy proof** `bash docs/dev/lanes/r70_evidence/time/copyrun.sh DIR` (R-11 (b); ~1 s; reads no clock, no figure, runs
  no program): each job copied to `$Q/.incoming/50-kit-r70time-gcc.PID` resp. `$Q/running/50-kit-r70time-clang/job`, run
  from `$Q/.work`; copy differs from the committed file in the T line only (verbatim at T on Linux); `--smoke` finds
  everything; `--dry-run` refuses for the freeze only; a freeze SIMULATED in the copy prints the queue declarations
  (`not-before`, `expect parts=2`, into the literal O); the FROZEN token test 6 of 6. The real `boxqueue add --no-start`
  into a scratch queue is Linux-only (boxqueue needs flock and /proc): SKIP on the Mac, **owed on Linux by main**.
  `copyrun: PASS` (`time/copyrun.mac.txt`).
- **Reader selftest** `python3 -I docs/dev/lanes/r70_evidence/time/r70t_read.py --selftest DIR`: 24 of 24.
- **G2 window** `bash memfn/tests/run_g2_win.sh` (the file the g2win suite runs): with the fix, 31822 passed, 2 failed;
  the 2 are `floor default loops report: 5 < 7` and `floor head 64 loops report: 5 < 7`, PRESENT AT THE LANE TIP TOO
  (HEAD's generator: the same two, plus the new G2WSTREAM equality red, as it must be without the cases). Not this
  lane's: the manager names it the known Mac-only floor (since 12-12). S6072 HAND-PLANTED: the range and frame cases fail
  (`not refused by wf_check's kit_stream_check`), the equality goes red (`refusals 0 of 2`), the control still renders.
  Summaries `r70_evidence/fix/g2win_*.mac.txt`.
- **S6073's detector by hand**: the fixture's emitted line edited to the plant's text: `calls_in_bodies` (the check's own
  function, extracted) counts 1 rx_next_pos where clean counts 0; the fixture guard holds 1 rotated walk in both
  artifact forms.
- **Rows**: `m6read_check_sab_anchors.py`: 2652 rows (+3), every anchor resolves; `reach_fake_all.sh S6072 S6073 S6076`
  (CLEAN = this tree): 2 probes honest, 0 vacuous (S6072 has no compile probe: SAB_REACH_POP, the S6035 shape);
  `reach_shape.py --row` ok on both probes; `check_sab_reach_arms.py --selftest` green; `cloud_population.sh` red on the
  three new ids until `make cloud-reweight KIND=mech` (done, committed), then PASS.
- **TIMING-1** (`bash docs/dev/lanes/r70_evidence/timing1.sh SCRATCH`, 16 min): `timing1: DONE rc=0`
  (`r70_evidence/fix/timing1.mac.txt`; tables `units_ncic.tsv`, `answers_ncic.mac.tsv`, `jumps_ncic.mac.tsv`). RUN UNDER
  THE MANAGER'S EXCEPTION: the Mac suite lock was held by r64u3rb2 (compile-only emit_sweep identity sweeps); the manager
  allowed this compile-only run at -j4, PCREC_BOXLOCK=0, `timeout 1200`, without writing the lock file. Copy proof re-run
  after the re-make: PASS.
- `tests/codegen/run_codegen_tests.sh` was NOT run on the Mac (its `mktemp -d` has no template and writes under
  /var/folders, the manager's caution); the new fixture's detector was checked with its extracted function instead.
- **NOT RUN (owed)**: the three rows through the matrix (`run_sabotage_matrix.sh ID`, which measures committed HEAD); three
  rows, under the BOILERPLATE's "more than three -> cloud" bar, but the Mac suite lock was held: **cloud
  `--rows S6072,S6073,S6076`** at this lane's tip, or the Mac after the lock. `make test-codegen` (the fixture's
  [M5-SEAM] section in the suite) likewise rides that run.

## The (B) re-pin (CODE-3, DOC)
R-7 and 0b4788647's subject read D207 as "a (B) re-pin in the SAME commit as the byte move". D207 says a program-only
change that moves a (B)-pinned file re-pins (B) "to that change's LAST src COMMIT" at the same abi, and a commit cannot
name its own id, so the pin always lands in a LATER commit (every SELF-PIN in run_recursion_identity.sh's history is one).
The record therefore is: **the (B) re-pin is owed with the FIRST commit after the one that moves program bytes**; here the
move was fc3a19f58 and the re-pin landed as a follow-up, 0b4788647, ten commits later (54195a131 .. 638a96ad0 each carry a
(B)-red recidentity). Why late: the lane read memfn/CLAUDE.md's "a kit byte move lands with its pins in the SAME commit",
which no commit can do for a self-naming pin, and so did not schedule it at all until the cloud run went red. The manager
may want that line and D207 reconciled (review r444's note).

## STATE AT HANDOFF
STATE: delivered. Rulings applied: R-0 .. R-11 (last: R-11); the rulings record is committed (f860e6c73, force-added:
.gitignore ignores `*_rulings.md`). Every R-9 item has landed (table above). The rule stays DRAFT (the kit writes FROZEN).
Freeze candidates: POP_SHA `8d1a30129ffb6f0513f900e6b2b8bd1972e565a789a86fe669785bd8613cbc1b`; RULE_SHA = the draft's
sha256 at this tip (in the handback); the freeze commit rewrites the first line, so the pinned RULE_SHA is the sha of the
FROZEN file, computed in that commit.
OWED: none of R-9's items. For the manager and main (not this lane's to run): the cloud `--rows S6072,S6073,S6076` at
this tip (the matrix measures HEAD; it also runs the [M5-SEAM] fixture inside test-codegen); copyrun's Linux stage
(`bash T/docs/dev/lanes/r70_evidence/time/copyrun.sh DIR` on the Linux dev box, after `scripts/boxlock run -- make -C T
-j16`), before the window.

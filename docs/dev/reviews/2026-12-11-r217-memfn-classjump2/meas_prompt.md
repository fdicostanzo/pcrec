CRITIC MEAS (measurement + simulate; opus): r217 memfn-classjump2.
Read /var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/COMMON.md FIRST and obey it (scope mandate, denylist, append-only findings file, no make, no timing).
Your lens dir: /var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/meas/ ; your findings file (exists; APPEND): /var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/meas.md

ONE QUESTION: Is every constant and decision rev 2 states as MEASURED or DERIVED (JUMP_V_K_MIN = 64, JUMP_HEAD per
class, c_s / c_b / F and "K_derived 54-64 agrees with 64", the composition default 4c as a REGIME TRADE, F-v vs
F-lane, Q-1's J-front, Q-2, POS-HEAD's §2.6a reading) RECOMPUTED by its stated script from stated cells by a stated
rule (main's R-10 F17 test: "DERIVED iff a SCRIPT recomputes it from stated cells and a stated rule, and the card
records the inputs"), and do the cells agree with the rule?

Method: FIRST implement decide.py's and poshead.py's rules from the DESIGN TEXT (§2.4, §2.5, §2.6, §2.6a, §4.2, §4.3,
§7) before reading the scripts; then diff your implementation, the scripts' docstrings and the scripts' code (a rule
the text states that the code does not apply, or the reverse, is a finding). Re-run both scripts on the committed
Mac outputs (out/rev2*_g16_*.txt, out/poshead_g16_*.txt, count_run.txt) and check every number the doc QUOTES from
them. Then DRILL each rule first-match on CONSTRUCTED outcome files (write synthetic time.sh lines): the doc's own
predicted outcome first, then adversarial ones: clean, one outlier round, A/A above spread, a never-picked candidate
added, a regime split, the K boundary moved between grid cells (is 64 merely the first grid point above 32? say what
the grid {32, 64, 128, 256, 1000} can and cannot prove), crashes on edge inputs (e.g. no d with the inequality true),
W = 32 as L0 runs it.
Also: per arm, list every axis it moves against its REFERENCE (you own "the reference of every ratio"); does every
ratio name its reference row; is F (b4b - b, i.e. against J-loop) on the same reference as c_s (J-front)? And the
cards §4.3: can each card's rule decide what the design says it decides?

No timing; no splice. Mac numbers are directional (D144 add. 1): judge the RULES and their arithmetic.

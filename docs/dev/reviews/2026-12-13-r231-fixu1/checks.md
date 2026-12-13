# CRITIC checks: fixu1 (r231)

## Findings

### CHECKS-1 (CONFIRMED, severity maintenance/doc, effort small, blast radius tests only)
Row "override: a dead group beside a node exclusion" cannot fail for its label's reason. `kit/run.sh rows base` PASSes it (BASE's `want_caps && ncap>0` spelling gives the node text too, because `!node_why` is false), and plant P3 (override reverted to BASE's test) PASSes all five rows. The row pins D67 note 1 (node text beats `--no-captures` advice), which both spellings satisfy; it does NOT discriminate the verdict. tests/core/run_core_tests.sh RF-2 row 5. Per the manager ruling the divergence is unreachable from the CLI (I swept 15 dead-group + VM-only patterns with `--engine=dfa` against P3: 15 SAME, every VM-only exclusion carries a node_why), so no harness is asked for; the finding is that the label overstates what the row guards. Suggest relabel ("node text wins over --no-captures advice").

### CHECKS-2 (CONFIRMED, severity maintenance, effort small)
Plants P3 and P4 (the override and `island_refuse` captures tests reverted to BASE's `cx->want_caps && cx->ncap > 0`) survive all five rows and every other witness I found; they differ from subject only in the ruled unreachable divergence (dead captures + non-node row excluding DFA). P4 swept: 5 patterns `(*UCP)\b(a){0}...` SAME as subject. So the two reader sites' `caps_verdict == CAPV_LIVE` switch is guarded only against P6/P7-style gross errors, not against reverting to the old spelling. Ruled (D77, manager 2026-12-12): reported as equivalent mutants, no action.

### CHECKS-3 (CONFIRMED, severity doc, effort trivial)
None of the five RF-2 rows exercises `island_refuse`. P7 (`if (0)` in its captures test) survives all five rows, but IS caught outside them: tests/reject/run_reject_tests.sh:1085 and :1787 (`(*UCP)\b(\w+)\B`, `(*UCP)\b(a)`); by hand, subject gives "which has no captures; pass --no-captures", P7 gives "and capture group at pattern offset 8 needs the VM engine". So P7 is guarded in `make test`, not by the RF-2 rows; the rows' header comment ("read by ... island_refuse") overstates its own coverage. Sabotage rows: S3035 anchors island_refuse and S40 anchors pcrec_select_engine (kit/anchor_map.tsv) but target the VM-admit/capfree texts, not the captures test; no sabotage row anchors caps_verdict_of or the compile.c refusal. Not asked for (D77).

## PROBED-AND-HELD

- Plants x rows (7 plants x 5 rows + base + subject = 45 row runs): base fails only K188 abc (correct, the K188 move); subject 5/5 PASS. Caught: P1 (abc row), P2 ((a){0}b row), P5 (abc row), P6 (override live row). Survivors: P3, P4, P7 (above).
- P7 witness run by hand against subject and plant (2 patterns x 2 trees = 4 compiles): subject text differs from plant, so the reject rows catch it.
- Writer (`fit.caps_verdict =`) deleted (P2) and `caps_verdict_of` NONE->DEAD (P5) both go red; K188 never-match row passes everywhere (it reads the never-branch, untouched by the verdict).
- REFUSAL_PATTERN["--engine=dfa"] (run_axes.sh:598): substrings "requires the VM engine" and "requires captures (on by default)"; the override's texts are unchanged by the subject, and `--emit-ir` is not an axis flag, so the entry stays correct. Compiles used: about 60 of 400.

## End
CRITIC COMPLETE

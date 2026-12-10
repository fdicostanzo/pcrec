# r167 crit-u2e2 process
- coordinator start ~14:05 2026-12-04
- SUBJECT lane/u2e2design = 44b448dd687e8467cf837620a12fee145511af82; doc commit e7e8b1871faebc52d9f5f116be455a84714ad365 (docs/design/checkers.md rev 5)
- BUILD tree = main HEAD 300be5e2850e7e96be41ebced796c7f247a347f1 (lane parent b8bc11baf; main..b8bc only ledger commit 300be5e28, no src/tests change)
- rulings freeze: decisions.md/plan.md last commit b8bc11baf at main 300be5e28
- rulings in force (launcher message): projection-first ACCEPTED; dist-fact-fail = defect in landed code, known_issues entry + build lane first binding check; k172-order = K172 fixed separately (lane/k172fix), (h) builds on top and later supersedes
- RULINGS RECORD: the three manager rulings above have NO record at the freeze (message only) -> FREEZE NOTE
- setup: review worktree worktrees/crit-u2e2 at main 300be5e28 built (~1 min, niced); nodecline scratch tree (analyses row removed) built; product_check both
- sanity: E-1 cells reproduce on nodeclinep (5 6 / 3 6 / nomatch); E-5 FAIL reproduces on main (12 pass 1 fail)
- lenses: premise(opus) identity(opus) checks(opus) aggregation(opus) unlocks(sonnet); budget 2000 runs (600/500/700/100/100)
- launch 14:08
- FREEZE DRIFT during setup: main moved 300be5e28 -> 7eea15540 (review r166 k172fix docs + rulings only; no src/tests). r166 is relevant to (h)/k172-order; critics told r166 path.
- critics: all five launched ~14:05 in one message (synchronous fan-out; all final replies undeliverable as expected); files complete: unlocks 2.2 min, aggregation 8 min, identity 10.6 min, premise 15.3 min, checks 20.8 min. No resends, no nudges.
- findings: premise 8, identity 5, checks 9, aggregation 12, unlocks 4 (38) -> consolidated 3 answer (U1-U3), 11 design (D1-D11), 6 check (C1-C6), 2 doc/noted.
- overlaps: R1 refutation found independently by premise + identity (both built the same 6-line prototype); x(?=[^z]{300}) by three lenses; measures= valued lever by four lenses (aggregation, checks, identity, unlocks) + premise 8.2.
- verify: inline by coordinator (10 one-call repros, all HOLD; review/verify.md).
- hand-back drift: main 7eea15540 (docs only since 300be5e28); no src/tests/rulings-file change; subject unchanged.
- time to draft: ~10 min after the last critic.

**Process observations:** the brief's drill split held (little duplication except the lever count, which was in every lens's path). The two opus lenses that prototyped R1 duplicated effort; one owner for "prototype the remodel" would have saved ~10 min. The checks lens's splicer (real dump values into real artifacts) was the round's strongest tool.
**Proposed changes:** (1) skill §5 design mode: "when the design names a remodel as the FIX for a measured quantity, ONE lens prototypes the remodel from the text and re-runs the measurement" (r167 D1). (2) COMMON template: the coordinator compiles every named witness once at setup and lists its RX_DFA_START/RX_DFA_SCAN stamps in COMMON, so reverse-side witnesses on end-minus-width artifacts are visible before briefing (r167 C1/C4). (3) kit: keep checks/splice.py + drv.c as a reusable "splice the design's sketch into a real artifact" tool for emitter designs.
**Framework notes:** the coordinator pattern worked unchanged for a design round with a scratch "site deleted" tree: building the design's own E-1 shape (nodecline) as a kit tree let every lens test premises against today's emitter without an implementation.

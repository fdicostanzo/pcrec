# CRITIC closure (opus): u2e2b2d — closure check r171c

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b2d). Your file: $R/closure/closure.md (exists; APPEND).
Your one question: does K176 stay CLOSED under the precise fact, with default byte-identity, real checks and sound C?
Report each of Q1..Q4 CLOSED/OPEN under `## Closure`.

Q1 (the main one, most of your budget) SOUNDNESS of `dfa_seeded_entry_can_be_dead(fwd, rev)`: can a primed or
seeded reverse start ever be DEAD and READ (the walk steps from the dead sentinel) while the fact says false, so no
test is emitted? HUNT FOR ONE. The coordinator's 26-host population (COMMON §3) is your floor; build your own
adversarial hosts aimed at the fact's edges, and run them under ASan+UBSan with the levers
(`--harness=product --harness=product-emit --engine=dfa`) AND on the default route. Edges to drive, each with at
least one host (state which):
  - WHERE the seed position `e` comes from on each of `unanch_scan`'s four callers (`grep -n 'unanch_scan(' src/gen/emit_dfa.c`):
    is `fwd->d` always the machine whose ACCEPT placed `e`? (a handoff/landing/twin/retry/prefilter or kit-found end,
    the D164 B3 consumed-vs-marked end, an end the forward scan reaches without an accept of `fwd->d`);
  - `e == n` on every row of a PRIMED column (is that seed `rev->s0`, or a per-row cell the `end` arm does not ask?);
  - an accept with no context read (plain accept): is it in `accw_cell` for every class, or only in `acc_cell`
    (then the fact asks only `e == n` for it)?; EOL / `$` / `\Z` / `(?m)$` views (e = n-1 before a newline);
  - `-e utf8` (the seed's class of `s[e]` vs `upc_of_class`, multi-byte characters, island machines);
  - caseless, bounded and negative lookaheads, alternations mixing a lookahead branch and a plain branch, a
    lookahead not at the end of the pattern (`a(?=b)b?`), and lookbehind hosts in front;
  - rev-end and landmark forms (they pass NULL and must keep the machine-only test): find a host that routes there
    (with or without levers) and show the test present where its machine can be dead.
  For a dead start that IS reached, a marked copy of the artifact (marker on the dead-entry line) proves the test
  fires. State your minimum witness length and cell counts.

Q2 DEFAULT IDENTITY (light; the coordinator runs the full sweep): spot-check SUBJECT vs PRE (`PAIR_A=pre kit/pair.sh`)
on r171b's 14 CLOSURE-1 rows (listed in that review) and on any default host from Q1, byte and `-e utf8`; and confirm
the abi number is net zero (113) BASE -> SUBJECT by grep of every reader (`git grep -n '\b11[34]\b'` near "abi").

Q3 THE ROWS: are S4080, S4081 and re-anchored S4063 real? Run `tests/lookaround/run_product_emit.sh` on the SUBJECT
tree (green) and on each plant tree (red, with how many cells and which), and on plant:V3/V4/V5 (the fact's arms):
for each V plant, does any net here go red? A V plant that stays green everywhere while your hosts show its arm is
reachable is a check gap: report it with the host that would make it red. Check each row's header text against what
its plant does.

Q4 THE CHANGED C (emit_dfa.c hunks only) against the owner's directions (COMMON §2): any new custom goto in emitted or
compiler code, any new setjmp/longjmp path or allocation whose memory is not arena-owned, any stack array whose bound
(`bool fcl[256]`, `rcl[256]` indexed by class numbers) a machine's class count could exceed. Also the house rules on
the new field (`DfaForm.seeder`: a default that gets USED is a latent bug; is NULL a meaningful value here?).

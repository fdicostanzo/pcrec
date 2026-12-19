# flagmap report: [FLAG-DEMOTE] build map refreshed to rev 1

Lane flagmap (sonnet), 2026-12-15, branch lane/flagmap, off main 85e96ba59.
Deliverable: `docs/design/flag_demote_map.md` rev 1 (design only; no src/, cli/,
lib/ edit; no build, no test run beyond `bash tests/spec_history/run_spec_history.sh`,
11 passed / 0 failed).

## Summary

The map's shape is kept; every cite, count and site list was re-derived at
85e96ba59 and a "Changes since rev 0" block sits at the top. The 20 + 1 flag
list is unchanged. Five findings change the build, none blocks it:

1. The lever table `src/core/harness_levers.def` (one row per struct member,
   held by `tests/core/harness_levers_check.py`) did not exist at rev 0; the
   internal deny word needs a row class it lacks (Open question Q1).
2. The lever fence no longer scans tests/, scripts/, cli/: R1's accepted edit
   is moot (no fence change needed).
3. Rev 0's "compound parts get `.harness = NULL`" is stale (K172 fix
   f825e8e58); the lever rides the harness record. Only the ladder/dial
   EFFECTIVE word still needs a carrier.
4. `tests/core/flag_access_check.py` has a population floor `MIN_BITS = 50`
   read off `lib/pcrec.h`'s `PCREC_BIT(` lines; after 21 macros leave it parses
   about 41 and fails on its own floor (new site, missed by rev 0).
5. pcrec-bench: 81 selfcheck lines (rev 0: about 25), but the adapter now has
   a `compiler = "pcrec-harness"` path with per-pin gating, one `--harness=`
   word per testee.

## Premise test

Run first, at 85e96ba59:

- `grep -c 'PCREC_BIT(' lib/pcrec.h` = 62 (a1d7743bf: 61, via `git show
  a1d7743bf:lib/pcrec.h | grep -c 'PCREC_BIT('`). The +1 is bit 58.
- The 20 confident names (bits 4 5 6 7 12 15 17 22 23 24 28 29 35 42 43 50 51
  53 54 56): ALL 20 present in lib/pcrec.h (`grep -n 'PCREC_BIT(' lib/pcrec.h`);
  `PCREC_NO_REQ_SET_LEAD` (bit 45, the alias) also present. PREMISE HOLDS.
- `grep -o 'PCREC_BIT([0-9]*)' lib/pcrec.h | sort -u`: bits 0-54, 56, 57, 58;
  free 59-63 = 5 (bit 55 reserved, matches the plan row's "5 free").

## What changed since rev 0

See the map's "Changes since rev 0" (10 items). In brief: bit 58 added (public
by ruling D206); lever table `harness_levers.def`; fence scope narrowed; compound
harness carry landed (K172); `Ctx` now `internal.h:4622`, DFA evaluators moved to
`emit_dfa.c:6460/12353/15669`, `kept` to `:3523`, ladder rows to
`compile.c:1481-1560`, tune cell `internal.h:8748`; the "second and third
`cx.opt` sites" of rev 0 no longer exist (only `compile.c:2567`, `:3978`);
test population 131 files (rev 0: 118) + 4 outside (rev 0: 3), the 7 `.rxt`
hits all comments; 21 macros removed, not 22; free after = 25 with the tag bit
(26 with bit 55 released), not "about 27". New spec/doc sites: guide
`tuning-and-limits.md`, spec `pattern_language.md` §4.5¶1. Prerequisites: K38-2
landed 2026-11-12 (dabbff190); "S1" does not resolve (Q5).

## Flag list at HEAD

Unchanged against `docs/dev/flag_audit_2026-11-12.md`: DEMOTE confident 20 (bits
4 5 6 7 12 15 17 22 23 24 28 29 35 42 43 50 51 53 54 56), DROP 1 (45, alias;
accepted by `cli/main.c` and stripped at `compile.c:2262-2283`), bit 55
reservation to release (only `lib/pcrec.h:1207` comment names it). The 3
medium (9 16 38) and 6 unsure (10 21 32 36 48 52) stay public (D195).
`src/core/axes.def` has 46 `PCREC_AXIS(` rows at HEAD (45 at rev 0, `git show
a1d7743bf:src/core/axes.def | grep -c '^PCREC_AXIS('`); the one new row is
`PCREC_NO_LONG_LOOKAROUND_DFA` (`axes.def:147`), the only deny bit added after
11-12 and unclassed by the audit; kept PUBLIC per the brief and listed in Open
questions (Q3). No flag was renamed or removed; the new non-bit options
(`--window-search-width`, `--max-lookaround-dfa-cells`) are not flag bits.

## Rulings R1-R5 still valid

- R1 (fence): intent holds, mechanism obsolete. Today's fence (c) scans only
  docs/guide, README*, examples, lib and unmarked docs/spec lines; tests/,
  scripts/, src/, cli/, memfn/ are out of scope with no allowlist. No fence edit
  needed; the planted-spec control already exists. Spec prints a spelling only on
  a `harness-only` line. Not unworkable; manager to confirm (Q2).
- R2 (tuning headings): HOLDS (`run_axes.sh:382-385` doc_bits vs reg_bits).
- R3 (`rx_info.flags` kept set drops 12 and 50): HOLDS (`emit_dfa.c:3523-3526`).
- R4 (`emit_sweep --extra` both sides): HOLDS (usage `emit_sweep.py:173-176`; 16
  DIFFER_PINS cells recounted; `ASSERT_ZERO` at `:645`).
- R5 (no unknown-bit refusal): HOLDS (grep finds none).

## Open questions

- Q1 lever row class for the internal word (recommend one `xdeny` member + one
  `AXIS` row kind, check extended; alternative a `deny=` VALUE row).
- Q2 confirm R1 discharged by today's fence.
- Q3 `PCREC_NO_LONG_LOOKAROUND_DFA` unclassed by the audit; public by ruling.
- Q4 bench adapter one-lever-per-testee rule.
- Q5 "S1" prerequisite does not resolve by `scripts/entry S1`.
- Q6 serialisation with [ARV-10-ONE-DENY] and [FLIP-LOSSES].
- Q7 stale figures in D195/plan ("about 27", "22").
Details in the map's "Open questions (rev 1)".

## STATE AT HANDOFF

Rulings file read at start: `docs/dev/lanes/flagmap_rulings.md` was EMPTY; last
R-n applied: none. Map rev 1 committed on lane/flagmap; report committed; no
runs owed. The map needs its design critic round next (the manager's). Nothing
queued, no worktree reuse. Not edited: plan.md, any CLAUDE.md, src/, cli/, lib/.

OWED: none

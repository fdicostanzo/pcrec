# r64des: the design of the byte loop's vector form (R-64)

Design lane, 2026-12-26, opus. Go D239 (design and build; this lane is the design step only). Deliverable: `docs/design/memfn/walk_vector.md` rev 0. Evidence: `docs/dev/lanes/r64des_evidence/`. No code under `memfn/src/` or `src/`, and no timing.

## Why no form today

The premise holds. `r64des_evidence/premise.sh` compiled the six R-64 patterns, with groups and with `--no-captures`, at the default and at `-fmemfn-simd=x86-64`, `x86-64-v3`, `armv8-a`. All 48 artifacts stamp `MEMFN_FORMS "none"`. Control: `\d{30}` stamps `span-vector@q16` and `span-vector@w32`. The cause, read from a `-DMF_TRACE` scratch build, has three parts:
1. The FIND has no SIMD row. fd row R7w picks WALK, whose only E-find renderer is the scalar B-walk. The wide FIND forms V1/W64 have no renderer row (withdrawn by the walk ruling, `walk_vs_v1_record.md`).
2. The byte-table ops in `levels_c.def` serve only the CHECK's V span (Table wfS, k from 24 to 64 under R7w). These stretches are at most 7, so wfS picks T-head.
3. At target `x86-64` (level w16, SSE2) there is no `pshufb` at all.

Also, four of the six patterns, as written with groups, take the E-stmt route (composer arms `pf_walk`/`pf_walk_bounded`), not B-walk. `\b(\w\w)\b` takes D-hors even without groups. See the note's §2 table.

## Design summary

- **The contract conflict (Q-1).** B-walk is a piece in the middle of E-find's one-line expression. The SIMD contract (`limits.md` §8.3¶1, C18 (c), `match_api.md` §6.3.10¶8, `sb.c`'s mid-line refusal) admits only whole lines plus one replaced selector return. The placements are (A) route SIMD-off through a selector (the default moves: the record, not a candidate), (B) one replaced inline expression per site (recommended), and (C) a pre-advance line (first find per call only). Each is worked out with a site map by grep (`sitemap.sh`). Finds per call were counted on 143 patterns and 5 texts (`finds_per_call.py`): the near-miss patterns leave 48 % to 99.9 % of their finds after the first, which (C) would leave scalar.
- **One helper per site**, `size_t <H>wv<j>(S, N, Q)`: the least stop at or past Q, reading only [Q, N), equal to B-walk by construction. The level table WV-w32 (truffle), WV-q16 (bitmap tbl) and WV-w16 (SSE2 ranges, at most 4). The census reads all 143 stop sets from the emitted C: bitmap and truffle are exact on all of them (and on 22,312 simulated sets), shufti8 covers 143, and ranges at most 4 cover 119.
- **Loop:** an optional lead-in (L in {0, 1}, a rule arm), whole blocks, one overlapped final block masked below the entry, and a scalar tail for short calls. The prototype ran 28,032,480 cells with 0 mismatches under NEON, ASan and x86 under Rosetta. Two plants were caught.
- **The row** B-walk-vector sits first among the WALK rows of `ren_search[]`. It reuses R-62's predicate opening (`ren_x`, plus the "unpredicated row below" rule). It works over R-62's row or without it, as the note's §4.5 states. The deny is `walk-vector` (plus `walk-vector-q16`), and the stamp `walk-vector@<stamp>`.
- **Checks:** G2 against the scalar loop over a generated predicate space, and OFF identity with 0 movers as the build's control. Sabotage plants S5650-S5661 are named. The timing rule's SHAPE includes short calls and stops close together. The build units U0-U6 are listed with their files, found by grep.

## Open questions

Each has a recommendation in the note's §10.
- **Q-1 (owner):** the placement. (B) recommended; (C) only for one-position windows.
- **Q-2 (owner):** verdict grade of the q16 cells. Recommendation: a D147 addendum 8.2 on 8.1's terms.
- **Q-3:** build w16 with ranges at most 4. Recommendation: yes, the rule judges it.
- **Q-4:** no compare floor at rev 0.
- **Q-5:** no special case for one-member D1w sites.
- **Q-6 (main):** E-stmt's walk arms are out of this build (a second table). Trigger: the owner, or cover's C1 dropped.

## STATE AT HANDOFF

STATE: delivered. The design note rev 0 and its evidence are committed on lane/r64des. It is ready for design critic r390 (ARCH and DESIGN mode, per rulings R1).
Validation: none owed. This is a design lane, so there is no `make test`. The prototypes and censuses ran as recorded in the note's §11 and named their commands.
Rulings file: the last entry applied is R1 (kit manager, 2026-12-26: write Q-1 as (A)/(B)/(C) to the same depth, plus an architecture section). No R2 had arrived at handoff.
Scratch left (D216 item 4, not deleted): `/var/tmp/pcrec-claude/scratch/r64des/` (the traced build `btrace/`, the premise artifacts, the prototype binaries).
OWED: none

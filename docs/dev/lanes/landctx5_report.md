# landctx5 report: R-55 design rev 3.1 (r254 text fixes)

STATE: delivered

## Finding map

| Finding | Fixed in docs/design/memfn/landctx_design.md |
|---|---|
| FIXIND-1 | "THE REACH COUNTERS' SOURCE": join keyed per art (`G2SITE id=N art=<id>`), extra defines never match an answer art, RUNG column read from the answer art's PREFIX record; cross-ref in THE COMMENTS-OPEN RENDER |
| FIXIND-2 | "THE REACH COUNTERS' SOURCE" (d3_pass runs on lever-0 and generic passes only; LC-1b extends it to the lever and deny passes; until then rung-dependent reading only on joined passes), "THE EXACT CHECK" wording "EVERY JOINED pass", the d3_pass sentence |
| FIXIND-3 | "THE COMMENTS-OPEN RENDER": fresh art per extra define, same prefix, same `fn_name`, never ended or ended after a matching use; in the answer's art `mf_art_end` refuses (356 of 356) |
| FIXIND-4 | "THE FUNC DEFINE'S TWO HALVES" LC-0 gate bullet and the Units LC-0 row: S691, S692, S695 re-anchored as part of LC-0's build; command `grep -l 'fn_head(art, h, p, x.body_fn, o) || body->render' tests/mech/sabotages/*` lists exactly those three |
| FIXIND-5 | "THE RECORD": `row` 1 = PC1, 2 = PC2, 0 reserved for undecided |

Header STATUS set to rev 3.1 with a REVISION 3.1 paragraph; docs/design/memfn/CLAUDE.md line updated.

Open question (not decided here): FIXIND-2 offered two routes; I wrote the first (extend d3_pass at LC-1b, restrict rung-dependent reading to joined passes meanwhile). The manager may prefer the other.

## STATE AT HANDOFF

Checks: make test-spec-history and make test-plan-lint run before commit (see handback). Rulings file empty at last read.
OWED: none

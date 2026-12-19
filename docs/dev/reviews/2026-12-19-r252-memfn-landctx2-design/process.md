# r252 process (coordinator)
Setup: freeze b63117048 (subject), build 6c2473822; review tree built gcc-16 -j4 rc=0; r251 kit reused (rk, trb, premise_probe, + r251 sound splice tools as kit/splice), sanity rows M1/M1nb/R1/abcz/probe/MFPRES reproduce. Mac suite lock taken.
Launch: 2026-12-19T21:07:36Z
All five critics (opus, background, unnamed) completed in their launch turn; final replies undeliverable as COMMON warned; files complete; lanecheck .done present for all five.
| lens | duration | tool uses | findings | status lines |
|---|---|---|---|---|
| premise | 7.4 min | 54 | 4 CONFIRMED | A B C D E X |
| fixind | 10.4 min | 80 | 6 CONFIRMED, 1 SUSPECTED | A F G I |
| sound | 12.9 min | 66 | 1 SUSPECTED (reach), 1 CONFIRMED doc; large HELD (~70k runs, 0 diffs) | A B F |
| checks | 7.7 min | 52 | 6 CONFIRMED, 1 SUSPECTED | I Q R S T U V X |
| ruling | 9.9 min | 86 | 8 CONFIRMED | H J K L M N O P W X |
No resends, nudges, replacements; no blinding leak noticed (no critic cites a denied path). Overlaps: F1 (premise+fixind), F2 (premise+fixind), F7 (checks+sound from two sides), F10 (checks+ruling: (d) and row 46 from two sides). One status contradiction (I) resolved by verifying the code claims. Verification inline (~12 quotes, 4 trace/emit calls). Freeze drift: none.

## Process observations
- Reusing r251's kit (incl. the sound lens's splice tools as kit/splice) cost ~5 min and every critic used it; sound spent its time on drills, not tools (~160 compiles, 30 patterns).
- Per-lens status-line scopes (each r251 id owned by 1-3 lenses) gave full A-X coverage with one contradiction, cheaply resolved.
- The checks lens's own kit-level exact-vs-one-sided harness was the decisive instrument for F6; the matcher-level drill cannot see under-checking in a filter.
- F1 was found by two lenses: the fixind brief listed `pres_layout_check` reading the accessor as an addition, and the premise brief asked for kept readers; narrowing one would have saved a duplicate.

## Proposed changes
- critic SKILL §4 fix-induced row, add: "When a revision substitutes a NEW accessor into an EXISTING reader under a byte-identity claim, state the reader's question and the accessor's in one line each and run the reader's whole population (every handoff/layout) through a trace before accepting 'same answer' (r252 F1: ON_MISS heads and lead+run sites failed define)."
- COMMON template, design mode, a reject-only FILTER: "Every under-checking plant returns a superset the end-to-end oracle cannot see; the check-adequacy lens names the family check's DIRECTION (one-sided vs exact) first and builds a kit-level exact-vs-one-sided harness" (r252 F6).

## Framework notes
- A five-lens RE-CHECK with a reused kit: setup ~35 min, all critics 7-13 min, inline verification ~10 min. The per-id status table plus fresh findings is a compact re-check product; the kit manager's lens suggestions (cluster A, B, R/S, fix-induced) mapped directly onto four of the five lenses.

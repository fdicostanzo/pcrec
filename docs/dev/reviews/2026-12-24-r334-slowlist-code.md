# r334 slowlist code round (one critic)

Subject b0bda5029, base 295f17fc4. Status: COMPLETE

## Log (as it goes)
- 23:52 identity so far: duplicate-name/lookbehind/recursion patterns 12,000 compared in instrumented builds (the whole width table row, settled, lo, hi, hs and every reference's value): 0 differ. --list-callouts over 660 random lib graphs: 0 differ (49 rows cut at 64). Classes/variables/macros 1,000: 0 differ.
- 23:56 include graphs 1,200, templates 5,000 (all accepted), measurement files 7,000 (1,241 accepted): 0 differ. Growth linear at all repaired sites; no small case slower. The 1f cases pass on the subject (12 of 12). Plants next.

## Findings
### SL-1 (CONFIRMED, doc + open bug, medium): K223 drops a family that is still slow
The base's K223 table opens with "`lc_chain` | `--list-callouts`, one file with n calls | 250 to 2,000 | 345 / 825 / 2,220 / 6,851". The subject's table has no such row, no word on it, and the heading says "pcrec's sites FIXED".
Repro: l.rxt = `pattern ` + "(?C`c: return 0;`)" x n + `name d0`; e.rxt = a pinned `lib "l.rxt"` and `pattern (?&d0)`;
`pcrec --features all --max-emit-code-bytes=400000000 --max-emit-bytes=400000000 --list-callouts e.rxt`, M instructions, n = 250 / 500 / 1,000 / 2,000:
base 293 / 830 / 2,660 / 9,353; subject 292 / 828 / 2,656 / 9,345 (x3.5 at the last doubling). Not my reading of the family alone: n CALLS to one definition is 185 / 370 / 781 / 1,804 -> 179 / 351 / 696 / 1,388, fixed.
Likely cause (inferred from the output, not profiled; `perf record` is not allowed here): the emitted C itself. n blocks in the pattern of the entry file give 1.1 / 3.7 / 13.4 MB of code at n = 250 / 500 / 1,000, and 11.9 of the 14.4 MB file is lines padded with 2,000 or more spaces out to the block's column in the pattern. So lc_chain was not its cause and the lane's fix cannot reach it.
At the default size limits the compile is refused, after the same work.
Expected: the row stays, OPEN, with this cause; the heading does not say all of pcrec's sites are fixed.
PROPOSED: FIX-NOW for the entry (doc only); the padding itself its own K entry, not this lane.

### SL-2 (CONFIRMED, check, low): numbered template references have no net
Plant in st_ref: the number arm searches `t->refs` from the start (keymap cell still filled). All 12 cases of Section 1f stay green, because the witness holds only names and variables. Base cost of the family (`${1}`..`${n}`, 1,000 / 2,000 / 4,000): 11 / 30 / 93, subject 7 / 15 / 29.
PROPOSED: FIX-NOW, one token: add `${i+1}` to subst_steps' template and raise its floor to 3 records per N; or list it beside the two sites the entry already names as uncounted (`vm_wcls`, the include clique).

### SL-3 (CONFIRMED, check, low): `vmpool` sees one pool's lapse by a thin margin
The record sums three pools. With vm_cls alone made linear the sum is 867 over 1,001 items, with vm_cls_note_read alone 914 over 1,001: red only through the floor of 1 step per item, by 13% and 9%. The other pool's hash collisions count toward the floor, so a different witness or hash could hide either one.
PROPOSED: NOTED, or FIX-NOW by one record per pool.

### SL-4 (CONFIRMED by reading, doc, trivial): a comment lost its function
src/dump/callouts_dump.c: the comment "A reached segment's chain of lines from the local file, root first ..." describes lc_chain, but the new `LcChains` typedef was put between them, so it now heads the struct.
PROPOSED: FIX-NOW, move the typedef above the comment.

### SL-5 (NOTED): `final` in wm_bref is never false
cg_loop settles or saturates every member before a reader of the list is evaluated, recursion included. 0 of 2,500 generated patterns (241 with a several-group reference valued) reached it. A harmless guard; no change asked.

## Question 1, identity, by reading
- (a) callgraph.c. A list's node has no value; its `eval`/`top` return at once, and `row`, `settled`, `lo`, `hi`, `hs` are written only for groups. A list is in a component exactly when a cycle passes through it, so that component has a group and at least two rows and is saturated, as the self-edge or the cycle was before. The iteration bound is not used by this column (`saturate`). Fault order: the only fault raised here is the internal "no region" error, whose group number could now differ when several lack one; I know no input that reaches it. The judged refusals come from the later walk and are the same.
- (b) mrl.c. Key = list address + column 0..2 over int-aligned lists: no clash. Values do not depend on `any`/`clamp`. `row` is complete before the first read and a rebuilt graph makes a new table and a new memo, so no pass can leave an old value behind.
- (c) rxt_source.c. Marks and order of the walk never depended on the wanted file, so the first arrival recorded is the one the old search stopped at; `pcrec_names_add` keeps the first. Links rebuild the same path and the same 64-line cut.
- (d) ks_measures.c. Two cards: last match before, first now, but `twice` refuses before the card is read. A repeated cell id is still reported at the lowest row that has a later twin, in turn with the `events` fault.
- Others: template, class, macro and variable lists hold distinct items, so first and last match are one. An empty macro name is skipped as before.

## PROBED AND HELD
- Base against subject, exit code + stdout + stderr + emitted C:
  - 14,550 duplicate-name patterns (lookbehinds, calls, recursion, {0}, byte and utf8, --no-captures); 14,500 of them in builds that also print the width table (row, settled, lo, hi, hs) and every reference's value: 0 differ. About 1,360 give a value to a several-group reference. Limit: a lookbehind that reads a duplicated name is always refused, so there only the table shows a difference.
  - --list-callouts, 1,860 lib graphs (diamonds, back edges, mixed pins, include fragments below them), 360 of them listed and the rest refused alike; 49 rows cut at 64: 0 differ. Limit: code in an `include` fragment is not listable, so chains ending in an include line were not compared.
  - 7,000 measurement files (doubled cards and cells, ids that prefix each other, empty and unknown inputs, wrong owners), 1,241 accepted: 0 differ.
  - 9,000 templates (6,036 accepted), 1,000 class/variable/macro patterns with empty classes: 0 differ.
- Subject under address, undefined and leak sanitizers with the poisoned arena against base: 2,615 inputs over the same families, 0 differ, 0 reports.
- Growth, n / 2n / 4n: every repaired site I ran is linear, lists inside a recursive component and self-referring groups included. Not re-run: the include clique.
- Small cases: nine patterns, a one-reference template, a one-site listing: within 0.02 M instructions of base. One class repeated 4,000 times +0.3%.
- Checks: Section 1f and the three older cases (12) pass on the subject. Plants S5298-S5303, S5114, S5121 built by hand: each compiles and turns its own case red. S1763: its reach command is refused on the subject and accepted with the plant; its `code` suite was not run.
- Eight more plants: vm_cls, vm_cls_note_read, varsel, st_intern, card_of, is_cell_id, check_cells each alone go red; vm_wcls does not, as the entry says. (The ninth is SL-2.)

## Verdict
MAY LAND, after SL-1's correction of the K223 text. No output moved in anything I compared. SL-2 to SL-4 are small and can ride along.

CRITIC COMPLETE

## Rulings (main, 2026-12-24)

- SL-1: FIX-NOW for K223's text (the row and its cause named, pointing to K248). The padding is K248, filed by main and repeated on main in an ordinary compile, not only in the listing.
- SL-2, SL-3, SL-4: FIX-NOW: numbers in the template witness with their floor; one record per pool, so that each pool has its own floor; the comment back above its function.
- SL-5: NOTED, no change.
- Lane slowlistfix on the same branch; no second round: main reads the diff.

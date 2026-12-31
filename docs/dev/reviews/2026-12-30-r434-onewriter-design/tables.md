# tables (r434 onewriter-design)

## Findings

### TABLES-1 (CONFIRMED, answer; section 3 `stay_forms[]`, unit B)
Quote: "`to-the-end` | every byte stays, or none that leaves can come | `at = end;`" listed ABOVE "`loop-writes` | `stay_writes` is not empty". First match: an all-bytes-stay state that also has writes takes `to-the-end` and loses them.
Today (src/gen/emit_finish.c:404-418) has the case `ops && !n` -> `if (at < match_end) { at = match_end; <writes> }`.
Command: `borrow.ed4d2450/build/pcrec -p rx --features all --engine=dfa -o o.c --pattern '(?s)^x(?:(.))*$'` -> s1 is `if (at < match_end) { at = match_end; r0 = at - 1; r1 = at; }`. Same for `(?s)x(?:(.))*`. Under the table: `at = end;` so group 1 is left unset (wrong answer). Unit B's "text does not move" gate would catch it only if the captures population holds such a state.
Fix: `to-the-end` | every byte stays AND `stay_writes` empty; `loop-writes`' text drops the `while` when T is always true (or a row `end-writes`).

### TABLES-2 (CONFIRMED, answer; section 3 "One matcher a set, by content", unit C) -- THE WORST
The trial, which the sentence describes and whose numbers back the design, shares a matcher keyed by the YES set only (ow.inc `ow_test`: `memcmp(w->set[i].yes, yes, 256)`), but a kit matcher is built from the yes set WIDENED over don't-cares (`intervals(yes, no)`, emit_finish.c:68-83 does the same). Two tests with the same yes and different don't-cares then share one matcher and the second is wrong.
Command: kit/cmp.py `--flags=--tune=-2 --pattern '^[bd]*(?:[A]1|[^Abd]2)(?:[A]3|[^A]4)$'` with A = `ace\x01\x05\x09\x11\x13\x20\x22\x30\x41-\x45\x50\x71\x80\x90\xa5\xc0\xd1\xe3\xf0`, subjects x2b4 x2d4 x2x4 a1b4 a1a3 bbx2b4.
Observed: `DIFF x2b4 start 0 pcre2 (0,4) base (0,4) trial None`, also x2d4, a1b4, bbx2b4 (calls 32, matches 6, DIFFER 4). trial.c: s0 (stay [bd]) builds `rx__ow_set1`; s3 reuses it and takes `b` as a member of A. Default tune is safe only because it picks exact 256-byte tables (726 in the population, 0 kit matchers), so the 32M-call identity never ran this.
Fix: share by what the matcher ACCEPTS (the kit's widened intervals / emitted body), or give every shared matcher the exact set; add a `--tune=-2` witness row and sabotage row ("share by yes only").
Also unit B: the group step's `test_of` shares only tables (pcrec_tbl_ref), never kit matchers (`w->ntest++`, emit_finish.c:119), so "one matcher a set" in the shared writer moves group-step text where a kit set repeats, against unit B's "its text does not move" (SUSPECTED: no witness found in 4 patterns).

### TABLES-3 (CONFIRMED, design/doc; section 3 `way_forms[]`; unit C)
Simulated all 3,308 reachable walker states of 492 patterns (R/pop/*/Zt.c; tables/classify.py). stay_forms: none 3122, loop 186, loop-writes **0**, to-the-end **0**. way_forms with fail counted as a way (as section 2 says: "no way on | a way to CODE_FAIL"): one 456 (449 of them the only way is fail), test 2444, switch 408, run **0**. Fail not counted: 479 states have 0, 2424 have 1.
(a) `way_forms[]` has no row for ZERO ways (every byte stays / text must end): `stay_forms` has `none`, this table does not. 0 walker states, but the group step has them (`!n` -> write_end, emit_finish.c:419; TABLES-1's witness).
(b) "way" is undefined: whether fail, the end and the last newline count decides between `one` and `test` for 2,417 states ("one live way + fail"). Section 2 implies fail counts and at_end/at_last_nl do not; section 3 should say so.
(c) "`run` | one way on, no fail, no end": every walker state has at_end (at least CODE_DONE), so `run` can never take a walker state; and for the group step today's `write_run` (emit_finish.c:352-365) does take states that can end, when all read alike (`x.end == last.end`, `goto endK`), so "no end" is narrower than the code unit B must reproduce. Say "all at_end alike (or none)". It also needs the successors' records, against section 2's "asks for one state at a time and keeps none" (harmless if said).

### TABLES-4 (CONFIRMED, evidence for a row; sections 2, 3, 8; unit C)
`loop-writes` and condition 4 are never exercised by the evidence: 0 of 3,308 population states, and `grep -c 'do scan_position++' R/pop/*/Zs.c` = 0. "The trial answered 32,262,512 calls as today's text does, with these four conditions" therefore says nothing about the fourth. It IS reachable: `^a*(?:$\n)?`, `^a+(?:\Z\n)?`, `^[^x]*(?:$x)?` emit it under OW_FORM=S (first: 7,108 calls, 1,093 matches, texts <= 6, all equal). Same for `to-the-end` in the walker (0 states). Fix: these patterns go in unit C's .rxt rows and the design says the population holds none.

### TABLES-5 (CONFIRMED, design; section 3 "no row compares up to five ways"; unit C)
"the median difference to the `switch` is at most 0.3 cycles in every group of texts (medians.txt), so the smaller text wins." Both halves fail. The median is over all 2,074 cells, but forms C and S emit different code in only 74 of 492 patterns (332 cells): 84% of the cells compare identical text, so a median near 0 is guaranteed. And the smaller text is C, not S: pop.json object bytes C-S total -18,037 (C smaller in 68 patterns, larger in 1); C file bytes total -14,424 (66 smaller, 8 larger); verdict_run3 "text against t ... s -520 ... c -584". So the stated tiebreak points the other way. The speed evidence per group is mixed (ways 6+: s better, -20.9 vs -15.3 cyc; ways 3: c slightly better), which can still justify no row. Fix: restate the reason on the 332 cells that differ, or add the row.

### TABLES-6 (CONFIRMED, design; section 1 "Not goals" and section 3 "The form of a MACHINE"; [JUMP-TABLE])
"a table against code ([JUMP-TABLE], a question asked for each machine, above this)" and "that table picks between this writer and `emit_scan_loop`". The plan row says the opposite (plan row [JUMP-TABLE]): "a DFA state as a place in the code or a row of a table: which, where, by a declared row", next: "'table or code' as rows of the writer's form table". state_code_arch.md:168 asked the design to say whether a machine or a STATE is asked and noted [JUMP-TABLE] asks each state. The design decides "machine" in one sentence with no argument and no ruling. As written, a per-state table form is NOT one more row: `way_forms[]` has no row text that can hold a table, and `CodeState`'s reader cannot choose it. Fix: cite the ruling, or leave the unit of the question open and say what a per-state row would need (a table text in way_forms, the table pooled by tbl_ref).

### TABLES-7 (CONFIRMED, speed/size + doc; sections 7, 8 gate, 10; unit C)
"A caller sees the same answers, stamps and entries" / G4. `-e utf8 --ucp --pattern '^\p{L}\p{L}\p{L}'`: today `RX_ENGINE "vm"`, `ENGINE_SEL "size-cap-retry"` (dfa 1,113,248 B over 1,000,000); OW_FORM=S `RX_ENGINE "dfa"`, 438,445 B of which 330,947 CODE bytes (cap 500,000). Counted (--warn-emit-bytes=1000, today's t3 with the total cap raised): total/code n=1 371,274/63,030 -> 229,082/119,435; n=3 1,113,241/160,787 -> 440,593/330,946. So engine, ENGINE_SEL/WHY and VM_PREFILTER stamps do move (here for the better), and code bytes about DOUBLE (long spelling) while total falls, so which cap binds changes. limits.py has no `\p{..}` family. Fix: add it (and ^-anchored Unicode classes near both caps) to unit C's list; say engines may move toward the DFA.

### TABLES-8 (CONFIRMED, size/speed; sections 7, 8 "gcc's processor time at most twice"; unit C)
"object ... median 648 B less; 24 of 492 grow, by at most 2,328 B". Families that grow in proportion, not in the list (object text bytes, gcc user s run twice, today -> S; tables/grow.py): a distinct byte set a state `^(?:[s_i]|;[^s_i])..$` n=50/100/200: 7,744/13,096/26,808 -> 22,296/42,560/82,824 (3x; a 256-byte table per set against one class table); gcc .08/.15/.33 -> .10/.20/.45. A long row of distinct negated-class loops `^([^xy_i]*z_i)` n=50/100/200: 5.2/7.4/12.4 KB -> 12.6/16.5/24.3 KB; gcc .06/.08/.17 -> .09-.13/.18/.33 (2.1x at n=100, at the gate's bound). `\G(?:\w+[,;])?(?:[a-f]\d)?{n}`: gcc 1.27 -> 1.76 at n=200. Every one is LINEAR in n: no family found where S grows faster in order. Alternation heads (100-400 words), `(?m)^` nullable: S smaller or equal. Fix: put the distinct-set and distinct-loop families in limits.py; unlock: one shared atom table with a mask per set (clskit `TAB_ROWS` "atom", today CLSS_VM only), trigger: an artifact with >= atom_min_sites table-read sets on this scan.

### TABLES-9 (CONFIRMED, doc; section 1)
"In a conflict the lower number wins" puts G3 (speed) above G4 (a pattern that compiles today compiles on the same engine), against section 7 which treats G4 as the constraint the spelling must serve. Swap them. G1 is not checkable by the population alone (TABLES-2, TABLES-4: default tune only, rows never reached); G4's "0 on the list of section 7" is a hand list.

### TABLES-10 (design; siblings, general form; sections 5, 10)
Left out of section 10's waits, against state_code_arch.md: (1) the COUNTED RUN, "do these states only count?" (arch line 90, S6): the walker writes one label a count (`^\w{1,500}$` = 500 states); `run` excludes any state that can fail, i.e. 2,417 of 3,308. The general form is "a chain of states with one live way on one set": a counter row in the writer. Trigger: gcc time or code bytes of a chain family near a cap. (2) The character-stepped walk (S22, a second walk writer, 26 patterns), priming walk (S23) and the reverse walk (S4) are not named as staying outside; say so with [CHAR-DFA] as S22's trigger. (3) The word tree and islands are named (section 5). Unlocks beyond those listed: shared atom table (TABLES-8).

## PROBED-AND-HELD
- No row overlap decides anything wrongly in the walker population except TABLES-1's pair (which the walker never reaches: 0 to-the-end, 0 loop-writes states).
- 1,467 / 6 cells and 1,607 / 5 of 2,074 match verdict_run3.txt (run 2 has 1,295 / 9 and 1,438 / 8: the design quotes the better run). "No jump row": s beats l in every ways-on bucket in both runs (6+ ways: 50/4 and 40/0 of 90).
- limits.txt: `^\w{1,500}$` shared form 402,885 B (today 418,252). The 952 KB one-matcher-a-place figure is in no evidence file (not re-measured).
- `^a*(?:$\n)?` (loop-writes under S): 7,108 calls, 1,093 matches, texts <= 6, all equal.
- Growth: 6 families at n, 2n, 4n (sets, loops, alternation heads, (?m)^ nullable, \G chains, sets at --tune=-2): all linear in n for gcc time and bytes; pcrec's own time 0.00-0.02 s. The trial's linear set search costs nothing measurable; its 4,096 cap reuses the name `__ow_set4096` for every later set (would not compile; do not copy it).
- About 45 pcrec compiles, gcc runs under watchdog; CPU seconds are gcc user time on a shared box.

## For another lens
- records: CodeState has no "at the range's end, by the next byte's class" ways. The group step's `write_end` (emit_finish.c:277-303) stands at match_end (not the text end) and switches over the class of `subject[at]` to choose a reading; `at_end` is "no byte is left" only.

## End
CRITIC COMPLETE

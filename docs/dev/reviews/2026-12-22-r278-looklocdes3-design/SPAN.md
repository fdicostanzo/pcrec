# SPAN: critic text, round looklocdes3-design (r278)

## Findings

### SPAN-1 The kept test is stated only when row 9 takes the wide run; row 6 drops the same test and costs the same x211
CONFIRMED. Severity: speed. Unit SPAN. Section "What `holds` does not promise, and the kept test"; prototype srcP/src/facts/facts.c `pf_choose_req_run` (the `"holds"` and `sel.cons->whole_len` tests). BLOCKS: yes.
`python3 -I R/kit/kit.py ins SPAN byte PAT UNITHEX 21 PAIR SPAN` (one search, 1 MiB of the unit, million instructions). All take row `no-landmark` on the ordinary scan:
| pattern | text, no landmark byte in it | today | SPAN | |
|---|---|---:|---:|---:|
| `(?<=id=)[a-z ]*,` | `id=on ` | 1.98 | 419.4 | x211 |
| `(?<=item=).*,` | `item=on ` | 1.99 | 146.8 | x74 |
| `(?<=item=).*d` | `item=on ` | 1.99 | 146.8 | x74 |
| `(?<=te=)[^\n]*"` | `te=on ` | 1.98 | 146.8 | x74 |
| `(?<=e_)[a-z ]*k` | `e_on ` | 1.98 | 419.4 | x211 |
The emitted C shows it: today `memchr` for 44 first (`REQ_WHY emitted`); with SPAN only 61. It is linear (the design's sentence "the dropped test costs nothing of this kind" is about growth only), but it is the very loss the owner's text calls "Cured, nothing to decide".
Smallest fix: state the kept test for either row that takes the wide run by SPAN (6 and 9), with "no consumed run" read as a price above every byte; add `(?<=id=)[a-z ]*,` on `id=on ` as a witness and to the plants.

On a file the round already uses, find-all, instructions a byte: `(?<=id=)[a-z ]*,` on `s_byte_keyvalue` 0.094 to 4.67 (**x50**), `(?<=item=)[^\n]*,` 0.094 to 3.24 (x35). The row 9 twin `(?<=id=)on[a-z ]*,`, which has the kept test, is x1.00 there. Under utf8 with (b), `(?<=id=)[a-z ]*,` on `id=on `: 1.98 to 377.5.
Limit of the fix: where the start byte is rarer than the necessary byte, today's kit drops the test itself (`REQ_WHY dominated`, `(?<=key=)[a-z ]*,`). The choice cannot see that, so a kept test there is one `memchr` today does not make. Its cost needs the same count row 9's had. I did not build the fix.

### SPAN-2 Row 8 and the kept test: the text names a function that does not do what the text says, and the prototype's kept test has that fault
CONFIRMED. Severity: speed and design. Unit SPAN. Table row 8, "Row 8 is an estimate", "Cure". BLOCKS: yes, small.
The table says "a position that a byte search can find". The paragraph says row 8 "asks pcrec's own pick, `pcrec_run_scan_index`". That function (src/facts/req.c:1920, over `pcrec_find_pos_pick`) looks at every position and has no such filter. The prototype's row 8 does not use its answer: it calls a function of its own, `rs_findable_pick` (facts.c), which the text never names. Built from the paragraph, row 8 can pick `[=:]` in the design's own witness `(?<=[=:] )host`.
The prototype's kept test does use `pcrec_run_scan_index`, for both runs. So a consumed run that holds a cheap pair no search can find hides the necessary byte: `(?<=key=)[;#]on[a-z ]*,` takes `holds`, today tests `,` first, and no test is kept. On `key=#on ` 1.99 to 419.4 (x211); on `s_byte_keyvalue` 0.094 to 3.33 (x35).
Smallest fix: name one function, "the cheapest findable position of a run", in the facts layer; row 8 and both sides of the kept test ask it. Say what it answers when no position is findable (row 8: consumed; the kept test: dearer than any byte). Witness: `(?<=key=)[;#]on[a-z ]*,`.

### SPAN-3 The recorded byte has no home in the design
CONFIRMED by reading. Severity: design. Unit SPAN. "Cure", "Fact edges", RM's "Data". BLOCKS: no, a text fix.
"The choice records that byte, and `req_pres_spans` states that one member as REQUIRED." `req_pres_spans` is in src/gen/emit_dfa.c. RM says no reader outside facts.c names the private group. The text gives no field, no accessor, no fact row or listing, and no value when the run or the set is denied. The prototype reads `cx->job->pf.req_keep1` straight from gen.
The edges `req_set` and `req_set_maxoff` cover rows 6 and 9 and the kept test's read of the set; facts.def:59 has none today, as the text says. No rate edge is needed: that file has no such column value for any fact.
Smallest fix: one accessor in facts.h, asked after `req_whole_run`, answering -1 where nothing is kept; say whether `--emit-facts` shows it.

### SPAN-4 The presence fixture records one `need` for the whole site
CONFIRMED by reading. Severity: maintenance. Unit SPAN. Tests, reds. BLOCKS: no, a text fix.
src/gen/memfn_sites.c:868 prints `s->pspans[0].need`, and its comment says "every span's one need". The header of tests/memfn/c10_presence.tsv says `need` is REQUIRED "exactly on" VM_ATTEMPT. With the kept test the needs are mixed and both sentences are false. Members are stated from the highest byte down, so for `(?<=key=)on[a-z ]*,` the column reads `o`: the plant "stated on every member" does show, but the kept byte is not in the record at all, and a pattern whose kept byte is the highest member would read REQUIRED for the whole site.
Smallest fix: add a count of REQUIRED members to the record and the fixture, and list memfn_sites.c, the fixture's header and `req_pres_spans`' comment among the edits.

### SPAN-5 The record SPAN replaces is not named
CONFIRMED by grep. Severity: doc. Unit SPAN. BLOCKS: no, a text fix.
D191 addendum 3 is the manager's record that the lookbehind's run never displaces a landmark a forward re-entry keeps. SPAN's rows 6 to 10 replace it on machines that can restart. Its un-do trigger names [L3-CONS-REENTRY] or [L3-BYTE-LANDMARK-WIN]; SPAN rests on neither, but on the primed machine. The design does not cite the addendum.
Smallest fix: list a D191 addendum in SPAN's edits: what replaces the rule, what stays (rows 2, 3, 7, 10), and which trigger remains open.

## PROBED-AND-HELD

- **Answers.** Two samples of my own, byte and utf8 with (b), every start offset against libpcre2: 34 movers, 281,283 cells, 1,548 matches; then 190 movers (157 by `holds`, 69 of them with the kept test; 33 by `no-landmark`), 836,764 cells, 147,121 matches. 0 differences. Lookbehinds with classes, caseless letters, `é`, two lookbehinds, one in a branch, a repeat, an atomic group, before a lookahead.
- **Growth.** 15 patterns that take rows 6 or 9 (DFA and VM), 7 units, 4 prefix and suffix pairs, 420 cells at 2, 4, 8 KiB, PAIR against SPAN: none grows more than PAIR. 22 cells cost 3 to 5 times the loads and stay linear, on text full of `=` or `key=on`. This includes texts whose only `,` is at the far end: the K192 re-entry keeps the gate's hit (`gate_44_position` in the emitted C), so REQUIRED does not rescan.
- **Row 6's condition.** `(?<=key=).*d(?:$|^)` and `(?<=id=)on[a-z ]*,(?:$|^)` keep today's C, by `no-restart`, on the default and the hybrid. A VM with no forward scan does take row 6 (`(?<=key=).*,(\w)\1`): its needs are all REQUIRED, so the `,` test stays; loads are today's within 5, also where today is quadratic.
- **`holds` on an attempt scan.** Not reached in 41 patterns under byte, forced VM and hybrid. The wide candidate's K is always minus the lookbehind's length (`rb_top_back`), so row 7 always applies there.
- **Two necessary bytes.** The set's cheapest is the one kept, as today (`on[a-z ]*, *;` still leads with `;`). A necessary pair (`(?i)k`, `[,.]`) is no set member and is not tested today either.
- **A consumed candidate with no run, by row 9.** The picked byte is inside the wide run, so it is still compared; nothing needs keeping.
- **Kit's notion of findable** (`kit_pos_spelled`: one byte or a two-member cube, the higher position on a tie) equals `rs_findable_pick`'s. The kit's code takes mixed needs: `pres_layout_check` reads the head's own.
- **Witnesses.** 19 patterns the Tests table names (the four of row 10 and the 32-byte limit included) run: each reaches its row and shows the stamps the text gives. By reading, each gets another answer from the rows below. The kept-test plant can fail: 17,547 loads against 8,190 on `key=on `.
- **lane/earlyrefuse2** moves nothing the text cites: `AXES_PIN` is 317, `req_k_reentry_sound` and `pf_emit_handoff` are unchanged. Its new `pcrec_req_handoff_in_vm` asks the same selections, so it follows the choice.
- **Sabotage anchors.** Of the rows on facts, findings, emit_dfa and memfn files, the prototype breaks S3455, S3480 and S3484 (all listed), and S458, S461 and S1097 (PAIR's: not in PAIR's red list).

## Prior findings

- **F1: fixed.** Same C as today on the attempt scan; no newly growing cell in 420 of mine.
- **F10: fixed in part.** The witnesses and growth texts are there and work. Left: the row 6 kept-test witness (SPAN-1), the `[;#]` one (SPAN-2), the presence record (SPAN-4).

## Answers for main

1. **Ready?** No. SPAN-1 and SPAN-2 are speed faults of the kind the design says it cured. Both have small fixes in one function. After them a recount of the kept test's cost with row 6 included is enough; no new design round on the rest.
2. **Is row 8 the same rule as TABLE's pick?** The price is the same, and the kit's pick also takes findable positions only, so as built in the prototype it is one rule. As written it is two, because the named function lacks the filter (SPAN-2). Recommend one shared pcrec function.
3. **A loss outside both the owner's yes and `pair-and-longer-compare`?** Yes: SPAN-1 and SPAN-2, x211 on crafted text and x35 to x50 on the key=value file. The cause is a dropped test: the row 9 twin with the test kept is x1.00 on that same file. D186 addendum 4 excludes "a loss with another cause". Fix it rather than ask; until then the question's "Cured, nothing to decide" is not true and should not go to the owner.

## Verdict

SPAN: **not ready.** Blocking: SPAN-1, SPAN-2. Text fixes: SPAN-3, SPAN-4, SPAN-5. Answers, growth, the choice table's order and the witnesses held.

## Not checked

- The fixes for SPAN-1 and SPAN-2 (no build allowed), so also the kept test's cost on row 6.
- Whether any corpus pattern loses a test by row 6 or by an unfindable pair.
- Any test suite, the listed reds, the blinded listings' re-judgement, the timing table's cells, the spec paragraphs beyond the ones named.
- `-fno-req-handoff`; `\A` and `\G` beyond three patterns; plants, except the kept test's.

## End

CRITIC COMPLETE

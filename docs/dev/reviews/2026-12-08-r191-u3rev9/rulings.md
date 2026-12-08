# CRITIC rulings: r191 crit-u3rev9

## Findings

### RULINGS-1 (CONFIRMED by the trace's own counts; severity design/check; effort text; blast: step 0(d)(5), step 3's admitted pin, GU2's grower cell)
Step 0(d)(5) (R/subject 1257) sends "the composed layered family's timing at k = 4 (the largest admitted, x1.7 bytes)"
to the bench, and step 3 (1272) pins "the layered composed k = 4" as ADMITTED. Both read the POST-HOC emitted cells
(4,599), but site B (1241) as designed counts AT INTERN: "a product-bearing attempt adds each interned state's class
count". Repro: `bash kit/arms.sh -p '(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})' -o rulings/k4 --trace`:
L 69,875 bytes (x1.68 of D 41,661: the x1.7 itself holds); emitted `rx_forward_next_state[4065]` = 813 minimized
states x 5 classes; the trace line `site=search interned=1775 charged=75377 minimized=813`: 1,775 x 5 = 8,875 cells
at intern from the search machine ALONE, over 8,192 before reverse (31 x 5), match-here (61 x 5), priming and the
eight checkers are added. So under the designed site B, k = 4 DECLINES: step 3's "admitted" pin is red by
construction, and bench row 0(d)(5) would time a pattern the ruled policy does not ship (k = 3, 47,107 bytes, would
then be the largest admitted, if it survives the same test). The design's own caveat (1202: the at-intern counter
"sees ... pre-minimization states, so its decline set is a SUPERSET") is not carried into the pins, the bench request,
or GU3's "x5.54 / x5.70 worst admitted" (1155). SUSPECTED the same for the admitted pin `(?<=ab{64})b*` (emitted 6,315
cells; trace `site=reverse interned=2212 ... resolve=2146`; at >= 3 classes the reverse alone is >= 6,636 at intern
before the resolve states and the other six machines; confirm with step 3's counter). Held for the other admitted
pins: `(?<!x{300})c+` (2,409 interned states in all), `x(?=y{300})` (1,510), the {0} witness (6), `(?<=ab{32})b*` (735).
SHOULD SAY: either site B counts MINIMIZED states (then it is not "at intern": name the post-minimization point per
machine), or step 3's admitted pins, 0(d)(4)/(5)'s bench rows and GU3's worst-admitted figures are marked provisional
and re-drawn from step 3's owed measurement (1273) BEFORE the bench request is written. The unit question itself is the
budget lens's; this finding is only the pins and the request built on it.
### RULINGS-2 (CONFIRMED by quote; severity doc/design (owner fact); effort text; blast: `deny-tier`'s cost sentence, step 1's INTERNAL branch)
`deny-tier` (1318) tells the owner: "The cost of PUBLIC: bit 58 (6 free, 5 after, above [IFACE-PUSH]'s hard trigger of
4; [FLAG-DEMOTE]'s first commit frees about 21 later)". Step 1 (1262): under INTERNAL, "[FLAG-DEMOTE]'s enabling
commit (map §6 commit 1) ... lands first, as its own commit". Against docs/design/flag_demote_map.md at aec6158e2:
(a) §6's C1 is "THE INTERNAL WORD + THE PROVING PAIR (premul 15, alt-island 23), one commit": it demotes two PUBLIC
flags (bits 15, 23), with their spec hunks and a pcrec-bench contract item (§4 "a contract break (STOP RULE case)";
plan [FLAG-DEMOTE]: bench configs.toml pins `-fno-alt-island`). So "the enabling commit first" drags two caller-visible
demotions and a bench break into U3's step 1; it is not the answer-free remodel step 1 claims to be. (b) The first
commit frees 2 bits, not "about 21": the ~21 come across C2-C6. (c) §1.1: "Bit 63 of the public word is reserved for
the tag forever (cost: one of the freed bits)"; ruling R5 (ACCEPTED, plan NOTE 2026-11-12): freed positions are
RESERVED in lib/pcrec.h "so none is reassigned in the same release". So after C1 the free count is 6 - 1 (bit 63) = 5,
and with bit 58 taken by the public deny, 4 = [IFACE-PUSH]'s hard trigger (<= 4), not "above" it; freed bits do not
become assignable in the same release. Verified: `--list-axes` row `ctx-node 1 ... PCREC_NO_CTX_NODE 35`; audit §1
"Bits 0-57 are assigned, 58-63 are free" (6 at T holds); audit §5 "DEMOTE confident ... 35" and plan "GO given"
2026-11-12 (the `deny-spelling` fact holds).
SHOULD SAY: the cost sentence as "bit 58: 6 free today, 5 after; [FLAG-DEMOTE]'s C1 takes bit 63 as its tag, which
brings PUBLIC + FLAG-DEMOTE to 4 = the [IFACE-PUSH] hard trigger until a release frees the demoted positions"; and step
1's INTERNAL branch names the cost of landing C1 inside U3 (two demotions + the bench item) or names a C1 split (the
internal word alone) as a [FLAG-DEMOTE] amendment the manager must rule.
### RULINGS-3 (CONFIRMED by code read; severity doc (owner fact); effort text; blast: `island-wording` option (b), step 2)
`island-wording` (1322) offers (b) "a WHY-only rewording inside the shared template: `(?<=...) beside a word boundary
over the Unicode word set is not supported yet; restrict the word set with (?aW) (pattern offset 0)`: one string, no
new column". At aec6158e2 the row's WHY is a STATIC string (src/opt/select_engine.c:510 `static const char
ISLAND_PRODUCT_WHY[] = "a lookaround hosted as a checker product beside ..."`; `island_excls[]` row `{ ISLAND_PRODUCT_WHY,
ix_product, 0u }`, :531) printed by `island_refuse`'s `"%s is not supported yet; ..."` (:672). The spelling `(?<=...)`
is per-node: it comes from the registry's display text (src/parse/registry.c:926 `GROUP_LA_T('<', "=", "(?<=...)", ...)`)
through `node_why_text` (select_engine.c, the ONE WHY walk), and the same pattern class has `(?<!...)`, `(?=...)`,
`(?!...)` and the alpha spellings. So the quoted (b) text needs the exclusion row to render its excluded node's
spelling (a per-row text function, or `ix_product`'s node handed to `node_why_text`): a code change in the table's
shape, not "one string". Only a node-free text ("a lookaround beside a word boundary over the Unicode word set ...")
is the one-string change. Held: both quoted TODAY texts are verbatim (run: `kit/arms.sh -p '(?<=ab)\bc' -- -e utf8
--ucp`: D "a word boundary over the Unicode word set needs the character-stepped DFA, and (?<=...) at pattern offset 0
needs the VM engine, which cannot read that word set yet; restrict the word set with (?aW) (pattern offset 7)", L "a
lookaround hosted as a checker product beside a word boundary over the Unicode word set is not supported yet; restrict
the word set with (?aW) (pattern offset 0)"); the template string and "EXCLUDED node's offset" (`iv->pos`) hold; (a)'s
"offset stays 7" and (b)'s "7 -> 0" hold.
SHOULD SAY: (b) either "a lookaround beside a word boundary ..." (one string, truly), or the quoted `(?<=...)` text
with its real cost (the row renders its node's spelling). The recommendation's "a simplification on its own merit"
is then re-weighed.
### RULINGS-4 (CONFIRMED by run; severity check/design; effort text (one sentence per site); blast: step 3b's binding, step 3b's re-aims, step 4's "default vs deny" checks, the bench twin)
Step 3b (1278, 1282) binds: "lever + deny compiles to today's default" and "`emit_sweep.py` over the corpus, lever +
deny == today's default (0 DIFF, all streams but the declared stream-5 row)"; every "lever vs default" check becomes
"lever vs lever + deny". That holds only for a deny of row 2. The RECOMMENDED `deny-spelling` (b) (1320) puts the new
bit in rows 1 AND 2's `deny` columns, so lever + deny also moves every row-1 (one-character, ctx-node) lookaround
off TODAY's default DFA. Repro (row 1's deny is today's `-fno-ctx-node`): `kit/arms.sh -p '(?<=a)b'`: D `dfa`, 10,878
bytes (D == L); with `-- -fno-ctx-node`: D `vm`, 21,999 bytes. So under (b), lever + deny on `(?<=a)b` is a VM artifact
of 21,999 bytes while today's default is a DFA artifact of 10,878: step 3b's corpus sweep diffs on every
row-1-bearing pattern, and a re-aimed "lever vs lever + deny" check compares against something that is not today's
VM path. The same holds after the flip: "default vs deny" is no longer "product vs VM twin" for a pattern that also
has a one-character lookaround, so the bench table's "today's default IS the twin" (1301) and S4022's net need the
row-2-only form. The recommendation's text (1320) never names this cost; `deny-tier`/`deny-spelling` are put to the
owner with it hidden.
SHOULD SAY: under (b), step 3b's binding is "lever + deny == today's default + `-fno-ctx-node`" (while that flag
exists) or "== the VM twin" stated per population, the re-aimed two-arm checks name which rows they deny, and
`deny-spelling` (b)'s cost line adds "the deny is not 'today's default' for row-1 patterns: every VM-path re-aim and
the bench twin must use a row-2-only form (an internal key for row 2 alone, or `-fno-ctx-node` beside it until
FLAG-DEMOTE)". GENERAL FORM: a deny that spans more rows than the move being gated cannot serve as that move's
identity twin; the twin is the deny of exactly the moved row.
### RULINGS-5 (CONFIRMED by the design's own text + grep; severity check/process; effort text; blast: step 4a's size and r190 F18/F20 as answered)
Step 4a (1285): "the `--harness=product` spelling RETIRED (step 3b left no reader: `git grep -l -- 'harness=product'
-- tests scripts` must print nothing, a binding check)". But step 3b (1280) rewrites the 68 reader files as "lever vs
lever + deny", "which becomes 'default vs deny' at step 4 by deleting the lever word". So after 3b all 68 files (46
sabotage rows + 22 others; grep at aec6158e2: 68 / 46, holds) STILL spell `--harness=product`, and 4a must edit every
one of them to pass its own binding check. "Step 3b left no reader" is false, and step 4a is back to carrying the 68-file
re-aim that r190 F18 (ruled FIX-NOW: "step 4 shrinks to the admission, abi, pins, spec, and the moved expectations")
moved out of the mover commit. It also puts the D27-authored checkers_d27 gen.py/lib.py (listed among the 68, "the D27
lane's") inside the U3 builder's 4a commit unless the D27 lane delivers into 4a. F20 is PARTLY answered: retire is
chosen, but the vacuity hazard F20 named is moved, not removed: between 3b and 4a every re-aimed check runs lever vs
lever + deny (fine), but at 4a a missed deletion leaves a reader that fails hard (good), while a reader that greps the
word in a comment or a header (product_*.rxt/.gen.py headers, start_readers.tsv) changes nothing.
SHOULD SAY: either 3b makes the lever word a no-op ALIAS the readers stop using (3b re-aims to "deny vs no-deny with the
admission forced by an internal test key", so 4a deletes only the alias and its one table row), or 4a's text says it
deletes the word in the 68 files and the F18 claim is restated ("4a = the admission + the mechanical lever-word
deletion, checked by the empty grep"). Name who edits the two D27 files at 4a.
### RULINGS-6 (CONFIRMED by reading the committed script; severity doc (owner table); effort re-run of score.py on a pcrec width, or text; blast: the `size-policy` table's P1 row)
r190 F4, ruled FIX-NOW as proposed: "Name P1's measure as the body's greatest width in characters (both directions,
computed in the row's `applies`), RE-COUNT WITH PCREC'S VALUE". Rev 9's table cell (1193) names "pcrec's own walk",
but R9-2 (1170) and the committed `rev9.py` (lines 18, 196-200: `w = sre_width(b)`, falling back to `pcrec_width`, the
`--emit-facts` width FACT in bytes, only where sre cannot parse) score P1 on Python sre's width for 537 of 546 rows,
exactly the measure F4 rejected, and on the width FACT (bytes, not characters; the fact R9-6 (a) shows saturating) for
the other 9. `score.py:58` `p1` reads that `maxw`. So F4 is PARTLY answered: the name is fixed, the re-count is not.
Impact is bounded (P1 is not recommended, and sre/pcrec agree on plain ASCII bodies), but the owner is shown a P1 row
labelled with a measure it was not scored on; where they can differ (`\X`, `\R`, `\p{..}` under utf8, case-folded
multi-byte classes) is not stated.
SHOULD SAY: either "P1 scored on sre's width (537) and pcrec's width fact (9); pcrec's own applies-time walk does
not exist yet, so the column is an approximation" or a re-count with a pcrec-side walk.

### RULINGS-7 (CONFIRMED by quote; severity design/ruling; effort text or a manager question; blast: the cells row's lever and stamp)
r190 F3, ruled FIX-NOW "as proposed": "Make the product budget a column (attempt kind = product) of N1's row, read
through the same accessor and RAISED BY THE SAME LEVER, with its counter scope stated", because "as a separate
limits.def row it has NO LEVER, NO STAMP naming which budget fired, and an unstated scope". Rev 9 (1232-1234) builds
exactly a separate limits row `PCREC_MAX_PRODUCT_CELLS` with "Lever: none in U3" and an observable only under
`PCREC_DFA_BUILD_TRACE` (1245, "Nothing in an artifact"). The unit change (elements -> cells, after F1 and ruling 2)
is a fair reason the "column of N1's row" form no longer fits, and the scope is stated (F3's third point answered).
But F3's first two concerns (no lever, no stamp) are re-created, and rev 9 does not say it departs from a ruled
fix; it cites "[r190 F3]" as if answered. PARTLY. (D77's "no caller asked" is a fair argument for no lever; it is
the manager's to weigh against a ruling, not the lane's to apply silently.)
SHOULD SAY: one sentence naming the departure from F3's ruled shape and its reason (different unit), plus either a
manager question (`cells-lever`: raise-only lever now vs at [IFACE-PUSH]) or a pointer to where F3's "which budget
fired" observable lives for a library caller (none today: the trace is env-gated, the stamp stays `selected`).
### RULINGS-8 (CONFIRMED by code read; severity check (a build-time selfcheck goes red) / design; effort one cell; blast: the `decline-product` row, `fit_tables_selfcheck`)
The `decline-product` row (1243) is specified with "`restart` true" AND "`COMPILE_MAX_ATTEMPTS` + 1 (derived
arithmetic)". The table's own derivation at aec6158e2, src/core/compile.c:1587-1595 `fit_attempt_bound`: `1 + retries
+ (1 + restarts) * (SIZE_TERM_LADDER_N + 1) + COMP_LEVER_ATTEMPTS`, where `restarts += fit_rungs[i].sets.restart`
(FitSets.restart, :970, "the term's phase, record AND the K it wrote (K100)"); `fit_tables_selfcheck` asserts it
equals the hand formula (:1900 "COMPILE_MAX_ATTEMPTS differs from the table's attempt bound"). A row with
`retries = 1` and `restart = true` adds 1 + (SIZE_TERM_LADDER_N + 1), not 1. So the two cells contradict each other:
built as written, the selfcheck fails (or the hand formula is edited to match and "+ 1" is false). The precedent
the design itself cites for its neighbour says which cell is wrong: K177 `decline-dfa-size` (:717-719) "restarts
nothing: the size term never ran on a DFA attempt"; a product-bearing attempt that fails at site B/C is a DFA-side
build failure, so the size term has not run on it either. A `restart = true` row would also give the retried VM
attempt a fresh size-term ladder run where today's default runs exactly one: a trace/attempt-count difference to
check against "today's artifact, byte for byte".
SHOULD SAY: `restart` FALSE (K177's reason), bound + 1; or, if a product-bearing VM-engine attempt can reach the row
after the term ran, say so and derive the bound as + (SIZE_TERM_LADDER_N + 2). Add the restart cell to the plants
(1244 plants PASS/latch/degrading/dd, not restart).
### RULINGS-9 (CONFIRMED by code read; severity design (a decline route that cannot fire as placed); effort text; blast: site C's emit-cap route, its plant, `(?<=a.{13})x`'s pin)
Site C (1242): "after emission, the 1,000,000-byte emit cap. ... the post-emit one uses the no-row retry form (the
compound lever's `comp_state = COMP_FORCED; job_cleanup; continue` precedent), placed BEFORE the `--warn-emit-bytes`
warning so the discarded attempt prints nothing [r190 F8]". At aec6158e2 the emit caps are NOT post-emit checks
beside the warning: src/core/compile.c:3717-3748 labels the attempt (`cx.size_cap_refused = true`, the FIT_L_SIZE
arrival) and REFUSES through `pcrec_ctx_fail` for BOTH `emit_code > cap_code` (`--max-emit-code-bytes`, unnamed in
site C's list) and `emit_tot > cap_tot`; the arrival goes to `compile_driver`'s FAIL frame and the FIT_L_SIZE rungs
(drop-compound :1395, drop-end-mark :1405, unroll-rescue :1416, ... decline-dfa-size :1483), which is how
`(?<=a.{13})x` ends `size-cap-retry` today. The COMP_FORCED precedent (:3759) sits AFTER both caps (it runs only
when "the compound fits"), so a no-row check "placed before the warning" in that shape never sees a cap crossing.
r190 F8's no-row form was for P2's 250,000-byte BYTES ROW (a non-cap threshold), which rev 9 dropped (1232); carried
over to the cap, it is the wrong mechanism. The working route is simpler: the `decline-product` row's `on` takes
FIT_L_SIZE as well as FIT_L_OVERFLOW (it is already placed ahead of every size rung: rung index <= 2), so the cap's
own arrival reaches it. Then "all exits arrive at one row" is literally true, the site-C plant (1244) "emit-cap route
disabled" is a cell, and `--max-emit-code-bytes` is covered by the same label.
SHOULD SAY: site C's emit caps (both) are in-attempt FIT_L_SIZE arrivals caught by `decline-product` (its `on` cell
stated: OVERFLOW | SIZE | the site-B label); drop the no-row form. Cross-ref: the decline's soundness is the budget
lens's; this is the cite and the row's `on` cell.
### RULINGS-10 (CONFIRMED by run; severity design (ruling restated narrower, undeclared); effort text; blast: site A's reach, the proof's scope)
Manager ruling 2 (R/req/...u3design.md:499): "at EACH COUNTED REPETITION, before expanding it, compare its minimum
state count ... against the budget left". Rev 9's bound (1183) walks only "the pattern's product-eligible
LOOKAROUNDS" (body width x enclosing counts); a counted repetition in the MAIN body is not counted, and the narrowing
is not stated as a departure (the section heads "THE LOWER BOUND (Manager ruling 2)"). Witness outside R9-2's
population: `kit/arms.sh -p '(?<=ab)c{20000}' --perf --trace`: D `vm` 24,336 bytes (3.89e9 instr, its own N1
fallback); L `dfa` 431,923 bytes (x17.7), `site=search interned=20003`, `site=reverse interned=20006`, match-here
overflowed; emitted 80,021 cells. Rev 9's LB = 3 (body `ab`), so site A admits it and site B must catch it after up to
8,192 cells of build; ruling 2's form (c{20000} needs >= 20,001 search states, the same distinguishing-suffix proof as
(1)) declines it before building. Impact is small (site B's cost is bounded by the budget, and here L's compile is
cheaper than D's), so this is a statement fix, not a mechanism fix: but "which patterns it declines with no build"
(ruling 2's first measurement demand) is answered only for lookaround bodies, and the population has no main-body
counted mover to show what the narrowing loses.
SHOULD SAY: the bound counts lookaround bodies only, BY CHOICE, with the reason (the search machine's states are not
the product's added cost; site B catches the rest within the budget) and the witness above; or extend LB to every
counted repetition of a product-bearing attempt's mandatory machines, with proof (1) restated for `Sigma* R` .
### RULINGS-11 (CONFIRMED by quote; severity doc/design (owner question's facts); effort text; blast: `deny-tier`, `size-policy`)
`deny-tier` (1318) paraphrases: "D119 item 4 makes material size growth a `--tune`-position reason". The record
(R/req/decisions.md:8107-8111, D119 item 4) reads: "size is the second axis -- a speedup that grows artifacts
materially takes a `--tune` position, NOT THE DEFAULT." The cut drops the operative clause: D119 item 4 does not make
size a reason for a deny; it says a materially growing speedup is not the default at all. That bears on
`size-policy`, not only on `deny-tier`: the recommended policy admits by default artifacts up to x5.54 bytes
(`(?<=ab{64})b*`, `(?<!x{300})c+` x5.2), and the owner is not shown that a D-row on record says such growth goes to a
`--tune` position. (Whether D119, the optimization loop's landing bar, governs an engine-admission flip is arguable;
the design must argue it, not trim the quote.) The same D-row's item 5, which the design never cites, is the more
direct ruling for `deny-tier`: "EVERY MECHANISM IS AN AXIS: a `-fno-` deny flag on landing, hence the answer-identity
sweep denied/forced (`make test-axes`), its own sabotage row with a reach witness, and an independent revert". Held:
r175 GENERAL-4 item 6 is quoted verbatim (git show aec6158e2:docs/dev/reviews/2026-12-05-r175-u2e2b6.md:145-146);
plan [CHECKERS] NOTE carries "a public deny + its spec section" (R/req/plan.md (line 102 at the round freeze)); r175 ruling 3 carries GENERAL-4
into the U3 row; architecture.md:40 "a slowdown the user can turn off" is verbatim.
SHOULD SAY: quote D119 item 4 whole and state how the flip squares with "not the default" for the admitted growers
(e.g. "material" defined, or the growers' size named as an accepted exception the owner rules in `size-policy`); cite
item 5 under `deny-tier` (a) as a second ruling for PUBLIC.
### RULINGS-12 (SUSPECTED: confirm the bench sub-bench's encoding from the bench outbox, not by reading pcrec-bench; severity doc (evidence); effort a 2-row re-run; blast: 2 of the 6 bench movers in R9-2)
The two `bench:utf8` movers (`asr-lb-varwidth` `(?<=a|é)x`, `asr-lb-neg` `(?<!日)本`) are measured in BYTE mode in
both rev 8's movers_4a887001c.tsv (enc and flags columns EMPTY) and rev 9's rev9_4a887001c.tsv (flags `-`; rev9.py:229
adds utf8 only from those columns). Run with `-e utf8` (`kit/arms.sh -p '(?<!日)本' -- -e utf8`): D 30,084 / L 20,626
bytes, against the TSV's D 23,640 / L 16,665. In byte mode the body `日` is a 3-byte, multi-character lookbehind,
so these rows do not witness what `deny-spelling` (1320) cites them for ("one non-ASCII character under `-e utf8` ...
so does the bench's `asr-lb-neg`"); the claim itself holds by the utf8 run (D `vm`, L `dfa`). Ratios barely move
(x0.69 utf8 vs x0.70 bytes), so no verdict changes; the population row is simply not the bench's compile.
SHOULD SAY: the two rows re-measured with the bench's encoding (or the encoding stated as assumed).

### RULINGS-13 (CONFIRMED by quote/grep; severity doc/process, nits; effort text)
(a) Step 4 (1284-1286) splits the flip into 4a (old abi, emitted text moves) and 4b (the bump). D76 (R/req/decisions.md
:5600): "a scaffolding change IS an abi bump and a re-pin, IN THE SAME CHANGE". r190 F19's proposal (ruled) allows
the split, but rev 9 should state that 4a and 4b land in ONE merge (4a never alone on main or pushed), which is what
keeps D76 true. (b) r190 F13 (a) noted "Island wording moved ahead of the size policy (harmless, but undeclared)"
against the owner's ruled order (plan.md (line 100 at the round freeze) "-> rev-end timing -> size policy incl. compile cost + deny flag ->
island wording"); rev 9 keeps step 2 (island) ahead of step 3 (size policy) and still never declares it (grep of the
section for "order": only 0(d)'s quote). (c) Step 3's site-A declined pins (1272) are the x65 pair and
`(?<=(?:ab{99}){400})x`; the bound's other three measured declines (`(?<=a{31999})x`, `(?<=a{32000})x`,
`x(?=y{32000})`, 1185) are not pinned, so the walk's LOOKAHEAD direction (r190 F4: `look_reach` is 0 for every
lookahead) and the cap-edge have no site-A pin; and no pin has two live occurrences (the SUM in `LB = sum ...`)
or a `{2,}` enclosure (c >= 2). One lookahead pin and one multi-occurrence pin would bind them.


COVERAGE TABLE (r190 F1-F26 + coordinator note + manager rulings 1-4 -> rev 9 line in R/subject/checkers.md):

| item | rev 9 answer (line) | verdict |
|---|---|---|
| F1 cells unit, witnesses | 1179, 1181, 1198-1199, pins 1272 | ANSWERED (pins: see RULINGS-1) |
| F2 bytes column not the warning | 1158, 1195, 1230, 1232 (no bytes row, D77, trigger named) | ANSWERED |
| F3 N1 column, same lever, scope | 1232-1235 (separate row, no lever, scope stated) | PARTLY (RULINGS-7) |
| F4 P1 measure, pcrec's value | 1193 (name fixed); 1170/rev9.py still sre | PARTLY (RULINGS-6) |
| F5 every overflow exit | 1179, 1242, pins 1272 | ANSWERED in intent; emit-cap route mis-cited (RULINGS-9) |
| F6 ratio form / losses accepted | 1200, 1229 | ANSWERED |
| F7 full cell set, label, latch, bound | 1243-1244 | PARTLY: restart cell vs +1 contradict (RULINGS-8) |
| F8 two sites, mandatory-only, plants | 1241-1244 | ANSWERED (site C's post-emit form: RULINGS-9) |
| F9 engine-independent, 3-arm pins | 1153, 1243, 1272 | ANSWERED |
| F10 observable, declared list, residual, owner told | 1163, 1245-1246, 1316 | ANSWERED |
| F11 PLAN carried row | 1247 | ANSWERED |
| F12 item 6 quoted, verdict rule row 1 | 1154, 1308, 1312, 1318 | ANSWERED (quote facts: RULINGS-11) |
| F13 (a) rev-end step, (b) composed, (c) inbox route + window, (d) scratch tier | 1257, 1173/1258, 1162/1297, 1293 | ANSWERED; island reorder still undeclared (RULINGS-13 b) |
| F14 (i) deny in row 2's column, (ii) DECLINE-KIND home, (iii) PNR fires | 1262, 1267, 1264 | ANSWERED (INTERNAL branch's C1 cost: RULINGS-2) |
| F15 scoped sentence, -fno-ctx-node conditioned, rows 1+2 option | 1320 | ANSWERED (its (b) breaks 3b's identity: RULINGS-4) |
| F16 four sites, template/pos | 1269, 1322 | ANSWERED ((b) not one string: RULINGS-3) |
| F17 2.57 at landing | 1278, 1320 | ANSWERED |
| F18 step 3b | 1278-1282 | PARTLY (RULINGS-4, RULINGS-5) |
| F19 pre-bump sweep | 1285-1286 | ANSWERED (one-merge note: RULINGS-13 a) |
| F20 retire/keep + grep | 1280, 1285 | PARTLY (RULINGS-5) |
| F21 170 + 46 | 1279-1280 | ANSWERED (re-grepped: 170, 68, 46) |
| F22 run_axes REFUSAL_PATTERN/FLOOR | 1288 | ANSWERED (run_axes.sh:629, :665 "40 # under half the 87", :663 8000) |
| F23 (a)(b) declared classes, (c) D27 lane | 1254, 1285 | ANSWERED |
| F24 stream-5 declared rows | 1251, 1275, 1278, 1285 | ANSWERED (limits_check.sh:184 `-eq 82` holds) |
| F25 fired by shape, R1 in step 1 | 1265 | ANSWERED (4 movers + charge 2,368-4,463 re-read from rev9 TSV) |
| F26 (a) projection-clause, (b) FOLD-FAMILY (1) not fired | 1324, 1267 | ANSWERED |
| coordinator [DFA-MIN-FAST] | 1259 | ANSWERED (plan.md (line 48 at the round freeze)-49 quote verbatim) |
| ruling 1 (FIX-NOW as proposed, rev 9 by u3rev9, re-check) | 1148 | ANSWERED, with the as-proposed departures F3/F4 above |
| ruling 2 (LB: decline-no-build list, compile saved, movers lost, proof obligation; then running budget) | 1183-1186, 1194, 1240-1241 | PARTLY: all four demands are answered (list 1185, saved x1.00 vs x3.9-x65 / N x3.9-x7.7 re-read from the TSV, lost 0 with max mover LB 301 = (?<!x{300})c+, proof 1184), but "each counted repetition" narrowed to lookaround bodies undeclared (RULINGS-10). The proof's soundness is the bound lens's. |
| ruling 3 (size-policy, deny-tier quoting item 6, spelling, island; projection-clause manager's) | 1314-1326 | ANSWERED (facts: RULINGS-2/3/4/11) |
| ruling 4 (two dirs one basename) | 1170, 1272; kit and rev9.py write <job>/{D,L,N}/art.c | ANSWERED |

## PROBED-AND-HELD

Compiles used: ~34 of 300 (kit calls: k4 x1 trace, five admitted pins with trace, island, (?<!日)本 utf8, (?<=a)b
default and -fno-ctx-node, (?<=ab)c{20000} perf+trace, r161 rep 10 trace x2). Largest probe: c{20000} (20,003
search states), r161 rep 10 (130 checker builds); x65 rows not re-run (TSV read).

- Quoted rulings, verbatim: r175 GENERAL-4 item 6 (r175 review :145-146); r175 ruling 3; plan [CHECKERS] NOTE "a
  public deny + its spec section" (plan.md (line 102 at the round freeze)); ruled order "-> rev-end timing -> size policy incl. compile cost +
  deny flag -> island wording" (plan.md (line 100 at the round freeze)); PROJECTION-NONMONOTONE's "in any case before a default flip"
  (checkers.md:791/1078, r167 D1, reworded r168 B10); [LOOK-MERGE] "the size of really complicated dfa that is the
  result of many intersections and lookaround merges" (plan.md (line 1191 at the round freeze)); [DFA-MIN-FAST] "B1+B2 LANDED 8abd4fb73 ...
  U3 is unblocked on this side" (plan.md (line 48 at the round freeze)-49); architecture.md:40 "a slowdown the user can turn off"; flag audit
  row 35 "-fno-ctx-node ... DEMOTE ... never faster denied" (flag_audit_2026-11-12.md:76; the "row 1 audited never
  faster denied" fact holds), DEMOTE-confident list includes 35, plan "GO given" 2026-11-12, "(~21 bits)".
- Owner-question facts RUN: island texts both verbatim, offsets 0 (lever) and 7 (default); template string
  select_engine.c:672 and position rule `iv->pos`; `(?<!日)本` -e utf8 D vm / L dfa; `(?<=a)b` row 1 D==L dfa;
  `--list-axes` ctx-node rows 1-3 (row 1 bit 35 PCREC_NO_CTX_NODE; row 2 `harness-only:--harness=product`, deny
  empty); bits 0-57 assigned, 58-63 free (6); tuning.md §2.55 and §2.56 exist, 2.57 next; abi 114
  (emit_dfa.c:55, run_codegen_tests.sh:3246); Spearman 0.83/0.73, 0.23/0.22, 0.22/0.17 (score file :78-84);
  0(d) ratios: (?<=a{300})c+ 69,623/24,036 = x2.90, (?<!x{300})c+ x5.19, (?<=ab{64})b* x5.54, layered k=4
  69,875/41,661 = x1.68 (rev9/composed TSVs and my run); bench 6 movers all shrink in bytes (x0.53-x0.82).
- Fix-induced cites at aec6158e2: `pcrec_look_rows[]` row 2 `deny 0`, `LEVER_PRODUCT` (ctxnode.c:175-197),
  `LEVER_NONE` (internal.h:241), `pcrec_look_product_body_ok` (ctxnode.c:124); `fit_rungs[]` (compile.c:1358),
  `sel1-collapse` rung 2, `decline-dfa-size` :1482, `fit_sel1_eligible` :1313, `COMPILE_MAX_ATTEMPTS` :720 and its
  selfcheck :1900, FitSets fields dd/cr/sdr/flags_or/carry/latch/restart/comp :963-972, `dfa_disabled` carried
  across attempts (:908, :2346), `dfa_was_engine` latch, COMP_FORCED precedent :3759, the warning :3780, CANDTRACE
  `fallback` record :2026-2056, `decline_kinds[]` dfa.c:355 (8 rows; MAX_TABLE_ENTRIES folds into the states cap,
  dfa.c:3626), `DFABUILD ... refused` dfamemo.c:227, checker builds MANDATORY by site row (dfamemo.c:91-100),
  `nfa_chk` nfa.c:858, known.c:302-304 and emit_dfa.c:5034 seed reads, flag_demote_map §1.1 `PCREC_XTAG` /
  `pcrec_cx_has`; every named script/table exists (start_readers_check.py, m6read_check_sab_anchors.py,
  run_fallback_table.sh, run_product_emit.sh, ctxnode_route.tsv, registry_check.c, axes_registry_check.sh,
  run_lookaround_diff.sh, cloud_axes_shards.tsv); S3896/S4006 REACH_POP and run_core_tests.sh:567 grep the deleted
  words, checkers_d27_extract.md:162 quotes them (step 2's four sites complete).
- Projection-clause: r161 rep 10 under the lever builds 130 checkers of 252 states each before N1 (trace), so a
  cells counter at 8,192 stops it within the first checkers: "no default compile pays its cost" is plausible under
  site B (the table's "O" for rep 10 under LB+P4 is the post-hoc pessimism the design labels).
- Admitted pins under at-intern counting, held: (?<!x{300})c+ 2,409 interned states, x(?=y{300}) 1,510,
  (?<=ab{32})b* 735, the {0} witness 6 (all far below 8,192 at <= 3 classes).

## End
CRITIC COMPLETE

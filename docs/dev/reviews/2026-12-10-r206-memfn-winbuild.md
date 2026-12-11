# Review r206 — memfn-winbuild (code): the kit's window-family split, as built

DRAFT by the coordinator, 2026-12-10. Dispositions are PROPOSED; the kit manager rules.

## Subject

- SUBJECT `c77bb7fd6` (lane/memfn-winsplit: C0b + U1..U24 over `8e1df8187`, then a merge of origin/main `edac5b629`).
- BASE `edac5b629` (merge-base with origin/main; the merge's main parent). origin/main at the freeze `3b92ba14d`;
  its 9 later commits touch nothing in memfn/, tests/memfn/ or the 58 moved mech rows.
- Design of record: docs/design/memfn/window_split.md rev 2.2. Rulings: D204 (owner, file interface rule), R-50
  (owner, "winsplit-build-go: yes"). Claimed property: ZERO emitted-byte movers.
- Box: Franks-MacBook-Pro (aarch64, gcc-16). Linux-only arms out of scope.
- FREEZE DRIFT: none (decisions.md/plan.md last touched at `19ec317d6` on origin/main at freeze and at hand-back;
  subject branch unmoved).

## Lenses as run

| lens | model | question | why chosen |
|---|---|---|---|
| check adequacy (`checks`) | opus | Do the re-aimed binding checks bind the SAME behaviour after the move: (a) the 58 moved mech rows, BASE plant vs SUBJECT plant; (b) the non-mech re-aims (decider census, purity, run_finder, rows_check, G2 plant specs), planted? | profile: checks/sabotage rows moved (58 rows, > 5, so opus); the subject's correctness rests on every binder still binding |
| D204 interface + house rules (`iface`) | opus | (a) Does the tip AS BUILT honour D204 (a table with its searchers in one file; the public names just those functions)? (b) House rules for what the split added; carries both standing questions (sibling of a family; general form + unlocks) and the owner-quote check | profile: plain C structure + the ruling relied on (D204 is the unit's whole purpose) |
| verifier | sonnet | Re-run every CONFIRMED finding | §6.2 |

Not staffed (LIGHT): emitted-vs-replaced. The claimed zero-mover property was instead checked by the coordinator
with the committed instrument (below) and by check-adequacy's unplanted pairs (NB vs NS SAME in every cell).

## Coordinator evidence: byte identity

`scripts/emit_sweep.py --tree <review tree> --ref-bin <BASE build/pcrec> --bin <SUBJECT build/pcrec>`:
- arm 1 (default): `emit_sweep: DONE rc=0` (607 s); every stream `movers=0 asymmetric=0` (argv 7,979 patterns, composition 480 files / 90 artifacts, dumps 7).
- arm 3 (`--extra=-fmemfn-simd=x86-64-v3 --no-differ-floor`): `emit_sweep: DONE rc=0`; every stream `movers=0 asymmetric=0`; arm differ 92/92 c-default, 35/35 c-vm (same on both sides), floor WAIVED by `--no-differ-floor` as in the design's G2 arm 3.
Plus checks' 715 cells: the unplanted BASE and SUBJECT binaries agree byte for byte in every one.

## Which lens caught what

- checks: CHECK-1.
- iface: IFACE-1 .. IFACE-7.
- Overlaps: IFACE-3 and IFACE-7 share a root (row-payload objects across files); IFACE-1 and IFACE-6 share the
  general form (D204 has no standing census).

## Findings and PROPOSED dispositions

### CHECK-1 — the decider census's backstop lost the reads the split moved behind accessors (HITS 68 -> 62 is coverage lost)
checks; verify PARTLY (mechanism HOLDS; the sibling count is 8 call sites, not 7). Severity maintenance (check
adequacy). U3/U5 replace six backstop-visible table reads (`wf_ties[..].to == TIE_*`, `ren_fused[RF_FN].stream`,
`ren_stream[RS_CALLER].k.keys`, `kit_walk(&wf_atable/...)`) with accessor calls (`kit_tie_reseeds`,
`kit_tie_exchanges`, `wf_legacy_stream`, `wf_a_choose`, `wf_m_choose`) whose call text holds no BACKSTOP shape.
Repro (verifier, on archives): stray functions appended in the SUBJECT spelling to window_ask.c -> decider_census.py
97 passed / 0 failed (GREEN); the same strays in BASE spelling to BASE window.c -> 3 FAILs (RED). Design §7.2
counts the -6 as relocation and never says the call sites left the population.
**PROPOSED: FIX-NOW** — add the five accessor call shapes to the census's LIVE/BACKSTOP shapes, re-pin HITS, one
row in §7.2. Test-side only, no kit byte; small. Reason: the unit itself narrowed a standing guarantee; fix it in
the unit that did it.

### IFACE-1 — D204's "the public names are just those functions" has no instrument and no stated reading for window.h
iface; verify HOLDS (title wording slip: 64 of the 76, not of the 61). Severity design/doc. window.h exports 76
family names: 15 are searchers, 4 Table E objects, 23 row payload (named only in another file's table
initializer), 34 helpers called across files. 64 of the 76 were file-static in BASE window.c; external symbols
in the family went 29 (BASE window.o) -> 111. The design applies D204 to kit.h/memfn.h ("PUBLIC") and not to
window.h ("FAMILY") but never says so in words; Goal 1's tables.py counts tables named elsewhere, not names
exported. D204 Decision (3) itself reads "the table is file-static; the file's public names are only those
functions" (verifier quoted it).
**PROPOSED: DOC** — state the PUBLIC-vs-FAMILY reading of D204 in design §0/§4.1 with the name census (15/4/23/34),
and the manager decides whether that reading needs the owner (it is a reading of an owner rule that widens 64
statics; "where reasonable" may cover it). Not a code change.

### IFACE-2 — comments still name window.c as the home of moved things; six positional "above/below" cites point into other files
iface; verify HOLDS. Severity doc/maintenance. `window.c` file-home cites over memfn/src/*.[ch]: 46 at the subject vs
47 at BASE (one re-homed), including kit.h's headers for things this unit moved (THE RUN MEMBER :425, THE ONE
SPELLING ACCESSOR :451, THE TIE TABLE :517-518, THE PICK :535) and presence.c:119-121. Six "above/below" cites
(window_span.c:47, :87; window_frame.c:83; window_plan.c:47; window_ren.c:65; window.h:25) now point into other
files. Also window_legacy.c:4's title names Table E, which is window_frame.c's (from IFACE-3).
**PROPOSED: FIX-NOW** — re-home the comments moved by this unit (kit.h's position/TIE/pick headers, presence.c,
the six positional cites, window_legacy.c's title); comments only; gate with emit_sweep (zero movers) and the
mech anchor check (some rows quote nearby lines). The other kit files' pre-existing window.c cites (finder.c,
compose.c, gate.c, precheck.c): same lane if cheap, else DOC.

### IFACE-3 — 12 of 22 files hold no table; the renderer tables' row functions live in six other files; window_legacy.c is residue
iface; verify HOLDS (counts; the coherence judgement is the owner's under "where reasonable"). Severity
design/maintenance. Files with no table/object: kit_kb kit_pos window_cands check decide efind legacy parts plan
test text vform. Seven of these are coherent objects (a type and its operations); window_find.c, window_test.c,
window_vform.c, window_efind.c are row-payload files filling window_ren.c's / window_span.c's tables (23 of
window.h's 76 names); window_legacy.c holds four non-static helpers called from five files, two of which
(`run_bytes`, `run_rank`) are position questions, not legacy-row helpers.
**PROPOSED: DOC** for the file kinds (table / object / row-payload, in §4.4 with counts) — they are what D204's
next split needs; **PLAN** (with a trigger: the next change to window_legacy.c or kit_pos.c) for re-homing
`run_bytes`/`run_rank`; not FIX-NOW (a second pure move inside the unit adds gate cost for no byte or answer).

### IFACE-4 — Goal 2's "NEON V touches only window_vform.c + one window.h line" depends on NEON V reusing x86's k bounds
iface SUSPECTED; verify HOLDS for every cited fact. Severity design. The V rows' admission (`s_vwin_holds`,
`s_vscan_holds`, window_span.c:66-75) reads WF_VWIN_*/WF_VSCAN_* with no level; window.h:291-297 labels them
measured on Zen 4 and CANDIDATE; R-48 judges x86 and ARM independently for SIMD; design §9 names the block widths
but not the k bounds.
**PROPOSED: DOC** — §9 names the bound case and its home (per-level bounds, if the NEON card measures different
ones, are window_span.c's holds plus N window.h lines), and the NEON V design brief carries it, so Goal 2 is not
read as failed against a correct NEON V.

### IFACE-5 — memfn/src/CLAUDE.md disagrees with the files
iface; verify HOLDS (CLAUDE.md), PARTLY (NOTES.md is labelled pre-split history, so it is not wrong). Severity
doc. :46 says `window_*.c` are "one table with its searchers each": true of 9 of 19. :12 (`wf_check` "window.c's"),
:26 (`select_arm`'s rows "window.c's"), :48 ("window.c's verify-YES member") name a file that is gone.
**PROPOSED: FIX-NOW** — re-word the four lines (orientation file; root CLAUDE.md convention "update it when files
change roles"); fold into IFACE-2's lane.

### IFACE-6 — the sibling family: compose.c (1,687 lines) is now the kit's largest file and has no D204 trigger; D204's census lives in a design's private instrument dir
iface; verify HOLDS (line counts one lower by `wc -l`). Severity design. D204 Decision (3) makes the rule "the stated
shape for any later split of a kit or pcrec file". After this unit only presence.c carries a named trigger;
compose.c (1,687, 30 public names, 1 searcher), ofsskip.c (1,155), runcmp.c, gate.c, finder.c have none; the
instruments (tables.py, ents.py, the name classifier of IFACE-1) sit in docs/design/memfn/window_split/.
**PROPOSED: PLAN** — a plan row (kit) naming triggers per sibling (compose.c: the next arm_table/vocab row or
ARV-7/H8's layer-order unit, whichever first; ofsskip.c/runcmp.c: the next row-table addition) and promoting the
census to a standing kit tool at the next D204 split's design start (D77: no build ahead of that trigger).

### IFACE-7 — "4 objects cross, all Table E row payload" misses window_ask.c's `nop_decl_rows[]`, which names both arms
iface; verify HOLDS (the sentence is in §1 goal 1 and §4.4, not §13.1). Severity doc. The count (4) stands; the
"all Table E" clause does not.
**PROPOSED: DOC** — one line in §1/§4.4.

## PROBED-AND-HELD

- checks: all 58 moved rows' BEFORE anchors occur exactly once, in exactly one file, on both sides; the edit delta is
  the same text on 55 rows; the three respelled rows (S1417, S3106, S3525) plant the same fault through byte-
  equivalent accessors. 715 row x pattern x regime cells (default, `-e utf8`, `-fmemfn-simd=x86-64`, `x86-64-v3`,
  per-row levers), 1,554 compiles: base plant vs subject plant SAME 715/715; 21 rows reached on both sides
  identically (S3081 and S3112 LOUD on both), 0 SILENT-MOVE, 0 lost reach; 37 rows unreached by CLI probes
  (their suites drive the kit API) are covered by the static read. `m6read_check_sab_anchors.py`: rc 0, 1700 rows
  / 1778 sites resolve, 89 runner plants apply, 39 twins equal. Decider census, purity selection, run_finder
  purity_plant: deleted/invented/ambiguous/missing-target plants each go red (except CHECK-1's population).
- iface: all four owner/record quotes in COMMON match the record word for word; tables.py at the tip reproduces §4.4
  ("30 declared, 2 named in another file's function bodies"); every searched table is file-static with its
  searchers; §3's per-file export counts match `nm -g`; window.h included only by the 19 window_*.c; family +
  presence.o is a DAG at link level (Goal 4); no mutable file-scope state in the 22 files; `use_nothing` emitted
  in exactly its two users; U2b left open-coded set code only in R-1's exclusions; PROVENANCE.md row set equals
  `ls memfn/src`; the V level block is wholly window_vform.c's.

## By-id completeness

CHECK-1, IFACE-1 .. IFACE-7: 8 findings, 8 verified (6 HOLDS, 2 PARTLY), 8 with a proposed disposition
(FIX-NOW 3: CHECK-1, IFACE-2, IFACE-5; DOC 4: IFACE-1, IFACE-3 (kinds), IFACE-4, IFACE-7; PLAN 2: IFACE-3
(re-home), IFACE-6). No answer-level, speed-level or size-level finding.

## Overall

The split as built moves no emitted byte on the probed populations and every moved binder binds the same fault;
the defects are a narrowed census (CHECK-1), stale orientation text (IFACE-2/5), and D204's public-name half
lacking a stated reading and a measure (IFACE-1). Recommended: land after the three FIX-NOW items (all test/comment/
doc text, no kit byte), with the DOC items in the design record.

## Lessons for the guide

See `.coord/process.md` "Proposed changes" (both-sides plants for a pure move; a D204 name census; accessor
calls vs text-shape backstops).

## RULING (kit manager, 2026-12-10)

All 8 findings are ruled as proposed:
- **FIX-NOW:** CHECK-1, IFACE-2, IFACE-5, in ONE fix lane (winfix) on lane/memfn-winsplit. The fixes are test-side, comments and orientation text only, with zero movers. The census change is drilled (a stray read in the subject spelling goes RED). The DOC items below go to the design note in the same lane.
- **DOC:**
  - IFACE-1: state the PUBLIC-vs-FAMILY reading of D204 in window_split.md §0/§4.1, with the name census 15/4/23/34.
  - IFACE-3 (the file kinds, §4.4 with counts), IFACE-4 (§9's k-bound case, carried by the NEON V brief), IFACE-7 (§1/§4.4 line).
  - Also the build lane's slip: §8.4 says one base frame over 3 KB; there are two.
- **PLAN** (main's rows, posted as a responses.md notice):
  - IFACE-3: re-home `run_bytes`/`run_rank`; trigger is the next change to window_legacy.c or kit_pos.c.
  - IFACE-6: the sibling D204 triggers, plus promoting the census to a standing kit tool at the next D204 split's design start.
- **IFACE-1, ruling note:** the reading is NOT held for the owner. The owner's build go covers rev 2.2 "as designed", and rev 2.2 declared window.h's family externals and pinned them (G4 +82). Purpose over wording: D204's interface rule binds what the kit EXPORTS (kit.h, memfn.h). window.h is a private family header that cannot be read outside memfn/src. The reading goes to the owner as an FYI in the landing summary (via main), so he can overrule it.
- **Process changes** (.coord/process.md, 1-3): proposed to main for pcrec-critic and the guide. The kit does not edit the shared skill.

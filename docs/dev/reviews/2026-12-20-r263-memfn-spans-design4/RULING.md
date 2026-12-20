# RULING findings (r263 memfn-spans-design4)

## Per-id status

| id | status | evidence (rev 3 line; command) |
|---|---|---|
| F61 | - | FIXIND's (see RULING-7 on the writer's general form) |
| F62 | - | FIXIND's; the ruling's words quoted verbatim at rev 3:367-370 (= r262 ruling); the Q-9 mechanism: RULING-2 |
| F63-F68 | - | U4's (F64 text: below) |
| F64 (TEXT only) | AGREES with the ruling's words | rev 3:521-523 quotes r262's F64 ruling verbatim ("Rev 3 does NOT re-instate it. It narrows PAIR by the RENDERABLE SET ITSELF, giving PAIR-r its own renderer key: plan_frame's general form, so no asker fact comes back"); SF_WINDOW_STOP withdrawn (:528, :1396); no Departure/finder_history re-instatement row needed (:803-808); the narrowing re-run on the adopted text (:541-553, hazard control :547), as the ruling requires. Residue: r259 F12 / F19 not reconciled with the new pick (RULING-6) |
| F69, F70 | - | FIXIND's |
| F71-F75 | - | MEASURE's |
| F76 (WORDING only) | NO MISMATCH | DIS-3 quoted at rev 3:484-490 is character-identical to decisions.md:10467 at feb75f7a4 (incl. "(not a caller-listed `limits.def` row, whose reason [OPT-EDGE] SP-1 may delete)"); r262's "D211 DIS-3 is main's later, specific ruling and stands. Rev 3 restores its home" verbatim (:483-484); `LIMIT_ALLOWLIST` exists (BASE tests/registry/limits_check.sh:579). Status is READYU1's |
| F77 | FIXED | H9 rev 3:843-856 (the sentence at :850-852) carries r262's sentence verbatim ("U6b is a delegation REFACTOR ... which carried no options row") and replaces "each is today"; main's rule quoted as d3e03226d wrote it (memfn/CLAUDE.md diff: "an answer- and speed-neutral one by construction (a re-homed loop) gets a test-only OFF arm"; rev 3 :1111 "change" for "one": same sense); U6b :1109-1113, Departures :809-810, Q-10 :1352-1355; d3e03226d resolves (`git cat-file -t`: commit) |
| F78 | FIXED | U6c (i)/(ii) rev 3:1137-1149 ("TWO forms then fire" :1141) (D1 by shape on reverse priming's forward sync, reach SUSPECTED until U6a's census, which gains the row); KS2 enumeration :404-409; K-prime columns :365; `fd-scope-prime` class in H9 :847-849; "U6c via V1-r only" withdrawn |
| F79 | FIXED | register row 49 rev 3:1179 NOT CARRIED, NOT MET, with the note's event text (note :533-536 "a measured library-size or link cost") |
| F80 | FIXED | SP-1 :1182 and SP-3 :1184 PROPOSED, OPEN, NOT MET, each with the note's own wording (note :549, :579) and trigger; H3 :822-831 |
| F81 | FIXED | U-b :761-766 (EDGE needs a counted form; S16 needs its event AND a stated regime, D186 add. 3); U-d :768-770 and Q-2/Q-4 :1295-1306 "the owner's exception ... carried by main"; U-e :771-773 "a WIN, plus the owner's go" |
| F82 | FIXED | Q-8 RULED :1337-1341 (keys' home/names Q-8's, not F47's); main's rulings named Q-M1/Q-M2/R3 (:26-31) |
| F83 | FIXED; TEXT AGREES | rows :606-607 deny `fd-pair-r`/`fd-v1-r`; :609-612 "PAIR stays deny-less by design"; PAIR row :605 deny "none, deliberately"; H9 :846, Q-7 :1334 use the new names; no bare `fd-pair`/`fd-v1` except the explanatory :610-611 |
| r262 U1 sentence | SUSPECTED (record) | RULING-8 (a) |

Rulings since r262, hand-mapped: D212 add. 4 -> RULING-5 (+ held list); D186 add. 3 -> RULING-3; main on F77 -> F77 FIXED; Q-9 -> RULING-2; Q-13 -> RULING-3 (adopted text has two disagreeing clauses, S-3, and neither matches add. 3); Q-12 -> RULING-1 (stays open only by a parenthesis; no entry).

## Findings

- RULING-1 CONFIRMED (doc/design; effort: one Questions entry; blast: U5's pcrec hunk; blocks U5's text, not U1-U4).
  Q-12 (OPEN with main per COMMON: U5's DFA-path include writer) is CITED once (rev 3:1088, "main confirms the
  writer, Q-12; booked here so no builder chooses it") but has NO entry in "Questions for main and the owner"
  (rev 3:1269-1356 carries Q-1..Q-10 and Q-13; no Q-11, no Q-12; `grep -n -E 'Q-1[12]'` over rev 2, the rev2->rev3
  diff and evidence4: the only hit is :1088). So the open question has no question text, no options, no leaning and
  no trigger, and the same sentence books the writer ("booked here so no builder chooses it") as if settled. Q-12
  stays OPEN in substance only by that parenthesis. Q-11 is skipped with no trace (a numbering gap a reader will
  look for). FIX: a Q-12 entry (MAIN; OPEN): the target-headers mark vs another writer, U5's, with its leaning; the
  :1088 sentence says "PROPOSED, pending Q-12"; say whether Q-11 was retired.

- RULING-2 CONFIRMED by reading (design; a RULING QUESTION for the kit manager on Q-9; effort: one re-ruling + a KS2/Q-5
  rewrite; blast: every finder row on every handoff if built as worded; blocks U3). Q-9 as ruled and as rev 3 states
  it (rev 3:1344-1345 "On ADVANCE, `count`, `result_decl` and `on_miss` gain MF_PH_DEFINE (the existing "read at
  define where stated" mechanism, as `moved`/`fold`/`note`)"; KS2 rev 3:378-382 "on an ADVANCE site they become read
  at define WHERE STATED ... That is a MEANING step of the ADVANCE statement"; Q-5 rev 3:1308-1309 "read at define where
  stated on ADVANCE") names a scope the kit's mechanism cannot express: the phase is a column of the FIELD
  (`MF_FIELD(name, phase, ...)`, BASE memfn/src/fields.def:20-24), with no handoff axis; the three precedents it
  cites are DEFINE|USE on EVERY handoff (moved :394, fold :381, note :363), not "on ADVANCE". So the ruled words,
  built literally, are a meaning step of EVERY statement (COMMON S-1: 2,026 c-default + 3,015 c-vm movers, job
  u3_default DONE rc=1, against the text's 116), not of ADVANCE's; and the MF_SITE_ABI 34 reader list (rev 3:383-391,
  "a MEANING step of the ADVANCE statement") is mis-scoped by the same amount. Not re-traced here (FIXIND's). The
  ruling question, three shapes, each changes a ruled word: (a) the three gain MF_PH_DEFINE on every handoff and
  every finder row's serves list (FD_SERVES_COMMON) serves them MF_ANY (the builder's `ocserves`): a step of every
  statement, Q-5 and KS2 restated so; (b) a per-(field, handoff) phase: a NEW mechanism added for one admission (memory
  pcrec-general-mechanisms-not-special-cases; needs its own argument); (c) no phase change: the admission reads the
  one `mf_hooks` set pcrec passes at define and use alike (rev 3:381-382's own premise; the lane's prototype reads
  `def->count` directly, evidence4 diff) and "gain MF_PH_DEFINE" leaves the ruled text. Rev 3 cannot mark Q-9 "RULED
  as rev 3 proposed" until the kit manager picks one; (c) also needs the premise "pcrec's ADVANCE builder passes one
  hook set at define and use" stated as a contract for every future ADVANCE writer (G2's kit-declared case included).
  THE ACCEPTED NOTE ALREADY SAYS IT: its KS6 row (spans_arch_rev3.md:346) disposes a fields.def change as "a row here
  ... AND a `serves[]` entry in every contract asked on such a site, else the gate declines the generic arm for a
  STATED value no contract serves". Rev 3's phase change (KS2 :378-382, Q-5, Q-9) names no `serves[]` change, so it
  departs from the note's KS6 disposition without a Departure line: shape (a) is the note's own rule; (b)/(c) are
  Departures to list for main.

- RULING-3 CONFIRMED (design + speed; a RULING QUESTION on D186 add. 3 / Q-13's adopted text; effort: one defining
  sentence + a plant; blast: every regime row, PAIR-r now, V1-r and S16 later; blocks U4). D186 add. 3 (launcher
  quote; rev 3:220): "Only a caller-named --analysis bundle STATES a regime ... A blind or NONE compile sets no
  SF_STOP_SPARSE". Rev 3's named bit (rev 3:633-635, adopted by Q-13 "as rev 3 proposes"): "set iff the answering
  CHAIN HOLDS a caller-named bundle". Holding is not stating: two compiles in which the byte-rate the regime reads IS
  the shipped default prior (Q-1's option (A), which the owner rejected) get `named` = 1 under every reading of
  rev 3's clause (and under the builder's keying, OC-U4-2). Repro on `$R/tproto_notes/var/u4/pcrec`, `-p rx
  --engine=vm --pattern '"[^"\n]*"'` (qs; `Pattern:` headers checked), 4 compiles:
  (i) no `--analysis`: span walk (4 memchr), `RX_FINDINGS "byte-rate=default:1822fb973b95a4da"`;
  (ii) `--analysis=default` (the store's default by name; rxt_find.c:279-287 marks it STOP_STORE): PAIR-r's leapfrog
  (6 memchr), the SAME findings stamp `byte-rate=default:1822fb973b95a4da`;
  (iii) `-I $R/RULING/named/bun --analysis=u8only` (onehot-e with `serves byte-rate when utf8` only; the byte-mode
  answer falls through to the default terminal): PAIR-r, the same default stamp, C byte-identical to (ii);
  (iv) `--analysis=onehot-e`: PAIR-r, stamp `byte-rate=onehot-e:...` (the ruled case).
  So (ii)/(iii) decide a regime from the authored default prior, and their findings stamp is identical to the blind
  compile's while the program differs (a stamp that no longer names what decided). Expected under D186 add. 3's
  words: (ii) and (iii) set no SF_STOP_SPARSE. FIX / question for the kit manager (Q-13 re-ruled) and main: `named`
  = "the LINK THAT ANSWERED the byte-rate query is caller-named and is not the store's `default`" (findings.c knows
  the answering link: it writes it into the stamp), and the stamp carries the bit so two programs never share one
  findings string; plus a plant "named = chain-holds" whose net is (iii). If the owner means `--analysis=default` to
  count as naming a regime, that is a question back to him (it is option (A) by name), not a builder's choice.

- RULING-4 CONFIRMED by grep (design/doc, for MAIN; effort: Departures + register lines; blast: the note's STOP rule;
  blocks the U3/U4/U5 texts' "inside the map" claim, no code). Rev 3:16-17 "This design stays inside its site map
  (S1-S17, KS1-KS8)" and Departures rev 3:811 "NOT LEFT: no site outside the note's map is touched (STOP rule checked)"
  are FALSE for what rev 3 ADDS since rev 2. Each of these is a touched site and NONE is in the accepted note's site
  map (`grep -n -E '^\| (S[0-9]+|KS[0-9]+) '` over $R/R/subject/spans_arch_rev3.md: S1-S17 rows :324-340, KS1-KS8
  :341-348) nor in its register (0 hits each: `pcrec_emit_prologue`, `findings.c`, `MF_ANALYSIS_LIST_V`,
  `MF_INC_STDLIB_H`, `pcrec_memfn_target_headers`/`target-headers`, `kit_byte_rate`, `FF_PAIR_SHOT`, `SF_STOP_SPARSE`):
  (1) U3's include writer, a line in `pcrec_emit_prologue` (BASE src/gen/emit_dfa.c:17965; rev 3:950); (2) U5's
  writer, the target-headers mark (src/gen/memfn_targets.c:230) and the re-stated assertion in `pcrec_memfn_art_end`
  (src/gen/memfn_sites.c:1114; rev 3:1084-1088); (3) U3's public `mf_includes` bit `MF_INC_STDLIB_H` + its
  memfn/src/includes_c.def row (rev 3:332-333, :1309: "a public-interface addition"); (4) U4's named bit: pcrec's
  setter in src/core/findings.c (rev 3:631-635), its copy in `pcrec_memfn_analysis_build` (memfn_sites.c:345, the only
  writer of the analysis object; rev 3 does not name it, the builder had to: OC-U4-2), and the analysis object's
  layout in memfn/include/memfn.h (`mf_akind`, `MF_ANALYSIS_LIST_V`, memfn.h:1527/1543; D162's object, which the note
  RELIES ON only for H2/H7/S15, note :243). The note's site map was the STOP rule's population; a design that adds a
  public seam bit, an analysis-object layout step and a pcrec findings-resolver hunk is a note-level change for main,
  and these are exactly the hunks D212 add. 4 now lets land. FIX: Departures lists each as an ADDED site (or main
  extends the map), each with its register disposition or "no register row" stated (the note's row 47 is about a
  deny mechanism at the seam, note :521, so it does not absorb the analysis-object layout step or the includes bit;
  rev 3's register table has no line for either); "NOT LEFT" withdrawn.

- RULING-5 CONFIRMED by reading (doc/design, a QUESTION for main; effort: one sentence each; blast: U7 and U6c's
  schedule; blocks nothing before U6c). Hand-mapping D212 add. 4 ("approved through u5"; NOT covering U6c's pcrec bound
  statement, U7, Q-2/Q-4) onto rev 3: it SETTLES Q-6 (rev 3:1315-1318), the H5 PF comment hunk (:833) and the U3/U4/U5
  PCREC lines (:946, :1081); rev 3 never treats it as a build go (:85, :221, :946, :1315: "NOT a build go"); Q-2/Q-4
  stay HELD (:1295-1306). Two places where rev 3's mapping is not one statement: (a) U7 is BOTH exempt and held in one
  table cell, rev 3:222 "The KIT halves of U3-U5, U7: kit-exempt ... U6c's pcrec bound statement and U7: still HELD"
  (and :85-86 "U7 ... stay held"), while U7's own text (:1154-1158) names only kit work (vany.c's
  `mf_kernel_find_any` under the existing `-fmemfn-simd`) and no pcrec hunk. Either U7 has a pcrec hunk (name it) or the
  owner's exclusion of U7 means the KIT exemption (`kit-design-under-hold`) does not reach U7, which only main/the owner
  can say; rev 3 must not leave both. (b) U6c: rev 3 turns "D212 add. 4 does not cover U6c's pcrec bound statement"
  into "it stays HELD" (:1137, :1316-1318), reversing rev 2's reading "inside [PRIME-SPAN]'s exception already" while
  U6a's census and U6b's PRIMESYNC delegation (also pcrec hunks of the same [PRIME-SPAN] unit) stay under
  `prime-span-in-unit` (:222 "U6: `prime-span-in-unit` (the one exception, Q-M2)"). Add. 4's silence is not a
  holding; the conservative reading is fine but must be stated as rev 3's reading pending main, with the
  question posed (it has no Q entry: Q-6's record line only), not as a ruling's content.

- RULING-6 CONFIRMED by reading (design; standing question "sibling of a family" on what rev 3 ADDS; effort: one
  paragraph; blast: the fd_form enum's meaning; blocks U4's text). `FF_PAIR_SHOT` is a NEW `fd_form` value for "PAIR's
  leapfrog, one shot" (rev 3:528-541, :606, G3 :142-144), which `wf_wsearch` maps back to `MF_WSEARCH_PAIR` and whose
  arm (builder, OC-U4-5) reuses ofsskip.c's `ofs_pair_text`. Two binding records read against it and rev 3 reconciles
  neither: (a) r259 F12, RULED: "Each form is mapped onto the existing member it extends (FF_PAIR, FF_MFIND under
  D197)"; (b) the note's PREVENTED entry rev 3 still carries at :1400, "a second home for a two-member one-position find
  beside PAIR (F19)". r262 F64's ruling ("giving PAIR-r its own renderer key") is the later, specific text and can
  amend (a) for PAIR-r, but rev 3 cites F12 only for the OTHER direction (:526 "F12's ruled-out shape-only form") and
  withdraws only its own G3 ("G3's 'no value added' is withdrawn", :540). It must say: r262 F64 amends r259 F12 for
  PAIR-r (a pick split by ROW, not by method), and why a second pick for the same two-member find is not F19's second
  home (the question is one, the pick is only the renderable-set key). GENERAL FORM it introduces, unnamed: "a pick is
  what T-FIND's renderable-set gate reads, so two rows of ONE method that must hold on different frames need two
  picks" (pick = method x row-gating). Its sibling inside rev 3 is decided the other way: V1 keeps ONE pick and plans
  "a SECOND renderer row of the same pick on another frame" for the resumable V1 (:676-681, U-e :771-773). That plan is
  safe only while every row picking FF_V1 is regime-gated (V1-r is the only one); U-e's trigger should carry the
  same check ("no shape-only row picks FF_V1 on the new frame, else a split pick as F64"). Unlock with trigger: name the
  rule once (G3 or plan_frame's row) so the next frame-split method does not re-derive it.

- RULING-7 CONFIRMED by reading (design; standing question "general form" on what rev 3 ADDS; memory
  pcrec-general-mechanisms-not-special-cases; effort: one choice, ties to Q-12 (RULING-1); blast: every future kit
  libc include on a path whose prologue runs first; blocks U3's pcrec hunk text and U5's). r262 F61's fix offered two
  shapes and asked that "whose call it is" be named: OC-13's prologue line, or `pcrec_memfn_art_end`'s assertion
  re-stated as "the mark or the prologue wrote it", "SERVING U5 TOO". Rev 3 takes BOTH, one per unit: U3 adds a FIFTH
  `need_string_h` customer to `pcrec_emit_prologue` (rev 3:950-957, "valid on the VM path ONLY"), and U5 uses "the
  general writer that already exists", the target-headers mark, and re-states the assertion (rev 3:1084-1088). BASE
  agrees the mark is general: `pcrec_memfn_target_headers` (src/gen/memfn_targets.c:215-253) writes every kit header
  fact (`pcrec_memfn_art_includes`) not already ahead, after the last emit, on every target, both engines; the only
  thing that forbids it today is the assertion's wording (memfn_sites.c:1139-1141, `cx->job->string_h`, "the prologue
  did not include"). So after U5 the same fact (`MF_INC_STRING_H` on a kit art) has two writers chosen by engine, and
  U3's line is a path-specific special case of the general mechanism U5 adopts; the reason it is not used at U3 is
  not stated. FIX: U3 adopts the mark + the re-stated assertion (one writer, U5 then adds nothing), or rev 3 states the
  measured reason the VM path needs the prologue line (e.g. include ORDER bytes on the VM path: then it is a byte
  argument, and U5's mark moves no prologue byte), and Q-12 (RULING-1) asks main the one question for both paths, not
  U5's alone.

- RULING-8 SUSPECTED / CONFIRMED-by-grep (doc; effort: two lines; blast: the header's record; blocks nothing).
  (a) SUSPECTED: STATUS (rev 3:9-12) states "Main has ruled (2026-12-20, this lane's rulings file) that the owner's U1
  go RE-ATTACHES once rev 3 fixes F76 AND re-check r263 confirms F40-F46 and F76". r262's ruling left that to main
  ("Main is told, and decides whether the go re-attaches once rev 3 fixes F76 and a re-check confirms F40-F46 and
  F76"); rev 3's sentence is the decided form. Its only cited record is the lane's rulings file (denylist); it is NOT
  among COMMON's "RULINGS SINCE r262", nor in plan.md at feb75f7a4 or requests.md at dc70d4dd1 (`grep -i -E
  're-?attach|spans u1 go'`: 0 lines). Confirm: the coordinator checks main's record; if main has not ruled it, rev 3
  restores r262's "main decides whether". (b) CONFIRMED: the header's RULINGS READ list (rev 3:20-22) still reads
  "D186 (+ add. 2)" and "D212 (add. 1, add. 3)": it omits D186 add. 3 and D212 add. 4, which rev 3 cites as binding
  (:84-88, :220-221), and the kit manager's Q-9/Q-13 and main's d3e03226d rule. Add them (with the c206fff4e record
  item the coordinator holds).

## PROBED-AND-HELD

- Owner/ruling quotes added or kept in rev 3, checked verbatim against decisions.md at feb75f7a4 (copy
  decisions_main.md) and the r262 ruling: DIS-3 in full (:10467); D212 add. 1 item 3 "[CLASS-RUN-SKIP]'s own units
  past RM-5, new opt rounds" (:10482); D212's Decision sentence "No public flag bit at design time; ..." (:10481);
  `flip-flag-budget` "agree with lean. In particular we should do the flag cleanup next session" (:10478);
  `exit-set-form` (:10473); `kit-design-under-hold` (:10482); D186 add. 2's two sentences (:10121); D169 addendum "use the
  walk when the subject is not known" (:9941); "one-byte sites keep LIBC (D1)" (:9937); D197's "a measuring instrument
  only. It is never a pick" (:10292, quoted of FF_MFIND's fused row); r262 ruling quotes for F62, F64, F76, F77: all
  verbatim (14 quotes). "spans-hold-exception: approved through u5" and "spans-rate-source: agree B" agree with the
  launcher's quotes (not in decisions.md: the coordinator's c206fff4e item, not re-filed).
- D186 add. 3's sentences mapped onto rev 3: :220 (rulings table) and Q-1 :1271-1274 restate it word for word
  ("Only a caller-named `--analysis` bundle states a regime for the regime rows (PAIR-r, V1-r, `SF_STOP_SPARSE`). A
  blind or NONE compile sets no `SF_STOP_SPARSE` and keeps the walk; the known loss cells stay reported"); every
  regime use is gated so (PAIR-r/V1-r rows :606-607, U-b :765, U5 :1091, U6c (ii) :1146-1148, U4 gate :1062, standing
  question 3 :1384-1385). Held except the named-bit definition (RULING-3).
- D212 add. 4 not treated as a build go anywhere (:85, :221, :946, :1081, :1315: 5 sites); Q-2/Q-4 HELD (:1295,
  :1303); U6c's pcrec bound held (:1137, :1316). Residue RULING-5.
- Q-9's text in rev 3 (:1342-1351) agrees with the launcher's quote in every clause (MF_PH_DEFINE on ADVANCE for the
  three; DEFINE statement read by K-vmspan; walks today's arm, never refused; admission-refusal witness; folds into
  MF_SITE_ABI 34). The scope problem is the ruling's, not a misquote: RULING-2.
- Every commit hash rev 3 adds resolves (`git -C /Users/claude/pcrec cat-file -t`): d3e03226d, bee68378c, 5a55e750e,
  16ae3b24a (commit); f0abfc513, f36027db2, dc70d4dd1 (commit); c206fff4e does not (the coordinator's item).
- Register rows rev 3 changed since rev 2 (49, SP-1, SP-3, 31/32, H-SITES, H-ABI): each matches the note's register
  text (note :504-536, :549, :579). Row 31/32's "NOT met" holds: `SF_STOP_SPARSE` reads `kit_byte_rate` via
  `kit_mass`, no `cand_ppm_*` (rev 3 :1180; builder finder.c:857-902).
- Sibling of a family on rev 3's additions: `fd_scope(s, def)`'s hook test is carried identically to K-stayfwd and
  K-prime (:364-365: "no counter and none of the four hooks (as K-vmspan)"): HOLDS. `fd-pair-r`/`fd-v1-r` follow the
  family's row-id naming: HOLDS. `MF_INC_STDLIB_H` is one more row of includes_c.def's table: HOLDS (its site-map
  status: RULING-4). The `named` field sits in `mf_akind` (per kind) but carries meaning for the byte-rate kind only
  (OC-U4-2/-4): acceptable while no other kind feeds a regime row; its unlock trigger is the first regime row reading
  another kind (not stated in rev 3; noted, not filed).
- Compile count: 4 pcrec compiles (budget 300), all under scripts/watchdog; no answer pools run (emitted-C compares
  only), so no witness length applies.

## End
Summary: 8 findings (RULING-1..7 CONFIRMED; RULING-8 (a) SUSPECTED, (b) CONFIRMED); ruling questions: Q-9 scope (RULING-2), the named bit vs D186 add. 3 (RULING-3), U7/U6c hold reading (RULING-5); F77-F83 FIXED, F64/F83 text agree, F76 wording no mismatch.
CRITIC COMPLETE RULING 2026-12-20 15:02

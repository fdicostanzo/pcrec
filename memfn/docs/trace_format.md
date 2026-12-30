# MFTRACE — the kit's selection trace (format)

[MEMFN-ROWCON] N1 (`docs/design/memfn/row_contracts.md` §3-§4); the record
set below is N3's, where the gate ENFORCES (§5). Written by
`memfn/src/gate.c`, called from the kit's one selection walk
(`compose.c` `kit_walk`, R4e'.0, over the composer's arms (`select_arm`),
the run compare's rows (`runcmp.c` `rc_row_of`) and the offset-skip
function's `fn_rows[]` (`ofsskip.c` `fn_select`)) and from `mf_use`'s
re-check.

## Turning it on

`MF_TRACE` is a compile-time switch, OFF by default. The kit compiles with
`KITFLAGS = $(CFLAGS) …`, so a traced pcrec is

    make BUILD_DIR=<scratch dir> CFLAGS="-O2 -g -DMF_TRACE"

and needs no pcrec source change. Records go to stderr; nothing reaches an
artifact. A trace build is a SCRATCH build: its reach counters are
process-wide (not per art), so it is neither quiet nor re-entrant.

## Records

Every record is one line, `MFTRACE <kind>` then space-separated
`key=value` tokens, keys in the order given. Each selection writes one
`SEL`, one `ROW` per row it evaluated (in table order, up to and including
the chosen one), and one `END`.

    MFTRACE SEL table=T art=A site=H phase=P <what>
    MFTRACE ROW table=T art=A site=H phase=P row=R verdict=V gate=G fields=F
    MFTRACE END table=T art=A site=H phase=P chosen=R would_decline=W fields=F [moved_from=M]

- `table`: `arms` (the composer's arm table), `runcmp` (the run compare's
  rows) or `fn` (the offset-skip function's `fn_rows[]`, R4e'.0: its BODY
  slot's walk, one per FUNC part the offset-skip and pre-check sites
  define). A table with SLOTS writes one selection per slot asked; a slot
  that holds no row is not a selection and writes no record (the PREFIX
  slot, born empty, writes none until its first row lands).
- `art`: the art's number in the process (1, 2, … in `mf_art_begin` order;
  pcrec makes one per Job attempt).
- `site`: the site's handle (`arms`; `fn`: the calling site, the
  offset-skip site or the pre-check composite), or `-` (`runcmp`: the run
  walk has no handle).
- `phase`: `define` (the arm walk in `mf_define`, over the site and the
  define hooks; `mf_emit`'s walk is labelled `define` too, though its gate
  reads the define AND use fields, since the one-call entry holds both hook
  sets: r4gfix; the `fn` walk, inside a define, over the calling site and
  its define hooks), `use` (the re-check of the chosen arm in `mf_use`, every
  use and every `mf_call`, over the use hooks), `run` (the run compare's
  walk over one RUN term; it runs inside a define or a use).
- `<what>` on `SEL`: `form=… op=… handoff=…` (arms and fn; the classes of
  those fields of the site), or `run=<class> len=<run_len>` (runcmp).
- `verdict` on `ROW`, what the walk did with the row:
  - `DENIED:<deny>` — skipped by a deny bit (`MF_D_RUN_OVERLAP`), or,
    printed as plain `DENIED`, by the row's own `--memfn=no-<name>` (an
    options.def row, R4e' batch 1); the gate
    is not asked (`gate=-`);
  - `DECLINED` — the gate declined it (`gate=DECLINED`, its fields), and
    the walk moved on; its predicate was not asked, or was asked and does
    not hold;
  - `DECLINED:PRED_HOLDS` — as `DECLINED`, and its predicate HOLDS: without
    the gate this row was the choice. A trace build asks a declined row's
    predicate for this (every predicate is a pure function of the site and
    the hooks); a non-trace build never does;
  - `PRED_FALSE` — the gate passed it and its predicate did not hold;
  - `CHOSEN` — the gate passed it and its predicate held; the walk stops;
  - `RECHECK` — the `use` phase's one row, the chosen arm re-checked.
- `gate`: `PASS`, `DECLINED`, or `-` (not asked). Since N3 the gate
  ENFORCES: a `DECLINED` row is never `CHOSEN`, and a `RECHECK` with
  `gate=DECLINED` is a use the kit REFUSES.
- `fields`: `-`, or every field the gate declines, comma-joined, each
  `name:R1:UNSTATED` (rule 1: the row uses it and it is unstated) or
  `name:R2:<class>` (rule 2: stated, and the row does not serve its class).
  Field and class names are `memfn/src/fields.def`'s.
- `chosen` on `END`: the chosen row, or `-` (no row served: the kit
  refuses the site, and `fields` are the last declined row's, its total
  fallback's, which the refusal text names), or `none` (R4e' batch 1: an
  OPTIONAL slot chose no row, which is the ordinary answer and NOT a
  refusal: the `fn` table's PREFIX walk, and a PREFIX row's named rung
  re-asked by `kit_ask`; `fields` are the last declined row's, or `-`).
- `would_decline` keeps N1's meaning, so N2's census reads an enforcing
  build unchanged:
  - at `define` and `run`: `1` iff the gate MOVED the selection, i.e. the
    first row whose predicate held was declined (N1: "the WARN gate would
    decline the chosen row"). `fields` are THAT row's failing fields and
    `moved_from=` names it; the chosen row is where the walk went instead.
    `0` if nothing moved, `-` with no row;
  - at `use`: `1` iff the re-check failed, i.e. the kit REFUSED the use
    (`fields` are the ones the refusal names), else `0`.
- `moved_from` (trace builds, define/run only): the row the gate moved the
  selection off. Absent when nothing moved.

THE WINDOW FAMILY (D172 S2 commit 1, `memfn/src/window.c`; an art previewing
`"window-family"` only) writes the same three records for its own walks:
`table=wfA` (Table A, one selection per alternative), `table=wfM` (the MARGIN,
the choice over alternatives), `table=wfE` (Table E, the frame), `table=wfn`
(the FUNCTION SLOT, R-64 U2, docs/design/memfn/walk_vector.md §3.4.3: one
selection per E-find site, after its search row is chosen; its one row
`walk-fn` holds where that row is a WALK, B-walk-table or B-walk, and is
DENIED under `walk-vector`), `table=wfl` (the LOOP SLOT, R-67 U1,
docs/design/memfn/walk_loop.md §3: one selection per E-find site whose
function slot holds, walked after it; its one row `walk-loop` holds where the
search row is B-walk with 1 to 4 compares, the plain resume, a core offset >= 0
and the stop at d >= 0, and is DENIED under `walk-loop`) and, where
Table E chose E-find (D172 S3), the finder's own `table=fd` walk for the stop
(fd_find, T-FIND: D-hors first, the resume included; until span_pick 1e a
`table=wfD` walk, Table D, came first, its D-hors now `fd`'s row and its
D-one every other row's resume: tests/memfn/row_map.tsv), and `table=wfS`
(the span form table, R-47 U1, docs/design/memfn/block_span.md §3: one
selection per one-class stretch of the plan, at E-find sites and at floor
sites alike, written where the plan's stretch list is stored; each of its
records carries `at=I k=K` after `phase=`, the stretch's first plan entry
and its length, so one site's stretches are told apart: review r72 SLOT-7; any table's tag prints so, as `key=value` tokens between `phase=` and the record's next own key (`chosen=` on an `END`), and a reader skips them, `(?:[a-z_]+=\S+ )*?` before `chosen=`, as tests/memfn/reach_equal.py, memfn/tests/g2/run_part_census.py and the traced-define greps of run_g2_win.sh and run_finder.sh do: review r75 SLOT-1),
each at `phase=define`, `site=` the handle the define will take; a query (`mf_ask`,
`mf_wdecide`, NONE or framed, and the family's own quiet ask of today's rows) writes none; under MF_TRACE every window define also re-asks its phase-1 reply and compares it with the define's record (plan_frame.md §4.1, the agreement), writing nothing when they agree and refusing the define (`mf_define: the window family's phase-1 reply differs ...`) when not.
Its own tables' rows (wfA, wfM, wfE, wfS, wfn) are not in the reach registry's printed
tables (the family's floors are G2's, `memfn/tests/run_g2_win.sh`); D-hors,
an `fd` row since 1e, is. Each window site a define renders
also writes its PATH ID (window_site.md §2.7):

    MFTRACE WPATH art=A site=H path=P arm=R fd=F

- `path`: the decision's path (`parked`, `reseed`, `mass`, `floor`, `empty`,
  each `+pin` where C-pin fired; mf_wreply.path), then `+hors` where E-find
  resumes by D-hors (T-FIND's row, B-hors's text; phase 2, so never in
  mf_wreply.path);
- `arm`: the row that renders it (`wf-floor`, the family's floor, `window-search`,
  E-find, or the form id of today's row the plan was translated for);
- `fd`: the finder row that decided its find (a routed row, or the FIND
  slot's row deciding E-find's stop: `fd=D-hors` names the row that decided
  E-find's skip, whose pick finds no stop), `-` for none.

THE CANDIDATE LIST (span_pick unit 1d, `memfn/src/window.c` `cands`; the
"every candidate, the incumbent" of span_pick.md's "The trace", stage 1: no
price). A define's decision writes, per alternative in index order, the
records below, in this order, before its `WPATH` where it writes one (a
define whose site no WPATH describes, such as `(^)*ab`'s, writes WCAND records
and no WPATH): the alternative's POSITION
records (one per position after C-meet, in offset order), its F0 record (if
it has an F0), then its WALK records (one per walked offset, in LISTED order).
Together they carry every fact Table A's KEY rows (A-mass, A-model) and
C-model read, so two decisions with equal records pick the same stop and
verify offsets.

    MFTRACE WCAND table=wfA art=A site=H phase=define src=pos alt=I off=D members=K cost=M core=C stop_ok=S stretch=T walked=W key=Y incumbent=N
    MFTRACE WCAND table=wfA art=A site=H phase=define src=f0 alt=I off=0 own_members=K own_mass=M
    MFTRACE WCAND table=wfA art=A site=H phase=define src=walk alt=I idx=J off=D own_members=K own_mass=M scan=S

`src=pos`:
- `alt`: the alternative's index in the site's list; `off`: the position's
  offset from the candidate;
- `members`, `cost`: the meet's member count and what a search for it costs
  under the handed rates (`kit_find_cost`: in cycles, 1e-7 a byte of text, or its
  SUM mass where the site denies `pair-price`; the NONE table without rates);
- `core`: 1 iff the position lies in a span's core; `stop_ok`: 1 iff it may
  be a STOP (core, not the full set: A-mass's domain);
- `stretch`: 1 iff the position lies inside a stated run stretch (the TIE
  table's first row): A-mass breaks a cost tie at a stretch position to the
  HIGHER offset (T_MASS_STRETCH), at any other to the LOWER (T_MASS_SET);
- `walked`: 1 iff the alternative lists a walked span there (a one-position
  span at an offset other than 0), whatever its entry;
- `key`: 1 iff Table A chose it as its alternative's stop; `incumbent`: 1 iff
  it is THE stop of the plan (the alternative the MARGIN chose).

`src=f0`: F0's OWN set (the first verify-YES span starting at offset 0), as
A-model prices it: `own_members`, `own_mass` (CAP mass).

`src=walk`: a walked offset AS STATED, at list index `idx`: its OWN set's
`own_members` and `own_mass` (CAP mass; the meet may differ), and `scan`: 1
iff it may be the stop (one member, core). The list order is an input: C-model
exchange-sorts the others by mass over the listed order.

NOT YET IN THE RECORDS: M's inputs (A-parked's k0 facts, each alternative's
`entry` and the verify-YES meet at offset 0). They come with row 1's
independent control (span_pick.md "The independent control").

A query writes none (as for the walks). The T-VERIFY steps write no record of
their own: every holding step applies, and the plan's shape is `WPATH`'s
`path`.

A define whose site's find a finder row decides writes `MFTRACE FDROUTE
art=A site=H row=ROW arm=CT ren=REN frame=FRAME[ fn=FN]`: the routed row and its arm's contract row,
or (D172 S3) the row deciding E-find's stop and `arm=E-find` (its pick is
E-find's to render: B-fn, B-pair, B-memchr, B-walk-table, B-walk, and since span_pick 1e
B-hors, so D-hors writes `row=D-hors arm=E-find` where it wrote no FDROUTE
before). `ren` is the RENDERER row, the third member of the key the text is
keyed by (frame row, method row, renderer row): for E-find its search
renderer row (`B-pair`, `B-memchr`, `B-walk-table` (R-62: WALK where the
stop has no offered table and its test writes six compares or more),
`B-walk`, `B-hors`) or its FUSED row
(`B-fn`, rendering the whole triple), for the composer the search renderer
table's E-stmt row (window.c `ren_search`) whose arm rendered the pick. `frame`
(since plan_frame.md 3.0a) is the T-FRAME row it rendered on, `E-find` or
`E-stmt`. Both are read off the row that rendered: for the composer its
E-stmt row's own `id` and frame (since the r1 s30a review's fixes; the ids
equal the arms' contract rows today, so no line moved), for E-find its
search or fused row and its skeleton row. `fn` (R-64 U2) is printed only
where the function slot chose a row (`walk-fn`: the search row's find is
written as the use of the site's walk macro, its body that row's own
text, so `ren` is unchanged); a reader splitting the record into `key=value`
tokens reads it as one more key. tests/memfn/renderer_rows.tsv
declares the (frame, row, ren) triples; rows_check holds every triple the
traces print to it.

The composer's `table=fd` FIND walk also writes the D-hors ROW record
(`verdict=PRED_FALSE gate=PASS`, or DENIED under `window-skip`), a row the
composer can never answer: it states no stop, so D-hors's facts never hold for
it. In the fd record "not applicable to this asker" and "asked, false" print
the same line. (Since plan_frame.md 3.0a E-stmt's renderable set also lacks HORS, so
the row would decline there even if its facts held: F18's residue, the record
still the PRED_FALSE line, since the facts are read first.)

THE TRACE SHADOW (D172 S2 commit 3, `MFTRACE WSHADOW`) RETIRED at S2 commit 6
with the old path it compared against (window.c `wf_shadow`, `memfn/tests/
wshadow.py`); its last readings are docs/dev/lanes/wsc3_report.md §2 and
wsc4_report.md §4.3.

`grep 'MFTRACE END' | grep 'would_decline=1'` is the would-decline census:
selections the gate changed, plus refused uses. `chosen=-` lines are the
define/run refusals; `chosen=none` lines are not (an optional slot that
chose nothing).

## The ask (mf_ask)

Every `mf_ask` (the define-time query; the MF_TRACE define's own re-ask,
r17b_prime.md §4.5 rule 2, included) writes one line after it answers:

    MFTRACE ASK art=A rc=R exists=E libc_free=L includes=I proof_n=N

- `rc`: 0, or -1 (a refusal: every other field then reads the zeroed
  class).
- `exists`, `libc_free`, `includes`: the class's members of those names.
- `proof_n` (review 2026-11-16 r27 SEAM-5): the count of proof rows the
  class carries (MF_CLASS_V 11's counted `proof`; 0 on a class that proves
  nothing), the per-reply fact R-45 plan B turns on.

A presence ask (`out->npres` > 0) also records its links as `MFTRACE FD`
lines with `phase=ask`.

## The landmark context (PCTX)

R-55 (docs/design/memfn/landctx_design.md rev 3.1, "WHY A PCTX RECORD" and
"The landmark, the order and the decision"). The format is fixed with the
statement (`MF_SITE_ABI` 31, unit LC-1a); its WRITER is the define's close,
`kit_pc_close` in compose.c (unit LC-1b), which runs after the render row's
define: it asks the `pc` table for an undecided site of THE ASK POPULATION
(an ASSIGN site whose `ret_pred` names a landmark entry stating w >= 1;
the member landmark and the run landmark are asked earlier, in their
render, before the text that reads the decision) and then prints one line
per `pspans` entry stating a context (w >= 1), on every defined site but
a window plan's (the window family reads no context):

    MFTRACE PCTX art=A site=H entry=I kind=member|run role=landmark|lead|rest|presence|test w=W exact=E bits=B pbits=b1,..,bw row=PC1|PC2 checked=MASK render=ROW body=ROW|- rungs=N why=-|deny|render|body|rung|role

- `art`, `site`: as on `SEL`; `entry`: the index in `pspans` (FD
  slot=PRES's `pred=`, the join key with it on (art, site, entry)).
- `kind`: the entry's spelling (a member's context terms, the run's span
  indexes before position 0); `role`: the entry's part in the site's
  layout -- `landmark` (the entry the site's `ret_pred` keeps for the
  handoff), else for the run `test` (its link verified) or `presence`,
  for a member `presence` (unverified), `lead` (verified, order 0) or
  `rest` (verified, later); `w`: the context's length; `exact`: the entry's `ctx_exact`.
- `pbits`, `bits`: `pbits` the information bits PER POSITION, `8 -
  ceil(log2 |S|)` (one member 8, all 256 0), and `bits` their SUM
  (landctx_design.md rev 3.1); printed, read by no decision.
- `row`: the `pc` table's decision on the landmark, PC2 on every other
  entry. PC2 has `checked=0`, and `why` names the reason no check was
  rendered: `role` on every entry that is not the landmark (no ask),
  and on a landmark the first failing rule in the order `deny` (P2,
  `--memfn=no-pres-ctx`), `render` (P3, the render row is not a
  pre-check ASSIGN row), `body` (P4, the run's BODY row is not scalar),
  `rung` (P4, a SIMD rung was chosen). PC1 has `checked` all w bits and
  `why=-`. `render`, `body` and `rungs` are the decision's inputs (the
  render row, the run's BODY row or `-`, the rung count), on the
  landmark read off the decision's record (`site_rec.pc`); on another
  entry `render` is the site's arm, `body` `-` and `rungs` 0.

## Reach (at exit)

At process exit, one line per row of each table, in table order, one
per (row, used field, class) cell that was reached, and one REACH_DROPPED
line:

    MFTRACE REACH table=T row=R chosen=N asked=A
    MFTRACE REACH table=T row=R field=F class=C n=N
    MFTRACE REACH_DROPPED n=N

- `chosen`: how many selections chose the row (`define` and `run` phases;
  a `use` re-check is not a selection). Every row is listed, 0 included.
- `asked` (R17-b' B3b, lane b3breach): how many selections chose the row
  AT THE ASK, never counted in `chosen`: the presence span links a public
  `mf_ask` decides (`fd_pres` FD_PRES_ASK; their END records say
  `phase=shadow`, their `MFTRACE FD` records `phase=ask`). A pre-check whose
  every span P2 drops is asked and never defined, so `asked` is the only
  count of P2. (B4' retired the finder's define-time shadow, `fd_shadow`, which
  repeated per slot and layer and stayed uncounted.) A row whose
  `tests/memfn/rows.tsv` signature carries ` phase=ask` is held to its floor
  on `asked` by `n2_report.py --floors`; every other row on `chosen`.
- A cell counts, for each `END` with a chosen row, each field the row USES
  at that phase on that site, by the value's class (`UNSTATED` where the
  field was unstated). Only nonzero cells are printed.
- `REACH_DROPPED`, always the last line: `MFTRACE REACH_DROPPED n=N`, the
  selections whose row found no counter slot (the registry holds 32 rows;
  17 exist at R4e'.0).
  N is 0 in a sound trace; a nonzero N means some row's `chosen` above is
  an undercount, and the census (`n2_report.py`) reports it ([MEMFN-ROWCON]
  N4).

- `KITMASS` (span_pick 1b fix, D187's count) is RETIRED at span_pick 1c:
  `kit_mass` takes byte sets only (no cube reaches it) and a presence run
  byte outside its mask is refused at the input (`kit_presence_check`), so
  the count it read (0 over the 1b gate's 18 arms) is a checked fact.
- The run walk is asked twice for a FUNC part's run (once declaring its
  helpers, once rendering), so `runcmp` counts are per walk, not per
  compare.

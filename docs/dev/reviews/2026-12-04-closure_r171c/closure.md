# closure (opus) — r171c u2e2b2d

## Closure

### Q1 SOUNDNESS of `dfa_seeded_entry_can_be_dead`: CLOSED (no witness; pool exhaustive to length 7)

- Method (`closure/bin/hunt.py`): per host and route, compile BASE (machine-only test) and SUBJECT; every line only
  BASE has is exactly SUBJECT's dropped RECOVER entry test (`other_diff=0` on every gated host: the ONLY difference);
  in a copy of BASE's artifact that line exits 77; every subject over the row's alphabet, `_search`+`_match` from every
  start + find-all. A hit = SUBJECT would step from the dead sentinel. Control (`x*(?=ab)` pe, test kept, marked):
  132/364 subjects hit, so the marker is reachable/visible.
- Pool: 336 host-routes (`closure/h1.tsv` 140 rows MAXL 6, `h2.tsv` 164 rows MAXL 7, `h3.tsv` 32 utf8 rows MAXL 6);
  routes def, pe (`--harness=product --harness=product-emit --engine=dfa`), defu/peu (`-e utf8`). 17 refused by the
  dfa force (multi-char/`$`/`\b` inside a lookahead), 173 NOGATE (BASE = SUBJECT, byte-identical), **146 GATED, 293,432
  subjects, 0 marker hits.** Minimum witness length reached: none (exhaustive 0..7 on h2's 164 rows, 0..6 elsewhere).
- Edges driven (host examples, all gated, 0 hits): plain accept / class-view accept `a*(?!b)`, `[ab]+(?![ab])`,
  `ab?(?!c)`, `a?(?!b)`; EOL/`$`/`\Z`/`\z`/`(?m)$` `a+(?!\n)`, `a*(?!b)$`, `a+(?!b)|$`, `(?m)a+$`, `a+(?!b)\z`/`\Z`
  (rev-end); utf8 non-island `é+(?!a)`, `(?i)é+(?!a)`, `.+(?!a)` over `aé\n`, `\W+(?!a)`, `\b.+(?!a)` (multi-byte
  alphabets); caseless `(?i)a+(?!B)`, `(?i)\w+(?!B)`; bounded `a{2,3}(?!a)`, `x{2,5}(?=y)`, `(?:ab)+(?!a)`; alternation
  `a+(?=b)|a+(?=c)`, `a*(?!b)|b`; stacked `a+(?!b)(?!c)`; lookbehind in front `(?<!x)a+(?!b)`, `(?<=b)a+(?!b)`,
  `\Ba+(?!b)`, `\b\w+(?=-)`; lazy `[ab]*?(?=b)`; atomic/possessive (def) `(?>a+)(?!b)`, `a++(?=b)`; scan-edge hosts
  `[ab]*(?![ab])`, `a*(?=\w)`. Island machines (`a*(?!é)`, `.(?=é)`, `[^a]+(?!é)`, `.*(?!é)`, `a+(?!\x{e9})`, peu) take
  the machine-only arm: BASE = SUBJECT, test kept. Multi-char lookahead hosts under pe (`a(?=bc)b?`, `x*(?=ab)|y`,
  `(?i)x*(?!AB)`, `(?<=a)x*(?=ab)`, `x+(?=ab)|x+(?=b)`, ...) are all NOGATE: the precise fact still says dead-capable
  there (primed rows asked), identical to BASE.
- Code reading of the seed position on the four `unanch_scan` callers (emit_dfa.c 14583 emit_unanchored, 15008
  rev-end-tagged relocate, 15514 rev-end fallback, 15663 landmark fallback): every write of `last_accept_position` in
  the RECOVER forward scan is an accept probe of `fwd->d` (acc_emit_probe / by-class tail / bound accept / stay skip /
  scan edge, 6945-7030, 9915-10000, 13700-13745). The stay skip and scan edge record the UPC_PLAIN bit, but only on
  `!f->views` / class-invariant, view-free members (scanedge.c `member_ok`), where `accw_cell` equals it for every
  class, so the fact's `fcl` covers them. The relocate caller's `fwd->d` is the LOWERED machine whose accept places the
  consumed end the reverse walk starts at (D164 B3). EOL/END views are states of `fd` and so in the loop. No forward
  machine other than `fwd->d` writes the record (no twin; the prefilter/kit FIND moves the scan, never the record).
- rev-end / landmark (NULL, machine-only): the only change at those sites is the added NULL argument, and
  `emit_scan_loop`'s third arm is BASE's expression. 14 rev-end hosts and 6 landmark hosts probed: all byte-identical to
  BASE. I found no host whose rev-end or landmark walk can be entered dead: rev-end's entry is the constant state at n or
  n-1, and the landmark's ML entry is constant 0 (`[ab]*\b@[ab]+`, `\w+@\b\w+`, `x[ab]*@(?=a)[ab]+`, ...). So the
  "test present where the machine can be dead" demonstration was not reachable there. This is not a gap: nothing
  changed there.

### Q2 DEFAULT IDENTITY: CLOSED

- `PAIR_A=pre kit/pair.sh` over r171b's 13 CLOSURE-1 patterns (`(?i)` inline for the two -i rows), plus `[ab]*@(?!a)`,
  `a*(?!b)`, `[ab]+(?![ab])`, `é+(?!a)`, each at `-e byte` and `-e utf8`: **34/34 IDENTICAL** (SUBJECT vs PRE). (Note:
  `[ab]*@(?!a)` DIFFERS SUBJECT vs BASE on default. That is the expected reversal of BASE's move.)
- abi: `#define PCREC_ARTIFACT_ABI 113`, `PCREC_RX_ABI_H 113` + match_api.md:212, codegen `ABI_EXPECT=113`, S693
  `SAB_BEFORE ... 113`: the same at BASE and SUBJECT. The BASE..SUBJECT diff has no line touching 113/114 outside
  K176's own text ("abi unchanged at 113"), and no tests/codegen file changed. Net zero.

### Q3 THE ROWS: CLOSED (all three rows real; V4/V5 green, and no host shows their arms reachable)

Command: `(cd $T && PCREC=$T/build/pcrec nice -n 19 scripts/watchdog -s 300 -m 4g -S closure -- bash
tests/lookaround/run_product_emit.sh)`. Logs are `closure/pe_<tree>.log`.
- SUBJECT: GREEN, 9 passed / 0 failed. 80 cases, 9 blocks, 15 `_match` cells, 4 roles, 9 deadstart cells, 4 deadcost rows.
- plant:S4063: RED, 9 failed = all 9 DEADSTART cells. The 6 primed (`x*(?!ab)`, `x*(?!a{3}b)`, `[ab]*(?!ab)`,
  `x+(?!ab)`, `[ax]*(?!ab)`, `x*(?!a|bc)`) fail at UBSan "load of address" art.c:94 or ASan global-buffer-overflow. The
  3 `e == n` cells (`x*(?=ab)`, `[ab]*(?=ab)`, `\w+(?=\d{3})`) fail at art.c:101.
- plant:S4080: RED, 6 failed = exactly the 6 primed-column DEADSTART cells. The 3 `e == n` cells stay green, which is
  right: rows 1.. are never asked there and s0 decides.
- plant:S4081: RED, 4 failed = the 4 DEADCOST rows. Each default artifact carries the unreachable test.
- plant:V3 (fact always false): RED, 9 failed = all DEADSTART cells. This is the same set as S4063.
- plant:V4 (`end && s0 < 0` arm off): GREEN 9/0. plant:V5 (constant arm false): GREEN 9/0.
  - V4 over my whole pool (`closure/bin/v4.py`): 345 host-routes, plus 11 hosts aimed at the arm (`x*(?=ab|a)`,
    `x*(?=a|ab)`, `x*(?=ab?)`, `x*(?=[ab]{1,2})`, `x+(?=ab|a)`, `[ab]*(?=ab|b)`, ...). The V4 artifact is
    BYTE-IDENTICAL to SUBJECT on all 356.
  - So the arm never decides alone on any host I could build. A forward accept at `n` with a dead reverse `s0` occurs
    only on (c)-approximate machines, and their class accepts also reach dead seed cells.
  - V5's arm (constant seed with dead `s0` and a byte-column accept) implies every reverse entry is dead. That is
    `pcrec_dfa_pair_matches_nothing` (dfa.c ~3878), the empty LOCATE row, so no RECOVER is emitted.
  - Both arms are conservative-direction code (they can only ADD a test). Their staying green is not a check gap under
    the brief's rule, because no host shows either arm reachable.
- Headers:
  - S4080 and S4081 describe their plants exactly.
  - S4063's first line ("skips the dead-entry test on the reverse direction") is broader than its plant. The plant
    only touches the seeder arm, which is RECOVER: rev-end and landmark keep the test. Its RE-ANCHORED paragraph says
    so, so this is doc only and not blocking.
  - S4081's and the script's "+1 instruction per reverse byte" contradicts the line's placement. It is a once-per-entry
    statement, outside the loop. It may be a measured codegen effect, but it is unverified here. Doc nit.

### Q4 THE CHANGED C: CLOSED

- There is no goto (emitted or compiler), setjmp/longjmp path or allocation in the hunks. `dfa_seeded_entry_can_be_dead`
  only reads.
  - Its one failing call is `pcrec_dfa_seed_of`'s existing `DFA_INVARIANT`, which longjmps to `ctx.jb` and owns no
    memory.
  - The emitted text adds nothing: it only decides whether BASE's existing line is printed.
- Stack bounds:
  - `fcl[256]` is indexed by `cl < fd->ncls`. `rcl[256]` is indexed by `rd->clsmap[b]` and read for `cl < rd->ncls`.
  - Class ids are `uint8_t clsmap[256]` values (internal.h:3339), so ncls <= 256.
  - Island machines (`ncls + nchr` cells) return before the arrays are touched.
- `DfaForm.seeder`:
  - NULL is MEANINGFUL: it means the machine-only answer, the conservative one. A walk that forgets its seeder
    over-emits the test and never drops it, so a missed setting costs a compare, never memory.
  - It is a USED zero default, though: from `dfa_form_derive`'s memset (emit_dfa.c 13775), not "set by derive from the
    direction" as the neighbouring fields' comments demand.
  - Readers: the four `emit_reverse_block` callers state it (RECOVER `fwd->d`, rev-end NULL, landmark NULL).
    `emit_rev_end_tagged`'s direct `emit_scan_loop(c, rev)` (~14963) gets it silently, as do every forward and anchored
    walk.
  - Maintenance nit (memory `pcrec-no-silent-defaults`), not blocking.

## Findings

- started 2026-12-04: reading diff + fact; hosts under $R/closure/.

- (process note, not a finding) hunt kit = `closure/bin/hunt.py`: compile BASE and SUBJECT on the same route; every line
  only BASE has (the dead-entry test SUBJECT's fact drops) gets an `_exit(77)` marker in a copy of BASE's artifact;
  exhaustive subjects; a marker hit = a dead reverse entry SUBJECT walks untested. Control `x*(?=ab)` pe (test kept by
  both, marked anyway): 132/364 subjects hit it, so the marker detects. One early run used `__builtin_trap` and apport
  wrote `/var/crash/_var_tmp_pcrec-pcrec_scratch_crit-u2e2b2d_closure_h_ctl_c0_fdrv.1001.crash` (outside scratch; left
  untouched for the coordinator; marker switched to `_exit`).

- No blocking finding: no CLOSURE-n. The non-blocking nits are in the Closure section: S4063's header scope, the "+1
  instruction per reverse byte" wording, and `DfaForm.seeder`'s implicit NULL default.

## PROBED-AND-HELD

- Dead-start hunt (Q1): 146 gated host-routes, 293,432 subjects exhaustive (0..7 on 164 rows, 0..6 on the rest), every
  start for `_search` and `_match` plus find-all: 0 dead entries reached where SUBJECT dropped the test. The marker
  control fired on 132/364. 173 NOGATE host-routes are byte-identical to BASE. 17 refused by the force.
- Gated-host shape: every dropped test is on a ONE-CHARACTER class-context lookahead (default and lever routes alike).
  On every multi-char (primed) lever host the precise fact still emits the test (BASE = SUBJECT on the 26 p26 hosts but
  `a*(?!b)`, plus 24 of mine).
- Island utf8 machines keep the machine-only test (10 peu/defu island hosts identical to BASE).
- rev-end (14 hosts) and landmark (6 hosts): artifacts identical to BASE. Their entries are constant, never
  dead-capable.
- Default identity: 34/34 PRE = SUBJECT (17 patterns x byte/utf8). abi 113 at both ends, every reader.
- run_product_emit: SUBJECT 9/0. Red: S4063 9, S4080 6, S4081 4, V3 9. Green: V4 0, V5 0; V4 = SUBJECT byte-identical on
  356 host-routes.
- Budget: about 1,400 compiles, including 7 run_product_emit runs counted at 30 each.

## End

CRITIC COMPLETE

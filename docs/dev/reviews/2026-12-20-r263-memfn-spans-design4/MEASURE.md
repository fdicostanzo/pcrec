# MEASURE findings (r263 memfn-spans-design4)

## Per-id status

Cells table (BASE = `$R/base/build/pcrec`, TP = `$R/tproto/build/pcrec` literal rev 3, OC = `var/ocserves`; `-p rx --features all`; patterns from the spike's cells.tsv (MEASURE-4); diffs are changed-line counts vs BASE; deny = `--memfn=no-fd-scope-vmspan`; files `$R/MEASURE/a/<arm>/<cell>/`). 70 compiles for this table.

| cell (engine) | site the row reaches (TP text) | TP vs BASE | TP deny | OC | OC deny | arm A = BASE? |
|---|---|---|---|---|---|---|
| U3 lar (default) | 1 VM span, `memchr(..,10, subject_length - cursor)` lar.c:674 | 9 | 0 | 9 (= TP) | 0 | literal YES, ocserves YES |
| U3 pwd (default) | 5 VM span memchr(10) loops, pwd.c:325-454 | 30 | 0 | 30 (= TP) | 0 | YES, YES |
| U3 `[^\n]*\n` (vm) | 1 span memchr(10), nln.c:202 | 7 | 0 | 7 (= TP) | 0 | YES, YES |
| U3 `(?m)^.*$` (default) | NONE: engine 1 (DFA), identical bytes on TP, OC, deny | 0 | 0 | 0 | 0 | arm B = arm A: NOT REACHED (MEASURE-1) |
| U3 `(?m)^(.*)$` (default; my substitute) | 2 span memchr(10) loops | 15 | 0 | 15 | 0 | YES, YES |
| U4 qs (vm) blind | start seek walk -> memchr(34) (not U4's site) | 28 | 28 | 0 | 0 | literal NO (S-1/OC-16), ocserves YES (MEASURE-2) |
| U4 qs (vm) `--analysis=onehot-e` | span becomes the two-memchr PAIR-r loop, qs.c:205-225 (+ stamp lines) | u4an vs u4: 55 | `fd-pair-r` deny = u4 blind + stamp (4) | u4_oc deny = BASE compiled with the same `--analysis`: 0 | | arm B reached; arm A = BASE (same flags) only on ocserves |
| U4 slp (vm), at (vm), qs/slp/at/mlpd (default) | NONE: `--analysis` adds the RX_FINDINGS stamp only (4 lines) | | | | | NO CELL REACHED confirmed; hb, qd, js, eq, dw likewise (stamp only; V1-r unbuilt in the variant) |

| id | status | evidence |
|---|---|---|
| F61 F62 F63 F64 F65 F66 F67 F68 F69 F70 F76-F83 | - | not MEASURE's |
| F71 | FIXED | rev 3 :1051-1061, :1233-1236: qs the one U4 cell, slp/at/hb/qd NO CELL REACHED. Reproduced: u4 variant with `--analysis=onehot-e` vs blind: slp, at (vm and default), qs default move only the 4 RX_FINDINGS stamp lines; qs --engine=vm moves the span (PAIR-r, qs.c:205-225). V1-r not built in the variant (hb/qd untested for V1-r; both are counted/edge sites by the text). |
| F72 | PARTLY | the patterns and engines are now named (:981-989). `[^\n]*\n --engine=vm` is reached (7 lines, deny = BASE on TP and OC). `(?m)^.*$` at the DEFAULT engine is NOT reached by TP, OC or the deny arm (identical bytes, DFA engine): MEASURE-1. A reached substitute exists (`(?m)^(.*)$`). |
| F73 | PARTLY | the contract is now one-valued (five runs, two metric rows, `(cell, metric)`, import `cell_outcome`, `__main__` guard, `--answers` read, drills d1-d6) and implementable except d5 (MEASURE-3). The committed reducer still fails every drill (checks scheduled to the first timed lane, as the text says). |
| F74 | FIXED | witness runs: byte mode, `--engine=vm`, no `--analysis`, `"[^"\n]*"` and `[^@ ]+@x`: u4 variant 0 two-memchr PAIR-r loops (`ha_ <= hb_`), `u4_PLANT_REGIME_DROPPED` 2 loops (25 changed lines); `-e utf8` (vm or default) and the default engine: 0 diff plant vs unplanted on both patterns (the withdrawn witness indeed cannot fire). 24 compiles. The text's MF_TRACE count reading is equally available as a text grep of the emitted C (no MF_TRACE build needed). |
| F75 | FIXED | text only: :417-418 "U2 INSERTS S-seed BETWEEN S192 and S-step (S-step the default and stays LAST)", table order :421-423 S192, S-seed, S-step, :933 "INSERTED before S-step"; the two rows' walkers differ (DFA_STAY vs DFA_SEED), so first-match order between S192 and S-seed is immaterial. |

## Findings

### MEASURE-1 (CONFIRMED, answer-of-plan/design) U3's DEFAULT-engine short-regime cell `(?m)^.*$` IS NOT REACHED by the literal tip, nor by `ocserves`
- Text: rev 3 U3 GATE (spans_design.rev3.md:981-989) "`(?m)^.*$` at the DEFAULT engine (REACHED: a default-engine mover ...)", Measurement plan REGIMES (:1234-1235), Q-list cite (:1362); evidence cited: evidence4/u3/short_cells.out.
- Repro (my own dir `$R/MEASURE/c`, `$R/MEASURE/a`): `build/pcrec -p rx --features all -o x.c --pattern '(?m)^.*$'` (also with `--features modifiers,assertions`, `--emit-main`, `-e utf8`, `--engine=auto|dfa`) on BASE, `$R/tproto/build/pcrec` and `var/ocserves/pcrec`: ALL byte-identical (md5 022bb4e5...), engine = 1 (PCREC_ENGINE_DFA), only a DFA memchr prefilter, no VM span. Only `--engine=vm` moves it (diff 15 lines). The u3_default corpus movers carry no default-engine `(?m).*$` either (c-default only `(.*)$`-style capture rows).
- So the one default-engine SHORT cell the text names has arm B == arm A == BASE: G1's "default artifact has a short-regime cell" claim is false on today's code and on the repaired prototype. (evidence4's short_cells.out says MOVES; I cannot reproduce it with any flag set tried (6 variants); coordinator may re-run `emit` with the lane's exact line.)
- Fix shape: name a default-engine cell that moves. `(?m)^(.*)$` (hybrid, engine 2) at default: tp diff 15 lines vs BASE (two memchr 10 span loops), `--memfn=no-fd-scope-vmspan` = BASE (0), ocserves identical to tp, ocserves deny = BASE. Or say the short regime at G1's default has NO U3 cell and keep `[^\n]*\n --engine=vm` only.
- Blocks U3's timing verdict wording (G1 default-artifact claim), not its code.

### MEASURE-2 (CONFIRMED, speed/design) On the literal build U4's one cell `qs --engine=vm` has arm A != BASE, and so does its blind arm; `ocserves`-based builds hold
- Text: U4 GATE (:1062-1063) "without it (must equal BASE: the blind walk)"; G1 (:121-123) "arm A ... OFF arm restores TODAY's bytes"; job table :1225 "arm A IS today's bytes by the per-scope key".
- Repro (all `-p rx --features all --engine=vm --pattern '"[^"\n]*"'`; files `$R/MEASURE/a/<arm>/qs.vm/qs.c`; changed-line counts via diff vs BASE):
  | compiler / flags | vs BASE |
  | tproto (literal U3) | 28 |  tproto `--memfn=no-fd-scope-vmspan` | 28 (deny does NOT restore) |
  | var/u4 blind | 28 (= tproto, 0 vs tproto) | var/u4 + `-I .../adversarial --analysis=onehot-e` + `--memfn=no-fd-pair-r` | 32 vs plain BASE, 4 vs u4 |
  | var/ocserves | 0 | var/u4_oc blind | 0 | var/u4_oc + analysis + `--memfn=no-fd-pair-r` | 0 vs BASE compiled with the same `--analysis` (4 vs plain BASE: the RX_FINDINGS stamp only) |
- Site: the 28 lines are the VM ATTEMPT SEEK (rx_start_set walk -> `memchr(...,34,...)`), not U4's span site; with `--analysis` the U4 span (rx_span_cursor) becomes the two-memchr PAIR-r loop (u4an vs u4_denypr: span lines + 4 stamp lines). So the A/B pair (arm A = fd-pair-r deny, arm B) differs ONLY at U4's span on both builds: the VERDICT is not contaminated; the claim "arm A = BASE / blind = BASE" is (OC-16/S-1). The emit-diff classifier would label this cell `outside` (differing non-unit site) on the literal build.
- Fix shape: tie to the S-1/OC-16 repair (FD_SERVES_COMMON serving the three MF_ANY fields); and the job's A-vs-BASE check must compare arm A against BASE compiled with the SAME `--analysis` (the stamp differs by 4 lines when a bundle is named), stated in the GATE.
- Blocks: U3 (the S-1 repair), U4's gate wording.

### MEASURE-3 (CONFIRMED by construction, design/doc) d5's "a cell the unit names" has no input and no cell -> pattern-id map; all six drills (d1-d6) still FAIL on the committed reducer (as the text schedules)
- Text: reducer contract (:1196-1217), job table row "emit diff" (:1225: `<pattern-id>\t<named|outside>`, lines only for MOVED artifacts), verdict line (:1229-1230: `runs.tsv --emit-diff ... --answers ...`, no names list). I implemented the contract from the text (`$R/MEASURE/red/text_reducer.py`, reusing the committed `cell_outcome` via exec minus `main()`), and ran 12 constructed runs.tsv sets (`$R/MEASURE/red/<name>/`).
- d1 (4 runs) REJECTED, d2 (empty) REJECTED, d3 (round 2 missing B) named error, d4 (RED line) `V3 PASS RED`, d6 round 1 printed: all implementable. d5 is not: the emit diff lists only moved artifacts, runs.tsv keys by CELL, the diff by PATTERN-ID, and the text names no map. U3's `(?m)^(.*)$` / `[^\n]*\n` are timed on TWO subjects each (512-byte chunks, 20-byte lines) = 2 cells, 1 pattern; and U4's slp/at/hb/qd "NO CELL REACHED" are untimed: they appear in neither runs.tsv nor emit_diff.tsv, so a reducer given only the three CLI inputs cannot print their NO CELL REACHED line. I had to assume "cell id == pattern-id and a cell absent from the diff is unreached", which breaks on the two-subject cells.
- Also unspecified: which round's `instructions` rows feed the population MED when round 2 exists; the verdict line when SOME cells are NO CELL REACHED (regime aggregation must skip them; a regime with only unreached cells has no verdict; the unit line must not be V4 STOP).
- Committed reducer on the same sets (python3 -I, unmodified copy): clean/emptydiff/red/r2ok -> `a cycles cell needs 5 runs, got 10` (instructions rows merged by cell; F73 unchanged); 4-run set -> same error with 9; EMPTY runs.tsv -> `VERDICT: V4 STOP` (d2 fails); cycles-only rows with an EMPTY emit diff -> `V3 PASS` (d5 fails); an answers log with a RED line -> `V3 PASS` (`--answers` ignored, d4 fails); `from verdict_reduce import cell_outcome` -> SystemExit rc 1 ("--emit-diff is required"), i.e. main() at import (guard missing). All as the text says it is today; the checks stay owed.
- Fix shape (doc): add a `cells.tsv` (cell, pattern-id, engine, regime, named-by-unit) as the job's fourth input, or a `pattern` column in runs.tsv, and state: NO CELL REACHED = a listed cell whose pattern-id has no emit_diff line; such cells are excluded from regime aggregation; the unit verdict says "n of m cells reached".
- Blocks U3/U4 timed verdicts (not code).

### MEASURE-4 (CONFIRMED, doc) The text names cells by spike short names but never their PATTERNS or the file that holds them; pcrec-bench is not readable on this box
- Text: U3 GATE (:981-989) and REGIMES (:1233-1240) name lar, pwd, qs, slp, at, hb, qd, js by id only; the job table (:1217-1219) says the job compiles "each cell's PATTERN" and rev 2/3 drop cells.tsv from the list of job inputs. The patterns live only in the SPIKE's `docs/dev/lanes/spanspike_evidence/linux/cells.tsv` (found at BASE; bench names `logparse-atomic-removed`, `pwd-strength-chain`, `quoted-delim-match`, ...; subjects t-hyb-logline-16k, t-evil-match-60k). `/Users/claude/pcrec-bench` does not exist on this Mac, so the bench `subbench.toml` entries could not be read; the spike's cells.tsv header says it was compiled at lane/spanspike's tip. The two NEW short cells (`(?m)^.*$`, `[^\n]*\n`) are named in the text with their generators "committed with U3's job".
- Fix (doc): name `cells.tsv` (cell, pattern, engine, subjects, regime) as a committed input of each job and the pattern-id the emit diff and the reducer both key on (ties to MEASURE-3).
- Blocks U3/U4 jobs (not the design).

## PROBED-AND-HELD
- U3 arm A (`--memfn=no-fd-scope-vmspan`) = BASE: lar, pwd, `[^\n]*\n --engine=vm`, `(?m)^(.*)$` default: 0 changed lines on TP and OC (4 cells x 2 compilers; the gate's "arm A restores today" holds for every REACHED U3 cell).
- U3 TP == OC byte-identical on every U3 cell (lar, pwd, nln, `(?m)^(.*)$`): S-1 does not move the U3 span cells, only the one-byte attempt seeks of cells like qs.
- U4 blind == U3 tip: u4 (no analysis) vs TP on qs.vm 0 lines; vs BASE equal only on the OC build (MEASURE-2).
- Reducer rule on constructed rows (text_reducer.py, 12 sets): clean RECOVERED; one outlier run (100,100,100,100,300) leaves MED/IQR unchanged; a same-shape bimodal A/A/B (A=A2=[100,100,100,140,140], B=135 x5) is NEUTRAL, V4 STOP (a 35 % median slowdown hidden inside the reference IQR: the flipcand rule's design, not a text defect; noted because bimodal cells are exactly what a cache-state-dependent span loop produces); a bimodal A/A mismatch gives RERUN (aa=1.400); round-2 present prints round 1 first (d6); a 30 % instructions regression with cycles recovered stays V3 PASS (instructions is "reported", per text).
- Compiles: 70 (cells table) + 12 (F72 flag probes) + 24 (F74) + 8 (hb/qd/js/eq/dw) + 9 (misc) ~= 125 of 600. Probe matrix: 10 cells x 7 compilers/arms; MINIMUM WITNESS LENGTH: none (no answer pools; emitted-text comparisons only).
- Not done: no timing, no answer pools, no `emit_sweep`; the lane's p3 prototype is not available, so evidence4's short_cells.out MOVES for `(?m)^.*$` default is unreproduced rather than refuted.

## End
CRITIC COMPLETE MEASURE 2026-12-20

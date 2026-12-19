# Card C6-N `span_vector_neon`: THE RULE (NEON V unit N2; docs/design/memfn/neon_v.md §6.1, §6.3, §6.5, §9)

Written 2026-12-11 (lane neonn2, unit N2) BEFORE ANY C6-N TIMING; no box has run this card. Revised 2026-12-12 (lane
neonn4, unit N4, still before any timing): cards.py now has the Darwin timing path (`time` on a C6-N card, `c6ndecide`),
and the rule gained MEASURE-1 (the BUSY flag's reader clause, NIVCSW_MAX calibrated), MEASURE-2 (`c6selftest` compares
this block's constants to `docs/design/memfn/neon_v/c6n_drill.py`'s literals and neon_v.md §9's register) and MEASURE-3 (the
three real patterns stated by text, compared to cards.py's C6_REAL), the warm-up spin's definition and the P-core
reference's placeholder (r224). The rule is the fenced block below; its sha is the first 16 hex of sha-256 over the block's
lines (each followed by a newline, the fence lines excluded), computed exactly as `c6_rule.md`'s (cards.py `rule_sha`),
never typed. It adapts C6's rule (`c6_rule.md`, sha `9a2875a6bf089837`) clause by clause BY NAME. **The block carries ONE
placeholder value, the `P-CORE SPIN REFERENCE` line, labelled `UNMEASURED DEFAULT:` (D149):** N4 is a no-timing unit, so
the reference is not measured here. The TIMING RUN's first stage measures it once per box with cards.py's own warm-up spin
function (5 launches on a quiet box, median, its command and output quoted; neon_v.md §6.5, §9, r214 N4-10) and writes it
into this block BEFORE any timing. That moves the sha, which is why it happens before any timing and never after; a
results file recorded under an earlier sha is refused (RECORD). While the line still reads `UNMEASURED DEFAULT:` the rule
REFUSES every run (DARWIN clause). Design of record: neon_v.md §6.


K187 (2026-12-15): in this card family "pcrec refused" means pcrec's OWN diagnostic (exit 1 with a `pcrec: ` line,
docs/spec/cli.md section 3.1). A compile killed by a signal, timed out or crashed is a FAILURE that reds the card
(`cards.py` `artifact` raises, never drops the cell from the measured population); this paragraph is outside the
fenced rule block, so the rule sha is unmoved. The sweep tooling's one classifier is `scripts/emit_sweep.py`
`compile_verdict`.

```
THE RULE (card C6-N `span_vector_neon`, NEON V; written 2026-12-11 (unit N2) before any timing; it adapts card C6's
rule, c6_rule.md, sha 9a2875a6bf089837, clause by clause as named at the end; every constant is labelled):
CLAIM: C6-N (layer `on-a64`: -fmemfn-simd=armv8-a, gcc-16 -O2, Apple M1 Max): V-N, the shipped default compile, has NO
  STANDING LOSS against H64 (the same binary with --memfn=no-span-vector, inline H64) in any readable cell AND passes
  ACCEPTANCE below, on the box the run is on.  NEON V stays a CANDIDATE behind the OFF switch until the pcrec-bench
  verdict on the Mac meets ACCEPTANCE (Mac readings are verdict-grade for NEON V's own cells only, with the core-class
  record, E-core runs refused: D147 add. 8.1).  The compiler axis (`off-a64`: -fno-memfn-simd; `on-a64-clang`: Apple
  clang -O2) is REPORTED, never gated (C6c's precedent).  Not covered (named gaps): clang -O3, a -fPIC shared-object
  build (the bench builds `-O2 -fPIC -shared`; every cell here is a non-PIC executable), and every box the run is not on
  (no Graviton-class box exists: U-13).
ARMS (neon_v.md §6.2): V-N (build/pcrec -fmemfn-simd=armv8-a, no deny: the subject); H64 (--memfn=no-span-vector: THE
  reference arm; the VERDICT's comparison is V-N vs H64 always); H64.b (H64's text timed as a further arm on its OWN
  salted layout pool: H64's A/A); V-body (--memfn=no-span-vector-q16: the wrapper + `__body`, today's arm64 SIMD-on
  artifact; a CHECKED A/A of H64, and the second operand of TRIGGER's maximum; it enters no verdict).  IDENTITY CHECKS,
  reported not gated: V-off (-fno-memfn-simd, default) and H64-off (-fno-memfn-simd, --memfn=no-span-vector) time the same
  two texts as V-body and H64 at armv8-a.  REPORTED not gated: V-N-clang and H64-clang (Apple clang -O2; V-N-clang's
  reference is H64-clang).  One frozen binary; the window width and k per pattern as cards.py's width/site tables state
  them.  POPULATION (neon_v.md §6.1, C6's own, block_span.md §8): the 3 real sites ([0-9a-f]{32}, \b[0-9a-f]{32}\b with
  --features all, \d{32}), width 32; window k 16 and 31 at width 32, k 32 and 1000 at width 4095; scan k 24 at width 32,
  k 64 at width 4095; k 17 at width 32; every F2-N DIFFERS pattern (neon_v.md §6.4) at width 4095.  A cell's role
  (window | scan) and its class are the population table's, fixed here.  The REAL sites are exactly three patterns, each at
  k 31 and width 32: `[0-9a-f]{32}` (window), `\b[0-9a-f]{32}\b` with --features all (window) and `\d{32}` (scan); every
  other cell is SYNTHETIC (`c6selftest` compares these three texts to cards.py's C6_REAL).
CELL = (card, pattern, regime, layer).  Every arm of a cell is timed in LAUNCHES rounds of one launch per arm
  (interleaved); each launch runs a layout variant drawn from its arm's pool of 4 (an in-TU prelude and the layer
  compiler's alignment variant), the draw recorded per launch.  V-body draws its own pool; V-body joins C6_DISJOINT's pool
  pairs.
UNIT (fixed now; not a later reader's choice): an arm's reading is the MEDIAN of its LAUNCHES launches' ns/B, and its
  SPREAD is (x[n-1] - x[2]) / median over the launches sorted x[1] <= .. <= x[n] (n = 5: the middle three: one outlier
  launch at either end cannot widen the floor).  LAUNCHES 5 (the median of 5).
FLOOR = max(FLOOR_MIN, spread(A), spread(B)).  WIN if A < B / (1 + FLOOR); LOSS if A > B * (1 + FLOOR); else TIE.
  A comparison whose FLOOR exceeds SPREAD_MAX is INCONCLUSIVE-NOISE.
POWER (stated, not gated): FLOOR_MIN is C6's 0.15, so the VERDICT CANNOT SEE A PER-CELL REGRESSION UNDER 15 %: it reads
  the scan site's measured +13 % (neon_v.md §6.3) as a TIE, and "NO LOSS" alone does not mean "no site is slower".
  Therefore the RECORD prints every cell's ratios (below), always, and TRIGGER reads the real-site cells at 1.05.
COMPARISONS per cell: the READING V-N vs H64 (A = V-N, B = H64); the A/A H64.b vs H64 (A = H64.b, B = H64); and, for
  the TRIGGER only, V-N vs V-body (A = V-N, B = V-body) and V-body vs H64 (V-body's checked A/A: a non-TIE is REPORTED
  and re-timed, never a verdict input).
RE-TIME, extended (c6_rule.md RE-TIME PLUS): every LOSS and every WIN of the reading, every non-TIE of an A/A, AND every
  READABLE real-site cell whose first-pass trigger ratio exceeds TRIGGER, is re-timed in the same run: ALL FOUR arms of the
  cell (V-N, H64, H64.b, V-body), on a FRESH POOL (four new layouts per text, never the first pass's), fresh launch draws,
  the same unit and floor.  A reading WIN or LOSS STANDS only if the re-time gives the same verdict, else "not repeated"
  and a TIE (both readings listed).  A re-time INCONCLUSIVE-NOISE or NOT-RUN: a reading LOSS stands (listed so); a reading
  WIN does not count (a TIE); an A/A non-TIE stands.  (Without the extension C6's rule schedules no re-time for a cell
  whose ratio is in (1.05, 1.15]: it reads TIE.)
N/A: a cell whose span is never called is N/A: listed with its count, excluded from every count, the LOSS check and the A/A
  rate.  The count is the span calls of ONE UNTIMED pass over the cell's subject by an INSTRUMENTED build of V-N's text
  (a counter in the site's selector), never a timed arm.  C6's named cuts apply by name: near-miss at the window sites
  with k <= 32 calls the span 0 times (N/A by construction); near-miss-in is not built at k + 1 > 255; not-warm and
  short-subject are VOID BY METHOD (never timed); `\b..\b`'s miss byte is a space.  Window k 15 and 1001 and scan k 23 and
  65 are cut (both arms render today's bytes).
CPU-QUIET CONTROL (the DARWIN form of 710's, below): a launch outside it is a VOID launch, re-timed up to 2 more times;
  an arm still short of LAUNCHES valid launches makes every comparison it enters INCONCLUSIVE-NOISE (for the TRIGGER
  ratio: V-body short makes the real-site cell UNREAD, see READ).
A/A: at a cell whose A/A (H64.b vs H64) has a STANDING (repeated) non-TIE, that cell's reading is INCONCLUSIVE-HARNESS
  (listed, excluded).  THE A/A RATE of the (card, layer) = standing A/A non-TIE cells / A/A-readable cells (non-N/A, run,
  not INCONCLUSIVE-NOISE); printed with its single-pass rate beside the verdict.  A rate above AA_VOID_MAX (0.05), or no
  A/A-readable cell, makes the verdict VOID: the harness failed its own control.  V-body vs H64 is H64's checked A/A: a
  non-TIE is reported and re-timed.
WINDOW: no cell starts at or after the job's deadline (710's: min(STOP_AT, the job's start + its cap - 600 s)); a cell not
  started is NOT-RUN, listed; the verdict is prefixed "TRUNCATED: " and NOT-RUN cells count as unreadable below.
READABLE: a cell of the verdict population whose reading is not N/A, not NOT-RUN, not INCONCLUSIVE-NOISE and not
  INCONCLUSIVE-HARNESS.  VERDICT POPULATION: the non-N/A cells in the timed regimes, not-run included.
READ (the real-site trigger's own readability): a REAL-SITE cell whose V-body arm is short of LAUNCHES valid launches is
  UNREAD (fail closed, never "readable with no trigger ratio"); an UNREAD real-site cell is not READABLE and is handled by
  POPULATION.
DARWIN (neon_v.md §6.5; macOS has no `taskset`, and cards.py's quiet sample reads /proc/stat, so this clause REPLACES
  710's quiet sample and pin):
  - NO PIN.  A WARM-UP SPIN of at least 300 ms (WARMUP_MS 300, CHOSEN: pcrec-bench O-69's frequency-ramp finding)
    precedes every timed launch ATTEMPT.  The spin is ONE function, cards.py's `c6n_spin` (a C program, its text's sha-256
    in the record header as spin=): a dependent chain of 64-bit multiply-adds, 1024 iterations a trip, trips until
    WARMUP_MS of CLOCK_MONOTONIC have passed, reporting iterations per ms; the loop's shape moves the rate 2x (r212/r214 n34
    lens), so the P-core reference below is measured with THIS function and no other.
  - LAUNCHES 5, the median.  One E-core launch in an arm is absorbed (the median of 5 and the middle-three spread ignore
    it); two or three read INCONCLUSIVE-NOISE (not re-timed: NOISE owes no re-time); only an arm whose every launch drew
    E-cores reads as an A/A non-TIE.  The A/A arm is NOT the E-core control: the run-level control is the spin rate.
  - QUIET SAMPLE: `sysctl -n vm.loadavg` (the 1-minute value) at the run's start and at each cell's start.  A value above
    LOADAVG_MAX 2.0 (UNMEASURED DEFAULT: chosen, the box has 10 cores; the timing run measures the idle box's value) flags
    that sample BUSY in the record (`load` lines) and the cell's launches proceed.  THE BUSY FLAG'S READER (MEASURE-1): the
    verdict is PREFIXED "BUSY: " naming the busy cells (a prefix, as TRUNCATED is: it never changes the verdict word), and
    ACCEPTANCE refuses a BUSY record (NOT ACCEPTED: BUSY, re-run on a quiet box; C6-N is never the loaded Mac, D144 add. 1).
    A BUSY sample at the RUN's start refuses the run (REFUSED: busy at start), so a loaded box never starts a timing.
    Per timed launch attempt, the getrusage involuntary-context-switch count (ru_nivcsw) above NIVCSW_MAX makes that
    attempt VOID.  NIVCSW_MAX is CALIBRATED at the run's quiet sample like 710's analogue (rule_710.md): QC_CAL_REPS 10
    launches of one calibration exe, NIVCSW_MAX = min(NIVCSW_CAP 20, max(2, 2 x the calibration's maximum ru_nivcsw)),
    scaled by max(1, the launch's seconds / the calibration's mean seconds); NIVCSW_CAP 20 (UNMEASURED DEFAULT: a ceiling
    only, never a threshold) is the one fixed number, the calibrated value is printed in the RECORD.
  - SPIN RATE: every timed launch attempt records its warm-up spin rate (iterations per ms) and its core class (P or E,
    from the spin rate against the reference).
    P-CORE SPIN REFERENCE (it/ms): 1000000 UNMEASURED DEFAULT: the order of r212's 1.02-1.07 M it/ms P-core reading with a
    DIFFERENT loop; NOT a measurement of `c6n_spin`.  The timing run replaces this value with the median of 5 launches of
    `c6n_spin` on a quiet box (command and output quoted in that commit) BEFORE any timing [r214 N4-10].  While the line
    reads UNMEASURED DEFAULT: every run is REFUSED.
  - VOID ATTEMPT: an attempt whose spin rate is below SPIN_FLOOR 0.7x the P-core reference (CHOSEN before data: P-core
    1.02-1.07 M it/ms against background 0.33-0.37 M, a more than 2x margin) is a VOID ATTEMPT (like a CPU-QUIET void
    launch), re-launched up to 2 more times; an arm left short of LAUNCHES reads NOISE as above.
  - REFUSED (an outcome AHEAD of the first-match VERDICT; C6's list has none): the RUN is REFUSED when more than
    SPIN_VOID_MAX 0.05 (CHOSEN before data; the RECORD prints the fraction, so the first run measures it) of its
    attempts are VOID on spin, or when every attempt is, or when the P-core reference still reads UNMEASURED DEFAULT:,
    or when the run's start sample is BUSY.  One E-core draw is re-launched, never a refusal; a run half on
    E-cores is refused, never read.  A REFUSED run states the void fraction and reads no cell.
  - The QoS class (pthread_get_qos_class_np) is recorded but INFORMATIONAL (under `taskpolicy -b` it reads unchanged
    while the spin rate drops to 0.33x).  Not seen: a migration during the timed launch after the spin (getrusage
    covers it partly; SUSPECTED minor).
TRIGGER (real-site cells only; TRIGGER 1.05, CHOSEN, neon_v.md §9): a cell's TRIGGER RATIO is max(V-N / H64, V-N / V-body)
  (medians of the UNIT), a maximum declared before data: V-body is today's arm64 SIMD-on artifact, so a V-N slower than
  it fires even when V-body is faster than H64 by less than FLOOR_MIN.  Strictly above: 1.050 reproduced does not fire,
  1.051 does.  A synthetic cell never fires (and is never re-timed for it).
FIRES: a real-site cell FIRES when its first-pass AND its re-time trigger ratios both exceed TRIGGER.  A trigger re-time
  NOT-RUN or NOISE, or with V-body short, FIRES (fail closed, as C6's standing LOSS).
POPULATION (the one re-read): the trigger reads READABLE cells only.  A real-site cell reading INCONCLUSIVE-NOISE,
  INCONCLUSIVE-HARNESS or NOT-RUN, or UNREAD by READ, never fires on its first pass; it is RE-READ ONCE in the same run on
  a fresh pool (RE-TIME's terms, all four arms); the re-read's reading stands under c6_rule.md's standing rule with no
  second pass (a single-pass WIN reads TIE; a LOSS stands and joins NARROW-OR-BLOCK); a re-read whose trigger ratio
  exceeds TRIGGER FIRES (one pass, fail closed); a cell still unread after its re-read makes the run NOT ACCEPTED (never
  BLOCK).
VERDICT, per (card, layer, box), FIRST MATCH (c6_rule.md's list, with REFUSED ahead of it):
  REFUSED               the DARWIN clause's spin-void fraction, an UNMEASURED DEFAULT: P-core reference, or a BUSY start
  INCONCLUSIVE-N/A      the verdict population is empty
  VOID                  the A/A rate exceeds AA_VOID_MAX, or no cell's A/A is readable ("A/A FAILED" / "A/A UNREAD")
  LOSS                  a standing LOSS of the reading in any readable cell (listed)
  INCONCLUSIVE-<cause>  fewer than READABLE_MIN of the verdict population is readable; the cause is the most numerous of
                        HARNESS, NOISE, NOT-RUN (a tie in that order)
  NO LOSS               otherwise
  Any NOT-RUN cell prefixes the verdict "TRUNCATED: ", any BUSY sample "BUSY: " (DARWIN, QUIET SAMPLE).  VOID comes before LOSS.
NARROW-OR-BLOCK, first match on a standing LOSS (the verdict read WITHOUT its TRUNCATED prefix: a `TRUNCATED: LOSS` is a
  standing LOSS): the narrowing is the NARROWEST that covers every standing LOSS cell AND still serves at least one real
  site, tried in this order: (a) a k RANGE, the widest range around a real site's k that holds no LOSS cell's k (the V
  level table row's k-range column, neon_v.md §4.4; every real site is at k 31); (b) one ROLE (scan or window); neither:
  BLOCK (D155 item 2).  NARROW the NEON row there and RE-MEASURE; NARROWED if the re-measure reads no LOSS and no fire
  where it was narrowed, else BLOCK; the re-measure is the FINAL record (ONE narrowing per run).  A LOSS confined to
  synthetic k never narrows away a role and its real-site WINs.
ARM ADOPTION, on a fire with NO standing LOSS, BEFORE the bench request: arm 1 (the scan-role narrowing: the NEON row
  serves window-role stretches only; a scan-role stretch's selector calls `__body`) is ADOPTED under NARROW-OR-BLOCK's
  terms: admissible iff every fired cell is a scan-role cell and the narrowed row still serves a real site; RE-MEASURED;
  its re-measure is the FINAL record (NARROWED iff it fires nowhere and reads no LOSS where narrowed).  Arm 1
  inadmissible: NOT ACCEPTED (the level waits behind OFF); arm 2 (the scalar first-byte pre-test) is then a BUILD lane
  (a new form, D77), never "measured" before it is built.
ACCEPTANCE (G-3; the post-arms criterion, written before data): per (card, layer) on the Mac, on the FINAL record (after
  any adopted arm or narrowing): the verdict reads an UNTRUNCATED, un-BUSY NO LOSS; no real-site cell is UNREAD; the trigger FIRES
  at no real-site cell (no real site reads a LOSS, or a TIE above TRIGGER); AND at least one real-site cell reads a
  standing WIN.  WINs ON SYNTHETIC CELLS ALONE NEVER ACCEPT (the SIMD layer must beat the CURRENT scalar layer where code
  actually runs, D147).  Otherwise NOT ACCEPTED: the level waits behind OFF.
RECORD: the result writer writes, as the FIRST line of every C6-N results file, `#c6n` and tab-separated key=value
  fields: rule=<this block's sha> rule710=<rule_710.md's block sha> form=<mf_form_hash("span-vector-q16")> binary=<sha-256
  of the frozen build/pcrec, 16 hex> cc.<layer>=<sha-256 of cards.py's cc_ident for the layer's compiler, 16 hex> for
  every layer of the file, widths=<pattern:width:site:k,...> and run=<run id>; the decider refuses a file whose rule or
  rule710 sha differs from the live files', or whose header is missing.  The RECORD ADDS, always: per cell the medians of
  V-N / H64, V-N / V-body, H64.b / H64 (the last measures the cross-pool spread TRIGGER's ground leaves unmeasured); per
  cell the FAILING-DEPTH HISTOGRAM (the span call's failing byte offset, from a NEW instrumented build, so "near-miss" is
  read by depth, not by name); per timed launch attempt the spin rate, the QoS class and the core class (P or E), the
  void-on-spin fraction, LOADAVG and ru_nivcsw, and the layer-table row it ran under.  The writer's lines: `attempt` (one per
  timed launch attempt: pass, cell, arm, attempt number, spin rate, QoS class, core class, ru_nivcsw, void reason), `load`
  (the run's and every cell's loadavg, with its BUSY flag), `ratio` (per cell, from the first pass's medians), `depth` (per
  cell, the histogram) and the header's spin=<sha-256 of c6n_spin's text, 16 hex>; the reader recomputes every `ratio` from the rows
  and refuses a record whose lines disagree.
REPORTED beside the verdict: W/T/L of the reading per (card, layer), per pattern and per regime; the A/A line (single-pass
  and standing non-TIE counts, the rate, AA_VOID_MAX); the N/A list with counts; the INCONCLUSIVE-NOISE,
  INCONCLUSIVE-HARNESS, NOT-RUN and UNREAD lists; the not-repeated list; the fired cells; the standing WINs; the identity
  checks (V-off vs V-body, H64-off vs H64) and the clang arms.
CONSTANTS: FLOOR_MIN 0.15 (C6's); SPREAD_MAX 0.30 (UNMEASURED DEFAULT, twice the floor); AA_VOID_MAX 0.05 (UNMEASURED
  DEFAULT, C6's); READABLE_MIN 0.5 (710's half); TRIGGER 1.05 (CHOSEN, r209 MEAS-1's example; its ground "above the A/A
  spread" is an in-process one-layout figure, the cross-pool spread is unmeasured: the first run measures it); WARMUP_MS 300
  (CHOSEN); SPIN_FLOOR 0.7 (CHOSEN before data); SPIN_VOID_MAX 0.05 (CHOSEN before data); LOADAVG_MAX 2.0 (UNMEASURED
  DEFAULT: chosen, the timing run measures the idle box); NIVCSW_CAP 20 (UNMEASURED DEFAULT: a ceiling on the CALIBRATED
  NIVCSW_MAX, never a threshold); LAUNCHES 5.
C6's CLAUSES BY NAME: CLAIM replaced (above); ARMS replaced (V-N, H64, H64.b, V-body, the identity and clang arms); CELL
  applies (V-body joins C6_DISJOINT); UNIT applies; FLOOR applies; POWER applies (restated, with the per-cell ratios);
  COMPARISONS extended (the trigger's two); RE-TIME extended (above); N/A applies (C6's cuts by name); CPU-QUIET CONTROL
  replaced by DARWIN (no /proc/stat, no pin); A/A applies (H64.b, 0.05; V-body H64's checked A/A); WINDOW applies;
  READABLE applies; VERDICT applies with REFUSED ahead; RECORD applies (extended); REPORTED extended; ADDED: READ,
  DARWIN (with its BUSY reader and calibrated NIVCSW_MAX), TRIGGER, FIRES, POPULATION, NARROW-OR-BLOCK, ARM ADOPTION,
  ACCEPTANCE.
```

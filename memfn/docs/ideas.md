# memfn ideas log — raw observations of possible optimizations

Append-only, newest at the bottom. Entries are UNEDITED observations as they
were noticed: a pattern, what the kit emitted, and what might be better. None
is a request, a plan row or a decision. Each waits to be evaluated later
against a measured trigger (D77). When one is evaluated, add a dated
`-> evaluated:` line under it (filed as R-n / plan row X, or dropped and why).
Never rewrite the original text.

Format: `## YYYY-MM-DD — short title`, then the observation, the evidence
(pattern, build, emitted text), and a first guess at impact.

## 2026-10-10 — vrun end bound uses the run's length, not the pattern's minimum remaining length

Seen while answering Frank's questions about vrun-w32 (lane/memfn-r13 build,
`build/pcrec -p rx -fmemfn-simd`). `(?i)cat\d{20}` emits the same end guard as
`(?i)cat`: `if (i + 2 >= n) return n;` (scalar body `cand + 2 >= n`), even
though no match can start in the last 22 bytes. The scan stops at the RUN's
span, not at the pattern's minimum length from the run's start to the
pattern's end. Using that minimum would stop the search earlier and skip
candidates the matcher rejects anyway.
- Answers: unchanged (pure early-out).
- Saving: at most ~min-length bytes of tail per search call. It matters for
  many short subjects with a long fixed tail; it is negligible on long
  subjects.
- It is a general fact, not a vrun one: every search form (scalar and SIMD)
  could use it. Under D157 pcrec would supply it to the kit as a FACT, e.g.
  "min bytes from run start to pattern end", so it starts as a request from
  main.
- First guess: low impact; a BOONIES-class row unless a short-subject
  workload shows it.

## 2026-10-10 — vrun with a repeated byte emits duplicate constants in the C text

`(?i)azzb`: the kit picks KA = `z`@2 and KB = `z`@1 and declares
`ma/va/mb/vb` with the second pair identical to the first. gcc -O2 -mavx2
merges them (one mask register ymm3, one compare register ymm2 for both
loads), so there is no machine-code cost. The cost is text only (artifact
bytes, readability). It could be cleaned up in the kit's renderer if a text
size budget ever needs the bytes.
- Related: when the two picks are the same byte at adjacent offsets
  (`zz`), the second filter still pays for itself (it needs `zz`, not
  just `z`). Worth checking whether the ranking ever picks the same byte
  at a far offset, and whether a different second byte would filter better.

## 2026-10-10 — plain-case literals take no vrun form

`qeeeez`, `azzb` (no `(?i)`): `MEMFN_FORMS "none"`; they stay on the existing
scalar/libc path (memchr on one byte). vrun's two-position vector filter
might beat memchr when the first-picked byte is common in the subject. Open:
was plain-case excluded from batch 1 deliberately (memchr/memmem already
strong), or is it simply not reached yet? Check integration.md §R4.9 before
evaluating.
-> evaluated 2026-10-10: answered, deliberate. integration.md §R4.9.7.1
   ("the glibc-inside trap") excludes `fn-memchr` bodies from batch 1. A
   case-sensitive run scans ONE byte (pcrec's rarest pick: `z` at offset 5 in
   `qeeeez`) with glibc `memchr`, which is already SIMD inside, picked by
   CPU at load time. There is no measured cell showing a w16/w32 row beating
   it. The form is FILED as the `vrun` over `fn-memchr` row, with three
   trigger cells: exact window with a rare pick, exact window with a dense
   pick, and OFS run-pinned (`/user|/users`). This entry adds nothing new
   beyond that row.

## 2026-10-10 — a vector filter over a byte plus a class at another offset (ipv4 shape)

Frank's question: what if the picks differ, e.g. `.` plus a digit (an ipv4
regex)? Can the class be checked in SIMD?
- What pcrec emits today (lane/memfn-r13 build, `-fmemfn-simd`):
  - `[0-9]\.[0-9]`: OFS `offset-set`. A scalar `memchr('.')` runs, then a
    256-entry table checks the byte before it for a digit (`rx_ofs_k0`), and
    each failure restarts `memchr`. `MEMFN_FORMS "none"`: offset-set is
    out of batch 1 ("set terms only, no run", integration.md §R4.9
    site table).
  - `\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}` and `\b\d+\.\d+\.\d+\.\d+\b`: only an
    entry check that some `.` exists (`!memchr(..., 46, ...)`), then the DFA
    with `byte-class` prefilter and inline digit-run loops
    (`(unsigned)(c - 48) <= 9u`). There is no candidate filter that combines
    `.` with digits at all.
- The vector form is cheap:
  - A range class is 3 ops per block in SSE2:
    `t = sub_epi8(x, '0'); cmpeq(min_epu8(t, 9), t)`.
  - A small union of ranges is a few more.
  - An arbitrary class is a nibble-table shuffle (pshufb lo/hi lookup, AND):
    SSSE3+, so a w16-level question.
  - Combined per block: `cmpeq(load(i+k), '.') & digit(load(i+k-1)) &
    digit(load(i+k+1))`, then movemask, then verify. This is the vrun shape
    with cubes generalised to classes.
- Why this may beat the scalar twin even though `.` alone is the glibc trap:
  `.` is DENSE in text, so scalar `memchr('.')` restarts on every dot that is
  not between digits. The vector filter rejects those in-register. That is
  the same restart-churn argument that made `fn-pair` batch 1's site.
- Two layers:
  - Kit: a set-capable vrun (class predicate per position) over OFS
    offset-set FUNCs, which already exist.
  - pcrec: for the ipv4-style patterns there is no such site today, only
    "a `.` exists". pcrec would have to state a multi-position
    candidate fact (D157) for the DFA prefilter.
- First guess: medium for log/text scanning workloads (ipv4, dates
  `\d+-\d+`, versions `\d+\.\d+`). Needs a dense-dot cell to judge against
  memchr + table.

## 2026-10-10 — hold the candidate mask across calls (dense subjects, wide registers)

Frank: in a dense subject one w32 block can yield several candidate bits.
Keep the mask after returning a candidate. The next search then pops the
next bit instead of reloading, and once the mask is empty it resumes after
the BLOCK, not after the candidate.
- What already happens WITHIN one call: candidates that fail the run verify
  are rolled off the mask (`while (m) { ...; m &= m - 1; }`), and an empty
  mask advances `i += 32` to the next block. The idea is only about what
  is lost when a candidate VERIFIES and the FUNC returns it: the rest of
  the mask is discarded, and the next call from `cand + 1` reloads and
  recompares the same block.
- Where that loss happens today (lane/memfn-r13 build): nowhere inside a
  search. Every batch-1 vrun site is called ONCE per `rx_search`. On the
  DFA route it is a skip to the first candidate, after which the DFA scans
  itself (`(?i)cat`: `handoff_position = rx_reqrun(...)`). On the VM routes
  it is an entry existence check (`(?i)\d+cat --engine=vm`:
  `if (rx_reqrun(...) >= subject_length) return 0;`). integration.md's
  site table marks these INFREQUENT.
- Where it would matter:
  - FREQUENT sites, where a FUNC is re-called inside one search loop.
    Example: OFS `<p>_ofsskip` on every DFA re-seed (`/user|/users`),
    which is the filed vrun-over-fn-memchr / offset-set territory (entry 4).
    Without a held mask a dense subject redoes up to 32 bytes of compare
    per candidate, i.e. work O(n * density) instead of O(n).
  - Global iteration ACROSS `rx_search` calls (all matches in a buffer):
    each call starts fresh. Holding the mask there means caller-held state,
    which is a public-API question (a cursor / iterator entry), not a kit
    one.
- Shape: the FUNC gets a small cursor `{ size_t blk; uint32_t m; }`. On
  entry with `pos`: if `pos` is inside the held block, mask off the bits
  below `pos` (`m &= ~0u << (pos - blk)`) and pop. Otherwise reload. The
  stale-state rule is that the subject and `n` are unchanged. The same
  idea applies to the scalar twin: the two-stream body could keep its
  `ha`/`hb` memchr hits across calls the same way.
- It changes the site contract (integration.md §14: FUNCs are pure
  `(subject, n, pos)` today), so it is a pcrec-side change and an abi event
  when a FREQUENT site first adopts it.
- First guess: no value for batch 1's INFREQUENT sites. Real value at the
  first FREQUENT vector site on dense subjects, so evaluate it together
  with entry 4 / the vrun-over-fn-memchr row. The API-level form (cross-call
  iteration) is a separate, bigger question.

## 2026-10-10 — the VM attempt loop's start-set skip: a scalar, re-entered, undelegated prefilter

Follow-up to entry 5 (Frank: "while (notdone) { if s = find_cand then
match(s) }"; the DFA is fine on dense subjects; the VM may still want it).
- The VM's no-DFA search (`(?i)\d+cat --engine=vm`, lane/memfn-r13 build)
  is exactly that loop. After every failed attempt it runs:
  `attempt_position++; while (attempt_position < subject_length &&
  !rx_start_set[subject[attempt_position]]) attempt_position++;`
  This is a byte-at-a-time table walk over the start set (digits here),
  re-entered per attempt. The vrun FUNC (`rx_reqrun`, the `cat` run) runs
  ONCE at entry, as an existence check, and never drives the attempt
  loop.
- This skip is NOT a kit site: it is absent from
  tests/memfn/site_manifest.tsv (PF, PRE, OFS, SETREST, VERIFY, VMRUN, STAY,
  EDGE, VMSPAN, MLINE, VMSTRIDE, N7 delegated; VALID pending). pcrec
  still emits it inline. Delegating it is main's call (DELEG_SITES).
- Candidate forms, in rough order:
  1. a start set of one byte: `memchr` (glibc SIMD);
  2. a small set or range: the vector class test of entry 4 (3 ops for a
     range), with a HELD MASK across attempts (entry 5). This site really
     is re-entered per attempt, so on dense starts (digits in a log line)
     the held mask saves the reload;
  3. use the required run to bound the starts: with `\d+cat`, an attempt
     can only succeed if a `cat` follows. Jumping to the next run hit and
     walking back over the start class is a reverse-anchor idea; pcrec's
     REVEND work may already cover it.
- Frank's "islands" note for the DFA: that is how the DFA prefilter route
  already works. The DFA dies, re-seeds, and the OFS skip FUNC finds the
  next island (the FREQUENT site of entry 5). A held mask helps there only
  when the next island lies in the same block. For one ipv4 per log line
  (~100+ bytes apart) it usually does not, and that is plain memchr /
  vector-scan territory.
- First guess: the VM start-set skip may be the highest-value item in this
  file. It is scalar today, re-entered on every attempt, and
  `--engine=vm` / no-DFA patterns depend on it. Needs a census of how
  often the no-DFA route runs on the bench, and a dense-start cell.

## 2026-10-10 — fixed-length class spans as constructed instruction sequences (Frank, discussion with main)

Pattern shape: a long mixed fixed-length span, e.g. `abc(?i)def\d{3}[a-z]{2}`
(11 bytes, every position a byte set). Today the VM emits one bounds check +
compare + dispatch per byte (the [WORD-FOLD] baseline).

- Per-position form `((x & K) - L) <=u R`: exact byte (FF, c, 0); caseless
  letter (DF, upper, 0); `\d` (FF, '0', 9); `[a-z]` (FF, 'a', 25);
  `[a-zA-Z]` = fold then range (DF, 'A', 25), exact; past the span's end
  (00, 0, 0). One SSE2 block: load, and, sub, min_epu8+cmpeq (or
  subs_epu8 vs R, then zero test), movemask against the span mask, so about
  5 ops for the 11-byte example. SWAR works too, but sub borrows across lanes,
  so it needs the high-bit trick (a few ops more).
- "Single masked interval" is a COMPUTED class property, not a list: for each
  K in 0..255 take the folded image of the class and test whether the
  pre-image of [min, max] is exactly the class (about 64K byte ops per class
  at compile time). `\w` fails (0x7F & 0xDF = '_'); hex fails (two
  intervals). Ladder: one masked interval -> union of k intervals ->
  nibble-table shuffle (shufti, SSSE3, up to 8 distinct classes per span
  with per-position class bits).
- Frank: with mask registers (AVX-512BW k-masks) the explicit mask step goes
  away. vpcmpub has an unsigned-LE predicate (sub + cmp straight to k, no
  min/cmpeq), unions of ranges are kor, and per-position constants ride
  masked ops. VBMI vpermi2b is a 128-entry lookup, which gives an arbitrary
  ASCII class in one op. Some forms that are expensive in SSE2/AVX2 (ORing
  ranges) become cheap.
- Frank's framing: this is not one specific output. It is a SELECTOR that
  CONSTRUCTS the instruction sequence from the span's composition (per-
  position byte sets) plus a COST MODEL per ISA tier (SWAR / SSE2 / SSSE3 /
  AVX2 / AVX-512BW+VBMI). "Needs a spike or something."
- Uses: (1) verifying a candidate after an anchor hit; (2) fusing VM literal
  and class chains (precondition: no live resume target inside the span);
  (3) scan filters through the shift-and-across-blocks shape (ipv4 entry
  above).
- First guess at impact: unknown until a census counts the spans (length,
  per-position rung) over the bench's patterns. Cost-model constants must be
  derived (uops tables per uarch) or measured, never hand-set. AVX-512 is
  not on the bench box (Zen 1), only the dev box (Zen 4).

## 2026-10-10 — rev-end's run loop: a backward vector scan for the first byte OUTSIDE the class

Seen in main's artifacts (abi 74) for `\s+$` / `\w+\z`, answering bench O-96 (b)
(lane o96ans). Once the reverse walk enters its self-loop state, it steps back one
byte at a time over a 256-entry run table:
`while (rewind_position > search_from && rx_reverse_scan2[subject[rewind_position - 1]]) rewind_position--;`.
On a 61,440-byte body that matches from byte 0 this is ~0.354 ns/B
(21.8 us/call on the bench box). It is throughput-bound (no dependent state chain),
inside K87's loop-alignment band.
- A backward vector scan for the first byte NOT in the class (the class test of
  entry 4, complemented, movemask, clz) replaces the loop at 16/32 B per step.
- It is a scan-site shape, so it would be a kit request, not a REVEND edit.
- First guess at impact: only long matching runs to the subject end (trim-like
  `\s+$`, `\w+\z` on long bodies). That is the tail family's whole remaining cost
  (O-96 (b)), but only on one subject per cell.

## 2026-10-11 — a vrun hit is checked three times; verify only what the filter did not prove

Frank, on the KB losses ("they look like overhead; for `cat` the filter is two
thirds of the pattern; does it recheck the whole span?"). Yes. For `(?i)cat`
(lane/memfn-r13 build, `-fmemfn-simd`):
1. The vector filter proves `c` (KA, offset 0) and `a` (KB, offset 1) for
   every set bit.
2. The scalar verify re-reads ALL of `cat` for each bit:
   `(rx_w2(s+cand) & 0xDFDF) == "CA" && (rx_w2(s+cand+1) & 0xDFDF) == "AT"`.
   That is two 2-byte loads, and only `t` is new information.
3. On the DFA route `rx_search` then starts the DFA at state 0 at
   `handoff_position` and steps `c`, `a`, `t` again.
- Ideas, smallest first:
  - Verify only the positions the filter did not cover: for `cat`, just
    `t`. This is kit-local and has no contract change. It only helps the
    KB arm (KB-DENY must still verify `a`), so it moves DEFAULT-KB-DENY in
    KB's favour exactly in the dense-hit regime where KB lost (179 small
    losses, rq4h_report addendum). Re-time before re-ruling.
  - When the run is short enough that the filter can cover every position
    (3 for `cat`), the mask IS the verify. The cost is an Nth load + AND
    per block, against zero verify per hit. rankuse §5 already files "N >= 3
    positions"; this is its natural trigger cell.
  - Hand the DFA a state AFTER the run (start at `cand + len` in the state
    reached by the run) instead of re-stepping it from state 0. pcrec-side,
    cheap per hit, and it matters only for dense hits.
- Note: (2) is shared by every SIMD arm and by the scalar body, so it is
  part of the pc16 per-call loss against OFF as well.

## 2026-10-11 — from the vrun loss survey: KB off when KA is very rare at w32 (hypothesis)

Lane losssurv (report kept at worktrees/memfn-slot/losssurv/report.md;
read-only over slot20/slot21). This is the one emit-time predicate with a
reason behind it. At w32, render KA alone when 32 * rank_ppm[KA] / 1e6 <
theta, with theta about 0.035 (rank_ppm[KA] up to ~1,100). KB costs a fixed
load + AND per block and pays only through the KA false candidates it
removes. When KA almost never fires, there is nothing to remove. Support is
ONE cell (`sp`, `(?i)azqb`), with v17 at break-even. Promoting it needs a
ladder of cells whose KA rates span ~1k-11k ppm, timed at w32. Frank ruled
2026-10-11: accept the survey, build nothing now.

## 2026-10-11 — 16-byte calls under w32 pay ~0.3 ns, systematically

Survey residue. At w32, 26-30 of 41 cells lose about +0.3 ns on pc16 in
BOTH runs (at w16 it is a coin flip). Unverified guess: a 16-byte call
under the w32 dispatcher goes through two nested length checks, `__w32`'s
`n - pos < 34` and then `__w16`'s `n - pos < 18`, before reaching
`__body`. One check that routes straight to the body for spans below the
smallest arm's minimum may remove it. Cheap if true; check the emitted text
first.

## 2026-10-11 — pcrec could tell the kit more of what it already knows about the workload (density and more)

Frank: the survey's unexplained losses are mostly about the SUBJECT, which
the kit cannot see. pcrec could pass more of what is known about it as
facts (D157: facts, never methods). Today the only prior is `rank_ppm`,
each candidate position's byte rate from a reference profile. Examples of
facts that would have split the losses the survey could not:
- **Hit density / candidate density prior**: expected run (or KA) hits per
  KiB, beyond the per-byte rate. KB at w32 loses +3..+9% on dense-hit
  subjects and wins 30-45% on sparse ones. Same cells, same kit facts; only
  density separates them.
- **Subject-length class**: typical call span (short calls of 16 bytes vs
  1 MiB scans). pc16 losses (entry above) and the w16-vs-w32 cut-over both
  depend on it. A caller that only ever matches short fields would want
  the scalar body.
- **Alphabet / byte-frequency profile of the actual workload**, not a
  generic text prior: the `(?i)azqb` w16 loss (+33..+83% on sparse subjects,
  -75..-95% on dense) flips on whether `z`/`q` are rare in THIS data.
- **Call pattern**: first match only vs all matches (find-all). A held
  candidate mask (entry 5) pays only under find-all, and re-entry
  (REQ-HANDOFF-L1) changes which sites are hot.
- **Min bytes from run start to pattern end** (entry 1) and the post-run
  DFA state (2026-10-11 entry). These are pattern facts pcrec already has.
Where the data could come from: pcrec already has a measured source.
`pcrec-analyze` (analyze/, [FINDINGS] B6) counts an exemplar file into an
`analysis` bundle (shipped `log` / `weblog` bundles). A user-supplied
exemplar, or a named bundle (`--analysis NAME`), could carry the density,
length class and byte profile into `mf_pred`, the same way rank priors
travel. The kit's distance rules then pick per workload, not per guess.
- Shape: new `mf_pred` fields (an `MF_SITE_ABI` bump, a request to main).
  Unset = unknown, and the kit falls back to today's rule (no silent
  defaults: unknown is a stated value, not a guess).
- First guess: medium-high value if users supply exemplars. It turns
  "accept the residue" into a choice per workload. It needs a [FINDINGS]
  owner decision about what a bundle carries; that is main's design.

## 2026-10-11 — a "memcasecmp" for runtime folded spans (caseless backreferences and variables)

Frank asked whether there is a memcmp replacement for folded spans.
- CONSTANT folded runs (a `(?i)` literal) are served: runcmp's `words` row
  renders masked word compares, e.g. `(rx_w8(s+cand) & 0xDF..DF) ==
  rx_w8("JKLMNOPQ")`, and R-14 adds the padded single word inside vrun.
- RUNTIME folded spans are not. The byte-encoding caseless backreference
  (`(?i)(\w+) \1`, current main build) calls `rx_span_match_caseless`, a
  per-byte loop with two branchy A-Z folds and a compare per byte. It
  returns the first mismatch index as `-(i)-1`. It is an encoding residual,
  not a kit site.
  - Filed so far: only the utf8 ASCII fast path ([MEMFN-CI-ASCII],
    D147 add. 14, trigger: a measured cell) and [BREF-FOLD-ONCE]
    (boonies). The byte-mode loop itself is not filed.
- Obvious form, SWAR first (D144):
  - Load 8 bytes of each side.
  - Fold A-Z in-register with the classic range test:
    `((x + 0x3F..3F) ^ (x + 0x25..25)) & ~x & 0x80..80` marks A-Z, then
    shift right by 2 to get 0x20 per marked lane, and OR it in.
  - XOR the two folded words. If nonzero, the first mismatch index is
    ctz/8 (little-endian).
  - Finish the tail bytewise, with the subject-end guard handled exactly as
    today.
  - SIMD (16/32 lanes: cmpgt range mask, OR 0x20, cmpeq, movemask) as a
    later candidate under -fmemfn-simd.
  - It must keep the contract: the first mismatch index, and the miss when
    the subject ends.
- First guess: niche (caseless backrefs/variables are rare in the bench).
  It becomes worth it when a measured cell shows the compare cost. The same
  trigger as [MEMFN-CI-ASCII], so file them together. If delegated, it is a
  kit site (a byte-domain masked span compare), which is main's call
  (DELEG_SITES).

## 2026-10-11 — a fixed-width MIXED span compare: bytes, folded letters and classes in one vector test

Frank: given a static span of mixed items, e.g. `abcd[0-9]{4}(?i)xyz` (11
positions: 4 exact bytes, 4 digits, 3 folded letters), load the stretch
once, mask to fold or hide what needs it, do one compare, and check the
class positions with a parallel range test. "More than memfn's usual, less
than a bit-vector regex engine."
- Unifying observation (kit manager): every position kind is a MASKED
  RANGE.
  - exact byte b: mask 0xFF, range [b, b];
  - folded letter: mask 0xDF, range [B, B];
  - a contiguous class such as `[0-9]`: mask 0xFF, range [0x30, 0x39];
  - a folded range such as `(?i)[a-f]`: mask 0xDF, range [A, F];
  - don't-care and lanes past the span: range [0, 255].
  So one per-lane formula covers the whole span, with constant vectors
  M, LO and W = hi - lo:
  `t = sub(and(x, M), LO); ok = cmpeq(min_epu8(t, W), t)`, then movemask
  == all-ones. On SSE2 that is 4 ops + movemask for up to 16 positions; at
  w32 it is 32 positions. Today's padded word (R-14) is the special case
  W = 0.
- What the unification does not cover: non-contiguous sets (`[aeiou]`,
  `[\w-]` as several ranges). Those take a nibble-table shuffle (pshufb,
  SSSE3+; vtbl on NEON), or a two-range OR when there are only two ranges.
- The arch arms differ completely, as Frank expects, which is why the
  method stays the kit's:
  - SSE2/AVX2: the min_epu8 trick (no unsigned byte compare);
  - AVX-512BW: `vpcmpub` with per-lane predicates straight into a k-mask;
  - NEON: `vcleq_u8` directly, `vtbl` for sets;
  - scalar SWAR: the same masked range on 8 lanes with borrow isolation,
    exact for 7-bit data.
- Where it plugs in, smallest first:
  1. As the VERIFY of a candidate the kit already found (vrun / memchr),
     when the run grows into a fixed-width span around the anchor. A date
     `\d{4}-\d{2}-\d{2}`, a UUID or hex id, a timestamp or a log prefix
     becomes one load + one span test per candidate instead of a DFA or
     VM walk over those bytes.
  2. As the candidate FILTER itself: the vrun shape with KA/KB generalised
     from cubes to ranges (entry 4, the ipv4 `.` + digit case, is the
     2-position version).
  3. Not a matcher: the span must be fixed-width and contiguous. `\d+` or
     alternation ends it. That is the line between this and a bit-vector
     engine (shift-and / Glushkov), which handles variable width but is
     an engine.
- What pcrec would have to state (D157 facts): today a run is a sequence of
  CUBES (mask + value), with the classes elsewhere (SETREST / offset-set
  terms as separate predicates). The span form needs ONE fact: a fixed-length
  sequence of per-position byte sets, anchored at a known offset from the
  candidate. That is a new `mf_pred` shape (an `MF_SITE_ABI` event and a
  request to main). The kit classifies each set (masked range / two ranges
  / table) and picks the arm.
- First guess: potentially high value for log/structured-text workloads (the
  same family as entries 4 and 6, and the [REQ-HANDOFF-L1] ipv4/ipv6/dotted4
  cells). It is a design item (contract shape, pcrec facts, D6 panel)
  before any build, triggered by a measured cell where verifying a
  fixed-width structured token is the cost.
- Follow-up the same day (Frank): with ANCHORED CORES (from a required
  literal, extend through each neighbouring repeat's MANDATORY part only:
  `\d{2,3}\.\d{2,3}` has the core `\d\d\.\d\d` at -2..+2 from the `.`), a
  bounded-repeat token becomes a short sequence of span tests:
  1. try the core span;
  2. on a miss, try again shifted by one digit (the {m,n} slack);
  3. eat `\d?\.`;
  4. repeat 1-2 for the next group;
  5. eat the trailing `\d?`.
  Kit manager's addition: ipv4's maximum width is 15, so the WHOLE token fits
  one 16-byte load. Classify the window once into per-class bitmasks (D =
  digit lanes, P = dot lanes; pshufb or the masked range), and the steps
  above become bit arithmetic: the digit-run length before a dot is
  `ctz(~D >> p)`, then check 1 <= len <= 3, P at the next bit, and so on,
  with no reloads. That is the simdjson "classify, then reason on masks"
  pattern, sized to one token.
  - Semantics: leftmost-first start (`1234.5.6.7` matches from `234`)
    falls out of choosing the earliest start whose run lengths fit. The
    captures and the exact end follow greedy {m,n}.
  - Where it sits: this is no longer a fixed span compare. It is a FINISH
    or verify form for a bounded token (D156 LOCATE x FINISH). Either pcrec
    renders it, or pcrec states the token (a sequence of (set, m, n)
    items, max width <= register) as a new fact and the kit renders it.
    That is a design question for main, and its trigger is a bench cell
    where such a token's finish is the cost (the R-15 ipv4/ipv6/dotted4
    cells are the obvious first look).
  - The survey (lane spansurv) also counts these BOUNDED TOKENS: max width
    <= 16 / 32, the number of distinct sets, and the slack sum (n - m).
- Kit manager's note the same day: the fixed-length class span above IS
  plan.md [SPAN-ISEL]'s "special case, the original filing" (Frank,
  2026-10-10: per-position byte sets as a pcrec fact, a kit-side selector
  builds the check). These entries add the masked-range unification, the
  anchored cores and the bounded-token walk to it; they do not open a new
  row. [SPAN-ISEL] is SAVED FOR LATER, after the low-hanging fruit (Frank).
- Frank, on the bounded-token walk: it is a FOURTH engine type, the VM
  analog to the vector engine's DFA analog. The two axes:

  | | simulate a set of states (no backtracking) | control flow per candidate (choices, greedy, captures) |
  |---|---|---|
  | sequential over bytes | DFA (shift-and is its state-bit form) | the backtracking VM |
  | parallel over positions (class bitmasks) | the bitstream engine, [SPAN-ISEL] / [Cam14+] (MatchStar, Advance) | classify once, then walk the masks (this entry) |

  Both position-parallel cells share stage 1: classify a block into per-class
  bitmasks (SIMD compares + movemask). They differ in stage 2: the bitstream
  engine is straight-line bit algebra over all positions and outputs match
  ENDS (a LOCATOR in D156's locate x finish). The mask walk is control
  flow on one candidate's masks and outputs the leftmost-greedy span and
  captures (a FINISHER). So they complement each other: bitstream locate,
  then mask-walk finish. The interim wins (span verify, class filters,
  ideas entries 4 and 6 and this one) all build stage 1, so they are
  groundwork for either engine, not throwaway.
- Survey result (2026-10-11; lanes spansurv and spansurv2, read-only; reports
  kept at worktrees/memfn-slot/spansurv/), over pcrec-bench (336 patterns)
  and the test corpus:
  - STRICT fixed spans: 38 bench patterns. loglines uuid (36), hex32-id
    (32), iso-ts (19) and http-5xx (14) cover ~36% of loglines cells, plus 6
    `wild-*` capability patterns. Mostly the FILTER form: uuid, hex32 and
    iso-ts have no req_run, and only 9 of 41 spans contain the anchor.
    Tiers: masked range alone 44%, +1 ORed range 80%, table 20%.
  - ANCHORED CORES: 28 bench patterns, 2,884 cells, and 26 of the 28 are
    VERIFY-READY today (anchored on pcrec's stated req_run or req_byte).
    New over strict spans: bounded/dotted4, float-literal-bound,
    tail-ext-lower-txt and 5 syntax cells. Cores are short (3-5 positions)
    = verify-after-candidate.
  - NOT reached by either: loglines/ipv4 (unequal-width octet
    alternations) and loglines/ipv6 (a top-level alternation).
  - BOUNDED TOKENS (max width <= 32): 46 bench patterns, 4,820 cells, but
    realworld only loglines/bignum (`[0-9]{10,19}`). Only 5 tokens use
    exactly 2 sets. A full ipv6 is max 39.
  - Facts gap: pcrec states exact/cube bytes only; `kset_walk` covers the
    leading path up to 24 offsets and stops at an any-byte. The kit needs
    per-position sets at an offset from the anchor (-26..+90 measured) and
    a union-vs-exact flag.
- Frank, same day: negated classes belong in a span too (`[^a]`,
  `[^\d]`, `[^"]`). In the masked-range form a negated range is ONE more
  op: a per-lane invert vector N (0xFF on negated lanes, 0x00 elsewhere),
  `ok = cmpeq(min_epu8(t, W), t) ^ N`. So the complement of any single
  masked range is tier A, not tier B. That moves the survey's `[^"]`-style
  spans from B to A and raises the "masked range alone" share above 44%.
- Frank's ruling (2026-10-11): gather information, but the span work does
  not take kit build time; better candidates come first. Everything here
  goes to an UNSCHEDULED item under [SPAN-ISEL]: the surveys (done), the
  ideas above, and a DESIGNED SPIKE to put real numbers on it.
  - The spike: on loglines/uuid, hex32-id and iso-ts (the strict-span
    filter form) and on bounded/dotted4 (the anchored-core verify form),
    time today's search against a hand-written span filter/verify (SSE2
    and AVX2, masked range + invert), at tier U, both layers.
  - It needs no pcrec change (hand-written twin, the rlhtwin way). Run it
    when a quiet box and spare capacity coincide. It is not scheduled.
- Frank's better form for negation (same day): treat the complement as a
  WRAP-AROUND range. `[^lo-hi]` is the range [hi+1, lo-1] mod 256, so use
  LO = hi+1 and W = 255 - (hi - lo + 1), with the subtraction wrapping
  mod 256. Then it is the SAME `t = sub(and(x, M), LO); ok = cmpeq(min_epu8(t,
  W), t)` with different constants: ZERO extra ops, and no invert vector.
  Every lane is then one formula: exact, folded, range, folded range, and
  their complements; don't-care is W = 255. Edge cases fall out modularly
  (`[^\x00]`, `[^\xff]`). With mask 0xDF a folded complement such as
  `(?i)[^a]` stays exact, because only 0x41/0x61 map to 0x41 under 0xDF.
  This supersedes the XOR form above.
- Frank, same day: `abcd(\d{4})` must not split at the group. A span is
  "prove a run of x bytes", and capture boundaries inside it are just
  constant OFFSETS (group 1 = [cand+4, cand+8)). So a fixed-width span also
  FINISHES its own captures with no walk. Checked: the survey's parser
  (spanlib.py: capture groups parse to ('grp', body) and are emitted
  inline) already treats groups as transparent, so its counts did not split
  at captures. For the pcrec fact design, the span (and pcrec's own run
  extraction) must be computed THROUGH groups, with the capture marks
  stated as offsets in the span, not as span boundaries.

## 2026-10-11 — the VM reads precomputed class truth vectors instead of testing bytes

Frank: for ipv4-like patterns, run two wide "proofs" over a stretch of the
subject: A = "is `.`" and B = "is a digit", each giving a truth vector (one
bit per position). The VM then looks up the bit for the current position
instead of re-testing the byte every time it visits it.
- One test: no gain. `(D >> (p - blk)) & 1` costs about the same as
  `(unsigned)(c - '0') <= 9`.
- Where it does gain:
  1. RUNS: "eat `\d+`" or `\d{1,3}` becomes `ctz(~D >> p)`, one op for the
     whole run instead of a byte loop (the VMSPAN/VMSTRIDE advance sites);
  2. RE-VISITS: backtracking and the attempt loop re-test the same positions
     many times, and the classification is paid once per block;
  3. EXPENSIVE classes: large sets, `\w` tables and utf8 classes cost more
     per test than a bit lookup.
- Why it differs from the per-call SIMD advance that was measured to lose on
  short spans (integration.md: AVX2 without a 16 B tier costs 8-16 ns at
  16): there the vector setup is paid on EVERY call. Here a block is
  classified ONCE, lazily, the first time the VM touches it, and the masks
  stay valid for every later instruction and attempt in that block. The
  cost is amortised over the search, not per instruction.
- Costs and limits: classifying a 64-byte block per hot class even if the VM
  visits only a few positions in it (the prefilter often lands the VM on a
  short match); keep it to the classes the program actually tests in loops;
  block-boundary handling; k classes x n/64 words of state (or a small ring
  of recent blocks).
- Placement: pcrec's VM (engine work), or the kit if the VMSPAN/VMSTRIDE
  advance sites gain a "cached block mask" contract (the site would need
  state across calls, like entry 5's held mask). Either way it is the
  fourth-engine idea (classify once, walk masks) applied to the whole VM,
  not just to one bounded token.
- Ruling context: the span thread is UNSCHEDULED under [SPAN-ISEL] (Frank,
  2026-10-11). This entry joins it. The designed spike could add one cell:
  ipv4 through the VM with and without cached digit/dot masks.

## 2026-10-13 — exact repeats hide literal runs and spans from the analysis (`A{4}` vs `AAAA`)

- Observation (manager probe, abi 76): `AAAA` and `A{4}` compile to the same
  DFA table, but only `AAAA` gets the required-run fact (memchr+memcmp
  search start) and the VM's single literal compare; `A{4}` gets a plain
  memchr start and a counter-rung span loop.
- Why it matters to the kit: any span or run delegated to the kit is only
  as long as pcrec's analysis reads it. An exact repeat of a fixed-width
  atom (`b{3}`, `[0-9]{4}`) is a fixed-width span member today's analysis
  does not see, so the mixed-span entry (2026-10-11) would miss
  `abcd[0-9]{4}` written as a counted repeat unless the reading is fixed.
- pcrec row: [REPEAT-RUN] (filed for Frank's later review). Span thread
  stays UNSCHEDULED under [SPAN-ISEL].
## 2026-10-12 — R-18 anchor choice: a rarer far span against its overshoot (Frank)

- Frank's case: three spans with overshoot 0, 20 and 100. The third span has
  the rarer bytes, but anchoring on it costs more. How do we weigh that, given
  the cost may depend on how expensive span 1's scan is?
- Overshoot is the SLACK, `omax - omin` (window_contract.md §2), not the
  distance. So a span-3 hit at p places the origin anywhere in a 100-byte
  range, and finding it means a back-search for span 1 over about 100 bytes.
- Per subject byte, roughly:
  - direct on span 1: `c1(f1) + f1*V`;
  - span 3, then back to span 1: `c3(f3) + f3*(W3*b1 + V')`, with W3 about
    the overshoot (100).
  Here `c(f)` is a scan form's cost at hit frequency f (it rises with f), `b1`
  is span 1's per-byte cost over a short back window, and V/V' are the rest
  of the verify (V' skips span 3, a proven fact, D161 add. 8).
- Span 1's cost appears on BOTH sides: as the forward scan c1, and as b1
  inside every back window. A costly span 1 (a wide set) therefore favours the
  far anchor, since its cost is then paid only f3 of the time. A cheap span 1
  (memchr of a rare byte) favours direct. Span 2 (window 20) is the middle
  choice when f2 is close to f3.
- The ascending, no-repeat stream (D161 add. 7) adds little in find-all: no
  byte is scanned twice. It does mean bookkeeping, overlapping back windows to
  merge, and up to W bytes scanned past the first answer when the caller stops
  early. That is the only regime-sensitive term, bounded per call, and it
  matters only for subjects near W in length.
- All the inputs are known at compile time: frequencies always arrive (D162
  add. 2), the kit has its own form costs (D161 add. 6), and the overshoots
  are stated. So this is the kit's priced choice over 1-2 link chains, as rows
  of one table, not a special rule.
- Twin cell for R-18 (twin first): spans at overshoot 0/20/100; f3 swept;
  span 1 as memchr vs a set FIND; the crossover read on both layers.

## 2026-10-12 — the mixed span test without a subtract: XOR, AND, saturating compare to 0 (Frank)

Follow-up to the 2026-10-11 mixed-span entry, from Frank's discussion of
`(?i)abc\d\d\dxyz`. He proposed folding the letters with a mask and checking
the `\d` lanes with no extra subtraction.
- Masking a digit lane to its low nibble alone (`x & 0x0F <= 9`) is NOT
  exact. It also accepts every byte whose low nibble is 0-9 (`@`, `A`..`I`,
  `P`..`Y`, `` ` ``, `a`..`i`, `p`..`y`, controls). The high nibble must be
  pinned too.
- Frank's refinement pins it: the letters already compare against a constant,
  so that compare also requires the digit lane's upper nibble to equal 0x3.
  Per lane, with constant vectors C, M, W:
  `t = (x ^ C) & M;  ok = (t <=u W)`.
  - Letter lane: C = the letter, M = 0xDF, W = 0. `a ^ A` is 0x20, so it is
    exact.
  - Digit lane: C = 0x30, M = 0xFF, W = 9. XOR leaves 0-9 only for
    0x30-0x39; every other byte keeps a nonzero high nibble.
  - Exact byte: C = b, M = 0xFF, W = 0. Don't-care lane: W = 0xFF.
- SSE2/AVX2 (no unsigned byte compare):
  `u = subs_epu8(t, W); ok = cmpeq(u, 0)`, then movemask against the span
  mask. The saturating subtract by W is the "mask out the digit's low
  nibble" step; what remains is a compare to the constant 0. That is 4 ops
  plus movemask, with no subtract by '0'.
- AVX-512BW: `vpcmpub` LE against W straight into a k-mask (3 ops). The
  no-subtract alternative is the chained range `k1 = x >= LO; k2{k1} = x <= HI`,
  which costs the same at one position. Its real gain is unions of ranges
  (`kor`).
- XOR replaces SUB only when the range starts on a boundary with zero low
  bits across its width (`0`..`9` at 0x30 qualifies). `[a-z]` (0x61) does
  not, and keeps `t = (x & M) - LO`. Both forms then share the `<=u W` step.
- Where it pays: SIMD is a wash (XOR and SUB cost the same). In SWAR, XOR
  never carries across lanes, so only the final `<=u W` needs lane
  isolation (the high-bit trick), not the subtract as well.
- Status: a design note under the mixed-span entry, not a build. AVX-512 is
  not filed (the bench box is Zen 1). The span form still waits for a
  measured cell where verifying a fixed-width token is the cost.

## 2026-10-13 — R17-b's losses: align the serial head, keep the find vector across calls (Frank)

From the ALPHA reading (slot25c; facts in docs/dev/lanes/r17loss_report.md).
The stateful set FIND loses 2-4 ns per use on near hits, and every find-all
call restarts cold.
- Serial head by alignment: test positions one at a time only until the load
  pointer reaches the vector boundary, then take aligned loads. Alignment
  decides the head's length, so there is no tuning constant.
- Keep the find vector between searches. It saves rebuilding the mask, and it
  also lets the next search skip every candidate test already known to miss.
  Frank wants this tested by a hand-edit spike before any design.
- Test the same at the wider SIMD widths (16/32 B), where both effects are
  larger.
- `[a-z]+\b` should scan for `\W` (the boundary's other side), not `[a-z]`.
  Frank: "not your issue". It is pcrec's choice of what to scan for, passed
  to main.
- Caveat from Frank: the ALPHA subjects are contrived, so real-world reach is
  unknown. The spike adds real-text subjects.
- Spike: lane vecspike (variants V0-V4 plus SSE2/AVX2), timing in a quiet slot.

## 2026-10-13 — one class-vector producer for the multi-position FIND and the VM (Frank)

- The multi-position FIND without unaligned loads takes one aligned load per
  block, runs every position's class test on that vector, and lines the
  positions up by shifting the hit bitmasks: candidate i =
  m0[i] & m1[i+1] & m2[i+2], carrying bits in from the next block (shift-or).
  vecspike2's P variants use shifted loads instead; compare the two if P wins.
- Frank: this is the same object as the VM class-truth-vector idea
  (2026-10-11, [VM-CLSMASK]). Under backtracking, a class test becomes a bit
  test at the position, and once a window is computed the NFA never loads the
  subject bytes again. This does not extend to the DFA, which is a separate
  question.
- Leaning: ONE producer. pcrec states the class set (the atoms, already
  de-duplicated by [OPT-CLSPACK]); the kit owns how vectors are made (term
  compares, shufti, VBMI). Vectors are lazy per block and cached by block
  index, in the same state the kept vector would carry. It pays under
  re-testing; a linear single-test VM loses. Build the FIND's shift-or form
  as this producer, not as a FIND-only helper.
- Follow-up (Frank, same day): careful construction saves work. If pcrec asks
  for every class at once ([agz] and [a] together, not separately), [a]'s
  vector is built once and reused inside [agz]. Complements are free (NOT),
  and a union of classes is ORs of vectors already built. The kit's problem
  becomes a multi-output cover: minimize the distinct terms across the
  batch, which can choose a different cover for a set than it would choose
  alone. The building blocks are atoms (pcrec already has them for
  [OPT-CLSPACK]) or shared cover terms; the kit picks. Contract consequence:
  the request unit is the batch (the window's or the artifact's whole class
  set, the FIND span's positions and the VM's classes together), stated as
  facts.
- Follow-up (Frank, same day): give each class in the batch its LIVE RANGE,
  the [min, max] offsets from the attempt start where the pattern can test
  it. Example: a{2,3}[bz]{4,8}[bc]{2,4}c needs [a] near the start and c only
  near the end, so [a] and c can share one vector register. This does not
  save time but avoids spills when registers run short. The kit treats it as
  interval coloring. pcrec can derive the ranges by the k-set walk extended
  to per-class intervals ([x, inf) after an unbounded repeat). Facts only:
  pcrec states the ranges, the kit decides sharing. The ranges are relative
  to one attempt; with several candidates in flight the live set is their
  union. A side benefit: no vector needs building for blocks outside every
  live range.

## 2026-10-13 — Frank: BATCH MATCHES (find every match in a stretch, as a set, in one call)

- Frank: "an option to switch to batch matches. For this stretch of subject,
  find all the matches as a set. Then it's all internal." The block mask,
  the kept vector, the re-seed hint and the retry bit all live in locals for
  the whole stretch. No state crosses an exported call, and the per-call fixed
  cost is paid once per stretch rather than once per match.
- History: D41 ruling 5(c) (2026-08-14) REJECTED batch find-all as a
  primitive: the match count is data-dependent; negotiating capacity
  "reinvents the cursor with worse ergonomics"; (a) emitted loops plus (b) a
  cursor leave it no customer. What changed since: (b) now exists as D165's
  `rx_iter`. A BOUNDED batch ("fill up to K match records from the
  iterator's position, return the count, the iterator holds the resume")
  is the cursor with a batch size, so capacity is the caller's K, not a
  negotiation. D41's objection does not reach that form. The open cost is the
  captures: K x groups x 2 offsets of caller memory (cf. [CAPTURE-ARRAY],
  filed 2026-10-13).
- Why it matters for the kit (manager reading, pending costmodel2's regimes):
  the losses that survive every spike variant are mostly PER-CALL and
  PER-USE fixed costs on dense, short or tiny-match rows (the "dinghy"
  regime). Batch amortizes exactly those costs. It also removes the D165
  parity risk for dense tiny matches. Keep form's +0.2-2.9 ns
  with-nothing-to-reuse becomes zero, because nothing is stored or reloaded.
- Companion (manager): inside a batch, the SIMD block mask's popcount IS a
  measured hit density per 64 B, for free. The runtime-adaptive switch that
  setfind.md §9.1 did not build (it paid to OBSERVE density, at 0.63
  mispredicts per call) gets its observation for nothing. A batch could
  choose walk vs block per stretch from the data it already holds, with no
  prior, exemplar or hint for within-regime choices.
- Companion (manager): a batch is also the natural home for the two-pass
  form. Pass 1 builds the stretch's candidate bitmap (the one class-vector
  producer, multi-position shift-or). Pass 2 verifies set bits in order.
  Scanning and verifying no longer interleave per candidate. This is
  [SPAN-ISEL]/bitstream territory (filed, unscheduled). Note only.
- pcrec side: an API surface ([FINDALL-NEXT] / D165 / [IFACE-PUSH]) that
  main owns. The kit's interest is a fact: a batch entry lets the kit's
  find state be function-local. Relayed to main; discussion before any
  design.

## 2026-10-21 — partial covers: a span need not be searched all or nothing (Frank)

- Frank's example: `x\w\dabc\d{20}`. The span's front is costly, but a few bytes in it drops to cheap terms. Today's position grain already partly does this. The search reads one chosen position (here `x`, required byte `b`, run `abc`) and verifies the rest; `\w`/`\d` are never scanned. The 2-term rule (D169 add.) applies only to the byte SET at the position actually scanned.
- The open half is at the SET grain: search a SUPERSET of the position's set that has fewer terms, then verify the exact set on each candidate. Example: `\w` = 4 terms (walk), but `[0-9]|[A-z]` = 2 terms admits only 5 extra bytes (`[\]^` and backquote), so it can route to V1. A 1-term hull `[0-z]` admits 12 extra bytes.
- Trade-off: the false-candidate rate from the extra members, priced with the byte prior, against the term-count saving (grid2's per-shape V1 savings). Verification is already paid by the consumer, so a superset filter is sound for FIND, never for a REPORT proof.
- Not built and not timed. Trigger: a measured set-FIND site of ≥ 3 terms whose ≤ 2-term superset adds a low-rate member set. Bench or grid cells would show it.
- Frank's clarification (same day): the point is the V1-vs-walk decision. The term count need not be the span head's. The FIND can filter at a cheaper position a few bytes into the span, where the set has ≤ 2 terms, so V1 applies. It then verifies the costly head positions per candidate. Shape: price the scan POSITION by the form its set would take (V1 at ≤ 2 terms, else the walk) together with its rate, not by rate alone. Who picks: the kit has RQ-2's position ranking (rates) and the per-position sets; the offset-skip FIND already scans at offset k. Open fact to check before any design: whether every set-FIND site the B4 manifest routes to the walk has a ≤ 2-term position within its span.

## 2026-10-23 — D-hors's window: widen it to the contiguous tested core run (S3 review unlock)

- From the D172 S3 review (lane s3, D-hors as built: `memfn/src/window.c` `hors_window`). D-hors's window is the core of the first verify-YES span whose core holds the stop. Its shift is bounded by that window's length, so a pattern whose tested core continues past the span (an adjacent span, or positions C-bound keeps) gets shorter shifts than the tested positions would allow.
- The general form: the window is the longest CONTIGUOUS run of tested core offsets around the stop, across spans; the shift table is the same computation (`hors_table`) over it.
- Answers: unchanged (the table's invariant holds over any run of tested offsets). Saving: longer skips on dense stops with long fixed tails.
- Trigger: a measured cover cell whose tested core run is longer than its D-hors window (a two-span window with both cores tested), where D-hors already fires.

## 2026-10-23 — priced probe choice for D-hors under the byte-rate (S3 review unlock)

- From the D172 S3 review. D-hors probes the window's LAST position, always. Horspool's classic choice is that, but the expected skip depends on which position is probed: E[shift] = sum over bytes b of rate(b) x sh_probe[b]. A position whose tested set is rare (low mass) gives longer skips more often.
- The general form: price each candidate probe offset by its expected shift under pcrec's byte-rate (the same `kit_set_mass` input the D-hors gate already reads), and take the probe with the largest expected shift (the review's "argmin": the least expected probes per byte). A TIE rule goes in `wf_ties[]`.
- Answers: unchanged where the shift table is built for the chosen probe. Saving: unknown; plausible on windows whose last position is dense and an earlier one sparse (hex then a delimiter).
- Trigger: a measured D-hors cell where the last position's set is denser than another tested position's (a declared row table, never an if-ladder).

## 2026-10-23 — D-hors at non-REPORT E-find sites (S3 review unlock)

- From the D172 S3 review. E-find renders any STMT/ASSIGN window site with a stop, and Table D's D-hors applies to every E-find plan, but today E-find only renders sites the legacy rows decline: REPORT (cover) and none else on a default artifact. So D-hors reaches only cover artifacts.
- The general form: let E-find (and so D-hors) serve a DFA_SCAN/ADVANCE site the legacy rows serve today, where a dense stop and a window of two or more tested positions make Horspool's skip pay. That would be a per-site choice between the legacy text and E-find+D-hors, priced, in Table E's order.
- Answers: unchanged (E-find is find-then-verify of the same plan). Saving: the 581 hex8 result (2-6x on real and no-hit text) at scan sites with the same shape.
- Trigger: a measured scan site (not REPORT) with a dense stop and a >= 2-position tested window, losing to a Horspool form in a G1 or bench reading.

## 2026-10-23 — D-hors admission priced on E[sh] (Frank's ruling on the S3 review's fix C)

- D-hors admits today on the stop set's mass alone (HORS_MIN, PROVISIONAL) and a window of two or more positions. The review's fix C (decline where max(sh) == 1) was withdrawn as a byte move without a measurement.
- The general form: D-hors admission priced on E[sh] = sum over bytes b of rate[b] x sh[b] (the expected shift per probe under the byte-rate), as ONE declared row replacing or joining HORS_MIN: D-hors pays where its skip outweighs its per-candidate overhead relative to D-one.
- Answers: unchanged (D-hors and D-one are both exact find-then-verify). Saving: the D-hors sites where E[sh] is near 1 (`(?s)[^a]..`, `[aeiou]..[aeiou]`) would stop paying the probe.
- Trigger: job 588's "D-hors admission (E[sh])" reading (s3_report.md Part 4; esh_588.tsv's 12 sites, alpha sorted by E[sh]).

## 2026-10-29 — reverse class-run scans are scalar-only; the vector run could read backwards

Frank's question while ruling D161 add. 17 "Structure" (reverse DFA seeded at a landmark = scaffolding, scan edges = optimization, kit owns the scans both ways): can the kit vectorise REVERSE scan edges on classes? Today: the reverse reading is served only by the generic scalar rows (generic.c find_loop `reverse`); vrun refuses it (`[FLD_reverse] = CM(NO), /* the blocks ascend */`), finder.c rows require `!reverse`, strided ADVANCE refuses it (compose.c:519). Nothing about a class-run scan is direction-bound: load the block ENDING at the cursor, the same class test, the stop is the HIGHEST non-member bit (clz instead of tzcnt), and reads are bounded by the floor (search_from / previous match end) the way forward reads are bounded by n. Impact guess: small for landmark walks (short runs, one walk per candidate: 5b's gain came from not stepping forward, not from the walk), real for long reverse runs (reverse-pass DFAs over trailing whitespace / `\s+$`-like trims, long identifier or digit runs walked from the end). Not requested, not timed; under the SIMD thread's rule (-fmemfn-simd opt-in; must beat scalar or name a benefit). Trigger: a measured reverse scan edge whose mean run length makes the scalar walk a visible share of the cell.

## 2026-11-01 — candidate span check at a found byte (pcrec [CAND-SPAN])

Frank, ruling on [LANDWALK-PRES]: at a found byte (a landmark, a required-run candidate, a literal-search hit), test the full fixed-size EASY span around it, however many bytes. The span is every fixed offset whose byte set is one mask-and-compare. Why: it's fast, it cuts false positives, and the bytes must be tested anyway. A pass proves those offsets. pcrec will state the span as a FACT (per-offset set + mask-exact flag); the method is the kit's. Frank's own remark: the kit's cheap check is load up to 8 bytes, maybe mask, compare; past a load it is the kit's call. Open: range classes at an offset ([a-z]) and later spans, "fully proved" requests, priced, TBD.
- 2026-11-07 (Frank, on S2f's smp20 witness): "apples and oranges". {X,x} PAIR (an inline word-at-a-time loop) is compared against libc memchr on '/', never against an INLINE one-member finder.
  - Measured zen4-grid3@1 per-byte ratios (walk = 1): libc 0.038, pair 0.074, walk 1.0. So the kit's only inline one-byte form is 26x slower than libc, and pair is 13x faster than walk.
  - Missing form: a one-member inline finder at pair speed (pair's machinery with one member, or SWAR has-byte), with no libc call per hit. Price it against both libc and pair.
  - NOTE: per-hit costs do NOT favour pair (find_hit periodic.one.256: libc 19.2M vs pair 38.3M walkbytes). Pair's smp20 win therefore comes from the blind rate prior on '/' or from the enter/verify terms, not from libc's restart. Break the witness price down before building.
  - Trigger to evaluate: a census0 decomposition (scan / hit-rate / hit-cost / enter) of the witness. Then a measurement card for the new form (memory pcrec-new-method-needs-measurement-card). The SIMD layer's vector one-byte finder (XARCH-DEV go 11-07) is the same question at SIMD-on.
- 2026-11-13 (Frank, on S2's IPv4 movement): "patterns like this will suffer because the kit lacks its own memchr. If I had one, it could search for . without the restart cost then validate the digits around it."
  - Witness: (?:\d{1,3}\.){3}\d{1,3}. Main states REQ_BYTE '.', handoff 3; S2 states REQ_RUN [30-39]2e[30-39], handoff 2 (fewer false wakes in dot-heavy prose, dearer check per hit).
  - Shape: an inline find of the rarest position's byte, the neighbouring set positions checked in place, continuing on a miss (no per-hit call, no restart). Continues the 2026-11-07 entry (one-member inline finder).
  - Measure first, against a hand-written reference loop for this shape; texts = dot-heavy prose AND number-dense text; compare main, S2, reference.
  - TIMING (Frank): NOT injected now. It belongs to the POST-S2 measurement set: once S2's framework lands, "a bunch of items can be measured" and it opens the kit to a variety of solutions. Recorded in plan [RUN-POS-SET].
  - APPLES TO APPLES (Frank 2026-11-13, restating the 11-07 lesson): the IPv4 comparison varies ONE axis at a time: (1) one byte vs three-position run, BOTH by the kit's own inline loop (isolates S2's set run); (2) kit loop vs libc memchr on the same byte (isolates the per-hit call + restart). Prerequisite: the kit's own memchr-speed one-member finder (the 11-07 missing form), so it comes early in the post-S2 set.
- 2026-11-13 (Frank): a SIMD DFA runner sketch at ~18 SIMD instructions per 32 bytes, about 0.56 cycles/byte, ~8x the estimated ~1 GB/s of the byte-at-a-time DFA (estimate from first principles + the 11-07 ratios; NOT measured on our box).
  - Manager notes: shuffle-based transitions (Hyperscan's "Sheng" style) bound the state count by the shuffle width: 16 states (pshufb), 64 (vpermb, AVX-512 VBMI: dev box Zen 4 yes, ubuntubudu Zen 1 no), 128 (two-table permute). Breaking the per-byte dependency = composing transition functions across bytes (log steps per block); only the final state per block is needed for "does the row match", positions cost more.
  - Fits the opt-in SIMD thread (each form must beat scalar or name a benefit). Open: the state count Frank's 18 instructions assume; where real automata exceed it (JSON row products, weekday ~100) a split or a state-reduction is needed.
  - NOT scheduled (close-before-start); trigger: a measured scan-bound pattern population where the DFA walk dominates.
- 2026-11-14 CORRECTION (lane mfind, lane/memfn-mfind report): the 11-07 entry's "{X,x} PAIR (an inline word-at-a-time loop)" is WRONG. Pair is two memchr streams (a libc call per stream), not an inline word loop. The 11-07 per-byte ratio "pair 0.074" therefore prices two libc streams, not inline machinery. The inline one-member finder (fn-mfind / mfind-w16 / mfind-w32, built unpicked by mfind) reuses vrun's levels, spellings and the D155 ladder, not pair.

## 2026-11-15 — long exact spans (relayed by main; raw observations, NO build, NO request, evaluate later)
Context: main's [COVER-CAP] rev 2 (docs/design/kit_notes/cover_cap.md; design round running) will at its stage 2 state exact
spans longer than 32 positions (36, 40, 100, 500; mostly long runs of ONE byte class, e.g. [0-9a-f]{n}). The
capability request (a span of any length) comes later as an R-n after that round. pcrec states sets only; the kit
sees repeats itself from the sets it is passed (D157: pcrec never states runs or names a form).
1. Measured by main 2026-11-15: the REPORT window's emitted check is one inline range test per position in an
   unrolled && chain; [0-9a-f]{8} -> {24} adds ~138 chars of C and ~8 asm lines per position
   (/var/tmp/pcrec-pcrec/scratch/spanfacts/h8.c, h24.c). The kit never compares adjacent positions' sets today.
2. Frank (his words): "i am presuming in spans like the example class, kit will be able to use simd instructions to
   reduce. also, it can consider unrolling by X in the loop as an interrim between inline and loop. but that is an
   old school optimization- i'm not sure it even applies with modern cpu".
3. Frank (his words): "if the inline form causes the artifact to bust the L1/L2 cache then they might turn out
   slower". Main's note: the && chain exits at the first mismatch, so miss-heavy cells hide it; it shows on
   hit-dense / near-miss subjects and on cold or many-pattern regimes; a one-matcher hot loop flatters the inline form.
4. Frank (his words): "it might adopt start and later tactics where the first N checks are inline to not spoil
   prediction then as it gets more likely to be correct it changes to loop". Main's note: N is a tuning constant;
   the measurable behind it is the depth at which candidates die.
Kit first reading (not evaluated): a run of one class over n positions is a loop over n bytes against one set (a
SIMD range/classify block per 16/32 bytes, exact); the measurables are candidate death depth and code size vs the
inline chain; any N or unroll width is a suspect constant until measured (memory pcrec-suspect-tuning-constants).

- 2026-11-15 OWNER DIRECTION (Frank via main, for [COVER-CAP] stage 2; NOT a build go), verbatim: "we have a performance dial for pcrec. it could include some options for the kit. Also, I would default to sub span loops (excepting the measured head inline ) then measure if inline was faster than the other way around. Measure three: all inline, all loops, header inline then loops. Then the speed dial option can be always inline should it prove that is faster". Kit reading: for long exact spans the DEFAULT is loops over repeated sub-spans with a measured inline head; three forms each get a card (all inline / all loops / inline head then loops); all-inline, if measured faster, becomes a performance-dial option, not the default. Context: main's cover_cap.md rev 4.1 reads the exact stretch from the anchored DFA; the stage-2 request will ask for spans up to 4095 positions; a user-settable per-artifact span limit (shorter default) is a stage-2 item. Relates to the long-exact-span entries (1)-(4) above.

- 2026-11-15 FACT (main, from code review r9 of lane/covs1, finding EMITTED-2; docs/dev/reviews/2026-11-15-r9-covs1.md): the emitted cover form for a 32-position class span (32 digits) on a dense-near-miss subject (31 digits then a letter, repeated): instructions:u 230.7 M on the base build (DFA route) vs 1,534.8 M on the cover route, x6.65; on a plain-miss subject +14 %. Observed: after a failed check the form resumes one byte later, and the statement tells every position's set. The same form serves spans up to 24 on main today. Owner: stage 1 lands, then a night timing including this regime; it will be part of the [COVER-CAP] stage-2 request. (Kit observation, unevaluated: a near-miss regime is where a skip distance from the failing position, not one byte, would matter; logged, not proposed.)

- 2026-11-19 MEASURED (job 706, formperf, perf stat :u on Zen 4, the C3 artifacts of run fcards-zen4-1; table
  scratch/memfn/formperf/run-20261119T095049/results.md): on long one-class spans with NEAR-MISS subjects (most of the span matches,
  then the attempt fails and restarts a byte later), the cost of the inline head is BRANCH MISPREDICTION, not instruction footprint.
  hex500 near-miss, per byte: h0 (loop) 221 cyc, 3.5 branch misses; h8 240/4.5; h16 260/6.1; h32 335/9.1; h64 458/14.3; all-inline
  I 707/27.5. Op-cache hit stays 100 % for every head <= 64 (code 1.2-2.9 KB), so footprint does not separate h0 from h64: about 22
  extra cycles per extra miss, which is a mispredict's price. Footprint does bite the ALL-INLINE text at length: hex1000 I is 29.7 KB of
  code, op-cache hit 58.9 %, 1.6 L1i misses and 127 branch misses per byte, 3,587 cyc/B. Hit-dense subjects show none of it (every
  head about 2 ns/B; attempts end early). Reading: each inline position is its own conditional branch whose exit point varies per
  attempt, so the predictor misses several times per attempt; a loop concentrates that into one branch with one exit miss.
  IDEA (UNMEASURED, D77, no build): a BRANCHLESS inline block (a SWAR or vector compare of 8/16/32 positions against the class,
  one branch per block) might keep the inline head's short-span win without its per-position mispredicts; trigger = a census of
  long one-class spans on near-miss-shaped real subjects worth the work. Also relevant to any other kit form that unrolls a
  data-dependent compare chain (verify, run pre-check).

- 2026-11-19 MEASURED (job 707, spike simdhead, Frank's ask; table scratch/memfn/simdhead/run-20261119T102012/results.md; critic
  crit-simdhead: no FIX-BEFORE-READING, layout noise ~15 %, calibration vs the cards within 2 % (hex1000 near-miss -17 %)). BLOCK
  compares of the WHOLE span (no per-position branches, one overlapping tail block) beat every head/loop split by far. Near-miss ns/B,
  hex500 / hex1000: loop h0 39 / 166, scalar-h64 84 / 238, SWAR-h64 23 / 88, AVX2-h64 21 / 87, SWAR-full 11 / 57 (SIMD-off layer),
  SSE-full 4.6 / 16, AVX2-full 2.8 / 9.4, AVX-512-full 2.5 / 6.2 (info only). Hit-dense: ~2 ns/B for every head form, but the full block
  forms run 0.02-0.23. A SIMD/SWAR HEAD followed by the scalar loop tail gains only ~1.7-1.9x: the tail dominates, and the block width
  of the head barely matters. Block forms bring branch misses down to the loop's level or below. SWAR-full is unrolled (11.8 / 24.6 KB;
  hex1000 op-cache 75 %): a block LOOP (UNMEASURED) would keep the code small. The classes are general (pshufb nibble test; SWAR by
  ranges, cost linear in the ranges). One class (hex), one near-miss depth profile. D77 TRIGGER CANDIDATE for a span block form at
  both layers; NOT a build go (owner direction first; design + critic round before any build).
  -> evaluated 2026-11-20 (jobs 708 blockspan + 709 blockspace, Frank's "expand to other classes ... if it more or less always
  improves it should replace the inline form"; decision scratch/memfn/blockspan/run-20261120T010224/decision.md, rule frozen before
  data; analysis scratch/memfn/blockanalysis/report.md): DOES NOT REPLACE as frozen. Scalar swar-loop vs H64: LOSS (50 repeated; S
  WIN 117/190). SIMD avx2-loop vs H64@on: LOSS (18; S WIN 142/190). Real losses: multi-range SWAR (vowel, 5 ranges) at k<=64
  costs about as much as the inline chain; a single SWAR block vs 8 fused compares (nonl k=8); tiny absolute miss-heavy cells.
  dig/hi losses are CONFOUNDED: the harness's block arms carry a different WALK around the span (10 vs 8 ins/B, lower IPC), not
  span work. Loop vs unrolled: mostly TIE. Post-data SIMD table (window sites k 16..1000, scan sites k 24..64 -> block; else H64):
  0 LOSS, S WIN 122 (SELECTION-BIASED; needs a fresh run with the walk held fixed). Scalar: no compile-time table works (only the
  regime separates WINs from LOSSes). 709: candidate N tracks k for SWAR on hex/word, none (>64) for AVX2, small for nonl: no
  single N.
- 2026-11-20 (Frank: "consider order in the inline portion of the span test. Fail fast ... rarest to most common"). Read of today's
  emitted window text (`build/pcrec -p rx --pattern '[0-9a-f]{12}'`): it probes the LAST position first (Horspool shift sh[] on a
  non-member), then verifies positions 0..k-2 FRONT to back in one && chain, and on any failure shifts by the probe byte's sh[]
  (1 for a member), discarding WHERE it failed. Ideas: (a) one-class spans/windows: every position has the same class, so rarity
  cannot order them; POSITION can: verify BACK to front and resume past the rightmost failure (all windows covering it fail). This
  is fail-fast in near-miss (front-first re-reads up to k-1 members per one-byte shift, O(k) per byte) and never shifts less than
  today. (b) mixed windows/runs (several terms): test the rarest term first: the kit already holds the ranking (mf_pred.rank_pos/
  rank_ppm, lowest mass first); the run compares are word-wide (runcmp.c, offset order), so order matters most for per-byte set
  tests. UNMEASURED; a scalar-layer spike (H64 vs back-to-front-with-skip vs rank order, near-miss/miss/hit-dense) would test it.
  Note: it attacks the same near-miss cost the block forms fixed, at the layer (scalar) where blocks did not replace H64.
  + 2026-11-20 (Frank: "better to scan in reverse? Or last, first, last-1, second? Different strategies"). Kit judgment: for a
  one-class window the rightmost failure sets the shift, so REVERSE is the strong candidate (same checks-to-failure as front-first
  on random/miss text, much longer jump; near-miss fails in 1-2 checks). Better still: reverse + REMEMBER the known members
  between the failure and the old window end (only bytes past the old end are re-checked: each byte about once, Boyer-Moore
  bad-character specialized to one class). Alternating (last, first, last-1, ...) sits between the two; it is a control that should lose.
  Mixed windows: rarest first, ties to the rightmost (the kit's rank already breaks ties to the higher offset). Order is moot
  for hit-dense windows and for block forms. Spike arms if run: front (today), reverse+jump, reverse+jump+remember, alternating,
  rank-first (mixed only).

- 2026-11-20 (Frank: "Test the ramp up vs chunk. A max ramp may solve my streaming concerns"; job 712, rule efb4f0d7d3ab0bd5, warm counted):
  - The max ramp (R-46's ramp clipped at the current aligned chunk) beats aligned chunks wherever their reads differ (early match, find-all restarts), never loses, never asks past the chunk (stream-safe), and the clip costs nothing.
  - OPEN: no scalar method of the window removes the dense loss against the plain loop. One pass is 1.29-1.45x OFF on dense but regresses sparse cells; repeated finds are 2.2x+. Candidate: a SIMD last-occurrence scan in the window. Evaluate before any build.

- 2026-11-20 check order (Frank: "consider order in the inline portion of the span test. Fail fast"; job 711, rule 28b518b84de080aa):
  - No arm replaces front-to-back: each loses repeatably on hit-dense cells (its overhead on passing checks).
  - Reverse wins big where failures land late; the jump alone wins where they land early; alternating wins at both ends but loses mid-span; rarest-first is flat on mixed sites.
  - POST-DATA (selection-biased) idea, unevaluated: the order is a property of where failures land in the SUBJECT, so only a subject-aware choice (a measured regime fact) could pick it. Not a compile-time table.
- 2026-11-20 block-confirm (job 710, rule 6351bff3901e3955; the confirming run Frank asked for after 708): the table declared BEFORE data (window 16<=k<=1000, scan 24<=k<=64 -> the avx2-loop block span; else H64) is CONFIRMED at the SIMD-on layer: 0 LOSS, 127/144 NEW busy pick cells WIN, median 3.5x over all busy wins. Candidate for a build (design, critic round, Frank's go). The scalar layer is unchanged.
- 2026-11-21 span census (lane spancensus): kit span sites are rare in both populations: 16 of 5161 corpus patterns and 11 of 332 bench patterns have one at all, and 39 of 41 sites have k<=31. The 710 block rule routes 1 corpus pattern and 3 bench patterns. This matches Frank's expectation that SIMD beyond window finding is niche. Every SIMD row now reports its population count beside its timing.

### 2026-11-21 12:56 — [COVER-NEARMISS-SKIP]: check the last position first, verify backward (owner, via main)
Frank's words, in part (relayed by main): "search for g at last plus min width ... it starts verify span back 32, sees the g and stops".
- Main's reading: at a candidate start p, check the span's LAST position (p+k-1) first, then verify backward; on a miss at position q, the next start is q+1. This is the Boyer-Moore-style back-scan applied to a class span.
- Main's model: main docs/dev/cover_nearmiss/span_sim.py (a model, not kit code).
  - It agrees with brute force on every 16-byte text for k=3..5.
  - On [0-9a-f]{32} over "31 hex + g" repeated: 0.031 reads per byte, against 16.5 for restart-one-later and 1.0 for a forward skip. Worst seen: 1.12 per byte.
- Kit notes, unevaluated:
  - It composes with the block span: a backward block test still finds the rightmost miss.
  - The bound needs the miss position, which today's span loop does not keep.
- UNSCHEDULED, under its trigger.
- 2026-11-23 one CPU-quiet instrument (review r80 FIDELITY-6, PLAN; lane bsu6fix logged it, nothing built): the CPU-quiet control in cards.py (`QuietControl`/`RealProbe`, the port of job 710's confirm.py) is the fifth copy of one instrument (710's confirm.py, docs/design/findall_iterator/findall_iter/twin/parity.sh, docs/design/memfn/probes/rq4/rq4.py, the bench's quiet.py: pin, SMT sibling, /proc/stat busy deltas), and inside cards.py C1-C5 time without it while C6/C6c time with it. Idea: keep ONE in-tree instrument (the cards.py port: tracked, a probe seam, a DRY twin) as time_cells' default launch for every card; the bench's quiet.py stays its own (box-level pre-flight, another repo). TRIGGER: the next C1-C5 re-run.
- 2026-11-23 a timed-launch ledger (review r80 FIDELITY-7, PLAN; lane bsu6fix logged it, nothing built): the general form of the C6 record is a per-LAUNCH ledger (pass, cell, exe identity, attempt, sibling busy, nivcsw, seconds, ns/B, valid/void), appended as each launch happens, with the per-arm rows, the voids file and the quiet sample as VIEWS of it; c6decide would read the ledger alone. Unlocks: record-level pool checks beyond the exe ids bsu6fix records, re-reading the control's thresholds without re-timing, a readable partial ledger after a cap kill, one recorder for C1-C5 and C6. bsu6fix's per-launch exe ids and `pool` lines are the 90 % piece. TRIGGER: the first record re-read under a changed control threshold.

### 2026-12-09 — [PRIME-SPAN]: pcrec's DFA walks over a one-class run could call a span form (owner, via main)
- Seen at U3 step 3d-A (pcrec lane u3ba): `(?<!x{300})c+` on a subject holding a ~300-byte `x` run: the DFA's priming walk, forward counter and reverse pass each step the run one table lookup at a time (~x2.1-2.6 vs the VM). The priming table is a counter-with-reset: state = min(trailing run of `x`, 300), i.e. a backward span question the kit's span forms (span-loop / span-vector / vrun) already answer 16-32 bytes per step.
- Owner (Frank 2026-12-09): "file unscheduled with a note to the kit. I'd want to have the item look for the general case and a census." pcrec plan row [PRIME-SPAN] (deferred).
- Kit notes, unevaluated: a BACKWARD span (trailing run length, capped) is a form the kit does not have today; the forward counter is the forward twin. No kit work scheduled.
- UNSCHEDULED.

- 2026-12-10 (kit manager): `memfn/tests/run_g2_pres.sh --plants` runs past 2 h on the Linux dev box (main's arms job 200-main-winarms-l1l9 hit its cap mid-L7; the presence plants compile slowly, the job was working, not hung). The plants are independent units, so this is a memfn/tests/parpool.py candidate under the owner's standing parallelism rule (2026-11-23). Control: the parallel run's per-plant RED/GREEN lines equal the serial run's. Trigger: the next change to run_g2_pres.sh, or the next time a gate's cap is hit on it.

## 2026-12-10 — a kit-owned scan for class runs: stride-sampled blocks (the owner)
Owner, verbatim: "Were kit to handle the scan, could it search for the opening span using a similar method? So test every 16 bytes. If you're looking for 16+ span width of a class, then you'd want it to find a stretch that ended in a span. At the very least, it could quickly find a 16 byte window to start the byte search"
- Context: NEON V's scan-site loss (neon_v.md §13 item 9, F-5). pcrec's own skip loop walks one byte at a time; the V block only verifies.
- The derivation: a run of K >= 16 class bytes fully contains every 16-byte window that starts within its first K-15 positions. So testing all-in-class blocks at stride K-15 hits at least one block inside every run. For K 32 that is one 16-byte test per 17 bytes, against 17 byte tests today.
  - On a failing block, the next test goes 17 further on.
  - On a passing block, extend back to the run's start and forward to K.
  - Leftmost holds: any earlier run covers an earlier tested block.
- The lane-mask variant (any K, no stride condition): restart just past the LAST failing lane in the window [p, p+K), the class analogue of Horspool's skip.
- The scalar layer has it too: test byte p+K-1 first, and on a miss skip K. That lifts SIMD-off as well, and per D147 it raises the bar SIMD must beat.
- Relation to today: vrun (x86 w16/w32 only, RUN <= 32, offset-skip and pre-check sites) filters 16/32 candidate STARTS per block on one or two positions; it does not skip by the run's length. The \d{32} scan site in NEON's measurements is pcrec's skip loop (not delegated).
- Needs: main's DELEG decision for that scan site (its C17 manifest state), a request, a measured trigger (D77). A candidate answer to F-5 and to the scan role NEON V is expected to narrow away.

## 2026-12-15 — the kit's own memchr: no restart cost, state kept between calls (Frank)

Owner's observation (2026-12-15, after the jitloss census): "It's also restart costs which is the advantage of our
own memchr (I don't think we can go faster) plus potentially saving state between calls."
- Evidence: docs/dev/lanes/jitloss_report.md. 13 of the 34 syntax@0.2 large cells lost to pcre2-jit (bench b159)
  spend 54-76% of cycles inside glibc `__memchr_evex`, called once per candidate on a FREQUENT first byte (3.8%
  density, a candidate about every 26 bytes): each call pays the call, its alignment/setup prologue and a fresh
  block load, then returns one position. 0.44-0.87 vs JIT 0.23-0.5 cycles per byte.
- The idea: a kit-emitted, inline, RESUMABLE byte search: keep the current block's match mask (and position) across
  calls, so the next candidate costs one bit-scan on the saved mask, not a call and a reload. Raw throughput is not
  the lever (glibc is already SIMD inside; "I don't think we can go faster"): the per-call restart is.
- Scalar first (D210): a SWAR 8-bytes-per-step mask is the scalar layer; the SIMD layer keeps a 32/64-bit mask.
  Probably a density choice: on a rare byte glibc's long runs win, on a frequent byte the resumable form wins
  (the cost model's C_MEMCHR row in plan_cost.def would carry it).
- Relation: [OPT-A] (rare-byte pick, memchr2/3) attacks the same cells from the choice side; [FREESTANDING] (a
  libc-free scalar replacement) would reuse the scalar layer. First guess at impact: the 13 S-dfa cells and
  [FLIP-LOSSES] (1).
-> evaluated: 2026-12-15, lane flipspike (docs/dev/lanes/flipspike_report.md): the SCALAR resumable form is REFUTED on these populations (rare cells and controls x1.14-1.47 slower, 4 jitloss cells x1.04-1.60): it is the 8-byte SWAR mask-kept-between-calls shape the CLOSED walk-vs-V1 record already measured (docs/design/memfn/walk_vs_v1_record.md). glibc memchr stays; a SIMD-layer form is untested (D210: last lever).

## 2026-12-21 — per-position facts beside the byte frequency table (owner idea, discussed with main; DEFERRED)

- The idea (Frank, verbatim): "we currently provide kit a span of classes and bytes. we provide an overall byte freq
  table. what if we instead provided a per span position "score" that pcrec builds instead of the freq table. it
  could be the same thing as the freq table, or it could be extra data like last bytes or knowledge about the utf
  system."
- Frank, same day: "lets not act on this now but save the notes ... i don't anticipate significant improvements that
  would warrent such a change". No work until a trigger.
- Precedent: D157, the ranked position array (`rank_pos`/`rank_ppm`) for one site family.
- Main's reasoning, NOTHING MEASURED:
  - The number must stay a rate (stops per 1e6 bytes): the kit sums rates over sets and weighs them against scan cost.
  - The FIRST search gains nothing from position: memchr for a byte stops at every such byte in the text, so its
    figure is the byte's overall rate, which the table gives. The kit also prices sets it derives, so the table stays.
  - The LATER checks could gain: the kit treats positions as independent, and in UTF-8 they are not (in Thai text,
    after finding B8 the E0 before it is almost certain, so checking it rules out little; the third byte rules out much).
  - An explicit "unknown" rate would make a tie deliberate; today it rests on the TIE table's order (D215 add. 2).
  - A "prefer the last byte" bonus would be a method, not a fact (D157).
- Shape if ever built: keep the table; add an OPTIONAL per-position chance of matching given its neighbours, plus "unknown".
- Trigger: [SPAN-PICK-WINDOWMASS]'s survey (sum vs product vs byte-pair rate). Few moved picks: the table is enough.
- First guess at impact: small.

- 2026-12-26 (Frank, asked by him; main's note): a VECTOR form of the window search's byte loop for a long stop test (the scalar one is R-62), "at least for the mac". The kit has the pieces (levels_c.def: `vqtbl1q_u8`, `vqtbl2q_u8`, `_mm_shuffle_epi8`, `_mm256_shuffle_epi8`), but at this site they are not used: eight patterns tried on main (`\d{8}`, `\b(\w\w)\b`, `[A-Za-z0-9]`, ...) under `-fmemfn-simd=x86-64`, `x86-64-v3` and `armv8-a` all stamp MEMFN_FORMS "none". Opt-in only (D210); measured against R-62's scalar form, not against today's loop; pays on long runs without a stop, can lose where stops are close. TAKEN the same evening: his go, D239, R-64.

- 2026-12-29 (Frank: "Loop: even if it's eventually rejected here, I'd save it for if we find a new way to implement. The numbers looked good"; main's note): the window search as ONE loop. A pointer runs to the last place a match can begin: `for (; p < last; p++) { if (__builtin_expect(!STOP(*p), 1)) continue; if (WINDOW(p)) { found = 1; break; } }`. Finding and checking share one "go on", so gcc has no two equal steps to merge and an ordinary byte costs one jump instead of up to three.
  - Numbers, evening hints (gcc 15.2 -O2, Zen 4), `\b(\d{4})\b`, cycles a byte, today / own function / one loop: no match 3.01 / 1.01 / 1.01; prose 3.32 / 1.38 / 1.33; near misses 5.00 / 7.00 / 3.21. 120 fresh patterns of one to four compares: 120 reach one jump a byte. The quiet job: `290-loopwhy-timing`.
  - Against it, as it stands: five separate letters lose the hint (gcc folds the compares); clang 1.07 to 1.24 of today; the named step (D240) would be the whole window search; so it would sit beside the old loop as a special case.
  - What would bring it back: a spelling that replaces the old loop on both compilers, or a kit step that owns "find the next match of this window" as one unit. Evidence and code: docs/dev/lanes/loopwhy_report.md, loopwhy_evidence/ (`arms.py`); unrolled by 8 it reached 0.76 where near misses are rare (journal, 2026-12-29).
  - TIMED 2026-12-31 on 120 fresh patterns: mean 0.875 of today on natural texts, but 7.9 % of the cells over 1.10 (limit 2 %), so no row. By compares in the test: 1: 0.878; 2: 0.781; 3: 0.957 (12 instructions a byte against 9 or 10); 4: 0.895. What would bring it back: a row for 1 or 2 compares only, after the near-miss loss of the 2-compare patterns has a cause (docs/dev/lanes/r67time_result/README.md).

- 2026-12-31 (kit ruling R-3 to lane r70; CANDIDATE, untimed): the hit stream (`mf_site.hit_stream`, R-70) at the VM hat seek too. pcrec's VM hat seek (emit_dfa.c `vm_hat_find_of`) also re-asks its find after `attempt_position++`, but through a second copy of the site with the reqrun hop between them, so gcc's tail merge of the two `++` (the fault R-70 mends at DELEG_LMHIT) is not shown there. R-70 left it UNSET (its NEED names LMHIT only). Shape if built: `.stream = true` in `vm_hat_find_of`, census it (its sites only move), the same deny. Trigger: a static count (`docs/dev/lanes/r70_evidence/jumps.py`) showing two taken jumps a byte on the VM hat seek's loop under gcc -O2, then its own timed unit.

## 2027-01-01 — the window search's one loop: the stop set as one bit test at four compares (R-69 leaves it; main's ruling R-2)

- The form (R-67's `wl_bits`, walk_loop.md rev 2.2 §2.5 on `lane/memfn-r67`): where the one loop's stop set is three or
  four written compares and its members (or its non-members) lie within 64 byte values, the gcc arm tests the stop byte
  by one mask shift, `((MASK >> ((unsigned)(b - LO) & 63u)) & ((unsigned)(b - LO) <= SPAN))`, in place of the chain.
  Why it was written: gcc-16 on arm64 folds some three- and four-compare chains into a bit test with a forward jump
  (8 of 149 sites, R-67's census; r425 LOOP-12); on x86 gcc 15.2 that was never counted.
- Figures (MEASURED on R-67's night, gcc 15.2 -O2, Zen 4, docs/dev/lanes/r67time_result/README.md and cells.tsv; a
  reading after the verdict, on DIFFERENT patterns in each column, so a lead and not a result): at three compares the
  bit test 1.041 of today on natural texts, 24 of 52 cells over 1.10, against 0.897 and 0 of 68 written as compares; at
  four, the bit test 0.870 (1 of 52 cells over 1.10) against 0.915 for compares (0 of 68). The loss at three is the bit
  test's own instructions (12 a byte against 9, g0075 read), not the stop path.
- Main's reasons for leaving it out of R-69 (r69d_rulings.md R-2 item 1): it loses at three; at four the lead (0.870
  against 0.915, about 5 %) does not pay for a second row, a calibration draw, a two-population job and a landing that
  differs by outcome (D77); PR4 of walk_bound.md expected no more than "roughly even" at four. R-69 writes the chain at
  every such site.
- Trigger: a measured loss at a four-compare site (a cell of a frozen rule's run, with its D233 cause read as the
  compare chain). Then: one row, the bit test from four compares only, timed within one pattern against the chain.
- First guess at impact: small (about 5 % at four-compare sites with a 64-span stop set, 48 of R-67's 606-row census).

## 2027-01-02 — the window search's one loop at w > d sites (R-69 version 2 lands at class z only; lane r69z1, R-1)

- The form: the walk-loop gcc arm at a window whose bound lies past the candidate (w > 0, with the stop at any d <= w):
  LIM `S + (N > d ? N - d : 0)`, the stop read at `P[d]`, the window's bound `C + w < N` tested on the stop path.
  Job 114 (`docs/dev/lanes/r69btime_rule.md`, lane r69bt) judged it as class `c.wd` and it FAILED, so the row admits
  w = d = 0 sites only and that text was DELETED (D77). Its HOME is **ba9473e61** (lane/memfn-r69b, version 2's frozen
  tip): `memfn/src/window_find.c` `wf_loop_define` and `wl_stop_byte` there, the sabotage row S5993 (the stop read at
  `P[d]`) and S6075's d = 1 witness. A revival starts from that commit.
- Trigger: a new form for the w > d stop path with its D233 cause for job 114's losses read first; then its own
  population and frozen rule.

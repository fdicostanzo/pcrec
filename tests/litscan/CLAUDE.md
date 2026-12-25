# tests/litscan — [OPT-LITSCAN]'s answer-level corpus

The literal-compare kit's (`docs/design/literal_scan/compare_stack.md`) `.rxt` net. Run by
the harness like every other corpus directory, each block on the route it is
written for: the default route unless the block says `engine vm`. (This
paragraph said "both engines" until 2026-10-03; the harness has never run a
block twice, and S4's sabotage S444 measured the consequence — a run compare
that accepts too much is invisible on a DFA artifact, which re-verifies every
candidate, so the S4 L-sweep carries a forced-VM copy of each run.)

## Files

- **litrun.rxt** — S2a (`docs/design/patfacts/design.md` §8.2): the VM's EXACT
  literal run as one constant-length `memcmp` (`pcrec_lit_run`,
  `src/core/cpset.c`; `docs/spec/tuning.md` §2.31). The shapes the mechanism
  must get right: a run ending exactly at the subject's end and one byte
  short of it (P8's `pos + L <= n`), bytes the emitted C string literal must
  escape (quote, backslash, `?`, NUL, control and high bytes, an octal escape
  before a digit), a run beside a capture, a choice point, a star, a repeat
  and a lookahead, and the island's single-child chains. **[OPT-LITSCAN F5,
  D127, 2026-09-28]** the floor moved from two bytes to three, so `ab` now
  demonstrates the declined byte-chain form and `abc` is the new shortest
  compare witness; the run-before-a-choice-point block widened from
  `xy(a|ab)c` to `xyz(a|ab)c` for the same reason. `xyz(a|ab)c` is also
  `tests/codegen/run_ir_listing.sh`'s witness for sabotage S305; the blocks
  that put a non-literal element after a run are S304's detector.
  **[OPT-LITSCAN] S4 C1 (2026-10-03, abi 58)** adds THE L-SWEEP: for every
  run length 3..20, 31 and 32, the run alone (default route and forced VM)
  and behind `[0-9]+` (the run pre-check), each with every byte position
  flipped once, the run one byte short at the end, and an embedded match.
  The run compare (`memfn/src/runcmp.c` since [MEMFN] M1b, before it `src/gen/runcmp.c`; `docs/spec/tuning.md` §2.38) writes
  two overlapping words at L in {3, 5-7, 9-15} and a `memcmp` elsewhere, so
  the sweep crosses every row boundary; a flip inside the overlap region must
  fail both words. Detector of S443/S444/S445.
- **gen_litrun.py** — writes `litrun.rxt`; every expectation comes from
  python3 `re`, never by hand. Edit the case list there, not the `.rxt`.
- **reqcube.rxt** — [OPT-LITSCAN] S4 C3 (lane c3build, 2026-10-03, abi 59;
  `docs/design/literal_scan/litscan_s4.md` §5.1): THE CASELESS NECESSARY RUN's answers,
  every block on the default route AND under `engine vm`. The design's
  planned cells: the alternation cube hull in both branch orders, head and
  tail; the exact-branch hull (`frank|fred`, `a[bc]de`); the kept
  exact-stretch pins; REQ_BYTE's exact-member rule (`(?i:select)\d+x`); the
  pair arm's re-search bound, its dispatch (LOWERCASE subjects — an
  uppercase one cannot see a scan of T alone) and its guard (subjects of
  length 0..7); the K66 site's whole run; a min-0 repeat between two caseless
  runs; and the S2b give-up witness (`budget steps=10000`, encoding byte and
  utf8, its `gu steps` controls); and ([K82], lane k82fix, 2026-10-04) the
  S2c witness `(x?)([a-z]+)+S.(?i:s)qz\1` (`.`, not `\d`, since the [RUN-POS-SET] flip made `\d` a run position), S2b's shape with 'S' commoner
  than the run's exact scan byte so no `set-leads` lead tests it and K65's
  rest alone does (S2b's 'S' now LEADS its run, so S452 re-aimed here). One
  `# pcre2-only` block: the review's
  exact L = 30 S2b witness, a python TIME exclusion, its 10.46 probe recorded
  in the header (NOMATCH at L 16/18, MATCHLIMIT at 30; pcrec NOMATCH by K65).
  Detector of S446-S452, S454, S456.
- **handoff.rxt** — [K82] (B), THE HANDOFF (lane k82hbuild, 2026-10-05, abi
  61; `docs/design/literal_scan/litscan_k82h.md` §4.2 item 2, `docs/spec/tuning.md`
  §2.41): cells at EVERY character-boundary start position, each block on the
  default route and under `engine vm` (no DFA scan: the no-handoff control
  until [REQRUN-VM], whose attempt-loop handoff runs these cells too).
  The maximum offset on all three routes (the unanchored scan's reverse pass
  is bounded by `search_from`, so a short K or a missing clamp shows only on
  the attempt and hybrid routes), two occurrences (the gate's
  leftmost-occurrence contract), a decoy, multibyte width (`(?i)straße`'s
  U+017F), ill-formed text before the window (4-6 stray continuation bytes),
  seeded starts, `\G` on the attempt route and on the hybrid, `\K`, find-all
  counts and two unbounded controls. Detector of S463, S464, S465, S466,
  S468, S469, S470. R4c (lane r4cchecks, 2026-10-06) added three blocks for
  the VM HYBRID route's handoff, `(ab)c?userpass` (`RX_REQ_HANDOFF "3"`),
  `(x)?userz` (`"1"`) and `(?i)(cat)s?dog` (`"0"`, through the offset-skip
  PAIR arm), each on both routes; the reach floor
  `tests/memfn/run_handoff_reach.sh` requires their artifacts to carry the
  route. [REQ-HANDOFF-L1] (lane rlhbuild, 2026-10-11, abi 75) added the
  BYTE-LANDMARK blocks whose forward scan re-enters the handoff at each
  restart (NEXT's `handoff` row): the movers' shapes (ipv6-shaped, the
  loglines ipv6 and ipv4 patterns, dotted4), `a.?b`, the wider-branch
  `(?:ab|c):`, a seeded `\b\d{1,3}\.\d` (with `1.x 1234.5 1.2`, where a
  dropped reseed answers NOMATCH), utf8 `.{1,3}:` on well- and ill-formed
  text, the K admission's admitted/declined witnesses `[a-y]\d{0,100}:` /
  `[a-y]\d{0,150}:`, and Frank's hostile cell `a.{1,50000}z` over z-dense
  text. Detector of S805, S808, S809, S813, S814.
- **handoff_vm.rxt** — [REQRUN-VM] (lane reqvm1, 2026-10-27;
  `docs/spec/tuning.md` §2.41¶8b-¶9a): THE HANDOFF ON THE VM ROUTES, cells at
  every character-boundary start position. `engine vm` blocks: the VM attempt
  loop with no DFA scan hands off to the WHOLE run's first hit less K and
  re-enters it after each failed attempt (`handoff-attempts`), or the entry
  only (`handoff-attempts-entry`, `x{2,5}(?i:cat)`). The give-up witness
  `(a|aa){0,10}cxyz` (`budget steps=3000`; its deny-arm give-ups are
  run_axes.sh's GIVEUP1 entries for `-fno-req-handoff`, `-fno-req-byte`,
  `-fno-req-run`), `\G` before the run, a lookbehind, utf8 round-up and
  ill-formed text, caseless K in bytes, `\K`, the unbounded-K stop past the
  run's last occurrence (`handoff-attempts-unbounded`, [REQ-PAST-LAST], its own
  give-up witness `(a|aa|b)+cxyz`), the declines, bench subst case
  7's pattern; default-route blocks for the VM HYBRID's prefilter re-entry
  (bench subst case 2's pattern). Detector of S1700, S1702, S1703, S1955; the
  admission's pins are tests/memfn/run_handoff_reach.sh's (S1701, S1704-S1707,
  S1956, S1957).
- **gen_handoff_vm.py** — writes `handoff_vm.rxt` with `gen_handoff.py`'s
  oracles and writer, imported; `--check-pcrec BIN` runs the result.
- **gen_handoff.py** — writes `handoff.rxt`: a byte block's cells from
  python3 `re` AND libpcre2 (the borrowed ctypes binding; the two must agree),
  a utf8 block's (and a byte block python cannot compile) from libpcre2 under
  PCRE2_UTF | PCRE2_MATCH_INVALID_UTF alone, written `# pcre2-only`.
  `--check-pcrec BIN` runs the result through the harness with BIN.
- **spanarms.rxt** — span arms unit E1 (lane sae1, 2026-11-09;
  `docs/design/span_arms.md` §4, T2 row 1): a repeat of a width-0 body is
  the necessary run's unit, so the run joins across `(?:\b)*`, `(?:^)*`,
  `(?:)*`, `(?:$)?`, `(?:(?=a))*`, `(?:\B){3}`. Hand-written, every cell
  libpcre2 10.46's (`tests/lib/p2probe.c`); each block on both routes. W-R4
  and S-g are sabotage S1906's and S1905's detectors. Unit E2 (lane sae2,
  T3 E-4/E-5): the run joins across `\b`, `\B`, `$`, `^`, `\G`, `\K`,
  `\A`, `\z` and lookarounds of both lowerings; S-L, W-E3 and S-g (E2's
  site) detect S1925, S1926, S1927. Unit R1 (lane sar1, [REPEAT-RUN]) adds
  the power arm's: a repeat of a consuming body is its copies
  (`xy(?:ab){2}zw` states `xyababzw`); W-R1/W-R2/W-R3/W-R6 detect
  S1915/S1916/S1917/S1919. Unit L1 (lane l1feat) adds the lookaround item's
  witnesses. Unit L3 (lanes l3feat/l3feat2, BACK: a run that begins inside a
  lookbehind, K < 0) adds W-L1/3/10/13..19, W-T3a, utf8, bench 258/333 and
  W-D2 blocks at every start position on both routes, generated with
  `gen_handoff.py`'s libpcre2 oracle (python3 `re` cross-check on byte
  blocks); detector of S3405-S3412 (W-L17 is the forward re-entry decline's).
- **gen_reqcube.py** — writes `reqcube.rxt` from python3 `re`; edit the case
  list there.
- **presence_deny.rxt** — [MEMFN] R17-b' B3b (lane b3bfix, 2026-10-18;
  b3brev finding 2): the presence pre-check's parts AFTER the landmark on
  handoff routes, which the kit's `--memfn=no-fd-pres-pick` (P9) lays out
  where B3b removed `req_site_define`'s guard. Witnesses of the soundness
  argument in that function's header: a set member below the re-entry's scan
  position (`a.?b` with decoy landmarks), below the REPORTED start (`\K`),
  lookbehind bytes below the attempt, whole-run and rest members after a run
  window, utf8; and `a.{1,5}z`, the population of emit_sweep's
  DIFFER_PINS manifest for the `--memfn=no-fd-pres-pick` arms (pinfix: the
  pattern occurred in no .rxt, so the pin found no population). Runs at the
  default route in the corpus;
  `tests/memfn/run_presence.sh` [deny-answers] runs it under each of the
  three new denies.
- **gen_presence_deny.py** — writes `presence_deny.rxt` with
  `gen_handoff.py`'s own oracle helpers (python3 `re` AND libpcre2 for a byte
  block, libpcre2 alone for utf8 or `\K`); `--check-pcrec BIN` runs the
  result under the default and each deny.
- **d27/** — Part D's SPEC-FIRST witnesses (lane s2d27, D27-blinded author;
  landed by lane s2d27land, 2026-11-14; `docs/design/memfn/part_d.md` §5.1.1;
  author's report `docs/dev/lanes/s2d27_report.md`): five `partd_*.rxt` files
  (`decline`, `deny_stretch`, `dominated`, `r_by_role`, `required`; 26 blocks,
  143 cases), written from the contract by an author denied `src/` and
  `tests/`. Every expectation is python3 `re`-derived except the one
  `oracle none` block in `partd_required.rxt` (python backtracks
  exponentially; its no-match is derived, reason on the line). Never adjust
  an expectation to pcrec: a disagreement is a finding. The design's
  `(a|bc)[a-z]{8}.q` became `(a|bc|de)` / `(a|bd)` since {a,c} is now a cube.
- **gates.rxt** / **gates.gen.py** — [K192] the re-entered handoff's kept gates: answers, mid-subject starts, find-all.
- **rev_floor.rxt** / **rev_floor.gen.py** — the reverse pass's floor (tuning.md §2.62): answers where a wrong floor is wrong.
- **gate_growth.py** — [K192] their cost: counted loads at n/2n/4n; `back` cells: bytes read backwards by the reverse pass, with its floor (tuning.md §2.62) and without (run by `make test-memfn-reach`; `--fuzz N SEED` opt-in).
- **lone_byte.py** — the needed byte's early test (tuning.md §2.59): counted loads as emitted and under `--memfn=no-lone-byte`, and the emitted tests by hand (run by `make test-memfn-reach`).
- **needed_level.py** — K249: a search on a text without the needed byte answers without walking it, where the scan looks for another byte (tuning.md §2.29): basic blocks a byte at n, 2n, 4n, and the stamps by hand (same runner; sabotages S5304, S5307).
- **pair_price.py** — a search priced in cycles (tuning.md §2.60): each place that prices a position, as emitted and under `--memfn=no-pair-price`, and counted loads (run by `make test-memfn-reach`).
- **text_first.py** — the order of a window search's tests at a hit, as emitted and under `--memfn=no-text-first` (tuning.md §2.61; same runner).

Maintenance: update this file when files are added/removed or change roles.

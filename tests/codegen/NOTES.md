
## [FINDALL-NEXT] lane iterland: additions carried from lane/itertri (verbatim)

  - **[FINDALL-NEXT] I4: THE ITERATOR ARM** (findall_iter_i2.md §5.2). Each
    rung's artifact is also linked with `tests/findall/iter_drv.c` over the
    witness's subjects: the generic info loops, `_next_n` and `_next` against each other
    and `_next` against libpcre2's global loop. Rung identity is not its
    expectation (the iterator answers PCRE2's iteration, which the find-all
    loop does not claim). SKIPS that arm loudly without libpcre2.
## [FINDALL-NEXT] I1 (lane i1build, 2026-10-21, abi 83)

- **run_residual_twins.sh** — IC1, the residual twins (findall_iter.md §2.4):
  each exported residual entry is a forwarder to a static `<prefix>__<name>`
  and every call inside the artifact reaches the twin, read off a -O2 -fPIC
  OBJECT (`nm` pairs a global `<p>_X` with a local `<p>__X`; a PLT32/PC32
  relocation against the global is a miss). Seven artifacts (the iterator,
  the subject check, variables, both engines, a compound shell), a PLANT
  (one twin call respelled to the exported name must read as a miss) and a
  population floor of (artifact, residual) pairs. In `make test-codegen`.

## Moved from CLAUDE.md (lane p1build, 2026-10-29, size limit)

- `run_prechecks.sh` §5 `<PREFIX>_REQ_WHY` ([OPT-PRECHECK-ADMIT], 2026-09-23, abi 30 -> 31): the ADMISSION of §3's and §4's pre-checks, ruled by Frank as G1 + G2 (G3 dropped on x86_64 measurement); neither decline is answer-detectable, so this file is where they are defended.

- run_residual_twins.sh (moved from CLAUDE.md, 2026-10-30): the premul table also has an iterator arm.

## `run_scan_edge_census.sh` sections (7)-(8) (moved from CLAUDE.md for size, 2026-11-06)

Since [SCANEDGE-SET] also section (7) (every edge's run-test bytes vs the head's transition row, via **scan_set_check.py**, a coprocess on the corpus sweep) and section (8) (set witnesses per machine, the one-class control's text pin, two negative controls).

**[K224] the state-write rule (lane revend, 2026-12-23).** The same coprocess reads every corpus artifact with a table walk, edge or not, and holds each write of a walk's state INSIDE its loop to one rule: a constant is not the dead cell; anything else meets an `is_dead` test before the state is read again, or comes from a seed table with no dead cell. It is an artifact check because the emitter has no one place all writers pass (each spells its own statement), and because a writer added later is held to it unnamed. The entry's write is outside the loop and is K176's. Plants: S5151 (the scan edge's constant), S5152 (the phase switch's twin).

## run_skip_pins.sh (r72 CHECKS-1, lane bsu1fix, 2026-11-21)
Two CLI compiles (`[0-9a-f]{17}` D-hors, `ab[0-9]{26}` stop), literal spelling counts of the probed/stopped position in the candidate test. Plants V1/V2 of review r72 (hors_skip / stop_skip returning -1) moved bytes and were caught by NO existing suite (.rxt corpus, test-memfn-forms/-rows/-finder/-d27frame, test-codegen); S3500 and S3501 are those plants.

## run_n1_budget.sh §8-§9 and raise_only_lib.c (lane u3s3fix, r197 F1/F1b)

§8: a raise of 2^63 or more SATURATES (one arm per pre-existing `long long`
reader: the auto budget, the K7 cap, the NFA ceiling) and the CLI refuses a
number past 2^64 - 1 (ERANGE). §9: `raise_only_lib.c`, linked against
libpcrec.a, sets each of the eight raise-only `pcrec_options` members (its OWN
member table, never src/core/raise_only.def) to built-in - 1 (refused by
`pcrec_compile`, the message naming the member), the built-in, 0 and
2^64 - 1 (compile); the built-ins come from `--list-limits`.

## `card_plt_self.sh` ([CHECKERS] U3 step 3d-C, lane u3bc, 2026-12-09)

Opt-in (not `make test`, not CI): compiles every distinct corpus block x
{default, `-fno-long-lookaround-dfa`} x {byte, `-e utf8`} (the second arm was
the test-only lever `--harness=product` until U3 step 4c) `-O2 -fPIC -shared` and
FAILS on any `call`/`jmp` to `<sym@plt>` with `sym` defined by the same
object. Named floor: seven witnesses (filter, anchored, rev-end tie, compound,
VM default, VM FORWARD with a callout, utf8), each required to build, define
its twin and read 0. `--witnesses-only` runs the floor alone. Main at
83a7ffa70 reads 4-8 edges per witness (all seven FAIL); the twin tree reads 0.
`run_residual_twins.sh` reads matcher twins too (a PLT32 relocation against ANY
symbol the object defines globally, not a pairing with a surviving local twin:
gcc drops a twin only its forwarder calls, r204 CHECK-3), which is why S4453
and S1304 ride its mech arm `twins`.
`--emit-main` is outside the card's population on purpose (r204 EMITTED-1): the
`main` it writes calls `<prefix>_search` by its exported name, a program entry
never linked `-shared` (entries.c `entry_twins`), so its one PLT edge is no
self-call that matters. A cell pcrec compiled and the C compiler refused
(`build-failed`) FAILS the card, named by id (r204 CHECK-2).

### The static-arm cost record of 3d-C (r204 LANDING-2, 2026-12-09)

The design accepted, read once, the cost of the forwarder: one unconditional
direct `jmp` per exported entry call from OUTSIDE the artifact (a static or
non-PIC link; inside the artifact every call is direct). Recorded from review
r204's counters (`perf stat -e instructions:u`, ONE run per cell, N=200000
driver loop, `-O2`; instructions only, NOT time, so the PLT hop's latency
saving is invisible here and the design's x0.70/x0.80 time figures remain the
bench's to re-read at step 4). Delta = (3d-C tip - base 83a7ffa70), per call:

| pattern (arm) | rx_search | rx_match | find-all (rx_next loop) |
|---|---|---|---|
| abc (static, non-PIC) | +5 | 0 | +2 |
| abc (-fPIC .so) | +1 | +1 | -9 |
| (?=a)abc product (static) | -3 | +1 | n/a |
| (?=a)abc product (.so) | +1 | +1 | n/a |
| a(?C14)b VM forward (static) | +3 | -1 | +6 |
| a(?C14)b VM forward (.so) | -1 | -1 | +2 |
| a(b|c)+c VM (static) | 0 | 0 | n/a |
| a(b|c)+c VM (.so) | +7 | 0 | n/a |

Disassembly (static, filter): `rx_search: endbr64; jmp rx__search`, so the
forwarder is the promised `jmp`; the sporadic +3..+7 cells are inlining and
layout shifts, not the hop. A record, not a gate.

## run_opt_werror.sh + opt_werror_sweep.py (K185, lane k185, 2026-12-10)

`run_opt_werror.sh` (in `make test-codegen`) compiles the witnesses in
`manifests/opt_werror_witnesses.txt` under four arms (byte, utf8, and both under
`-fno-long-lookaround-dfa`; the test-only lever's until U3 step 4c) at gcc `-O2` and `-O3` with `-Wall
-Wextra -Werror`; the harness builds every matcher at -O1, where gcc's value
ranges do not follow the paths that K185's `-Warray-bounds` came from. Each
witness must still reach the seeded scan-edge entry (a seed table plus the
`... goto <m>_scan_edge;   // seeded straight ...` line, either spelling), or the
row fails. `opt_werror_sweep.py` with no `--patterns-file` is the whole-corpus
population instrument (distinct `.rxt` patterns, each distinct artifact compiled
once per level); queue it, it is far above the 50-compile sweep cap. Red on the
unfixed tree: `PCREC_HARNESS=<pre-K185 pcrec-harness> bash
tests/codegen/run_opt_werror.sh` (docs/dev/lanes/k185_report.md).

## run_case_spelling_identity.sh (moved from CLAUDE.md for size, 2026-12-10)

[CASESPELL] (2026-10-23): patterns differing ONLY in the letter case of their caseless text emit the same matcher (declared spelling groups, dfa/vm x byte/utf8; emitted C identical after a count-checked pattern-echo mask).

## run_size_term.sh, the early size stop (K151; lane earlyrefuse2, r274, 2026-12-21)

§3c: an attempt stopped by a size limit (bytes or VM nodes) has a reason and its declared capacity but no sizes; the cells hold the ladder to that. §3d (K207): counts of 2 to 7 have no counter loop at K=8, so their ladder runs only after every drop row failed; one witness per refusal a smaller factor answers, each also read at `--unroll=8` first so a witness that stopped reaching its limit is a red, and the advice cells run every option a refusal names. §3c, §10b: a drop row restarts the unroll ladder, so it must be asked after an attempt that was stopped early. The code limit of each cell is read from two refusals (the K=1 size with and without the row's bytes), so it follows the emitted text. §10c: the refusal by the pattern's own text, at each limit and one byte over. §11: a build with `-DPCREC_SIZE_FLOOR_CHECK` never stops early and holds the early bound and the early handoff answer against every attempt it finishes, over the whole corpus; `-fcomments` in the byte pass is what makes a bound that counts comments (S4790) go over.

## one_pass_caret_check.py ([ENG-ABS-CARET] U-A3, lane caretua3, 2026-12-26)

Section (g) of `run_fallback_table.sh`; what it checks is in docs/testing.md. The answers in `one_pass_caret_cells.tsv` are libpcre2's, written by `--record`, never by pcrec. An `answers` pattern `-fno-one-pass-caret` does not move is a failure: a witness that stopped moving tests the attempt scan. The byte counts need the switch too: `needed_level.py`'s `emit` takes the compiler as a list of words. Two sabotage rows had no witness at first: S5542 (as first written nothing could see it, so it was replaced) and S5552, whose witness is 200 counted captures, a small machine with a VM program that fits only at a smaller unroll factor.

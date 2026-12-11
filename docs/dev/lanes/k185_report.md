# k185 — K185: gcc -O2/-O3 -Werror fails on lever artifacts (lane k185, 2026-12-10)

Branch `lane/k185`, based on 537d1af22 (U3 3d-B's tip, which lands first).

## Summary

- FIXED at the class (commit b8e566f6d). The seeded scan-edge entry emitted
  `if (<m>_is_stop(s) && !<m>_is_dead(s)) goto <m>_scan_edge;`. Its
  fall-through arm contains `s == 65535` (the dead sentinel is above the stop
  floor), and that arm runs into the loop-top `<m>_accepts(<m>_is_accepting, s)`,
  i.e. `accepting[65535]`. gcc -O2/-O3 follow that path and refuse the artifact
  under `-Werror=array-bounds`. The conjunct is now gone: the state cannot be
  dead at that line, so `is_stop(s)` alone is exact.
- Run-reachable? No. A form whose entry can be dead leaves first through
  its K176 dead statement (`f->dead`, emitted just above). A form whose entry
  cannot be dead never holds the sentinel; premultiplied tables refuse a dead
  seed by construction (`dfa_premul`). So the emitted program built a path to
  the sentinel that no run takes, and gcc rightly could not prove it dead.
- No answer moves and no interface moves. This is program text only, so `abi`
  stays 115 (D207: the brief's "abi event" predates D207, 2026-12-09; match_api.md
  §6¶18 says a program-only change re-pins (B) and leaves `abi` alone). Identity
  gate (B) is self-pinned to b8e566f6d.
- New per-PR check: `tests/codegen/run_opt_werror.sh`, in `make test-codegen`.
  It compiles the witnesses under 4 arms at -O2 and -O3. It is RED on the
  unfixed binary and GREEN on the fix (runs below). It takes about 1 s.
- Population instrument: `tests/codegen/opt_werror_sweep.py`, the whole corpus
  under 4 arms at -O2/-O3. The full runs were queued (unfixed binary vs fixed
  binary). Their numbers are OWED (STATE AT HANDOFF).

## Repro

On the unfixed tree (537d1af22, binary snapshot
`$PCREC_TMPDIR/scratch/k185/harness.unfixed`), reproduced on this lane:

    build/pcrec-harness --harness=product --engine=dfa -p rx --features lookaround -o k.c --pattern '(?<=ab)c+'
    gcc -O2 -Wall -Wextra -Werror -c k.c   # error: array subscript 65535 is outside array bounds of 'const unsigned char[16]'
    gcc -O1 / -Os ...                      # clean
    gcc -O3 ...                            # fails the same way

`run_opt_werror.sh` on the three K-entry witnesses with the UNFIXED binary
(`PCREC_HARNESS=$PCREC_TMPDIR/scratch/k185/harness.unfixed bash tests/codegen/run_opt_werror.sh`)
gives:

    # arm byte: emitted 3, refused 0, -O2 failed 0, -O3 failed 0
    # arm utf8: emitted 3, refused 0, -O2 failed 0, -O3 failed 0
    # arm product-byte: emitted 3, refused 0, -O2 failed 3, -O3 failed 3
    # arm product-utf8: emitted 3, refused 0, -O2 failed 2, -O3 failed 2
    FAIL: an artifact fails -O2/-O3 -Werror (FAIL lines above)

`(?<=(?s).{3})x` compiles clean under product-utf8, so that arm counts 2, not 3.
On the fixed build the same script prints 0 failures on every arm,
`opt-werror: 4 passed, 0 failed`.

A hand edit of the unfixed `k.c` shows the cause is that one conjunct.
Deleting only `&& !rx_forward_is_dead(forward_state)` from the entry line
makes -O2 and -O3 compile clean.

## Diagnosis

The emitted search (`(?<=ab)c+`, product-byte, unfixed):

    rx_forward_state forward_state = handoff_position ? rx_forward_primed_seed_state[...] : 0;
    if (rx_forward_is_stop(forward_state) && !rx_forward_is_dead(forward_state)) goto rx_forward_scan_edge;
    for (;;) {
        if (rx_forward_accepts(rx_forward_is_accepting, forward_state)) last_accept_position = scan_position;   // line 204: the warning

The seed table here is `{0,0,0,0,4,4,4,4,8,8,8,8}`, with no dead cell. gcc does
not know the loaded value, but the test hands it a constant on one arm:
`is_stop` is true for 65535, and `!is_dead` is false for it, so the
fall-through arm includes `forward_state == 65535`. The next statement indexes
the 16-cell accept table with it.

Why does only the lever show it? The entry test is emitted only where
`seedhead` holds: a seed table or entry set exists, and some seed can land on a
scan-edge head. Primed product machines are where seeds land on heads often.
The K-entry fix shape guessed that the entry lacked a dead guard. It has one:
`emit_scan_loop` already emits `if (is_dead) <dead statement>` wherever the
entry can be dead (K176), and refuses a form that can be entered dead without
such a statement. What was wrong was the SPELLING of a dead test that never
leaves.

## Class and siblings

**Class:** an emitted dead test whose true arm does not leave the walk. The
house rule is the dead-sentinel rule in emit_dfa.c (PREMUL_DEAD's comment and
the K176 entry paragraph). A consumer tests `is_dead` and LEAVES, either with
`break` or with the direction's dead statement, so the sentinel never reaches a
table read. A `!is_dead` used as a conjunct inverts that. The sentinel becomes
the value on the path that continues, and every table read downstream is
exposed to the compiler's value ranges.

**Siblings (grep):** `grep -n '_is_dead(' src/gen/*.c memfn/src/*.c` finds 7
lines. 2 are the accessor definitions (6611 premul, 6664 indexed). The other 5
are emitted tests:

| site | emitted text | leaves? |
|---|---|---|
| `emit_resolve_switch` (7396) | `if (is_dead(s)) break;` after the twin switch | yes |
| `emit_scan_loop` K176 entry (14935) | `if (is_dead(s)) <f->dead>` (`return 0;` / `return -1;` / the caller's `break;` / `continue;`) | yes |
| `emit_scan_loop` seeded entry (was 14958) | `if (is_stop(s) && !is_dead(s)) goto edge;` | **NO: the fall-through arm holds the sentinel** (fixed) |
| `emit_scan_loop`, no-edge loop (15011) | `if (is_dead(s)) break;` | yes |
| `emit_scan_loop`, edge loop (15042) | `if (is_dead(s)) break;` | yes |

The one other sentinel compare is `view_live` (6626, `view[row] != 65535`). It
tests a VIEW cell, not the state, and its true arm writes a live state
(`view_take`). Not the class. `memfn/src` emits no dead test. Result: 6 sites,
1 non-leaving, and that one is fixed.

**Related audit (seed writes after entry):** the mid-walk RESEED
(`pf_emit_ofs_reseed`, 3 callers) writes a seed cell with no dead test. It is
safe today: on the premultiplied form a dead seed is refused, and no primed or
seeded corpus table measured so far holds a dead cell. A census of
dead-enterable machines that also reseed was queued (`k185-reseed`, OWED). If
it finds any, that is the next instance of the class: an indexed-form reseed of
`-1` followed by a step or the `reseed_cell_accepts` replay. It would then need
the same rule at the reseed (test once after the write and leave).

## Fix

- `src/gen/emit_dfa.c` `emit_scan_loop`: the seeded entry is now
  `if (<m>_is_stop(s)) goto <m>_scan_edge;`. The comment states the invariant
  (no dead state at that line: the K176 statement above leaves, or the entry
  cannot be dead) and the rule (an emitted dead test leaves).
- Re-anchored on the changed text: `tests/mech/sabotages/S227_scan_edge_entry_s0_only.sh`
  (SAB_BEFORE, the reach grep, DESC; the plant is unchanged; the reach probe
  was re-run and prints `REACH-SEEDED-HEAD-ENTRY-PRESENT`), and
  `tests/codegen/run_scan_edge_census.sh` (2): 30 passed, 0 failed, 11
  manifest rows. `scripts/m6read_check_sab_anchors.py`: all anchors resolve.
- `abi`: unchanged (115), per D207, because this is program text. Identity
  gate (B) FILEPIN is self-pinned to b8e566f6d. The manager re-pins it to the
  landing merge.
- Check: `tests/codegen/run_opt_werror.sh` + `opt_werror_sweep.py` + 
  `tests/codegen/manifests/opt_werror_witnesses.txt`, wired into `make
  test-codegen`. The san list gets an OWN-TIER exclusion. Docs: tests/codegen
  CLAUDE.md and NOTES.md (CLAUDE.md was trimmed to stay under 12 KB).
- BUG ROWS (D203 add. 1): no answer was wrong, so there are no `.rxt` rows.
  The witnesses are the manifest, and the generator is the committed sweep
  script.
- Default-stream movers: every artifact (default or lever, byte or utf8) whose
  machine has a seed table and a seed that can be a scan-edge head loses
  ` && !rx_<m>_is_dead(<m>_state)` on one line. Per S227 and the census, these
  are the `\b\w+\b` family and seeded reverse machines such as `foo\B` under
  `-fno-start-width`. The mover census (unfixed vs fixed, 4 arms) is OWED. Its
  expected shape is exactly that one-line diff and nothing else.

## STATE AT HANDOFF

- Commits: b8e566f6d (fix + sweep), then WIP check/re-anchor commits, the
  K entry, and this report (tip in the handback).
- OWED (queued, `scripts/boxqueue state KEY`; outputs under
  `$PCREC_TMPDIR/scratch/k185/`):
  - `k185-o2pop-unfixed`: population on the unfixed binary, whole corpus x 4
    arms x -O2/-O3 → `pop-unfixed.txt` (`# arm ...` tally lines, `FAIL` rows).
    Expected: the product arms carry the 15 (byte) plus the utf8 failures.
    Re-derive the count; do not assume it. Default arms are expected 0.
  - `k185-o2pop-fixed`: the same on the fixed binary → `pop-fixed.txt`. STRICT:
    any FAIL makes it red. A red names a second class; read its FAIL rows.
  - `k185-movers`: emitted-byte movers, unfixed vs fixed, 4 arms →
    `movers.txt` (`MOVER` rows and `SHAPE` lines). Expected: one shape, the
    entry line.
  - `k185-reseed`: the reseed-after-dead-entry sibling census → `reseed.txt`.
    Expected: 0 `RESEED-AFTER-DEADABLE` rows outside reverse twin-switch noise.
  - `main-k185-test`: make test via perfrun. It waits on `k185-o2pop-fixed`
    and inside the hours guard (01:00-18:40). Verdict: `scripts/verdict` on its
    `job.log.make`.
- The resumer: copy the four tallies into this report. Add any extra red
  shapes from `pop-unfixed.txt` to the witness manifest (one per shape),
  re-run `run_opt_werror.sh` on both binaries, and commit.
- Not done: no mech row for `run_opt_werror.sh` (no S-id range in the brief).
  A natural plant re-adds the conjunct. The checkers.md "Step 4 PRECONDITION"
  line stays for the manager to lift.

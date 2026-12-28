# Lane refloop: loops K265's fix declined without need (review r403 F3)

## Summary

A loop whose body holds a reference no longer makes the groups in it "vary". Such a loop is never made possessive, so it is never
the loop that keeps all it took. No wrong answer was found; the proof holds and stands at the rule (`PossCap.varies`, src/opt/possessify.c).

- **What comes back.** Marked loops of all loops, `--engine=vm --emit-ir`:

  | pattern | before | after |
  |---|---|---|
  | `(?:\s+(\w+)=(["']?)\w+\2)*` | 2/5 | 3/5 |
  | the same with `+>` | 2/5 | 3/5 |
  | `<(\w+)(?:\s+(\w+)=(["']?)[^\s"'>]+\3)*\s*>` | 4/7 | 5/7 |
  | `(?:,(["']?)[^,"']*\1)*` | 0/3 | 1/3 |
  | `(\w+)(?:,(-?)\d+\2)*` | 2/4 | 3/4 |
  | `(?>(["']?))\w+\1` | 1/2 | 1/2 |
  | `(?:"(\w*)"\s*)+\1` | 1/3 | 1/3 |
  | `(?:(k?)b+\1)+` and the same with `c\1` after it | 0/3 | 0/3 |

  The last three rows cannot gain: a cut around the group, a group set by the loop itself, and a `b+` that the next pass can follow with `b`.
- **Corpus.** Of 8,344 (pattern, encoding) pairs in the tree's `.rxt` files, 7,686 compile and **4 change** (both routes, so 8 artifacts), one loop each.
  All 4 are r403's own patterns in `refempty.rxt` (rows 1, 3, 4, 5 of the table); no other corpus pattern gets a loop back. The bench's `.rxt` files: 317 pairs, 298 compile, 0 change.
- **Compile cost**, user time, middle of 5 (box in use):

  | shape | n | before | after |
  |---|---|---|---|
  | r404 F1, `(?J)(?:` n x `(?<n>a)` n x `\k<n>` `){0}b+c` | 4,000 | 31 ms | 31 ms |
  | | 8,000 | 63 ms | 63 ms |
  | n x `(?:c(k?)b+\1)*` | 4,000 | 76 ms | 76 ms |
  | | 8,000 | 155 ms | 155 ms |
  | 200 nested loops, n references in the innermost | 4,000 | 10 ms | 9 ms |
  | | 8,000 | 19 ms | 19 ms |

## Decisions

- **Form.** `cap_index` already walks the tree twice. Its first walk counts the references it meets; a loop over whose body the count moved is
  remembered, and the second walk does not count it. No walk per loop.
- **The proof, in short.** Take a loop L that is to keep all it took, and a loop M around the group with a reference in its body. M is not L and is no cut.
  If L does not hold the group, the group's text is the same where L could give back and at L's end. What follows L and takes nothing, further passes of M
  included, sets groups only to empty, and trying again finds the same steps at L's end. If L holds the group, L holds no reference (or it would not be marked) and counts as before.
- **K266's two-ways clause** asks about L's own body, which M is not. **A called group:** a loop that only calls it holds no reference, so it still counts, and the call itself has every first character.
- **What the proof leans on.** `gk_build` must decline on every reference in a body, also one under `{0}`. A sentence at its A_BREF arm says so. I planted the
  mistake (step over a `{0}` part): one guard alone changes nothing, because `P->hard` also stops the outer loop. With both guards out,
  `(?:b(c?)k(?:\1){0})+\1` on `bkbck` is wrong. The pattern is in the suite; it is not a sabotage row (S5844 is unused), since a row plants one place.
- **r403's second pattern** reads "the same with `+>`". `refempty.rxt` had it as `*+>`, a written cut, which rightly gains nothing. I added the `+>` form; both are pinned.
- **New blocks in `refempty.rxt`:** 13. Ten are shapes of this rule. Three are patterns on which Python differs from libpcre2 (`(k+){2}+\1?` on `kk`: Python finds
  nothing, libpcre2 0..2); libpcre2 is pinned and pcrec agrees with it. My reading, not checked in Python's source: Python makes each pass of `{2}+` keep what it took.
- **The sweep grew** from 4,366 to 4,990 rows: 360 rows of loops that hold a reference, and the `++` ones again without possessify. Two floors rose with it (438 rows with a
  reference-made loop, floor 420; 1,635 rows run again, floor 1,600). `--random` draws every second pattern from a new generator of this shape.

## Checks run

On the final source (4c5b8cf9c), except where a line says otherwise.

| check | result |
|---|---|
| `make strict` | clean |
| `test-possessify` (possdiff, the marks, the sweep) | green; sweep 4,990 compared, 0 wrong, 0 differ from Python |
| `test-codegen`, `test-registry`, `test-rxtsource` | green |
| random, seed 11 | 6,935 compared, all with a reference, 0 wrong; 925 with a reference-made loop |
| random, seeds 1 and 2, on the first form of the change | 13,861 compared, 0 wrong |
| random, seed 3, `--harness=no-possessify`, first form | 2,983 compared, 0 wrong |
| control: seed 1 on the build before | 592 rows with a reference-made loop, 885 after: 293 more patterns use the narrowing |
| first form against final form | every corpus artifact identical (8,357 pairs) |
| S5840 (condition dropped) | DETECTED by the exact marks |
| S5841, S5842, S5843 (widened past the proof) | DETECTED, wrong answers |
| S5811, S5812, S5813 (S5813 re-anchored) | DETECTED |
| `check_admitted.py`, sabotage anchors, `cloud_population.sh` | green |
| `run_axes.sh --engine=dfa` on `refempty.rxt` | 0 undocumented refusals, 0 mismatches; exit 1 from the population floor of a one-file run |

The first form failed `test-registry` (two new enum constants on no list); the final form has no constant.
S5843 is caught by `refempty.rxt` alone (2 cases), not by the sweep.

Not run: the full `make test`, asan, the axes, the whole matrix or its reach pass (no pattern outside `refempty.rxt` changes its artifact).

## State at handoff

Branch lane/refloop, off lane/stackd27 at 4f46e11d3. The rulings file is empty. Pins by `scripts/regen_pins.py`, 0 lost; it marked four hand notes in
`tests/memfn/d3_floor.tsv` RE-READ (compiles +13, records +7, census unchanged). The shard table is regenerated. FILEPIN and ABASEPIN are main's: src/opt/possessify.c moved.
The corpus and cost scripts are in `refloop_evidence/`; they compare `build/pcrec.base` (4f46e11d3) with `build/pcrec`.

OWED: none by this lane.

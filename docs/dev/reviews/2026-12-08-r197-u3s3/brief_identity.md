# CRITIC identity (opus): u3s3 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-u3s3/identity.md (pre-created; APPEND only). Scratch: .../crit-u3s3/identity/.
Deliver: .../crit-u3s3/identity.deliver (lanecheck NAME = identity). Do NOT use the plant trees (another lens owns them).

THE ONE QUESTION: does every DECLINED compile ship exactly today's artifact bar the declared stamp lines, and does every
ADMITTED lever compile ship exactly main's lever artifact (no admitted byte moves at step 3)?

(a) DECLINES. "Today's artifact" = BASE's DEFAULT compile (no `--harness=product`) of the same pattern and flags.
For EVERY row of `docs/dev/lanes/u3s3_evidence/decline_list.tsv` (41 rows; its `flags` column) and every key of
`movers_L.tsv`: compile SUBJECT under the lever (`--harness=product`) and BASE default, and diff with YOUR OWN normalizer
that strips ONLY the `RX_ENGINE_SEL` and `RX_ENGINE_WHY` lines (do NOT import or reuse scripts/emit_sweep.py's
DECLINE_NORM: it is the subject's own control). Any other differing line is a finding unless the spec declares it
(limits.md §3.3.4a¶2 on the branch; R-1's `--warn-emit-bytes` figures). Do the same for the `.h`, the facts listing
(`--emit-facts=byte,utf8`), `--emit-ir --engine=vm`, stderr and rc. Arms: `--engine=auto` (default), `--engine=dfa`
(rc + stderr + bytes vs BASE default under `--engine=dfa`), `-fprefilter` (no decline: bytes vs BASE). Re-derive
whether each `movers_L.tsv` key IS a decline (its stamp) and why `(*UCP)(?<=\w)x` and the two `\p{L}` keys move only the
facts stream and not the `.c` stream. Run the answers of every declined artifact (auto arm) against libpcre2
(`kit/run.sh all` vs `kit/run.sh oracle`) on >= 3 subjects each, one of which makes the lookaround decide a match.
DRILL (r135): put a moving construct BEFORE the declined node and a capture before it (e.g. `(a+)b(?<=a{32000})x`,
`(\w)(?<=\p{L})x -e utf8`), compile under the lever in auto and `--engine=dfa`, and compare to BASE default.
(b) ADMITTED. Take >= 150 patterns the lever ADMITS (RX_ENGINE "dfa" under the lever, no decline line in the trace):
the lookaround corpus files under `tests/lookaround/`, `tests/utf8/axis08*`, `tests/ucp/ctxnode.rxt` and constructed
near-budget ones (e.g. `(?<=ab{64})b*`, m5904's shape if you find it, layered compositions just under 16,384 cells by the
trace's `acells`). Compare SUBJECT lever vs BASE lever byte for byte (`kit/run.sh cmp base subject P --harness=product`)
with NO normalization. Any admitted byte move is a finding (it would stale the bench's evidence; name each cell).
Then the DIAL: for 10 declined rows, raise `--max-lookaround-dfa-cells` just enough to admit: does the admitted
artifact equal BASE's lever artifact (bytes) and answer as libpcre2? Can any dial value make a compile that ships today
NOT ship (a refusal), or decline a pattern the default budget admits?
Budget: <= 1,600 compiles in total (41 rows x ~4 arms x 2 trees ~ 330; 5 movers x 4 streams x 2 ~ 40; 150 admitted x 2
= 300; dial 10 x 3 = 30; drills ~100; the rest for oracle runs and follow-ups).

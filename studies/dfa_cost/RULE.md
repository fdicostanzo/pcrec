# The frozen rule (written and committed before any timing data existed)

Date: 2026-12-21. Box: Ryzen 7 7700X (per core: 32 KB first-level data cache, 1 MB second-level; 32 MB shared
third-level; 4 KB pages; 72-entry first-level data TLB).

## Terms
- **Point**: one machine, one subject kind (hot, typical, adversarial), one table form.
- **Cost**: nanoseconds per subject byte, the median over launches of each launch's best repeat.
- **Baseline**: the same table form, same loop, same subject kind, on the smallest machine of the same family. For
  the synthetic machines: the smallest footprint of the same series.
- **Table bytes**: every byte of the machine's transition table plus its accept array.
- **Touched bytes**: 64 x the distinct 64-byte lines of those two arrays that the walk reads (exact, from a state trace).

## Rule 1, stutter
A point STUTTERS at cost >= 1.5 x baseline, and stutters BADLY at >= 3 x.
Short subjects: one line, its table flushed from every cache first. The same two factors, on nanoseconds per CALL.

## Rule 2, knee or slope
Series step the footprint by doublings. A KNEE is a doubling whose cost ratio is >= 1.4 while each of the two
doublings before it is <= 1.1. If cost reaches 1.5 x baseline with no such doubling, it is a SLOPE. If it never
reaches 1.5 x, there is NO STUTTER in the range.

## Rule 3, which size predicts it
(a) Direct test, synthetic machines. Table bytes vary by 16x or more with touched lines and state sequence fixed: if the
    cost moves by < 1.15 x, table bytes are NOT the cause. The same with table bytes fixed and touched bytes varied:
    if the cost moves by >= 1.5 x, touched bytes ARE a cause.
(b) Ordinary machines. For each of the two sizes, take the single cut that best separates stuttering points from the
    others, and count the points on the wrong side. The better predictor is the one with fewer wrong; "clearly
    better" needs at most half the other's count and at least 3 fewer points.

## Rule 4, "no useful single limit"
A cell limit is a useful SPEED limit only if BOTH hold on the ordinary machines:
- the best cut on cells puts at most 20% of the points on the wrong side;
- of the machines above that cut, at least half stutter on their TYPICAL subject.
Otherwise the verdict is "no useful single limit from speed", and the limit must come from something else (emitted
bytes, compile time, memory), whose numbers are then given.

## Rule 5, options
An option PAYS on a point where its cost is <= 0.9 x the form the emitter would ship for that machine today, and
LOSES where it is >= 1.1 x. Between the two it is a tie. A layout trained on a sample is judged only on subjects
generated from a different seed, and also on a subject of a different KIND than its sample.

## Rule 6, validity of the data
- A/A: every point is timed as two independent arms, interleaved. A point whose arms differ by > 5% is void; if more
  than 10% of the points are void, the whole run is void.
- At least 5 launches; a median across launches, never the minimum of all.
- Rough timings taken in the lane (other lanes compiling) decide nothing. They may be quoted, marked ROUGH.
- Until the timing job has run, verdicts are PREDICTED: from touched bytes, the cache simulation and instruction
  counts, using these same factors on predicted cycles. Prediction: cycles = instructions-bound floor + simulated
  misses x the load latencies below; the timing job may overturn any predicted verdict.
  Latencies assumed (published Zen 4 figures, integer load to use, not measured here): first level 4 cycles, second
  14, third 50, memory 400; second-level TLB +7.

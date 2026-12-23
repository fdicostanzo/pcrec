# ident

## Findings

### IDENT-1 CONFIRMED: the new lookup charge makes a pattern BASE compiles with default options a refusal, at about 50 times the compile time
Severity: speed (a refusal, on a built pattern; no wrong answer). Effort: S. src/opt/altnf.c:295 (`if (past > ANF_LOOKUP_FREE) anf_tick_reads(r, past)`), promise broken at docs/dev/known_issues.md:127 ("The merge's charges did not move: the same units are spent in every call compared").
- Input: `/var/tmp/pcrec-pcrec/scratch/crit-eqclass/ident/wGreQ/rep3.rxt`, 205,910 bytes: 8,190 distinct one-interval classes `[x-y]` and `a`, all chosen to land in one bucket of the 8,192-slot table (generator `coll4.c`, a plain enumeration of ranges, under a second; needs no 64-bit collision), then `|a` 62,000 times.
- Command: `R/kit/pc.sh BIN rep3.rxt OUT.c -e utf8` (no other option).
- Observed: base rc=0, 376,119 bytes emitted, 0.15 s CPU. subject rc=1, "pattern too large: at least 1500037 bytes of emitted code (limit 500000)", 7.3 s CPU. Expected: the same. stat-subject: n=70191->70191 work=1,140,522 compares=0, so the limit is spent by lookups alone, before the first merge pass; the list keeps every branch and each attempt pays again.
- Control: the same sizes without the bucket choice (`repnat.rxt`): work 8,357 on both, bytes identical. Second case, `big.rxt` (32,768 colliding classes, 327 KB, `--engine=vm` and size limits lifted): base rc=0 in 0.17 s, subject refused after 20 s.
- Mechanism: the bucket is the low bits of a public fixed mix, so N chosen classes make one chain of N and each lookup of its tail costs N reads; about 512 M reads spend the limit. BASE looked nothing up and compared a duplicate's one interval.
- This is not the ruled 512 price (K198) argued again: K198:49 says no pattern main compiles was found refused with the DEFAULT limits, and this is one, from a charge K198 did not have. An honest reading of altnf.c:199 ("what is charged was built") accepts the charge, but then K203's "did not move" must say "except a built chain of lookups", K198's GIVES UP EARLIER must name it, and the limit's own description (src/core/limits.def:413), which lists every read charged, omits lookups.
- Fix: remove the chain, not the charge: order the records of a bucket (hash, then n, then list) in a balanced or sorted form, or sort the call's classes once and number them, so a lookup is log N; the charge then never fires except for true 64-bit collisions. Cheaper: accept it and correct the three texts.

### IDENT-2 SUSPECTED: a second private "one id per distinct value" table, with no shared one to use
Severity: maintenance. Effort: M; no action asked in this change. src/opt/altnf.c:276 (`anf_cls_of`, `anf_cls_grow`, `anf_slot`) beside src/ir/dfa.c:951 (`IdTab`, whose header says a new interned tuple is one more `IdTab`, "never a fourth hand-written table"), dfa.c:941 `hash_slot`, and the unhashed pools src/gen/emit_vm.c:1612, :1684 and src/gen/tblpool.c:52.
- `IdTab` could not be used as it is: it is static to dfa.c, keyed on ints, in the compile's arena, and charges the subset budget. So this is not a wrong choice here, but the tree now has the mechanism twice and no row names the general form (`scripts/entry -g` on "interning", "interned", "hash table": 0 items). Confirm by asking whether a class-set interner per compile would serve altnf, the VM's `vm_wcls` and the lowering together.
- Fix: one plan row for the general form, triggered by the next user.

## PROBED-AND-HELD

(a) IDENTITY
- Trace. `cl` is compared at altnf.c:524 (`anf_key_diff`), :691 (fold), :869 and :877 (P); read for its hash at :502, :515, :692, :695; copied at :460 and :463. Every compare is reached only while the limit is unspent at its loop test, or behind an `anf_tick` in the same `&&` (P). At :691 the limit may just have been spent by :689, but both records are older than that. A lookup ticks only AFTER its walk, so one that starts unspent runs whole, and records made before the spend are one per set. Work never goes down, so records doubled after the spend are never compared. Non-class elements hold NULL and are never compared (kind tested first).
- The fold of two equal classes: BASE returned `a` and re-added the same hash; SUBJECT skips it. Same node, same sum, same branch count.
- Limit spent at every point: a driver (`/var/tmp/pcrec-pcrec/scratch/crit-eqclass/ident/wGreQ/driver.c`) runs BASE's and SUBJECT's owner on the same list inside one compile, at the full limit and then at up to 500 limits from 0 to the work the call needs, comparing count, statistics, trees (interval lists and branch counts) and units spent.
  - a read priced at 1 unit instead of 512, so the limit can fall on any read: 3,360 calls (539 corpus alternations packed in 22 patterns, 480 generated lists, and their lowerings), 96,500 paired runs, 86,440 with the limit spent: 0 differences, 0 in units.
  - the same with class hashes cut to 3 bits and the lookup charge off: 2,782 calls, 85,603 runs: 0 differences, so false hash matches do not break the records.
  - the shipped price of 512: 1,457 calls, 27,406 runs, 23,035 spent: 0 differences.
  - hashes cut to 3 bits WITH the lookup charge: 436 of 42,040 runs differ, all through the charge (IDENT-1's mechanism).
- By chance: 32,768 classes not chosen for their bucket: same work (32,918) and same bytes on both. A chain over 8 does occur there, but costs a few reads of 512 to a unit, so it can matter only within about a unit of the limit.

(b) LIFETIME
- Trace. What is allocated in the child arena: records, bucket arrays, `cl` arrays, nothing else. What leaves the call: `br[]` (nodes, compile arena, built from `el`, compile arena), `st` (two counters), new class nodes (their lists come from `pcrec_cpset_init(&s, &cx->arena)`), `PdHead` positions (class nodes; and `AnfBr` dies with the call anyway). No record address is stored in any of them; the record points at the node's list, never the reverse.
- Exits: one `return` after the open (:960), with the close before it; `n < 2` returns before the open. A failure in between longjmps to the attempt's frame, whose `arena-scopes` row (frame.c:248) closes to its mark, or `pcrec_arena_free` releases the registry. No DECLINE frame is armed around either caller. Both callers use `cx->arena`, which is not a child, so the open cannot refuse; an outer open scope nests; no `pcrec_arena_hold` runs inside.
- ASan and leak check, altnf.c and arena.c instrumented, freed memory filled with 0xDD so that uninstrumented readers would read garbage: 4 patterns (rnd13, corp3, corp9, repnat), bytes identical to BASE, no report.
- Allocation failure: each of the 3 allocations of the first call failed in turn, for a list from altcls and for a class from the lowering (6 cases, ASan and leak check on): the ordinary "out of memory" refusal, no leak, no report. Later calls and nested scopes were traced, not injected.

STANDING QUESTIONS
- Siblings. `grep -rnE "iv\[[a-z]+\]\.lo *(==|!=)|memcmp\([^;]*iv" src`: altnf.c:806 (`anf_node_same` on `A_CTX`, charged) and emit_vm.c:1684 (`vm_wcls`, a linear pool compared list by list). On 300 distinct sets sharing 600-odd intervals it does not show in a profile, so no finding.
- Seen on the way, not this change and BASE does the same: 1,000 classes `[\p{L}<c>]`, all different (11 KB, `--engine=vm`, size limits lifted), take 48 s of compile, over half of it in `pcrec_clskit_partition`; the cost is per class, about linear.
- General form: IDENT-2.
- Register rows: [K160-ALTNF-CUBIC] and K160 are the only ones that name this code. Not fired and not cured: 8,000 distinct 4-byte characters, `-e utf8`: 22.9 s in the merge on BASE, 24.4 s on SUBJECT. The plan row still gives the hash re-read as a suspect and the path src/gen/altnf.c; K160 itself is right.

Runs: about 290 compiles (152 of them refused at once for a missing `--features all`, and not counted above), about 11 minutes of running.

## End
CRITIC COMPLETE

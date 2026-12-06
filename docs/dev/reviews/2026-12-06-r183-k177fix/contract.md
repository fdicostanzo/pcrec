# r183 k177 — lens contract

## Findings

### CON-1 — CONFIRMED, doc (contract sentence false), effort S, blast: every rung-4b refusal where the VM is also over a cap
A pattern both of whose engines are over a cap is now refused under `--engine=auto` with the VM's
figures and the VM's diagnostic (code cap, "which gcc cannot compile in reasonable time ... A repeat's
body is replicated"), where BASE refused with the DFA's. No spec sentence states which figures quote in
this case; limits.md §8.4¶4 ("refused with the figures of the smallest artifact pcrec could make") is
ambiguous across the two caps and the new rung makes the ambiguity reachable for the first time on a
DFA-selected pattern; §3.3.4¶3 and §8.4 row 4b are silent on the decline's refusal.
Repro: `P=$(python3 -c "import string;c=string.ascii_letters+string.digits;print(''.join('['+c[i%62]+c[(i*7+3)%62]+']' for i in range(4500)))")`
- subject auto: rc=1 `pattern too large: 833739 bytes of emitted code (limit 500000), which gcc cannot compile ... raise --max-emit-code-bytes`
- base auto: rc=1 `pattern too large: 1086437 bytes of emitted C source (limit 1000000 ...) ... raise --max-emit-bytes`
- subject --engine=dfa: 1086429 B total; --engine=vm: 833593 B code (836564 B total, 834157 code with the cap raised).
The VM artifact is the smaller in TOTAL bytes but the one over the code cap; the DFA is under the code cap
(~29 KB) and over the total. The caller now gets advice for the VM lever only, and is never told a DFA
artifact existed whose cheaper rescue is `--max-emit-bytes=1100000` (still ships the DFA, faster). No
note prints in the refusal (the drop/decline notes print only on ship). Expected: the spec states which
artifact a both-over refusal quotes (the minimum over what? total bytes? per-cap excess?) and the
diagnostic names the declined DFA's figures or its rescue too; or §8.4¶4 gains the rung-4b case. D80.

### CON-2 — CONFIRMED, doc/nit, effort XS, blast: every rung-4b artifact
The ENGINE_WHY figure is not the figure a caller sees for the same artifact under `--engine=dfa`.
`[ab]*a[ab]{13}c?d?e?f?`: auto ENGINE_WHY "dfa over the emitted-size cap: 1071957 bytes"; `--engine=dfa`
refuses with "1071949 bytes". The 8 bytes are exactly `"size-cap-retry"` (14) minus `"forced"` (6): the
declined DFA attempt was already stamped size-cap-retry by drop-premul. Same 8-byte gap on every witness.
§8.5¶3b's "(the declined DFA artifact's bytes ...)" is literally true, but a caller cross-checking the WHY
against `--engine=dfa` (the recourse the note itself names) cannot reconcile them, and the test comments
(run_fallback_table.sh, size_decline_dfa.rxt "1,071,146 B") quote yet another (non --emit-main) figure.
Fix: state in §8.5¶3b that the figure is the auto attempt's (stamps included), or nothing; low priority.

### CON-3 — CONFIRMED, answer (give-up) + doc, effort S (spec) / design (the rung), blast: any DFA-selectable pattern over the size cap whose VM form exhausts frames
Rung 4b can cost an ANSWER, contradicting limits.md §8.4¶1 "Every rung costs run time, never an answer"
(unedited sibling, now false) and §8.5¶1 "An artifact instead of a diagnostic, matching identically".
Witness (pattern file contract/pat_deep120): 120-deep `(?:(?:...a*)*...)*` then `z|[ab]*a[ab]{13}c?d?e?f?`
(`python3 -c "print('(?:'*120+'a*'+')*'*120+'z|[ab]*a[ab]{13}c?d?e?f?')"`).
- base auto: rc=1 `pattern too large: 1143508 bytes`.
- subject auto: ships VM, ENGINE_SEL size-cap-retry, WHY "dfa over the emitted-size cap: 1143508 bytes";
  --emit-main matcher on `azq` -> `frames` (give-up), libpcre2 `match 0 2`; `aaz` -> frames vs `match 0 3`.
- control, same pattern `--max-emit-bytes=2000000` (DFA): `azq` match 0 2, `aaz` match 0 3 (agree).
This is tuning.md §2.11¶2's known class (forcing the VM turns a match into a give-up), which the
state-cap fallback already has; D158 is arguably honoured (the compile was a refusal before). But the
spec now says the opposite in two places, §3.3.4¶3/§8.4 row 4b do not cite §2.11¶2, and the rung-4b
note ("runs on the VM (backtracking) engine instead") does not mention give-ups. Fix: §8.4¶1 carve out
4b ("every rung but 4b costs run time, never an answer; 4b's VM can give up where the DFA would not,
tuning.md §2.11¶2"), the same in §8.5¶1 and §3.3.4¶3. Optionally tuning.md §2.11¶2 names the size path.

### CON-4 — CONFIRMED, doc/diagnostic, effort S, blast: `--emit-ir` on every rung-4b pattern (new instance) and every capture-free DFA pattern (pre-existing)
`--emit-ir` on a rung-4b pattern refuses with "this pattern compiles to the DFA engine because every
capture slot it promises is permanently UNSET (a zero-count repeat, reached only through a call). Pass
--engine=vm" (src/core/compile.c:3455-3471). For `[ab]*a[ab]{13}c?d?e?f?` both halves are false on
SUBJECT: the pattern now compiles to the VM (the real compile ships ENGINE "vm", size-cap-retry), and
it promises no capture slot. The check fires on the first attempt's `fit.chosen != ENGM_VM`, before
any size exists (the new internal.h comment at Ctx.dfa_size_declined admits the listing never shows
this case). Pre-existing half: `--emit-ir --pattern abc` gives the same "capture slot ... UNSET"
reason on BASE and SUBJECT; the `never ? : ` ternary assumes a non-VM choice under want_ir has only
the dead-capture cause. CLAUDE.md (src/core) "`--emit-ir` runs a real compile" / "a listing from a
second driver describes a compile that never happened" is the house rule the new half breaks: the
refusal describes an engine the compile does not ship. Sibling sites: 1 (the one ternary). Fix shape:
the reason names the engine choice's own ENGINE_WHY/selection fact, not a guessed cause; for rung 4b
either let the attempt run to the size verdict or say "selects the DFA (it may decline to the VM
for size)".

### CON-5 — CONFIRMED (text) / SUSPECTED (witness >2), doc, effort XS, blast: spec readers only
Unedited siblings that the new rung makes stale or ambiguous:
(a) tuning.md §2.11¶4 follows the new ¶3 sentence ("The same holds for a DFA ARTIFACT over an
emitted-size cap") and describes "The fallback compile ... (`Ctx.dfa_disabled`, read by ...
`forces_dfa_overflow`)", which is now literally the size path too (FIT_DD_SET + overflow_why), then
promises "Its cost is at most two refused DFA builds more than asking for --engine=vm: the exact
machine, and the count-collapsed prefilter's". On the size path the refused DFA builds are the exact
artifact plus one per DFA rung fired (drop-end-mark, drop-landmark-walk, drop-anchored, drop-premul:
`fit_seq_legal` admits all four before FIT_DECLINE_DFA), so up to five, and none is the collapsed
prefilter's. Witnesses reached two (drop-premul > decline); a 3+ witness not found within budget
(SUSPECTED). ¶3's own "one more compile attempt, on top of the DFA artifact's own size retries" is
right; ¶4 should scope itself to the state-cap overflow.
(b) match_api.md §6.3.3¶4 "The last five are all "fell back", which `_ENGINE_WHY` cannot express":
for rung 4b `_ENGINE_WHY` now does express it ("dfa over the emitted-size cap: ..."). Add "except
rung 4b".
(c) §6.3.3¶7 "which contributor a retry dropped is read off the artifact's own stamps": after
drop-premul > decline-dfa-size the drop-premul is in no stamp (the VM artifact has no DFA_TABLE),
only in the stderr note; harmless but the sentence should say the DFA rungs before 4b are visible
only as notes (§8.5¶3b says they print).

## PROBED-AND-HELD

Answers (sub-part a), kit/ans vs libpcre2 10.46, all AGREE unless noted (589 subject runs over 25 matchers):
- byte family `[ab]*a[ab]{N}SUFFIX`: N=12/13/14 x {c?d?, c?d?e?f?, c?d?e?f?g?h?, (c)?(d)?}: 12 stamp
  probes; decline fires exactly at N=13 with >=4 optionals (1,071,957 / 1,326,311 B), N=14 takes the
  state-cap overflow (collapsed-prefilter), N=12 ships DFA. Answer runs 56/56 each on: N=13 c?d?e?f?,
  c?d?e?f?g?h?, (?i), lazy `[ab]*?` (stays DFA), captures `(c)?(d)?` (VM for the capture, unchanged
  from base, byte-identical stamps), `(?:cd|c)?e?f?`, `c??d?e?f?`, N=12 control.
- -e utf8: `[aé]*a[aé]{12}c?d?e?f?g?h?` (1,052,900 B), its (?i) form, byte witness under utf8
  (1,073,194 B), `[ab]*a[ab]{12}c?d?e?f?|\p{Lu}\p{Ll}` and `...c?d?|\p{L}\p{N}` with
  -fno-start-landing (5.3 / 5.8 MB declined): 32/32 and 13/13; raised-cap DFA controls 32/32 x3.
- product lever (HARNESS=1 --harness=product --features lookaround): `(?<=x)...{13}...` (1,175,010 B
  declined), `(?<!y)...` (1,209,971 B), `...(?=f|$)` (VM for the lookahead), N=12 control: 33/33 each.
- long subjects (to 120,001 B, quadratic-backtrack shape) 4/4 VM and 4/4 raised-cap DFA; VM ran 0.00 s.
- only disagreement: CON-3's frames give-up (deep-nesting witness).
Observables (sub-part b), held: ENGINE "vm", VM_PREFILTER "none" (no VM_PREFILTER_WHY, consistent
with tuning §2.5¶7's "the one none that stamp is written beside"), ENGINE_SEL size-cap-retry,
ENGINE_WHY text exactly §8.5¶3b's form with " at pattern offset 0", notes: drop-premul's then the
decline's, rung order (§8.5¶3b/¶6); `--engine=dfa` refuses `pattern too large` (§3.3.4¶3);
`--size-cap=refuse` refuses with the unrescued artifact's figure 1,072,659 B = the raised-cap
artifact's own measured size (§8.4¶3); `--list-axes` fallback row 12 decline-dfa-size "degrading;
--size-cap=refuse denies it; adds 1 attempt; fires once" (§8.4¶2 "at most once"); "all eleven"
counted: 11 degrading size rows in fit_rungs[] (drop-compound..drop-islands); table order 4 > 4b > 4a
matches fit_rungs[] order; ENGINE_SEL attribution order (tuning §2.17¶4) unchanged and holds; name and
WHY/note wording are caller-facing (D174 held). Raised total cap still ships the DFA on CON-1's witness
(`--max-emit-bytes=1100000`).
Owner quotes in COMMON verified word for word: size-decline = plan.md@0df3a79eb line 2525 (the
`filed:` line after `- [SIZE-ISLANDS]`, line 2524), exact; setjmp-memory = decisions.md@0df3a79eb
lines 7592 and 7594 and testing.md@0df3a79eb line 5159-5160 ("The setjmp-memory gate"), exact.
Pre-existing, not this change: the 62-letter class chain at N=4000/8000 exceeds 4 GB under auto on
BASE as well (N=3000/3600/3700/3850/4500 do not); left for a resource lens.
Witness sizes: minimum declined DFA 1,047,343 B (`[ab]*a[ab]{13}c??d?e?f?`), maximum 5,791,267 B;
shortest declined pattern 22 chars (`[ab]*a[ab]{13}c?d?e?f?`); shortest subject 0 B (empty).
Compiles used: ~110 of 600.

## End
CRITIC COMPLETE

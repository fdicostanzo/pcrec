# contract findings (round r245 flagcode)

## Findings

### CONTRACT-1 -- registry.md §6¶3a still calls bit 45 "RETIRED (reserved as that deny's alias)"
CONFIRMED (read). doc. Effort: one sentence. Blast radius: spec readers of bit 45 / the reserved-block rule.
At SUBJECT `docs/spec/registry.md` ([6¶3a]) reads "bit 45 is RETIRED (reserved as that deny's alias,
`tuning.md` §2.40)". The same change rewrote tuning.md §2.40¶2 ("**Bit 45 is FREE.** The retired spelling and
its macro are gone ... ignored like every undefined bit"), registry.md's own `pres-set-lead` row (:173, "its
alias spelling and macro are gone"), lib/pcrec.h:759 and lib/CLAUDE.md ("a keyless position is FREE"). So the
spec now says both "reserved as an alias" and "FREE, ignored". The map's §2 reserved-block rule replaces the
retired-bit rule; this paragraph was missed (D80: the spec is the contract, same change). Repro:
`grep -n 'RETIRED' subj-src/docs/spec/registry.md`. Fix: "bit 45 is FREE (`tuning.md` §2.40¶2)".

### CONTRACT-2 -- no rule says when a FREED bit may be reassigned; bits 12 and 50 are already in abi-116 artifacts
Premise CONFIRMED, hazard SUSPECTED (latent: needs a future reuse). design/doc. Effort: one spec sentence
(+ optionally a registry-check clause). Blast radius: every reader of `rx_info.flags` across builds (bench
archive, a caller that round-trips flags), and old library objects linked against a newer libpcrec.
Repro: `'(?>ab|a)c'`, `--features all`: BASE `pcrec -fno-atomic-discharge` emits `.abi = 116, .flags = 4096ULL`;
SUBJECT `pcrec-harness --harness=no-atomic-discharge` emits `.abi = 116, .flags = 0ULL` (declared G6, fine).
The gap: SUBJECT's spec defines a freed position only as "FREE: ignored at intake, never echoed"
(tuning.md §4¶1b, match_api.md §6¶16, lib/CLAUDE.md "26 today"), and D195/the map count the 26 as
[IFACE-PUSH] HEADROOM, i.e. to be reassigned. Nothing says a reassignment of a freed bit must (a) step `abi`, or
(b) avoid the two positions that were KEPT (12, 50), or (c) be a CHANGELOG/spec event. Under D207 a new public
flag on bit 12 that is kept in `rx_info.flags` changes no rx_info member or stamp, so it could land at abi 116,
and an archived abi-116 artifact built with the old `-fno-atomic-discharge` (4096ULL) then reads as the new
flag; likewise an object compiled against BASE `lib/pcrec.h` passing `PCREC_NO_POSSESSIFY` (bit 4) to a later
libpcrec silently gets whatever bit 4 then means (today it is silently ignored: also no diagnostic). Today this
is quiet, not wrong. Ask: state the reuse rule now, in tuning.md §4¶1b (e.g. "a freed position is reassigned
only with an `abi` step and a CHANGELOG line; bits 12 and 50 last" or "freed positions are reassigned last"),
since the reserved-block registry rule is the natural place to enforce it.

### CONTRACT-3 -- spec sentences the change left stating the pre-demotion contract (D80)
CONFIRMED (read; each paragraph is byte-unchanged BASE->SUBJECT, checked by `diff` of the anchored line). doc.
Effort: four sentence edits. Blast radius: spec readers; one of them describes a registry check's promise.
(a) `docs/spec/tuning.md` [1¶3] (line 88): "§2.8, §2.9 and §2.44 are the engine-selecting denials
`rx_info.flags` keeps (§2¶3)". At SUBJECT §2¶3 itself says the kept set holds only §2.9 ("the other two
engine-selecting denials, §2.8 and §2.44, are internal keys with no bit"), and the probe above shows the
lever-built `.flags` no longer carries bit 12. Direct contradiction inside one file.
(b) `docs/spec/registry.md` [7¶5] (line 218): the registry check "reads `--list-axes` against tuning.md §2
(every documented `(bit N)` heading has a dumped row at that bit ...); against the SHIPPED PARSER (every dumped
`cli_flag` is a spelling `build/pcrec` accepts -- it RUNS the flag, on every row that carries one ...)". At
SUBJECT 26 listing rows carry a `--harness=no-X` `cli_flag` that `build/pcrec` REFUSES (probed: shipped
`--list-axes` cli_flag cells = 33 public + 20 `--harness=` cells; `build/pcrec --harness=no-possessify` ->
"unknown option"), the demoted headings read "(internal key x<n>)", and per map §2/G10 the check now runs
those cells on pcrec-harness and asserts the shipped binary refuses them. The spec's description of its own
independent check is now false on 26 rows.
(c) `docs/spec/match_api.md` [6¶16] (line 1804): "The rule keeps the engine-selecting denials and the contract
axes" -- true only for §2.9 now; should say "the one public engine-selecting denial (bit 13)".
(d) weaker: `tuning.md` [0¶2] "Each axis's option bit is declared once, in `lib/pcrec.h` ... the parser's
whole `-f` grammar, and the ... `cli_flag` columns" -- 20 axes now have no `lib/pcrec.h` bit and their
`cli_flag` is not part of the `-f` grammar; [0¶2] needs the internal-key clause [2¶3] already has.

### CONTRACT-4 -- three caller-visible texts still name a removed or test-only spelling
CONFIRMED. doc (nit-sized each). Effort: three string edits (one is the kit's file). Blast radius: readers of the
shipped `--list-axes` and of CHANGELOG's [Unreleased] block.
(a) SHIPPED `build/pcrec --list-axes`, memfn section row `pres-set-lead` (listing line 228 of the dump) prints
"... (set-leads, ported; pcrec's -fno-req-set-lead until B3b) ...": a spelling the same binary now refuses.
Source: `memfn/src/options.def:77` (a STRING, not a comment; map §3's DROP row lists `options.def:68-69,78`
as "(comments)", and the change reworded only the comment above it). Kit-owned file (D146): route via the
kit or registry.md-style "its retired alias" wording.
(b) SHIPPED `--list-axes` row `scan-body/fold` description (`src/dump/axes_dump.c:132`) prints
"--harness=no-cls-fold denies it". F14 (A) ruled the lever may appear in the `cli_flag` CELL; this is the
`applies` prose, and the `ctx-node/product` row in the same dump was reworded spelling-free ("unless the
ctx-node denial removes it"). Inconsistent treatment of one rule; either is defensible, the listing should
pick one (the `rev-end-form/denied` and `ctx-node` rows chose spelling-free).
(c) `CHANGELOG.md:37` ([Unreleased], the [OPT-LITSCAN] S4 C1 entry): "`-fno-run-overlap` restores the
`memcmp`" -- the same unreleased section (line 21) says that flag is gone. A reader of the next release's notes
gets a promise and its withdrawal side by side; the older entry should say "the run-overlap denial (a test-only
lever)". (Lines 106-118 are the released 0.2.0 history: correctly left.)

### CONTRACT-5 -- pcrec-bench: the loud breaks are all in the map's 4.2 inbox draft; the quiet prose readers are not
CONFIRMED (read-only grep of pcrec-bench at 4a6ed77b, 16 commits past the map's 98d87a23 survey). doc / bench
coordination. Effort: one sentence in the inbox item. Blast radius: bench report text only.
LOUD at pin P (pcrec refuses the spelling -> the testee does not compile), all covered by map 4.2:
`testees/pcrec/adapter.py` DENY_FLAGS (12 tuples, :3514-:3905, still exactly the map's 12),
`HARNESS_LEVER_PINS` (:4274) + its "retired" refusal text, `configs.toml` :661/:726/:732 (still exactly 3 testees,
one demoted deny each, 82 `flags =` lines now vs the map's 64 -- the Q4 "none deny two" claim still holds),
`tools/selfcheck.py` (still 81 lines), `list_axes.tsv` archive (38 lines now, map said 37), LOCAL tier.
QUIET (no failure, stale words after P), NOT in the draft: adapter.py metric/description strings that will be
rendered into reports (e.g. :928 "under -fno-end-window", :1654, :1768, :1981, :2124-2137);
`pcrecbench/report.py` rendered prose :5992, :6047 (and docstrings :779-:868, :2620-:2768);
`pcrecbench/interpret.py:1270`; `pcrecbench/tests/test_report.py:4414` (asserts the report text contains
"-fno-cls-fold" -- bench's own string, so it keeps passing while naming a refused spelling);
`catalogue/rules.toml:101`; `testees/pcrec/shim.c` (9 comment lines) and `driver.c` :1187/:1205;
`bench/capability/gen_patterns.py:492`; bench CLAUDE.md (20) and testees/pcrec/CLAUDE.md (48).
Ask: the inbox item adds one line "about N prose lines (reports, descriptions, shim/driver comments) name the
old spellings; they keep working but go stale" so the bench owner sweeps them with the adapter change.

## PROBED-AND-HELD

- CLI accepted/refused set, BASE vs SUBJECT shipped `build/pcrec`, every `-f`/`-fno-`/`--engine` spelling found in
  BASE src/cli/lib string literals plus BASE `--list-axes` cli_flag cells (60 spellings x 2 patterns = 120 pairs,
  240 compiles): the 32 kept spellings accepted by both and byte-identical .c/.h (64/64 pairs); the 20 demoted +
  `-fno-req-set-lead` accepted by BASE, refused by SUBJECT (42/42) with the clean "unknown option ... " + usage;
  malformed spellings (`-fno-`, `-fmemfn-simd=`, `-futf-check=extent`) refused identically by both (same message).
- `--harness=no-X` for all 20 lever cells: SUBJECT pcrec-harness accepts 20/20, shipped pcrec refuses 20/20;
  `--harness=no-req-set-lead` and a public-axis spelling `--harness=no-prefilter` refused by pcrec-harness (no
  lever for the dropped alias or kept axes). 40 compiles.
- `.rxt` config `pcrec` line: `-fno-possessify` and `-fno-req-set-lead` refused loudly by both SUBJECT binaries
  ("unknown option ... in the `pcrec` line of target 'g'"); kept `-fno-cls-pack` accepted; a `--harness=` lever on
  that line is refused by pcrec-harness too (as at BASE). 12 runs.
- `lib/pcrec.h`: exactly the 21 names leave (token diff of every `PCREC_[A-Z0-9_]+`, BASE vs SUBJECT: 21 removed,
  0 added); goal-1 greps 62->41 and 58->37 hold; `pcrec_options` field declarations and every entry prototype
  unchanged.
- Library intake (F18): a C probe linked to each tree's libpcrec.a, 3 patterns x 21 freed bits: SUBJECT output
  byte-identical to default 63/63 (freed bit ignored, never echoed); BASE echoed bits 12/50 in `.flags`.
- `--help`/usage text byte-identical BASE vs SUBJECT (256 lines; it never listed the demoted spellings).
- Spec/guide/README/examples/lib/cli: 0 demoted spellings, 0 removed macros, 0 `--harness=` spellings in
  docs/spec (the Q2 spelling-free rule holds); `--list-axes` shipped == pcrec-harness listing (byte-identical).
- `--emit-facts` deny tokens: identical BASE vs SUBJECT default on 3 fact-gated patterns (no deny under default).
- studies/ (14 scripts/C files name a demoted spelling or macro, e.g. revend_twin/run_q1.sh, n1budget/
  n1_measure.c): reference-only, never built; break LOUDLY on re-run (unknown option / undeclared macro). tools/
  hits are the dated `tools/review/out` census snapshots. memfn: comments + the CONTRACT-4 (a) string only; the
  kit has no CLI of its own that takes a pcrec spelling.
- Minimum witness: one-pattern `'(?>ab|a)c'` (`--features all`) for the `.flags` 4096 -> 0 move.

## End

CRITIC COMPLETE

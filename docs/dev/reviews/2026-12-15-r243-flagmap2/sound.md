# CRITIC sound: flagmap2 (r243)

## Findings

### SOUND-1 CONFIRMED (design/doc; effort XS; blast: 1.0 claims, 6.1 row 1) `key == bit` is NOT refused by the default build
1.0 says `mask | key`, `mask & key`, `key == bit` "with an OR (constraint violations, every gcc)" are refused. Prototype
(sound/proto, types/macros from 1.0/1.1 text): `k == PCREC_NO_REVDET`, `k == (A|B)`, `k != bit`, `k < bit`,
`if (k == PCREC_BIT(3))` all compile with ONLY `warning: comparison between pointer and integer` (an unconditional
pedwarn, no -W flag) under the tree's default `-O2 -g -Wall -Wextra -std=gnu11` AND `-std=c11`; refused only under
`-Werror` (make strict's flags). `mask|key`, `mask&key` are hard errors (held). Expected: refused; observed: default
build PASSES, the compare is silently always false (an address never equals a bit). Consequence: 6.1's row "an internal
key in a public mask, walk, COMPARE or assert -> goes red: the COMPILER (BUILD-REFUSED rows)" is wrong for compare:
a BUILD-REFUSED row's tree is built by `make -C tree all` (run_sabotage_matrix.sh:1981, default flags), so a
compare plant would read `**UNDETECTED -- THE SABOTAGED TREE BUILT**`. Only `make strict` (per commit, CI) catches
it. Fix: say so in 1.0 ("a warning, refused by make strict"), keep compare OUT of the BUILD-REFUSED population (or
make its row's command strict). r241 F3/F12 class (whole-key compare). Repro: sound/proto/matrix.txt rows C03*, N11, N17.

### SOUND-2 CONFIRMED (check/maintenance; effort XS: one `#undef PCREC_XAXIS` line in axes.def; blast: the `#error` guard + one BUILD-REFUSED row) The `#error` guard fires only on the FIRST includer per translation unit
1.1: "`axes.def` opens with `#ifndef PCREC_XAXIS / #error`" and "the `#error` makes the count self-checking". The
text never says axes.def `#undef`s PCREC_XAXIS at its end (today it `#undef`s only PCREC_AXIS, axes.def:263). Then
a second includer in the same TU INHERITS the previous includer's definition: prototype C10d (two includes in one
TU, the 2nd defining only PCREC_AXIS) builds with rc=0 under default AND `-Werror` flags; C10c (2nd includer
redefines PCREC_XAXIS without #undef) is only `warning: 'PCREC_XAXIS' redefined` under the default build.
Multi-include TUs today: axes_dump.c (:208, :232, :238), compile.c (:110, :123), plus the new internal.h
generator that every TU sees first. So the BUILD-REFUSED row "an axes.def includer without PCREC_XAXIS" (6 C1)
can only fail if planted at a first-in-TU includer; planted at axes_dump.c:232/:238 or compile.c:123 it builds
(UNEXPECTED). Not a public-bit corruption (an inherited EMPTY definition is the right meaning for most includers),
but the claimed self-check is false. Fix: axes.def ends `#undef PCREC_XAXIS` (and the generator in internal.h
`#undef`s after use); the BUILD-REFUSED row names a NON-first includer (the strong plant). Repro: proto/mix/C10c,C10d.

### SOUND-3 CONFIRMED (answer-risk on the DEFAULT ladder/dial, silent under the default build; effort S; blast: A7, A8 = 13 fit rows + 5 tune rows) Retyping a POSITIONALLY-initialized deny cell to `PcrecDenyWrite` shifts every later cell
1.3 items 2/3 retype `PcrecTuneRow.deny_flags` (internal.h:8748) and `FitSets.flags_or` (compile.c:971) from
`uint64_t` to `PcrecDenyWrite { uint64_t flags_or; PcrecXSet xdeny_or; }`. Both tables are POSITIONAL today:
`fit_rungs[]` `.sets = { DD, CR, SDR, flags_or, carry, latch, restart, comp }` (13 rows, `grep -c '\.sets = {'
src/core/compile.c`), `TUNE_TABLE[5]` `{ pos, token, bar, thr, vmc, deny_flags, part, x, y }` (tune.c:76-110). With
brace elision, a row left as written puts its `carry` cell into `xdeny_or.bits`, `latch` into `carry`, `restart`
into `latch`, `comp` into `restart` and zeroes `comp`. Prototype C12 (run, sound/proto/c12main): row
`{ KEEP, KEEP, KEEP, 0, 1u, true, false, COMP_OFF }` reads back `xdeny_or.bits=0x1 carry=1 (from `true`)
latch=0 restart=1 (from COMP_OFF) comp=0`, i.e. a carry figure becomes INTERNAL KEY x0 denied on the retry (x0 = the first demoted axis) and the
compound/restart cells move: default artifacts that reach a ladder rung change (goal 2). gcc 15.2 default flags:
rc=0 with `-Wmissing-braces`/`-Wmissing-field-initializers` WARNINGS only (C12, C13, gnu11 and c11); `-Werror`
refuses. So 1.0's "each [site] is NAMED BY THE COMPILER" holds only under make strict; the design names neither
table's initializer style nor the rewrite. Mitigation that exists: the per-commit `make strict` and the identity
gate. Fix: 1.3 states the 13 `.sets` rows and the 5 TUNE rows are rewritten DESIGNATED (or `deny` is built by a
`PCREC_DENY_WRITE(flags, XKEY...)` macro) in C1, and states that a struct-typed member in a positional table is
refused only by strict. Also: the text gives no spelling for a `PcrecXSet` value in a STATIC initializer
(`pcrec_xset_add` is runtime; a static `{ .bits = 1u << PCREC_XI_PREMUL_TABLE }` reads `.bits` outside the
FLAG-ACCESS block = rule 2): name the constant-set macro. r241 F19 relates (the one write record).

### SOUND-4 CONFIRMED (answer-risk on a PUBLIC flag, silent; effort XS; blast: facts.def deny column, `pf_deny[]`) "the same integer-constant `_Static_assert`" on facts.def's deny cell cannot be the same, and the obvious ICE-only forms pass an address
1.0 item 1 closes the facts.def cast (`facts.c:46`, `[PF_##ID] = (uint64_t)(deny)` in a STATIC initializer) with
"the same integer-constant `_Static_assert` on its `deny` cell". (a) Today a `PCREC_XKEY` pasted into that cell is
ACCEPTED silently in all four flag sets (prototype N02b/N02c rc=0, no warning): gcc folds `(uint64_t)&row` as a
relocatable constant, and `flag_access_check.py` rule 3 cannot see it (the cast names the macro parameter `deny`,
never `PCREC_XKEY`). At run time `pcrec_flags_masked(cx->opt->flags, <address>)` (facts.c:176) then denies the fact
whenever the caller set any PUBLIC flag whose bit happens to be set in the row's address: a silent, link-layout-
dependent public-flag mis-read. (b) The compile.c single-bit assert cannot be reused verbatim: facts.def has
TWO-BIT public cells (`PCREC_NO_REQ_BYTE | PCREC_NO_REQ_RUN`, 2 rows: awk of field 5). (c) The natural
"is it an integer constant" forms are FOLDED by gcc 15.2 and pass with an address: C11 FORM 2 `D == D` rc=0 silent;
FORM 3 `(D | 1) != 0` and FORM 4 `D >= 0` rc=0 with a -Wtautological-compare / -Wtype-limits warning only. A form
whose value depends on the address IS refused (`expression in static assertion is not constant`), e.g. the
at-most-two-bits form (C14: public two-bit cell passes, planted key refused). Fix: 1.0 names the facts.def
assert's exact form (value must depend on every bit of the cell; e.g. at-most-two-bits, or a popcount bound),
and adds it to the BUILD-REFUSED rows ("a `PCREC_XKEY` in a facts.def deny cell"). r241 F1 class (`pf_deny` was
named there).

### SOUND-5 CONFIRMED (doc/design; effort XS; blast: 1.0 item 1, 1.1, 6.1) The cast rule is numbered twice and is blind to every cast the census names; the key table's linkage is unstated
(a) 1.0 item 1 says `flag_access_check.py` "gains rule 4"; 1.1 and 6.1 say "rule 3". (b) The rule matches "an
integer cast of an expression naming `PCREC_XKEY`, `xdeny` or `xkey`"; all 11 cast lines of 1.0's census are casts
of an X-MACRO PARAMETER (`(uint64_t)(dm)`, `(uint64_t)(fm)`, `(uint64_t)(deny)`), whose text never names those
words, so the rule sees none of them; their real guards are compile.c:117-124's assert (axes.def; works,
prototype C09) and the not-yet-specified facts.def assert (SOUND-4). 6.1's "blind: an explicit integer cast: rule 3"
should say rule 3 covers NEW hand-written casts only. (c) `pcrec_xaxis_rows[]` is generated in "`internal.h` /
`compile.c`": the text does not say it is defined ONCE with external linkage (extern declaration in internal.h,
definition in one .c) nor that `PcrecXAxis` is complete in internal.h (`&rows[i]` needs a complete element type).
A `static const` array in internal.h would compile everywhere and give each TU its own copy, so `k == PCREC_XKEY(X)`
across TUs is silently false; `pcrec_xset_has` stays right only if it reads `k->n`, never the address. Fix: one
sentence each (extern + one definition; set primitives index by `k->n`).

## r241 status

F1: FIXED (mechanism) - 1.0/1.1: a key is a pointer, so OR/AND with a word is a hard error in every flag set (proto C01, C02, C05*, N14, N15: rc=1 default, strict, gnu11, c11); `axis_bits`'s includer defines PCREC_XAXIS empty (no key reaches the mask); `pf_deny` keeps only the public column (+ `pf_xdeny`, 1.2 F); memfn's OR becomes a set (A6). Residual: a key PASTED into facts.def's public cell is still accepted through `(uint64_t)(deny)` until the promised assert exists, and its natural forms fold (SOUND-4).
F3: FIXED (mechanism) - 1.4: renderers take `(uint64_t deny, PcrecXSet xdeny)`; the 64-bit walk and `bit_of` see only `PCREC_AXIS` cells (includers define PCREC_XAXIS empty), an internal key renders as one unit from its row; a key cannot be walked as bits (it is not an integer; `(uint64_t)` casts are only on PCREC_AXIS cells, which compile.c:123 keeps key-free, proto C09).
F4: FIXED - 1.0/1.1: the single-bit assert stays unchanged and now also REFUSES a key in a PCREC_AXIS cell (proto C09: `expression in static assertion is not constant`, rc=1 in all four flag sets); the two-bit plant is a BUILD-REFUSED row (6 C1) and can fail under `make all`. Caveat on the sibling row "includer without PCREC_XAXIS": SOUND-2.
F12 (lowest-bit half): FIXED - 1.2 F: `PfWhy` stores the whole public mask (no `d & (~d + 1)`) plus the internal key as a `PcrecXKey`; a key is never decomposed (not bits). Holds while no facts.def row needs TWO internal keys (today the 2 demoted cells are single: start_anchor/vm-anchor-bound, end_window).
F18 (intake mask, mechanism only): FIXED - section 2: `defo.flags &= PCREC_FLAGS_KNOWN` at compile_driver's `defo = *opt` (compile.c:2194); every public entry (pcrec_compile x3 :4055/:4071/:4085, pcrec_emit_ir, pcrec_emit_facts facts_dump.c:230, callouts_dump.c:151, compound parts via `o = *parent`) reaches compile_driver; KNOWN is an OR of public keys, which a pointer key cannot join (error); every public flag macro is a `PCREC_BIT(n)` (62 uses, 58 distinct, `grep -c 'PCREC_BIT(' lib/pcrec.h`; no raw `1ULL<<`), so the checker's parsed set and KNOWN describe the same population.

## PROBED-AND-HELD

Prototype: sound/proto/ (xk.h = 1.0/1.1 types and primitives from the text; axes.def with PCREC_AXIS + PCREC_XAXIS rows and the #error guard; rows.c = pcrec_xaxis_rows[] in its own TU; mix/*.c = one mix each). Matrix 39 mixes x 4 flag sets (default `-O2 -g -Wall -Wextra -std=gnu11`; strict = + `-Wshadow -Werror`; same with `-std=c11`) = 156 gcc -fsyntax-only, gcc 15.2.0; table in proto/matrix.txt, diagnostics in proto/out/. Plus 18 more probes (C10d x2, C11 x4, C12/C13 x8, C14 x2, c12main x1, base x1): 175 gcc invocations total, 0 pcrec compiles. std=gnu11 vs c11 never differed.
CLAIMED REFUSALS that HOLD as hard errors in all four sets: `mask | key` (C01), `mask & key` (C02), `pcrec_opt_has(opt, key)` (C04, -Wint-conversion is an error on gcc 15), key into a uint64_t column of a static initializer (C05), local (C05b), member (C05c), return (N14), `pcrec_flags_without(fl, key)` (N15), `flags |= set` (C06), `set == set` (C07), `set` in a boolean context (C08), key in a PCREC_AXIS row under compile.c:117-124's assert (C09), includer missing PCREC_XAXIS when first in its TU (C10, #error), `switch (key)` (N10), `c ? bit : key` (N08/N08b, -Wint-conversion error).
CLAIMED REFUSAL that is WARNING-ONLY by default: `key == bit`, `key == (A|B)`, `key != bit`, `key < bit` (SOUND-1).
NOT CLAIMED, accepted (all four sets, rc=0): explicit `(uint64_t)` / `(uintptr_t)` cast incl. in a static initializer (N02, N02b, N02c; SOUND-4 for the facts.def site), `!key` (N03), `key ?: j` (N04), memcmp of a carrier (N05), key == 0/NULL (N06), `bool b = key` (N09), `_Generic` (N12, no such site in src), key + 1 (N13), `fl | s.bits` (N16: rule 2's job), a key from ANOTHER TU in a static pointer column (N07: correct, an address constant), PCREC_XKEY in a PCREC_AXIS row as seen by the 7 non-assert includers (C09b: accepted; safe because compile.c:123 refuses the same row in the same build). Semantically harmless where accepted: NULL = no key, memcmp/equality of the same row address is identity within one image (SOUND-5 c for the static-copy caveat).
Varargs: `printf("%llx", key)` and `printf("%x", set)` are -Wformat warnings only (N01, N01c; strict refuses); an unattributed varargs function accepts a key silently (N01b) but every in-tree printer of a deny cell is format-attributed (pcrec_sb_printf internal.h:765, pcrec_sb_fragf :904, cli_err cli/main.c:59).
BUILD-REFUSED rows of 6 C1, under the runner's own command (`make -C tree all CC=$CC`, run_sabotage_matrix.sh:1981, default flags, box gcc 15.2): two-bit public dm in PCREC_AXIS -> CAN fail (existing assert); PCREC_XKEY in a PCREC_AXIS row -> CAN fail (C09); includer without PCREC_XAXIS -> CAN fail ONLY at a first-in-TU includer (SOUND-2); `pcrec_opt_has(cx->opt, PCREC_XKEY(...))` -> CAN fail on gcc >= 14 (C04; on a gcc 13 host, e.g. a stock ubuntu-24.04 image, it is a warning and the row reads UNEXPECTED); `flags |= cx->xdeny` -> CAN fail (C06). A compare row would NOT fail (SOUND-1).
Census (sound/census.md): 8 axes.def includers (all named by 1.1), 8 facts.def includers, 4 OR-mask families, 2 walks, 2 whole-word compares, 1 assert, 6 truthiness sites (3 named as vigilance, ctxnode.c:265 is A4's evaluator, compile.c:1913/:92 hold public keys only), 1 memcmp (harness_any: a new member joins by design, held), 0 hash, 0 sort, 0 _Generic over a deny column, 3 serializations (list-axes, emit-facts, .flags stamp) all covered by 1.4. Not named by the subject: the positional initializers of the two RETYPED carriers (SOUND-3), the two-bit facts.def cells (SOUND-4), the multi-include TUs (SOUND-2). Positional rows of carriers that GAIN a pointer member (DfaCand `.c = {name, deny, applies}`, revend_forms, pcrec_look_rows, memfn deny_map): an inserted PcrecXKey would receive a function pointer or an enum (incompatible-pointer-types / int-conversion: errors on gcc 15), so a shift there is loud, held; appended at the end it is only -Wmissing-field-initializers (strict).
facts.def's text parser (run_facts_checks.sh:149 awk field $6 = owner): a new `xdeny` macro parameter inserted before `owner` moves the field; the check fails LOUDLY ("owner '0' does not exist"), not silently: held, but the build lane should append the parameter or re-aim the awk (and facts.def's header "the sixth field").

## End

CRITIC COMPLETE

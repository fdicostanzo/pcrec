# CRITIC contract: u3flip (r232)

## Findings

### CONTRACT-1 — tuning.md §2.32¶3: the edited paragraph keeps a sentence the flip made false ("vm" under the denial), and its new "only where" list leaves out the attempt-form exclusion
CONFIRMED. Severity: doc (caller contract, D80). Effort: one sentence. Blast radius: §2.32¶3 alone (§2.57¶2 cites "§2.32¶3's shape").
- The subject rewrote ¶3's second sentence but kept its last one: "`<PREFIX>_ENGINE` (`"vm"` under the denial, `"dfa"` without) is the observable consequence." The rewritten second sentence itself says that under `-fno-ctx-node` alone a one-character lookaround still compiles to the DFA. Repro (SUBJECT build/pcrec): `-p rx --features lookaround -fno-ctx-node --pattern '(?<=a)b'` gives `RX_ENGINE "dfa"`, `RX_DFA_PREFILTER "handoff"`. BASE gives `RX_ENGINE "vm"` for the same command, so the subject made the sentence false. Expected: something like "`"vm"` only where row 2 passes the lookaround as well".
- The new "it reaches the VM only where row 2 does not take it as well (its deny `-fno-long-lookaround-dfa`, `-fprefilter`, or a body outside row 2's `applies` cell)" is incomplete. Row 2's own action cell (§2.32¶1) sends a product LOOKBEHIND beside the attempt form to the VM. Under `-fno-ctx-node` that applies to a one-character lookbehind: `--features lookaround -fno-ctx-node --pattern '^a(?<=a)b'` gives `RX_ENGINE "vm"`, `RX_ENGINE_WHY "(\?<=...) at pattern offset 2"`, and with `--engine=dfa` it refuses `(?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 2)`. The default compile is `"dfa"`. The island refusal (¶5) is a third exit the list does not name. A fix: "... or a shape row 2's action cell excludes (an attempt-form lookbehind; the Unicode-`\b` island, ¶5)".
- The ¶3 example that IS given does reproduce verbatim: `(?<=a)b --features lookaround -fno-ctx-node -fno-long-lookaround-dfa --engine=dfa` -> rc=1 `pcrec: (?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 0)`.

### CONTRACT-2 — `--list-axes` still prints "reached only under --harness=product until U3" on the `seed` axis's `primed` row
CONFIRMED. Severity: doc (caller-observable listing; D80, D174). Effort: one string (src/dump/axes_dump.c:116, the `seed`/`primed` row's applies text). Blast radius: the `--list-axes` TSV and any reader that pins it. Check whether tests/registry pins this text. If it does, that pin moves too.
- Repro: `worktrees/crit-u3flip/build/pcrec --list-axes | grep -P '^seed\t1'` ends with "([CHECKERS] U2e-2 (a); reached only under --harness=product until U3)". BASE prints the same text.
- The subject retired the lever (harness_levers.def row deleted, so `pcrec-harness --harness=product` no longer exists) and made the default compile select `primed`. It rewrote registry.md §6¶3b to say so: "`primed` is reached by a compile whose lookaround the DFA hosts as a checker product (`tuning.md` §2.32 row 2; `-fno-long-lookaround-dfa` removes it)". But the live listing that §6¶4 calls the same row's hand-authored `applies` was not edited. The ctx-node axis's `product` row WAS edited (ctxnode.c:190). Its sibling text in axes_dump.c was missed.
- The binding grep could not catch this. Step 4c's grep, `git grep -l -- 'harness=product' -- tests scripts`, does not cover src/. `git grep -n 'harness=product' e4117230d -- src` finds two hits: axes_dump.c:116 (this finding) and src/ir/dfa.c:3538, a comment that is out of the contract tier.

### CONTRACT-3 — two contract-tier sentences the subject did not edit are now false: lib/pcrec.h's `PCREC_NO_CTX_NODE` comment, and cli.md §1.18¶1's list of engine-changing flags
CONFIRMED. Severity: doc (D80: lib/pcrec.h is the only public header; cli.md is spec). Effort: two sentences. Blast radius: the public header's comment and cli.md §1.18¶1.
- lib/pcrec.h, the comment above `#define PCREC_NO_CTX_NODE PCREC_BIT(35)`: "Denied, every lookaround keeps its VM sub-match lowering — the program this compiler emitted before abi 46." After the flip, a lookaround that row 1 would take is taken by row 2 when row 1 is denied, and row 2 is the checker product on the DFA. tuning.md §2.32¶3, as the subject rewrote it, says exactly that. Repro: `build/pcrec -p rx --features lookaround -fno-ctx-node --pattern '(?<=a)b'` gives `RX_ENGINE "dfa"`. BASE gives `"vm"` for the same command. Expected text: "Denied, such a lookaround takes the next row of the lowering table (§2.32 row 2, the checker product, unless `-fno-long-lookaround-dfa` also denies it, when it keeps its VM sub-match)".
- cli.md §1.18¶1: "most are byte-identity-safe controls for a differential, `-fno-splice-calls`, `-fno-atomic-discharge` and `-fno-ctx-node` can change which engine a pattern gets". That was true at BASE. There `-fno-long-lookaround-dfa` moved nothing without the lever (old §2.57¶2: "without that lever the flag changes no artifact"). At the SUBJECT it is the flag that moves the most engines: 542 of 6,227 corpus rows go vm->dfa between its arms (coordinator's dual identity). Meanwhile `-fno-ctx-node` alone now moves an engine only through row 2's exclusions (CONTRACT-1). The list should name `-fno-long-lookaround-dfa`.

### CONTRACT-4 — D207: the 116 -> 117 bump's stated ground does not hold under D207's own text; on that text the bump looks not owed, or at least owed for a reason the entry does not give
SUSPECTED (a ruling question for the manager, argued against D207 at efde36746). Severity: design (no answer moves; the cost is a bench re-key and a precedent). Effort: the manager rules; then either reword the abi_changelog entry or drop the bump (4b's three commits). Blast radius: the abi number, every reader of it, and the (B) pin.
- The abi_changelog entry names two INTERFACE items. (1) "the priming walk's file-scope declarations (`<prefix>_prime_<side>` and its `_class`/`_next`/`_sync` tables, 3d-A's, until now lever-only)". (2) "the `<PREFIX>_ENGINE_SEL` value `"declined-lookaround-dfa"` on a default artifact".
- On (1): in the emitted file these are all `static`, which is internal linkage. Probe: `build/pcrec -p rx --features lookaround --pattern '(?<=abc)d+x'` gives `static const unsigned char rx_prime_fwd_class[256]`, `rx_prime_fwd_next[16]`, `rx_prime_fwd_sync[256]` and `static inline unsigned rx_prime_fwd(...)`. Nothing is added to rx.h, and no new comment block or macro appears (the `#define RX_` set holds only existing names). D207's Decision: abi "does NOT step for a change that only alters which matcher program, or what program text, a pattern gets (selection, a fix, an optimization)". The flip is a SELECTION change by definition (4a: "the admission gate drops the lever term"). A static table plus a static inline function inside the program is program text, the same kind as the start-byte, twin and edge tables that D207's context names as non-steps (K177, K179, L2). The design's own 4b bracket (R/step4.md) states D207's reading ("under which a program table alone does not step abi"). It cites `<prefix>_prime_<side>` only as an example of something a step-4 revision would have to RE-DERIVE, and that revision never happened: the 4b text at SUBJECT still reads "(114 today ...)".
- On (2): `"declined-lookaround-dfa"` was already a member of the documented value set at BASE: `git show b95e667b9:docs/spec/match_api.md` §6.3.3 has the `"declined-lookaround-dfa"` row. D207 lists "stamp macro names and their value sets", and the documented set did not change. What changed is which artifacts a shipped `build/pcrec` stamps with it, and that is again selection.
- So either (a) the bump is not owed under D207, and 4b's three commits should go, with (B) re-pinned at 116 per D207's "RE-PIN of (B) ... at the SAME `abi`". Or (b) the manager reads "value set" as "the values a shipped compiler can emit" (step 3 added the value under the lever with no bump, since it landed before D207), and the entry's item (1) should be dropped as a ground. Either way the recorded ground names an item that D207 says does not step. A reader of this entry will cite it as precedent that a new static program table steps abi, against D207.
- Readers (D94), checked: every abi reader I found reads 117. src/gen/emit_dfa.c `PCREC_ARTIFACT_ABI 117`; tests/codegen/run_codegen_tests.sh `ABI_EXPECT=117`; match_api.md §1 guard text (`!= 117`, `(abi 117)`, `PCREC_RX_ABI_H 117`), §6 row 1 and §6¶17; run_recursion_identity.sh FILEPIN/ABASEPIN f1f00d1eb; S693's `SAB_AFTER` is 116, the base, as its re-aim comment says. `git grep -E '\b116\b'` in abi contexts over src lib cli docs/spec tests/codegen tests/registry scripts found nothing else that was missed.

### CONTRACT-5 — step 4's spec-hunk list item "pcre2_compliance's lookaround engine lines (via the compliance-refresh skill)" was not done; the compliance doc still says the lookaround module is VM-only and the DFA sees a lookaround "only as a PREFILTER"
CONFIRMED (the hunk is absent: `git diff --stat b95e667b9 e4117230d -- 'docs/pcre2_compliance*'` is empty). Severity: doc (the D26/compliance tier, caller-facing). Effort: one annotation through compliance-refresh, i.e. edit docs/pcre2_compliance_annotations.txt and regenerate with tests/registry/compliance_section.py --write-annotations. Blast radius: docs/pcre2_compliance.md "Lookaround" section, and possibly the six construct rows' `vm` engines cell.
- docs/pcre2_compliance.md, generated annotation **`(?=...)`**: "the module is VM-only (every row carries `ENGM_VM` and SR-8 stamps it) ... The DFA still sees a lookaround — `src/ir/nfa.c` lowers it to an EPSILON — but only as a PREFILTER; that erasure is sound as a filter and would be a miscompile as a machine, and the VM_ONLY stamp is the only thing between the two readings." At SUBJECT the default `(?<=ab)c`, `(?!ab)c` and `(?=a?)b` are `RX_ENGINE "dfa"` (run above). The DFA hosts the lookaround as a MACHINE (the checker product), not as an erased prefilter, for 542 vm->dfa corpus movers. The text was partly stale already (row 1's context node, since abi 46). The flip makes it wrong for the module's main population.
- The six construct rows (`(?=...)` through `(?<*a)`) still carry `vm` in the engines column. That matches pattern_language.md §7.4's table, which §7.4¶1 now explains, so I hold the column itself. The prose annotation above has no such explanation.
- The design names this hunk explicitly (R/step4.md, "Spec hunks": "pattern_language.md §7.4¶1's engines column and pcre2_compliance's lookaround engine lines (via the compliance-refresh skill)"). Only the first half was done.

### CONTRACT-6 — limits.md §3.1¶5's worked give-up example no longer reproduces: by default `(?<=a{1,254}b)` is now a DFA and never gives up
CONFIRMED. Severity: doc (D80; this is the "moved RX_ENGINE values (A-VERDICT, a D80 event)" item of step 4's spec-hunk list). Effort: qualify the example ("under `--engine=vm`, or `-fno-long-lookaround-dfa`") or add the default's behaviour beside it. Blast radius: limits.md §3.1¶5's three figures. It also qualifies the abi_changelog sentence "No answer moves" (below).
- Spec text: "`(?<=a{1,254}b)` on a subject of `a`s answers no match up to 7,889 bytes at the default budget and gives up with `PCREC_ERR_STEPS` from 7,890 bytes (from 30,843 at `a{1,127}`, 473,507 at `a{1,32}`), where libpcre2 answers no match."
- Repro: `build/pcrec -p rx --features all --pattern '(?<=a{1,254}b)'`, linked with a driver that calls `rx_search(s, n, 0, caps)` on n bytes of `a`. Results (`rc`, engine from `rx_info.engine`):
  - BASE: n=7889 rc=0, n=7890 rc=-2, n=100000 rc=-2, all `vm`. This matches the spec.
  - SUBJECT: n=7889, 7890 and 100000 all rc=0, `dfa`.
  - `(?<=a{1,127}b)`: BASE rc=-2 at 30,843; SUBJECT rc=0, `dfa`.
  - `(?<=a{1,32}b)`: BASE rc=-2 at 473,507; SUBJECT rc=0, `dfa`.
- The paragraph's first sentences describe the VM's charging, which is still true on the VM. Its example now holds only under `--engine=vm` or the deny. The default moved from a give-up to libpcre2's answer, an improvement. But it is a caller-observable change that the spec does not state. It also contradicts the abi_changelog entry's "No answer moves", unless a give-up is not an "answer" (match_api §3.1 treats give-ups as their own outcome). The changelog should say "no answer moves; give-ups on the moved patterns may become answers", or something equivalent.

### CONTRACT-7 — tuning.md §2.35¶1a's two stamp examples are VM-hybrid stamps that the default compile no longer emits: both patterns are now DFA artifacts with no `<PREFIX>_VM_RESEED`
CONFIRMED. Severity: doc (D80, the moved-RX_ENGINE spec item). Effort: re-pick two witnesses whose lookaround row 2 does not take (or add `-fno-long-lookaround-dfa`). Blast radius: §2.35¶1a. It is likely the representative of a CLASS: every spec example that quotes a VM-only stamp (`_VM_RESEED`, `_VM_PREFILTER`, `_VM_START_SCAN`, frame counts) for a pattern whose only VM need was a row-2 lookaround. My sweep of the backticked lookaround patterns found 61 that moved vm->dfa. I read the context of each that states a stamp. This finding and CONTRACT-6 are the ones I found false; the held ones are listed under PROBED-AND-HELD.
- Spec: "`x{1,5}bar(?=baz)` has prefilter `handoff` and reseed `clamped`): ` (?=the)` under `-e utf8` ... reads `adaptive-dense`".
- Repro (`-p rx --features all`):
  - BASE `x{1,5}bar(?=baz)`: `RX_ENGINE "vm"`, `RX_VM_PREFILTER "hybrid"`, `RX_VM_RESEED "clamped"`, `RX_DFA_PREFILTER "handoff"`.
  - SUBJECT `x{1,5}bar(?=baz)`: `RX_ENGINE "dfa"`, `RX_DFA_PREFILTER "handoff"`, with no `RX_VM_RESEED` at all.
  - BASE `-e utf8 ' (?=the)'`: `RX_VM_RESEED "adaptive-dense"`.
  - SUBJECT `-e utf8 ' (?=the)'`: `RX_ENGINE "dfa"`, no `RX_VM_RESEED`.
- The paragraph is about the hybrid ("the hybrid starts inside an armed step block"). A reader who runs its examples finds no hybrid. Adding `-fno-long-lookaround-dfa` to both examples restores BASE's program bytes (coordinator's identity B), so the stamps reproduce under it.

### CONTRACT-8 — pattern_language.md §4.5¶1's account of how a `vm` construct reaches `--engine=dfa` omits the checker product, which is now the main route for lookarounds
CONFIRMED (text vs binary). Severity: doc (D80). Effort: one clause. Blast radius: §4.5¶1 (and §1.4¶1's `engines` definition, which points to §4.5).
- Spec: "a DFA, which cannot run captures or any `vm` construct ... Some `vm` constructs are rewritten when the pattern allows an exact equivalent the DFA can run ... The rewrites and their deny flags are `tuning.md` §2.8 and §2.9."
- At SUBJECT the lookaround constructs (engines cell `vm`, §7.4) run on the DFA by default through §2.32 row 2, whose deny is §2.57. That is neither §2.8 nor §2.9. Repro: `-p rx --features all --engine=dfa --no-captures --pattern '(?=.{0,5}b)a'` gives rc=0, `RX_ENGINE "dfa"`. BASE refuses the same command with `(?=...) requires the VM engine, which --engine=dfa excludes (pattern offset 0)`. The paragraph's own examples still reproduce: `(?=.*b)a` is refused with shape 4 at SUBJECT, because the body has an unbounded repeat and row 2 does not take it. A reader following "the rewrites and their deny flags" to find why `(?=.{0,5}b)a` compiles, or how to stop it, is sent to the wrong two sections.
- §7.4¶1 (subject-edited) states the new fact correctly. §4.5¶1, its general statement, is the sentence that was missed. Expected: "... are `tuning.md` §2.8 and §2.9; and a lookaround the DFA hosts directly (§2.32's lowering table, denied by `-fno-ctx-node` / `-fno-long-lookaround-dfa`)".

### CONTRACT-9 — cli.md §1.9¶7's offset rule for the Unicode-`\b` refusal is now false for the class the flip moved: the default refusal is at the LOOKAROUND's offset, not "the offset of its leftmost Unicode word context"
CONFIRMED. Severity: doc (D80; D206 (4) ruled the offset move "declared", and this paragraph is where the offset rule is stated). Effort: one clause in cli.md §1.9¶7 (and a pointer to tuning.md §2.32 row 2's island exclusion). Blast radius: cli.md §1.9¶7, which tuning.md §2.11¶8 and §2.32¶5 cite.
- cli.md §1.9¶7: "under `-e utf8` such a pattern is REFUSED, at the offset of its leftmost Unicode word context, where it also needs the VM (captures requested ...; a VM-only construct such as `\K` or a lookaround the DFA cannot carry; `--engine=vm`)".
- Repro (`-p rx --features all -e utf8 --ucp`):
  - `(?<=ab)\bc`: BASE refuses at `(pattern offset 7)` (the `\b`). SUBJECT refuses `a lookaround beside a word boundary over the Unicode word set is not supported yet; restrict the word set with (?aW) (pattern offset 0)`.
  - `\bc(?=ab)`: BASE refuses at offset 0 (the `\b`). SUBJECT refuses at `(pattern offset 3)` (the lookahead), which is neither the leftmost word context nor 0.
- So the default refusal is now at the excluded lookaround's offset, which is what D206 (4) / `island-wording` (b) ruled ("its offset moving 7 -> 0 at the flip (declared)"). But the declaring sentence is in no spec paragraph. tuning.md §2.32 row 2's action cell and ¶5 quote the text without its offset. The paragraph's parenthesis "a lookaround the DFA cannot carry" also no longer describes this class: the DFA CAN carry these lookarounds (row 2); the island exclusion refuses them. `\bc(?=ab)` also shows that "7 -> 0" is only the `(?<=ab)\bc` instance. The general rule is "the offset moves from the leftmost word context to the excluded lookaround's own offset".

### CONTRACT-10 — PRE-EXISTING (not caused by the subject; found on the way, listed for the owner of each)
CONFIRMED each. Severity: doc / maintenance (pre_existing). Effort: one line each.
- (a) match_api.md §6.3.7¶6: "`(?<=foo)bar` states `foobar`, three of whose bytes no match consumes (`<PREFIX>_REQ_HANDOFF` `"-3"`, ¶11)". The default artifact states `RX_REQ_RUN "626172@0"` (that is, `bar`) at BASE (`RX_REQ_HANDOFF "none"`, vm) and at SUBJECT (`"0"`, dfa). Only `--engine=vm` gives `foobar`/`-3` (facts listing: `req_whole_run=666f6f626172 req_landmark_maxoff=-3` under `--engine=vm` on both arms). The sentence needs "under `--engine=vm`", as facts_listing.md §4.1.2 and tuning.md §2.41 already write it.
- (b) tests/codegen/run_codegen_tests.sh, the `ABI_EXPECT` failure message's transition narrative. Its comment says it is "updated FROM §6" at every bump, but it ends at "112->113: [K175] ...". 113->114, 114->115 and 115->116 are missing at BASE, and the subject did not add 116->117. This is the same drift the comment block describes as having happened before (`20->21`/`21->22`).
- (c) cli.md §1.18¶1: "`--work-budget=N` shares the `--flag=value` shape but is a give-up-code axis, which is why it alone is in `--help`". At SUBJECT (and BASE), `--help` also lists `--max-subset-elems=N`, `--max-auto-dfa-elems=N` and `--max-lookaround-dfa-cells=N` (D206's public dial, step 3).
- (d) limits.md §3.3.4a¶3: "`0` means the built-in". That holds for the library field. The CLI spelling refuses it: `--max-lookaround-dfa-cells=0` gives `pcrec: --max-lookaround-dfa-cells wants a positive integer below 2^64 (got '0')`. The sentence should say which surface it describes.

## PROBED-AND-HELD

- SPEC EXAMPLES RUN, SUBJECT build/pcrec. Each reproduced verbatim (stamps / refusal text):
  - §2.32¶3 `(?<=a)b --features lookaround -fno-ctx-node -fno-long-lookaround-dfa --engine=dfa`: the refusal text.
  - §2.32¶5's two texts on `(?<=a)\bc -e utf8 --ucp -fno-ctx-node` (with and without the deny).
  - §2.32 row 2's island text on `(?<=ab)\bc`, `(?!ab)\bc`, `\bc(?=ab)`.
  - Row 2's attempt-form exclusion: `^ab(?<=ab)c` gives `vm` and `RX_ENGINE_WHY "(\?<=...) at pattern offset 3"`; under `--engine=dfa` it refuses with the quoted text.
  - §2.57¶1: `(?<=ab)c` and `(?=a?)b` are vm under the deny alone; `(?<=a)b` stays dfa under the deny and is vm with both flags.
  - §7.4¶1: `(?<=ab)c` and `(?!ab)c` are dfa.
  - §2.32¶2: `(?<=[^a])a -e utf8` is dfa.
  - D206 deny-spelling fact: `(?<!日)本 -e utf8` is dfa by default and vm under the deny.
  - §2.57¶3 / §2.5¶11: `-fprefilter` gives vm.
  - match_api §6.3.4 `"handoff"`: a primed default at K<0 (`(?<=abc)d+x`: `RX_DFA_PREFILTER "handoff"`, `RX_REQ_HANDOFF "-3"`).
  - match_api §9.4¶2: `(?<=..)b -e utf8 -futf-check` on `\xffab` from 2 is refused, and `b` there answers (2,3).
  - match_api §9.3: `(?=)` on `\x80` gives (1,1); on `\x80\x80` gives (2,2).
  - pattern_language §4.5¶1: `(?=.*b)a` is refused (shape 4).
  - match_api §6.3.5 / tuning §2.47¶2: `(?<=ab)cd` gives `RX_DFA_START "end-minus-width"`.
  - facts_listing §4.1.2¶8 examples (`(?<=foo)bar`, `(?<=foo)bar(?=baz)`, `(?<=qz)(?:a.|.a)`, `bar(?=baz)`): identical facts on both arms, default and `--engine=vm`.
- DECLINE / DIAL (D206 (1), (3), addendum 1), all held:
  - `(?<=\d\w{10})\s` gives `RX_ENGINE_SEL "declined-lookaround-dfa"` and `RX_ENGINE_WHY "lookaround DFA: 16388 cells > budget 16384 at pattern offset 0"`. `.engine_why` carries the same text. The WHY appears 2x by default and 3x under `-fcomments`, as the design states.
  - `--max-lookaround-dfa-cells=100000` gives dfa.
  - `=100` and `=16383` are refused RAISE-ONLY with the sibling limits' text.
  - `--help` and `--list-limits` describe it as raise-only.
- `--list-axes` `ctx-node` rows 1-3: row 2's `cli_flag` is `-fno-long-lookaround-dfa`, bit 58, and its `applies` equals tuning.md §2.32 row 2's cell word for word (ctxnode.c:190). Held. (The `seed` row is CONTRACT-2.)
- §2.57¶3a TABLE vs D206 addendum 5 and bench O-127 (pcrec-bench outbox, read-only):
  - All nine rows' patterns equal the bench definitions (bench/lookflip/patterns/*.rx, bench/syntax/export/syntax.rxt, bench/utf8 gen_patterns.py).
  - Regimes and ratios equal O-127 to two decimals: x2.528, 1.177, 1.507, 1.130 (the four named under outcomes (i)/(ii-p)), and 1.164, 1.151, 1.280, 1.079, 4.116 (addendum 5's five, each with the exact cell, regime and arm addendum 5 lists, `end-alt-z-lb` under `-fno-rev-end`).
  - `asr-lb-fixed` = K189 (open in known_issues.md at SUBJECT). [UTF8-RATE] is filed (plan, efde36746).
  - "the same program as `lka-pos`": `item(?= done)` and `item(*pla: done)` differ only in the pattern text (provenance line, `.pattern`, include name).
  - The table does not mark which cells are predicted and which unpredicted. Addendum 5 only asks that they be named "with" the four, so I hold this.
- D206 (2)/(4): the deny spelling and bit (58), row 2 only, row 1 untouched; the island text is one node-free string. Held, with the offset caveat in CONTRACT-9.
- D206 addendum 2: §2.57¶4 "Dial: no cell". Held.
- OWNER QUOTES vs decisions.md at efde36746:
  - D206's owner words, addendum 1 ("size-dial-direction:raise only"), addendum 4 ("parity-naming: b"), addendum 5 ("I say we accept the flip. ...") and D207 ("abi-interface: yes") are each read verbatim at efde36746.
  - The brief's addendum-5 cell list ("lka-verb, lkb-pos x2, end-alt-z-lb under -fno-rev-end, asr-lb-fixed = K189") is the entry's Context/RECORD, not the owner's words. It matches the RECORD.
  - "flip-build-go: go" is not in decisions.md. It is recorded verbatim in plan.md [CHECKERS]'s next line and dev_journal at efde36746.
  - The subject's own texts quote no owner words. They cite D206 addenda 4/5 and D207 by number only.
- ABI READERS (D94): no reader of 116 left in an abi context (see CONTRACT-4's last bullet).
- STEP-4 SPEC HUNK LIST (R/step4.md): §2.32 row 2, ¶2, ¶5 are done (¶3 partly, CONTRACT-1). registry §6¶3b is done (its live listing is CONTRACT-2). pattern_language §7.4¶1 is done. pcre2_compliance is NOT done (CONTRACT-5). Moved RX_ENGINE values are partly done (CONTRACT-6/7).
- Step 4c's binding grep, `git grep -l -- 'harness=product' -- tests scripts`, prints 19 files at SUBJECT, not nothing. Two are the D27 files (accepted state). The other 17 are history comments or retired-lever notes, with no live invocation found. The retire/checks lenses own this; I note it only.
- Compiles: about 470 pcrec compiles in total (the 193-pattern spec sweep x2 arms = 386; the rest single probes). Under the 1,200 budget.

## End

CRITIC COMPLETE

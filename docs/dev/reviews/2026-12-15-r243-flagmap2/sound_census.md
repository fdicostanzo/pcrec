# SOUND census: consumers of a key column or a deny word (at $W = 8d086dcd2)
Derived by grep before diffing against the subject's 1.0 table (NOTE: the 1.0 table was skimmed while
reading the 1.1 type text, before this list was finished; the grep commands below are independent of it).

## axes.def includers (grep -rn 'axes\.def"' src cli): 8 sites, all inside a macro-param `(uint64_t)(dm)` cast or `(dm) &&`
- compile.c:106-110 pcrec_axis_on        runtime compare `(uint64_t)(dm) == deny`      (cast: a key would be ACCEPTED here)
- compile.c:117-123 _Static_assert        single-bit ICE                                 (a key is REFUSED: not constant) [prototype C09]
- cli/main.c:1173-1176 cli_axis_apply     `*flags |= (dm)`                               (a key REFUSED, int-conversion)
- axes_dump.c:206-208 axis_macro_name     `(dm) && (uint64_t)(dm) == v`                  (ACCEPTED) [C09b]
- axes_dump.c:230-232 axis_cli_flag walk  `(uint64_t)(dm) == bit`                        (ACCEPTED) [C09b]
- axes_dump.c:236-238 axis_cli_flag force (fm) compare                                   (ACCEPTED)
- facts_dump.c:71-73 fd_deny_flag         `(uint64_t)(dm) == bit`                        (ACCEPTED) [C09b]
- emit_dfa.c:3527-3529 axis_bits          `| (uint64_t)(dm)` in a const local init       (ACCEPTED) [C09b]
=> only compile.c:123 refuses a key in a PCREC_AXIS cell; it is in libpcrec, always compiled, so it covers all 8.

## facts.def includers (grep -rn 'facts\.def"' src): 8 (facts.c x3, facts_dump.c x4, facts.h x1)
- facts.c:44-47 pf_deny[] `(uint64_t)(deny)` STATIC initializer: a key pasted into the deny cell is ACCEPTED,
  all 4 flag sets [prototype N02b]; no assert guards it today; two-bit public cells exist (req_pieces, +1).
- text parsers of facts.def: tests/codegen/run_facts_checks.sh:129-150 (awk -F',' field $6 = owner) and S299's
  SAB_BEFORE literal: a new macro parameter inserted before `owner` moves field 6 (loud: "owner '0' does not exist").

## OR-of-keys masks / AND
- emit_dfa.c:3527 axis_bits (above); :3519-3522 `kept` (named public macros); :14035 `r->c.deny | l->fact_deny`
- compile.c:2912 `defo.flags |= w->flags_or`; FIT_TRACE compile.c:2108-2112
- memfn_sites.c:45-58 pcrec_memfn_denies / pcrec_memfn_deny_flags
- facts.c:176 `pcrec_flags_masked(cx->opt->flags, pf_deny[f])`
- emit_dfa.c:13336 `cx->opt->flags | cand_nodes[reader].under[slot]`; :10268 `| PCREC_NO_REQ_HANDOFF`; :13369 `w->flags |= PCREC_NO_LANDMARK_WALK`
- clskit.c:853-871 DENY_FLAG[] -> unsigned mask; clskit.c:726, :809 `(in->deny >> row->deny) & 1` (index masks, not keys)
## per-bit walks / lowest-bit
- axes_dump.c:224-233 axis_cli_flag 64-bit loop; bit_of (:244-249) and its callers (deny_cols, emit_kind_row :439-455)
- facts.c:178 `d & (~d + 1)`
## whole-key / whole-word compares
- compile.c:107 (cast), facts_dump.c:71, axes_dump.c:207,231,237 (casts)
- emit_dfa.c:13312 `cand_eval_flags[k] == want` (trace build only)
## single-bit assert: compile.c:117-124
## truthiness of a deny column
- emit_dfa.c:12972, :13092, :13146 `last->c.deny`; ctxnode.c:265 `r->deny &&`; compile.c:1913 `!r->deny` (fit rungs);
  compile.c:92 `deny &&` (pcrec_axis_on); axes_dump.c:206 `(dm) &&`
## memcmp / hash / intern of a record holding a deny column
- cli/main.c:650 harness_any: memcmp of PcrecHarnessOptions vs a static zero (a new PcrecXSet member joins: OK)
- no hash/fnv over flags or deny (grep 'mix|hash|fnv(.*flags|deny)': 0); no qsort comparator reads a deny column
## varargs: every printer of a deny cell goes through pcrec_sb_printf/fragf (format(printf) attribute, internal.h:765,904):
  axes_dump.c:233 snprintf of spellings; facts_dump.c:76 "0x%llx" of a cast bit; emit_dfa.c:3532 `.flags = %lluULL`
## union / _Generic over a deny column: none (_Generic only at limits.c:82, pcrec_options fields)
## sort/compare of rows by deny: none
## serialization of a key column to text: --list-axes deny_macro/deny_bit/cli_flag (axes_dump.c), --emit-facts deny: token,
   rx_info .flags (emit_dfa.c:3532), FIT_TRACE stderr (compile.c:2108)
## tables copied by value / POSITIONAL initializers of a deny column (the retype hazard)
- compile.c fit_rungs[] `.sets = { DD, CR, SDR, flags_or, carry, latch, restart, comp }`: 13 POSITIONAL rows
- tune.c:76-110 TUNE_TABLE[5]: POSITIONAL rows, deny_flags followed by 3 int cells
- emit_dfa.c dfa_reprs/CandRow `.c = { name, deny, applies }` positional; revend_forms[] positional;
  pcrec_look_rows[] positional; memfn deny_map[] positional; clskit DENY_FLAG[] designated
- compound.c:72 `o = *parent` (pcrec_options by value); compile.c:2194, :4124, facts_dump.c:216, callouts_dump.c:143 `defo = *opt`
- emit_dfa.c:13367-13370 `*w = *saved; w->flags |= ...` (counterfactual world copy)

## diff against the subject's 1.0 census table and 1.2
- Named by the subject and found here: all 8 axes.def includers; the cast lines; :14035; FIT_TRACE; memfn; facts.c:176/178;
  bit_of; :13312; the 3 truthiness sites; harness_any (1.3 item 1).
- Found here, NOT named by the subject as a hazard: (1) the POSITIONAL initializers of the two RETYPED carriers
  (fit_rungs .sets, TUNE_TABLE) [SOUND-3]; (2) the facts.def two-bit public cells vs "the same _Static_assert"
  [SOUND-4]; (3) the second-and-later includer in one TU vs the #error guard [SOUND-2]; (4) facts.def's text
  parser field 6 (loud; held).

# src/parse — PCRE pattern parser

Base-tier PCRE parser (literals, `.`, classes, quantifiers, alternation, anchors, groups, metachar escapes) producing the AST, plus the construct registry and the module producers (`mod_*.c`) it reaches through four doorways, plus the `.rxt` source-file readers. Anything outside the base tier is routed through registry rows that yield a precise "requires module 'X'" diagnostic instead of a miscompile. Also hosts the knowledge-module rows (`ks_*.c`).

## Standing rules

Maintenance: update this file when files are added/removed or their roles change.

Registry (registry.c, D24) and doorways:
- Non-base syntax is described ONCE, as a row in registry.c, and reached through exactly four doorways (after `\`, after `(?`, after `(*`, after `[` in a class). Adding a construct = adding a row, never editing parse.c. A construct with two homes will drift (`\v` once decoded as VT because two tables disagreed).
- parse.c is the base grammar AND NOTHING ELSE (SR-2); it stops gaining CONSTRUCTS (not correctness fixes: FIX-1's `case '{'` / two-phase `try_quant` overflow rule were base-tier syntax bugs). A new construct needs a registry row.
- Add a row in registry.c and nowhere else. `syntax` must be a pattern that really reaches that doorway: tests/registry/ uses it as the probe, so a new row covers itself.
- `RS_MODULE` with no handler is a complete outcome (named, cleanly rejected, queryable), not a stub.
- `RS_BASE` rows in `RK_ESC` are a narrow named exception (7 rows) existing only to give `RegRow.definitions` (D85) a home; do not add an eighth casually. Full rule: NOTES.md.
- Two "requires module" diagnostics deliberately stay in parse.c, no doorway (`\x{...}`, possessive `+`). Full rule: NOTES.md.
- `(?:` is base grammar, answered before the registry; its row exists only so the table is complete for the dump.
- Registry: tail selection and engines column: moved verbatim to NOTES.md, section "Registry: tail selection and engines column".
- An inline option setting is a RUN, not a byte (Q2): the `(?` doorway reads the whole run. Full rule: NOTES.md.
- `RF_CLASS_DELIM` carries a construct's own recognition rule; all THREE class-bracket rows carry it; `RF_CLASS_NAMED` only ON such a row (registry_check.c). Full rule: NOTES.md.
- `RF_CLASS_INVALID` stays; port data guarded by `check_class_ports`; set bitmaps are GENERATED from libpcre2 censuses, never hand-typed.
- A verb NAME goes in the VerbName tables (mod_verbs.c), not a RegRow (Q1/D25); its form bits are MEASUREMENTS: run `bash tests/registry/run_registry_tests.sh` and let libpcre2 tell you the bits. Full rule: NOTES.md.
- `(?` doorway cannot decline; `pcrec_ext_class_bracket` can. Do NOT give them one contract. Full rule: NOTES.md.
- RF_INDEX rows never dispatch by name/byte-only identity: in `pcrec_registry_arbitrate` the RF_INDEX skip goes BEFORE the `REG_SEL_ANY` case (load-bearing); `check_index_rows`. Full rule: NOTES.md.
- Port chosen by construct FAMILY (`GROUP_RC`/`GROUP_RC_T`); a row differing in a macro-fixed field is written LONGHAND; numeric recursion ports re-read the WHOLE digit run. Full rule: NOTES.md.

Doorway seam (ext.c):
- Doorways RETURN a tagged `ExtResult`; `pcrec_ext_finish` is the one epilogue; `pcrec_ext_gate` demotes RESULT to VERDICT when the module is off; the CURSOR RULE: the CALLER moves the cursor. Full rule: NOTES.md.
- `group_answer`: the general `WANT_RESULT` producer-invocation path; every new `(?` producer not shaped like an option run uses it. Full rule: NOTES.md.
- UNBUILT epilogue: a gate-open construct with no producer refuses by the CONSTRUCT's name; the `built` column is DERIVED, never hand-set (D65). Full rule: NOTES.md.
- `pcrec_ext_verb` lives in mod_verbs.c as a direct call (not a port); ext.c still owns `DECLINE`. Details: NOTES.md.
- Keep lexer extent scans (scans.c) out of module TUs; scans.c must NEVER link the enabled-set symbols (`nm` is the oracle, check01).

Parser structure (PARSE-1):
- The group case is three functions (`p_group`, `p_group_body`; exit bookkeeping stays balanced). Full rule: NOTES.md.
- `p_alt_info` fills `AltInfo {nbr, last_bar}`; never re-derive branch counts by scanning text. Full rule: NOTES.md.
- Modifier state lives in `cx->mods`; saved/restored around every BODY-CARRYING group, at the group boundary in the base grammar. Full rule: NOTES.md.
- A parsed concatenation holds no empty that carries nothing: `p_cat` drops it ([FLAG-SPELL]); readers may rely on it. Full rule: NOTES.md.
- Nested bodies use `pcrec_parse_body` (the CALLER consumes its own `)`), never `pcrec_parse_info`. Full rule: NOTES.md.
- Parser structure details (PARSE-1): moved verbatim to NOTES.md, section "Parser structure details (PARSE-1)".
- Module-specific invariants and .rxt readers, composer, definitions: moved verbatim to NOTES.md, section "Module-specific invariants and .rxt readers, composer, definitions".

## Files

- scans.c — always-live extent scans (K4 three-rule delimiter-pair scan, `pcrec_ext_class_pair_opens`, verb-name extent); pure over (pat, patlen); never links enabled-set symbols
- enabled.c — the enabled feature set (`--features`, `std1` named set, `pcrec_default_features`, `pcrec_enabled_set_label/_modules`)
- parse.c — base grammar, AST, case fold T2 (`fold_rows`), `\Q\E` lexing, bare-anchor helpers, `pcrec_ast_pin`, `pcrec_parse_body`, `pcrec_parse_mods_init`
- parse_mods.h — ModState/ParseMods definition; included by nothing outside this directory
- subst_template.c — [M4-SUBST] the substitution-template parser (`pcrec_subst_parse` -> `SubstTmpl`): PCRE2's non-extended grammar (`$n` `${n}` `$name` `${name}` `$$`, `${!name}` via `src/core/varexp.c`), offsets on every refusal; operator forms refuse as module `subst-extended` unless it is selected, when escapes (the definitions layer's digit-run and `\cX` values), conditionals and case events parse too. Contract `docs/spec/subst_api.md` §2
- registry.c — construct registry (D24/SR-1): all non-base rows, `bare_rows[]`, index rows, arbitration, `pcrec_registry_verb_name_row`
- ext.c — three of the four doorways (`pcrec_ext_escape`, `pcrec_ext_group`, `pcrec_ext_class_bracket`), `pcrec_ext_gate`, `pcrec_ext_finish`
- ctxnode.c — lookaround lowering table `pcrec_look_rows` ([CHECKERS]; `pcrec_look_row_of`; `ctx-node`, lever-only `product`)
- definitions.c — `RegRow.definitions` evaluator/resolver/tag-namer/core-set predicates (D85)
- mod_verbs.c — `(*` doorway (`pcrec_ext_verb`), VerbName tables; resolves a name to its own row
- mod_classes.c — module `classes`: POSIX port, includes generated cls_bits.inc
- cls_bits.inc — GENERATED positive byte-set tables (do not edit)
- mod_modifiers.c — module `modifiers`: option-run grammar and semantic port (`pcrec_modport_optrun`)
- mod_uprops.c — module `unicode-props` scanner + producer; asks the tables through `ucd_tables.h` only
- ucd_tables.{h,c} — the Unicode tables' ONE interface (`pcrec_ucd_*`) and only reader of ucd_tables.inc (GENERATED, do not edit); format described in the .c header; guard `tests/core/ucd_wall_check.sh`
- mod_ucp.c — module `ucp`: `(*UTF)`/`(*UCP)`, option run, UCP sets
- mod_named_groups.c — module `named-groups` declaring port
- mod_assertions.c — module `assertions` (`\A \Z \z \b \B \G`) and, since the [FEAT-FAMILIES] split, the producer for `\K`, which is its own module `match-start-reset`
- mod_lookaround.c — module `lookaround` (one port, width rule, `\K` check)
- mod_atomic_groups.c — module `atomic-groups`, `pcrec_atomic_suffix_row`
- mod_vars.c — module `vars` (`${name}`)
- mod_callouts.c — module `callouts`: `(?C` forms, the malformed row
- mod_code.c / codelang.def — modules `code-<lang>` (``(?C`c: ...`)``): one GENERATED registry row per language, RF_INVOKER_ONLY grant, bidi/C0 refusal
- mod_backrefs.c — module `backrefs`, `pcrec_bref_resolve`
- mod_recursion.c — module `recursion` (calls, DEFINE)
- rxt_schema.def / rxt_schema.c — `.rxt` format schema as data and its reader (one exhaustive switch over the constraint kinds)
- rxt_source.c — `.rxt` head parser, `--list-source`, resolution, `lib` closure, `sha256` pins + reach graph (every-chain rule)
- rxt_find.c — analysis-bundle resolution chain ([FINDINGS] B2)
- ks_analysis.c / ks_lib.c — knowledge-module kind rows for analysis and `lib` ([KNOW-SRC])
- rxt_compose.c — the composer binding `.rxt` definitions into the target tree (W1.3)

## Pointers

APPROACH.md; docs/design/{lookaround_design,assertions_design,atomic_groups_design,backrefs_design,subroutines_design,ucp_design,utf_valid_design,variables_common,variables_pattern,definitions_table,registry_built_status_memo,design_notes_mod06}.md; docs/design/dd13_format/{format_design,w1_impl}.md; docs/design/findings/design.md; docs/design/measure_sets.md; docs/spec/{registry,rxt_format,table_contract,vars,findings,match_api,limits}.md; docs/dev/decisions.md (D20, D24-D33, D37, D62, D65, D67, D71, D85, D87, D89, D100, D130, D133); tests/registry/CLAUDE.md, tests/rxtsource/CLAUDE.md, tests/parse/CLAUDE.md; memfn/CLAUDE.md.

History (long narrative, dated notes, measurements, per-lane records; not auto-injected): docs/dev/history/claude_md/src__parse.md

See also NOTES.md in this directory (history, lessons, rationale, moved detail).

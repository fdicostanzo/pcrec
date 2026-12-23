# src/parse — PCRE pattern parser

Base-tier PCRE parser producing the AST, plus the construct registry and the module producers (`mod_*.c`) it reaches through four doorways, plus the `.rxt` source-file readers and the knowledge-module rows (`ks_*.c`). Anything outside the base tier goes through registry rows yielding a precise "requires module 'X'" diagnostic.

editing here: read NOTES.md first (standing rules: registry rows and the four doorways, the `ExtResult` seam, parser structure PARSE-1).

## Files

- scans.c — always-live extent scans (K4 three-rule delimiter-pair scan, `pcrec_ext_class_pair_opens`, verb-name extent); pure over (pat, patlen); never links enabled-set symbols
- enabled.c — the enabled feature set (`--features`, `std1` named set, `pcrec_default_features`, `pcrec_enabled_set_label/_modules`)
- parse.c — base grammar, AST, case fold T2 (`fold_rows`), `\Q\E` lexing, bare-anchor helpers, `pcrec_ast_pin`, `pcrec_parse_body`, `pcrec_parse_mods_init`
- parse_mods.h — ModState/ParseMods definition; included by nothing outside this directory
- subst_template.c — [M4-SUBST] the substitution-template parser (`pcrec_subst_parse` -> `SubstTmpl`); refusals carry offsets. Contract `docs/spec/subst_api.md` §2; full entry in NOTES.md.
- registry.c — construct registry (D24/SR-1): all non-base rows, `bare_rows[]`, index rows, arbitration, `pcrec_registry_verb_name_row`
- ext.c — three of the four doorways (`pcrec_ext_escape`, `pcrec_ext_group`, `pcrec_ext_class_bracket`), `pcrec_ext_gate`, `pcrec_ext_finish`
- ctxnode.c — lookaround lowering table `pcrec_look_rows` ([CHECKERS]; `pcrec_look_row_of`; `ctx-node`, `product` (default since U3 step 4; deny `-fno-long-lookaround-dfa`))
- definitions.c — `RegRow.definitions` evaluator/resolver/tag-namer/core-set predicates (D85)
- mod_verbs.c — `(*` doorway (`pcrec_ext_verb`), VerbName tables; resolves a name to its own row
- mod_classes.c — module `classes`: POSIX port, includes generated cls_bits.inc
- cls_bits.inc — GENERATED positive byte-set tables (do not edit)
- mod_modifiers.c — module `modifiers`: option-run grammar and semantic port (`pcrec_modport_optrun`)
- mod_uprops.c — module `unicode-props` scanner + producer; asks the tables through `ucd_tables.h` only
- ucd_tables.h / ucd_tables.c — the Unicode tables' ONE interface (`pcrec_ucd_*`) and only reader of ucd_tables.inc (GENERATED, do not edit); format described in the .c header; guard `tests/core/ucd_wall_check.sh`
- mod_ucp.c — module `ucp`: `(*UTF)`/`(*UCP)`, option run, UCP sets
- mod_named_groups.c — module `named-groups` declaring port
- mod_assertions.c — module `assertions` (`\A \Z \z \b \B \G`) and, since the [FEAT-FAMILIES] split, the producer for `\K`, which is its own module `match-start-reset`
- mod_lookaround.c — module `lookaround` (one port, width rule, `\K` check)
- mod_boolops.c — [CHECKERS] U7b module `bool-ops` (`&`, `~`): node builder, flattening, refusal rows 1 and 2; the grammar is parse.c's `p_and`.
- mod_atomic_groups.c — module `atomic-groups`, `pcrec_atomic_suffix_row`
- mod_vars.c — module `vars` (`${name}`)
- mod_callouts.c — module `callouts`: `(?C` forms, the malformed row
- mod_code.c / codelang.def — modules `code-<lang>` (``(?C`c: ...`)``): one GENERATED registry row per language, RF_INVOKER_ONLY grant, bidi/C0 refusal
- mod_backrefs.c — module `backrefs`, `pcrec_bref_resolve`
- mod_recursion.c — module `recursion` (calls, DEFINE)
- rxt_schema.def / rxt_schema.c — `.rxt` format schema as data and its reader (one exhaustive switch over the constraint kinds)
- rxt_source.c — `.rxt` head parser, `--list-source`, resolution, `lib` closure, `sha256` pins + reach graph (every-chain rule), the `PcrecNames` string index
- rxt_find.c — analysis-bundle resolution chain ([FINDINGS] B2)
- ks_analysis.c / ks_lib.c — knowledge-module kind rows for analysis and `lib` ([KNOW-SRC])
- rxt_compose.c — the composer binding `.rxt` definitions into the target tree (W1.3)

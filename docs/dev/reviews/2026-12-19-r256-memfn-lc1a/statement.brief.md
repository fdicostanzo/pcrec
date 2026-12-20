CRITIC statement (opus): memfn-lc1a (r256)

Read /var/tmp/pcrec-claude/scratch/crit-memfn-lc1a/COMMON.md first (scope mandate, denylist, kit, output format).
Your lens dir: <round>/statement/. Findings file: statement/findings.md (pre-created; insert findings under
`## Findings` with Edit, above `## PROBED-AND-HELD`; never Write the whole file). Ids STMT-n. Budget 350 compiles.

THE ONE QUESTION. Does the kit's composer admit EXACTLY the entries landctx_design.md rev 3.1 "### The statement
(unit LC-1a ...)" admits, and refuse EXACTLY the ones it refuses, each refusal by its OWN rule (the error text names
the field the design names), at every shape the statement defines, the bounds included?
Work from the design TEXT first: write your own list of admitted and refused shapes from the section (members with
w 0..MF_MAX_BACK, runs with `start` -MF_MAX_BACK..0 and L = `len` + `start`, `ctx_exact` per bit, the KEPT run checks
whose domain widens to the context indexes, the "UNWIDENED entries are today's statement byte for byte" sentence),
commit it to your file, THEN read compose.c (`kit_presence_check`, `pres_member_ctx`, `pres_run_check`,
`pres_pred_clear`, `pres_span0_clear`), window_check.c `wf_old_fields`, presence.c `kit_pres_ctx` /
`kit_pres_run_span` / `kit_pres_member_term`, and probe with kit-level drivers (`kit/kd`) on hand-built sites.
Edges to drive: w = 0, 1, MF_MAX_BACK, MF_MAX_BACK + 1 on BOTH kinds; L = 0, 1, 2 at w = 1, 2, MF_MAX_BACK; `nterm`
0 with and without `nalt`, `nterm` above MF_MAX_TERM; `ctx_exact` = 0x80 / 0xFF at w = 8 and w = 7; a full (256) context
position (legal); an entry wrong in TWO ways (which rule names it, and is that the rule the design says owns it?);
the check ORDER inside kit_presence_check (does an older check, e.g. `pred_kinds`, now see context terms and refuse or
mis-classify an admitted shape, or pass a refused one?).
Sub-part (a), r255 F10 (ruled to this unit: "The composer refuses a context deeper than MF_MAX_BACK, and G2 gets a
refusal case at w = MF_MAX_BACK + 1; the accessor never clamps silently once contexts are admitted"): is it closed for
both kinds, and does any path read a context's length or index the host's `len`-entry storage without the refusal
having run? List EVERY kit entry point that takes an `mf_site` (mf_pres_ports, mf_define, mf_emit, mf_ask, mf_wdecide,
... found by grep in memfn.h) and check each runs kit_presence_check (or the window equivalent) before any reader of
the context or of the run's own view (r103 C4: a guard on some entry points of an API).
Sub-part (b): are the subject's CONTRACT sentences true of the code — memfn.h `mf_pred` (THE PRESENCE CLASS, THE RUN,
`ctx_exact`), the `mf_run_reply` invariants paragraph, the `MF_SITE_ABI` 31 comment, kit.h's `kit_ctx` comment,
integration.md §14's `[R-55 LC-1a]` block? Each false sentence is a finding (D80-class for the kit's contract).
Do NOT plant sabotage rows (the checks lens owns plants); do not re-run the corpus identity sweeps (STATUS.md).

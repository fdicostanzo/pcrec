CRITIC readers (opus): memfn-lc1a (r256)

Read /var/tmp/pcrec-claude/scratch/crit-memfn-lc1a/COMMON.md first (scope mandate, denylist, kit, output format).
Your lens dir: <round>/readers/. Findings file: readers/findings.md (pre-created; insert findings under `## Findings`
with Edit, above `## PROBED-AND-HELD`; never Write the whole file). Ids READERS-n. Budget 150 compiles.

THE ONE QUESTION (slot tracing). Now that the composer ADMITS widened entries, does every READER of a `pspans`
entry's layout read it correctly — the member's own term vs its context terms, the run's own positions vs its context
indexes — and does every WRITER of an `mf_pred` leave `ctx_exact` 0 wherever it must?
BEFORE reading the design's "### The readers raised" list, re-derive the reader census yourself by grep over
memfn/src/*.c, memfn/src/*.h (and src/ for pcrec's side: readers of `mf_run_reply`, `mf_class.pres`, pspans it built)
for: `pspans`, `->nterm`/`.nterm`, `term[0]`, `term[`, `alts[0]`, `spans[0]`, `kit_pres_run`, `kit_pres_member_term`,
`kit_pres_run_span`, `kit_pres_ctx`, `ctx_exact`, and any HASH, COMPARE, COPY or TRACE PRINT of a whole `mf_pred` or
site (formhash, memo keys, MFTRACE writers: a widened entry hashed or printed differently is a reader too). Commit the
list to your file, then classify each hit: (i) goes through an accessor, (ii) raw but provably sees only unwidened
entries (say why, by file:line), (iii) raw and reads a widened entry wrong (a finding, with a kit-level repro via
`kit/kd`: a hand-built widened site whose define/use/reply/text differs from its unwidened twin; the design says no
kit row reads a context before LC-1b, so ANY difference in links, run reply, form, text or trace is a finding).
Also census the WRITERS of `mf_pred` in pcrec's src/ (the site builders: memset / designated initializers / struct
copies) and the kit's own translations (window_route's translated site, derived parts, G2's generators): can any leave
`ctx_exact` or a context nonzero where the three clear sites (or no clear site) then refuse or admit wrongly? The
corpus identity sweep (kit/STATUS.md) covers pcrec's corpus; look for builders the corpus may not reach.
Sub-part: SITE AUTHORIZATION. flipcand_arch.md's "## Addendum 2026-12-19" table, row LC-1a, lists the sites LC-1a may
edit at FUNCTION granularity ("a file-level hit authorizes no kit edit"). Diff the subject's code hunks (function by
function) against that row: every edited function the row does not name, and every named site left unedited, with the
design's or a ruling's authority for it if one exists (cite it), else a finding.
Standing question (yours): SIBLING OF A FAMILY — the three clear sites (pres_pred_clear, pres_span0_clear,
wf_old_fields) and the two context spellings (member terms, run indexes): is each a member of a family whose other
members the subject left unchanged (another "only a pspans entry states X" check, another reader pair)?
Do NOT plant sabotage rows (the checks lens owns plants).

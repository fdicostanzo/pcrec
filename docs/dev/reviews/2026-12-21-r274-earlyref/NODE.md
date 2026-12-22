# NODE: critic findings, round earlyref

## Findings

### NODE-1 CONFIRMED (by grep), severity doc, effort minutes, blast radius none
`scripts/emit_sweep.py:34` and `:390` still name the removed field `a->u.call.deliver_n`; `:390` cites the emitter loop
`for (j = 0; j < a->u.call.deliver_n; j++)` as the thing its DELIVER witness stands on. That loop is now `for (int j = 0; j < dl.n; j++)`
(src/gen/emit_vm.c:8727), so a grep from the comment finds nothing. Command: `grep -rnE 'deliver_(to|from|n|site)\b' src cli lib tests scripts`.
Other hits, also prose only: the texts of S4553 (`deliver_from`) and S4554 (`deliver_to`), the internal-error text at src/facts/groups.c:280,
and docs/design/dfa_engine/fixcap_design.md:81, 216-219. No code reads an old name (both trees build).

### NODE-2 CONFIRMED (by reading), severity maintenance/doc, effort one sentence, blast radius none today
src/core/internal.h:2628-2632 states the sharing rule as "every writer runs before any pass copies a callout node". That is not true of the
callout pass itself: `co_seal_same` (src/opt/callout.c:311-336) copies EVERY site node into `site[]`, zeroes the checks, surveys, and writes them
back, while `co_site` (callout.c:693-741) has not yet written `site`/`why`/`fclass`/`tail` for the later sites, and writes the current site's `why`
after the call returns. It is right today for a different reason: the copies are temporary, are read only for `->consume`, and go back to the same
node, so no two live tree nodes share a payload. State that rule (no pass leaves two live nodes on one payload); also worth saying there: during
that survey a check site is an A_EMPTY whose `u.callout` is NULL (BASE: a zeroed inline payload), so a future reader reaching sites through
`cx->callout_nodes` instead of the kind would now crash where BASE read zeros. No such reader exists (census below).

## PROBED-AND-HELD

### (a) Census, grep over src and cli (names: `= *x` struct assignment, memcpy, `sizeof(Ast)`/`sizeof *n`, `->k = A_`, `u.callout`, `u.call.deliver`)
Whole-node copies (all of them):
| site | kinds copied | shares a payload? | written after the copy? |
|---|---|---|---|
| callout.c:314 `site[i] = *w->sites[i]` | A_CALLOUT | yes, temporarily; restored to the same node at :336 | no write between copy and restore |
| callout.c:320, 322 `saved`, `*x` | the culprit: A_REP, A_ALT, A_CALL, A_LOOK | A_CALL shares `deliver` temporarily | no; the original is restored |
| derive.c:169 `with_child` | single-child kinds only (A_CALLOUT is a leaf arm, :269) | no | - |
| altcls.c:157, 165 | A_REP, A_CAP | no | - |
| revdet.c:267 `rd_node` | its arms refuse A_CALLOUT and A_CALL by internal error (:384, :399 ff.); `rd_shape` declines both first (:206) | no | - |
In-place kind rewrites: only callout.c:317, 326, 332, each on a memset or fresh node and undone. derive.c:204, 231 build fresh A_CAT/A_ALT nodes.
No positional or stack `Ast` initializer exists, so moving `l`, `r`, `nsave` cannot misplace a value. No memcpy of an Ast, no `->u` assignment.
Allocation: the only A_CALLOUT constructor is `node` (parse.c:51), both ports go through `pcrec_ast_node`; the arena zeroes (arena.c:311), which
the payload's unset fields (`once`, `consume`, `why`, `flag`, `headers`, `reach`, `view_n`) and the plan's `n` depend on, as in BASE.
Payload writers, in pass order: the callout and code ports (parse), `rc_view` (compose, on the definition's body, before any copy),
`pcrec_callout_attrs` and `co_site` (callout pass). None runs after pcrec_callout_sites. Site numbering uses `site == 0` on the payload, one per node.
Readers of `u.callout->`: callout.c, mod_callouts.c, mod_code.c, callouts_dump.c, emit_code.c, emit_dfa.c:2957, emit_vm.c:9366-9376 and 10398-10405,
`pcrec_ast_row` (internal.h:3155). Each is behind `k == A_CALLOUT`, a port's own new node, or `cx->callout_nodes[1..ncallouts]` (filled only with sites).
`u.call.deliver`: written NULL by `rc_node` on every call, set with `delivers` in one place (mod_recursion.c:375-379). The direct dereferences,
rxt_compose.c:922 and 1080-1082, follow the `PEND_CALL` and `delivers` tests at :910-911; every other reader (emit_vm.c:3044, 8726; groups.c:277)
goes through `pcrec_call_deliver`, which answers an empty plan for NULL. A site whose exports name no group (`nex == 0`) keeps `n == 0`, as in BASE.
Runs: 34 callout, code-segment and delivery-syntax patterns on `asan` (accepted, refused, `once` advice in its proven-same / loses-a-match /
unproven forms, declarations, utf8, --no-captures): no sanitizer report and no internal error; 6 more BASE vs SUBJECT: identical bytes or equal refusal texts.
(Two of the 34 asked for --emit-ir, which the kit's `-o` makes the CLI refuse: that listing was NOT driven.)
NOT DRIVEN: composed definitions (.rxt sources). The kit always passes --pattern, which the CLI will not combine with a file, so the filled
delivery plan (compose.c:1080, emit_vm.c:8726) is held by reading here, plus the coordinator's corpus identity run.
### (b) Companions
possessify `pc_new` returning `next` under `collect`: its callers are pss_cap, pss_cat and pss_run's atomic-body END, and pss_run makes that END before
it sets `collect`, so the writes to `atomic_end->...` never land on a borrowed link. The chain's readers (ps_chain, cont_fold, cont_check) are reached
only from pss_verdict, whose two callers (pss_mark, pss_atomic's survey) are both skipped under `collect`. Shadow walks and surveys re-enter pss_run.
cpset first capacity 2: `cap` is read only in cpset.c; both inserts grow by `n + 1` before the memmove; no caller writes `iv[]` or keeps an `iv`
pointer across a later add in the `pcrec_cpset_init` users read (altnf, lower_enc, mod_assertions, ctxnode, mod_ucp, possessify, cpset, and
parse.c except the member loop of `p_class`, not read to its end); the case-fold union adds from a separate set.
altnf shared map: `prev`/`key` left from an earlier pass are unreachable, because chains start only from `bucket`, every pass (and the duplicate drop)
clears all `mask + 1` buckets first, and an entry's `key`/`prev` are written before it is linked. `n` is constant for the whole merge, so the
sizing holds; there is no early return between a clear and its use. The map is not shared across `anf_merge` calls.
Allocation failure: every new allocation (payload, plan, map, cpset, `site[]`) is on `cx->arena` or the set's own arena; failure longjmps to the
driver's frame, which frees the arena. A failure inside co_seal_same leaves the tree half sealed, but no inner frame is armed around the callout pass, so
nothing reads it (BASE is the same). Held by reading; no allocation failure was injected.
Runs: 3 byte and 1 utf8 wide alternation (60 to 300 branches, mixed widths, duplicates, non-mergeable branches): BASE vs SUBJECT identical;
against libpcre2, 159,334 cells, 0 diffs, maxlen 42. 8 call, atomic and class patterns against libpcre2, 0 diffs, maxlen 27; a ninth,
`(a*(?1)?b)(c+|(?2)d)a*b`, is left-recursive: libpcre2 returns -52 (recursion loop) where pcrec matches, and BASE emits the same bytes, so not
this change. 3 more call-bearing possessify patterns BASE vs SUBJECT: 2 identical, 1 refused by both with equal text.

## End
CRITIC COMPLETE

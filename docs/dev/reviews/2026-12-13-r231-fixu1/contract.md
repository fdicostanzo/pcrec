# CRITIC contract: fixu1 (r231)

## Findings

### CONTRACT-1 — CONFIRMED — `--emit-ir` on an island-route pattern names a false cause and advice the compiler refuses (severity: contract/doc; effort: small; blast radius: every `-e utf8` + UCP `\b`/`\B` pattern whose route is the character-stepped DFA)
- Site: src/core/compile.c:3582-3608 (the three-text `--emit-ir` refusal); spec docs/spec/cli.md §2.10¶1 (the new "the cause the compiler recorded for that route: the pattern matches nothing, or it promises no capture slots, or every capture slot it promises can never be set").
- Repro (kit `both`, 4 compiles each pair):
  `kit/run.sh both --emit-ir --features all -e utf8 --pattern '(*UCP)\bx'` ->
  subject: "...compiles to the DFA engine because it promises no capture slots and nothing in it needs the VM. Pass --engine=vm for the VM program". Same text for `--ucp '\bx\b'` and `--ucp '\w+\b'`; `--ucp '(a){0}\bx'` gets the DEAD text, also ending "Pass --engine=vm".
  Following the advice: `kit/run.sh both --emit-ir --engine=vm --features all -e utf8 --pattern '(*UCP)\bx'` -> rc=1 "a word boundary over the Unicode word set needs the character-stepped DFA, which --engine=vm excludes ..." (same for `(a){0}\bx`, `\w\bx`).
- Observed vs expected: the recorded cause of the DFA route here is the `island` row (`Ctx.island_route`, iv.mask == ENGM_DFA), not the captures verdict; the VM is EXCLUDED, so "Pass --engine=vm for the VM program" names a way out that is refused, and the spec's closed list of three causes omits the fourth reachable one. D44.6's rule (a refusal never answers with advice that fails, the same argument select_engine.c's D67-note-1 comment makes) and D80 (spec = what the caller sees) both bind.
- Base had the same false advice (with the K188 dead-slot cause); the subject does not ADD it, but it rewrites this exact refusal as "the cause the compiler recorded" and writes the spec sentence that enumerates causes, so the class is in scope now (D203: the defect class is "cause text not read from the deciding row"; sibling sites: 1 — this ternary; the override and island_refuse already read the island row).
- Fix shape: a fourth arm ahead of the captures arms keyed on `cx.island_route` (or the fit's own record of it), e.g. "...compiles to the character-stepped DFA because it needs a word boundary over the Unicode word set, which the VM cannot read yet; restrict the word set with (?aW) for a VM program" (keep under 256 bytes), plus the §2.10¶1 clause and an RF-2-style row.

### CONTRACT-2 — CONFIRMED — the DEAD text's parenthetical "(a zero-count repeat, reached only through a call)" is false for the call-free and DEFINE members of its own class, and the spec hunk paraphrases it differently (severity: doc/D26-tier wording, low; effort: trivial; blast radius: every CAPV_DEAD `--emit-ir` refusal)
- Site: src/core/compile.c:3600-3603 (the DEAD arm); spec docs/spec/cli.md §2.10¶1 "(a group under a zero-count repeat)".
- Repro: `kit/run.sh err subject --emit-ir --pattern '(a){0}b'` (the subject's own RF-2 row 2) and `(a){0,0}b`, `(?:(a)){0}b`, `x{0}(a){0}y`: no call anywhere, yet the text says the group is "reached only through a call". `kit/run.sh err subject --emit-ir --features all --pattern '(?(DEFINE)(a))b'` and `'^(?(DEFINE)(?<w>x))a$'`: no zero-count repeat in what the caller wrote (a DEFINE group), yet the text says "a zero-count repeat", and so does the spec's "(a group under a zero-count repeat)".
- Expected: every clause true for every input the arm admits (D80/D174: the caller's words, not the lowering's). select_engine.c's own forces_captures comment states the elision "IS NOT GATED ON THERE BEING A CALL" and names `(a){0}b` and the DEFINE form as members. Text is inherited from BASE (not a mover), but the subject re-scopes this arm to exactly CAPV_DEAD and writes a spec sentence for it that does not match the text.
- Fix shape: one parenthetical true of the whole class, shared by text and spec, e.g. "(groups under a zero-count repeat or in a DEFINE block, used only through calls if at all)"; keep < 256 bytes (current DEAD text is ~215 bytes before the " (pattern offset 0)" suffix, so budget the growth).

### CONTRACT-3 — CONFIRMED (wording) — §1.13¶1's new hunk states mechanism ("one recorded verdict decides this") and does not state the precedence a caller sees when a live group meets a node exclusion (severity: doc, nit; effort: trivial; blast radius: spec text only)
- Site: docs/spec/cli.md §1.13¶1 (subject hunk).
- Repro: `kit/run.sh both -p rx --features all --engine=dfa -o O --pattern '(a)\Kb'` -> both trees "\K requires the VM engine, which --engine=dfa excludes" — a pattern "with a capture group that can be set" that is NOT refused "suggesting --no-captures", contrary to the first clause read alone. The closing "a refusal for another reason names that reason" does not say that the other reason WINS over the captures advice (D67 note 1: node-why precedence; the advice would be false since `--no-captures` cannot help).
- Expected (D80/D174): caller-visible behaviour only. Suggest: "...a pattern with a capture group that can be set is refused, suggesting `--no-captures` or dropping the flag, unless a construct also needs the VM, in which case the refusal names that construct; a pattern whose every group can never be set is not refused for its captures." Drop "one recorded verdict decides this" (an implementation fact; it belongs in the code comment / design doc).

## PROBED-AND-HELD

Compile count: ~150 of 400 (≈52 `both` pairs + ~12 single-tree `err`).

(a) `--emit-ir` texts by input class (kit `both`, 28 pairs + 8 subject-only):
- NONE text ("promises no capture slots and nothing in it needs the VM"): `abc`, `-e utf8 abc`, `--engine=dfa abc`, `--no-captures (a)(b)c` — every clause true (no slots promised; auto/forced DFA chosen means no row excluded the DFA), and §2.10¶1 describes it. These are the ONLY base/subject movers found (the K188 move). Exception: the island route, CONTRACT-1.
- DEAD text: `(a){0}b`, `(a){0,0}b`, `(?:(a)){0}b`, `x{0}(a){0}y`, `(a){0}`, `(a){0}(b){0}c`, `(a){0}b(?1)`, `(?<w>a){0}b(?&w)`, `(?(DEFINE)(a))b`, `^(?(DEFINE)(?<w>x))a$`, `(?(DEFINE)(?<w>x))a(?&w)`, `-e utf8 (a){0}é`, `--engine=dfa (a){0}b`: all SAME base/subject; "every capture slot ... permanently UNSET" true for all (cause correctly read); parenthetical wording CONTRACT-2.
- NEVER text precedes the verdict: `[^\x00-\xff]`, `(a)[^\x00-\xff]` (LIVE group, VM-hybrid never-match reroute), `(a){0}[^\x00-\xff]`, `--ucp --no-captures (a)\bx` — true, SAME.
- LIVE/partially live groups (`(a)b`, `(a){0}(b)c`, `(?!(a))b`, `((a){0})b`, `a(?=(b))`, `[^\x00-\xff](a)|b`): VM chosen, listing printed rc=0 — no refusal arm reached, correct.
- `--engine=dfa --emit-ir (a)b`: the override's captures text precedes, SAME. `-fprefilter --emit-ir` on NONE/DEAD: the -fprefilter refusal precedes, SAME.
- Named groups / `(?|...)` need `--features` (module refusals, SAME); their verdict path is the same `ncap`/live-kind read as numbered groups (DEFINE/named forms above).
- `--source`/file composition: §1.3¶1 — `--emit-ir` takes exactly one `--pattern`, no file operand; not an admitted class.
- 256-byte rule: texts are 133 / 217 / 174 bytes (pcrec_error.msg is char[256], lib/pcrec.h:1784); held.

(b) Divergence reach attempts (BASE vs SUBJECT text other than K188), 20 pairs, all SAME:
- Override, `--engine=dfa`, DEAD group + lookaround that a decline-product retry could reach (`(?<=a{65535})`, `(?=a{65535})`, `(?=[a-z]{2000}b)`, `(?![a-z]{3000}q)`): node text in both — the retry's lookaround is node-derived, so `node_why` masks the captures branch.
- `island_refuse` under auto with DEAD group + lookaround (`-e utf8 --ucp`: `\bx(?=yz)`, `\bx(?=a{65535})`, `(?<=a{65535})\bx`, `\b(?=x[a-z]{500}q)`, `(?<=[a-z]{300})\bx`, `x\b(?=[\w]{60}z)`; plus `--engine=dfa` on two of them): node text in both. Same reason.
- `dfa_overflow` + island: unreachable by construction — `fit_sel1_eligible`/`fit_decline_dfa_applies` require `!island_route` (src/core/compile.c ~1325-1338), so no DFA-overflow retry runs on an island pattern; on non-island patterns the override is not `--engine=dfa` (auto only) and `island_refuse` does not run.
- LIVE island + lookaround (`(a)x(?=y)\b`): --no-captures advice SAME, and following it compiles (rc=0).
- Conclusion: the manager ruling (divergence unreachable from the CLI) HOLDS over this population; smallest witness that reaches `island_refuse`'s mask-excludes-DFA arm with a DEAD group: `-e utf8 --ucp '(a){0}\bx(?=yz)'` (node arm).

Spec §1.13¶1 claims held: `--engine=dfa (a){0}b` compiles (rc=0, "not refused for its captures"); `--engine=dfa (a)b` refused with the --no-captures advice.

## End
CRITIC COMPLETE

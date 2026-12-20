# CRITIC ruling (opus): memfn-landctx-design (r251)
Read /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/COMMON.md first.
ONE QUESTION: does the design agree with every ruling in force and with what R-55 asked, and what are the consequences?
(a) For each ruling in COMMON's list and every other ruling the subject cites (D146 D147 D157 D168 D186 D195 D198 D207
D210 D211 D212, R-55's Asked items 1-5 and its **Gate**, the priority note): locate the record at the freeze, verify
EVERY owner quote the subject uses WORD FOR WORD (you are the only lens that does), diff each restatement against the
record, grep decisions.md for every D-row/addendum that mentions [FLIP-LOSSES], R-55, KR-1, pspans, presence context or
`ctx_exact`, and check pairs of rulings tagged with the same pieces still agree (e.g. D212's mark vs D77 / Q-6; R-55
asks the mark be "part of the fact"; D211 DIS-5's MF_SITE_ABI step at RM-1 vs this one; flip-build-go's hold vs a kit
build; register row 47 [ARV-10-ONE-DENY] and [KIT-DENY-CLASS] triggers, located with `grep -nE '^\s*- \[TAG\]'`).
(b) The caller-facing contract: the deny row `no-pres-ctx` (D195 caller effect, D147 add. 9, D144 item 4,
flip-flag-budget / Q-4), the abi claims (D207, D94, Q36: "re-pin at the SAME abi", "not a pcrec abi event", Q-5's claim
about the kit guides), the spec hunks named (D80: docs/spec/cli.md §1.16, docs/spec/registry.md §6): are they the right
and complete set? Grep tests/ and scripts/ for every check that ENUMERATES options.def rows or the `--memfn=` list and
state what the new row must satisfy in each (read-only; do not run make).
Output: /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/ruling/findings.md (pre-created; APPEND). Lens id RULING.

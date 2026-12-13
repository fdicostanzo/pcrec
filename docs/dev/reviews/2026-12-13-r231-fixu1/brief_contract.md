# CRITIC contract (opus): fixu1 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-fixu1/contract.md (pre-created; APPEND only). Scratch: .../crit-fixu1/contract/.
Deliver: .../crit-fixu1/contract.deliver (lanecheck NAME = contract). You do NOT use the plants.

THE ONE QUESTION (contract, D80/D174): does every refusal text the subject touches state what is TRUE for every
admitted input class, and do the spec hunks (cli.md §1.13¶1, §2.10¶1) say exactly what a caller sees?
 (a) The three `--emit-ir` texts (matches nothing / every slot permanently UNSET / no capture slots and nothing needs the
     VM), probed with `kit/run.sh both` across input classes: no groups; groups under `--no-captures`; named groups;
     `(?|...)`; a dead group under `{0}` with and without a call to it; `(?(DEFINE)...)` groups (`--features all`);
     live groups; a never-matching pattern with and without groups; `-e utf8`; `--engine=dfa --emit-ir`; `-fprefilter`;
     `--source FILE` / `.rxt` composition if `--emit-ir` accepts it. For each class: which text, is every clause of it
     true ("reached only through a call", "a zero-count repeat", "nothing in it needs the VM", "promises no capture
     slots"), and does the spec sentence describe it? Keep every text inside pcrec_error.msg's 256 bytes (compile.c's own rule).
 (b) The subject claims the ONLY caller-visible move is the K188 text. Enumerate every refusal arm the subject edits
     (compile.c `--emit-ir`; select_engine.c override captures branch and `island_refuse`'s captures text) and try to
     find an input where BASE and SUBJECT print different text OTHER than the K188 `--emit-ir` case — in particular the
     divergence the manager ruled unreachable from the CLI (COMMON "Rulings": every capture dead AND a non-node row,
     `look-declined` or `dfa_overflow`, excluding the DFA; `island_refuse` also runs under `--engine=auto` when the
     `island` row fires, e.g. `(*UCP)\b` / `-e utf8 --ucp` with `\b` or `\w`). Report each reach attempt and its
     result; a reached divergence is a finding against the ruling, argued.
 Matrix: state it as a product, cap 400 compiles.

# CRITIC contract (opus): u2ecode — CONTRACT

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2ecode). Your dir: $R/contract. Budget: 700 runs.

THE ONE QUESTION: Does a caller see exactly what docs/spec/tuning.md §2.32 (¶1-¶3, at SUBJECT) says, for every
admitted input class, with the lever on and off?

(a) REACH AND DELTAS: is `--harness=product` (the `product` row) truly unreachable from every PUBLIC entry: the
`build/pcrec` CLI (options, `.rxt` source files and any per-pattern option/directive they carry, `--` forms,
env vars), the library (`lib/pcrec.h`: `pcrec_options` and every field a library caller can set that reaches
`cx->emit_in->harness`), `--emit-support`, `--emit-facts`? Run `--list-axes` (and any other dump that lists the
look rows) BASE vs SUBJECT: is the delta exactly what the spec says, and does the spec table's text match the
dump's text? Is the lever compile's artifact different from the default's ONLY in `RX_ENGINE_WHY` (diff whole rx.c
and rx.h, lever vs default, over a varied set: admitted bodies, several lookarounds, lookaheads and lookbehinds,
negative forms, alongside captures / backrefs / `\K` / other VM-forcing constructs — which WHY wins, and does the
order of `analyses[]` rows make the user-actionable reason win)? The coordinator's lever sweep
(subject vs subjectp over the 1,650 look rows) lands in $R/sweeps/lever_look*: read it when it arrives, do not
repeat it.
(b) DECLINES AND THE UTF-8 GATE: run the decline rows under EVERY engine/flag spelling: lever x {default,
`--engine=dfa`, `--engine=vm`, `-fno-ctx-node`, `-e utf8`, `-i`, `--ucp`} on admitted and non-admitted bodies
incl. `(?<=a|^)b`, `x(?=a+)`, `(?=(?>ab))a`, a one-character non-ASCII body under utf8 (`(?<=é)x`: which row does
the spec's ¶2 say, and which does the code take with the lever on?), nested and repeated lookarounds: every compile
either answers or refuses with the spec's wording, never an internal error, and `--engine=dfa` under the lever
refuses or answers as the spec says. Then the UTF-8 checker gate (§3.1, `PcrecWrapGate` NONE) against libpcre2 in
UTF mode on multi-byte lookbehinds and lookaheads, incl. `(?<=éé)x` on `ééx`, a body with a 3- and a 4-byte
character, a class of multi-byte members, `(?<!é)x`, from EVERY character boundary: through product_check (the
product machine is dark: a MODIFIED COPY with your own CK_UTF8 cases, built with kit/mkpc.sh's line) AND through the
default and lever CLI compiles (the generated matcher vs `(*UTF)`-prefixed kit/pcre2_oracle). A dark wrong answer is
severity `answer` (dark).

Findings file: $R/contract/findings.md (exists; APPEND). Deliver: $R/contract/deliver.txt; lanecheck name `contract`.

# Tuning and limits

pcrec's defaults are chosen to be reasonable for most patterns without
any tuning. This chapter covers the levers available when a default
doesn't fit, and the limits you might actually hit.

## `--tune=N` — the speed/size dial

```sh
build/pcrec -o out.c --pattern '...' --tune=speed
```

`--tune` takes an ordinal from `-2` to `+2` (or a mnemonic alias:
`min-size`, `size`, `balanced` (the default, `0`), `speed`, `max-speed`)
and moves a single dial across several optimization decisions at once —
size-leaning positions favor a smaller artifact, speed-leaning positions
favor a faster one. Every position answers **identically**: `--tune`
never changes what a pattern matches or whether it's accepted, only how
much size or speed pcrec spends getting there. (A pattern whose artifact
is over a size limit at your position is built at another one if it fits
there, and pcrec says which on stderr.) The exact policy table is
pinned in [`docs/spec/tuning.md`](../spec/tuning.md) §5 and changes only
by a deliberate, documented ruling — never silently as measurements come
in — so a given `--tune` value keeps meaning the same thing across
releases.

If you set an explicit `-f`/`-fno-` flag (below) on an axis the dial also
touches, your explicit flag wins.

## The `-f`/`-fno-` flag family

A larger family of individual optimization switches exists
(`-fno-prefilter`, `-fno-splice-calls`, and others) for finer control than
the dial gives you, or for testing and diagnosis. Most don't appear in
`--help` — they're a tuning and testing surface, not top-level features —
and the full roster with what each one does lives in
[`docs/spec/tuning.md`](../spec/tuning.md); this guide doesn't
reproduce the list because it changes more often than this page should.

## A `^` on only some branches

pcrec searches a pattern such as `(?:^|,)[^,\n]*` in one pass over the text:
forward to the end of a match, then back to its start. On ordinary text, where
matches are few, that takes about 0.4 of the time of the older way, which
tries one position after another.

`-fno-one-pass-caret` brings the older way back for a pattern. Four kinds of
text are slower without it. The figures are the worst we timed for each:

- **One match that covers the whole text**, or lines that each lie inside a
  match: `(?:^|\W).*=\d(?:$|\s)` on `=a=a=a...=7`. Every byte is read twice. 11
  to 12 times slower.
- **Runs of blank lines**, with a pattern such as `(?:^|\n)\s*(?:\n|$)`: the
  same thing, 9 times.
- **An end that never comes**: `(?:^|x)q[^;]*;(?:$|\s)` on `xqa;` and then
  nothing but `q`. The search keeps finding a beginning. 7 times.
- **"Does it match exactly here?"** (`<prefix>_match`), where the answer is
  usually no and it takes a long walk to find out: `(?:^|x)[a-z]*;` on a long
  run of letters without a `;`. About 200 times. The older way first looks
  whether there is a `;` at all.

The ratios are large mostly because the older way is very fast on those texts.
What a search costs you is the processor cycles for each byte of text, times
the length:

| text | in one pass | the older way |
|---|---|---|
| ordinary text (half of our patterns cost less, half more) | 1.2 | 4.2 |
| one match over the whole text | 17.5 | 1.5 |
| blank lines | 12.5 | 1.3 |
| the end never comes | 20 | 3.0 |
| "exactly here?", mostly no | 6.0 | 0.03 |

These were timed on 2026-12-27 on a Ryzen 7 7700X with gcc 15.2, on texts of 4
and 64 KiB (the run:
[`carettime_report.md`](../dev/lanes/carettime_report.md); the table:
[`guide_table.txt`](../dev/lanes/caretua5_evidence/guide_table.txt)). Another
processor gives other numbers.

As a rule of thumb, try the option when more than about a tenth of your text
lies inside matches (every field of a CSV file, runs of blank lines, a `.*`
that takes in whole lines), or when your program mostly asks "exactly here?"
and usually gets no. The choice is all or nothing for a pattern. If you ask
that question and also search long texts with the same pattern, compile it
twice under two names, one with the option for the question and one without for
the search; it costs a second copy of the code.

The generated file says which search it has: `<PREFIX>_DFA_SCAN "attempt"` is
the older way, any other value is a one-pass form. If the option does not
change that line, it does not apply to your pattern. The answers are the same
either way, so measure both on your own text. The details are in
[`docs/spec/tuning.md`](../spec/tuning.md) §2.64.

## `--analysis`

If your text is unlike ordinary prose and markup, you can give pcrec counts
from a sample of it: [analyses](analyses.md).

## `--engine`

`--engine=dfa|vm|auto` (default `auto`) picks the matching strategy.
`auto` chooses per-pattern and only falls back to the backtracking VM
when a pattern actually needs it (backreferences, constructs the pure DFA
can't express, or capture groups whose place it cannot work out from where
the match starts and ends). In a pattern such as `(\d{4})-(\d{2})` every
group sits at a fixed distance from one end of the match: the DFA then does
the searching, groups included, and never gives up; the VM is kept for the
"exactly here?" calls (`<prefix>_match` and `<prefix>_match_caps`).
Not every such pattern gets this: one that can match the empty text, such as
`([a-z]*)`, keeps the VM's search. The macro `<PREFIX>_VM_SEARCH` in the
generated code says which you have (`"dfa"` or `"vm"`).
`-fno-vm-free-search` sends the searches back through the VM. Try it on a
short pattern of single-character classes with a group, such as
`\b(\w\w)\b`, or `([+-])\d` in a text full of matches: there the VM's way
can be faster. `dfa` and `vm` are explicit
requests: if the pattern can't be honored that way, pcrec **refuses**
rather than silently doing something else — you always know which
engine you got. `--engine=dfa` reports capture groups too; a few patterns
whose groups it cannot find are among the refused ones.

## Limits a caller can hit, and the remedy

| you hit… | means | fix |
|---|---|---|
| a compile-time refusal citing a state or element count | the pattern is too complex to build under the DFA/subset-construction budgets | `--engine=vm`, or raise the specific `--max-*` flag `--list-limits` names |
| an emitted-size refusal | the generated C would exceed pcrec's size ceiling | see below |
| `PCREC_ERR_STEPS` / `_WORK` at run time | the VM's backtracking/work budget ran out on this subject | `--step-budget=N` / `--work-budget=N`, or accept the give-up as a real answer for a hostile subject |
| `PCREC_ERR_FRAMES` at run time | the recursion/backtrack depth ceiling was reached | supply your own buffer via the `_in` entries (see [using the matcher from C](using-the-matcher-from-c.md)) |

`build/pcrec --list-limits` prints every numeric limit pcrec enforces,
its default, and how (if at all) to override it — that's the
authoritative, current list; this table is only the shape of the
categories.

### Emitted-size refusals

pcrec bounds how large a piece of generated C it will write, as a
failsafe rather than a routine constraint — almost nothing in pcrec's own
test corpus comes close to either limit. If you hit one anyway, pcrec has
already tried dropping anything optional the artifact didn't strictly
need and retried before refusing, so a refusal means that wasn't enough.
In rough order of what to try:

1. **Raise the limit** (`--max-emit-bytes=N` / `--max-emit-code-bytes=N`)
   if the size itself is fine. For a real build, put the override in the
   `.rxt` source's `config` block rather than on the command line, so it
   travels with the pattern.
2. **Force a smaller unroll factor** (`--unroll=1`) if the pattern
   replicates a large bounded repeat — this is the biggest single lever
   for that shape, at a small runtime cost.
3. **Change the engine** — `--no-captures`/`--engine=dfa` drops the VM
   body; `--engine=vm` drops the DFA prefilter — where either is most of
   the size.
4. **Split or rewrite the pattern.** Nested repetition counts multiply,
   so a count inside a nest costs far more than the same count at the top
   level.

`--warn-emit-bytes=N` gives you a non-fatal heads-up before you hit a
hard refusal, on an artifact that's getting large but still compiles.
Full detail, including how to read the stamps that say which term
produced the bytes: [`docs/spec/limits.md`](../spec/limits.md) §8.

### The recursion depth ceiling, worked

A generated matcher never allocates — its backtracking storage is a
fixed-size stack frame, sized at compile time. That gives every
recursive or deeply backtracking pattern a hard depth ceiling, expressed
as a subject **size** rather than a count, and it can be smaller than
you'd expect: a default build of `^(a(?1)?b)$` matches subjects up to
1,526 bytes and gives up (`PCREC_ERR_FRAMES`) at 1,528. That's not a bug —
it's the trade for a guarantee libpcre2 doesn't give you: the same
pattern refuses a runaway, non-matching input in constant time, where a
general backtracking engine can spend seconds or minutes on one. The
remedy is the caller-provided buffer entries (`_search_in` and friends,
covered in [using the matcher from C](using-the-matcher-from-c.md)) — a
caller who supplies its own, larger storage can raise this ceiling as
far as it's willing to reserve. This matters most on a small-stack
thread (musl's 128 KB default is the documented case): the default
entries are sized to fit comfortably there for ordinary matches, but a
deep escalation on such a thread needs the `_in` form to get a
guarantee rather than very good odds.

## Next

- What a give-up or a refusal actually returns, and how to tell the
  three separate small-integer vocabularies apart:
  [troubleshooting](troubleshooting.md).

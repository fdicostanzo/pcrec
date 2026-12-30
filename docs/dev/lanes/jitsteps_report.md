# jitsteps: why PCRE2's JIT is faster than our DFA on patterns with groups

STATE: started

## Verdict rule (written before any timing, 2026-12-30)
Gap = cycles a match of `--engine=dfa` minus the JIT's, on the record alone, for a pattern where the JIT is faster. Every arm is right on all groups first.
- **Confirmed:** combining passes alone, with our step a byte unchanged (one pass in place of two or three: arm `c`), closes at least half of the gap on more than half of the patterns the JIT wins.
- **Refuted:** arm `c` closes under a quarter of the gap on more than half of them, and an arm that keeps all our passes but changes the step (`d`) closes at least half.
- **Partly:** anything else; then each pattern is given its own split.
- A second reading that would confirm it apart from our code: the JIT's cycles a byte of match do not depend on the number of groups, while ours grow by the group walk.

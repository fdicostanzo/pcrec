# loopmend: the rule for the table form of the byte loop, frozen before any timing

Committed before any program of this lane was timed. `loopmend_evidence/ana.py` carries it out; if the two differ, this file holds. D238 asks for it.

**Seen before it was written.** The findwhy night (143 other patterns, other texts): with the same change, four compares or more gave 0.34 to
0.57 of today on no match, 0.68 to 0.88 on natural text, 1.23 at worst; three gave 0.65, 0.77 to 0.87 and 1.25 at worst. Nothing of the patterns below was timed or counted.

**Population.** `sel.tsv`: 150 patterns whose byte loop has 3 compares or more, 30 each at 3, 4, 5, 6 and 7 or more, and 20 controls at 1 or 2;
all are `--no-captures` window searches, none is one of findwhy's, no two have the same search text. "Judging" and "choosing" halves by sha256 of flags and pattern.
A group below is one of the five numbers of compares.

**Programs** (`arms.py`). One C file a pattern: `K` today's text; `R` the row's exact text (own cursor, 256-byte table); `K2` is K run again, the null. -O2.
**Texts.** Natural, 256 KB each, none used by findwhy: prose (docs/spec), a web log (the vendored Apache sample), C source (memfn, cli), records (UnicodeData).
Made: `none` 4 KB without a stop; `late` the same and one match; `dense` matches packed; `near` failing windows packed; `freq` 64 KB where each
byte is a stop with chance one half, at random; `short` 256 subjects of 8 to 40 bytes, a call each; `cold` the same with the table's 256 bytes
thrown out of every cache before each call. A text a pattern cannot have is missing.

**One figure.** The median over 7 rounds, each a new process and the median of 5 samples of at least 1 ms, of cycles (this box) or ns (the Mac) a byte
(a call for `short`, `cold`). The program that goes first rotates. A cell is R over K for one pattern and text. `natural` is the geometric mean of a pattern's four natural cells.
**Red, no verdict at all:** two programs that disagree on any answer; a missing round; a shared counter.
**Null.** Per text, the 95th percentile of K2 against K. Over 5 %: the run is void and is run once more. The marks below are not loosened by it.

## The marks, for each group on its own
| | mark | |
|---|---|---|
| A | gain where promised | mean `none` at most 0.85 AND mean `natural` at most 0.95 |
| B | no kind of text loses | the mean of each of none, late, dense, near, freq, short, prose, log, source, records at most 1.03 (a text with under 4 patterns is printed, not judged) |
| C | worst natural cell | at most 2 % of the group's natural cells over 1.10 (one cell is always allowed), none over 1.20 |
| D | worst made cell | at most 5 % of the cells of dense, near, freq, short over 1.25 (one is always allowed), none over 1.50 |
| E | cold table | R minus K: median at most 100 ns a call, worst at most 250 (one and two to three trips to memory) |
| F | size | the object file's text and constants grow by at most 512 bytes at worst (amended, below); the median is stated |

Every cell over 1.10 is named with its cause (D233), whatever the verdict. The controls get no row; as a check that the marks can say no, R is timed
on them too and the marks are applied: if two compares or fewer PASS every mark, that is printed as "the marks are weak" beside the verdict.

## Verdict, gcc on this box
1. Groups 4, 5, 6 and 7+ all pass on all their patterns: **LAND AT FOUR.** If group 3 also passes on the choosing half and again on the
   judging half, four was too high: **LAND AT THREE.**
2. Else, the least number n among 5, 6, 7 such that every group from n up passes on the choosing half. If they pass on the judging half too: **LAND AT n.**
3. Else **DROP**: the row is not built.

**The one amendment (main's ruling R-1, 2026-12-26, before any timing).** F also held the median to 320 bytes. Size is a count, known as soon as
the programs are built: 364, 396, 364, 316 and 300 at 3, 4, 5, 6 and 7 or more, worst 476. The 320 was taken from findwhy's "about 300", a median over 66 patterns of which 32 have
seven compares or more; counted the same way its own patterns with four grow by 396 too. So the median is no longer judged: it is printed beside each
group's gain, for the owner to weigh. No other mark moves.

There is no second try, and no other number, clause or class of patterns is taken from this data.

## The other compilers: they can only say no
gcc and clang on the Mac, and clang here, each read by itself over all patterns at or above the number that verdict 1 or 2 gave. A **veto**:
mean `none` over 1.00, or the mean of any text over 1.05, or more than 5 % of the natural cells over 1.15, or a wrong answer. (Clang may already make
a good loop of the compares: no gain is then no veto.) A veto stops the landing and goes to main with its cause; it does not pick another number.
Until the Mac's file is read the verdict is "holds here, Mac owed".

**Not said by this run.** Patterns with groups; the backward loops; any SIMD form; other CPUs. The texts are passed over many times, so guesses the predictor can learn are cheaper than in life.

**Landing condition (main, 2026-12-26, no mark moves):** see F3 in the RULINGS of `docs/dev/reviews/2026-12-26-r387-loopmend-design.md`.

## Amendment 1 (main, 2026-12-27, before the re-run)

The first run was VOID: the null was 11.6 % (gcc) and 9.6 % (clang) on `near`, under 3 % on every other text. Cause, from K and K2 alone: on `near` the
branch predictor's misses differ from process to process (0.0001 to 0.03 a byte), and 7 rounds do not average that out. The re-run takes **35 rounds** in
place of 7; drawn again from the K and K2 samples, 35 rounds give a null of about 2 % there (21 rounds: 2 to 3 %, with one try in ten over 7 %). No figure
of R was read. Texts, patterns, marks, the 5 % limit and the outcomes are unchanged. If it is void again, there is no third run by this rule. The first
run's file is not pooled with it. The Mac's run takes 35 rounds as well.

Outcome on this box (2026-12-27 02:33, 35 rounds; loopmend_evidence/x86_verdict.txt): **LAND AT 6**, clang no veto; null at most 1.6 %. The verdict holds here; Mac owed.
FINAL (2026-12-27 03:57, all four compilers, loopmend_evidence/mac/verdict_all.txt): **LAND AT 6**. The Mac's gcc 16.2 and clang 21.0 do not veto (null at most 1.4 %; raw file sha256 fd127c0611f55863, on lane/loopmend-mac).

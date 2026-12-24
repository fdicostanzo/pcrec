# Analyses: telling pcrec what your text looks like

A matcher often searches for one byte the pattern cannot do without, and
checks the rest only where it finds it. The search is fastest when that byte
is rare in your text. pcrec cannot see your text, so by default (`-e byte`)
it chooses with a built-in table of byte frequencies. An *analysis* replaces
that table with counts from a sample of your own. Under `-e utf8` there is no
built-in table: without an analysis pcrec chooses with no frequencies at all.

An analysis changes speed only. The matcher gives the same answers and gives
up in the same places.

## When the built-in table fits badly

The built-in table is one general guess, modelled on text that programs write
line by line, such as logs: English letters, many digits, and the punctuation
of dates, paths and key-value pairs. It fits badly when your text is unlike
that: source code, hexadecimal or base64 data, a text in one unusual script.
A byte the table thinks rare may be everywhere in your text, and the matcher
then stops at it over and over.

It is only worth your time if the pattern's speed matters to you. If it
does not, keep the default.

## From a sample text to a matcher

Here the sample is C source, in `sample.c`, and the pattern is `NULL\)`.

```sh
mkdir -p d
build/pcrec-analyze --name csrc --retrieved 2026-12-23 sample.c > d/csrc.rxt
build/pcrec -p rx -I d --analysis csrc -o m.c --pattern 'NULL\)'
```

- The analysis's name, the `--name` you give and the file's name must agree:
  `csrc` is read from `csrc.rxt`, in a directory named with `-I`.
- A name is a lowercase letter, then lowercase letters, digits, `_` or `-`.
  The analyzer refuses any other, as the compiler does.
- `--retrieved` is the date of your sample. The analyzer reads no clock, so
  the same input always gives the same file.
- The sample should look like the text you will search.
- `build/pcrec-analyze --help` lists the other options. You need none of them
  here: what is counted by default, single bytes, serves both encodings. Two
  other scans have a catch: pcrec refuses a file with a `bigram` count, and a
  file with only a `cpfreq` count is not used under `-e byte`, without a
  message.

With `-e utf8`, use the same commands and add `-e utf8` to the compile. The
sample must then be valid UTF-8; counts of a sample that is not are used only
under `-e byte`; with `-e utf8` pcrec prints a note and chooses without them.

## Seeing that it had an effect

Compile once without `--analysis` and once with it, and compare two lines of
the output (`RX` is your `-p` prefix in capitals):

```sh
grep -E 'define RX_(FINDINGS|REQ_BYTE) ' m.c
```

- `RX_FINDINGS` names the table that was used: your analysis's name with it;
  without it `default`, or `byte-rate=none` under `-e utf8`. If you named an
  analysis and do not see its name, it does not serve that encoding.
- `RX_REQ_BYTE` is the byte the matcher insists on finding, as a decimal
  character code.

For the pattern above on C source, a compile without the analysis searches
for `)` (41), which is all over C code. With it, for `U` (85).

Often nothing moves but the name: the built-in table's choice was already
the best one for your text. An empty `RX_FINDINGS` means this matcher made
no choice that depends on byte frequencies. The exact meaning of both lines
is in [`docs/spec/findings.md`](../spec/findings.md) and
[`docs/spec/match_api.md`](../spec/match_api.md).

## The built-in analyses

```sh
build/pcrec --list-analyses
```

`default` is the table used when you name nothing. `log` (log lines) and
`weblog` (web server logs) can be named directly, with no `-I`:

```sh
build/pcrec -p rx --analysis weblog -o m.c --pattern 'NULL\)'
```

## Next

- Where an analysis is looked up, how to name one inside an `.rxt` file, and
  how one extends another: [`docs/spec/findings.md`](../spec/findings.md).
- The other levers on speed and size:
  [tuning and limits](tuning-and-limits.md).

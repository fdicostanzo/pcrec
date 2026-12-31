# Two conditions on one piece of text: `&` and `~`

A regex is good at saying what a piece of text looks like, and poor at
saying two things about the *same* piece: "a word, but not one of these",
"a token of this shape that also holds a digit". Module `bool-ops` adds two
operators for that. PCRE2 has neither, so you ask for them by name:

```sh
build/pcrec -p rx --emit-main -o word.c --features all,bool-ops \
    --pattern '\b(?:\w+&~(?:if|else|while))\b'
gcc -O2 -o word word.c
./word 'if x'
```

- `A&B` matches what `A` matches, but only where `B` matches exactly that
  same text.
- `A&~B` matches what `A` matches, but only where `B` does not.

`A` takes the text and decides how long the match is; everything after an
`&` only says yes or no. A filter must match the whole of that text, so
"contains a digit" is written `.*\d.*`.

`.` does not cross a newline, so `.*x.*` means "contains `x`" only in text
with no newline. A "must not contain" rule written that way lets such text
through without a word:

```
(?s:.*)&~.*x.*
```

On `a`, newline, `x`, it matches all three characters, `x` included. Write
the filter with `(?s:…)` when the text can hold a newline:

```
(?s:.*)&~(?s:.*x.*)
```

On the same text this one stops before the `x`.

## How far an operand reaches

`&` splits everything up to the enclosing group or `|`, so anchors and
everything else beside it belong to an operand. An anchor inside an operand
means the start or end of the matched text, not of your subject:

```
^\w+&~if$
```

On two spaces then `foo`, this finds `foo`: the `^` did not pin the match
to the start of the subject. Put the group in:

```
^(?:\w+&~if)$
```

Now that subject does not match, and `foo` alone does.

`--features all` leaves this module out on purpose: without it, `&` and `~`
are ordinary characters, as they are in every other regex you have.

## A word that is not one of a list

```
\b(?:\w+&~(?:if|else|while))\b
```

On `if x` it finds `x`; `iffy` matches whole, because the filter rejects
only the exact text `if`, not words that start with it. Keep the two `\b`.
Without them the search is free to start or end inside a word, and
`\w+&~(?:if|else|while)` finds `i` in `if`.

## A token with two conditions

```
^(?:\S{8,}&.*\d.*&.*[A-Z].*)$
```

At least eight non-blank characters, with a digit and with a capital.
`Secr3tpass` matches; `secretpass` does not. Each further rule is one more
`&`.

The `^` and `$` are outside the group on purpose. An anchor written inside
an operand means the start or end of the matched text, not of your subject.

## A line with one thing and without another

```
(?m:^)(?:.*&.*ERROR.*&~.*healthcheck.*)(?m:$)
```

This finds lines that mention `ERROR` and do not mention `healthcheck`.
`.` does not cross a newline, so `.*` is the line, and `.*ERROR.*` needs no
`(?s:…)`. The multiline option is
written on each anchor alone: an option that is in force around an `&` is
refused.

## One comment, not two

```
/\*(?:(?s:.*)&~(?s:.*\*/.*))\*/
```

"`/*`, then any text that does not hold `*/`, then `*/`." A comment can span
lines, so both sides use `(?s:…)`. On
`/* a */ x /* b */` it stops at the first `*/`.

## `&` or a lookaround?

The word example can also be written in plain PCRE2:

```
\b(?!(?:if|else|while)\b)\w+\b
```

Prefer the lookaround when:

- the condition is about text *outside* the match (what follows it, what
  came before it);
- you need a backreference, or a capture group whose place moves with the
  text, which a pattern with `&` cannot have;
- the pattern also needs a feature that only the backtracking engine runs;
- the pattern has to work under PCRE2 too.

A lookaround can stand beside `&` only when its body is bounded and has no
capture, anchor or `\b`. So the usual `(?=.*x)` in front is refused; write
the condition as a filter instead, `&.*x.*` (`(?s:.*x.*)` for text with
newlines).

Prefer `&` when the condition is about exactly the text you are matching. A
lookahead has to say for itself where that text ends (the second `\b`
above); a filter never does, and several conditions stay a flat list.

## Capture groups

A pattern with `&` reports its groups where every one sits at a fixed place
in the match, or can never be set. `(a+)b&a*b` reports group 1. A group that
moves with the text, as in `(a|bc)\d+&.*`, is refused, also under
`--engine=dfa`, and so is a group inside a filter. Write `(?:…)` instead, or
pass `--no-captures`.

## What it costs

A pattern with `&` or `~` is compiled to a DFA and nothing else. The good
side: the matcher needs no working memory and never gives up on a hard
subject. The bad side: there is nothing to fall back to. Conditions that
count or remember unrelated things multiply the table's size (a length
limit beside two "contains" rules, say), and a pattern that gets too big is
refused at compile time with a message that says which limit it met. Some
constructs cannot be used with these operators yet; each is refused by name.

The exact rules, the full list of refusals and the limits are in the
[pattern language](../spec/pattern_language.md), section 7.13, and
[limits](../spec/limits.md), section 3.3.3.

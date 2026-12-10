VERDICT: Davis 2019 uniq-regexes-8 has 3,960 of 530,638 patterns with a lookbehind (0.75%); 98.9% of them have max lookbehind width <= 32 (3,918), only 42 are wider.

Source: Zenodo 3264018, zip md5 8c2193bcf9b6df04c2256dc62d588412 verified before unpacking. Corpus file: data/production-regexes/uniq-regexes-8.json (537,806 JSON lines). Extracted: 530,639 unique single-line patterns. Excluded: 7,165 multi-line patterns and 1 with a lone surrogate. classify.py read 530,638 non-empty lines (one is the empty pattern, skipped by classify.py). Counts only; no pattern copied anywhere. Premise test (3 made-up patterns) passed.

Classifier: classify.py, run as `python3 -I classify.py < patterns` (non-counts mode, then aggregated by a helper; the --counts mode gives only 3 width buckets, w<=8 / 9-32 / >32).
- Total patterns: 530,638
- unparsed (PCRE-only syntax Python's re rejects): 18,042 (3.4%); NOT classified, so any lookaround in them is uncounted
- no lookbehind: 508,636
- any lookbehind: 3,960
- primed 3,759 / inside-the-match 201

Per class (primed / inside / total):
- FA 231 / 5 / 236
- LIT: classify.py has no LIT class in this version; no number
- STOP 481 / 0 / 481
- ENDDROP 1,126 / 123 / 1,249
- SPLIT 1,509 / 19 / 1,528
- FLOAT 412 / 54 / 466
(236+481+1249+1528+466 = 3,960)

Lookbehind max WIDTH per pattern (max over its lookbehinds, from classify.py's maxlbw; width = max possible):
- <= 8: 3,695
- 9-32: 223  (cumulative <= 32: 3,918)
- 33-64: 12
- 65-65534: 2
- unbounded (>= 65535, e.g. (?<=a+)): 28
- > 64 total: 30; > 32 total: 42
classify.py records only the max width, so it cannot separate fixed from bounded-variable width; "variable" is reported as the unbounded bucket only (28). Note the 28 unbounded would be rejected by PCRE2 anyway.

Lookaheads: classify.py does not classify or count lookaheads. I used a small separate helper (scratch tools/la.py, same Python re parser, structural count only, no classification):
- patterns with any lookahead: 12,099 (2.3% of all; of parsed patterns 2.4%)
  - with a positive lookahead: 6,797; with a negative lookahead: 5,657 (overlap exists)
- with a lookahead whose body ENDS in an unbounded quantifier (last item or last item of last group/branch, e.g. (?=a+), (?!.*x.*)): 357 total (positive 238, negative 120; one pattern can have both)
- helper counts 3,962 patterns with any lookbehind vs classify.py's 3,960 (2-pattern parser-walk difference); the helper's lookahead numbers are indicative, not from classify.py.

Deletion: zip, extracted tree and rec.json deleted (see done message). pats.txt/class.tsv derived files also deleted (they contain patterns; harvest rule).

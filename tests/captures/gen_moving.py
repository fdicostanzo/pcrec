"""tests/captures/gen_moving.py -- writes moving.rxt beside it: groups that move, under `engine dfa` ([ENG-TDFA] step T2).

The patterns are those of the design's owner's page and of its worked examples (docs/design/dfa_engine/tag_design.md), with
subjects of every kind of answer; every expectation is libpcre2's, span and groups, by gen_empty_iteration.py's own means.
The same blocks are written without the engine line, so the VM keeps answering them too. Re-run after editing the list:

    PCREC_PCRE2_PATH=libpcre2-8.so.0 python3 tests/captures/gen_moving.py [--check-pcrec BUILD/pcrec]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finish_big  # noqa: E402
import gen_empty_iteration as gen  # noqa: E402

CASES = [
    (r"(\w+)=(\d+)", ["ab=12", "a=x b=3", "=1", "k=1 k2=22"], "the early end: the last edge is the match's own"),
    (r"^(.*),(.*),(.*)$", ["a,b,c", ",,", "a,b,c,d", "a,b", "x,y,z\n"], "the last commas win: a shift of saved places"),
    (r"^(.+),(.+),(.+)$", ["a,b,c", ",,,,,", "a,,b,,c"], "the same, where a field takes a comma"),
    (r"(?:(a+)+b|(a+)c)", ["aaab", "aaac", "aac aab", "a" * 12 + "c"], "the VM tries split after split"),
    (r"(a)|b", ["a", "b", "ab"], "a group a match may leave unset"),
    (r"(?:^|,)(\w+)$", ["ab", "x,ab", "a,b,cd", "a b"], "two searches in one matcher, each with its groups"),
    (r"(?:^|,)(\w*)$", ["", "a,", "a,b", ",\n"], "the same, and a match that is empty"),
    (r"(a)??", ["a", "", "ba"], "the retry after an empty match sets what the match did not"),
    (r"(|a)(b)?", ["ab", "b", "a"], "the same, two groups"),
    (r"(a*)(b*)", ["aabb", "b", "ba"], "the place between two groups"),
    (r"(a+)(\s*$)?", ["aa", "aa \n", "aa b"], "what stands after the match picks the groups"),
    (r"(?:a$(\n)|b$\n)", ["a\n", "b\n", "a\n\n"], "the last newline of the text is a step of its own"),
    (r"(?:(?<=a)(b)|(b))", ["ab", "bb", "cb"], "what stands before the match picks the groups"),
    (r"(a)?(.)*.", ["abb", "bab", "a"], "a loop that moves a saved place at each byte"),
    (r"(?:.b|(a))*(a)", ["aba", "abaa", "bba"], "a loop keeps an older place"),
]
BIG = {"comma-12": "twelve comma fields", "log-dots": "an access log with ten groups", "log-class": "the same with classes",
       "nginx-error": "optional parts", "semver": "a version number", "uri-rfc3986": "a web address, which can be empty"}


def big():
    for name, flags, pat, _, text in finish_big.rows():
        if name in BIG:
            lines = [x.decode("latin-1") for x in text.split(b"\n") if 3 < len(x) < 260]
            yield "(?%s)" % flags + pat.decode("latin-1"), [lines[0], lines[1], lines[-1], lines[0][: len(lines[0]) // 2]], BIG[name]


def main():
    out = ["# tests/captures/moving.rxt -- groups that move, reported by the DFA ([ENG-TDFA] step T2).",
           "# Written by gen_moving.py, whose list says what each row guards; every expectation is",
           "# libpcre2's, span and groups. Each block is written under `engine dfa` and without it.", ""]
    n = gen.write_blocks(out, CASES, ("dfa", "auto"))
    n += gen.write_blocks(out, big(), ("dfa", "auto"), lambda s: (0, 1, len(s) // 2, len(s)))
    text = "\n".join(out)
    with open(os.path.join(gen.HERE, "moving.rxt"), "w") as f:
        f.write(text)
    fails = gen.check_with(sys.argv[2], text, "moving.rxt") if sys.argv[1:2] == ["--check-pcrec"] else "not run"
    print("moving.rxt: %d patterns, %d pcre2-only; libpcre2 %s; pcrec check failures %s" % (len(CASES) + len(BIG), n, gen.p2.version(), fails))


if __name__ == "__main__":
    main()

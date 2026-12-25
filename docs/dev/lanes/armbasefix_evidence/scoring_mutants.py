#!/usr/bin/env python3
"""r314 F6: break one rule of the sabotage matrix's clean-tree scoring at a time; the self-test must go red.

usage: python3 -I scoring_mutants.py SCRATCH-DIR
Reads tests/mech/run_sabotage_matrix.sh beside this tree, takes its scoring functions and _clean_arm_selftest as they
stand, plants each mutant in a copy and runs the self-test. The first 30 are the review's own (its names kept). GONE =
the rule's code does not exist any more, so there is nothing left to break; its reason is printed."""
import os, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../.."))
S = open(os.path.join(ROOT, "tests/mech/run_sabotage_matrix.sh")).read()


def part(a, b):
    i = S.index(a)
    return S[i:S.index(b, i)]


SRC = part("clean_baseline() {", "# [DD-13b.W1.1 r46chk finding 2 / chk 2, FIXED]") + part("NOCOMPILE_ERE=", "# THE G2PRES ARMS' SCORER")
NO_KEYS = 'if [ -z "$keys" ] || [ -z "$ckeys" ]; then'
M = [
    ("key: file:line rule dropped", 'if (match(l, /^[^: ]+\\.rxt[a-z]*:[0-9]+: /))', "if (0)"),
    ("key: file:lost rule dropped", 'else if (match(l, /^[^: ]+\\.rxt[a-z]*: HARNESS FAILURE: worker /))', "else if (0)"),
    ("key: root not stripped", "l = substr(l, length(a) + 1)", "l = l"),
    ("no key -> base 0, not err", 'echo "err (clean-tree:no-case-key-parsed)"', 'echo "base"'),
    ("clean run without a summary accepted", 'echo "err (clean-tree:no-count)"', 'echo "new"'),
    ("fragment asks for its own file, not the target", None, "one clean run of the whole target; no per-file run exists"),
    ("key matched as a prefix", 'LC_ALL=C comm -23 <(printf \'%s\\n\' "$keys") <(printf \'%s\\n\' "$ckeys") | grep -c .',
     'n=0; for k in $keys; do case " $(echo $ckeys)" in *" $k"*) ;; *) n=$((n+1)) ;; esac; done; echo $n'),
    ("key of other files not filtered", None, "keys are compared whole, file and line; there is no filter"),
    ("harness: new is base", 'if [ "$new" -gt 0 ]; then', "if false; then"),
    ("harness: base is new", 'if [ "$new" -gt 0 ]; then', "if true; then"),
    ("verdict: harness base -> new", 'echo "base (', 'echo "new ('),
    ("verdict: harness err -> new", 'echo "err (clean-tree:no-case-key-parsed)"', 'echo "new"'),
    ("verdict: no clean count -> new", 'echo "err (clean-tree:no-count)"', "echo new"),
    ("verdict: red -> new", 'echo "red (clean', 'echo "new (clean'),
    ("verdict: encoding -gt -> -ge", None, "encoding has no rule of its own"),
    ("verdict: encoding scored like the rest", None, "that is the rule now"),
    ("verdict: every arm by count", 'elif [ "$cf" -eq 0 ]; then', 'elif [ "$suite" != harness ] && [ "$cf" -lt "$3" ]; then'),
    ("clean run: plant's tree", '    tree="$CLEAN_TREE"\n', "    :\n"),
    ("clean run: plant's pcrec", '    pcrec="$tree/build/pcrec"\n    lib="$tree/build/libpcrec.a"\n    mkdir -p', "    mkdir -p"),
    ("clean run: scores in the plant's work dir", '    work="$(mktemp -d "$MECH_SCRATCH/_clean/arm/$suite.XXXXXX")" || exit 1\n', "    :\n"),
    ("clean record: empty log accepted", '[ -s "$log" ] || fc="no-count"', ":"),
    ("clean record: non-number kept", None, "clean_verdict alone judges the number (mutant 13)"),
    ("score: clean tree never asked", 'cv="$(clean_verdict "$name" "$log" "$fc")"', "cv=new"),
    ("score: base still any_fail", "base*) fc=0 ;;", "base*) any_fail=1 ;;"),
    ("score: red arm not named", 'red_arms+=("$name$note")', ":"),
    ("score: unmeasured not set", "        *)     suite_bits+=(\"$cell\")\n               any_unmeasured=1\n",
     "        *)     suite_bits+=(\"$cell\")\n"),
    ("cache: no lock", 'if ln "$me" "$log.lock.$n" 2>/dev/null; then', 'if ln -f "$me" "$log.lock.$n" 2>/dev/null; then'),
    ("cache: never reused", '    while [ ! -e "$log.done" ]; do', '    rm -f "$log.done" "$log".lock.*; while [ ! -e "$log.done" ]; do'),
    ("harness clean: flags not passed", None, "the clean run is run_arm's own command, flags and all"),
    ("harness clean: flags not in the key", '"${SAB_HARNESS_RXTFLAGS:-${RXTFLAGS:-}}" | cksum', '"" | cksum'),
    # the rules added since
    ("+ pcrec alone from the plant", '    pcrec="$tree/build/pcrec"\n    lib', "    lib"),
    ("+ lib alone from the plant", '    lib="$tree/build/libpcrec.a"\n', ""),
    ("+ resolved root not stripped", "else if (index(l, c) == 1)", "else if (0)"),
    ("+ a key may hold a blank", "/^[^: ]+\\.rxt[a-z]*:[0-9]+: /", "/^[^:]+\\.rxt[a-z]*:[0-9]+: /"),
    ("+ greedy key", "/^[^: ]+\\.rxt[a-z]*:[0-9]+: /", "/^.+\\.rxt[a-z]*:[0-9]+: /"),
    ("+ no case ran accepted", '! grep -qE \'^cases (passed|failed): [1-9]\' "$blog"', "false"),
    ("+ target not in the key", '"$SAB_HARNESS_TARGET" \\\n', '"" \\\n'),
    ("+ encoding by count again", 'echo "red (clean-tree-red:$cf)"',
     '[ "$suite" = encoding ] && echo "new" || echo "red (clean-tree-red:$cf)"'),
    ("+ compile failure charged to the plant", '! { [ "$suite" = harness ] && grep', '! { false && grep'),
    ("+ compile failure never charged", 'if [ "$fc" -gt 0 ] && grep -qE', 'if false && grep -qE'),
    ("+ dead holder waited for", 'elif ! kill -0 "$holder" 2>/dev/null; then', "elif false; then"),
    ("+ live holder taken over", 'elif ! kill -0 "$holder" 2>/dev/null; then', "elif true; then"),
    ("+ no bound on the wait", '[ $((SECONDS - t0)) -ge "$CLEAN_WAIT" ]', "false"),
    ("+ log not checked", '{ : > "$log"; } 2>/dev/null || { echo "log-not-writable"; return 1; }', ":"),
    ("+ mark not checked", '{ echo "mark-not-writable"; return 1; }', ":"),
    ("+ clean_baseline's rc ignored", 'if [ "$rc" -ne 0 ]; then', "if false; then"),
    # K259: a runner that stopped early has no zero
    ("+ stopped runner scored", 'if [ "$fc" -eq 0 ] && stop="$(arm_stopped)"; then', "if false; then"),
    ("+ stopped clean run accepted", '[ "$fc" != 0 ] || ! arm_stopped > /dev/null || fc="no-count"', ":"),
    ("+ exit status not recorded", '[ "$rc" -eq 0 ] || echo "$rc" >> "$work/arm_rc"', ":"),
    ("+ status record not emptied", 'arm_run() { : > "$work/arm_rc"; run_arm; }', "arm_run() { run_arm; }"),
    ("+ no status excused", 'case "$suite:$rc" in pc4:1|framebuffer:3) continue ;; esac', ":"),
    ("+ every status excused", "pc4:1|framebuffer:3) continue", "*) continue"),
    ("+ pc4 excuses any status", "pc4:1|", "pc4:*|"),
]


def run(text, d):
    p = os.path.join(d, "mutant.sh")
    with open(p, "w") as fh:
        fh.write(text)
    # a rule that goes missing may loop for ever: 20 s is red
    try:
        r = subprocess.run(["bash", "-c", 'set -u; . "$1"; MECH_SCRATCH="$2"; CLEAN_WAIT=5; _clean_arm_selftest', "x", p, d],
                           capture_output=True, text=True, timeout=20)
        return r.returncode, r.stderr.strip().split("\n")[0][:150]
    except subprocess.TimeoutExpired:
        return 124, "no end in 20 s"


def main():
    d = sys.argv[1]
    rc, why = run(SRC, d)
    print("unbroken: rc=%d %s" % (rc, why))
    bad, killed, gone = int(rc != 0), 0, 0
    for name, a, b in M:
        if a is None:
            gone += 1
            print("GONE     %s: %s" % (name, b))
            continue
        if a not in SRC:
            bad += 1
            print("NOANCHOR " + name)
            continue
        rc, why = run(SRC.replace(a, b), d)
        killed += rc != 0
        bad += rc == 0
        print("%s %s | %s" % ("killed  " if rc else "SURVIVES", name, why))
    print("scoring_mutants: DONE rc=%d mutants=%d killed=%d gone=%d" % (bool(bad), len(M), killed, gone))
    return bool(bad)


sys.exit(main())

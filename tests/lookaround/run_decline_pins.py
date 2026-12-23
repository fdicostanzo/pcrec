#!/usr/bin/env python3
"""tests/lookaround/run_decline_pins.py -- [CHECKERS] U3 step 3's BINDING PINS
(docs/design/checkers/checkers.md "U3: the default flip", step 3; D206): the lookaround
DFA's size policy, on the default (build/pcrec-harness, for its trace line),
against the TWIN, `build/pcrec -fno-long-lookaround-dfa` (the row-2 deny: the
program this compiler emitted before the flip, step 2's identity). U3 step 4c:
the reference was `build/pcrec`'s default until the flip made it the subject
itself. Under `-fprefilter` the reference is the deny's `-fprefilter` compile
(`build/pcrec -fno-long-lookaround-dfa -fprefilter`): the row leaves by its
deny there and by its yield in the subject, two routes, where the old
reference `build/pcrec -fprefilter` was the subject's own program (review
r232 F2); tests/core/run_core_tests.sh's twin pins hold both to the
pre-flip hash.

Per (pin, arm), arms `--engine=auto`, `--engine=dfa`, `-fprefilter`:
  SITE: the driver's trace line `DFABUILD\tdecline=product\tsite=X` (lb -> A,
    cells -> B, any other X -> C); no line and RX_ENGINE "dfa" -> admit; under
    -fprefilter no line -> yields. EQUALS the design's per-arm column
    (SITE_designed, docs/dev/lanes/u3plan_evidence/rev111_site.txt, copied
    into PINS below by lane u3s3; a change of either is a re-derivation).
  DECLINED, auto arm: RX_ENGINE_SEL "declined-lookaround-dfa"; RX_ENGINE_WHY
    names the site; the artifact equals the twin's once both lose THE STAMP LINE
    SET (scripts/emit_sweep.py's DECLINE_NORM, the one table); the facts
    listing's rows of the pin's own encoding likewise; stderr equal, the size
    note's two byte figures aside (they count the stamp lines' bytes).
  DECLINED, --engine=dfa: rc and stderr equal the twin's.
  -fprefilter: no decline line, and bytes, rc and stderr equal the deny's.
Then the PLANT WITNESSES (one per mutation in the design's Plants list that
no pin row already kills): the raised dial's site-C exits, the size-cap
switch's witness, the yield, and two trace pins on the site-B count.
Parallel on PROCS (default: the CPU count).
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import emit_sweep as es   # noqa: E402  (DECLINE_NORM, the one normalizer table)
PC = os.environ.get("PCREC", os.path.join(ROOT, "build", "pcrec"))
# the harness BESIDE $PCREC by default (r197 F12: under `make ubsan`/`asan`/
# `san` PCREC names the instrumented build, and its harness is the one to run)
HARN = os.environ.get("PCREC_HARNESS", os.path.join(os.path.dirname(PC), "pcrec-harness"))
TMP = os.environ.get("TMPDIR") or "/var/tmp"
RAISED = "--max-lookaround-dfa-cells=2147483647"
# the reference per arm: the deny (the twin), under -fprefilter too (r232 F2: the
# row leaves by the deny there, by the yield in the subject)
TWIN = {"auto": ["-fno-long-lookaround-dfa"], "dfa": ["-fno-long-lookaround-dfa"],
        "pf": ["-fno-long-lookaround-dfa"]}

# (tag, arm, expected site, base flags, pattern): the step-3 pins x arms
PINS = [
    ('A-x65', 'auto', 'A', '', '(?<=a{65535})x'),
    ('A-x65', 'dfa', 'A', '', '(?<=a{65535})x'),
    ('A-x65', 'pf', 'yields', '', '(?<=a{65535})x'),
    ('A-x65b', 'auto', 'A', '', '(?<=(?:a{1000}){65})x'),
    ('A-x65b', 'dfa', 'A', '', '(?<=(?:a{1000}){65})x'),
    ('A-x65b', 'pf', 'yields', '', '(?<=(?:a{1000}){65})x'),
    ('A-31999', 'auto', 'A', '', '(?<=a{31999})x'),
    ('A-31999', 'dfa', 'A', '', '(?<=a{31999})x'),
    ('A-31999', 'pf', 'yields', '', '(?<=a{31999})x'),
    ('A-32000', 'auto', 'A', '', '(?<=a{32000})x'),
    ('A-32000', 'dfa', 'A', '', '(?<=a{32000})x'),
    ('A-32000', 'pf', 'yields', '', '(?<=a{32000})x'),
    ('A-ahead32000', 'auto', 'A', '', 'x(?=y{32000})'),
    ('A-ahead32000', 'dfa', 'A', '', 'x(?=y{32000})'),
    ('A-ahead32000', 'pf', 'yields', '', 'x(?=y{32000})'),
    ('A-nest', 'auto', 'A', '', '(?<=(?:ab{99}){400})x'),
    ('A-nest', 'dfa', 'A', '', '(?<=(?:ab{99}){400})x'),
    ('A-nest', 'pf', 'yields', '', '(?<=(?:ab{99}){400})x'),
    ('A-two9000', 'auto', 'A', '', '(?<=a{9000})x(?=y{9000})'),
    ('A-two9000', 'dfa', 'A', '', '(?<=a{9000})x(?=y{9000})'),
    ('A-two9000', 'pf', 'yields', '', '(?<=a{9000})x(?=y{9000})'),
    ('B-pL', 'auto', 'B', '-e utf8', '(?<=\\p{L})x'),
    ('B-pL', 'dfa', 'B', '-e utf8', '(?<=\\p{L})x'),
    ('B-pL', 'pf', 'yields', '-e utf8', '(?<=\\p{L})x'),
    ('B-npL', 'auto', 'B', '-e utf8', '(?<!\\p{L})x'),
    ('B-npL', 'dfa', 'B', '-e utf8', '(?<!\\p{L})x'),
    ('B-npL', 'pf', 'yields', '-e utf8', '(?<!\\p{L})x'),
    ('B-r161-1', 'auto', 'B', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){1}'),
    ('B-r161-1', 'dfa', 'B', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){1}'),
    ('B-r161-1', 'pf', 'yields', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){1}'),
    ('B-r161-2', 'auto', 'B', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){2}'),
    ('B-r161-2', 'dfa', 'B', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){2}'),
    ('B-r161-2', 'pf', 'yields', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){2}'),
    ('B-r161-5', 'auto', 'B', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){5}'),
    ('B-r161-5', 'dfa', 'B', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){5}'),
    ('B-r161-5', 'pf', 'yields', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){5}'),
    ('B-r161-10', 'auto', 'B', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){10}'),
    ('B-r161-10', 'dfa', 'B', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){10}'),
    ('B-r161-10', 'pf', 'yields', '', '(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){10}'),
    ('B-ucp', 'auto', 'B', '-e utf8 --ucp', '(?<!é)\\w+'),
    ('B-ucp', 'dfa', 'B', '-e utf8 --ucp', '(?<!é)\\w+'),
    ('B-ucp', 'pf', 'yields', '-e utf8 --ucp', '(?<!é)\\w+'),
    ('B-aab13', 'auto', 'B', '', '(?<=a[ab]{13})b*'),
    ('B-aab13', 'dfa', 'B', '', '(?<=a[ab]{13})b*'),
    ('B-aab13', 'pf', 'yields', '', '(?<=a[ab]{13})b*'),
    ('B-AZ12', 'auto', 'B', '', '(?<=[A-Z][A-Za-z]{12})x'),
    ('B-AZ12', 'dfa', 'B', '', '(?<=[A-Z][A-Za-z]{12})x'),
    ('B-AZ12', 'pf', 'yields', '', '(?<=[A-Z][A-Za-z]{12})x'),
    ('B-adot12', 'auto', 'B', '', '(?<=a.{12})x'),
    ('B-adot12', 'dfa', 'B', '', '(?<=a.{12})x'),
    ('B-adot12', 'pf', 'yields', '', '(?<=a.{12})x'),
    ('B-dw10', 'auto', 'B', '', '(?<=\\d\\w{10})\\s'),
    ('B-dw10', 'dfa', 'B', '', '(?<=\\d\\w{10})\\s'),
    ('B-dw10', 'pf', 'yields', '', '(?<=\\d\\w{10})\\s'),
    ('B-a2000', 'auto', 'B', '', '(?<=a{2000})x'),
    ('B-a2000', 'dfa', 'B', '', '(?<=a{2000})x'),
    ('B-a2000', 'pf', 'yields', '', '(?<=a{2000})x'),
    ('B-adot13', 'auto', 'B', '', '(?<=a.{13})x'),
    ('B-adot13', 'dfa', 'B', '', '(?<=a.{13})x'),
    ('B-adot13', 'pf', 'yields', '', '(?<=a.{13})x'),
    ('B-adot14', 'auto', 'B', '', '(?<=a.{14})x'),
    ('B-adot14', 'dfa', 'B', '', '(?<=a.{14})x'),
    ('B-adot14', 'pf', 'yields', '', '(?<=a.{14})x'),
    ('B-aab14', 'auto', 'B', '', '(?<=a[ab]{14})b*'),
    ('B-aab14', 'dfa', 'B', '', '(?<=a[ab]{14})b*'),
    ('B-aab14', 'pf', 'yields', '', '(?<=a[ab]{14})b*'),
    ('B-zz12', 'auto', 'B', '', '(?<=zz)[ab]*a[ab]{12}c'),
    ('B-zz12', 'dfa', 'B', '', '(?<=zz)[ab]*a[ab]{12}c'),
    ('B-zz12', 'pf', 'yields', '', '(?<=zz)[ab]*a[ab]{12}c'),
    ('B-zz13', 'auto', 'B', '', '(?<=zz)[ab]*a[ab]{13}c'),
    ('B-zz13', 'dfa', 'B', '', '(?<=zz)[ab]*a[ab]{13}c'),
    ('B-zz13', 'pf', 'yields', '', '(?<=zz)[ab]*a[ab]{13}c'),
    ('B-layered5', 'auto', 'B', '', '(?<=[a-z]{3})(?<!x[0-9])(?<=[a-m][a-z]{2})[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})'),
    ('B-layered5', 'dfa', 'B', '', '(?<=[a-z]{3})(?<!x[0-9])(?<=[a-m][a-z]{2})[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})'),
    ('B-layered5', 'pf', 'yields', '', '(?<=[a-z]{3})(?<!x[0-9])(?<=[a-m][a-z]{2})[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})'),
    ('B-crep', 'auto', 'B', '', '(?<=ab)c{20000}'),
    ('B-crep', 'dfa', 'B', '', '(?<=ab)c{20000}'),
    ('B-crep', 'pf', 'yields', '', '(?<=ab)c{20000}'),
    ('B-dblexit', 'auto', 'B', '', '(?<=ab)c[ab]*a[ab]{20}'),
    ('B-dblexit', 'dfa', 'B', '', '(?<=ab)c[ab]*a[ab]{20}'),
    ('B-dblexit', 'pf', 'yields', '', '(?<=ab)c[ab]*a[ab]{20}'),
    ('B-two3000', 'auto', 'B', '', '(?<=a{3000})x(?=y{3000})'),
    ('B-two3000', 'dfa', 'B', '', '(?<=a{3000})x(?=y{3000})'),
    ('B-two3000', 'pf', 'yields', '', '(?<=a{3000})x(?=y{3000})'),
    ('B-ahead9000', 'auto', 'B', '', 'x(?=y{9000})'),
    ('B-ahead9000', 'dfa', 'B', '', 'x(?=y{9000})'),
    ('B-ahead9000', 'pf', 'yields', '', 'x(?=y{9000})'),
    ('B-dead', 'auto', 'B', '', '(?:(?<=ab)x){0}[ab]*a[ab]{12}c'),
    ('B-dead', 'dfa', 'B', '', '(?:(?<=ab)x){0}[ab]*a[ab]{12}c'),
    ('B-dead', 'pf', 'yields', '', '(?:(?<=ab)x){0}[ab]*a[ab]{12}c'),
    ('C-a8000', 'auto', 'C', '', '(?<=a{8000})x'),
    ('C-a8000', 'dfa', 'B', '', '(?<=a{8000})x'),
    ('C-a8000', 'pf', 'yields', '', '(?<=a{8000})x'),
    ('C-nfacap', 'auto', 'C', '', 'x(?=(?:y{1,50000}){3})'),
    ('C-nfacap', 'dfa', 'C', '', 'x(?=(?:y{1,50000}){3})'),
    ('C-nfacap', 'pf', 'yields', '', 'x(?=(?:y{1,50000}){3})'),
    ('C-goto', 'auto', 'C', '', '^(?s)(?=.{2}).{12000}'),
    ('C-goto', 'dfa', 'C', '', '^(?s)(?=.{2}).{12000}'),
    ('C-goto', 'pf', 'yields', '', '^(?s)(?=.{2}).{12000}'),
    ('C-nfacap-pre', 'auto', 'C', '', '(?:y{1,50000}){3}(?<=ab)c'),
    ('C-nfacap-pre', 'dfa', 'C', '', '(?:y{1,50000}){3}(?<=ab)c'),
    ('C-nfacap-pre', 'pf', 'yields', '', '(?:y{1,50000}){3}(?<=ab)c'),
    ('adm-m5904', 'auto', 'admit', '', '(?<=abcdefghijklmnopqrstuvwxyz0123456789)!'),
    ('adm-m5904', 'dfa', 'admit', '', '(?<=abcdefghijklmnopqrstuvwxyz0123456789)!'),
    ('adm-m5904', 'pf', 'yields', '', '(?<=abcdefghijklmnopqrstuvwxyz0123456789)!'),
    ('adm-x300', 'auto', 'admit', '', '(?<!x{300})c+'),
    ('adm-x300', 'dfa', 'admit', '', '(?<!x{300})c+'),
    ('adm-x300', 'pf', 'yields', '', '(?<!x{300})c+'),
    ('adm-a300', 'auto', 'admit', '', '(?<=a{300})c+'),
    ('adm-a300', 'dfa', 'admit', '', '(?<=a{300})c+'),
    ('adm-a300', 'pf', 'yields', '', '(?<=a{300})c+'),
    ('adm-ab64', 'auto', 'admit', '', '(?<=ab{64})b*'),
    ('adm-ab64', 'dfa', 'admit', '', '(?<=ab{64})b*'),
    ('adm-ab64', 'pf', 'yields', '', '(?<=ab{64})b*'),
    ('adm-ab32', 'auto', 'admit', '', '(?<=ab{32})b*'),
    ('adm-ab32', 'dfa', 'admit', '', '(?<=ab{32})b*'),
    ('adm-ab32', 'pf', 'yields', '', '(?<=ab{32})b*'),
    ('adm-y300', 'auto', 'admit', '', 'x(?=y{300})'),
    ('adm-y300', 'dfa', 'admit', '', 'x(?=y{300})'),
    ('adm-y300', 'pf', 'yields', '', 'x(?=y{300})'),
    ('adm-dead40000', 'auto', 'admit', '', '(?:(?<=a{40000})x){0}y'),
    ('adm-dead40000', 'dfa', 'admit', '', '(?:(?<=a{40000})x){0}y'),
    ('adm-dead40000', 'pf', 'yields', '', '(?:(?<=a{40000})x){0}y'),
    ('adm-layered4', 'auto', 'admit', '', '(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})'),
    ('adm-layered4', 'dfa', 'admit', '', '(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})'),
    ('adm-layered4', 'pf', 'yields', '', '(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})'),
    ('adm-define9000', 'auto', 'admit', '', '(?(DEFINE)(?<=a{9000})x)(?<=ab{3})y'),
    ('adm-define9000', 'dfa', 'admit', '', '(?(DEFINE)(?<=a{9000})x)(?<=ab{3})y'),
    ('adm-define9000', 'pf', 'yields', '', '(?(DEFINE)(?<=a{9000})x)(?<=ab{3})y'),
    ('adm-define20000', 'auto', 'admit', '', '(?(DEFINE)(?<=a{20000})x)(?<=ab{3})y'),
    ('adm-define20000', 'dfa', 'admit', '', '(?(DEFINE)(?<=a{20000})x)(?<=ab{3})y'),
    ('adm-define20000', 'pf', 'yields', '', '(?(DEFINE)(?<=a{20000})x)(?<=ab{3})y'),
    ('adm-row1', 'auto', 'admit', '', '(?<=ab{3})x(?:(?<=x)){5000}y'),
    ('adm-row1', 'dfa', 'admit', '', '(?<=ab{3})x(?:(?<=x)){5000}y'),
    ('adm-row1', 'pf', 'yields', '', '(?<=ab{3})x(?:(?<=x)){5000}y'),
    ('adm-rep2', 'auto', 'admit', '', '(?:(?<=ab{40})c){2,}'),
    ('adm-rep2', 'dfa', 'admit', '', '(?:(?<=ab{40})c){2,}'),
    ('adm-rep2', 'pf', 'yields', '', '(?:(?<=ab{40})c){2,}'),
    ('adm-e100', 'auto', 'admit', '-e utf8', '(?<=é{100})x'),
    ('adm-e100', 'dfa', 'admit', '-e utf8', '(?<=é{100})x'),
    ('adm-e100', 'pf', 'yields', '-e utf8', '(?<=é{100})x'),
]

# The PLANT WITNESSES (checkers.md U3, Plants): (tag, extra flags, pattern,
# expected trace site, expected RX_ENGINE_SEL, expected max acells or None).
WITNESSES = [
    # `degrading` on with `fof` FIT_FOF_IN: --size-cap=refuse would deny the
    # row and the [SEL-1] rows would stamp; the decline stands
    ("w-sizecap-refuse", "--size-cap=refuse", r"(?<=\d\w{10})\s", "cells", "declined-lookaround-dfa", None),
    # the row's `on` cell, one REACH witness per live exit, each under the
    # RAISED dial so site B does not pre-empt it ([MECH-REACH])
    ("w-on-size", RAISED, "(?<=a.{13})x", "size", "declined-lookaround-dfa", None),
    ("w-on-n1", RAISED, "(?<=a{8000})x", "auto-budget", "declined-lookaround-dfa", None),
    ("w-on-nfa-body", RAISED, "x(?=(?:y{1,50000}){3})", "nfa-states", "declined-lookaround-dfa", None),
    ("w-on-nfa-host", RAISED, "(?:y{1,50000}){3}(?<=ab)c", "nfa-states", "declined-lookaround-dfa", None),
    ("w-on-goto", RAISED, "^(?s)(?=.{2}).{12000}", "states-goto", "declined-lookaround-dfa", None),
    ("w-on-table", RAISED, "(?<=a.{14})x", "states", "declined-lookaround-dfa", None),
    # site B's count: priming rows counted (m5904 8,401; 7,032 without them),
    # optional machines not (layered k = 4: 9,174; 9,479 with its match-here)
    ("w-acells-prime", "", "(?<=abcdefghijklmnopqrstuvwxyz0123456789)!", "", "selected", 8401),
    ("w-acells-opt", "", "(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})", "", "selected", 9174),
    # site A reads the builder's own entries (nfa->chks[]), never the AST: a
    # DEFINE body of minimum width >= the budget hosts no checker, so the
    # build admits it at 113 cells (r193 F14 (a))
    ("w-lb-chks", "", "(?(DEFINE)(?<=a{20000})x)(?<=ab{3})y", "", "selected", 113),
    # the yield (tuning.md §2.5¶11): the small mover under -fprefilter is today's
    ("w-yield", "-fprefilter", "(?<=ab)c", "", "selected", None),
    # the dial SATURATES (limits.md §3.3.2¶1, r197 F1): 2^63 and 2^64 - 1 are
    # "as large as the count expresses", never a wrapped negative budget;
    # a wrap at site A declines on the lower bound (3), at site B on the count
    ("w-dial-2p63", "--max-lookaround-dfa-cells=9223372036854775808", "(?<=ab)c", "", "selected", None),
    ("w-dial-max", "--max-lookaround-dfa-cells=18446744073709551615", "(?<=ab)c", "", "selected", None),
    ("w-dial-2p63-dfa", "--max-lookaround-dfa-cells=9223372036854775808 --engine=dfa", "(?<=ab)c", "", "forced", None),
    # a decline whose deny compile takes a SIZE rung (r197 F2): the size-cap
    # retry's figure moves with the stamp lines' bytes (limits.md §3.3.4a¶2),
    # by more than 0 and at most their length; nothing else differs
    ("w-size-rung", "-e utf8 --ucp", "\\w+(?<!é)\\w+", "cells", "declined-lookaround-dfa", None),
]

WARN = re.compile(rb"large artifact: \d+ bytes of emitted C source \(\d+ of code\)")
TRACE = re.compile(rb"^(DFABUILD|DFACHK)\t.*\n", re.M)
ARM = {"auto": [], "dfa": ["--engine=dfa"], "pf": ["-fprefilter"]}
SITE_OF = {"lb": "A", "cells": "B"}


def run(argv, pat, out):
    """`out` is DIR/a.c: the two sides write one basename in two dirs (the
    artifact's `#include "<basename>.h"` line reads -o)."""
    if out:
        os.makedirs(os.path.dirname(out), exist_ok=True)
    if out and os.path.exists(out):
        os.remove(out)
    a = argv + (["-o", out] if out else []) + ["--pattern", pat]
    try:
        r = subprocess.run(a, capture_output=True, timeout=600,
                           env=dict(os.environ, PCREC_DFA_BUILD_TRACE="1"))
    except subprocess.TimeoutExpired:
        return "TIMEOUT", b"", b""
    c = open(out, "rb").read() if out and os.path.exists(out) else b""
    return r.returncode, (c if out else r.stdout), r.stderr


def stamp(c, n):
    m = re.search(rb'^#define RX_' + n.encode() + rb' "(.*)"$', c, re.M)
    return m.group(1).decode("utf8", "replace") if m else ""


def dsite(err):
    m = re.search(rb"^DFABUILD\tdecline=product\tsite=(\S+)$", err, re.M)
    return m.group(1).decode() if m else ""


def clean_err(err):
    return WARN.sub(b"large artifact: N bytes of emitted C source (N of code)", TRACE.sub(b"", err))


def facts_enc(blob, enc):
    return b"".join(l for l in blob.splitlines(True) if l.startswith(enc + b"\t"))


def why_names(why, site):
    """RX_ENGINE_WHY names the site: A the lower bound, B the running count,
    C the crossed limit's own text (neither of the two)."""
    if not why.startswith("lookaround DFA: "):
        return False
    lb = why.startswith("lookaround DFA: lower bound ")
    cnt = not lb and re.match(r"lookaround DFA: \d+ cells > budget \d+ ", why) is not None
    return {"A": lb, "B": cnt}.get(site, not lb and not cnt)


def pin(row, idx):
    tag, arm, want, base, pat = row
    d = os.path.join(TMP, "decline_pins.%d.%d" % (os.getpid(), idx))
    os.makedirs(d, exist_ok=True)
    fl = ["--features", "all", "-p", "rx"] + base.split() + ARM[arm]
    bad = []
    t_rc, t_c, t_err = run([HARN] + fl, pat, os.path.join(d, "t", "a.c"))
    d_rc, d_c, d_err = run([PC] + TWIN[arm] + fl, pat, os.path.join(d, "d", "a.c"))
    s = dsite(t_err)
    obs = SITE_OF.get(s, "C") if s else "yields" if arm == "pf" else \
        "admit" if t_rc == 0 and stamp(t_c, "ENGINE") == "dfa" else "rc%s" % t_rc
    if obs != want:
        bad.append("site %s, expected %s" % (obs, want))
    # the DECLINED asserts are gated on the DESIGNED site, never on the
    # trace line (r197 F10: a plant that loses the line must still meet them)
    if arm == "auto" and want in ("A", "B", "C"):
        if stamp(t_c, "ENGINE_SEL") != "declined-lookaround-dfa":
            bad.append("RX_ENGINE_SEL '%s'" % stamp(t_c, "ENGINE_SEL"))
        why = stamp(t_c, "ENGINE_WHY")
        if not why_names(why, want):
            bad.append("RX_ENGINE_WHY '%s' does not name site %s" % (why, want))
        if not d_c or not es.decline_equal("c-default", d_c, t_c):
            bad.append("the artifact differs from the twin's beyond the stamp line set")
        enc = b"utf8" if "utf8" in base else b"byte"
        _, tf, _ = run([HARN, "--emit-facts=byte,utf8"] + fl, pat, None)
        _, df, _ = run([PC, "--emit-facts=byte,utf8"] + TWIN[arm] + fl, pat, None)
        if not df or not es.decline_equal("facts", facts_enc(df, enc), facts_enc(tf, enc)):
            bad.append("the %s facts rows differ from the twin's beyond the stamp rows" % enc.decode())
        if clean_err(t_err) != clean_err(d_err):
            bad.append("stderr differs from the twin's")
    if arm == "dfa" and want in ("A", "B", "C") and (t_rc != d_rc or clean_err(t_err) != clean_err(d_err)):
        bad.append("--engine=dfa: rc/stderr %s/%r, the twin's %s/%r" % (t_rc, clean_err(t_err)[:90], d_rc, clean_err(d_err)[:90]))
    if arm == "pf" and (s or t_c != d_c or t_rc != d_rc or TRACE.sub(b"", t_err) != TRACE.sub(b"", d_err)):
        bad.append("-fprefilter: not the deny's -fprefilter compile (bytes, rc or stderr), or a decline line")
    subprocess.run(["rm", "-rf", d])
    return "%s %s [%s]" % (tag, arm, pat[:50]), bad, obs


def witness(row, idx):
    tag, extra, pat, want_site, want_sel, want_acells = row
    d = os.path.join(TMP, "decline_wit.%d.%d" % (os.getpid(), idx))
    os.makedirs(d, exist_ok=True)
    fl = ["--features", "all", "-p", "rx"] + extra.split()
    t_rc, t_c, t_err = run([HARN] + fl, pat, os.path.join(d, "t", "a.c"))
    bad = []
    if t_rc != 0:
        bad.append("rc %s: %s" % (t_rc, TRACE.sub(b"", t_err)[:120]))
    if dsite(t_err) != want_site:
        bad.append("trace site '%s', expected '%s'" % (dsite(t_err), want_site))
    if stamp(t_c, "ENGINE_SEL") != want_sel:
        bad.append("RX_ENGINE_SEL '%s', expected '%s'" % (stamp(t_c, "ENGINE_SEL"), want_sel))
    if want_acells is not None:
        got = max([int(x) for x in re.findall(rb"acells=(\d+)", t_err)] or [-1])
        if got != want_acells:
            bad.append("the attempt's cells count %d, expected %d" % (got, want_acells))
    if tag == "w-size-rung":
        d_rc, d_c, d_err = run([PC, "-fno-long-lookaround-dfa"] + fl, pat, os.path.join(d, "d", "a.c"))
        fig = re.compile(rb'^#define RX_VM_PREFILTER_WHY "size cap retry, [a-z]+ (\d+) > \d+"\n', re.M)
        mt, md = fig.search(t_c), fig.search(d_c)
        stamp_len = sum(len(m.group(0)) for k, rx in es.DECLINE_NORM if k == "c" for m in rx.finditer(t_c))
        if not mt or not md:
            bad.append("no size-cap retry figure on both sides (today's no longer takes the rung: re-witness)")
        else:
            delta = int(mt.group(1)) - int(md.group(1))
            if not 0 < delta <= stamp_len:
                bad.append("figure moved by %d, outside (0, %d] (the stamp lines' bytes)" % (delta, stamp_len))
            if es.decline_normalized("c", fig.sub(b"", t_c)) != es.decline_normalized("c", fig.sub(b"", d_c)):
                bad.append("the artifact differs from today's beyond the stamp line set and the size figure")
        if d_rc != t_rc or clean_err(t_err) != clean_err(d_err):
            bad.append("rc/stderr differ from today's")
    if tag == "w-yield":
        d_rc, d_c, d_err = run([PC, "-fno-long-lookaround-dfa"] + fl, pat, os.path.join(d, "d", "a.c"))
        if t_c != d_c or t_rc != d_rc or TRACE.sub(b"", t_err) != TRACE.sub(b"", d_err):
            bad.append("not the deny's -fprefilter compile")
    subprocess.run(["rm", "-rf", d])
    return "%s [%s %s]" % (tag, extra, pat[:50]), bad, None


def main():
    for b in (PC, HARN):
        if not os.access(b, os.X_OK):
            print("FAIL: no binary at %s (build it first)" % b)
            print("checks passed: 0\nchecks failed: 1")
            return 1
    procs = int(os.environ.get("PROCS") or os.cpu_count() or 4)
    npass = nfail = 0
    sites = {}
    with ThreadPoolExecutor(procs) as ex:
        res = list(ex.map(lambda a: pin(*a), [(r, i) for i, r in enumerate(PINS)]))
        res += list(ex.map(lambda a: witness(*a), [(r, i) for i, r in enumerate(WITNESSES)]))
    for name, bad, obs in res:
        if obs:
            sites[obs] = sites.get(obs, 0) + 1
        if bad:
            nfail += 1
            print("FAIL: %s: %s" % (name, "; ".join(bad)))
        else:
            npass += 1
    # K35: the populations are counted, never assumed
    want_n = {"A": 14, "B": 47, "C": 7, "admit": 26, "yields": 47}
    if len(PINS) != 141 or len(WITNESSES) != 15:
        nfail += 1
        print("FAIL: population: %d pin-arms (pinned 141), %d witnesses (pinned 15)" % (len(PINS), len(WITNESSES)))
    for k, n in want_n.items():
        if sites.get(k, 0) != n:
            nfail += 1
            print("FAIL: site %s observed on %d pin-arms, pinned %d" % (k, sites.get(k, 0), n))
    print("decline pins: sites observed %s" % ", ".join("%s=%d" % kv for kv in sorted(sites.items())))
    print("checks passed: %d" % npass)
    print("checks failed: %d" % nfail)
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())

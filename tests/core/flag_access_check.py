#!/usr/bin/env python3
"""[FLAG-ACCESS] the option word's reader census as a gate.

Every read of `pcrec_options.flags` under src/, cli/ and lib/ goes through
the four accessors in src/core/internal.h (`pcrec_flags_has`, `pcrec_opt_has`,
`pcrec_flags_masked`, `pcrec_flags_without`). This check refuses a raw read
(`flags & PCREC_X`, `x & PCREC_X`, `r->deny & flags`, `flags & ~mask`)
anywhere outside the accessor block, which internal.h brackets with the
`FLAG-ACCESS-BEGIN` / `FLAG-ACCESS-END` marker comments.

THE CONTROL SHARES NOTHING WITH THE THING IT CONTROLS. The key population
(which macros are option bits) is read from lib/pcrec.h's own
`PCREC_BIT(n)` definitions, not from the accessor or the call sites; the
detector is proved by SELF-TEST FIXTURES that live in this file as literals
(lines that MUST be flagged and lines that MUST NOT), run through the same
detector before the tree is scanned; and two POPULATION floors make a scan
that silently saw nothing a failure (learnings.md section 3, K35):
the number of option bits parsed and the number of accessor call sites seen.

[FLAG-DEMOTE] (docs/design/flag_demote_map.md 1.1, r241 F9): the key
population is the UNION of lib/pcrec.h's `PCREC_BIT(n)` keys and the
`PCREC_XAXIS` rows of src/core/axes.def (the internal keys' one home);
MIN_BITS reads the union. Three rules beyond the raw-read rule (rule 1,
which also counts `pcrec_axis_on` and the masked forms as accessors):
  rule 2  a read of a `PcrecXSet`'s `.xbits` outside a FLAG-ACCESS block;
  rule 3  an integer cast of an expression naming `PCREC_XKEY`, `xdeny` or
          `xkey` (an internal key forced into a public word);
  KNOWN   `PCREC_FLAGS_KNOWN`'s operands (src/core/internal.h) equal the
          parsed public key set (two writings, compared).
Each rule has MUST_FLAG/MUST_PASS fixtures run before the scan.

Usage: flag_access_check.py ROOT     (exit 0 clean, 1 findings, 2 setup error)
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import list_files  # population pins (D209 item 4)

BEGIN = "FLAG-ACCESS-BEGIN"
END = "FLAG-ACCESS-END"
MIN_BITS = 50          # the union: 56 public PCREC_BIT keys + 2 PCREC_XAXIS rows
                       # at [FLAG-DEMOTE] C1 (`python3 -I tests/core/flag_access_check.py .`)
MIN_ACCESSOR_USES = 55 # the census at the lane: 63 reads replaced

def strip_noise(text):
    """Blank comments and string/char literals, keeping line structure."""
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join("\n" if ch == "\n" else " " for ch in text[i:j]))
            i = j
        elif text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c in "\"'":
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == "\\" else 1
            j = min(j + 1, n)
            out.append("".join("\n" if ch == "\n" else " " for ch in text[i:j]))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)

def option_keys(pcrec_h):
    """Names of the option-word keys: every macro/enumerator bound to PCREC_BIT(n)."""
    txt = strip_noise(open(pcrec_h, encoding="utf-8").read())
    keys = set(re.findall(r"\b(PCREC_[A-Z0-9_]+)\s*=\s*PCREC_BIT\s*\(", txt))
    keys |= set(re.findall(r"#\s*define\s+(PCREC_[A-Z0-9_]+)\s+PCREC_BIT\s*\(", txt))
    return keys

def internal_keys(axes_def):
    """Names of the internal keys: every PCREC_XAXIS row of core/axes.def."""
    txt = strip_noise_keep_strings(open(axes_def, encoding="utf-8").read())
    return set(re.findall(r"^\s*PCREC_XAXIS\s*\(\s*\d+\s*,\s*(\w+)", txt, re.M))

def strip_noise_keep_strings(text):
    """Blank comments only (a row's lever cell is a string)."""
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S)

def known_operands(internal_h):
    """The operand names of `#define PCREC_FLAGS_KNOWN (...)`, or None."""
    txt = open(internal_h, encoding="utf-8").read()
    m = re.search(r"#\s*define\s+PCREC_FLAGS_KNOWN\b((?:[^\n]*\\\n)*[^\n]*)", txt)
    return set(re.findall(r"\bPCREC_[A-Z0-9_]+\b", m.group(1))) if m else None

BITS_RE = re.compile(r"(?:\.|->)\s*xbits\b")
XCAST_RE = re.compile(r"\(\s*(?:u?int\d*_t|unsigned(?:\s+long)*|long(?:\s+long)?|int|uintptr_t)\s*\)"
                      r"\s*\(?\s*[^;]*?\b(?:PCREC_XKEY|xdeny|xkey)\b")

def make_xdetector():
    def hit(line):
        return bool(BITS_RE.search(line)) or bool(XCAST_RE.search(line))
    return hit

def make_detector(keys):
    key = "(?:" + "|".join(sorted(keys)) + ")"
    amp = r"(?<!&)&(?![&=])"
    pats = [
        re.compile(amp + r"\s*[~(]*\s*" + key + r"\b"),          # x & PCREC_KEY
        re.compile(r"\b" + key + r"\b[\s)]*" + amp),             # PCREC_KEY & x
        re.compile(r"\b\w*flags\b\s*" + amp),                    # flags & anything
        re.compile(r"\bfl\b\s*" + amp),                          # the local word `fl`
        re.compile(amp + r"\s*~?\s*\(?\s*[\w>.\-\[\]]*flags\b"), # anything & flags
        re.compile(r"\bdeny\b[\w>.\-\[\]]*\s*" + amp + r"\s*[\w>.\-\[\]]*flags"),
    ]
    addr = re.compile(r"([(,=]|\breturn)\s*&(?!&)")
    def hit(line):
        if "RF_" in line:       # registry-row flags are a different word
            return False
        line = addr.sub(r"\1 ", line)   # unary address-of is not a mask
        return any(p.search(line) for p in pats)
    return hit

# lines that MUST be flagged / MUST NOT be, proved before the scan
MUST_FLAG = [
    "if (cx->opt->flags & PCREC_NO_COUNTER) return;",
    "x = (opts.flags & PCREC_UCP) != 0;",
    "if (PCREC_TRACE & f) y();",
    "if (cand->deny & flags) continue;",
    "return (flags & ~strategy_denials);",
    "d = cx->opt->flags & pf_deny[f];",
    "q->a = !(fl & PCREC_NO_POSS_CTX_FOLLOW);",
]
MUST_PASS = [
    "if (pcrec_opt_has(cx->opt, PCREC_NO_COUNTER)) return;",
    "opt.flags |= PCREC_UCP;",
    "opt.flags &= ~PCREC_SIZE_CAP_REFUSE;",
    "if (a && flags) go();",
    "if (r->flags & RF_INDEX) continue;",
    "uint64_t m = pcrec_flags_masked(flags, k);",
    "else if (cli_axis_apply(a, &opt.flags)) { }",
]
# [FLAG-DEMOTE] rules 2 and 3, proved the same way
XMUST_FLAG = [
    "if (cx->xdeny.xbits & 1u) return;",
    "uint64_t m = (uint64_t)(PCREC_XKEY(PREMUL_TABLE));",
    "w |= (uintptr_t)r->xdeny;",
]
XMUST_PASS = [
    "cx.xdeny = xdeny;",
    "d = pcrec_cx_denies(cx);",
    "if (pcrec_cx_xhas(cx, PCREC_XKEY(ALT_ISLAND))) return false;",
    "pcrec_deny_write_apply(&defo.flags, &xdeny, dw);",
]

def scan(root, hit, xhit):
    findings, uses, nfiles = [], 0, 0
    use_re = re.compile(r"\bpcrec_(?:(?:opt|flags)_(?:has|masked|without)|axis_on|cx_xhas|denied"
                        r"|xset_has)\s*\(")
    for top in ("src", "cli", "lib"):
        for dp, dn, fn in os.walk(os.path.join(root, top)):
            for f in sorted(fn):
                if not f.endswith((".c", ".h", ".inc", ".def")):
                    continue
                nfiles += 1
                path = os.path.join(dp, f)
                raw = open(path, encoding="utf-8", errors="replace").read()
                lines = raw.split("\n")
                skip = set()
                inside = False
                for i, l in enumerate(lines):
                    if BEGIN in l: inside = True
                    if inside: skip.add(i)
                    if END in l: inside = False
                clean = strip_noise(raw).split("\n")
                for i, l in enumerate(clean):
                    if i in skip:
                        continue
                    uses += len(use_re.findall(l))
                    if hit(l):
                        findings.append((os.path.relpath(path, root), i + 1, lines[i].strip()))
                    elif xhit(l):
                        findings.append((os.path.relpath(path, root), i + 1,
                                         "[internal key] " + lines[i].strip()))
    return findings, uses, nfiles

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    keys = option_keys(os.path.join(root, "lib", "pcrec.h"))
    xkeys = internal_keys(os.path.join(root, "src", "core", "axes.def"))
    if len(keys) + len(xkeys) < MIN_BITS:
        print(f"FAIL: parsed only {len(keys)} option keys from lib/pcrec.h + {len(xkeys)} "
              f"PCREC_XAXIS rows (floor {MIN_BITS})")
        return 2
    known = known_operands(os.path.join(root, "src", "core", "internal.h"))
    if known is None:
        print("FAIL: PCREC_FLAGS_KNOWN not found in src/core/internal.h")
        return 2
    if known != keys:
        print(f"FAIL: PCREC_FLAGS_KNOWN differs from lib/pcrec.h's keys: missing "
              f"{sorted(keys - known)}, extra {sorted(known - keys)}")
        return 1
    hit = make_detector(keys)
    xhit = make_xdetector()
    for l in XMUST_FLAG:
        if not xhit(strip_noise(l)):
            print(f"FAIL: self-test: internal-key detector missed: {l}")
            return 2
    for l in XMUST_PASS:
        if xhit(strip_noise(l)) or hit(strip_noise(l)):
            print(f"FAIL: self-test: a detector flagged a clean line: {l}")
            return 2
    for l in MUST_FLAG:
        if not hit(strip_noise(l)):
            print(f"FAIL: self-test: detector missed a raw read: {l}")
            return 2
    for l in MUST_PASS:
        if hit(strip_noise(l)):
            print(f"FAIL: self-test: detector flagged a clean line: {l}")
            return 2
    findings, uses, nfiles = scan(root, hit, xhit)
    m = list_files.mismatch("srccli_all", nfiles)
    if m:
        print("FAIL: " + m)
        return 2
    for p, ln, t in findings:
        print(f"FAIL: raw option-word read outside the accessors: {p}:{ln}: {t}")
    if uses < MIN_ACCESSOR_USES:
        print(f"FAIL: saw only {uses} accessor uses (floor {MIN_ACCESSOR_USES}): the scan is not reaching the tree")
        return 2
    if findings:
        return 1
    print(f"PASS: flag_access_check: {len(keys) + len(xkeys)} option keys ({len(keys)} public + "
          f"{len(xkeys)} internal), {uses} accessor uses, 0 raw reads")
    return 0

sys.exit(main())

# lib.py -- machinery for the u2fd27 spec-first checkers tests (no knowledge of pcrec internals).
import ctypes, os, re, subprocess, random, zlib, tempfile, shutil, itertools

# ---------------- libpcre2 via ctypes ----------------
_L = ctypes.CDLL("libpcre2-8.so.0")
_L.pcre2_compile_8.restype = ctypes.c_void_p
_L.pcre2_compile_8.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint32,
                               ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p]
_L.pcre2_match_data_create_from_pattern_8.restype = ctypes.c_void_p
_L.pcre2_match_data_create_from_pattern_8.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
_L.pcre2_match_8.restype = ctypes.c_int
_L.pcre2_match_8.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t,
                             ctypes.c_uint32, ctypes.c_void_p, ctypes.c_void_p]
_L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(ctypes.c_size_t)
_L.pcre2_get_ovector_pointer_8.argtypes = [ctypes.c_void_p]
_L.pcre2_code_free_8.argtypes = [ctypes.c_void_p]
_L.pcre2_match_data_free_8.argtypes = [ctypes.c_void_p]
_L.pcre2_config_8.restype = ctypes.c_int
_L.pcre2_config_8.argtypes = [ctypes.c_uint32, ctypes.c_void_p]
PCRE2_UTF, PCRE2_UCP, PCRE2_CASELESS = 0x00080000, 0x00020000, 0x00000008
PCRE2_CONFIG_VERSION = 11
# The oracle the cells were cut and verified against; the wrapper SKIPs loudly on any other (R5-Q1: a stranger's
# libpcre2 -- macOS ships 10.42 -- must not turn 140k cells red or, worse, silently re-bless them).
ORACLE_VERSION = "10.46"

def oracle_version():
    """the loaded libpcre2's version string ('10.46 2025-...'), or '' if it will not say"""
    buf = ctypes.create_string_buffer(64)
    if _L.pcre2_config_8(PCRE2_CONFIG_VERSION, buf) < 0:
        return ""
    return buf.value.decode("ascii", "replace")

def oracle_ok():
    v = oracle_version()
    return v == ORACLE_VERSION or v.startswith(ORACLE_VERSION + " ")

class P2:
    """compiled libpcre2 pattern; .err is the error code or 0"""
    def __init__(self, pat, utf=False, ucp=False, ci=False):
        opts = (PCRE2_UTF if utf else 0) | (PCRE2_UCP if ucp else 0) | (PCRE2_CASELESS if ci else 0)
        e = ctypes.c_int(0); eo = ctypes.c_size_t(0)
        b = pat.encode("utf-8")
        self.code = _L.pcre2_compile_8(b, len(b), opts, ctypes.byref(e), ctypes.byref(eo), None)
        self.err = 0 if self.code else e.value
        self.md = _L.pcre2_match_data_create_from_pattern_8(self.code, None) if self.code else None
    def match(self, subj, frm):
        """-> 'm s e' or 'n'"""
        rc = _L.pcre2_match_8(self.code, subj, len(subj), frm, 0, self.md, None)
        if rc >= 0:
            ov = _L.pcre2_get_ovector_pointer_8(self.md)
            return "m %d %d" % (ov[0], ov[1])
        if rc == -1:
            return "n"
        return "e%d" % rc
    def free(self):
        if self.code:
            _L.pcre2_match_data_free_8(self.md); _L.pcre2_code_free_8(self.code)

# ---------------- generated-driver machinery ----------------
DRIVER = r'''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "@H@"
int main(void) {
    static unsigned char buf[1<<16];
    char line[1<<17];
    while (fgets(line, sizeof line, stdin)) {
        char *p; size_t from = strtoul(line, &p, 10);
        while (*p == ' ') p++;
        size_t n = 0;
        if (*p != '-') { while (p[0] && p[1] && p[0] != '\n') {
            unsigned h = 0; sscanf(p, "%2x", &h); buf[n++] = (unsigned char)h; p += 2; } }
        ptrdiff_t caps[RX_NCAPS][2];
        memset(caps, 0, sizeof caps);
        int rc = rx_search(buf, n, from, caps);
        if (rc == 1) printf("m %td %td\n", caps[0][0], caps[0][1]);
        else if (rc == 0) printf("n\n");
        else printf("g%d\n", rc);
    }
    return 0;
}
'''

class Compiled:
    pass

def compile_case(build, work, key, pat, flags, mode, engopt, timeout=180):
    """compile pattern in `mode` ('default' = no flag | 'deny' = -fno-long-lookaround-dfa). returns Compiled with .rc, .err, .engine, .why, .scan, .binary
    and .broken: None, or why the outcome is neither a clean artifact (rc 0) nor a clean refusal (rc 1): a crash or
    odd exit code, a timeout, rc 0 without its artifact or RX_ENGINE, emitted C that gcc rejects. A broken compile
    NEVER holds a cell, whatever the cell expects (r187 F1)."""
    c = Compiled()
    c.broken = None
    cfile = os.path.join(work, key + ".c")
    cmd = ["nice", "-n", "19", os.path.join(build, "pcrec-harness"), "-p", "rx", "--features", "all"]
    if mode == "deny":
        cmd.append("-fno-long-lookaround-dfa")
    cmd += list(flags)
    if engopt:
        cmd.append(engopt)
    cmd += ["-o", cfile, "--pattern", pat]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        c.rc = 124; c.err = "timeout"; c.engine = c.why = c.scan = c.sel = c.prefilter = None; c.binary = None
        c.outfile = False; c.broken = "compile timeout"
        return c
    c.rc = r.returncode
    c.err = r.stderr.decode("utf-8", "replace").strip()
    c.outfile = os.path.exists(cfile)
    c.engine = c.why = c.scan = c.sel = c.prefilter = None; c.binary = None
    if c.rc not in (0, 1):
        c.broken = "exit %d" % c.rc
    elif c.rc == 0 and not c.outfile:
        c.broken = "exit 0 but no artifact"
    if c.rc != 0 or not c.outfile:
        return c
    src = open(cfile, encoding="utf-8", errors="replace").read()
    m = re.search(r'#define RX_ENGINE "(\w+)"', src); c.engine = m.group(1) if m else None
    m = re.search(r'#define RX_ENGINE_WHY "(.*)"', src); c.why = m.group(1) if m else None
    m = re.search(r'#define RX_ENGINE_SEL "([^"]*)"', src); c.sel = m.group(1) if m else None
    m = re.search(r'#define RX_VM_PREFILTER "([^"]*)"', src); c.prefilter = m.group(1) if m else None
    m = re.search(r'#define RX_DFA_SCAN "(\w+)"', src); c.scan = m.group(1) if m else None
    d = os.path.join(work, key + "_d.c")
    open(d, "w").write(DRIVER.replace("@H@", key + ".h"))
    b = os.path.join(work, key + ".bin")
    if c.engine is None:
        c.broken = "exit 0 but no RX_ENGINE in the artifact"
        return c
    try:
        g = subprocess.run(["nice", "-n", "19", "gcc", "-O1", "-w", "-o", b, d, cfile, "-I", work],
                           capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        c.err += " | GCC TIMEOUT"
        c.rc = 124; c.broken = "gcc timeout"
        return c
    if g.returncode != 0:
        c.err += " | GCC FAIL: " + g.stderr.decode("utf-8", "replace")[:300]
        c.rc = 99; c.broken = "emitted C fails gcc"
        return c
    c.binary = b
    return c

def run_subjects(c, items):
    """items: list of (bytes, from). returns list of answers"""
    lines = []
    for s, f in items:
        lines.append("%d %s\n" % (f, s.hex() if s else "-"))
    try:
        r = subprocess.run([c.binary], input="".join(lines).encode(), capture_output=True, timeout=300)
    except subprocess.TimeoutExpired:
        return ["crash(timeout)"] * len(items)
    out = r.stdout.decode().split("\n")
    if out and out[-1] == "":
        out.pop()
    # the driver's main() returns 0: any other status (an abort AFTER the last answer, a signal) is a crash
    # whatever it printed (r187 F8)
    if r.returncode != 0 or len(out) != len(items):
        return ["crash(rc=%d)" % r.returncode] * len(items)
    return out

# ---------------- subject generation ----------------
def pattern_chars(pat):
    p = re.sub(r"\\x\{([0-9a-fA-F]+)\}", lambda m: chr(int(m.group(1), 16)), pat)
    p = re.sub(r"\(\?[a-zA-Z^-]*[:)]", "", p)
    p = re.sub(r"\\.", "", p)
    p = re.sub(r"\{[0-9,]*\}", "", p)
    return p

def alphabet_of(pat, extra=""):
    p = pattern_chars(pat)
    syn = set("()[]{}?*+|.^$\\<=!:,-*&>~'\"")
    out = []
    for ch in p:
        if ch in syn or ch.isspace():
            continue
        if ch not in out:
            out.append(ch)
    if "\\d" in pat or "\\D" in pat: out.append("1")
    if "\\w" in pat or "\\W" in pat: out += ["_"]
    if "\\s" in pat or "\\S" in pat: out += [" "]
    if "\\n" in pat or "." in pat or "[^" in pat: out += ["\n"]
    for ch in extra:
        out.append(ch)
    if "z" not in out: out.append("z")
    seen = []
    for ch in out:
        if ch not in seen: seen.append(ch)
    return seen[:7]

def runs_of(pat):
    p = pattern_chars(pat)
    return [m for m in re.findall(r"[^\\()\[\]{}?*+|.^$<=!:,&>~\s-]+", p) if m]

def make_subjects(pat, alpha=None, extra="", nrand=10, maxlen=9, cap=30):
    """returns (list of subjects, rnd). Priority: literal-run witnesses, random strings, a few exhaustive ones."""
    rnd = random.Random(zlib.crc32(pat.encode()))
    al = list(alpha) if alpha else alphabet_of(pat, extra)
    runs = runs_of(pat)
    wit = []
    for r in runs:
        wit += [r, "z" + r, r + "z", r[:-1], r[1:], r + r]
    for a in runs:
        for b in runs:
            wit.append(a + b)
            wit.append(a + "z" + b)
    for r in runs[:3]:
        for ch in al[:4]:
            wit += [ch + r, r + ch]
    exh = [""] + ["".join(t) for l in (1, 2) for t in itertools.product(al[:4], repeat=l)]
    rnd.shuffle(exh)
    pool = al + [c for r in runs for c in r]
    rr = []
    for _ in range(nrand):
        rr.append("".join(rnd.choice(pool) for _ in range(rnd.randint(3, maxlen))))
    out = []; seen = set()
    for grp, k in ((wit, cap - nrand - 6), (rr, nrand), (["", al[0]] + exh, cap)):
        for sj in grp:
            if sj not in seen and len(out) < cap:
                seen.add(sj); out.append(sj)
                if grp is wit and len([x for x in out if x in set(wit)]) >= k: break
    return out, rnd

def froms_for(nchars, rnd):
    fs = {0}
    if nchars > 1: fs.add(rnd.randint(1, nchars - 1))
    if nchars > 0: fs.add(nchars)
    return sorted(fs)

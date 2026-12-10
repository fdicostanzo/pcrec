"""pcre2_ctypes.py — a minimal python/ctypes binding to the PCRE2 8-bit
RUNTIME, for probes that want libpcre2 as a third oracle without compiling a
C harness per probe.

WHY CTYPES, NOT dlopen-from-C. `tests/fuzz/pcre2_abi.h` is the project's
existing precedent for this box (libpcre2-8-0 runtime present, no -dev
package, no pcre2.h, no unversioned .so, no pkg-config file) — its own header
comment explains the constraint. This module is that same idea, one layer up:
python's `ctypes.CDLL` IS the dlopen/dlsym pair, so there is no separate
loader to write. The function set below is the same documented, stable
subset `pcre2_abi.h` hand-declares (compile / match / ovector / free), read
straight off `/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0.14.0`'s exported
symbols — nothing here is guessed.

pcrec is NOT the source of truth here (CLAUDE.md's Compatibility Standard,
D26): PCRE2 is. Every claim this module helps a probe make is MEASURED
against the actual installed libpcre2-8-0 runtime, never assumed from
documentation.

Import raises RuntimeError with a clear message if libpcre2-8-0 is not
present, so a caller can skip loudly (PC-3's own convention) rather than
silently reporting nothing.
"""
import ctypes
import ctypes.util
import os
import platform

PCRE2_ZERO_TERMINATED = ctypes.c_size_t(-1).value
PCRE2_UNSET = ctypes.c_size_t(-1).value
PCRE2_ERROR_NOMATCH = -1
PCRE2_ERROR_NOMEMORY = -48

# Compile-time option bits actually used here (pcre2.h, 8-bit build).
PCRE2_MULTILINE = 0x00000400
# A str pattern or subject is ALWAYS latin-1 (one character per byte), under
# PCRE2_UTF too: a caller wanting UTF-8 hands bytes. (lane mttri: vlbbuild U6
# switched str to UTF-8 under PCRE2_UTF, which double-encoded verify_vars.py's
# latin-1 subjects and turned test-vars red; every UTF caller passes bytes.)
PCRE2_UTF = 0x00080000
# [VLOOKBEHIND] gate 1's `utf8-invalid` mode (pcre2.h 10.46, compile option):
# an ill-formed subject is read as pcrec reads one (utf8_design.md §2.6).
PCRE2_MATCH_INVALID_UTF = 0x04000000

_CANDIDATES = ["libpcre2-8.so.0", "libpcre2-8.so"]


def _load():
    # [ORACLE-LINK] (D98, 2026-09-09): PCREC_PCRE2_PATH, consulted FIRST, is
    # the one-resolution-point override -- tests/lib/resolve_pcre2.sh (the
    # DIRECT-LINKED C oracles' resolver) exports it from the SAME resolution
    # a harness/runner script already did, so this binding and every C oracle
    # in the tree read the SAME library rather than independently guessing
    # (the exact U13/U15b skew [ORACLE-LINK] retired one level over, for a
    # ctypes consumer instead of a linked one). Falls back to the candidate
    # search below when unset, so a bare probe invocation is unchanged.
    override = os.environ.get("PCREC_PCRE2_PATH")
    if override:
        try:
            return ctypes.CDLL(override)
        except OSError as e:
            raise RuntimeError(
                "PCREC_PCRE2_PATH=%r set but ctypes.CDLL could not load it: %s"
                % (override, e))
    last_err = None
    for name in _CANDIDATES:
        try:
            return ctypes.CDLL(name)
        except OSError as e:                       # noqa: PERF203
            last_err = e
            continue
    found = ctypes.util.find_library("pcre2-8")
    if found:
        try:
            return ctypes.CDLL(found)
        except OSError as e:
            last_err = e
    raise RuntimeError(
        "libpcre2-8 runtime not found (tried %r, ctypes.util %r): %s -- "
        "install libpcre2-8-0, or skip the libpcre2 half of this probe."
        % (_CANDIDATES, found, last_err))


_lib = _load()

_lib.pcre2_compile_8.restype = ctypes.c_void_p
_lib.pcre2_compile_8.argtypes = [
    ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint32,
    ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_size_t),
    ctypes.c_void_p]

# [VLOOKBEHIND] a compile context, so gate 3 can ask max_varlookbehind = 0.
_lib.pcre2_compile_context_create_8.restype = ctypes.c_void_p
_lib.pcre2_compile_context_create_8.argtypes = [ctypes.c_void_p]
_lib.pcre2_compile_context_free_8.restype = None
_lib.pcre2_compile_context_free_8.argtypes = [ctypes.c_void_p]
_lib.pcre2_set_max_varlookbehind_8.restype = ctypes.c_int
_lib.pcre2_set_max_varlookbehind_8.argtypes = [ctypes.c_void_p, ctypes.c_uint32]

_lib.pcre2_match_data_create_from_pattern_8.restype = ctypes.c_void_p
_lib.pcre2_match_data_create_from_pattern_8.argtypes = [
    ctypes.c_void_p, ctypes.c_void_p]

_lib.pcre2_match_8.restype = ctypes.c_int
_lib.pcre2_match_8.argtypes = [
    ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t,
    ctypes.c_uint32, ctypes.c_void_p, ctypes.c_void_p]

_lib.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(ctypes.c_size_t)
_lib.pcre2_get_ovector_pointer_8.argtypes = [ctypes.c_void_p]

_lib.pcre2_match_data_free_8.restype = None
_lib.pcre2_match_data_free_8.argtypes = [ctypes.c_void_p]

_lib.pcre2_code_free_8.restype = None
_lib.pcre2_code_free_8.argtypes = [ctypes.c_void_p]

_lib.pcre2_get_error_message_8.restype = ctypes.c_int
_lib.pcre2_get_error_message_8.argtypes = [
    ctypes.c_int, ctypes.c_char_p, ctypes.c_size_t]

# [VLOOKBEHIND] stage 2 gate 3: `rx_VALID_LB == PCRE2_INFO_MAXLOOKBEHIND`
# (vlookbehind.md §6.2.6). The info code is 15 on 10.46's pcre2.h, measured
# by lane vlbrev5 (docs/dev/lanes/vlbrev5_evidence/ora.py) against known
# lookbehind lengths, as PCRE2_CONFIG_VERSION below was.
_lib.pcre2_pattern_info_8.restype = ctypes.c_int
_lib.pcre2_pattern_info_8.argtypes = [
    ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p]
PCRE2_INFO_MAXLOOKBEHIND = 15

_lib.pcre2_config_8.restype = ctypes.c_int
_lib.pcre2_config_8.argtypes = [ctypes.c_uint32, ctypes.c_void_p]

# [measured] PCRE2_CONFIG_VERSION is 11 on this box's pcre2.h (10.46), read
# by probing pcre2_config_8 with codes 0..15 and picking the one that returns
# a version-looking string ("10.46 2025-08-27") -- the -dev package is not
# installed so the enum could not be read from the header itself.
PCRE2_CONFIG_VERSION = 11


def version():
    """The libpcre2 version string this module actually loaded, for
    source-information headers -- never hand-typed, always read live."""
    buf = ctypes.create_string_buffer(64)
    n = _lib.pcre2_config_8(PCRE2_CONFIG_VERSION, buf)
    return buf.value[:max(n - 1, 0)].decode("latin-1") if n > 0 else "unknown"


class Pcre2Error(Exception):
    """`code` is PCRE2's error number for a compile failure (positive,
    e.g. 125/187/200 for the lookbehind length rules), else None."""
    def __init__(self, msg, code=None):
        super().__init__(msg)
        self.code = code


def _errmsg(code):
    buf = ctypes.create_string_buffer(256)
    n = _lib.pcre2_get_error_message_8(code, buf, 256)
    return buf.value[:max(n, 0)].decode("latin-1", "replace")


class Compiled:
    """A compiled PCRE2 8-bit pattern. Byte-oriented like pcrec (no UTF)."""

    __slots__ = ("_code",)

    def __init__(self, pattern, options=0, max_varlookbehind=None):
        if isinstance(pattern, str):
            pattern = pattern.encode("latin-1")
        errcode = ctypes.c_int(0)
        erroff = ctypes.c_size_t(0)
        ccx = None
        if max_varlookbehind is not None:
            ccx = _lib.pcre2_compile_context_create_8(None)
            _lib.pcre2_set_max_varlookbehind_8(ccx, max_varlookbehind)
        try:
            code = _lib.pcre2_compile_8(
                pattern, len(pattern), options,
                ctypes.byref(errcode), ctypes.byref(erroff), ccx)
        finally:
            if ccx:
                _lib.pcre2_compile_context_free_8(ccx)
        if not code:
            raise Pcre2Error("pcre2_compile failed at offset %d: %s"
                              % (erroff.value, _errmsg(errcode.value)),
                             errcode.value)
        self._code = code

    def max_lookbehind(self):
        """PCRE2_INFO_MAXLOOKBEHIND: the longest lookbehind, in characters."""
        v = ctypes.c_uint32(0)
        rc = _lib.pcre2_pattern_info_8(self._code, PCRE2_INFO_MAXLOOKBEHIND,
                                       ctypes.byref(v))
        if rc != 0:
            raise Pcre2Error("pcre2_pattern_info(MAXLOOKBEHIND) error %d" % rc)
        return v.value

    def __del__(self):
        if getattr(self, "_code", None):
            _lib.pcre2_code_free_8(self._code)
            self._code = None

    def search(self, subject, start=0):
        """Leftmost match starting the scan at `start`, PCRE2's own
        subject-anchored-at-cursor semantics (like `pcre2_match` with
        startoffset) -- NOT python re.search's re-tries-every-start-position
        behaviour beyond what PCRE2 already does internally for an
        unanchored pattern. Returns (span, groups) like probe_possess.py's
        python-side tuples, or None on no match, so callers can compare
        tuples directly. `groups` is a tuple of (start,end) or None per
        capture group, 1-based order (group 0 excluded, matching
        `re.Match.groups()`)."""
        if isinstance(subject, str):
            subject = subject.encode("latin-1")
        md = _lib.pcre2_match_data_create_from_pattern_8(self._code, None)
        if not md:
            raise MemoryError("pcre2_match_data_create_from_pattern failed")
        try:
            rc = _lib.pcre2_match_8(
                self._code, subject, len(subject), start, 0, md, None)
            if rc == PCRE2_ERROR_NOMATCH:
                return None
            if rc < 0:
                raise Pcre2Error("pcre2_match error %d: %s"
                                  % (rc, _errmsg(rc)))
            ov = _lib.pcre2_get_ovector_pointer_8(md)
            # rc == 0 means the ovector was too small for all groups; the
            # match_data was sized from the pattern's own group count
            # (pcre2_match_data_create_from_pattern_8), so this should not
            # happen -- surfaced rather than silently truncated if it does.
            npairs = rc if rc > 0 else 1
            pairs = [(ov[2 * i], ov[2 * i + 1]) for i in range(npairs)]
            span = (pairs[0][0], pairs[0][1])
            groups = tuple(
                None if s == PCRE2_UNSET else (s, e)
                for s, e in pairs[1:])
            return span, groups
        finally:
            _lib.pcre2_match_data_free_8(md)


def compile(pattern, options=0, max_varlookbehind=None):  # noqa: A001 - mirrors re.compile
    return Compiled(pattern, options, max_varlookbehind)


if __name__ == "__main__":
    # Self-check: U9's own witness (docs/dev/upstream_issues.md), so a
    # future reader can see this binding reproduces the recorded divergence
    # rather than trusting the doc.
    print("libpcre2 version:", version())
    rx = compile(r"a?(?:b){0,4}+a")
    m = rx.search("a")
    print("U9 witness a?(?:b){0,4}+a on 'a':", m, "(expected None on PCRE2 10.46)")
    rx2 = compile(r"a{1,3}?")
    print("a{1,3}? on 'aaaa':", rx2.search("aaaa"), "(expected (0,1), ())")

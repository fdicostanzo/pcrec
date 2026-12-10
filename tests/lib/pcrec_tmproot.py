"""pcrec_tmproot - the ONE python entry preamble that roots temporary files under
the pcrec temp root (scripts/tmpdir.sh), however the script was started.

Under make TMPDIR is already forced to the root; run directly, tempfile would
use /tmp (a small RAM tmpfs the project must not use) and so would every child
(gcc's cc1/as temps). Importing this module takes the root from
`sh scripts/tmpdir.sh --print` (the one definition, one user-name source) and
sets BOTH tempfile.tempdir (this process) and os.environ TMPDIR / PCREC_TMPDIR
(children); a caller TMPDIR already under the root is kept. Use, with the depth to tests/lib of the importing file:

    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR (scripts/tmpdir.sh), never /tmp

tests/lib/scan_bare_tmp.py recognises that import as the rooting of a python file.
"""
import os
import subprocess
import tempfile

_SH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts", "tmpdir.sh")
ROOT = subprocess.run(["sh", _SH, "--print"], check=True, stdout=subprocess.PIPE,
                      universal_newlines=True).stdout.strip()
# The root is a FLOOR, not a destination (r178b SCAN-1): a caller TMPDIR already
# under the root (a wrapper's own trap-cleaned scratch dir) is kept; only an
# unset or outside one is replaced.
_cur = os.environ.get("TMPDIR", "")
_rr = os.path.realpath(ROOT)
_cr = os.path.realpath(_cur) if _cur else ""
if not (_cr == _rr or _cr.startswith(_rr + os.sep)):
    _cur = ROOT
tempfile.tempdir = _cur
os.environ["TMPDIR"] = _cur
os.environ["PCREC_TMPDIR"] = ROOT

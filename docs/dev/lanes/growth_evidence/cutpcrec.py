#!/usr/bin/python3 -I
"""Stands in for pcrec: runs it (PCREC_REAL) and writes the group walk of what it emits in form CUT (cuts.py). So tests/captures/moving_check.py asks libpcre2 about every group of a cut artifact."""
import os, re, subprocess, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import cuts
r = subprocess.run([os.environ['PCREC_REAL'], *sys.argv[1:]], capture_output=True); sys.stderr.buffer.write(r.stderr); out = r.stdout
if r.returncode == 0 and b'__groups(const' in out: out = cuts.change(out.decode('latin-1'), os.environ['CUT']).encode('latin-1')
sys.stdout.buffer.write(out); raise SystemExit(r.returncode)

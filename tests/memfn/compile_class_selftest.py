#!/usr/bin/env python3
"""K187 self-test: a pcrec compile is "refused" only by pcrec's OWN diagnostic.

Drills scripts/emit_sweep.py's one classifier (`compile_verdict`, `compile_ok`) and the
compile_stream_* entries through stub compilers: a real refusal (exit 1 + a `pcrec: `
line) reads refused; a timeout, a SIGKILL, a SIGSEGV, an exit-1 with no diagnostic and
a sanitizer report each RAISE CompileFailure (the run reds, naming the cell); a normal
compile reads ok. With --pcrec BIN the real compiler's refusal of `(` is drilled too.

Standalone: python3 -I tests/memfn/compile_class_selftest.py [--pcrec BIN]; also run by
simd_floor_check.py (run_simd_floor.sh, `make test`) through run(ok, bad, pcrec).
"""
import os, stat, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'scripts'))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import emit_sweep as es   # noqa: E402

STUBS = {   # name -> (shell body, expected verdict)
    'ok':        ('echo "int x;"', 'ok'),
    'refused':   ('echo "pcrec: requires module \'X\'" >&2; exit 1', 'refused'),
    'timeout':   ('sleep 30', 'failure'),
    'sigkill':   ('kill -9 $$', 'failure'),
    'sigsegv':   ('kill -11 $$', 'failure'),
    'exit124':   ('exit 124', 'failure'),
    'exit1-bare': ('exit 1', 'failure'),
    'asan':      ('echo "==1==ERROR: AddressSanitizer: heap-use-after-free" >&2; exit 1', 'failure'),
}


def run(ok, bad, pcrec=None):
    d = tempfile.mkdtemp(prefix='k187.')
    for name, (body, want) in STUBS.items():
        path = os.path.join(d, name)
        # the stub answers --help with the current dialect (no probe subprocess surprises)
        open(path, 'w').write('#!/bin/sh\ncase "$1" in --help) echo "--pattern"; exit 0;; esac\n%s\n' % body)
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        for fn in ('compile_stream_c', 'compile_stream_ir', 'compile_stream_facts'):
            f = getattr(es, fn)
            try:
                got = f(path, 'a{32}', 1)
                v = 'ok' if got[0] else 'refused'
            except es.CompileFailure:
                v = 'failure'
            (ok if v == want else bad)('K187 %s via %s: %s (want %s)' % (name, fn, v, want))
    if pcrec:
        try:
            r = es.compile_stream_c(pcrec, '(', 30)
            v = 'refused' if not r[0] and r[2].startswith('pcrec: ') else 'other:%r' % (r,)
        except es.CompileFailure as e:
            v = 'failure: %s' % e
        (ok if v == 'refused' else bad)('K187 real pcrec on `(`: %s (want refused)' % v)
        r = es.compile_stream_c(pcrec, 'a', 30)
        (ok if r[0] else bad)('K187 real pcrec on `a` compiles unchanged')


if __name__ == '__main__':
    fails = []
    pc = sys.argv[sys.argv.index('--pcrec') + 1] if '--pcrec' in sys.argv else None
    run(lambda m: print('ok:', m), lambda m: (fails.append(m), print('FAIL:', m)), pc)
    print('compile_class_selftest: %d failed' % len(fails))
    sys.exit(1 if fails else 0)

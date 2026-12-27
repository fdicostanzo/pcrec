#!/usr/bin/env python3
"""K187 self-test: a pcrec compile is "refused" only by pcrec's OWN diagnostic.

Drills scripts/emit_sweep.py's one classifier (`compile_verdict`, `compile_ok`) and the
compile_stream_* entries through stub compilers: a real refusal (exit 1 + a `pcrec: `
line) reads refused; a timeout, a SIGKILL, a SIGSEGV, an exit-1 with no diagnostic and
a sanitizer report each RAISE CompileFailure (the run reds, naming the cell); a normal
compile reads ok. With --pcrec BIN the real compiler's refusal of `(` is drilled too.

K187 follow-up (R1): in the SWEEP a failure is COLLECTED per cell, never raised and
never compared: run_sweep() drills it through the real CLI (every argv stream: c-default,
c-vm, emit-ir, facts, emit-ir-auto, stderr, over a patterns file holding one cell per
failure kind plus a real refusal and a clean pattern) and through composition_task: the
sweep finishes, ends RED (`emit_sweep: DONE rc=1`) with a trailer naming stream, arm,
side, cause (timeout / signal N / sanitizer / bare exit N) and pattern of every failed
cell; a real refusal stays a refusal; a clean sweep ends rc=0 with no trailer; an
EXPECTED_FAILURES row is named EXPECTED and does not red.

Standalone: python3 -I tests/memfn/compile_class_selftest.py [--pcrec BIN]; also run by
simd_floor_check.py (run_simd_floor.sh, `make test`) through run(ok, bad, pcrec).
"""
import os, resource, stat, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'scripts'))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import pcrec_tmproot  # noqa: E402,F401  roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp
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


# one stub, steered by the pattern text (one cell per failure kind)
SWEEP_STUB = """#!/bin/sh
case "$1" in --help) echo "--pattern"; exit 0;; esac
for a in "$@"; do case "$a" in
 *SLEEP*) sleep 30;; *KILL*) kill -9 $$;; *SEGV*) kill -11 $$;; *EXIT2*) exit 2;;
 *ASAN*) echo "==1==ERROR: AddressSanitizer: x" >&2; exit 1;;
 *REFUSE*) echo "pcrec: requires module 'X'" >&2; exit 1;;
esac; done
echo "int x;"
"""
SWEEP_CELLS = {'SLEEPa': 'timeout', 'KILLa': 'signal 9', 'SEGVa': 'signal 11',
               'EXIT2a': 'bare exit 2', 'ASANa': 'sanitizer'}
ARGV_STREAMS = ('c-default', 'c-vm', 'emit-ir-vm', 'facts', 'emit-ir-auto', 'stderr')


def run_sweep(ok, bad):
    # no crash dump for the SEGV stub: the system's dump handler took 1 to 2 s a crash, the sweep's
    # own bound here, and the cell then read `timeout` (a piped handler ignores 0, not 1)
    # a host may refuse (K268: the arm64 Mac does; so does a hard limit of 0): say so and run on
    try:
        resource.setrlimit(resource.RLIMIT_CORE, (1, 1))
    except (ValueError, OSError) as e:
        print('NOTE: core-size limit NOT set (%s); the SEGV cell may be slow enough to read `timeout`' % e)
    d = tempfile.mkdtemp(prefix='k187b.')
    stub = os.path.join(d, 'stub')
    open(stub, 'w').write(SWEEP_STUB)
    os.chmod(stub, 0o755)
    pats = os.path.join(d, 'pats')
    sweep = os.path.join(HERE, '..', '..', 'scripts', 'emit_sweep.py')
    env = dict(os.environ, TMPDIR=d)

    def cli(patterns):
        open(pats, 'w').write(''.join(p + '\n' for p in patterns))
        r = subprocess.run([sys.executable, '-I', sweep, '--ref-bin', stub, '--bin', stub, '--no-corpus',
                            '--patterns-file', pats, '--no-self-check', '--timeout', '2',
                            '--out', os.path.join(d, 'out')],
                           capture_output=True, text=True, env=env, timeout=600)
        return r.returncode, r.stdout

    # clean sweep, real refusal among it: unchanged, rc 0, no failed-cell trailer
    rc, out = cli(['abc', 'REFUSEa'])
    (ok if rc == 0 and 'FAILED CELLS (' not in out.split('population:')[-1]
     and 'emit_sweep: DONE rc=0' in out else bad)(
        'K187b clean sweep with a real refusal: rc=%d, ends DONE rc=0, no trailer' % rc)
    (ok if 'both_refuse=1' in out else bad)('K187b a real refusal stays a refusal (both_refuse=1)')
    # every failure kind, every argv stream: the sweep FINISHES, ends RED, names each cell
    rc, out = cli(['abc'] + list(SWEEP_CELLS))
    tail = out.split('population:')[-1]
    (ok if 'elapsed:' in tail and 'emit_sweep: DONE rc=1' in out and rc == 1 else bad)(
        'K187b sweep finishes (population line printed) and ends RED rc=1 (got rc=%d)' % rc)
    for pat, cause in SWEEP_CELLS.items():
        for st in ARGV_STREAMS:
            line = [l for l in tail.splitlines() if l.startswith('  FAILED stream=%s' % st)
                    and "pattern=b'%s'" % pat in l]
            good = bool(line) and ('cause=%s ' % cause) in line[0]
            (ok if good else bad)('K187b %s cell, stream %s: named with cause=%s' % (pat, st, cause))
    (ok if 'asymmetric=0' in out and 'movers=0' in out else bad)(
        'K187b a failed cell is never compared (no asymmetric row, no mover)')
    # composition: the same, through composition_task / merge_composition
    for pat, cause in SWEEP_CELLS.items():
        del es.FAILED_CELLS[:]
        f = os.path.join(d, pat + '.rxt')
        open(f, 'w').write('x\n')
        _, verdict, _ = es.composition_task((0, f), stub, stub, os.path.join(d, 'comp'), 2, [])
        named = [c for c in es.FAILED_CELLS if c[0] == 'composition' and c[4] == cause]
        (ok if verdict == 'failed' and named else bad)(
            'K187b composition %s: verdict %s, named cause=%s' % (pat, verdict, cause))
    # the allowlist: named EXPECTED, does not red
    del es.FAILED_CELLS[:]
    es.EXPECTED_FAILURES[('*', "b'SLEEPa'")] = 'drill'
    try:
        rc, _ = 0, None
        ex = es.CompileFailure('x')
        ex.cause = 'timeout'
        kind = es.note_failure('c-default', '-', 'ref', b'SLEEPa', ex)
        lines, red = es.failed_cells_trailer()
        (ok if kind == 'expected' and not red and any('EXPECTED' in l for l in lines) else bad)(
            'K187b an EXPECTED_FAILURES row is named EXPECTED and does not red')
        kind = es.note_failure('c-default', '-', 'ref', b'KILLa', ex)
        (ok if kind == 'failed' else bad)('K187b a row not on the allowlist still fails')
    finally:
        es.EXPECTED_FAILURES.clear()
        del es.FAILED_CELLS[:]
        del es.EXPECTED_CELLS[:]


if __name__ == '__main__':
    fails = []
    pc = sys.argv[sys.argv.index('--pcrec') + 1] if '--pcrec' in sys.argv else None
    run(lambda m: print('ok:', m), lambda m: (fails.append(m), print('FAIL:', m)), pc)
    run_sweep(lambda m: print('ok:', m), lambda m: (fails.append(m), print('FAIL:', m)))
    print('compile_class_selftest: %d failed' % len(fails))
    sys.exit(1 if fails else 0)

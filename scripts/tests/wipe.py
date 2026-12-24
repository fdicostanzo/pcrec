#!/usr/bin/env python3
"""wipe(DIR): a self-test's own fresh directory under the scratch root, or one below it, goes, by list, with
scripts/saferemove.py. Only the names that the tests' mkdtemp and mktemp calls make are taken. The test's stand-in for a
recursive remove (D216, D226). Command line: wipe.py DIR"""
import importlib.util, os, pwd, re, stat, sys


def wipe(top):
    spec = importlib.util.spec_from_file_location('good', os.path.dirname(os.path.realpath(__file__)) + '/../saferemove.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    root = '/var/tmp/pcrec-%s/' % pwd.getpwuid(os.getuid()).pw_name
    if not re.match(re.escape(root) + r'(scratch/sptest\.\w{8}|scratch/sptmpdir\.\w{6}|sptest_outside\.\w{8})(/|\Z)', top) or os.path.realpath(top) != top:
        raise SystemExit('wipe: not a test directory: %r' % top)
    for d, ds, fs in os.walk(top):    # open what a case closed, and drop what the remover will not touch
        for n in ds + fs:
            p = d + '/' + n
            mode = os.lstat(p).st_mode
            if stat.S_ISDIR(mode):
                os.chmod(p, 0o700)
            elif stat.S_ISSOCK(mode) or stat.S_ISFIFO(mode):
                os.unlink(p)
    fd, name, entries = os.open(os.path.dirname(top), os.O_RDONLY), os.path.basename(top), []
    m.MAXDEPTH = 900
    f = m.scan(fd, name, emit=entries.append)
    left = m.remove(fd, name, name, entries)[1]
    os.close(fd)
    if left or f.problem:
        raise SystemExit('wipe: %s stays: %s %s' % (top, f.problem, left[:3]))


if __name__ == '__main__':
    sys.dont_write_bytecode = True
    wipe(sys.argv[1])

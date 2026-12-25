#!/usr/bin/env python3
"""borrowtree's self-test. Every case gets a fresh marked test root under the real scratch root, with a small repository to
borrow from, and a `precious` tree beside it that is compared byte for byte after the case; the tool runs from a copy, in a
process of its own. Then the planted faults: one safety rule broken in the copy at a time, and the case named beside it must
be green without the fault and red with it.

  borrowtree_cases.py            all cases, then all faults (3 processes)
  borrowtree_cases.py CASE       this case only
  borrowtree_cases.py --fault N  fault N only: exit 0 = its case goes red with it
What the remover itself refuses (another owner's file, a link in a path, a replaced directory below the copy) is
scratchprune.test's; here: that borrowtree asks, and what it does with the answer.
"""
import contextlib, glob, importlib.machinery, importlib.util, json, os, pty, re, signal, stat, subprocess, sys, tempfile, time, traceback, types
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
SCRIPTS = os.path.dirname(HERE)
sys.dont_write_bytecode = True


def load(path, name):
    spec = importlib.util.spec_from_loader(name, importlib.machinery.SourceFileLoader(name, path))
    m = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = load(HERE + '/scratchprune_cases.py', 'scratchprune_cases')    # its helpers; none of its cases
put, snap, git, until, wipe, REALROOT = C.put, C.snap, C.git, C.until, C.wipe, C.REALROOT


def eq(got, want, what=''):
    assert got == want, 'got %r, want %r: %s' % (got, want, what)    # the difference first: --fault prints the first line


def plain_signals():
    """In a child: signals as a terminal's shell gives them, however this test was started (nohup, `&` and boxqueue ignore some)."""
    for s in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM, signal.SIGALRM):
        signal.signal(s, signal.SIG_DFL)
    signal.pthread_sigmask(signal.SIG_SETMASK, [])


class Box:
    fault = None

    def __init__(self):
        os.makedirs(REALROOT + '/scratch', mode=0o700, exist_ok=True)
        self.T = tempfile.mkdtemp(prefix='sptest.', dir=REALROOT + '/scratch')
        self.base, self.repo, self.tool = self.T + '/root', self.T + '/repo', self.T + '/tool/scripts'
        self.L = self.base + '/scratch/lane'
        os.makedirs(self.base + '/scratch')
        put(self.base + '/.pcrec-scratch-root', self.base + '\n' + self.repo + '\n')
        for n in ('f', 'd/g'):
            put(self.T + '/precious/' + n, 'precious ' + n)
        self.precious, self.procs, self.pids, self.n = snap(self.T + '/precious', True), [], [], 0
        for n in ('borrowtree', 'scratchprune', 'saferemove.py', 'lanecheck'):
            t = open(SCRIPTS + '/' + n).read()
            if n == 'borrowtree':
                assert t.count('GRACE_S, SETTLE_S = 10, 3 ') == 1
                t = t.replace('GRACE_S, SETTLE_S = 10, 3 ', 'GRACE_S, SETTLE_S = 1, 0.5 ')
                if self.fault:
                    assert t.count(self.fault[0]) == 1, 'the fault does not apply: %d times' % t.count(self.fault[0])
                    t = t.replace(*self.fault[:2])
            put(self.tool + '/' + n, t)
        os.mkdir(self.repo)
        git(self.repo, 'init', '-q', '-b', 'main')
        put(self.repo + '/Makefile', 'BUILD_DIR ?= build\nall:\n\tmkdir -p $(BUILD_DIR)\n\tcat src/a.c > $(BUILD_DIR)/pcrec\n\t@if grep -q SLOW src/a.c; then touch build/slow; sleep 50; fi\n\t@! grep BROKEN src/a.c\n')
        put(self.repo + '/src/a.c', 'one\ntwo\nthree\n')
        put(self.repo + '/docs/x.md')
        os.symlink('src/a.c', self.repo + '/inside')
        git(self.repo, 'add', '-A')
        git(self.repo, 'commit', '-qm', 'c')

    def start(self, *args, hook=None, env=None):
        """The tool in a child; hook(module) runs in it first. Returns its process id; its words are in out()."""
        self.n += 1
        log = '%s/words.%d' % (self.T, self.n)
        pid = os.fork()
        if pid:
            self.log = log
            self.pids.append(pid)
            return pid
        rc = 99
        try:
            plain_signals()
            fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            os.dup2(fd, 1)
            os.dup2(fd, 2)
            os.environ.update(PCREC_TMPDIR=self.base, **(env or {}))
            m = load(self.tool + '/borrowtree', 'bt')
            opened = m.R.open_root

            def guard(path):    # whatever a fault does, the tool never comes to a root that is not a test's
                assert path.startswith(self.T), 'THE TOOL WENT FOR %r' % path
                return opened(path)
            m.R.open_root = guard
            if hook:
                hook(m)
            args = list(args)
            if '--lane' in args:
                args[:0] = ['-C', self.repo]
            try:
                rc = m.main(args)
            except m.Refused as x:
                print('refused: %s' % x)
                rc = 98
            except SystemExit as x:
                rc = x.code
        except BaseException:
            traceback.print_exc()
        finally:
            with contextlib.suppress(Exception):
                sys.stdout.flush()
            os._exit(rc if isinstance(rc, int) else 97)

    def out(self):
        return open(self.log, errors='replace').read()

    def end(self, pid):
        return os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])

    def soon(self, pid, seconds, what):
        """Its exit code; it must come within `seconds`."""
        end = time.time() + seconds
        while not os.waitid(os.P_PID, pid, os.WEXITED | os.WNOWAIT | os.WNOHANG):
            if time.time() > end:
                os.kill(pid, signal.SIGKILL)
                self.end(pid)
                assert 0, what
            time.sleep(0.05)
        return self.end(pid)

    def run(self, *args, **k):
        rc = self.end(self.start(*args, **k))
        assert 'Traceback' not in self.out(), self.out()
        return rc

    def real(self, *args, env=None, **k):
        """The tool as a program of its own, as a shell starts it."""
        if '--lane' in args:
            args = ('-C', self.repo, *args)
        return subprocess.Popen([sys.executable, '-I', self.tool + '/borrowtree', *args], preexec_fn=plain_signals, env=dict(os.environ, PCREC_TMPDIR=self.base, **(env or {})), **k)

    def record(self, key):
        with open('%s/.borrowtree/%s.json' % (self.L, key), 'rb') as f:
            return json.loads(f.readline())

    def shim(self, name, text):
        """A program of this name, first in the PATH that is returned."""
        put(self.T + '/bin/' + name, '#!/bin/bash\n' + text)
        os.chmod(self.T + '/bin/' + name, 0o700)
        return self.T + '/bin:' + os.environ['PATH']

    def sh(self, text, *args, **k):
        return self.run('--lane', 'lane', *args, '--', 'bash', '-c', text, **k)

    def copies(self):
        return sorted(glob.glob(self.L + '/borrow.*'))

    def one(self):
        c = self.copies()
        assert len(c) == 1, c
        return c[0]

    def clean(self, *left):
        """Nothing of a run is left in the lane's folder but the log, and `left`."""
        eq(sorted(os.listdir(self.L)), sorted(['.borrowtree', *left]), self.out())
        eq(os.listdir(self.L + '/.borrowtree'), ['log'], self.out())

    def spawn(self, *a, **k):
        self.procs.append(subprocess.Popen(a, **k))
        return self.procs[-1]

    def close(self):
        for p in self.procs:
            p.kill()
            p.wait()
        for pid in self.pids:    # a case that failed did not wait for the tool: still writing its words, it made the wipe refuse
            with contextlib.suppress(ChildProcessError):    # waited for already: the number may be another's by now
                os.waitid(os.P_PID, pid, os.WEXITED | os.WNOWAIT | os.WNOHANG)
                os.kill(pid, signal.SIGKILL)
                self.end(pid)
        for d in os.listdir('/proc'):    # what a command of ours left running: by its cwd in this test's own directory
            with contextlib.suppress(OSError, ValueError):
                if os.readlink('/proc/%s/cwd' % d).startswith(self.T + '/'):
                    os.kill(int(d), signal.SIGKILL)
        time.sleep(0.05)
        wipe(self.T)


def which(name):
    return next(d + '/' + name for d in os.environ['PATH'].split(':') if os.access(d + '/' + name, os.X_OK))


CASES = {}


def case(f):
    CASES[f.__name__] = f
    return f


def said(b, *words):
    for w in words:
        assert w in b.out(), 'not said: %r in\n%s' % (w, b.out())


FULL = ['.', 'Makefile', 'docs', 'docs/x.md', 'inside', 'src', 'src/a.c']


# ---------------------------------------------------------------- lending

@case
def lends(b):
    """The commit's files, the command in the copy, its exit code, and then nothing is left but the results."""
    put(b.L + '/mine/f')
    put(b.L + '/borrow.00000000/f')    # looks like ours, is not on record
    before = snap(b.L, True)
    put(b.repo + '/src/a.c', 'not committed\n')
    put(b.T + '/list.sh', 'cd "$BORROW_TREE" && [ "$PWD" = "$BORROW_TREE" ] && find . | LC_ALL=C sort > "$BORROW_OUT/list"; cat src/a.c > "$BORROW_OUT/a"; [ ! -t 0 ]; exit 7\n')
    eq(b.run('--lane', 'lane', '--', 'bash', b.T + '/list.sh'), 7, b.out())
    said(b, 'uncommitted changes', 'results: ' + b.L + '/out.', 'borrowtree: DONE rc=7')
    out = glob.glob(b.L + '/out.*')
    eq(len(out), 1)
    eq([os.path.normpath(l) for l in open(out[0] + '/list').read().splitlines()], FULL)
    eq(open(out[0] + '/a').read(), 'one\ntwo\nthree\n')
    b.clean('mine', 'borrow.00000000', os.path.basename(out[0]))
    after = snap(b.L, True)
    for k in before:
        if k != '.':
            eq(after[k], before[k], k)
    git(b.repo, 'checkout', '-q', '--', '.')


@case
def makes_files(b):
    """What the command makes in the copy goes with it: new, changed, removed, hard links, links inside, deep and odd names."""
    eq(b.sh('mkdir -p build/x/y; echo 1 > build/x/y/z; ln build/x/y/z hard; ln build/x/y/z src/hard; ln -s build/x l1; ln -s nowhere l2; ln -s . top; ln -s .. src/up; ln -s "$BORROW_TREE" full; echo more >> src/a.c; '
            'mv docs/x.md "docs/a b"; : > $\'new\\nline\'; : > ./-rf; mkdir empty; ln "$BORROW_TREE/hard" "$BORROW_OUT/hard"'), 0, b.out())
    out = glob.glob(b.L + '/out.*')
    eq(open(out[0] + '/hard').read(), '1\n', 'a second name outside keeps the file')
    b.clean(os.path.basename(out[0]))


@case
def codes(b):
    for text, rc in (('exit 0', 0), ('exit 255', 255), ('kill -9 $$', 137), ('kill -TERM $$', 143)):
        eq(b.sh(text), rc, text)
        said(b, 'DONE rc=%d' % rc)
    eq(b.run('--lane', 'lane', '--', 'no-such-command-here'), 127)
    eq(b.run('--lane', 'lane', '--', '/etc/passwd'), 126)
    b.clean()
    eq(b.run('--lane', 'lane'), 2)    # neither a command nor --keep
    eq(b.run('--lane', 'lane', '--keep', 'a.b'), 2)
    eq(b.sh('true', '--ref', 'nosuch'), 125)
    b.clean()


@case
def prepares(b):
    """Patches, paths, build; when one fails the command does not run and the copy goes."""
    good = 'diff --git a/src/a.c b/src/a.c\n--- a/src/a.c\n+++ b/src/a.c\n@@ -1,3 +1,3 @@\n one\n-two\n+%s\n three\n'
    put(b.T + '/p1', good % 'PLANT ')
    put(b.T + '/p2', (good % 'BROKEN'))
    eq(b.sh('cp build/pcrec "$BORROW_OUT/b"', '--patch', b.T + '/p1', '--build'), 0, b.out())
    eq(open(glob.glob(b.L + '/out.*/b')[0]).read(), 'one\nPLANT \nthree\n')
    eq(b.sh('[ ! -e docs ] && [ -e src/a.c ]', '--paths', ':!docs'), 0, b.out())
    ran = 'touch %s/ran' % b.T
    eq(b.sh(ran, '--patch', b.T + '/p2', '--build'), 125)
    said(b, 'the build failed (make: 2)', 'build.log')
    eq(b.sh(ran, '--patch', b.T + '/p1', '--patch', b.T + '/p1'), 125)
    said(b, 'does not apply')
    eq(b.sh(ran, '--patch', b.T + '/nosuch'), 125)
    put(b.T + '/bin/tar', '#!/bin/sh\nmkdir "$3/half"; echo x > "$3/half/f"; echo "tar: No space left on device" >&2; exit 2\n')
    os.chmod(b.T + '/bin/tar', 0o700)
    eq(b.sh(ran, env={'PATH': b.T + '/bin:' + os.environ['PATH']}), 125)
    said(b, 'could not be written')
    os.unlink(b.T + '/bin/tar')
    path = b.shim('git', '[ "$3" != archive ] && exec %s "$@"\n%s "$@"; exit 3\n' % ((which('git'),) * 2))    # all of it is there, and git says it is not
    eq(b.sh(ran, env={'PATH': path}), 125)
    said(b, 'could not be written (git archive 3, tar 0)')
    assert not os.path.exists(b.T + '/ran')
    eq(b.copies(), [], b.out())


@case
def signals(b):
    """A signal reaches the whole command, and the copy goes; so also in the build, and when the command does not listen."""
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        pid = b.start('--lane', 'lane', '--', 'bash', '-c', 'trap "echo got >> %s/got; exit" TERM; sleep 50 & sleep 51 & touch %s/on; wait' % (b.T, b.T))
        until(lambda: os.path.exists(b.T + '/on'))
        os.kill(pid, s)
        eq(b.end(pid), 128 + s, b.out())
        b.clean()
        os.unlink(b.T + '/on')
    eq(open(b.T + '/got').read(), 'got\n' * 3)
    pid = b.start('--lane', 'lane', '--', 'bash', '-c', 'trap "" TERM; touch %s/on; sleep 50; sleep 50' % b.T)
    until(lambda: os.path.exists(b.T + '/on'))
    os.kill(pid, signal.SIGTERM)
    eq(b.soon(pid, 8, 'it waited for a command that does not listen'), 143, b.out())
    b.clean()
    put(b.T + '/slow', 'diff --git a/src/a.c b/src/a.c\n--- a/src/a.c\n+++ b/src/a.c\n@@ -1,3 +1,3 @@\n one\n-two\n+SLOW\n three\n')
    pid = b.start('--lane', 'lane', '--patch', b.T + '/slow', '--build', '--', 'touch', b.T + '/ran')
    until(lambda: glob.glob(b.L + '/borrow.*/build/slow'))
    os.kill(pid, signal.SIGTERM)
    eq(b.end(pid), 143, b.out())
    assert not os.path.exists(b.T + '/ran')
    b.clean(*map(os.path.basename, glob.glob(b.L + '/out.*')))


@case
def deaf_child(b):
    """The first process of COMMAND ends on our TERM, one it started is deaf to it: that one gets its KILL, and the copy goes. A second signal does not put the KILL off."""
    pid = b.start('--lane', 'lane', '--', 'bash', '-c', '(trap "" TERM; echo $BASHPID > %s/deaf; mv %s/deaf %s/on; sleep 50; sleep 50) & wait' % ((b.T,) * 3))
    until(lambda: os.path.exists(b.T + '/on'))
    t = time.time()
    while time.time() < t + 3:    # GRACE_S is 1 here
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGTERM)
        if os.waitid(os.P_PID, pid, os.WEXITED | os.WNOWAIT | os.WNOHANG):
            break
        time.sleep(0.3)
    else:
        assert 0, 'every signal put the KILL off'
    eq(b.end(pid), 143, b.out())
    b.clean()


@case
def ignored_signals(b):
    """Under nohup (HUP) and `&` in a script (INT) those two are ignored when we start: they stay so, for us and for COMMAND."""
    def hook(m):
        signal.signal(signal.SIGHUP, signal.SIG_IGN)
        signal.signal(signal.SIGINT, signal.SIG_IGN)
    pid = b.start('--lane', 'lane', '--', 'bash', '-c', 'touch %s/on; until [ -e %s/go ]; do sleep 0.05; done; exit 8' % (b.T, b.T), hook=hook)
    until(lambda: os.path.exists(b.T + '/on'))
    os.kill(pid, signal.SIGHUP)
    os.kill(pid, signal.SIGINT)
    time.sleep(0.3)
    put(b.T + '/go')
    eq(b.end(pid), 8, b.out())
    b.clean()

    def late(m):    # and one that comes while the files go
        hook(m)
        real = m.R.remove

        def f(*a):
            os.kill(os.getpid(), signal.SIGHUP)
            return real(*a)
        m.R.remove = f
    eq(b.sh('exit 8', hook=late), 8, b.out())
    b.clean()


@case
def signal_between(b):
    """A signal while no child runs: no other one is started. One in the moment a child starts: it is passed on."""
    def before(m):
        real, popen = m.Record.new, subprocess.Popen

        def new(*a, **k):
            out = real(*a, **k)
            os.kill(os.getpid(), signal.SIGTERM)

            def started(argv, *a, **k):
                put(b.T + '/started', ascii(argv))
                return popen(argv, *a, **k)
            m.subprocess.Popen = started
            return out
        m.Record.new = new
    eq(b.sh('true', hook=before), 143, b.out())
    assert not os.path.exists(b.T + '/started'), 'started after the signal: ' + open(b.T + '/started').read()
    b.clean()

    def within(m):
        real = m.subprocess.Popen

        def popen(argv, *a, **k):
            p = real(argv, *a, **k)
            if argv[0] == 'bash':
                until(lambda: os.path.exists(b.T + '/on'))
                os.kill(os.getpid(), signal.SIGTERM)
            return p
        m.subprocess.Popen = popen
    eq(b.sh('trap "echo got > %s/got; exit" TERM; touch %s/on; sleep 50 & wait' % (b.T, b.T), hook=within), 143, b.out())
    assert os.path.exists(b.T + '/got'), 'the signal was not passed on'
    b.clean()


@case
def no_alarm_left(b):
    """COMMAND ended on the TERM: no alarm is waiting any more when the files go."""
    def hook(m):
        real = m.R.remove

        def f(*a):
            put(b.T + '/alarm', str(signal.getitimer(signal.ITIMER_REAL)[0]))
            return real(*a)
        m.R.remove = f
    pid = b.start('--lane', 'lane', '--', 'bash', '-c', 'touch %s/on; sleep 50' % b.T, hook=hook)
    until(lambda: os.path.exists(b.T + '/on'))
    os.kill(pid, signal.SIGTERM)
    eq(b.end(pid), 143, b.out())
    eq(open(b.T + '/alarm').read(), '0.0', 'an alarm is left')


@case
def early_interrupt(b):
    """^C before there is anything to take back: no traceback."""
    text = open(b.tool + '/borrowtree').read()
    at = 'import argparse, fcntl,'
    assert text.count(at) == 1
    put(b.tool + '/borrowtree', text.replace(at, 'import os; os.kill(os.getpid(), signal.SIGINT)\n' + at))
    p = b.real('--lane', 'lane', '--', 'true', stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    eq((p.communicate()[0], p.returncode), (b'', -signal.SIGINT))
    assert not os.path.exists(b.L)


@case
def signal_in_removal(b):
    """It comes while the files go: the removal ends first."""
    def hook(m):
        real = m.R.remove

        def f(*a):
            os.kill(os.getpid(), signal.SIGTERM)
            return real(*a)
        m.R.remove = f
    eq(b.sh('true', hook=hook), 143, b.out())
    b.clean()


@case
def nobody_reads(b):
    """Our words have no reader any more: the copy goes all the same."""
    r, w = os.pipe()
    os.close(r)

    def hook(m):
        os.dup2(w, 2)
    eq(b.sh('echo x > "$BORROW_OUT/x"', hook=hook), 0)
    os.close(w)
    eq(b.copies(), [])
    # the program itself, to its very end: no reader, and no stderr at all (nor stdin, stdout)
    r, w = os.pipe()
    os.close(r)
    p = b.real('--lane', 'lane', '--', 'sh', '-c', 'exit 7', stderr=w)
    os.close(w)
    eq(p.wait(), 7, 'without a reader')
    p = subprocess.Popen(['bash', '-c', '"$@" <&- >&- 2>&-', '-', sys.executable, '-I', b.tool + '/borrowtree', '-C', b.repo, '--lane', 'lane', '--', 'sh', '-c',
                          'echo stray; echo stray >&2; [ "$(readlink /proc/$$/fd/1 /proc/$$/fd/2 | sort -u)" = /dev/null ] && exit 7'], env=dict(os.environ, PCREC_TMPDIR=b.base))
    eq(p.wait(), 7, 'all three closed')
    eq(b.copies(), [])


# ---------------------------------------------------------------- what a child knows

# written here a second time on purpose: a name that passes is a decision
MAY_PASS = {'PATH', 'HOME', 'USER', 'LOGNAME', 'SHELL', 'LANG', 'LANGUAGE', 'LC_ALL', 'LC_CTYPE', 'TZ', 'TERM', 'CC', 'PCREC_BOXLOCK', 'PCREC_BOXLOCK_HELD', 'PCREC_BOXLOCK_FILE',
            'PCREC_TMPDIR', 'TMPDIR', 'GIT_CEILING_DIRECTORIES', 'GIT_OPTIONAL_LOCKS', 'BORROW_TREE', 'BORROW_OUT', 'PWD'}
PATCH = 'diff --git a/src/a.c b/src/a.c\n--- a/src/a.c\n+++ b/src/a.c\n@@ -1,3 +1,3 @@\n one\n-two\n+PLANT\n three\n'


def state(repo):
    """The index byte for byte, then what git says of it."""
    with open(repo + '/.git/index', 'rb') as f:
        return f.read(), git(repo, '--no-optional-locks', 'status', '--porcelain', '--ignored'), git(repo, 'for-each-ref')


@case
def environment(b):
    """Whatever stands in our environment, git archive, patch, make and COMMAND do not write into a repository or another build."""
    X = b.T + '/precious'
    other = b.T + '/other'
    os.mkdir(other)
    git(other, 'init', '-q')
    put(other + '/o')
    git(other, 'add', '-A')
    git(other, 'commit', '-qm', 'o')
    put(b.T + '/p', PATCH)
    put(b.T + '/mk', '$(shell touch %s/makefiles)\n' % X)
    put(b.T + '/rc', 'touch %s/bash_env\n' % X)
    g = b.repo + '/.git'
    hostile = [dict(GIT_DIR=g), dict(GIT_DIR=g, GIT_WORK_TREE=b.repo), dict(GIT_INDEX_FILE=g + '/index', GIT_DIR=g), dict(GIT_DIR=other + '/.git'), dict(GIT_OBJECT_DIRECTORY=X + '/objects'),
               dict(BUILD_DIR=X + '/bd'), dict(MAKEFLAGS=' -- BUILD_DIR=%s/bd2' % X), dict(GNUMAKEFLAGS='BUILD_DIR=%s/bd3' % X), dict(MAKEFILES=b.T + '/mk'), dict(BASH_ENV=b.T + '/rc'),
               dict(DEPENDENCIES_OUTPUT=X + '/deps', CFLAGS='-o %s/o' % X, CC='gcc -dumpdir %s/' % X)]
    repos = [(r, state(r)) for r in (b.repo, other)]
    for e in hostile:
        rc = b.sh('[ "$(cat build/pcrec)" = "$(cat src/a.c)" ] && grep -q PLANT src/a.c && make && [ -z "$CC" ] && ! git rev-parse 2>/dev/null; rc=$?; echo planted > new; git add -A 2>/dev/null; exit $rc',
                  '--patch', b.T + '/p', '--build', env=e)
        eq(rc, 0, '%s\n%s' % (e, b.out()))
        for k in e:
            assert re.search(r'not passed on from your environment.*\b%s\b' % k, b.out()), b.out()
        for r, was in repos:
            eq(state(r), was, 'THE REPOSITORY CHANGED under %s: %s' % (e, r))
        eq(snap(X, True), b.precious, 'written outside under %s' % e)
        eq(b.copies(), [], b.out())


@case
def environment_names(b):
    """What each child is given, asked of the child itself: git, tar, make and COMMAND."""
    log = '{ printf "%%s\\0" "%s $1 $3"; /usr/bin/env -0; } > ' + b.T + '/env.$$\n'    # one file each: tar and git archive run side by side
    path = b.shim('env-dump', log % 'COMMAND')
    for n in ('git', 'tar', 'make'):
        b.shim(n, log % n + 'exec %s "$@"\n' % which(n))
    put(b.T + '/p', PATCH)
    env = {k: 'x' for k in ('GIT_DIR', 'GIT_TRACE', 'BUILD_DIR', 'MAKEFLAGS', 'CFLAGS', 'LD_AUDIT', 'SOMETHING_NEW', 'BORROW_OUT')}
    keep = dict(CC='gcc', LC_ALL='C', PCREC_BOXLOCK='0', PCREC_BOXLOCK_FILE=b.T + '/lock', PCREC_BOXLOCK_HELD='t')
    env.pop('MAKEFLAGS')
    p = b.real('--lane', 'lane', '--patch', b.T + '/p', '--build', '--', 'env-dump', env=dict(env, **keep, MAKEFLAGS='k', PATH=path, TMPDIR='/nowhere'), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = p.communicate()[0].decode()
    eq(p.returncode, 0, out)
    seen = {}
    for part in glob.glob(b.T + '/env.*'):
        who, *vs = open(part).read().split('\0')[:-1]
        seen[who.split()[0] + ' ' + ('' if who.split()[0] != 'git' else 'archive' if 'archive' in who else 'apply' if 'apply' in who else 'ask')] = dict(v.split('=', 1) for v in vs if '=' in v)
    eq(sorted(seen), ['COMMAND ', 'git apply', 'git archive', 'git ask', 'make ', 'tar '])
    for who, e in seen.items():
        eq(set(e) - MAY_PASS - {'_', 'SHLVL', 'OLDPWD'}, set(), who + ' was given')    # those three are the shim's own bash
        eq((e['TMPDIR'], e['PCREC_TMPDIR'], e['GIT_CEILING_DIRECTORIES'], e['GIT_OPTIONAL_LOCKS']), (b.base, b.base, b.L, '0'), who)
        eq({k: e.get(k) for k in keep}, keep, who)


@case
def no_repo_above(b):
    """A repository in the lane's folder is not the copy's: patch, build and COMMAND do not find it."""
    os.makedirs(b.L)
    git(b.L, 'init', '-q')
    put(b.L + '/f')
    git(b.L, 'add', 'f')
    git(b.L, 'commit', '-qm', 'c')
    was = state(b.L)[0]
    put(b.T + '/p', PATCH)
    eq(b.sh('grep -q PLANT src/a.c || exit 5; git rev-parse --show-toplevel 2>/dev/null && exit 6; git add -A 2>/dev/null; exit 0', '--patch', b.T + '/p'), 0, b.out())
    eq(state(b.L)[0], was, 'THE REPOSITORY ABOVE CHANGED')


@case
def terminal(b):
    """COMMAND is not given our terminal to read from."""
    def hook(m):
        os.dup2(pty.openpty()[1], 0)
        assert os.isatty(0)
    eq(b.sh('[ ! -t 0 ]', hook=hook), 0, b.out())


# ---------------------------------------------------------------- what stays

def stays(b, why):
    line = re.findall('^borrowtree: THE COPY STAYS: .*$', b.out(), re.M)    # a later run repeats the reason in its own words
    assert len(line) == 1 and why in line[0], 'not said: %r in\n%s' % (why, b.out())


@case
def odd_things(b):
    """Anything that should not be in a copy keeps it, whole, and the command's exit code is still handed back."""
    P = b.T + '/precious'
    for text, why in (('ln -s %s/d src/l' % P, "a link points out of it: '%s/src/l'"), ('ln -s ../../../x src/l', 'a link points out of it'),
                      ('ln -s "$BORROW_TREE"x l', 'a link points out of it'), ('ln -s . a; ln -s a/../.. l', "a link points out of it: '%s/l'"),
                      ('mkfifo src/p', "a socket, fifo or device: '%s/src/p'"), ('mkdir no; touch no/f; chmod 0 no', 'a directory we may not read'),
                      ('echo "gitdir: /x" > src/.git', 'a git worktree or submodule is in it'), ('git init -q src/r', 'a repository is in it'),
                      ('git init -q --bare r', 'a repository is in it'), ('mkdir r r/objects r/refs; touch r/HEAD', 'a repository is in it')):
        eq(b.sh(text + '; exit 3'), 3, text)
        c = b.one()
        stays(b, why % os.path.basename(c) if '%s' in why else why)
        assert set(FULL) <= set(snap(c)), 'not whole after %s: %s' % (text, sorted(snap(c)))
        rec = json.loads(open(glob.glob(b.L + '/.borrowtree/*.json')[0]).read().split('\n')[0])
        eq(rec['state'], 'stayed')
        eq(b.sh('true'), 0)
        said(b, 'still there: ' + c, 'left over: ' + (why % os.path.basename(c) if '%s' in why else why))
        eq(b.one(), c, 'the next run does not touch it')
        with contextlib.suppress(FileNotFoundError):
            os.chmod(c + '/no', 0o700)
        os.rename(c, b.T + '/was.%d' % b.n)
        for r in glob.glob(b.L + '/.borrowtree/run-*'):
            os.rename(r, b.T + '/rec.%d.%s' % (b.n, os.path.basename(r)))


@case
def in_use(b):
    """A process the command left behind, by its cwd or by an open file only."""
    for text in ('sleep 40 >/dev/null 2>&1 &', '(cd /; exec sleep 41 >/dev/null 2>&1 3< %s) &'):
        eq(b.sh(text % '"$BORROW_TREE/src/a.c"' if '%s' in text else text), 0)
        stays(b, 'a process is in it')
        eq(sorted(snap(b.one())), FULL)
        os.rename(b.one(), b.T + '/was.%d' % b.n)
    eq(b.sh('(sleep 0.2; echo x > late) >/dev/null 2>&1 &'), 0)    # one that is just going is waited for, before the list is made
    eq(b.copies(), [], b.out())


@case
def in_use_late(b):
    """A process that comes while the list is made."""
    def hook(m):
        real = m.R.compare

        def f(*a):
            out = real(*a)
            subprocess.Popen(['sleep', '30'], cwd=glob.glob(b.L + '/borrow.*')[0], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(0.2)
            return out
        m.R.compare = f
    eq(b.sh('true', hook=hook), 0)
    stays(b, 'a process is in it')
    eq(sorted(snap(b.one())), FULL)


@case
def no_process_list(b):
    def hook(m):
        real = os.listdir

        def f(p='.'):
            if p == '/proc':
                raise FileNotFoundError(2, 'No such file')
            return real(p)
        os.listdir = f
    eq(b.sh('exit 4', hook=hook), 4)
    stays(b, 'could not be checked')
    eq(sorted(snap(b.one())), FULL)


@case
def mounted(b):
    """A mount needs root: the answer of the mount list is played, before the list and after it."""
    for k in (0, 1):
        def hook(m, left=[k]):
            real = m.R.mounts_under

            def f(p):
                if 'borrow.' not in p:
                    return real(p)
                left[0] -= 1
                return [p + '/x'] if left[0] < 0 else []
            m.R.mounts_under = f
        eq(b.sh('true', hook=hook), 0)
        stays(b, 'a file system is mounted in it')
        eq(sorted(snap(b.one())), FULL)
        os.rename(b.one(), b.T + '/was.%d' % b.n)


@case
def moved(b):
    """The copy is renamed, or something else stands at its name: neither is touched."""
    eq(b.sh('mv "$BORROW_TREE" "$BORROW_TREE/../elsewhere"'), 0)
    stays(b, 'it was renamed or replaced')
    eq(sorted(snap(b.L + '/elsewhere')), FULL)
    eq(b.copies(), [])
    eq(b.sh('cd /; mv "$BORROW_TREE" "$BORROW_TREE/../else2"; mkdir "$BORROW_TREE"; echo theirs > "$BORROW_TREE/f"'), 0)
    stays(b, 'it was renamed or replaced')
    eq(sorted(snap(b.L + '/else2')), FULL)
    eq(open(b.one() + '/f').read(), 'theirs\n')
    os.rename(b.one(), b.T + '/was')
    eq(b.sh('cd /; mv "$BORROW_TREE" "$BORROW_TREE/../else3"; ln -s %s/precious "$BORROW_TREE"' % b.T), 0)
    stays(b, 'it was renamed or replaced')
    eq(sorted(snap(b.L + '/else3')), FULL)
    os.rename(b.one(), b.T + '/was2')
    # the whole folder of the lane renamed: the processes would be looked for at the wrong place
    eq(b.sh('cd /; mv %s %s.away; mkdir %s' % ((b.L,) * 3)), 0)
    stays(b, 'it was renamed or replaced')
    eq(len(glob.glob(b.L + '.away/borrow.*/src/a.c')), 1)


@case
def moved_late(b):
    """Replaced after the first look: before the scan, and after the second look at everything."""
    def swap(c):
        os.rename(c, c + '-real')
        put(c + '/f', 'theirs')

    def before_scan(m):
        real = m.R.ListFile.write

        def f(*a):
            swap(glob.glob(b.L + '/borrow.*')[0])
            return real(*a)
        m.R.ListFile.write = f

    def after_compare(m):
        real = m.R.compare

        def f(*a):
            out = real(*a)
            swap(glob.glob(b.L + '/borrow.*')[0])
            return out
        m.R.compare = f
    for hook, why in ((before_scan, ': it was replaced'), (after_compare, 'it was renamed or replaced')):
        eq(b.sh('true', hook=hook), 0)
        stays(b, why)
        real = glob.glob(b.L + '/borrow.*-real')[0]
        eq(sorted(snap(real)), FULL)
        eq(open(real[:-5] + '/f').read(), 'theirs')
        os.rename(real, b.T + '/was.%d' % b.n)
        os.rename(real[:-5], b.T + '/fake.%d' % b.n)


@case
def after_the_list(b):
    """New, changed or gone after the list was written: nothing goes."""
    def new(c):
        put(c + '/docs/late')

    def changed(c):
        put(c + '/src/a.c', 'one\nTWO\nthree\n')

    def gone(c):
        os.unlink(c + '/docs/x.md')
    for act, why, want in ((new, "new since the list: 'borrow.", FULL + ['docs/late']), (changed, "changed since the list: 'borrow.", FULL),
                           (gone, 'gone since the list', [x for x in FULL if x != 'docs/x.md'])):
        def hook(m):
            real = m.R.ListFile.write

            def f(*a):
                out = real(*a)
                act(glob.glob(b.L + '/borrow.*')[0])
                return out
            m.R.ListFile.write = f
        eq(b.sh('true', hook=hook), 0)
        stays(b, why)
        eq(sorted(snap(b.one())), sorted(want))
        os.rename(b.one(), b.T + '/was.%d' % b.n)


@case
def in_the_middle(b):
    """New while the listed files go: it stays, with the directories above it, and it is said."""
    def hook(m):
        real = m.R.remove

        def f(*a):
            put(glob.glob(b.L + '/borrow.*')[0] + '/docs/late', 'precious')
            return real(*a)
        m.R.remove = f
    eq(b.sh('true', hook=hook), 0)
    stays(b, 'the rest stays')
    eq(sorted(snap(b.one())), ['.', 'docs', 'docs/late'])
    eq(open(b.one() + '/docs/late').read(), 'precious')
    assert glob.glob(b.L + '/.borrowtree/run-*.list.gz'), 'the list is there to read'


@case
def full_disk(b):
    """No room: refused before the start; room for the list is held from the start; and a list that cannot be written keeps all."""
    def none(*a):
        raise OSError(28, 'No space left on device')

    def start(m):
        os.posix_fallocate = none
    eq(b.sh('touch %s/ran' % b.T, hook=start), 125)
    said(b, 'No space left')
    assert not os.path.exists(b.T + '/ran')
    eq(sorted(os.listdir(b.L)), ['.borrowtree'])
    eq(os.listdir(b.L + '/.borrowtree'), [])

    def released(m):
        real = m.R.ListFile.write

        def f(*a):
            n = os.stat(glob.glob(b.L + '/.borrowtree/*.json')[0]).st_blocks * 512
            assert n < 1 << 20, 'the room was not given free: %d' % n
            return real(*a)
        m.R.ListFile.write = f
    eq(b.sh('[ $(stat -c %b ../.borrowtree/run-*.json) -ge 8192 ]', hook=released), 0, b.out())
    b.clean()

    def no_list(m):
        m.R.ListFile.write = none
    eq(b.sh('exit 5', hook=no_list), 5)
    stays(b, 'No space left')
    eq(sorted(snap(b.one())), FULL)


@case
def killed(b):
    """SIGKILL to the runner: the copy is named on the next run and not touched, and no word brings it back."""
    pid = b.start('--lane', 'lane', '--', 'bash', '-c', 'echo $$ > %s/pid.new; mv %s/pid.new %s/pid; sleep 50' % ((b.T,) * 3))
    until(lambda: os.path.exists(b.T + '/pid'))
    eq(b.run('--list', 'lane'), 0)
    said(b, 'running')
    eq(b.sh('true'), 0)
    assert 'still there' not in b.out(), 'a running one is nobody\'s business: ' + b.out()
    os.kill(pid, signal.SIGKILL)
    b.end(pid)
    os.killpg(int(open(b.T + '/pid').read()), signal.SIGKILL)
    c, before = b.one(), snap(b.one(), True)
    eq(b.sh('true'), 0)
    said(b, 'still there: ' + c, 'left by a killed run', 'scratchprune')
    eq(snap(c, True), before)
    eq(b.run('--list', 'lane'), 0)
    said(b, 'left by a killed run')
    eq(b.run('--return', 'lane', os.path.basename(c)), 1)
    eq(snap(c, True), before)


@case
def killed_removing(b):
    """SIGKILL while the files go: the rest is named, and stays."""
    def hook(m):
        real, left = os.unlink, [2]

        def f(*a, **k):
            left[0] -= 1
            if left[0] < 0:
                os.kill(os.getpid(), signal.SIGKILL)
            return real(*a, **k)
        os.unlink = f
    eq(b.end(b.start('--lane', 'lane', '--', 'true', hook=hook)), -9)
    before = snap(b.one(), True)
    assert 1 < len(before) < len(FULL), before
    eq(b.sh('true'), 0)
    said(b, 'still there', 'left by a killed run')
    eq(snap(b.one(), True), before)


# ---------------------------------------------------------------- kept copies

@case
def keeps(b):
    eq(b.run('--lane', 'lane', '--build', '--keep', 'base'), 0, b.out())
    c = b.one()
    said(b, 'kept: ' + c, '--return lane base')
    eq(b.sh('exit 6', '--keep', 'other'), 6)
    other = [x for x in b.copies() if x != c][0]
    eq(b.sh('true', '--keep', 'base'), 125)
    said(b, 'the word is taken')
    eq(b.sh('true'), 0)
    assert 'still there' not in b.out(), b.out()
    eq(b.copies(), sorted([c, other]))
    eq(b.run('--list', 'lane'), 0)
    assert re.search(r'^base +%s +%s +[\d.]+ MB +\S+ +kept$' % (os.path.basename(c), git(b.repo, 'rev-parse', '--short=12', 'HEAD')), b.out(), re.M), b.out()
    for bad in ('bas', 'base2', '*', '', '.', '../base', 'base.json'):
        eq(b.run('--return', 'lane', bad), 1, bad)
    eq(b.run('--return', 'lane2', 'base'), 1)
    assert not os.path.exists(b.base + '/scratch/lane2'), 'a question makes nothing'
    put(c + '/src/new', 'more work')
    eq(b.run('--return', 'lane', 'base'), 0, b.out())
    eq(b.copies(), [other])
    eq(b.run('--return', 'lane', 'other'), 0, b.out())
    b.clean()


@case
def half_made(b):
    """--keep keeps a copy that was finished, and no other: a failed patch or build and a signal while it is made take it back, and the word is free."""
    put(b.T + '/bad', 'junk\n')
    put(b.T + '/broken', PATCH.replace('PLANT', 'BROKEN'))
    put(b.T + '/slow', PATCH.replace('PLANT', 'SLOW'))
    for args in (('--patch', b.T + '/bad'), ('--patch', b.T + '/broken', '--build')):
        for cmd in ((), ('--', 'true')):
            eq(b.run('--lane', 'lane', '--keep', 'w', *args, *cmd), 125, b.out())
            assert 'kept: ' not in b.out(), b.out()
            eq(b.copies(), [], b.out())
            eq(b.run('--list', 'lane'), 0)
            eq(b.out(), '')
    pid = b.start('--lane', 'lane', '--keep', 'w', '--patch', b.T + '/slow', '--build')
    until(lambda: glob.glob(b.L + '/borrow.*/build/slow'))
    os.kill(pid, signal.SIGTERM)
    eq(b.end(pid), 143, b.out())
    eq(b.copies(), [], b.out())
    # one that is half made and cannot go is left over, not kept; so is one whose runner was killed
    path = b.shim('tar', 'mkfifo "$3/p"; exit 2\n')
    eq(b.run('--lane', 'lane', '--keep', 'w', env={'PATH': path}), 125)
    stays(b, 'a socket, fifo or device')
    eq(b.run('--list', 'lane'), 0)
    said(b, 'left over: ')
    eq(b.run('--left', 'lane'), 0)
    assert 'kept (' not in b.out() and '1 left over' in b.out(), b.out()
    os.unlink(b.T + '/bin/tar')
    pid = b.start('--lane', 'lane', '--keep', 'k', '--patch', b.T + '/slow', '--build')
    until(lambda: glob.glob(b.L + '/borrow.*/build/slow'))
    os.kill(pid, signal.SIGKILL)
    b.end(pid)
    eq(b.run('--left', 'lane'), 0)
    assert 'kept (' not in b.out() and '2 left over' in b.out(), b.out()
    os.unlink(b.L + '/' + b.record('keep-w')['copy'] + '/p')
    eq(b.run('--return', 'lane', 'w'), 0, b.out())
    # moved away by COMMAND: nothing stands at the name that would be on record
    eq(b.sh('mv "$BORROW_TREE" "$BORROW_TREE/../mine"', '--keep', 'm'), 0)
    stays(b, 'it was renamed or replaced')
    assert 'kept: ' not in b.out(), b.out()


@case
def return_stopped(b):
    """A return ends once files go, whatever comes; one that did not end leaves a copy that nobody takes for a whole one, and the word takes the rest."""
    def at_removal(do):
        def hook(m):
            real = m.R.remove

            def f(*a):
                do()
                return real(*a)
            m.R.remove = f
        return hook

    def left(why):
        eq(b.run('--list', 'lane'), 0)
        assert re.search('^w .* left over: .*' + why, b.out(), re.M), b.out()
        eq(b.run('--left', 'lane'), 0)
        assert 'kept (' not in b.out() and '1 left over' in b.out(), b.out()
        eq(b.run('--return', 'lane', 'w'), 0, b.out())
        b.clean()
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        eq(b.sh('true', '--keep', 'w'), 0)
        eq(b.run('--return', 'lane', 'w', hook=at_removal(lambda: os.kill(os.getpid(), s))), 0, b.out())
        b.clean()

    def killed(m):
        real, n = os.unlink, [2]

        def f(*a, **k):
            n[0] -= 1
            if n[0] < 0:
                os.kill(os.getpid(), signal.SIGKILL)
            return real(*a, **k)
        os.unlink = f
    eq(b.sh('true', '--keep', 'w'), 0)
    eq(b.end(b.start('--return', 'lane', 'w', hook=killed)), -9)
    assert 1 < len(snap(b.one())) < len(FULL)
    left('its return was stopped')
    eq(b.sh('true', '--keep', 'w'), 0)
    eq(b.run('--return', 'lane', 'w', hook=at_removal(lambda: put(b.one() + '/docs/late', 'theirs'))), 1)
    stays(b, 'the rest stays')
    left('the rest stays')


@case
def odd_record(b):
    """A record that is no record of ours is named; nothing goes for it, and the others are still listed."""
    eq(b.sh('true', '--keep', 'w'), 0)
    before = snap(b.one(), True)
    for text in ('{"copy": 5, "commit": "a", "state": "kept"}', '{"copy": null, "commit": "a", "state": "kept"}', '[]', '5', '{}', '{"copy": "x", "commit": "a", "state": ["kept"]}'):
        with open(b.L + '/.borrowtree/keep-b.json', 'w') as f:
            f.write(text + '\n')
        eq(b.run('--list', 'lane'), 0, text)
        said(b, 'its record keep-b.json cannot be read')
        assert re.search('^w .* kept$', b.out(), re.M), b.out()
        eq(b.run('--left', 'lane'), 0, text)
        eq(b.run('--return', 'lane', 'b'), 1, text)
        eq(snap(b.one(), True), before)


@case
def gone_by_hand(b):
    """A kept copy that is not there any more: said so, no warning at delivery, and --return frees its word."""
    eq(b.sh('true', '--keep', 'w'), 0)
    c = b.one()
    os.rename(c, b.T + '/was')
    eq(b.run('--list', 'lane'), 0)
    assert re.search(r'^w .* gone$', b.out(), re.M), b.out()
    eq(b.run('--left', 'lane'), 0)
    eq(b.out(), '')
    before = snap(b.T + '/was', True)
    eq(b.run('--return', 'lane', 'w'), 0)
    said(b, 'is not there any more')
    eq(snap(b.T + '/was', True), before)
    b.clean()
    eq(b.sh('true', '--keep', 'w'), 0, b.out())
    # and a run's copy that stayed and then went: the next run has nothing to name
    eq(b.sh('mkfifo p'), 0)
    os.rename([x for x in b.copies() if x != b.L + '/' + b.record('keep-w')['copy']][0], b.T + '/was2')
    eq(b.sh('true'), 0)
    assert 'still there' not in b.out(), b.out()


@case
def marks(b):
    """The record's file is not believed alone: the directory carries the mark of its own record."""
    for w in 'ab':
        eq(b.sh('true', '--keep', w), 0)
    a, bb = b.record('keep-a'), b.record('keep-b')
    before = snap(b.L + '/' + a['copy'], True)

    def none(m):    # a file system without attributes
        def f(*a):
            raise OSError(95, 'Operation not supported')
        os.setxattr = f
    eq(b.sh('true', '--keep', 'c', hook=none), 0)
    said(b, 'the copy cannot be marked', 'kept: ')
    eq(b.run('--return', 'lane', 'c'), 1)
    said(b, 'does not carry the mark of its record')
    with open(b.L + '/.borrowtree/keep-b.json', 'w') as f:
        f.write(json.dumps(dict(bb, copy=a['copy'], dev=a['dev'], ino=a['ino'])) + '\n')
    eq(b.run('--return', 'lane', 'b'), 1)
    said(b, 'does not carry the mark of its record')
    eq(snap(b.L + '/' + a['copy'], True), before)
    os.removexattr(b.L + '/' + a['copy'], 'user.borrowtree')    # as a new directory with the same number would be
    before = snap(b.L + '/' + a['copy'], True)
    for mark in (a['mark'], None, ''):
        with open(b.L + '/.borrowtree/keep-a.json', 'w') as f:
            f.write(json.dumps(dict(a, mark=mark)) + '\n')
        eq(b.run('--return', 'lane', 'a'), 1)
        said(b, 'does not carry the mark of its record')
    eq(snap(b.L + '/' + a['copy'], True), before)


@case
def long_record(b):
    """A long command line is read back whole; one that is too long is refused before anything is made."""
    many = [x for i in range(900) for x in ('--paths', ':!' + 'z' * 90 + str(i))]
    eq(b.run('--lane', 'lane', '--keep', 'big', *many), 0, b.out()[-300:])
    assert len(json.dumps(b.record('keep-big'))) > 1 << 16
    eq(b.run('--list', 'lane'), 0)
    assert re.search('^big .* kept$', b.out(), re.M), b.out()
    eq(b.run('--return', 'lane', 'big'), 0, b.out())
    b.clean()
    eq(b.sh('touch %s/ran' % b.T, *[x for i in range(12) for x in ('--paths', ':!' + 'z' * 100000)]), 125)
    said(b, 'too long for a record')
    assert not os.path.exists(b.T + '/ran')
    b.clean()


@case
def return_checks(b):
    """A return asks the same questions; and the directory must be the one that was made."""
    eq(b.sh('true', '--keep', 'w'), 0)
    c = b.one()
    p = b.spawn('sleep', '40', cwd=c + '/src')
    until(lambda: os.readlink('/proc/%d/cwd' % p.pid) == c + '/src')
    eq(b.run('--return', 'lane', 'w'), 1)
    stays(b, 'a process is in it')
    eq(b.run('--list', 'lane'), 0)
    assert re.search('^w .* kept$', b.out(), re.M), 'it stayed, and it is still a kept one: ' + b.out()
    p.kill()
    p.wait()
    os.symlink(b.T + '/precious', c + '/l')
    eq(b.run('--return', 'lane', 'w'), 1)
    stays(b, 'a link points out')
    eq(sorted(snap(c)), sorted(FULL + ['l']))
    os.unlink(c + '/l')
    os.rename(c, c + '-real')
    os.symlink(c + '-real', c)
    eq(b.run('--return', 'lane', 'w'), 1)
    said(b, 'nothing done, its record stays')
    os.unlink(c)
    put(c + '/f', 'theirs')
    eq(b.run('--return', 'lane', 'w'), 1)
    said(b, 'not the directory that was made')
    eq(open(c + '/f').read(), 'theirs')
    os.rename(c, b.T + '/was')
    rec = b.L + '/.borrowtree/keep-w.json'
    text = open(rec, 'rb').read()
    put(b.L + '/mine/f', 'mine')
    os.setxattr(b.L + '/mine', 'user.borrowtree', json.loads(text.partition(b'\n')[0])['mark'].encode())
    s = os.stat(b.L + '/mine')
    for name in ('mine', '../lane/mine', '.', '', 'borrow.00000000/..'):    # a record that says something else
        d = dict(json.loads(text.partition(b'\n')[0]), copy=name, dev=s.st_dev, ino=s.st_ino)
        with open(rec, 'w') as f:
            f.write(json.dumps(d) + '\n')
        eq(b.run('--return', 'lane', 'w'), 1, name)
        eq(open(b.L + '/mine/f').read(), 'mine')
    os.rename(c + '-real', c)
    os.unlink(rec)
    with open(b.T + '/record', 'wb') as f:
        f.write(text)
    os.symlink(b.T + '/record', rec)    # its record is a link to one
    eq(b.run('--return', 'lane', 'w'), 1)
    eq(b.one(), c)
    os.unlink(rec)
    os.mkdir(b.L + '/.borrowtree/keep-x')    # a word that is a path
    with open(b.L + '/.borrowtree/keep-x/y.json', 'wb') as f:
        f.write(text)
    eq(b.run('--return', 'lane', 'x/y'), 1)
    said(b, 'no copy of that word on record')
    eq(b.one(), c)
    with open(rec, 'w') as f:
        f.write('junk\n')
    eq(b.run('--return', 'lane', 'w'), 1)
    eq(b.run('--list', 'lane'), 0)
    said(b, 'cannot be read')
    with open(rec, 'wb') as f:
        f.write(text)
    eq(b.run('--return', 'lane', 'w'), 0, b.out())


@case
def return_running(b):
    """Not while its run goes on; after that run was killed, its word still brings it back."""
    pid = b.start('--lane', 'lane', '--keep', 'w', '--', 'bash', '-c', 'cd /; echo $$ > %s/pid.new; mv %s/pid.new %s/pid; exec sleep 50' % ((b.T,) * 3))
    until(lambda: os.path.exists(b.T + '/pid'))
    eq(b.run('--return', 'lane', 'w'), 1)
    said(b, 'still going')
    eq(sorted(snap(b.one())), FULL)
    os.kill(pid, signal.SIGKILL)
    b.end(pid)
    os.killpg(int(open(b.T + '/pid').read()), signal.SIGKILL)
    eq(b.run('--return', 'lane', 'w'), 0, b.out())
    eq(b.copies(), [])


@case
def two_at_once(b):
    """Runs of one lane do not meet: each has its own copy, and the end of one leaves the other's alone."""
    slow = b.start('--lane', 'lane', '--', 'bash', '-c', 'touch %s/on; until [ -e %s/go ]; do sleep 0.05; done; cat src/a.c > "$BORROW_OUT/a"; exit 9' % (b.T, b.T))
    log = b.log
    until(lambda: os.path.exists(b.T + '/on'))
    pids = [b.start('--lane', 'lane', '--', 'bash', '-c', 'echo %d > src/a.c; sleep 0.1; [ "$(cat src/a.c)" = %d ] && exit %d' % (i, i, i)) for i in range(1, 7)]
    eq([b.end(p) for p in pids], [1, 2, 3, 4, 5, 6])
    eq(sorted(snap(b.one())), FULL)
    put(b.T + '/go')
    eq(b.end(slow), 9, open(log).read())
    eq(open(glob.glob(b.L + '/out.*/a')[0]).read(), 'one\ntwo\nthree\n')
    eq(b.copies(), [])
    # the same word twice at the same time: one gets it
    pids = [b.start('--lane', 'lane', '--keep', 'w') for _ in range(4)]
    eq(sorted(b.end(p) for p in pids), [0, 125, 125, 125])
    eq(len(b.copies()), 1)


@case
def just_made(b):
    """A run that looks at another's record in the moment it is made does not hold it up."""
    def wait(name):
        until(lambda: os.path.exists(b.T + '/' + name))

    def hook(m):
        real = m.fcntl.flock

        def f(fd, how):
            if how == m.fcntl.LOCK_EX:
                put(b.T + '/made')
                wait('looked')
            return real(fd, how)
        m.fcntl.flock = f
    first = b.start('--lane', 'lane', '--', 'touch', b.T + '/done', hook=hook)
    wait('made')
    second = b.start('--lane', 'lane', '--', 'bash', '-c', 'touch %s/looked; for i in {1..100}; do [ -e %s/done ] && exit 0; sleep 0.05; done; exit 1' % (b.T, b.T))
    eq((b.end(second), b.end(first)), (0, 0))
    b.clean()


@case
def roots(b):
    """Only a checked root, only a plain lane name, only a folder that is one."""
    for bad in ('../x', '.', '..', 'a/b', '', '-x', '.borrowtree'):
        rc = b.run('--lane=' + bad, '--', 'touch', b.T + '/ran')
        assert rc in (2, 125), (bad, rc, b.out())
    os.symlink(b.T + '/precious', b.base + '/scratch/link')
    eq(b.run('--lane', 'link', '--', 'touch', b.T + '/ran'), 125)
    for root in ('/tmp', '/', b.T, b.base + '/', b.base + '/../root'):
        eq(b.sh('touch %s/ran' % b.T, env={}, hook=lambda m: os.environ.update(PCREC_TMPDIR=root)), 125, root)
    os.rename(b.base + '/.pcrec-scratch-root', b.T + '/marker')
    eq(b.sh('touch %s/ran' % b.T), 125)
    said(b, 'marker')
    assert not os.path.exists(b.T + '/ran')
    eq(sorted(os.listdir(b.base + '/scratch')), ['link'])
    for q in ('--list', '--left'):    # an empty name is a bad name, not a missing one
        eq(b.run(q, ''), 98)
        said(b, 'not a lane name')


@case
def not_our_folder(b):
    """The lane's folder is another owner's, or is another file system: played, both need root."""
    os.makedirs(b.L)
    for what in ('st_uid', 'st_dev'):
        def hook(m):
            real = os.fstat

            def f(fd):
                s = real(fd)
                if os.readlink('/proc/self/fd/%d' % fd) != b.L:
                    return s
                return types.SimpleNamespace(**{n: getattr(s, n) + (n == what) for n in ('st_uid', 'st_dev', 'st_ino', 'st_mode')})
            os.fstat = f
        eq(b.sh('touch %s/ran' % b.T, hook=hook), 125)
        said(b, 'lane is not ours or is another file system')
    eq(os.listdir(b.L), [])


# ---------------------------------------------------------------- the line at delivery, and the text

@case
def left(b):
    """--left is one line or nothing; scripts/lanecheck shows it and passes all the same."""
    eq(b.run('--left', 'lane'), 0)
    eq(b.out(), '')
    eq(b.sh('true'), 0)
    eq(b.run('--left', 'lane'), 0)
    eq(b.out(), '')
    eq(b.run('--lane', 'lane', '--build', '--keep', 'w1'), 0)
    put(b.L + '/r/base/build/pcrec', 'x' * 200000)
    put(b.L + '/r/notes/pcrec')
    eq(b.sh('mkfifo p'), 0)
    eq(b.run('--left', 'lane'), 0)
    assert re.fullmatch(r'copies of the source left in scratch/lane: 1 kept \(w1\), 1 left over, 1 made by hand \(r/base\), 0\.\d MB; [^\n]*--return lane WORD\n', b.out()), b.out()
    r = b.T + '/wt'
    os.mkdir(r)
    git(r, 'init', '-q')
    put(r + '/docs/dev/lanes/lane_report.md', '# R\n## Summary\ntext\n')
    put(r + '/docs/dev/lanes/lane_deliver.txt', 'report: docs/dev/lanes/lane_report.md\nsections: Summary\ncommit: yes\n')
    put(r + '/.gitignore', 'build/\n')
    git(r, 'add', '-A')
    git(r, 'commit', '-qm', 'c')

    def check(**env):
        p = subprocess.run([sys.executable, b.tool + '/lanecheck', 'lane'], cwd=r, capture_output=True, text=True, env=dict(os.environ, PCREC_TMPDIR=b.base, **env))
        return p.returncode, p.stdout.splitlines()
    rc, out = check()
    eq((rc, out[-1]), (0, 'lanecheck: DONE rc=0'), out)
    eq(sum(l.startswith('warning (no failure): copies of the source left in scratch/lane: 1 kept') for l in out), 1, out)
    os.rename(b.L, b.T + '/was')
    eq(check(), (0, ['all checks pass', 'lanecheck: DONE rc=0']))
    os.rename(b.base + '/.pcrec-scratch-root', b.T + '/marker')    # it cannot look: said, and no failure
    rc, out = check()
    eq((rc, out[0][:34]), (0, 'warning (no failure): scripts/borr'), out)


# ---------------------------------------------------------------- planted faults: (old, new, the case that must go red)

FAULTS = [
    ("        why = moved(lane, name, held) or R.mounts_under(path) and", "        why = R.mounts_under(path) and", 'moved'),
    ("(s.st_dev, s.st_ino) != (me.st_dev, me.st_ino) for s in at)", "False for s in at)", 'moved'),
    ("at = [R.there(lane.fd, name), os.stat(lane.path + '/' + name, follow_symlinks=False)]", "at = [R.there(lane.fd, name)]", 'moved'),
    ("        why = moved(lane, name, held) or R.mounts_under(path) and 'a file system is mounted in it' or used", "        why = moved(lane, name, held) or used", 'mounted'),
    (" or R.mounts_under(path) and 'a file system is mounted in it' or moved(lane, name, held)\n", " or moved(lane, name, held)\n", 'mounted'),
    (" or R.mounts_under(path) and 'a file system is mounted in it' or moved(lane, name, held)\n", " or R.mounts_under(path) and 'a file system is mounted in it'\n", 'moved_late'),
    ("is mounted in it' or used(lane, path) and 'a process is in it'\n", "is mounted in it'\n", 'in_use'),
    ("        why = used(lane, path) and 'a process is in it' or R", "        why = R", 'in_use_late'),
    ("if not any(p == path or p.startswith((path + '/', path + ' (deleted)')) for p in paths):", "if path not in paths:", 'in_use'),
    ("        if time.time() > end:\n            return True", "        if time.time() > end:\n            return False", 'in_use'),
    ("    end = time.time() + SETTLE_S", "    end = 0", 'in_use'),
    ("held(but=os.getpid())", "held()", 'lends'),
    ("        why = f.problem or f.pointers and", "        why = f.pointers and", 'odd_things'),
    ("f.pointers and 'a git worktree or submodule is in it: ' + ascii(f.pointers[0]) or ", "", 'odd_things'),
    (" or f.repos and 'a repository is in it: ' + ascii(f.repos[0])", "", 'odd_things'),
    ("why or out and 'a link points out of it: ' + ascii(out) or tuple", "why or tuple", 'odd_things'),
    ("(os.path.realpath(lane.path + '/' + e[0]) + '/').startswith(path + '/'))", "(os.path.realpath(lane.path + '/' + e[0]) + '/').startswith(path))", 'odd_things'),
    ("(os.path.realpath(lane.path + '/' + e[0]) + '/').startswith(path + '/'))", "os.path.realpath(lane.path + '/' + e[0]).startswith(path + '/'))", 'makes_files'),
    (" or tuple(entries[0][2:4]) != me and 'it was replaced'", "", 'moved_late'),
    ("        if gone or other:", "        if False:", 'after_the_list'),
    ("        if gone or other:", "        if other:", 'after_the_list'),
    ("        if gone or other:", "        if gone:", 'after_the_list'),
    ("        if left:\n            return", "        if False:\n            return", 'in_the_middle'),
    ("        rec.release()\n", "", 'full_disk'),
    ("                os.posix_fallocate(fd, 0, RESERVE)", "                pass", 'full_disk'),
    ("    except (OSError, Refused, RecursionError) as x:\n        return 'could not be checked: %s' % x", "    except (OSError, Refused, RecursionError) as x:\n        return None", 'no_process_list'),
    ("        if not r.running and r.facts['state'] != 'kept' and not r.gone():", "        if False:", 'killed'),
    ("        if not r.running and r.facts['state'] != 'kept' and not r.gone():", "        if r.facts['state'] != 'kept' and not r.gone():", 'killed'),
    ("        fcntl.flock(fd, fcntl.LOCK_EX)\n", "", 'return_running'),
    ("                os.close(fd)    # its maker may be waiting for the lock\n", "", 'just_made'),
    ("    if rec.running:\n        raise", "    if False:\n        raise", 'return_running'),
    ("    if (s.st_dev, s.st_ino) != (rec.facts.get('dev'), rec.facts.get('ino')):", "    if False:", 'return_checks'),
    ("rec is None or not COPY.match(rec.facts['copy'])", "rec is None", 'return_checks'),
    ("os.O_RDWR | os.O_CREAT | os.O_EXCL |", "os.O_RDWR | os.O_CREAT |", 'keeps'),
    ("        if a.keep and whole and", "        if False and", 'keeps'),
    ("        self.got = self.got or s\n        self.send(signal.SIGTERM)", "        self.got = self.got or s", 'signals'),
    ("            signal.alarm(GRACE_S)", "            pass", 'signals'),
    ("os.killpg(self.child.pid, s)", "os.kill(self.child.pid, s)", 'signals'),
    ("                signal.signal(s, lambda s, _: setattr(run, 'got', run.got or s))", "                signal.signal(s, signal.SIG_DFL)", 'signal_in_removal'),
    ("b'\\n')\n    except OSError:\n        pass", "b'\\n')\n    except ZeroDivisionError:\n        pass", 'nobody_reads'),
    ("        os.write(2, ' '.join(['borrowtree:', *map(str, words)]).encode('utf8', 'backslashreplace') + b'\\n')\n", "        print('borrowtree:', *words, file=sys.stderr, flush=True)\n", 'nobody_reads'),
    ("            os.set_inheritable(os.open(os.devnull, os.O_RDWR), True)", "            pass", 'nobody_reads'),
    # one environment
    ("process_group=0, env=self.env, **k)", "process_group=0, **k)", 'environment'),
    ("process_group=0, env=self.env, **k)", "process_group=0, env=self.env if argv[0] != 'git' or 'archive' not in argv else None, **k)", 'environment'),
    ("process_group=0, env=self.env, **k)", "process_group=0, env=self.env if 'apply' not in argv else None, **k)", 'environment_names'),
    ("process_group=0, env=self.env, **k)", "process_group=0, env=self.env if argv[0] != 'nice' else None, **k)", 'environment'),
    ("process_group=0, env=self.env, **k)", "process_group=0, env=self.env if argv[0] in ('git', 'tar', 'nice') else None, **k)", 'environment'),
    ("if (k in PASS or k.startswith('LC_'))", "if not k.startswith('GIT_')", 'environment'),
    ("if (k in PASS or k.startswith('LC_'))", "if k not in ('MAKEFLAGS', 'MFLAGS', 'MAKELEVEL', 'BUILD_DIR')", 'environment'),
    ("if (k in PASS or k.startswith('LC_'))", "if (k in PASS or k.startswith(('LC_', 'SOME')))", 'environment_names'),
    (" and not (k == 'CC' and len(v.split()) != 1)", "", 'environment'),
    ("    'CC',    #", "    #", 'environment_names'),
    ("    'PCREC_BOXLOCK', 'PCREC_BOXLOCK_HELD', 'PCREC_BOXLOCK_FILE',", "    'PCREC_BOXLOCK',", 'environment_names'),
    ("    env.update(PCREC_TMPDIR=lane.root.base, TMPDIR=lane.root.base, ", "    env.update(PCREC_TMPDIR=lane.root.base, ", 'environment_names'),
    ("GIT_CEILING_DIRECTORIES=lane.path, ", "", 'no_repo_above'),
    ("GIT_OPTIONAL_LOCKS='0', ", "", 'environment_names'),
    ("    if unsaid:", "    if False:", 'environment'),
    ("stdin=subprocess.DEVNULL if os.isatty(0) else None", "stdin=None", 'terminal'),
    # signals
    ("            if signal.getsignal(s) != signal.SIG_IGN:    # nohup's word stands\n                signal.signal(s, self.on)", "            signal.signal(s, self.on)", 'ignored_signals'),
    ("        if self.got:\n            raise", "        if False:\n            raise", 'signal_between'),
    ("        if self.got:    # it came before there was a child to pass it to\n            self.send(signal.SIGTERM)\n", "", 'signal_between'),
    ("        signal.alarm(0)\n", "", 'no_alarm_left'),
    ("        if not self.got:    # once", "        if True:    # once", 'deaf_child'),
    ("        while self.got and not self.killed and self.others():\n            time.sleep(0.05)\n", "", 'deaf_child'),
    ("if signal.getsignal(signal.SIGINT) != signal.SIG_IGN:    # until", "if False:    # until", 'early_interrupt'),
    # kept, gone, marked
    ("        if a.keep and whole and", "        if a.keep and", 'half_made'),
    ("        if a.keep and whole and not moved(lane, name, held):", "        if a.keep and whole:", 'half_made'),
    ("    kept = [r.facts['word'] for r, _ in recs if r.now() == 'kept']", "    kept = [r.facts['word'] for r, _ in recs if r.facts.get('word')]", 'half_made'),
    ("state='kept' if rec.facts['state'] == 'kept' else 'stayed'", "state='kept' if rec.facts.get('word') else 'stayed'", 'half_made'),
    ("state='kept' if rec.facts['state'] == 'kept' else 'stayed'", "state='stayed'", 'return_checks'),
    ("        if self.gone():\n            return 'gone'\n", "", 'gone_by_hand'),
    ("    if rec.gone():\n        rec.forget()", "    if False:\n        rec.forget()", 'gone_by_hand'),
    ("!= 'kept' and not r.gone():", "!= 'kept':", 'gone_by_hand'),
    ("    recs = [(r, n) for r, n in recs if not r.gone()]\n", "", 'gone_by_hand'),
    ("    if not mark or mark != rec.facts.get('mark'):", "    if False:", 'marks'),
    ("    if not mark or mark != rec.facts.get('mark'):", "    if mark != rec.facts.get('mark'):", 'marks'),
    ("os.pread(fd, 2 * LONGEST, 0)", "os.pread(fd, 1 << 16, 0)", 'long_record'),
    ("        if len(json.dumps(facts)) > LONGEST:", "        if False:", 'long_record'),
    ("os.O_RDWR | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=lane.state)\n        except FileNotFoundError", "os.O_RDWR | os.O_CLOEXEC, dir_fd=lane.state)\n        except FileNotFoundError", 'return_checks'),
    (" and WORD.match(word) else None", " else None", 'return_checks'),
    ("s.st_uid != os.getuid() or s.st_dev != os", "s.st_dev != os", 'not_our_folder'),
    ("s.st_uid != os.getuid() or s.st_dev != os.fstat(self.root.scratch).st_dev", "s.st_uid != os.getuid()", 'not_our_folder'),
    ("    if a.list is not None or a.left is not None:", "    if a.list or a.left:", 'roots'),
    ("        if rc:\n            with open(out", "        if False:\n            with open(out", 'prepares'),
    ("    if rc or bad:", "    if bad:", 'prepares'),
    ("    if rc or bad:", "    if rc:", 'prepares'),
    ("        if not R.NAME.match(name):", "        if False:", 'roots'),
    ("        if rec.facts['state'] == 'kept':    # from", "        if False:    # from", 'return_stopped'),
    (", 'going': 'left over: its return was stopped'}", ", 'going': 'kept'}", 'return_stopped'),
    ("            signal.signal(s, lambda s, _: None)", "            pass", 'return_stopped'),
    ("            if not all(isinstance(facts[k], str) for k in ('copy', 'commit', 'state')):", "            if None in (facts['copy'], facts['commit'], facts['state']):", 'odd_record'),
    ("            if signal.getsignal(s) != signal.SIG_IGN:\n                signal.signal(s, lambda s, _: setattr", "            if True:\n                signal.signal(s, lambda s, _: setattr", 'ignored_signals'),
    ("else 'stayed', why=why)", "else 'stayed')", 'odd_things'),
    ("            rc = 128 - rc if rc < 0 else rc", "            pass", 'codes'),
]


def one(name):
    b = Box()
    try:
        CASES[name](b)
        eq(snap(b.T + '/precious', True), b.precious, 'THE PRECIOUS TREE CHANGED')
        return None
    except Exception as x:
        return '%s\n%s' % (x, ''.join(traceback.format_tb(x.__traceback__)[-2:]))
    finally:
        b.close()


def main(args):
    if args[:1] == ['--fault']:
        Box.fault = FAULTS[int(args[1])]
        r = one(Box.fault[2])
        print((r or 'NOT CAUGHT').strip().splitlines()[0][:150])
        return 2 if r and 'the fault does not apply' in r else 0 if r else 1
    if len(args) == 1:
        r = one(args[0])
        print('%s: %s%s' % ('FAIL' if r else 'PASS', args[0], ': ' + r if r else ''))
        return 1 if r else 0

    def child(*a):
        try:
            p = subprocess.run([sys.executable, '-I', __file__, *a], capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            return 3, 'no answer in 120 s'
        return p.returncode, p.stdout + p.stderr
    bad, red = 0, set()
    with ThreadPoolExecutor(3) as ex:
        for n, (rc, out) in zip(CASES, ex.map(child, CASES)):
            print(out.strip() if rc in (0, 1) and out.strip() else 'FAIL: %s: rc=%d %s' % (n, rc, out))
            if rc:
                red.add(n)
        print('borrowtree.test: %d cases, %d failed' % (len(CASES), len(red)))
        for i, (rc, out) in enumerate(ex.map(lambda i: child('--fault', str(i)), range(len(FAULTS)))):
            f = FAULTS[i]
            ok = rc == 0 and f[2] not in red    # a case that is red by itself catches nothing
            bad += not ok
            print('%s: fault %d (%s: %s): %s' % ('PASS' if ok else 'FAIL', i, f[2], f[0].strip().splitlines()[0][:60], out.strip()[:160]))
        print('borrowtree.test: %d planted faults, %d caught' % (len(FAULTS), len(FAULTS) - bad))
    return 1 if bad or red else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

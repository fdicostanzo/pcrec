#!/usr/bin/env python3
"""scratchprune's self-test. Every case gets a fresh marked test root under the real scratch root, beside a `precious` tree
that is compared byte for byte after the case; the tool runs in this process, from a copy, with its clock moved forward.
Then the planted faults: one safety rule broken in the copy at a time, and the case named beside it must go red.

  scratchprune_cases.py            all cases, then all faults (4 processes)
  scratchprune_cases.py CASE..     these cases only
  scratchprune_cases.py --fault N  fault N only: exit 0 = its case is green without the fault and red with it
"""
import contextlib, fcntl, glob, gzip, importlib.util, io, json, os, pwd, re, shutil, signal, socket, stat, subprocess, sys, tempfile, time, types
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
SCRIPTS = os.path.dirname(HERE)
USER = pwd.getpwuid(os.getuid()).pw_name
REALROOT = '/var/tmp/pcrec-' + USER
H = 3600
sys.dont_write_bytecode = True


def load(path, name):
    spec = importlib.util.spec_from_loader(name, importlib.machinery.SourceFileLoader(name, path))
    m = sys.modules[name] = importlib.util.module_from_spec(spec)    # the worker processes ask by name
    spec.loader.exec_module(m)
    return m


wipe = load(HERE + '/wipe.py', 'wipe').wipe


def git(repo, *a, when=None, who='t@t'):
    env = dict(os.environ, GIT_CONFIG_GLOBAL='/dev/null', GIT_AUTHOR_NAME='n', GIT_COMMITTER_NAME='n', GIT_AUTHOR_EMAIL=who, GIT_COMMITTER_EMAIL=who)
    for k in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        env.pop(k, None)
    if when:
        env['GIT_COMMITTER_DATE'] = env['GIT_AUTHOR_DATE'] = '@%d +0000' % when
    return subprocess.run(['git', '-C', repo, *a], check=True, capture_output=True, text=True, env=env).stdout.strip()


def put(path, text='x\n'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(text)


def snap(top, times=False):
    """path -> (mode, content or link target, mtime, and with times: inode and ctime)"""
    out = {}
    for d, ds, fs in os.walk(top):
        for n in ['.'] + ds + fs:
            p = os.path.join(d, n)
            s = os.lstat(p)
            v = os.readlink(p) if stat.S_ISLNK(s.st_mode) else open(p, 'rb').read() if stat.S_ISREG(s.st_mode) and s.st_mode & 0o400 else ''
            out[os.path.relpath(p, top)] = (s.st_mode, v, s.st_mtime_ns if not stat.S_ISDIR(s.st_mode) or times else 0) + ((s.st_ino, s.st_ctime_ns) if times else ())
    return out


class Box:
    fault = None

    def __init__(self):
        os.makedirs(REALROOT + '/scratch', mode=0o700, exist_ok=True)
        self.T = tempfile.mkdtemp(prefix='sptest.', dir=REALROOT + '/scratch')
        self.base, self.repo, self.q = self.T + '/root', self.T + '/repo', self.T + '/q'
        self.S, self.tool = self.base + '/scratch', self.T + '/tool/scripts'
        os.makedirs(self.S)
        os.makedirs(self.q + '/pending')
        os.makedirs(self.q + '/running')
        self.myq = self.repo + '/worktrees/.boxqueue'
        put(self.base + '/.pcrec-scratch-root', self.base + '\n' + self.repo + '\n')
        for n in ('f', 'd/g', 'd/e/h'):
            put(self.T + '/precious/' + n, 'precious ' + n)
        os.symlink('d', self.T + '/precious/l')
        self.precious = snap(self.T + '/precious', True)
        os.makedirs(self.tool)
        for n in ('scratchprune', 'saferemove.py', 'wtprune', 'lanecheck'):
            t = open(SCRIPTS + '/' + n).read()
            if self.fault and self.fault[0] == n:
                assert t.count(self.fault[1]) == 1, 'the fault does not apply: %r occurs %d times' % (self.fault[1], t.count(self.fault[1]))
                t = t.replace(self.fault[1], self.fault[2])
            put(self.tool + '/' + n, t)
        self.keepfile = self.T + '/tool/docs/dev/cleanup/scratch_keep.txt'
        put(self.keepfile, '# names\nzqkeep the owner wants it\n')
        self.procs = []
        r = self.repo
        os.mkdir(r)
        git(r, 'init', '-q', '-b', 'main')
        os.makedirs(self.myq + '/pending')
        put(r + '/.gitignore', 'worktrees/\n')
        put(r + '/docs/dev/reviews/INDEX.md', '- 2026-01-01 r0 none (code): text\n')
        put(r + '/docs/dev/lanes/zqold_report.md')
        self.commit('init', when=int(time.time()) - 1000 * H)

    def commit(self, msg, when=None):
        """Dated an hour ahead, unless told: what a case writes afterwards is still older than the merge or the report."""
        git(self.repo, 'add', '-A')
        git(self.repo, 'commit', '-qm', msg, when=when or int(time.time()) + H)

    def merge(self, name, when=None):
        git(self.repo, 'merge', '-q', '--no-ff', '-m', 'm', 'lane/' + name, when=when or int(time.time()) + H)

    def lane(self, name, merged=True, when=None):
        git(self.repo, 'checkout', '-q', '-b', 'lane/' + name)
        put(self.repo + '/f_' + name)
        self.commit(name, when)
        git(self.repo, 'checkout', '-q', 'main')
        if merged:
            self.merge(name, when)

    def review(self, r, topic, indexed=True, when=None):
        put(self.repo + '/docs/dev/reviews/2026-12-23-%s-%s.md' % (r, topic))
        with open(self.repo + '/docs/dev/reviews/INDEX.md', 'a') as f:
            f.write('- 2026-12-23 %s %s (code): text\n' % (r, topic if indexed else 'other'))
        self.commit(topic, when)

    def folder(self, name, *files):
        for f in files or ('a/b/f', 'g'):
            put('%s/%s/%s' % (self.S, name, f), 'content of ' + f)
        return self.S + '/' + name

    def spawn(self, *a, **k):
        self.procs.append(subprocess.Popen(a, **k))

    def run(self, *args, shift=5 * H, at=None, hook=None, env=None):
        """The tool, in this process, its clock `shift` ahead or standing still `at` a moment. hook(module) runs once it is
        loaded. Returns the exit code; the text is in self.out."""
        old = dict(os.environ)
        os.environ.update(PCREC_TMPDIR=self.base, PCREC_BOXQUEUE_DIR=self.q)
        os.environ.update(env or {})
        m, out, argv = load(self.tool + '/scratchprune', 'sp'), io.StringIO(), sys.argv
        m.now = lambda: at or time.time() + shift
        keep, opened = [(mod, dict(vars(mod))) for mod in (os,)], m.R.open_root

        def guard(path):    # whatever a case or a fault does, the tool never comes to a root that is not a test's
            if not path.startswith(self.T) and 'sptest_outside' not in path:
                raise RuntimeError('THE TOOL WENT FOR %r' % path)
            return opened(path)
        m.R.open_root = guard
        if hook:
            hook(m)
        sys.argv = ['scratchprune', *args] + (['-C', self.repo] if '-C' not in args else [])
        so, fds = sys.stdout, {f for f in os.listdir('/proc/self/fd') if os.path.lexists('/proc/self/fd/' + f)}
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                try:
                    rc = m.main()
                except m.Refused as x:
                    rc = 2
                    print('refused: %s' % x)
                except SystemExit as x:
                    rc = x.code
        finally:
            sys.argv, sys.stdout = argv, so
            for mod, d in keep:
                vars(mod).update(d)
            for fd in set(os.listdir('/proc/self/fd')) - fds:    # what the end of the process would close: the lock
                with contextlib.suppress(OSError):
                    os.close(int(fd))
            os.environ.clear()
            os.environ.update(old)
        self.out = out.getvalue()
        return rc

    def verdict(self, name):
        m = re.search(r'^(KEEP|REMOVE|HELD) +(?:scratch/)?%s +(?:at least )?[\d.]+ [GM]B +(.*)$' % re.escape(name), self.out, re.M)
        return m and (m[1], m[2])

    def held(self):
        return glob.glob(self.base + '/.scratchprune/runs/*/held/*')

    def runname(self):
        r = os.listdir(self.base + '/.scratchprune/runs')
        assert len(r) == 1, r
        return r[0]

    def close(self):
        for p in self.procs:
            p.kill()
            p.wait()
        wipe(self.T)


CASES = {}


def case(f):
    CASES[f.__name__] = f
    return f


def until(what):
    """A process a case starts is where the case wants it: seen, not slept for."""
    for _ in range(400):
        with contextlib.suppress(OSError):
            if what():
                return
        time.sleep(0.05)
    assert 0, 'the test\'s own process never came to its place'


def eq(got, want, what=''):
    assert got == want, '%s: got %r, want %r' % (what, got, want)


def has(b, name, verdict, why):
    v = b.verdict(name)
    assert v and v[0] == verdict and why in v[1], '%s: got %r, want %s ... %s ...\n%s' % (name, v, verdict, why, b.out)


# ---------------------------------------------------------------- what is finished

@case
def table_lanes(b):
    b.lane('zqmerged')
    b.lane('zqm', merged=False)    # a prefix of a merged one
    b.lane('zqkeep')
    b.lane('zqwt')
    os.makedirs(b.repo + '/worktrees/zqwt')
    put(b.repo + '/docs/dev/lanes/zqgone_report.md')
    put(b.repo + '/docs/dev/lanes/zqdeliver_deliver.txt')
    b.commit('reports')
    git(b.repo, 'branch', 'lane/zqnew')
    for n in 'zqmerged zqm zqkeep zqwt zqgone zqdeliver zqnew zqlost'.split():
        b.folder(n)
    put(b.S + '/zqfile')
    os.symlink(b.T + '/precious', b.S + '/zqlink')
    before = snap(b.base, True)
    eq(b.run(), 0)
    has(b, 'zqmerged', 'REMOVE', 'lane merged')
    has(b, 'zqgone', 'REMOVE', 'branch gone, report on main')
    has(b, 'zqm', 'KEEP', 'not merged')
    has(b, 'zqkeep', 'KEEP', 'the owner wants it')
    has(b, 'zqwt', 'KEEP', 'worktree is still there')
    has(b, 'zqdeliver', 'KEEP', 'no lane')
    has(b, 'zqnew', 'KEEP', 'no commit of its own')
    has(b, 'zqlost', 'KEEP', 'no lane')
    has(b, 'zqfile', 'KEEP', 'not a folder')
    has(b, 'zqlink', 'KEEP', 'not a folder')
    assert 'Next: scripts/scratchprune --apply\n' in b.out, b.out
    eq(snap(b.base, True), before, 'a dry run changes nothing')
    b.run(shift=0)
    has(b, 'zqmerged', 'KEEP', 'changed in the last 120 minutes')


@case
def table_reviews(b):
    b.review('r1', 'zqrev')
    b.review('r2', 'zqcode-code')
    b.review('r3', 'zqfoo-design')
    b.review('r4', 'zqbarx')
    b.review('r5', 'zqnoidx', indexed=False)
    b.review('r6', 'zqlate', when=int(time.time()) - H)
    for n in 'zqrev zqcode zqcode-code zqfoo zqfoo-design zqbar zqnoidx zqlate zqnone'.split():
        b.folder('crit-' + n)
    b.run()
    has(b, 'crit-zqrev', 'REMOVE', 'review r1 filed')
    has(b, 'crit-zqcode-code', 'REMOVE', 'review r2 filed')
    has(b, 'crit-zqcode', 'KEEP', 'no filed review')    # a round of its own: another round's review says nothing about it
    has(b, 'crit-zqfoo-design', 'REMOVE', 'review r3 filed')
    has(b, 'crit-zqfoo', 'KEEP', 'no filed review')
    has(b, 'crit-zqbar', 'KEEP', 'no filed review')
    has(b, 'crit-zqnoidx', 'KEEP', 'no filed review')
    has(b, 'crit-zqlate', 'KEEP', 'changed after its review')
    has(b, 'crit-zqnone', 'KEEP', 'no filed review')
    # the lane a review names as its subject counts, whatever the review is called
    b.lane('zqreal', merged=False)
    for i, (n, text) in enumerate((('zqtopic', '# x\n\n**Subject.** 82bae9675 on\nbranch `lane/zqreal`, BASE 1\n'), ('zqfar', 'SUBJECT 1\n\n\n\nnot lane/zqreal\n'))):
        put(b.repo + '/docs/dev/reviews/2026-12-23-r8%d-%s.md' % (i, n), text)
        with open(b.repo + '/docs/dev/reviews/INDEX.md', 'a') as f:
            f.write('- r8%d %s\n' % (i, n))
        b.folder('crit-' + n)
    b.commit('two')
    b.run()
    has(b, 'crit-zqtopic', 'KEEP', 'the lane it reviewed: its branch is not merged')
    has(b, 'crit-zqfar', 'REMOVE', 'review r81 filed')
    b.review('r7', 'zqmoved', when=int(time.time()) - 30 * 24 * H)
    b.folder('crit-zqmoved', 'round2/x')
    git(b.repo, 'mv', 'docs/dev/reviews/2026-12-23-r7-zqmoved.md', 'docs/dev/reviews/2026-12-24-r7-zqmoved.md')
    b.commit('moved')
    b.run()
    has(b, 'crit-zqmoved', 'KEEP', 'changed after its review')    # a file that moved is not newly filed


@case
def table_open(b):
    """A review whose fixes are open, a kit lane, and what the brief or a lane file of a standing worktree names."""
    b.lane('zqfix', merged=False)
    b.lane('zqwt')
    b.lane('zqkit')
    b.lane('memfn-zqkit', merged=False)
    b.lane('zqnamed')
    b.lane('zqbrief')
    b.lane('zqfree')
    b.lane('zqodd-code', merged=False)
    for i, n in enumerate(('zqfix', 'zqfix-code', 'zqodd-code', 'zqwt', 'zqpath')):
        b.review('r%d' % (i + 1), n)
        b.folder('crit-' + n)
    for n in ('zqkit', 'zqnamed', 'zqbrief', 'zqfree'):
        b.folder(n)
    os.makedirs(b.repo + '/worktrees/zqwt')
    other = b.repo + '/worktrees/zqother'
    git(b.repo, 'worktree', 'add', '-q', '-b', 'lane/zqother', other)
    put(other + '/docs/dev/lanes/zqsecond_deliver.txt', 'uses scratch/zqnamed/kit and %s/crit-zqpath/a\n' % b.S)
    put(other + '/docs/dev/lanes/zqold_report.md', 'an old report, on main too: scratch/zqfree\n')
    put(b.repo + '/worktrees/.mgr/zqsecond_brief.txt', 'write only in worktrees/zqother; read scratch/zqbrief/x\n')
    put(b.repo + '/worktrees/.mgr/zqthird_brief.txt', 'write only in worktrees/zqotherx; read scratch/zqfree/x\n')
    b.run()
    for n in ('crit-zqfix', 'crit-zqfix-code', 'crit-zqodd-code'):
        has(b, n, 'KEEP', 'the lane it reviewed: its branch is not merged')
    has(b, 'crit-zqwt', 'KEEP', 'the lane it reviewed: its worktree is still there')
    has(b, 'zqkit', 'KEEP', 'its branch is not merged')
    for n in ('zqnamed', 'crit-zqpath', 'zqbrief'):
        has(b, n, 'KEEP', 'the brief or a lane file of worktrees/zqother names it')
    has(b, 'zqfree', 'REMOVE', 'lane merged')
    b.merge('zqfix')
    b.merge('memfn-zqkit')
    os.rmdir(b.repo + '/worktrees/zqwt')
    git(b.repo, 'worktree', 'remove', '--force', other)
    b.run()
    for n in ('crit-zqfix', 'crit-zqfix-code', 'crit-zqwt', 'crit-zqpath', 'zqkit', 'zqnamed', 'zqbrief', 'zqfree'):
        has(b, n, 'REMOVE', '')    # each blocker lifted: the same folder passes


@case
def table_reused(b):
    """A folder that changed after the work of its name ended belongs to a second life of the name."""
    old = int(time.time()) - 40 * 24 * H
    b.lane('zqsum', when=old)
    put(b.repo + '/docs/dev/lanes/zqbar_report.md')
    b.commit('report', when=old)
    b.folder('zqsum')
    b.folder('zqbar')
    b.run()
    has(b, 'zqsum', 'KEEP', 'changed after its lane was merged')
    has(b, 'zqbar', 'KEEP', 'changed after its report was filed')
    # what an undo brought back is not taken again by the next plain run
    b.folder('zqback')
    time.sleep(1.1)
    b.lane('zqback', when=int(time.time()))
    eq(b.run('--apply'), 0, b.out)
    has(b, 'zqback', 'HELD', 'lane merged')
    time.sleep(1.1)
    eq(b.run('--undo', b.runname()), 0, b.out)
    b.run()
    has(b, 'zqback', 'KEEP', 'changed after its lane was merged')



@case
def table_in_use(b):
    names = 'zqcwd zqopen zqexe zqcmd zqcglob zqqueue zqrun zqglob zqmine zqinc'.split()
    for n in names:
        b.lane(n)
        b.folder(n)
    shutil.copy(shutil.which('sleep'), b.S + '/zqexe/prog')    # uutils: one binary, it asks its name
    shutil.copy(shutil.which('bash'), b.S + '/zqexe/prog')
    null = subprocess.DEVNULL
    r, w = os.pipe()
    b.spawn('sleep', '60', cwd=b.S + '/zqcwd/a')
    b.spawn('sleep', '60', stdin=open(b.S + '/zqopen/g'), stdout=null)
    b.spawn('bash', '-c', 'exec -a other "$0" -c "read x"', b.S + '/zqexe/prog', stdin=r, cwd='/')
    b.spawn('bash', '-c', 'read x', 'x', '--log=../zqcmd/log', stdin=r, cwd='/')
    put(b.q + '/pending/100-main-a', 'S=$PCREC_TMPDIR/scratch\ncat $S/zqqueue/x; ls scratch/zqgl*\n')
    put(b.q + '/running/200-kit-b/job', 'cd /var/tmp/x/scratch/zqrun\n')
    put(b.myq + '/pending/300-main-c', 'ls scratch/zqmine\n')    # the variable names another queue: this one counts too
    put(b.q + '/.incoming/400-main-d', 'ls scratch/zqinc\n')
    b.spawn('bash', '-c', 'read x # ls scratch/zqcg*', stdin=r, cwd='/')
    until(lambda: os.readlink('/proc/%d/exe' % b.procs[2].pid).endswith('/zqexe/prog'))
    b.run()
    for n in ('zqcwd', 'zqopen', 'zqexe'):
        has(b, n, 'KEEP', 'in use by a process')
    for n in ('zqcmd', 'zqcglob'):
        has(b, n, 'KEEP', 'a process names it')
    for n in ('zqqueue', 'zqrun', 'zqglob', 'zqmine', 'zqinc'):
        has(b, n, 'KEEP', 'queued or running job')
    for p in b.procs:
        p.kill()
        p.wait()
    b.procs = []
    os.close(w)
    os.close(r)
    os.unlink(b.q + '/pending/100-main-a')
    os.unlink(b.q + '/running/200-kit-b/job')
    os.unlink(b.myq + '/pending/300-main-c')
    os.unlink(b.q + '/.incoming/400-main-d')
    b.run()
    for n in names:
        has(b, n, 'REMOVE', 'lane merged')    # each blocker lifted: the same folder passes


@case
def table_contents(b):
    names = 'zqsock zqfifo zqro zq000 zq311 zqown zqdang zqtest zqptr zqreg zqdeadptr'.split()
    for n in names:
        b.lane(n)
        b.folder(n)
    with contextlib.closing(socket.socket(socket.AF_UNIX)) as s:
        d = os.open(b.S + '/zqsock/a', os.O_RDONLY)
        s.bind('/proc/self/fd/%d/s' % d)
        os.close(d)
    os.mkfifo(b.S + '/zqfifo/p')
    for n, m in (('zqro', 0o555), ('zq000', 0), ('zq311', 0o311)):
        os.chmod(b.S + '/' + n + '/a', m)
    for n, who in (('zqown', 'me@example.com'), ('zqdang', 'me@example.com'), ('zqtest', 't@t')):
        r = b.S + '/' + n + '/a/r'
        os.mkdir(r)
        git(r, 'init', '-q')
        git(r, 'commit', '-q', '--allow-empty', '-m', 'x', who=who)
    r = b.S + '/zqdang/a/r'    # the real author's commit is reachable from nothing
    c = git(r, 'commit-tree', '-m', 'y', git(r, 'write-tree'))
    git(r, 'update-ref', git(r, 'symbolic-ref', 'HEAD'), c)
    wipe(r + '/.git/logs')
    o = b.T + '/other'
    os.mkdir(o)
    git(o, 'init', '-q')
    git(o, 'commit', '-q', '--allow-empty', '-m', 'x')
    git(o, 'worktree', 'add', '-q', b.S + '/zqptr/a/wt')
    git(b.repo, 'worktree', 'add', '-q', '--detach', b.S + '/zqreg/a/wt')
    os.unlink(b.S + '/zqreg/a/wt/.git')
    put(b.S + '/zqdeadptr/a/.git', 'gitdir: %s/gone\n' % b.T)
    b.run()
    for n in ('zqsock', 'zqfifo'):
        has(b, n, 'KEEP', 'a socket, fifo or device')
    for n in ('zqro', 'zq000', 'zq311'):
        has(b, n, 'KEEP', 'a directory we may not')
    for n in ('zqown', 'zqdang'):
        has(b, n, 'KEEP', 'a repository that no test made')
    has(b, 'zqptr', 'KEEP', "another repository's worktree")
    has(b, 'zqreg', 'KEEP', 'a git worktree is in it')
    has(b, 'zqtest', 'REMOVE', 'lane merged')
    has(b, 'zqdeadptr', 'REMOVE', 'lane merged')
    b.run('--apply')
    eq([stat.S_IMODE(os.stat(b.S + '/' + n + '/a').st_mode) for n in ('zqro', 'zq000', 'zq311')], [0o555, 0, 0o311], 'modes')


@case
def cannot_look(b):
    b.lane('zqa')
    b.folder('zqa')
    b.run()
    has(b, 'zqa', 'REMOVE', '')

    def proc(answer):
        def hook(m):
            real = os.listdir
            m.os.listdir = lambda p='.': answer() if p == '/proc' else real(p)
        return hook

    def deny():
        raise PermissionError(13, 'no')

    def many(m):
        real = os.readlink
        def rl(p, **k):
            if isinstance(p, str) and p.startswith('/proc/') and '/fd/' in p:
                raise OSError(24, 'Too many open files')
            return real(p, **k)
        m.os.readlink = rl
    b.run(hook=proc(deny))
    has(b, 'zqa', 'KEEP', 'everything is kept')
    b.run(hook=proc(lambda: []))
    has(b, 'zqa', 'KEEP', 'the process list cannot be read')
    b.run(hook=many)
    has(b, 'zqa', 'KEEP', 'everything is kept')
    os.mkdir(b.T + '/bin')
    for body in ('exit 1', 'echo warning >&2; exec %s "$@"' % shutil.which('git'), 'exit 0'):
        put(b.T + '/bin/git', '#!/bin/sh\n' + body + '\n')
        os.chmod(b.T + '/bin/git', 0o755)
        b.run(env={'PATH': b.T + '/bin:' + os.environ['PATH']})
        assert 'everything is kept' in b.verdict('zqa')[1], (body, b.out)
    eq(b.run('-C', b.T + '/precious'), 2, 'not the repository of the marker')
    b.run(env={'PCREC_BOXQUEUE_DIR': b.T + '/noqueue'})
    has(b, 'zqa', 'KEEP', 'everything is kept')
    put(b.q + '/pending/1-x-y')
    os.chmod(b.q + '/pending/1-x-y', 0)
    b.run()
    has(b, 'zqa', 'KEEP', 'everything is kept')
    os.unlink(b.q + '/pending/1-x-y')
    b.run()
    has(b, 'zqa', 'REMOVE', '')

    def scan_fails(m):
        real = os.scandir

        def scandir(p):
            if isinstance(p, int):
                raise OSError(5, 'io')
            return real(p)
        m.os.scandir = scandir

    def look_fails(m):
        def look(*a, **k):
            raise OSError(5, 'io')
        m.look = look
    b.run(hook=scan_fails)
    has(b, 'zqa', 'KEEP', 'io')
    b.run(hook=look_fails)
    has(b, 'zqa', 'KEEP', 'could not be looked at')
    os.unlink(b.keepfile)
    b.run()
    has(b, 'zqa', 'KEEP', 'everything is kept')


@case
def cited(b):
    for n in ('zqa', 'zqb'):
        b.lane(n)
    a = b.folder('zqa', 'keep.txt', 'x/keep2.txt', 'x/go', 'x/y/go', 'dir/in/f', 'dir2/f', 'logs/r1.log', 'logs/r2.log', 'logs/r.txt', 'go/f', 'jobs/f', 'p/pair_A.pkl', 'p/x_07.log', 'p/pair.txt')
    os.symlink('../go/f', a + '/x/ln')
    b.folder('zqb', 'f')
    put(b.S + '/zqfile.log')
    put(b.repo + '/docs/x.md', 'see scratch/zqa/keep.txt, `$PCREC_TMPDIR/scratch/zqa/x/keep2.txt:12`. And\n(/var/tmp/pcrec-%s/scratch/zqa/dir/)\n'
        'scratch/zqa/logs/{r1,r2}.log scratch/<lane>/jobs scratch/zqb/ scratch/zqa/x/ln scratch/zqfile.log scratch/zqb/none\n' % USER)
    put(b.repo + '/docs/x.py', "open('scratch/zqa/p/pair_%s.pkl' % n)\n\n\n\nopen('scratch/zqa/p/x_%02d.log' % i)\n")
    # the root's own name is `root` here
    put(b.repo + '/docs/y.md', 'root/scratch/zqa/dir2/f')
    b.commit('docs')
    ino = os.stat(a + '/keep.txt').st_ino
    b.run('--apply')
    has(b, 'zqa', 'HELD', 'what documents name stays')
    has(b, 'zqb', 'HELD', 'lane merged')
    eq(sorted(os.path.relpath(p, a) for p in glob.glob(a + '/**', recursive=True) if not os.path.isdir(p)),
       ['dir/in/f', 'dir2/f', 'go/f', 'keep.txt', 'logs/r1.log', 'logs/r2.log', 'p/pair_A.pkl', 'p/x_07.log', 'x/keep2.txt', 'x/ln'])
    eq(os.stat(a + '/keep.txt').st_ino, ino)
    b.run()
    has(b, 'zqa', 'KEEP', 'only what committed documents name')
    put(b.base + '/zqloose.log')
    put(b.repo + '/docs/z.md', 'see $PCREC_TMPDIR/zqloose.log\n')
    b.commit('docs')
    b.run('--age', '3', '--apply', shift=100 * H)
    assert os.path.exists(b.base + '/zqloose.log'), 'the age rule took a cited file of the root'
    assert os.path.exists(b.S + '/zqfile.log') and os.path.exists(a + '/keep.txt'), 'the age rule took a cited file'


@case
def cited_beside(b):
    """Reports write `scratch/x/ (gen.py, kit/run.sh)`: the files named beside the folder stay too."""
    b.lane('zqa')
    b.lane('zqb')
    a = b.folder('zqa', 'gen.py', 'ident.sh', 'kit/run.sh', 'kit/edge.sh', 'kit/other.sh', 'p/d.c', 'far.py', 'go', 'out/r1.log')
    b.folder('zqb', 'gen.py')
    put(b.repo + '/docs/dev/lanes/zqa_report.md', '* Scratch, with the generators: `/x/root/scratch/zqa/` (gen.py, ident.sh:12;\n  `kit/run.sh`, a * sign and /etc/go), then\n'
        '  p/d.c.\n  far.py is too far, see scratch/zqb/none\n\n\nand scratch/zqa/kit/run.sh, edge.sh, ./out/r*.log\n')
    put(b.repo + '/docs/other.md', 'gen.py of nothing\n')
    b.commit('docs')
    b.run('--apply')
    has(b, 'zqa', 'HELD', 'what documents name stays')
    has(b, 'zqb', 'HELD', 'lane merged')
    eq(sorted(os.path.relpath(p, a) for p in glob.glob(a + '/**', recursive=True) if not os.path.isdir(p)),
       ['gen.py', 'ident.sh', 'kit/edge.sh', 'kit/run.sh', 'out/r1.log', 'p/d.c'])


@case
def keep_lists(b):
    """A name on the list beside the tool, in the main checkout or on main is kept, by both rules."""
    at = b.repo + '/docs/dev/cleanup/scratch_keep.txt'
    for n in ('zqkeep', 'zqmain', 'zqtree', 'zqgo'):
        b.lane(n)
        b.folder(n)
    put(at, 'zqmain on main')    # and no newline at its end
    b.commit('keep')
    put(at, 'zqtree not committed yet\n')
    b.run()
    for n, v in (('zqkeep', 'KEEP'), ('zqmain', 'KEEP'), ('zqtree', 'KEEP'), ('zqgo', 'REMOVE')):
        has(b, n, v, '')
    b.run('--age', '3', '--apply', shift=100 * H)
    eq(sorted(os.listdir(b.S)), ['zqkeep', 'zqmain', 'zqtree'])


@case
def keep_spelled(b):
    """The name as the tool prints it or as a shell completes it is the name; any other line keeps everything and is named."""
    good = ['%s', 'scratch/%s why', '%s/ why', './scratch/%s/', '  %s\twhy']
    names = ['zqs%d' % i for i in range(len(good))]
    for n in names + ['zqgo']:
        b.lane(n)
        b.folder(n)
    put(b.S + '/mgr/zqnote')
    text = '# names\n  # more\n' + ''.join(g % n + '\n' for g, n in zip(good, names))
    put(b.keepfile, text + 'scratch/mgr/zqnote\n')
    b.run(shift=100 * H)
    for n in names + ['mgr/zqnote']:
        assert 'on the keep list' in b.out.split('scratch/%s ' % n)[1].splitlines()[0] if n in names else 'scratch/mgr/zqnote' not in b.out, b.out
    has(b, 'zqgo', 'REMOVE', '')
    for odd in ('zqgo/a why', 'zqgo: why', 'zqgo, why', 'zqg*', '`zqgo` why', '/x/scratch/zqgo', '- zqgo', 'zqgo.', '"zqgo"'):
        put(b.keepfile, text + odd + '\n')
        b.run()
        has(b, 'zqgo', 'KEEP', 'everything is kept: the keep list has a line that does not start with a plain name: ' + ascii(odd))
    put(b.keepfile, 'mgr\n')
    b.run('--apply', shift=100 * H)
    eq(os.listdir(b.S), ['mgr'])
    eq(os.listdir(b.S + '/mgr'), ['zqnote'], 'the name of a folder above it')


@case
def mgr_by_age(b):
    """The age rule never takes scratch/mgr: kept notes are in it. The plain run takes its old children, one by one."""
    put(b.S + '/mgr/zqkeep', 'a note')
    put(b.S + '/mgr/zqold')
    put(b.S + '/zqold2')

    def nomgr(m):    # some process on the box may well say `mgr`
        real = m.named
        m.named = lambda text: (real(text)[0] - {'mgr'}, real(text)[1])
    eq(b.run('--age', '3', '--apply', shift=80 * H, hook=nomgr), 0, b.out)
    eq(os.listdir(b.S), ['mgr'])
    eq(sorted(os.listdir(b.S + '/mgr')), ['zqkeep', 'zqold'])
    b.run('--apply', shift=80 * H)
    eq(os.listdir(b.S + '/mgr'), ['zqkeep'])


# ---------------------------------------------------------------- the stages

@case
def kept_while_held(b):
    """Every protection of the first list is asked again before the deletion: what came meanwhile keeps the folder, with --now too."""
    why = {'zqkeepit': 'on the keep list', 'zqfile': 'a committed document names', 'zqwild': 'a committed document names', 'zqnear': 'a committed document names',
           'zqbrief': 'the brief or a lane file of worktrees/zqother names it', 'zqjob': 'a queued or running job names it', 'zqcmd': 'a process names it',
           'zqstands': 'its worktree is still there', 'zqopen': 'its branch is not merged', 'zqreg': 'a git worktree is in it', 'zqcwd': 'in use by a process'}
    for n in [*why, 'zqgo']:
        b.lane(n)
        b.folder(n)
    put(b.base + '/zqloose.log')
    b.run('--apply')
    b.run('--age', '3', '--apply', shift=80 * H)
    eq(len(b.held()), 13, b.out)
    before = snap(b.base + '/.scratchprune/runs')
    with open(b.keepfile, 'a') as f:
        f.write('scratch/zqkeepit I want this\n')
    other = b.repo + '/worktrees/zqother'
    git(b.repo, 'worktree', 'add', '-q', '-b', 'lane/zqother', other)
    put(other + '/docs/dev/lanes/zqother_notes.md', 'see zqbrief\n')
    put(b.q + '/pending/1-a-b', 'cat scratch/zqjob/g\n')
    os.makedirs(b.repo + '/worktrees/zqstands')
    git(b.repo, 'checkout', '-q', 'lane/zqopen')
    put(b.repo + '/more')
    b.commit('more')
    git(b.repo, 'checkout', '-q', 'main')
    put(b.repo + '/docs/x.md', 'scratch/zqfile/a/b/f\n\n\nscratch/zqwild/*/b/?\n\n\nin scratch/zqnear/\n(`g`)\n\n\nscratch/zqgo/ is no file\n\n\nscratch/zqgo/none root/zqloose.log\n')
    b.commit('docs')
    git(b.repo, 'worktree', 'add', '-q', '--detach', b.S + '/zqreg')
    os.mkdir(b.S + '/zqcwd')
    b.spawn('sleep', '60', cwd=b.S + '/zqcwd')
    r, w = os.pipe()
    b.spawn('bash', '-c', 'read x # scratch/zqcmd/g', stdin=r, cwd='/')
    until(lambda: b'zqcmd' in open('/proc/%d/cmdline' % b.procs[-1].pid, 'rb').read())
    runs = sorted(os.listdir(b.base + '/.scratchprune/runs'))
    for a in (['--purge', runs[1]], ['--purge', runs[1], '--now']):
        eq(b.run(*a, shift=200 * H), 1, b.out)
        for n, x in why.items():
            assert re.search(r"^STAYS   'scratch/%s': %s" % (n, re.escape(x)), b.out, re.M), (n, x, b.out)
        now = snap(b.base + '/.scratchprune/runs')
        gone = {k for k in before if k not in now}
        eq(len(b.held()), 12, b.out)
        eq({k: v for k, v in before.items() if k in now}, now)
        assert len({k.split('/')[2] for k in gone}) == 1, gone    # zqgo alone
    eq(b.run('--age', '3', '--apply', shift=200 * H), 1, b.out)
    assert "STAYS   'zqloose.log': a committed document names" in b.out, b.out
    os.close(w)
    os.close(r)


@case
def split_is_whole(b):
    """A folder that went in parts stays or goes as one: one part in use, or changed, keeps the others."""
    for n in ('zqa', 'zqb', 'zqc'):
        b.lane(n)
        b.folder(n, 'cited.txt', 'run/out', 'data/in', 'zlast/f')
    put(b.repo + '/docs/x.md', ''.join('scratch/%s/cited.txt\n\n\n' % n for n in ('zqa', 'zqb', 'zqc')))
    b.commit('cite')
    b.run('--apply')
    eq(len(b.held()), 9)
    part = {(os.path.basename(p)[3], os.listdir(p)[0]): p for p in b.held()}
    b.spawn('sleep', '60', cwd=part['0', 'f'])
    until(lambda: os.readlink('/proc/%d/cwd' % b.procs[-1].pid) == part['0', 'f'])
    with open(part['1', 'out'], 'a') if os.path.isfile(part['1', 'out']) else open(part['1', 'out'] + '/out', 'a') as f:
        f.write('more')
    before = {k: snap(p) for k, p in part.items() if k[0] != '2'}
    eq(b.run('--purge', shift=30 * H), 1, b.out)
    eq({k: snap(p) for k, p in part.items() if k[0] != '2'}, before)
    eq(len(b.held()), 6, b.out)


def links(b, name):
    p = b.T + '/precious'
    d = b.folder(name)
    for at in (d, d + '/a', d + '/a/b'):
        os.symlink(p, at + '/ldir')
        os.symlink(p + '/f', at + '/lfile')
        os.symlink('../../../../precious/d', at + '/lrel')
        os.symlink('/nowhere', at + '/ldead')
    return d


@case
def stages(b):
    b.lane('zqa')
    b.lane('zqb')
    d = links(b, 'zqa')
    for n in ('two words', 'new\nline', '-rf', '*', '..x', '\udcff\udcfe', 'q"\'\\'):
        put(d + '/a/' + n)
        os.mkdir(d + '/' + n)
        put(d + '/' + n + '/f')
    b.folder('zqb')
    before = snap(b.S)
    eq(b.run('--apply'), 0, b.out)
    has(b, 'zqa', 'HELD', 'lane merged')
    eq(os.listdir(b.S), [], 'both are away')
    run = b.runname()
    for h, words in ((0, 'delete in 24.0 h'), (23, 'delete in 1.0 h'), (25, 'delete due')):    # scripts/gestalt reads them
        eq(b.run('--runs', shift=h * H), 0)
        assert any(l.startswith(run) and l.endswith('  ' + words) for l in b.out.splitlines()), (h, words, b.out)
    eq(b.run('--undo', run), 0, b.out)
    eq(snap(b.S), before, 'undo gives everything back')
    eq(os.listdir(b.base + '/.scratchprune/runs'), [], 'an undone run is over')
    b.run('--apply')
    run = b.runname()
    held = snap(b.base + '/.scratchprune/runs')
    for a in (('--purge',), ('--purge', run)):
        b.run(*a, shift=23 * H)
        eq(snap(b.base + '/.scratchprune/runs'), held, 'nothing goes before 24 h')
    b.folder('zqb')
    b.run('--apply', shift=23 * H)
    assert len(b.held()) == 3, b.held()
    b.folder('zqb')
    eq(b.run('--apply', shift=25 * H), 0, b.out)    # a later run deletes what was held 24 h, then holds its own
    eq(len(b.held()), 1, 'the old ones are gone')
    eq(b.run('--purge', b.runname(), '--now'), 0, b.out)
    eq(b.held(), [])
    eq(os.listdir(b.base + '/.scratchprune/runs'), [])
    log = open(b.base + '/.scratchprune/audit.log').read()
    for w in ('hold', 'undo', 'purge', 'purged', 'run over'):
        assert ' %s ' % w in log, w
    eq(b.run('--undo', run), 2, 'no such run')


@case
def runs_by_name(b):
    """--undo and --purge take the run that is named, and --now only with a name."""
    for n in ('zqa', 'zqb', 'zqc'):
        b.lane(n)
        b.folder(n)
        b.run('--apply')
    runs = sorted(os.listdir(b.base + '/.scratchprune/runs'))
    for a in (['--purge', '--now'], ['--undo', runs[0], '--purge', runs[0], '--now'], ['--purge', 'none', '--now']):
        eq(b.run(*a), 2, a)
        eq(sorted(os.listdir(b.base + '/.scratchprune/runs')), runs, a)
    eq(b.run('--purge', runs[1], '--now'), 0, b.out)
    eq(sorted(os.listdir(b.base + '/.scratchprune/runs')), [runs[0], runs[2]])
    eq(b.run('--undo', runs[2]), 0, b.out)
    eq(os.listdir(b.S), ['zqc'])
    # held since the latest change of the run, not the first
    d = b.base + '/.scratchprune/runs/' + runs[0]
    time.sleep(1.1)
    os.mkdir(d + '/x')
    os.rmdir(d + '/x')
    b.run('--purge', runs[0], at=os.stat(d).st_ctime + 24 * H - 0.5)
    eq(len(b.held()), 1, b.out)


@case
def changed_before_hold(b):
    """Between the scan and the act: whatever changed keeps its whole folder, and nothing new is lost."""
    p = b.T + '/precious'

    def swap_top(d):
        os.rename(d, b.T + '/aside')
        os.symlink(p, d)

    def swap_sub(d):
        os.rename(d + '/a', b.T + '/aside2')
        os.symlink(p, d + '/a')

    def add(d):
        put(d + '/a/b/new', 'new')

    def change(d):
        s = os.stat(d + '/g')
        put(d + '/g', 'CONTENT OF g'.ljust(s.st_size)[:s.st_size])
        os.utime(d + '/g', ns=(s.st_atime_ns, s.st_mtime_ns))

    def replace(d):
        put(d + '/new', 'content of g')
        os.rename(d + '/new', d + '/g')

    def busy(d):
        b.spawn('sleep', '60', cwd=d)

    def job(d):
        put(b.q + '/pending/1-a-b', 'cat %s/x' % d)
    acts = [swap_top, swap_sub, add, change, replace, busy, job]
    for i in range(len(acts) + 1):
        b.lane('zqe%d' % i)
        b.folder('zqe%d' % i)
    after = {}

    def hook(m):
        real = m.hold

        def hold(w, todo, kind):
            for i, f in enumerate(acts):
                f(b.S + '/zqe%d' % i)
            after.update(snap(b.S, True))
            return real(w, todo, kind)
        m.hold = hold
    eq(b.run('--apply', shift=5 * H, hook=hook), 1, b.out)
    now = snap(b.S, True)
    untouched = 'zqe%d' % len(acts)
    eq({k: v for k, v in now.items() if k != '.'}, {k: v for k, v in after.items() if k != '.' and not k.startswith(untouched)}, 'stays as it is')
    eq(len(b.held()), 1)


@case
def changed_after_list(b):
    """After the list is written, just before the rename: the same."""
    b.lane('zqa')
    b.folder('zqa')
    was = {}

    def hook(m):
        real = m.R.move

        def move(sfd, sname, dfd, dname, entry, moved=False):
            os.rename(b.S + '/zqa', b.T + '/aside')
            os.mkdir(b.S + '/zqa')
            put(b.S + '/zqa/new', 'new')
            was.update(snap(b.S + '/zqa', True))
            return real(sfd, sname, dfd, dname, entry, moved)
        m.R.move = move
    eq(b.run('--apply', hook=hook), 1, b.out)
    eq(snap(b.S + '/zqa', True), was, 'not even moved and brought back')
    eq(b.held(), [])


@case
def changed_at_rename(b):
    """Between the last look and the rename itself: it comes back."""
    b.lane('zqa')
    b.folder('zqa')

    def hook(m):
        real, done = m.R.rename, []

        def rename(*a):
            if not done:
                done.append(1)
                os.rename(b.S + '/zqa', b.T + '/aside')
                os.mkdir(b.S + '/zqa')
                put(b.S + '/zqa/new', 'new')
            return real(*a)
        m.R.rename = rename
    eq(b.run('--apply', hook=hook), 1, b.out)
    eq(os.listdir(b.S + '/zqa'), ['new'])
    eq(b.held(), [])


def spoil(b, d):
    """Every way in which a held folder d can differ from its list."""
    put(d + '/a/new', 'new')
    s = os.stat(d + '/b/f')
    put(d + '/b/f', 'CONTENT OF b/f')
    os.utime(d + '/b/f', ns=(s.st_atime_ns, s.st_mtime_ns))
    put(d + '/c/x', 'content of c/f')
    os.rename(d + '/c/x', d + '/c/f')
    os.rename(d + '/d', b.T + '/aside')
    os.symlink(b.T + '/precious', d + '/d')
    os.rename(d + '/e', b.T + '/aside2')
    os.mkdir(d + '/e')
    os.rename(b.T + '/aside2/s', d + '/e/s')    # the listed file, below a directory that is not the listed one
    os.rename(d + '/n', b.T + '/aside3')
    os.mkdir(d + '/n')    # an empty directory, not the listed one
    os.unlink(d + '/h/f')
    os.symlink(b.T + '/precious/f', d + '/h/f')
    os.unlink(d + '/k/f')
    os.mkdir(d + '/k/f')


SPOILED = ('a/f', 'b/f', 'c/f', 'd/f', 'e/s/f', 'h/f', 'k/f', 'm/s')


@case
def changed_in_hold(b):
    """One thing new or changed in a held folder keeps the whole folder; a purge that was cut short is finished."""
    for i in range(6):
        b.lane('zqh%d' % i)
        b.folder('zqh%d' % i, *SPOILED)
        os.mkdir(b.S + '/zqh%d/n' % i)
    put(b.S + '/zqh1/m/log')
    b.run('--apply')
    d = {os.path.basename(p)[3]: p for p in b.held()}
    spoil(b, d['0'])
    with open(d['1'] + '/m/log', 'a') as f:
        f.write('more')
    put(d['2'] + '/m/new')
    os.unlink(d['4'] + '/m/s')    # as a purge that was killed leaves it
    os.chmod(d['3'] + '/m', 0)
    left = {k: snap(d[k]) for k in '0123'}
    for _ in 'ab':
        eq(b.run('--purge', shift=25 * H), 1, b.out)
        eq({k: snap(d[k]) for k in '0123'}, left, 'whole')
        eq(len(b.held()), 4)
    assert 'changed since the list' in b.out and 'new since the list' in b.out, b.out
    eq(b.run('--undo', b.runname()), 1, b.out)    # zqh0 lost files, zqh4 and zqh5 are gone: said
    assert os.path.exists(b.S + '/zqh1/m/log') and os.path.exists(b.S + '/zqh2/m/new')


@case
def changed_at_purge(b):
    """The same between that look and the removal: each entry is looked at again, and nothing behind a link put there goes."""
    b.lane('zqa')
    b.folder('zqa', *SPOILED)
    os.mkdir(b.S + '/zqa/n')
    b.run('--apply')
    d, = b.held()

    def hook(m):
        real = m.R.remove

        def remove(*a, **k):
            spoil(b, d)
            return real(*a, **k)
        m.R.remove = remove
    eq(b.run('--purge', shift=25 * H, hook=hook), 1, b.out)
    eq(sorted(os.path.relpath(x, d) for x in glob.glob(d + '/**', recursive=True) if not x.startswith(d + '/d/')),
       ['.', 'a', 'a/new', 'b', 'b/f', 'c', 'c/f', 'd', 'e', 'e/s', 'e/s/f', 'h', 'h/f', 'k', 'k/f', 'n'])


@case
def written_in_hold(b):
    """A loose file that its writer still writes to, by the age rule: nothing but its size and time say so."""
    put(b.base + '/zqloose.log', 'one\n')
    with open(b.base + '/zqloose.log', 'a') as h:
        def close_later(m):    # nobody holds it open while the tool looks: the look is made blind
            real = m.World.held
            m.World.held = lambda w: (set(), real(w)[1])
        b.run('--age', '3', '--apply', shift=100 * H, hook=close_later)
        time.sleep(0.05)
        h.write('written after the hold\n')
    eq(len(b.held()), 1, b.out)
    eq(b.run('--purge', b.runname(), shift=200 * H), 1, b.out)
    eq(open(b.held()[0]).read(), 'one\nwritten after the hold\n')


@case
def used_in_hold(b):
    """A process that slipped in before the rename lives on in the held folder: no purge while it does."""
    b.lane('zqa')
    b.folder('zqa')

    def hook(m):
        real = m.R.move

        def move(*a, **k):
            b.spawn('sleep', '60', cwd=b.S + '/zqa/a')
            return real(*a, **k)
        m.R.move = move
    eq(b.run('--apply', hook=hook), 0, b.out)
    before = snap(b.held()[0])
    eq(b.run('--purge', shift=25 * H), 1, b.out)
    assert 'in use by a process' in b.out, b.out
    eq(snap(b.held()[0]), before)
    b.procs[0].kill()
    b.procs.pop().wait()
    eq(b.run('--purge', shift=25 * H), 0, b.out)
    eq(b.held(), [])


@case
def list_lost(b):
    """A run whose list cannot be read: nothing of it is deleted, it is said, and other runs go on."""
    b.lane('zqa')
    b.folder('zqa')
    b.run('--apply')
    r = b.base + '/.scratchprune/runs/' + b.runname()
    put(r + '/0000.list.gz', 'junk')
    b.folder('zqa')
    eq(b.run('--apply', shift=25 * H), 1, b.out)
    assert 'STAYS' in b.out and len(b.held()) == 2, b.out
    eq(b.run('--undo', os.path.basename(r)), 1, b.out)
    eq(sorted(os.listdir(r + '/held/0000.0')), ['a', 'g'])


@case
def one_list_lost(b):
    """One unreadable or missing list does not stop the others of its run, neither in the undo nor in the purge."""
    for n in ('zqa', 'zqb', 'zqc', 'zqd'):
        b.lane(n)
        b.folder(n)
    b.run('--apply')
    r = b.base + '/.scratchprune/runs/' + b.runname()
    os.truncate(r + '/0000.list.gz', 60)
    os.rename(r + '/0001.list.gz', b.T + '/gone')
    whole = open(r + '/0002.list.gz', 'rb').read()
    with gzip.open(r + '/0002.list.gz', 'wb') as z:    # a list with no line for its own folder
        z.write(json.dumps({'units': ['scratch/zqc'], 'n': 0}).encode() + b'\n')
    eq(b.run('--undo', b.runname()), 1, b.out)
    assert 'has no line for one of its own folders' in b.out, b.out
    eq(os.listdir(b.S), ['zqd'])
    with open(r + '/0002.list.gz', 'wb') as f:
        f.write(whole)
    eq(b.run('--undo', b.runname()), 1, b.out)
    eq(sorted(os.listdir(b.S)), ['zqc', 'zqd'])
    assert '1 back in place, 2 still held' in b.out, b.out
    eq(sorted(os.listdir(r + '/held')), ['0000.0', '0001.0'])
    eq(b.run('--purge', b.runname(), '--now'), 1, b.out)
    eq(sorted(os.listdir(r + '/held')), ['0000.0', '0001.0'])
    for n in '01':    # nothing is held any more: what is missing nobody can say, so the run stays
        os.rename(r + '/held/000%s.0' % n, b.T + '/aside' + n)
    eq(b.run('--undo', b.runname()), 1, b.out)
    assert os.path.exists(r + '/0000.list.gz')


@case
def one_clock(b):
    """K273: a run's and a list's name come from one clock reading, so names sort in time order over the turn of a second."""
    m, t = load(b.tool + '/saferemove.py', 'sr'), 1798400000 * 10**9
    for k in (6, 9):
        names = [m.stamp(t + d, k) for d in (-10**9, -1000, 0, 1000, 10**9)]
        eq(sorted(set(names)), names)
    for tool in ('scratchprune', 'saferemove.py'):
        with open(b.tool + '/' + tool) as f:
            eq([l for l in f if 'time_ns()' in l and 'stamp(time.time_ns(), ' not in l], [], tool)


@case
def list_leaves(b):
    """A list whose paths climb out of the holding area, or lie beside its folder, is not acted on."""
    b.lane('zqa')
    b.folder('zqa')
    b.run('--apply')
    d = b.base + '/.scratchprune/runs/' + b.runname()
    rows = [json.loads(l) for l in gzip.open(d + '/0000.list.gz')]
    m = load(b.tool + '/saferemove.py', 'sr')

    def ent(path, real):
        return m.row(path, os.lstat(real))
    p, real, up = rows[-1]['units'][0], b.held()[0], []
    while real != b.T:
        p, real = p + '/..', os.path.dirname(real)
        up.append(ent(p, real))
    up += [ent(p + '/precious', b.T + '/precious'), ent(p + '/precious/f', b.T + '/precious/f')]
    for more in (up, [ent('scratch/zqother', b.T + '/precious')], [ent('zqother', b.T + '/precious')]):
        with gzip.open(d + '/0000.list.gz', 'wb') as z:
            for x in rows[:-1] + more + [dict(rows[-1], n=len(rows) - 1 + len(more))]:
                z.write(json.dumps(x).encode() + b'\n')
        eq(b.run('--purge', shift=25 * H), 1, b.out)
        eq(sorted(os.listdir(b.held()[0])), ['a', 'g'])


@case
def no_overwrite(b):
    """A file made at the old place after the check, just before the rename, is not replaced."""
    b.lane('zqa')
    b.folder('zqa', 'g', 'doc/r')
    put(b.repo + '/docs/n.md', 'scratch/zqa/doc/r\n')    # so the folder goes in pieces, and g is a piece
    b.commit('docs')
    b.run('--apply')
    eq(sorted(os.listdir(b.S + '/zqa')), ['doc'])

    def hook(m):
        real = m.R.rename

        def rename(*a):
            put(b.S + '/zqa/g', 'NEW WORK')
            return real(*a)
        m.R.rename = rename
    eq(b.run('--undo', b.runname(), hook=hook), 1, b.out)
    eq(open(b.S + '/zqa/g').read(), 'NEW WORK')
    eq(open(b.held()[0]).read(), 'content of g')


@case
def hard_links(b):
    b.lane('zqa')
    d = b.folder('zqa')
    os.link(d + '/g', d + '/a/g2')
    os.link(d + '/g', d + '/a/b/g3')
    os.link(d + '/g', b.T + '/outside_name')
    b.run('--apply')
    eq(len(b.held()), 1)
    eq(b.run('--purge', shift=25 * H), 0, b.out)
    eq(b.held(), [])
    eq(open(b.T + '/outside_name').read(), 'content of g')


@case
def undo_taken(b):
    for n in ('zqa', 'zqb', 'zqc'):
        b.lane(n)
        b.folder(n)
    b.run('--apply')
    b.folder('zqa', 'mine')
    os.mkdir(b.S + '/zqb')
    eq(b.run('--undo', b.runname()), 1, b.out)
    eq(os.listdir(b.S + '/zqa'), ['mine'])
    eq(os.listdir(b.S + '/zqb'), [])
    eq(sorted(os.listdir(b.S + '/zqc')), ['a', 'g'])
    eq(len(b.held()), 2)
    os.rename(b.S + '/zqa', b.T + '/aside')
    os.rmdir(b.S + '/zqb')
    b.run('--apply', shift=30 * H)    # asked back: no later run deletes it, only its name with --now
    b.run('--purge', shift=30 * H)
    b.run('--purge', b.runname(), shift=30 * H)
    assert 'an undo was asked for' in b.out, b.out
    eq(len(b.held()), 2)
    eq(b.run('--undo', b.runname()), 0, b.out)
    eq(sorted(os.listdir(b.S + '/zqa')), ['a', 'g'])
    eq(os.listdir(b.base + '/.scratchprune/runs'), [])
    b.run('--apply')
    put(b.S + '/zqa/mine')
    eq(b.run('--undo', b.runname()), 1, b.out)
    eq(b.run('--purge', b.runname(), '--now'), 0, b.out)
    eq(b.held(), [])


@case
def undo_incomplete(b):
    """After a purge that was cut short the undo names what is missing, keeps the list and does not say all is well."""
    b.lane('zqa')
    b.lane('zqb')
    b.folder('zqa', 'a', 'b', 'c')
    b.folder('zqb', 'f')
    b.run('--apply')
    run = b.runname()
    assert killed(b, ['--purge'], 'unlink', 2, 25 * H)
    eq(b.run('--undo', run), 1, b.out)
    assert "MISSING 'scratch/zqa/" in b.out and '2 entries are missing' in b.out, b.out
    d = b.base + '/.scratchprune/runs/' + run
    eq(open(d + '/wanted').read().count('missing '), 2)
    eq(sorted(n for n in os.listdir(d) if n.endswith('.gz')), ['0000.list.gz', '0001.list.gz'])
    b.run('--purge', shift=60 * H)
    eq(b.run('--undo', run), 1, b.out)    # both folders are there now, and two files are still missing
    assert '0 back in place, 0 still held' in b.out and '2 entries are missing' in b.out, b.out
    assert os.path.exists(d + '/0000.list.gz')
    eq(b.run('--purge', run, '--now'), 0, b.out)
    eq(os.listdir(b.base + '/.scratchprune/runs'), [])
    # a folder that a purge took whole
    b.run('--apply')
    assert killed(b, ['--purge'], 'unlink', 1, 25 * H)
    eq([os.path.basename(p) for p in b.held()], ['0001.0'])
    eq(b.run('--undo', b.runname()), 1, b.out)
    assert "MISSING 'scratch/zqa'" in b.out, b.out
    b.run('--purge', b.runname(), '--now')
    # a purge killed when all was deleted and only its lists were left
    b.run('--apply')
    assert killed(b, ['--purge'], 'unlink', 1, 25 * H)
    eq(b.held(), [])
    eq(b.run('--undo', b.runname()), 1, b.out)
    assert '2 entries are missing' in b.out, b.out


@case
def undo_killed(b):
    """An undo killed right after its rename: the next one still knows what a purge had taken."""
    b.lane('zqa')
    b.folder('zqa', 'a', 'b', 'c')
    b.run('--apply')
    run = b.runname()
    assert killed(b, ['--purge'], 'unlink', 2, 25 * H)
    pid = os.fork()
    if pid == 0:
        def hook(m):
            real = m.audit

            def audit(root, *w, **k):
                if w[0] == 'undo':
                    os._exit(9)
                return real(root, *w, **k)
            m.audit = audit
        try:
            b.run('--undo', run, hook=hook)
        finally:
            os._exit(0)
    eq(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 9)
    left = os.listdir(b.S + '/zqa')
    eq(len(left), 1)
    for n in {'a', 'b', 'c'} - set(left):
        put(b.S + '/zqa/' + n, 'made again')
    eq(b.run('--undo', run), 1, b.out)
    assert '2 entries are missing' in b.out, b.out
    eq(b.runname(), run)


@case
def undo_full(b):
    """No room for the names of what is missing: the run and its lists stay, and the next undo finds the same."""
    def full(m):    # as ext4 does it: an empty file can be made, its first block cannot
        ro, rw, bad = os.open, os.write, set()

        def open_(p, *a, **k):
            fd = ro(p, *a, **k)
            bad.discard(fd)
            if p in ('wanted', 'audit.log'):
                bad.add(fd)
            return fd

        def write(fd, d):
            if fd in bad and d:
                raise OSError(28, 'No space left on device')
            return rw(fd, d)
        m.os.open, m.os.write = open_, write
    b.lane('zqa')
    b.folder('zqa', 'a', 'b', 'c')
    b.run('--apply')
    run = b.runname()
    assert killed(b, ['--purge'], 'unlink', 2, 25 * H)
    eq(b.run('--undo', run, hook=full), 1, b.out)
    assert '2 entries are missing' in b.out, b.out
    eq(b.runname(), run)
    assert os.path.exists(b.base + '/.scratchprune/runs/' + run + '/0000.list.gz')
    eq(b.run('--undo', run), 1, b.out)
    assert '2 entries are missing' in b.out, b.out


@case
def log_full(b):
    """No room for a line in the log: a hold does not act, a purge and an undo do, and count right."""
    def full(m):
        real = os.open

        def open_(p, *a, **k):
            if p == 'audit.log':
                raise OSError(28, 'No space left on device')
            return real(p, *a, **k)
        m.os.open = open_
    b.lane('zqa')
    b.lane('zqb')
    b.folder('zqa')
    b.folder('zqb')
    before = snap(b.S)
    eq(b.run('--apply', hook=full), 1, b.out)
    eq(snap(b.S), before)
    b.run('--apply')
    eq(b.run('--undo', b.runname(), hook=full), 0, b.out)
    assert '2 back in place, 0 still held' in b.out, b.out
    b.run('--apply')
    eq(b.run('--purge', b.runname(), '--now', hook=full), 0, b.out)
    eq(b.held(), [])


def killed(b, args, where, k, shift):
    """Run the tool in a child that dies by SIGKILL at the k-th call of `where`. False when it ended before that."""
    pid = os.fork()
    if pid == 0:
        try:
            left = [k]

            def hook(m):
                at = m.os if where in ('unlink', 'rmdir', 'mkdir') else m.R
                real = getattr(at, where)

                def f(*a, **kw):
                    if left[0] == 0:
                        os.kill(os.getpid(), signal.SIGKILL)
                    left[0] -= 1
                    return real(*a, **kw)
                setattr(at, where, f)
            b.run(*args, shift=shift, hook=hook)
        finally:
            os._exit(0)
    return os.WIFSIGNALED(os.waitpid(pid, 0)[1])


@case
def killed_halfway(b):
    b.lane('zqa')
    b.lane('zqb')
    b.folder('zqa', 'keep', 'a/f', 'a/g', 'b/f', 'c')
    b.folder('zqb', 'a/f')
    os.link(b.S + '/zqa/a/f', b.S + '/zqa/a/f2')
    put(b.repo + '/docs/x.md', 'scratch/zqa/keep')
    b.commit('docs')
    before, seen = snap(b.S), 0
    for where in ('mkdir', 'rename'):
        for k in range(20):
            if not killed(b, ['--apply'], where, k, 5 * H):
                break
            seen += 1
            assert os.path.exists(b.S + '/zqa/keep')
            for r in os.listdir(b.base + '/.scratchprune/runs') if os.path.isdir(b.base + '/.scratchprune/runs') else []:
                eq(b.run('--undo', r), 0, b.out)
            eq(snap(b.S), before, 'killed at %s %d, then undone' % (where, k))
        else:
            assert 0, 'never ended'
        for r in os.listdir(b.base + '/.scratchprune/runs'):
            b.run('--undo', r)
    assert seen >= 6, seen
    killed(b, ['--apply'], 'rename', 2, 5 * H)
    eq(b.run('--apply', shift=6 * H), 0, b.out)    # a second run finishes what the first left in place
    eq(sorted(snap(b.S)), ['.', 'zqa', 'zqa/keep'])
    for where in ('unlink', 'rmdir'):
        for k in (0, 1, 2):
            killed(b, ['--purge'], where, k, 60 * H)
    eq(b.run('--purge', shift=60 * H), 0, b.out)
    eq(os.listdir(b.base + '/.scratchprune/runs'), [], 'all purged')


@case
def limits(b):
    for n in ('zqa', 'zqb', 'zqc'):
        b.lane(n)
        b.folder(n)

    def cap(n, size):
        return lambda m: m.CAPS.update(finished=(n, size))
    before = snap(b.base, True)
    b.run(hook=cap(2, 1 << 40))
    assert '--apply --count 3' in b.out, b.out
    for h, args in ((cap(2, 1 << 40), []), (cap(9, 4096), []), (cap(2, 1 << 40), ['--count', '2']), (cap(9, 1 << 40), ['--count', '4'])):
        eq(b.run('--apply', *args, hook=h), 2, b.out)
        eq({k: v for k, v in snap(b.base, True).items() if k.startswith('scratch')}, {k: v for k, v in before.items() if k.startswith('scratch')}, 'untouched')
        eq(b.held(), [])
    eq(b.run('--apply', '--count', '3', hook=cap(2, 1 << 40)), 0, b.out)
    eq(len(b.held()), 3)
    # over the cap, what is due goes all the same: the age rule must not stand still
    for i in range(3):
        put(b.base + '/zqmany%d' % i)

    def two(m):
        m.CAPS.update(aged=(2, 1 << 40))
    b.run('--age', '3', '--apply', shift=80 * H)
    old = b.held()
    eq(len(old), 6)
    for i in range(3):
        put(b.base + '/zqmore%d' % i)
    eq(b.run('--age', '3', '--apply', '--quiet', shift=160 * H, hook=two), 2, b.out)
    assert 'refused, nothing moved' in b.out, b.out
    eq(len(b.held()), 3)
    assert all(os.path.exists(b.base + '/zqmore%d' % i) for i in range(3))


@case
def two_at_once(b):
    b.lane('zqa')
    b.folder('zqa')
    r, w = os.pipe()
    pid = os.fork()
    if pid == 0:
        try:
            def hook(m):
                real = m.hold

                def slow(*a):
                    os.write(w, b'x')
                    time.sleep(1.5)
                    return real(*a)
                m.hold = slow
            os._exit(b.run('--apply', hook=hook))
        finally:
            os._exit(9)
    os.close(w)
    eq(os.read(r, 1), b'x', 'the first run came to its act')
    for a in (['--apply'], ['--purge'], ['--age', '3', '--apply']):
        eq(b.run(*a), 75, b.out)
    eq(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 0)
    eq(len(b.held()), 1)
    os.close(r)


@case
def workers_no_lock(b):
    """The scan's workers do not hold the lock: killed, the tool leaves nobody who keeps it."""
    b.lane('zqa')
    b.folder('zqa')

    def hook(m):
        real, me = m.look, os.getpid()

        def look(w, c, emit=None):
            if os.getpid() != me and any(os.readlink('/proc/self/fd/' + f).endswith('/.scratchprune/lock') for f in os.listdir('/proc/self/fd') if os.path.lexists('/proc/self/fd/' + f)):
                raise OSError(5, 'a worker has the lock')
            return real(w, c, emit)
        m.look = look
    b.run('--apply', hook=hook)
    has(b, 'zqa', 'HELD', 'lane merged')


# ---------------------------------------------------------------- the root

@case
def marker_repository(b):
    """The marker names the repository whose facts decide; any other one is refused, and so is a clone inside the root."""
    b.lane('zqa')
    b.folder('zqa')
    b.run('--apply')
    run, clone = b.runname(), b.S + '/zqclone'
    b.folder('zqa')
    git(b.T, 'clone', '-q', b.repo, clone)
    os.makedirs(clone + '/worktrees/.boxqueue/pending')
    git(b.T, 'clone', '-q', b.repo, b.T + '/beside')
    os.makedirs(b.T + '/beside/worktrees/.boxqueue/pending')
    before = snap(b.base, True)
    for r in (clone, b.T + '/beside', b.T + '/none'):
        for a in ([], ['--apply'], ['--age', '3', '--apply'], ['--purge'], ['--undo', run], ['--purge', run, '--now']):
            eq(b.run(*a, '-C', r, shift=100 * H), 2, '%s %s: %s' % (r, a, b.out))
    eq(snap(b.base, True), before)
    os.unlink(b.base + '/.pcrec-scratch-root')
    put(b.base + '/.pcrec-scratch-root', b.base + '\n' + clone + '\n')
    eq(b.run('--apply', '-C', clone), 2, 'a clone in the root is refused even when the marker names it')


@case
def roots(b):
    b.lane('zqa')
    b.folder('zqa')
    before = snap(b.base, True)
    os.symlink(b.base, b.T + '/ln')
    un = b.T + '/unmarked'
    os.makedirs(un + '/scratch/zqa')
    os.symlink(b.base + '/.pcrec-scratch-root', b.T + '/precious_marker')
    marks = {'wrongname': b.base + '\n' + b.repo + '\n', 'empty': '', 'nonl': '%s\n' + b.repo, 'norepo': '%s\n'}
    for n, t in marks.items():
        os.makedirs(b.T + '/' + n + '/scratch/zqa')
        put(b.T + '/' + n + '/.pcrec-scratch-root', t.replace('%s', b.T + '/' + n))
    os.makedirs(b.T + '/lm/scratch/zqa')
    put(b.T + '/marker', b.T + '/lm\n' + b.repo + '\n')
    os.symlink(b.T + '/marker', b.T + '/lm/.pcrec-scratch-root')
    os.makedirs(b.T + '/ls')
    put(b.T + '/ls/.pcrec-scratch-root', b.T + '/ls\n' + b.repo + '\n')
    os.symlink(b.S, b.T + '/ls/scratch')
    os.makedirs(b.T + '/isrepo/scratch/zqa')
    os.makedirs(b.T + '/isrepo/.git')
    put(b.T + '/isrepo/.pcrec-scratch-root', b.T + '/isrepo\n' + b.repo + '\n')
    outside = tempfile.mkdtemp(prefix='sptest_outside.', dir=REALROOT)    # marked, but not under scratch/
    os.makedirs(outside + '/scratch/zqa')
    put(outside + '/.pcrec-scratch-root', outside + '\n' + b.repo + '\n')
    try:
        bad = ['', '/', '//', '.', os.path.expanduser('~'), os.path.dirname(os.path.dirname(SCRIPTS)), b.repo, '/var/tmp', '/var/tmp/..', REALROOT + '/scratch',
               b.T, b.base + '/', b.base + '/.', b.base + '/../root', '/' + b.base, b.S, b.T + '/ln', un, b.T + '/wrongname', b.T + '/empty', b.T + '/nonl', b.T + '/norepo',
               b.T + '/lm', b.T + '/ls', b.T + '/isrepo', b.T + '/none', b.base + '\n', outside]
        for r in bad:
            for a in (['--apply'], [], ['--age', '3', '--apply'], ['--purge']):
                eq(b.run(*a, env={'PCREC_TMPDIR': r}, shift=100 * H), 2, 'root %r %s: %s' % (r, a, b.out))
        for r in (un, outside) + tuple(b.T + '/' + n for n in ('wrongname', 'empty', 'nonl', 'norepo', 'lm', 'isrepo')):
            assert os.path.isdir(r + '/scratch/zqa'), r
    finally:
        wipe(outside)
    eq(snap(b.base, True), before)

    # the real root without its marker: read yes, act no; --mark-root makes it, once, and only there
    os.unlink(b.base + '/.pcrec-scratch-root')

    class Me:
        pw_name = USER + b.base[len(REALROOT):]

    def asreal(m):
        m.pwd = type('pwd', (), {'getpwuid': staticmethod(lambda u: Me)})
        # -C is refused on a real root, so the repository is given another way
        m.own_repository = lambda a: b.repo
        m.argparse.ArgumentParser.parse_args = lambda s, r=m.argparse.ArgumentParser.parse_args: r(s, [x for x in sys.argv[1:] if x not in ('-C', b.repo)])
    import argparse
    keep = argparse.ArgumentParser.parse_args
    try:
        eq(b.run(hook=asreal), 0, b.out)
        assert '--mark-root (once)' in b.out
        argparse.ArgumentParser.parse_args = keep
        eq(b.run('--apply', hook=asreal), 2, b.out)
        assert os.path.isdir(b.S + '/zqa') and not os.path.exists(b.base + '/.scratchprune')
        argparse.ArgumentParser.parse_args = keep
        eq(b.run('--mark-root', hook=asreal), 0, b.out)
        eq(open(b.base + '/.pcrec-scratch-root').read(), b.base + '\n' + b.repo + '\n')
        argparse.ArgumentParser.parse_args = keep
        eq(b.run('--apply', hook=asreal), 0, b.out)
        eq(len(b.held()), 1)
    finally:
        argparse.ArgumentParser.parse_args = keep

    def real_c(m):
        m.pwd = type('pwd', (), {'getpwuid': staticmethod(lambda u: Me)})
    eq(b.run('--apply', hook=real_c), 2, '-C on the real root')

    def mounted(m):
        m.R.open = lambda *a, **k: io.StringIO('1 0 8:1 / / rw - x\n2 1 8:1 /x %s rw - x\n' % (b.S + '/zq\\040x'))
    eq(b.run(hook=mounted), 2, b.out)
    assert 'mounted' in b.out

    def nomounts(m):
        m.R.open = lambda *a, **k: io.StringIO('')
    eq(b.run(hook=nomounts), 2, b.out)


def refused(m, f, *a):
    try:
        f(*a)
    except m.Refused:
        return
    assert 0, 'not refused: %s%r' % (f.__name__, a)


@case
def not_ours(b):
    """Another owner, another device: from the module's own functions, since a test cannot make either."""
    m = load(b.tool + '/saferemove.py', 'sr')
    d = b.folder('zqa')
    fd, real, stat_ = os.open(b.base, os.O_RDONLY), os.getuid, os.fstat
    eq(m.scan(fd, 'scratch/zqa').problem, None)
    entries = []
    m.scan(fd, 'scratch/zqa', emit=entries.append)
    try:
        os.getuid = lambda: real() + 1
        assert 'not our file' in (m.scan(fd, 'scratch/zqa').problem or ''), 'owner'
        s = os.lstat(d)
        assert not m.same(entries[0], m.row(entries[0][0], s)), 'owner at the re-check'
        refused(m, m.open_root, b.base)
    finally:
        os.getuid = real
    for p in ('x' + b.base[1:], b.base + '/', b.T + '/none', '/'):
        refused(m, m.open_root, p)
    os.symlink(b.base, b.T + '/ln')
    refused(m, m.open_root, b.T + '/ln')
    refused(m, m.descend, fd, ['scratch', '..'])

    class Dev:
        def __init__(self, s):
            self.s = s

        def __getattr__(self, n):
            return getattr(self.s, n) + (1 if n == 'st_dev' else 0)
    try:
        os.fstat = lambda f: Dev(stat_(f))
        assert 'another file system' in (m.scan(fd, 'scratch/zqa').problem or ''), 'device'
    finally:
        os.fstat = stat_
    deep = d
    for _ in range(m.MAXDEPTH + 5):
        deep += '/d'
    os.makedirs(deep)
    assert 'too deep' in m.scan(fd, 'scratch/zqa').problem
    # a list that is not whole is never acted on
    put(b.T + '/lists/cut.gz', '')
    l = os.open(b.T + '/lists', os.O_RDONLY)
    m.ListFile.write(l, 'whole.gz', lambda emit: m.scan(fd, 'scratch/zqa', emit=emit))
    eq(m.ListFile.read(l, 'whole.gz')[0], ['scratch/zqa'])
    rows = gzip.open(b.T + '/lists/whole.gz').read().splitlines(True)
    for n, t in (('noend', rows[:-1]), ('short', rows[:1] + rows[2:]), ('none', [])):
        with gzip.open(b.T + '/lists/%s.gz' % n, 'wb') as f:
            f.write(b''.join(t))
        refused(m, m.ListFile.read, l, n + '.gz')
    os.close(l)
    os.close(fd)


# ---------------------------------------------------------------- wtprune's two acts (its gates are wtprune.test's)

def act(b, m, name, *a):
    """m.for_wtprune on b's worktrees/ (True: a worktree; True, True: with its changes, just saved): True or False, or the
    refusal's text"""
    out = io.StringIO()
    if a:
        try:
            a = (git(b.repo + '/worktrees/' + name, 'rev-parse', 'HEAD'),) + (time.time() + 1,) * len(a[1:])
        except subprocess.CalledProcessError:
            a = ('0' * 40,) + (time.time() + 1,) * len(a[1:])
    with contextlib.redirect_stdout(out):
        try:
            v = m.for_wtprune(b.repo + '/worktrees', name, *a)
        except m.Refused as x:
            v = '%s: %s' % (type(x).__name__, x)
    b.out = out.getvalue()
    return v


@case
def wt_dir(b):
    m, w = load(b.tool + '/saferemove.py', 'sr'), b.repo + '/worktrees'
    # what is somebody's: another repository's worktree, a repository with commits of its own, a tree we cannot take whole
    o = b.T + '/other'
    os.mkdir(o)
    git(o, 'init', '-q')
    git(o, 'commit', '-q', '--allow-empty', '-m', 'x')
    os.makedirs(w + '/zqptr')
    git(o, 'worktree', 'add', '-q', w + '/zqptr/wt')
    put(w + '/zqptr/wt/uncommitted')
    for n, who in (('zqown', 'me@example.com'), ('zqtest', 't@t')):
        os.makedirs(w + '/%s/r' % n)
        git(w + '/%s/r' % n, 'init', '-q')
        git(w + '/%s/r' % n, 'commit', '-q', '--allow-empty', '-m', 'x', who=who)
    for f in ('open/1', 'open/2', 'open/3', 'closed/f'):
        put(w + '/zqclosed/' + f)
    os.chmod(w + '/zqclosed/closed', 0o555)
    put(w + '/zqfile')
    os.symlink(b.T + '/precious', w + '/zqlink')
    before = {n: snap(w + '/' + n, True) for n in ('zqptr', 'zqown', 'zqclosed')}
    for n, why in (('zqptr', "another repository's worktree"), ('zqown', 'a repository that no test made'), ('zqclosed', 'a directory we may not'),
                   ('zqfile', 'not a directory'), ('zqlink', 'not a directory'), ('zqnone', 'not a directory'),
                   ('..', 'bad name'), ('zqown/r', 'bad name'), ('', 'bad name'), ('.boxqueue', 'bad name')):
        assert why in str(act(b, m, n)), (n, act(b, m, n))
    eq({n: snap(w + '/' + n, True) for n in before}, before)
    # a D27 cell's stub repository has no commit; what a test made may go
    put(w + '/zqcell/c')
    git(w + '/zqcell', 'init', '-q')
    for n in ('zqcell', 'zqtest'):
        eq(act(b, m, n), True, b.out)
        assert not os.path.lexists(w + '/' + n)
    # another repository's worktree whose repository is away for the moment
    os.rename(o, o + '2')
    assert "another repository's worktree" in str(act(b, m, 'zqptr')), b.out
    eq(snap(w + '/zqptr', True), before['zqptr'])
    # changed after the list was written: it stays, and that is no success
    put(w + '/zqlate/f')
    real = m.remove

    def late(*a, **k):
        put(w + '/zqlate/new')
        return real(*a, **k)
    m.remove = late
    eq(act(b, m, 'zqlate'), False)
    eq(os.listdir(w + '/zqlate'), ['new'])
    # not the worktrees/ of a repository, or something mounted in it
    os.makedirs(b.T + '/worktrees/zqx')
    os.makedirs(b.repo + '/other/zqx')
    os.makedirs(w + '/zqx')
    for root in (b.T + '/worktrees', b.repo + '/other'):
        refused(m, m.for_wtprune, root, 'zqx')
    m.mounts_under = lambda p: [p]
    assert 'mounted' in act(b, m, 'zqx')
    assert all(os.path.isdir(d + '/zqx') for d in (w, b.T + '/worktrees', b.repo + '/other'))


@case
def wt_tree(b):
    m, w = load(b.tool + '/saferemove.py', 'sr'), b.repo + '/worktrees'

    def tree(n, *files):
        git(b.repo, 'worktree', 'add', '-q', '--detach', w + '/' + n)
        for f in files:
            put(w + '/' + n + '/' + f)
        return w + '/' + n

    def known(n):
        return os.path.isdir(b.repo + '/.git/worktrees/' + n)
    put(b.repo + '/tracked')
    put(b.repo + '/.gitignore', 'worktrees/\nbuild/\n')
    b.commit('files')
    tree('zqclean', 'build/x')
    tree('zqin/zqnest')
    for n in ('zqclean', 'zqin/zqnest'):
        eq(act(b, m, n, True), True, b.out)
        assert not os.path.lexists(w + '/' + n) and not known(n.split('/')[-1]), b.out
    # modified, untracked: only when told
    put(tree('zqmod') + '/tracked', 'changed\n')
    tree('zqunt', 'mine')
    for n in ('zqmod', 'zqunt'):
        before = snap(w + '/' + n)
        assert act(b, m, n, True).startswith('Dirty'), b.out
        eq(snap(w + '/' + n), before)
        eq(act(b, m, n, True, True), True, b.out)
        assert not known(n)
    # what git refuses is refused, told or not
    git(b.repo, 'worktree', 'lock', tree('zqlock'))
    d = tree('zqsub')
    git(d, 'update-index', '--add', '--cacheinfo', '160000,%s,sub' % git(b.repo, 'rev-parse', 'HEAD'))
    d = tree('zqmods')
    os.makedirs(b.repo + '/.git/worktrees/zqmods/modules/x')
    d = tree('zqmoved')
    os.rename(d, d + '2')
    o = b.T + '/other'
    os.mkdir(o)
    git(o, 'init', '-q')
    git(o, 'commit', '-q', '--allow-empty', '-m', 'x')
    git(o, 'worktree', 'add', '-q', w + '/zqforeign')
    os.makedirs(w + '/zqplain')
    git(tree('zqhost'), 'init', '-q', 'build/r')
    git(w + '/zqhost/build/r', 'commit', '-q', '--allow-empty', '-m', 'x', who='me@example.com')
    for n, why in (('zqlock', 'locked'), ('zqsub', 'submodule'), ('zqmods', 'submodule'), ('zqmoved2', 'names another place'),
                   ('zqforeign', 'not a worktree of this'), ('zqplain', ''), ('zqhost', 'a repository that no test made')):
        before = snap(w + '/' + n, True)
        for a in ((True,), (True, True)):
            try:
                v = act(b, m, n, *a)
            except OSError as x:
                v = 'no .git: %s' % x
            assert isinstance(v, str) and why in v, (n, v)
            eq(snap(w + '/' + n, True), before, n)
    # half-way: something new appeared; the .git file is still there, so git still knows the tree and can restore it
    d, real = tree('zqhalf', 'build/x'), m.remove

    def late(*a, **k):
        put(d + '/build/new')
        return real(*a, **k)
    m.remove = late
    eq(act(b, m, 'zqhalf', True), False)
    m.remove = real
    assert 'git still knows it' in b.out and not os.path.exists(d + '/tracked') and known('zqhalf'), b.out
    git(d, 'checkout', '--', '.')
    assert os.path.exists(d + '/tracked') and os.path.exists(d + '/build/new')
    # new at the top, beside the .git file: the same
    d = tree('zqtop', 'build/x')

    def later(*a, **k):
        put(d + '/late.log')
        return real(*a, **k)
    m.remove = later
    eq(act(b, m, 'zqtop', True), False)
    m.remove = real
    eq(sorted(os.listdir(d)), ['.git', 'late.log'])
    assert 'git still knows it' in b.out and known('zqtop'), b.out
    # judged at another commit; changed after the copy was made
    d = tree('zqhead', 'mine')
    for a, why in (((git(b.repo, 'rev-parse', 'HEAD~1'), time.time() + 1), 'its HEAD moved'), ((git(b.repo, 'rev-parse', 'HEAD'), time.time() - 60), 'after its changes were saved')):
        try:
            m.for_wtprune(w, 'zqhead', *a)
            assert 0, why
        except m.Refused as x:
            assert why in str(x), x
    assert os.path.exists(d + '/mine') and os.path.exists(d + '/tracked')
    # git forgets ours only: another worktree whose directory is away for the moment keeps its record
    os.rename(d + '/../zqmoved2', b.T + '/away')
    eq(act(b, m, 'zqhalf', True), True)
    assert known('zqmoved') and known('zqhalf') and 'keeps its record' in b.out, b.out


def wt(b, *a):
    """scripts/wtprune itself on b's repository"""
    p = subprocess.run(['bash', b.tool + '/wtprune', '-C', b.repo, '--quiet-min', '0', *a], capture_output=True, text=True, errors='replace',
                       env=dict(os.environ, PCREC_BOXQUEUE_DIR=b.q, GIT_CONFIG_GLOBAL='/dev/null'))
    b.out = p.stdout + p.stderr
    return p.returncode


@case
def wt_named(b):
    """--dir takes the directory that is named and nothing else; the keep list holds for it too, in any spelling."""
    w = b.repo + '/worktrees'
    put(b.repo + '/.gitignore', 'worktrees/\nbuild/\n')
    b.commit('files')
    for n in ('zqby', 'zqpin3'):
        git(b.repo, 'worktree', 'add', '-q', '--detach', w + '/' + n)
        put(w + '/' + n + '/build/result')
    for n in ('zqjunk', 'zqpin', 'zqpin2'):
        put(w + '/' + n + '/f')
    eq(wt(b, '--apply', '--dir', 'zqjunk'), 0, b.out)
    assert not os.path.exists(w + '/zqjunk') and os.path.exists(w + '/zqby/build/result') and os.path.exists(w + '/zqpin3/build/result'), b.out
    put(w + '/.wtprune.keep', 'zqpin why\nworktrees/zqpin2/ # x\n./worktrees/zqpin3\n')
    eq(wt(b, '--apply', '--dir', 'zqpin', '--dir', 'zqpin2'), 0, b.out)
    eq(b.out.count('pinned in .wtprune.keep'), 2, b.out)
    with open(w + '/.wtprune.keep', 'a') as f:
        f.write('zqby*\n')
    eq(wt(b, '--apply'), 2, b.out)
    put(w + '/.wtprune.keep', 'zqpin why\nworktrees/zqpin2/ # x\n./worktrees/zqpin3\n')
    assert os.path.exists(w + '/zqby/build/result')
    eq(wt(b, '--apply'), 0, b.out)
    eq(sorted(n for n in os.listdir(w) if n[0] != '.'), ['zqpin', 'zqpin2', 'zqpin3'], b.out)


@case
def wt_save(b):
    """--force removes changed files only behind a complete copy of them."""
    w = b.repo + '/worktrees'
    for n in ('bin', 'tracked', 'staged'):
        put(b.repo + '/' + n, 'a\0b\n' if n == 'bin' else 'a\n')
    b.commit('files')

    def tree(n):
        d = w + '/' + n
        git(b.repo, 'worktree', 'add', '-q', '--detach', d)
        put(d + '/bin', 'c\0d\1\n')
        put(d + '/staged', 'in the index\n')
        git(d, 'add', 'staged')
        put(d + '/staged', 'in the tree\n')
        put(d + '/new/two words', 'mine')
        put(d + '/-n', 'mine too')
        return d
    d, force = tree('zqgood'), w + '/.wtprune.force'
    eq(wt(b, '--apply', '--force', 'zqgood'), 0, b.out)
    assert 'saved to' in b.out and not os.path.exists(d), b.out
    log, tar = sorted(glob.glob(force + '/zqgood-*'))
    text = open(log).read()
    at = tree('zqback')    # what was saved gives everything back
    git(at, 'checkout', '-q', '-f', 'HEAD', '--', '.')
    put(b.T + '/patch', text.split('## git diff HEAD\n')[1].split('## git diff --cached\n')[0])
    git(at, 'apply', b.T + '/patch')
    eq((open(at + '/bin').read(), open(at + '/staged').read()), ('c\0d\1\n', 'in the tree\n'))
    assert '+in the index' in text.split('## git diff --cached\n')[1]
    os.mkdir(b.T + '/out')
    subprocess.run(['tar', '-C', b.T + '/out', '-xf', tar], check=True)
    eq({k: v[1] for k, v in snap(b.T + '/out').items() if v[1]}, {'new/two words': b'mine', '-n': b'mine too'})
    # no copy, no removal: the directory cannot be written, a file cannot be read, too much
    for n in ('zqfull', 'zqread', 'zqmuch'):
        d = tree(n)
        if n == 'zqread':
            os.chmod(d + '/new/two words', 0)
        if n == 'zqmuch':
            put(d + '/big', 'x' * (3 << 20))
            t = open(b.tool + '/wtprune').read()
            assert t.count('\nSAVE_MB=1024 ') == 1
            put(b.tool + '/wtprune', t.replace('\nSAVE_MB=1024 ', '\nSAVE_MB=2 '))
        os.chmod(force, 0o555 if n == 'zqfull' else 0o755)
        before = snap(d, True)
        eq(wt(b, '--apply', '--force', n), 1, n + b.out)
        os.chmod(force, 0o755)
        assert 'FAILED' in b.out and 'saved to' not in b.out and 'REMOVED' not in b.out, b.out
        eq(snap(d, True), before)
    assert 'too much to copy' in b.out, b.out


# ---------------------------------------------------------------- the age rule

@case
def age(b):
    start = time.time() - 1
    for n in ('zqroot', 'zqmixed', 'ref'):
        put(b.base + '/' + n + '/d/f')
    put(b.base + '/zqfile')
    put(b.base + '/.dot/f')
    b.folder('zqold')
    put(b.S + '/mgr/zqone')
    put(b.S + '/mgr/zqtwo/f')
    for n in ('two words', 'new\nline', '-rf', '*'):
        put(b.S + '/' + n + '/f')
    b.folder('zqkeep')
    with contextlib.closing(socket.socket(socket.AF_UNIX)) as s:
        os.mkdir(b.base + '/zqsock')
        d = os.open(b.base + '/zqsock', os.O_RDONLY)
        s.bind('/proc/self/fd/%d/s' % d)
        os.close(d)
    time.sleep(1.1)
    at = time.time() - 0.5 + 3 * 86400    # the tool's clock stands still, 3 days after a moment between the old and the new
    put(b.base + '/zqmixed/d/new')
    put(b.S + '/mgr/zqthree')
    for a in ('0', '-1'):
        eq(b.run('--age', a, '--apply', shift=1000 * H), 2)
    eq(b.run('--age', '3', '--apply', '--quiet', at=start + 3 * 86400), 0, b.out)
    eq(b.out, '', 'nothing is old yet')

    def noref(m):    # some process on the box may well say `ref`
        real = m.named
        m.named = lambda text: (real(text)[0] - {'ref'}, real(text)[1])
    eq(b.run('--age', '3', '--apply', '--quiet', at=at, hook=noref), 0, b.out)
    eq(b.out, "scratchprune: 1 entries kept (could not be checked or removed), first: 'zqsock': a socket, fifo or device: 'zqsock/s'\n")
    eq(sorted(os.listdir(b.base)), ['.dot', '.pcrec-scratch-root', '.scratchprune', 'ref', 'scratch', 'zqmixed', 'zqsock'])
    eq(sorted(os.listdir(b.S)), sorted(['mgr', 'two words', 'new\nline', '-rf', '*', 'zqkeep']))
    eq(sorted(os.listdir(b.S + '/mgr')), ['zqone', 'zqthree', 'zqtwo'], 'mgr/ is young as a whole')
    b.run('--purge', b.runname(), at=at)    # held seconds ago by the real clock, days ago by ours
    eq(b.held(), [])
    b.run('--apply', at=at)    # the plain run: mgr's children one by one
    eq(sorted(os.listdir(b.S + '/mgr')), ['zqthree'])
    # an age run purges its own kind only: the big deletions wait for a plain run
    b.run('--age', '30', '--apply', shift=30 * H)
    eq(len(b.held()), 2)


# ---------------------------------------------------------------- the text of the tools

# Lines that remove and may: the remover's own three, and the empty directory of a run that is over.
MAY = {('saferemove.py', 'os.rmdir(name, dir_fd=at)'), ('saferemove.py', 'os.unlink(name, dir_fd=at)'), ('saferemove.py', 'os.rmdir(subdir, dir_fd=run_fd)'),
       ('saferemove.py', 'os.unlink(n, dir_fd=run_fd)'), ('scratchprune', "os.rmdir(run, dir_fd=R.descend(root.state(), ['runs']))")}
OTHER = re.compile(r'rmtree|removedirs|\bos\.(system|unlink|remove|rmdir|rename|replace|popen)\b|\.(unlink|rmdir)\(|\bshell\s*=\s*True|--?delete(?![\w-])|\bxargs\b|\bunlink\s|\beval\b|'
                   r'\bworktree\s+remove\b|\bgit\b.*\bclean\b|[\'"/]rm[\'"]|\bimport shutil\b|\bfrom shutil\b|\bchmod\b')


def bad_rm(line):
    """A line that removes by other means than saferemove.py, or an `rm` that recurses or has a target that does not end in
    a literal name: `rm -f "$d/name"` passes, `rm -f "$d/$n"` does not."""
    if line.lstrip().startswith('#'):
        return False
    if OTHER.search(line):
        return True
    for m in re.finditer(r'(?<![\w.$-])rm(?![\w.-])(.*)', line):
        for w in re.split(r'[;&|)]', m[1])[0].split():
            w = w.strip('\'"')
            if re.match(r'-\w*[rR]|--r', w) or w[:1] != '-' and not re.fullmatch(r'(.*/)?[\w.-]*\w', w):
                return True
        if not m[1].split():
            return True
    return False


@case
def no_rm(b):
    for l in ('rm -rf "$x"', '  if rm -rf -- "$d"; then', 'rm -f $x', 'rm "$x"', 'a; rm -fR /x', 'xargs rm -r', 'rm ${d}/*', 'find x -exec rm {} +', 'find "$d" -delete',
              'shutil.rmtree(d)', "subprocess.run(['rm', d])", '/bin/rm --recursive x', 'rm -- "${x:?}"', 'rm -f "$d/$n"', 'rm -f "$d$n"', 'rm "$d/"', 'rm "${d%/}/"',
              'rm -f "$1".*', 'rm $(cat list)', 'rm `cat list`', 'rm --recurs x', '\\rm -r x', '"rm" -r x', 'busybox rm -r x', 'timeout 5 rm -r x', 'xargs -0 rm -rf',
              'trap \'rm -rf "$R"\' EXIT', 'find "$d" -print0 | xargs -0 rm -f', 'find "$d" -exec /bin/rm {} +', 'find "$d" -execdir rm {} +', 'find "$d" -exec unlink {} \\;',
              'git worktree remove --force "$p"', 'if out=$(g worktree remove "$p" 2>&1); then', 'git clean -fdx', 'rsync -a --delete e/ "$d"/', 'unlink "$f"', 'rm \\',
              'for d in *; do rm "$d"; done', 'os.remove(p)', 'pathlib.Path(p).unlink()', 'p.rmdir()', 'os.rmdir(p)', 'subprocess.run(["/bin/rm", p])', 'eval "$cmd"',
              'from shutil import *', 'python3 -c "import shutil as s; s.x(d)"', 'os.replace(a, b)', 'chmod -R u+w "$d"'):
        assert bad_rm(l), 'the check misses: ' + l
    for l in ('# rm -rf "$x"', 'rm -f "$d/one.log"', 'rm /literal/path', 'form -r x', 'git worktree prune', 'g branch -d "$2"', 'echo "no recursive remove"', 'confirm "$x"'):
        assert not bad_rm(l), 'the check refuses: ' + l
    used = set()
    for n in ('tmpdir.sh', 'wtprune', 'scratchprune', 'saferemove.py', 'borrowtree'):
        path = b.tool + '/' + n if os.path.exists(b.tool + '/' + n) else SCRIPTS + '/' + n
        text = open(path).read()
        code = re.sub(r'""".*?"""', '', text, flags=re.S) if n in ('scratchprune', 'saferemove.py', 'borrowtree') else text
        for l in code.splitlines():
            if (n, l.strip()) in MAY:
                assert (n, l.strip()) not in used, 'twice: ' + l
                used.add((n, l.strip()))
            else:
                assert not bad_rm(l), '%s: %s' % (n, l.strip())
    eq(used, MAY, 'every line that may remove is there')


# ---------------------------------------------------------------- planted faults: (file, old, new, the case that must go red)

SP, SR, WT = 'scratchprune', 'saferemove.py', 'wtprune'
FAULTS = [
    # the remover
    (SR, "os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC\nMAX", "os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC\nMAX", 'roots'),
    (SR, "                if not same(e, row(path, s), moved and path == unit):", "                if False:", 'changed_at_purge'),
    (SR, "            if (s.st_dev, s.st_ino) != dirs.get(stack[-1][0]):", "            if False:", 'changed_at_purge'),
    (SR, "    if r[1:4] != e[1:4] or r[1] == '?':", "    if r[1:3] != e[1:3] or r[1] == '?':", 'changed_at_purge'),
    (SR, "    if r[1:4] != e[1:4] or r[1] == '?':", "    if r[2:4] != e[2:4]:", 'not_ours'),
    (SR, "return r[4:6] == e[4:6] and (r[6] == e[6] or moved or r[7] < e[7])", "return True", 'changed_in_hold'),
    (SR, "return r[4:6] == e[4:6] and (r[6] == e[6] or moved or r[7] < e[7])", "return r[6] == e[6] or moved or r[7] < e[7]", 'written_in_hold'),
    (SR, "return r[4:6] == e[4:6] and (r[6] == e[6] or moved or r[7] < e[7])", "return r[4:6] == e[4:6] and (r[6] == e[6] or moved)", 'hard_links'),
    (SR, "    if s is None or not same(entry, row('', s), moved):\n        raise", "    if s is None:\n        raise", 'changed_after_list'),
    (SR, "    if not same(entry, row('', os.stat(dname, dir_fd=dfd, follow_symlinks=False)), True):", "    if False:", 'changed_at_rename'),
    (SR, "os.fsencode(dname), 1):", "os.fsencode(dname), 0):", 'no_overwrite'),
    (SR, "        if any(c in ('', '.', '..') for p in end", "        if False and any(c in ('', '.', '..') for p in end", 'list_leaves'),
    (SR, "        if e is None or not same(e, r, moved=path == unit):", "        if e is not None and not same(e, r, moved=path == unit):", 'changed_in_hold'),
    (SR, "        if e is None or not same(e, r, moved=path == unit):", "        if e is None:", 'changed_in_hold'),
    (SR, "    if f.problem:\n        other.append((unit, f.problem))", "    pass", 'changed_in_hold'),
    (SR, "    return list(was), other, f", "    return [], other, f", 'undo_incomplete'),
    (SR, "        if set(end['units']) - {e[0] for e in rows}:", "        if False:", 'one_list_lost'),
    (SR, "        except OSError as e:\n            problem(path, e.strerror)\n        finally:", "        except OSError as e:\n            pass\n        finally:", 'cannot_look'),
    # wtprune's acts
    (SR, "                if path == last and (left or os.listdir(parent(path)) != [path.rpartition('/')[2]]):", "                if False:", 'wt_tree'),
    (SR, " and (left or os.listdir(parent(path)) != [path.rpartition('/')[2]]):", " and left:", 'wt_tree'),
    (SR, "    why = f.problem or pointer(root, name, f, lost=True) or", "    why = pointer(root, name, f, lost=True) or", 'wt_dir'),
    (SR, "    why = f.problem or pointer(root, name, f, lost=True) or", "    why = f.problem or", 'wt_dir'),
    (SR, "pointer(root, name, f, lost=True)", "pointer(root, name, f)", 'wt_dir'),
    (SR, "    if git(['-C', path], 'rev-parse', 'HEAD').decode().strip() != head:", "    if False:", 'wt_tree'),
    (SR, "    if saved is not None and f.newest > saved - 0.02:", "    if False:", 'wt_tree'),
    (WT, "    [ ${#names[@]} -eq 0 ] && [ ${#dirs[@]} -gt 0 ] && continue ", "    : ", 'wt_named'),
    (WT, '''; then printf 'KEEP    %-28s %s\\n' "$n" "pinned in .wtprune.keep"; continue; fi''', "; then :; fi", 'wt_named'),
    (WT, "s|^\\./||; s|^worktrees/||; ", "", 'wt_named'),
    (WT, "; nothing done\" >&2; exit 2; }", "\" >&2; }", 'wt_named'),
    (WT, '''why=$(save "$p" "$fl") || { failed "$name" "not removed: $why"; continue; }''', '''why=$(save "$p" "$fl")''', 'wt_save'),
    (WT, '''|| { echo "no file for a copy of its changes: '$2'"; exit 1; }''', "|| exit 0", 'wt_save'),
    (WT, " diff --binary --no-ext-diff --no-textconv HEAD &&", " diff HEAD &&", 'wt_save'),
    (WT, '''    [ "$mb" -le "$SAVE_MB" ] ||''', "    true ||", 'wt_save'),
    (WT, ''' && tar -C "$p" -df "$tar"; } >/dev/null 2>&1 ||''', '''; true; } >/dev/null 2>&1 ||''', 'wt_save'),
    (SR, " or repository(root, f)\n", "\n", 'wt_dir'),
    (SR, "    return not left\n", "    return True\n", 'wt_dir'),
    (SR, "or len(parts) > 1 and not worktree:", "or False:", 'wt_dir'),
    (SR, "    if not all(NAME.match(p) for p in parts) or", "    if", 'wt_dir'),
    (SR, "    if os.path.basename(root) != 'worktrees' or not", "    if not", 'wt_dir'),
    (SR, "    if os.path.basename(root) != 'worktrees' or not os.path.isdir(repo + '/.git'):", "    if os.path.basename(root) != 'worktrees':", 'wt_dir'),
    (SR, "    if mounts_under(root + '/' + name):", "    if False:", 'wt_dir'),
    (SR, "    if os.path.dirname(rec) != os.path.realpath(repo + '/.git/worktrees'):", "    if False:", 'wt_tree'),
    (SR, "!= path + '/.git':", "== 0:", 'wt_tree'),
    (SR, "    if os.path.lexists(rec + '/locked'):", "    if False:", 'wt_tree'),
    (SR, "    if b'\\n160000 ' in b'\\n' + git(['-C', path], 'ls-files', '-s') or", "    if", 'wt_tree'),
    (SR, " or os.path.isdir(rec + '/modules') and os.listdir(rec + '/modules'):", ":", 'wt_tree'),
    (SR, "    if not dirty and git(", "    if False and git(", 'wt_tree'),
    (SR, "    if len(gone) == 1 and gone[0].startswith(", "    if gone or gone[0].startswith(", 'wt_tree'),
    (SR, "            if p in ('', '.', '..') or '/' in p:", "            if False:", 'not_ours'),
    (SR, "        if s.st_uid != uid:\n            problem", "        if False:\n            problem", 'not_ours'),
    (SR, "        if s.st_dev != dev:\n            problem", "        if False:\n            problem", 'not_ours'),
    (SR, "        if not (d or isreg(mode) or islnk(mode)):", "        if False:", 'table_contents'),
    (SR, "        if mode & 0o700 != 0o700:", "        if False:", 'table_contents'),
    (SR, "        if depth > MAXDEPTH:", "        if False:", 'not_ours'),
    (SR, "    if not isinstance(end, dict) or end['n'] != len(rows):", "    if not isinstance(end, dict):", 'not_ours'),
    (SR, "or os.getuid() == 0:", "and False:", 'not_ours'),
    (SR, "    if not path.startswith('/') or os.path.normpath(path) != path or path == '/' or '\\n' in path:", "    if False:", 'not_ours'),
    (SR, "        os.unlink(n, dir_fd=run_fd)", "        os.unlink(n, dir_fd=run_fd); import shutil; shutil.rmtree('/nowhere', True)", 'no_rm'),
    (SR, "                f.units.append(path)\n                inside = True", "                f.units.append(path)", 'stages'),
    (SR, "        stays = stays or path in stay", "        stays = False", 'cited'),
    # the root
    (SP, "if not self.real and not self.base.startswith(real + '/scratch/'):", "if False:", 'roots'),
    (SP, "        if not self.real and not self.marked:", "        if False:", 'roots'),
    (SP, " or base != self.base:", ":", 'roots'),
    (SP, "os.open(MARKER, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,", "os.open(MARKER, os.O_RDONLY | os.O_NONBLOCK,", 'roots'),
    (SP, "        if any(R.there(d, n) for", "        if False and any(R.there(d, n) for", 'roots'),
    (SP, " or root.marked and root.marked != repo:", ":", 'marker_repository'),
    (SP, "    if repo.startswith(root.base + '/') or", "    if", 'marker_repository'),
    (SP, "        if R.mounts_under(self.base):", "        if False:", 'roots'),
    (SR, "    if '/' not in pts:", "    if False:", 'roots'),
    (SP, "        if not root.marked:\n", "        if False:\n", 'roots'),
    (SP, "    if a.repo and root.real:", "    if False:", 'roots'),
    (SP, "os.environ.get('PCREC_TMPDIR', real)", "os.environ.get('PCREC_TMPDIR') or real", 'roots'),
    # limits, lock, stages
    (SP, "over = len(todo) > cap[0] or size > cap[1]\n    if a.quiet", "over = size > cap[1]\n    if a.quiet", 'limits'),
    (SP, "over = len(todo) > cap[0] or size > cap[1]\n    if a.quiet", "over = len(todo) > cap[0]\n    if a.quiet", 'limits'),
    (SP, "a.count != len(todo):", "a.count is None:", 'limits'),
    (SP, "            fcntl.flock(root.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)", "            pass", 'two_at_once'),
    (SP, "os.close if w.root.lock else None, (w.root.lock,) if w.root.lock else ()", "None, ()", 'workers_no_lock'),
    (SP, "        if s < HOLD_H * 3600 and not now:", "        if False:", 'stages'),
    (SP, "        elif R.there(fd, WANTED) and not now:", "        elif False:", 'undo_taken'),
    (SP, " if r[0].startswith(PURGES[kind])]", "]", 'age'),
    (SR, "time.localtime(ns // 10**9)", "time.localtime()", 'one_clock'),
    (SP, "R.stamp(time.time_ns(), 6)", "time.strftime('%Y%m%dT%H%M%S-') + str(time.time_ns() // 1000 % 10**6)", 'one_clock'),
    (SP, "if r[0] == (a.undo or a.purge or r[0])]", "]", 'runs_by_name'),
    (SP, "or a.now and not a.purge or", "or", 'runs_by_name'),
    (SP, "ap.add_mutually_exclusive_group()", "ap.add_argument_group()", 'runs_by_name'),
    (SP, "now() - max(times)", "now() - min(times)", 'runs_by_name'),
    (SP, "            self.full.append('%s/%s/%s' % (self.base, self.at, name))\n            _, other, f = R.compare(w.root.fd, self.at + '/' + name, unit, entries)",
     "            _, other, f = R.compare(w.root.fd, self.at + '/' + name, unit, entries)", 'used_in_hold'),
    (SP, "or other and '%s: %s' % (other[0][1], ascii(other[0][0])) or None", "", 'changed_in_hold'),
    (SP, "                    what, why = c.path, judge(w, c)", "                    what = c.path", 'kept_while_held'),
    (SP, "        return p and 'a committed document names %s now' % ascii(p)", "        return None", 'kept_while_held'),
    (SP, " and not (x == c.path and c.isdir and x.count('/') == 1):", ":", 'kept_while_held'),
    (SP, "lambda p: p[0].partition('.')[0]):", "lambda p: p[0]):", 'split_is_whole'),
    (SP, "        if not (lost or bad):", "        if not bad:", 'undo_full'),
    (SP, "        if not (lost or bad):", "        if not lost:", 'one_list_lost'),
    (SP, "if not (back and os.path.lexists(base + '/' + e[0])))", "if not back)", 'undo_full'),
    (SP, "                    missing(R.compare(held, name, unit, entries)[0]) ", "                    pass ", 'undo_killed'),
    (SP, "{l[8:] for l in marks(rfd).splitlines() if l.startswith('missing ')} ", "set() ", 'undo_incomplete'),
    (SP, "                elif 'back %s\\n' % ascii(unit) in marks(rfd):", "                elif False:", 'undo_taken'),
    (SP, "in each_unit(rfd, held, back=True):", "in each_unit(rfd, held, back=True) if held else ():", 'undo_incomplete'),
    (SP, "    return bad + len(lost)\n", "    return bad\n", 'undo_incomplete'),
    (SP, "            yield l, None, [], x or type(x).__name__\n            continue", "            raise", 'one_list_lost'),
    (SP, "        yield h, None, [], 'it is on no list'", "        pass", 'one_list_lost'),
    (SP, "                    if not u:\n                        raise Refused('the list %s names a path outside its folder' % l)", "                    if not u:\n                        u = units[0]\n                        break", 'list_leaves'),
    (SP, "        if must:\n            raise", "        if True:\n            raise", 'log_full'),
    (SP, "'why:', c.why, must=True)", "'why:', c.why)", 'log_full'),
    (SP, "            if why or c.facts.key() != before:", "            if False:", 'changed_before_hold'),
    (SP, "c.facts, c.live = look(w, c), (w.held(), w.queued())\n            why = judge(w, c)\n            if", "c.facts = look(w, c)\n            why = judge(w, c)\n            if", 'changed_before_hold'),
    (SP, "c.facts, c.live = look(w, c), (w.held(), w.queued())\n            why = judge(w, c)\n            if", "c.facts, c.live = look(w, c), (w.held(), c.live[1])\n            why = judge(w, c)\n            if", 'changed_before_hold'),
    (SP, "    if a.age is not None and a.age < 1 or", "    if", 'age'),
    # what is finished
    (SP, "\nRULES = ((r_shape, 0), ", "\nRULES = (", 'age'),
    (SP, "    if c.rule == 'finished' and not c.isdir:", "    if False:", 'table_lanes'),
    (SP, "(r_list, 0), (r_use, 0), ", "(r_use, 0), ", 'table_lanes'),
    (SP, "(r_use, 0), ", "", 'table_in_use'),
    (SP, "for l in ['cwd', 'exe'] + ['fd/'", "for l in ['cwd'] + ['fd/'", 'table_in_use'),
    (SP, "+ ['fd/' + x for x in os.listdir(d + 'fd')]:", "+ []:", 'table_in_use'),
    (SP, "        return 'a process names it'\n\n\ndef r_queue", "        pass\n\n\ndef r_queue", 'table_in_use'),
    (SP, "    if c.name in words or c.name.startswith(tuple(starts)):\n        return 'a process", "    if c.name in words:\n        return 'a process", 'table_in_use'),
    (SP, "'/.incoming/*', ", "", 'table_in_use'),
    (SP, "for q in {self.repo + '/worktrees/.boxqueue', os", "for q in {os", 'table_in_use'),
    (SP, "(r_queue, 0), ", "", 'table_in_use'),
    (SP, "'/running/*/job', ", "", 'table_in_use'),
    (SP, "(r_quiet, 0), ", "", 'table_lanes'),
    (SP, "(r_whole, 1),\n", "\n", 'table_contents'),
    (SP, "(r_worktree, 1), (r_repo, 1), (r_cited", "(r_repo, 1), (r_cited", 'table_contents'),
    (SP, "        if t in c.full or t.startswith(tuple(x + '/' for x in c.full)):\n            return 'a git", "        if False:\n            return 'a git", 'table_contents'),
    (SR, "        if (lost or os.path.lexists(t)) and not t.startswith(base + '/' + path + '/'):", "        if False:", 'table_contents'),
    (SP, "(r_repo, 1), (r_cited", "(r_cited", 'table_contents'),
    (SR, "'cat-file', '--batch-all-objects', '--batch-check', env=env).splitlines() if l.split()[1] == b'commit']", "'rev-list', '--all', '--objects', '--filter=object:type=commit', env=env).splitlines()]", 'table_contents'),
    (SP, "(r_cited, 0))", ")", 'cited'),
    (SP, "for p in w.cited if p.startswith(c.path + '/')) if", "for p in ()) if", 'cited'),
    (SP, "    if os.path.lexists(w.repo + '/worktrees/' + name):", "    if False:", 'table_lanes'),
    (SP, "ref in w.branches and ref not in w.merged for", "False for", 'table_lanes'),
    (SP, "ref in w.branches and ref not in w.merged for", "ref in w.branches and not any(m.startswith(ref) for m in w.merged) for", 'table_lanes'),
    (SP, "    elif ref in w.branches and w.branches[ref] not in w.mainline:", "    elif ref in w.branches:", 'table_lanes'),
    (SP, "    if int(when) < f.newest:", "    if False:", 'table_reviews'),
    (SP, "    if int(when) < f.newest:", "    if crit and int(when) < f.newest:", 'table_reused'),
    (SP, "min(when, first.get(m.groups(), when))", "max(when, first.get(m.groups(), when))", 'table_reviews'),
    (SP, "            if re.search(r'\\b%s[ -]%s(?![\\w-])' % (r, re.escape(topic)), index):", "            if True:", 'table_reviews'),
    (SP, "    lanes = {topic, SUFFIXES.sub('', topic)}.union(", "    lanes = set().union(", 'table_open'),
    (SP, "{topic, SUFFIXES.sub('', topic)}", "{topic}", 'table_open'),
    (SP, ".union(*(l for _, _, l in w.reviews.get(topic, ())))", "", 'table_reviews'),
    (SP, "'grep', '-z', '-i', '-A2', '-e', 'subject',", "'grep', '-z', '-i', '-A9', '-e', 'subject',", 'table_reviews'),
    (SP, "('refs/heads/lane/' + name, 'refs/heads/lane/memfn-' + name)", "('refs/heads/lane/' + name,)", 'table_open'),
    (SP, "(r_brief, 0), ", "", 'table_open'),
    (SP, " or re.search(r'worktrees/%s(?![\\w-])' % re.escape(n), text)]", "]", 'table_open'),
    (SP, "(self.repo) + '/worktrees/.mgr/*brief*'", "(self.repo) + '/none'", 'table_open'),
    (SP, "glob.escape(t) + '/docs/dev/lanes/*'", "glob.escape(t) + '/none'", 'table_open'),
    # the keep list and what is cited
    (SP, "        if os.path.lexists(self.repo + '/' + KEEPLIST):", "        if False:", 'keep_lists'),
    (SP, "        if self.git('ls-tree', 'refs/heads/main', '--', KEEPLIST):", "        if False:", 'keep_lists'),
    (SP, "        text = open(HERE + '/../' + KEEPLIST).read() + '\\n'", "        text = ''", 'keep_lists'),
    (SP, "if y and y != 'scratch' and not (", "if y.startswith('scratch/') and not (", 'cited'),
    (SP, "                    near.update(", "                    near and near.update(", 'cited_beside'),
    (SP, "for i in range(2, len(parts) + 1))", "for i in (2,))", 'cited_beside'),
    (SP, "{d: k - 1 for d, k in near.items() if k > 1}", "{}", 'cited_beside'),
    (SP, "{d: k - 1 for d, k in near.items() if k > 1}", "{d: k for d, k in near.items()}", 'cited_beside'),
    (SP, "                if p.strip('*'):", "                if p:", 'cited_beside'),
    (SP, "if f.newest >= now() - c.days * 86400 else None", "if False else None", 'age'),
    (SP, "d + n not in ('scratch', 'ref', 'scratch/mgr')", "d + n not in ('scratch', 'scratch/mgr')", 'age'),
    (SP, "d + n not in ('scratch', 'ref', 'scratch/mgr')", "d + n not in ('scratch', 'ref')", 'mgr_by_age'),
    (SP, "                if not R.NAME.match(n) or n[-1] == '.':", "                if False:", 'keep_spelled'),
    (SP, "re.sub(r'^(\\./)?(scratch/)?(mgr/)?', '', l.split()[0].rstrip('/'))", "l.split()[0]", 'keep_spelled'),
    (SP, "    for n in [*c.path.split('/'), c.lane]:", "    for n in [c.name]:", 'keep_spelled'),
    (SP, "|%(-?[\\d.]*[a-z])?', '*', p)", "', '*', p)", 'cited'),
    (SP, "    bad = purge_due(w, [r for r in runs_of(root) if r[0].startswith(PURGES[kind])])\n", "    bad = 0 if over else purge_due(w, [r for r in runs_of(root) if r[0].startswith(PURGES[kind])])\n", 'limits'),
    # doubt is a KEEP
    (SP, "        if self.repo not in out:", "        if False:", 'cannot_look'),
    (SR, "    if p.returncode not in ok or p.stderr:", "    if p.returncode not in ok:", 'cannot_look'),
    (SR, "    if p.returncode not in ok or p.stderr:", "    if False:", 'cannot_look'),
    (SP, "        if not saw:", "        if False:", 'cannot_look'),
    (SP, "            os.listdir(q + '/pending')    # no queue, no answer", "            pass", 'cannot_look'),
    (SP, "        return 'could not be looked at: %s' % x", "        return R.Facts()", 'cannot_look'),
    (SP, "            c.loud = 1\n            why = 'could not be checked: %s' % (x or type(x).__name__)", "            why = None", 'table_doubt'),
    # what a lane leaves
    (SP, "    if not any(p == path or p.startswith(path + '/') for p in (os.path.realpath(os.getcwd()), HERE)):", "    if False:", 'lane_owner'),
    (SP, "            return 'it holds a tracked file'", "            pass", 'lane_tracked'),
    (SP, "(r_kept, 0), ", "", 'lane_leaves'),
    (SP, "(r_lane_use, 0), ", "", 'lane_in_use'),
    # ... in use or named: one rule for both places of the lane
    (SP, "    if any((t + '/').startswith(top) for p, t in cwds.items() if p not in mine):", "    if False:", 'lane_places'),
    (SP, "(t + '/').startswith(top) for", "t + '/' in top for", 'lane_places'),
    (SP, "['worktrees/' + c.lane, 'scratch/' + c.lane, *c.full]", "c.full", 'lane_places'),
    (SP, "['worktrees/' + c.lane, 'scratch/' + c.lane, *c.full]", "['worktrees/' + c.lane, *c.full]", 'lane_places'),
    (SP, "['worktrees/' + c.lane, 'scratch/' + c.lane, *c.full]", "['scratch/' + c.lane, *c.full]", 'lane_places'),
    (SP, "+ r'(?![\\w-]|\\.\\w)'\n", "\n", 'lane_places'),
    (SP, "for p, t in cwds.items() if p not in mine", "for p, t in cwds.items()", 'lane_leaves'),
    (SP, "            w.also.add(self.tree.base)\n", "", 'lane_held'),
    # ... on a list, named by a brief, by a document
    (SP, "(r_list, 0), (r_kept", "(r_kept", 'lane_listed'),
    (SP, "[*c.path.split('/'), c.lane]", "c.path.split('/')", 'lane_listed'),
    (SP, "(r_lane_brief, 0),", "", 'lane_brief'),
    (SP, " or [('', f)]", "", 'lane_brief'),
    (SP, "if not os.path.basename(path).startswith(c.lane + '_') and", "if _ != c.lane and", 'lane_brief'),
    (SP, "if not os.path.basename(path).startswith(c.lane + '_') and", "if", 'lane_brief'),
    (SP, "        return \"the lane's report names it\"", "        pass", 'lane_cited'),
    (SP, "(r'build/[\\w*$<{]' if c.path == 'build' else says(c.path))", "says(c.path)", 'lane_cited'),
    (SP, "for r in ('refs/heads/lane/' + n, 'refs/heads/lane/memfn-' + n)", "for r in ()", 'lane_held'),
    (SP, "if os.path.isfile(self.repo + '/worktrees/' + n + '/.git')", "if False", 'lane_cited'),
    (SP, "World(root, repo, held_lanes(runs_of(root)))", "World(root, repo)", 'lane_held'),
    (SP, "World(root, repo, held_lanes(mine))", "World(root, repo)", 'lane_held'),
    # ... work, or somebody else's
    (SP, "R.git(at, '--literal-pathspecs', 'ls-files', '-z', '--', c.path) or ", "", 'lane_tracked'),
    (SP, " or R.git(at, '--literal-pathspecs', 'ls-tree', '-r', '-z', 'HEAD', '--', c.path)", "", 'lane_tracked'),
    (SP, "            return 'untracked and not ignored", "            '", 'lane_work'),
    (SP, "(r_whole, 1), (r_worktree, 1), (r_repo, 1), (r_lane", "(r_worktree, 1), (r_repo, 1), (r_lane", 'lane_contents'),
    (SP, "(r_worktree, 1), (r_repo, 1), (r_lane", "(r_repo, 1), (r_lane", 'lane_contents'),
    (SP, "(r_repo, 1), (r_lane", "(r_lane", 'lane_contents'),
    (SP, "f.bytes < LANE_FLOOR and not f.problem", "f.bytes < LANE_FLOOR", 'lane_contents'),
    (SP, "if p and not any(o == p or o.startswith(p + '/') for o in own)", "if p", 'lane_leaves'),
    # ... stages
    (SP, "os.fstat(tree.fd).st_dev == os.fstat(root.scratch).st_dev and ", "", 'lane_disk'),
    (SP, " and not R.mounts_under(tree.base)", "", 'lane_disk'),
    (SP, "    if path not in w.worktrees:", "    if False:", 'lane_owner'),
    (SP, "why = 'could not be checked: %s' % (x or type(x).__name__)\n        judged", "why = None\n        judged", 'lane_doubt'),
    (SP, "over = len(todo) > cap[0] or size > cap[1]\n    if over and", "over = False\n    if over and", 'lane_cap'),
    (SP, "    if over and not apply:", "    if False:", 'lane_cap'),
    (SP, "                if f.read() != tree_id(base):", "                if False:", 'lane_remade'),
    # ... keep lines
    (SP, "for p, t in cmds.items() if p not in mine", "for p, t in cmds.items()", 'lane_done'),
    (SP, "mine = readers(ancestors())", "mine = ancestors()", 'lane_piped'),
    (SP, "    while new:\n", "    for _ in (1,):\n", 'lane_piped'),
    (SP, "if t & ours} - out", "if t} - out", 'lane_piped'),
    (SP, "x.startswith(p + '/') or ", "", 'lane_leaves'),
    (SP, " or p.startswith(x + '/') for", " for", 'lane_done'),
    (SP, "for x in (k, os.path.realpath(k))", "for x in (k,)", 'lane_keeplink'),
    ('lanecheck', "        elif re.search(r\"keep", "        elif False and re.search(r\"keep", 'lane_badkeep'),
    ('lanecheck', "for k in spec if k != \"keep\" for", "for k in () for", 'lane_badkeep'),
    ('lanecheck', "    if spec.get(\"keep\") and deliver != own:", "    if False:", 'lane_done'),
    (SP, "(r_lane_queue, 0), ", "", 'lane_in_use'),
    (SP, "(r_lane_cited, 0))", ")", 'lane_cited'),
    (SP, "*self.refs(self.lanes), ok", "'refs/heads/main', ok", 'lane_cited'),
    (SP, "    if apply and not same_disk(tree, w.root):", "    if False:", 'lane_stages'),
    (SP, "PURGES = {'finished': ('finished', 'lane+', 'tree+'),", "PURGES = {'finished': ('finished',),", 'lane_stages'),
    ('lanecheck', "        elif not reason:", "        elif False:", 'lane_done'),
    (SP, "            raise Refused(bad[0])\n", "            pass\n", 'lane_badkeep'),
]


# ---------------------------------------------------------------- what a lane leaves (--lane, D256)

BIG = 'x' * 20000    # over the floor these cases set


def floor(m):
    m.LANE_FLOOR = 16 << 10


def lane_box(b, name='zqlane'):
    """A lane's worktree with its ignored folders, its DELIVER file and its scratch folder."""
    put(b.repo + '/.gitignore', 'worktrees/\nbuild*/\n')
    b.commit('ignore')
    wt = b.repo + '/worktrees/' + name
    git(b.repo, 'worktree', 'add', '-q', '-b', 'lane/' + name, wt)
    put(wt + '/docs/dev/lanes/%s_deliver.txt' % name, 'report: docs/dev/lanes/%s_report.md\n' % name)
    put(wt + '/build/obj/a', BIG)
    put(wt + '/build-small/a', 'x')
    put(b.S + '/' + name + '/plants/a', BIG)
    put(b.S + '/' + name + '/small', 'x')
    put(b.S + '/zqother/plants/a', BIG)
    return wt


def lrun(b, wt, *args, name='zqlane', cwd=None, hook=floor):
    old = os.getcwd()
    os.chdir(cwd or wt)
    try:
        return b.run('--lane', name, *args, hook=hook)
    finally:
        os.chdir(old)


def keep(wt, *lines):
    with open(wt + '/docs/dev/lanes/zqlane_deliver.txt', 'a') as f:
        f.write(''.join('keep: %s\n' % x for x in lines))


@case
def lane_leaves(b):
    wt = lane_box(b)
    put(wt + '/build-kept/a', BIG)
    put(wt + '/build-tracked/t', 'tracked')
    git(wt, 'add', '-f', 'build-tracked/t')
    git(wt, 'commit', '-qm', 't')
    put(wt + '/build-tracked/big', BIG)
    put(wt + '/untracked big.bin', BIG)
    put(wt + '/build-nl\nx/a', BIG)
    os.symlink(b.T + '/precious', wt + '/build/out')
    os.symlink(b.S + '/zqother', b.S + '/zqlane/theirs')
    keep(wt, 'build-kept/a -- the next lane builds on it')
    with open(b.repo + '/.git/info/exclude', 'a') as f:
        f.write('*_deliver.txt\n')
    with open(wt + '/docs/dev/lanes/zqlane_deliver.txt', 'a') as f:
        f.write('# ' + BIG)
    before = snap(b.base, True), snap(wt)
    eq(lrun(b, wt), 0)
    has(b, 'build', 'REMOVE', 'its own')
    has(b, 'scratch/zqlane/plants', 'REMOVE', 'its own')
    has(b, 'build-kept', 'KEEP', 'kept by the lane: the next lane builds on it')
    assert 'untracked big.bin' in b.out and 'not a plain name' in b.out, b.out
    for n in ('build-small', 'scratch/zqlane/small', 'zqother', 'theirs', 'deliver', 'docs', 'build-tracked/t '):
        assert n not in b.out, (n, b.out)
    assert '/scratchprune --lane zqlane --apply\n' in b.out, b.out
    eq((snap(b.base, True), snap(wt)), before, 'a dry run changes nothing')
    eq(lrun(b, wt, '--apply'), 0)
    assert not os.path.exists(wt + '/build') and not os.path.exists(b.S + '/zqlane/plants'), b.out
    for p in (wt + '/build-tracked/t', wt + '/build-kept/a', wt + '/build-small/a', wt + '/untracked big.bin',
              wt + '/docs/dev/lanes/zqlane_deliver.txt', b.S + '/zqother/plants/a', b.S + '/zqlane/small'):
        assert os.path.exists(p), (p, b.out)
    runs = sorted(os.listdir(b.base + '/.scratchprune/runs'))
    eq([r.split('-')[0] for r in runs], ['lane+zqlane', 'tree+zqlane'])
    eq(b.run('--runs'), 0)
    for r in runs:
        eq(b.run('--undo', r), 0, b.out)
    eq(snap(wt), before[1], 'undo puts the worktree back')
    assert os.path.exists(b.S + '/zqlane/plants/a') and not b.held(), b.out


@case
def lane_tracked(b):
    """A tracked file under an item's name: git lists it as ignored files only if it is not tracked, so ask again. `build` has
    one in both the index and the last commit, build-i in the index alone, build-h in the commit alone."""
    wt = lane_box(b)
    put(wt + '/build/t', 'tracked')
    put(wt + '/build-h/t', BIG)
    put(wt + '/build-i/t', BIG)
    git(wt, 'add', '-f', 'build/t', 'build-h/t')
    git(wt, 'commit', '-qm', 't')
    git(wt, 'rm', '-q', '--cached', 'build-h/t')
    git(wt, 'add', '-f', 'build-i/t')
    old = os.getcwd()

    def lied(m):
        floor(m)
        git_ = m.R.git
        m.R.git = lambda where, *a, **k: b'build/\0build-h/\0build-i/\0' if a[:2] == ('ls-files', '-o') else git_(where, *a, **k)
    eq(lrun(b, wt, '--apply', hook=lied), 0)
    for n in ('build', 'build-h', 'build-i'):
        has(b, n, 'KEEP', 'tracked file')
        assert os.path.exists(wt + '/' + n + '/t'), b.out


@case
def lane_work(b):
    """What git would add may be work, however large its neighbours and whatever dirty-ok says; ignored files in a folder of
    their own are not."""
    wt = lane_box(b)
    put(wt + '/newmod/src.c', 'the work')
    put(wt + '/newmod/out.bin', BIG)
    put(wt + '/docs/bulk/a', BIG)
    put(wt + '/docs/bulk/new_test.rxt', 'work')
    put(wt + '/out/build-x/a', BIG)
    with open(wt + '/docs/dev/lanes/zqlane_deliver.txt', 'a') as f:
        f.write('dirty-ok: newmod\n')
    eq(lrun(b, wt, '--apply'), 0)
    has(b, 'newmod', 'KEEP', 'not ignored: commit it')
    has(b, 'docs/bulk', 'KEEP', 'not ignored: commit it')
    assert os.path.exists(wt + '/newmod/src.c') and not os.path.exists(wt + '/out/build-x/a'), b.out


@case
def lane_contents(b):
    """A worktree, a repository or a fifo in an item; the last one is said however small the item is."""
    wt = lane_box(b)
    git(b.repo, 'worktree', 'add', '-q', '-b', 'zqx', wt + '/build/wt')
    put(wt + '/build-r/f', BIG)
    git(wt + '/build-r', 'init', '-q')
    git(wt + '/build-r', 'add', '-A')
    git(wt + '/build-r', 'commit', '-qm', 'w', who='real@person')
    put(b.S + '/zqlane/pipe/a', BIG)
    os.mkfifo(b.S + '/zqlane/pipe/p')
    os.makedirs(b.S + '/zqlane/tiny')
    os.mkfifo(b.S + '/zqlane/tiny/p')
    eq(lrun(b, wt), 0)
    has(b, 'build', 'KEEP', 'a git worktree is in it')
    has(b, 'build-r', 'KEEP', 'repository')
    has(b, 'scratch/zqlane/pipe', 'KEEP', 'fifo')
    has(b, 'scratch/zqlane/tiny', 'KEEP', 'fifo')
    has(b, 'scratch/zqlane/plants', 'REMOVE', 'its own')


@case
def lane_doubt(b):
    wt = lane_box(b)

    def blind(m):
        floor(m)
        look = m.look

        def once(w, c, emit=None):
            if c.path == 'build':
                raise OSError('cannot look')
            return look(w, c, emit)
        m.look = once
    eq(lrun(b, wt, hook=blind), 0)
    has(b, 'build', 'KEEP', 'could not be checked: cannot look')
    has(b, 'scratch/zqlane/plants', 'REMOVE', 'its own')


@case
def lane_cap(b):
    """Over the cap a lane passes and is told no number; an --apply without main's number moves nothing."""
    wt = lane_box(b)
    for i in range(41):
        put(b.S + '/zqlane/p%d/a' % i, BIG)
    eq(lrun(b, wt), 0)
    has(b, 'build', 'KEEP', 'ask main')
    assert '43 to put away' in b.out and '--count' not in b.out and 'Next' not in b.out and 'REMOVE' not in b.out, b.out
    eq(lrun(b, wt, '--apply'), 2)
    assert not b.held(), b.out
    eq(lrun(b, wt, '--apply', '--count', '43'), 0, b.out)
    eq(len(b.held()), 43)


@case
def lane_listed(b):
    """The lane's name on the keep list keeps what it has in both places."""
    wt = lane_box(b)
    put(b.keepfile, 'zqlane the owner wants it\n')
    eq(lrun(b, wt), 0)
    has(b, 'build', 'KEEP', 'the owner wants it')
    has(b, 'scratch/zqlane/plants', 'KEEP', 'the owner wants it')


@case
def lane_brief(b):
    """A brief for a lane that has no worktree yet, one that names only the scratch folder; the lane's own brief is no reason."""
    wt = lane_box(b)
    put(b.repo + '/worktrees/.mgr/zqlane_brief.md', 'zqlane: make worktrees/zqlane/build and scratch/zqlane/plants\n')
    eq(lrun(b, wt), 0)
    has(b, 'build', 'REMOVE', 'its own')
    put(b.repo + '/worktrees/.mgr/zqnext_brief.md', 'Start from worktrees/zqlane/build\n')
    put(b.repo + '/worktrees/.mgr/zqthird_brief.md', 'Read scratch/zqlane/plants\n')
    eq(lrun(b, wt, '--apply'), 0)
    has(b, 'build', 'KEEP', 'zqnext_brief.md')
    has(b, 'scratch/zqlane/plants', 'KEEP', 'zqthird_brief.md')


@case
def lane_keeplink(b):
    """keep: names a link whose bytes stand in the lane's scratch folder."""
    wt = lane_box(b)
    put(b.S + '/zqlane/bld/lib.a', BIG)
    os.symlink(b.S + '/zqlane/bld', wt + '/build-l')
    with open(b.repo + '/.git/info/exclude', 'a') as f:
        f.write('build-l\n')
    keep(wt, 'build-l -- the manager runs it')
    eq(lrun(b, wt, '--apply'), 0)
    has(b, 'scratch/zqlane/bld', 'KEEP', 'the manager runs it')
    has(b, 'scratch/zqlane/plants', 'HELD', 'its own')
    assert os.path.exists(wt + '/build-l/lib.a'), b.out


@case
def lane_remade(b):
    """The worktree was removed and made again under its name: the old build does not go into the new tree."""
    wt = lane_box(b)
    eq(lrun(b, wt, '--apply'), 0)
    run = next(r for r in os.listdir(b.base + '/.scratchprune/runs') if r.startswith('tree'))
    git(b.repo, 'worktree', 'remove', '--force', wt)
    git(b.repo, 'worktree', 'add', '-q', wt, 'lane/zqlane')
    eq(b.run('--undo', run), 1)
    assert 'STAYS HELD' in b.out and 'made again' in b.out and not os.path.exists(wt + '/build') and len(b.held()) == 2, b.out


@case
def lane_disk(b):
    """The worktree on another file system, or one mounted in it."""
    wt = lane_box(b)

    def other(m):
        floor(m)
        fstat, ino = m.os.fstat, os.stat(wt).st_ino

        def lie(fd):
            s = fstat(fd)
            return s if s.st_ino != ino else types.SimpleNamespace(**dict({k: getattr(s, k) for k in dir(s) if k[:3] == 'st_'}, st_dev=1))
        m.os.fstat = lie

    def mounted(m):
        floor(m)
        under = m.R.mounts_under
        m.R.mounts_under = lambda p: [p + '/build'] if p == wt else under(p)
    for hook in (other, mounted):
        eq(lrun(b, wt, '--apply', hook=hook), 2, b.out)
        assert 'another file system' in b.out and not b.held(), b.out


@case
def lane_owner(b):
    wt = lane_box(b)
    git(b.repo, 'worktree', 'add', '-q', '-b', 'lane/zqmine', b.repo + '/worktrees/zqmine')
    os.makedirs(b.repo + '/worktrees/zqplain')
    for cwd, name in ((b.repo, 'zqlane'), (b.repo + '/worktrees/zqmine', 'zqlane'), (b.repo, 'zqplain'), (wt, 'mgr'), (wt, '..')):
        eq(lrun(b, wt, '--apply', name=name, cwd=cwd), 2, b.out)
    eq(lrun(b, wt, '--apply', name='zqplain', cwd=b.repo + '/worktrees/zqplain'), 2, b.out)
    assert 'not a worktree' in b.out, b.out
    assert os.path.exists(wt + '/build/obj/a') and os.path.exists(b.S + '/zqlane/plants/a') and not b.held()
    wipe(b.S + '/zqlane')
    os.symlink(b.S + '/zqother', b.S + '/zqlane')
    assert lrun(b, wt, '--apply') != 0, b.out
    assert os.path.exists(b.S + '/zqother/plants/a') and not b.held(), b.out


@case
def lane_in_use(b):
    wt = lane_box(b)
    wait = [sys.executable, '-c', 'import time; time.sleep(60)']
    b.spawn(*wait, cwd=wt + '/build/obj')
    b.spawn(*wait, b.S + '/zqlane/plants/a')
    until(lambda: os.readlink('/proc/%d/cwd' % b.procs[0].pid).endswith('/obj'))
    eq(lrun(b, wt, '--apply'), 0)
    has(b, 'build', 'KEEP', 'in use by a process')
    has(b, 'scratch/zqlane/plants', 'KEEP', 'a process')
    for p in b.procs:
        p.kill()
        p.wait()
    eq(lrun(b, wt), 0)
    has(b, 'build', 'REMOVE', 'its own')
    put(b.myq + '/pending/1-job', 'make -C worktrees/zqlane test\n')
    eq(lrun(b, wt, '--apply'), 0)
    has(b, 'build', 'KEEP', 'job names this lane')
    has(b, 'scratch/zqlane/plants', 'KEEP', 'job names this lane')
    assert not b.held()


@case
def lane_places(b):
    """A process that uses any place of the lane keeps all of it: it stands at the top or below, or names the folder itself. One
    that names or stands in a neighbour whose name only begins alike keeps nothing."""
    wt = lane_box(b)
    put(wt + '/tests/x')
    put(b.S + '/zqlane/run/x')
    os.makedirs(b.repo + '/worktrees/zqlane-cell')
    wait = [sys.executable, '-c', 'import time; time.sleep(60)']
    for args, cwd, why in (((), wt, 'stands'), (('../build/obj/a',), wt + '/tests', 'stands'), (('../plants/a',), b.S + '/zqlane/run', 'stands'),
                           (('--outdir', b.S + '/zqlane'), '/', 'names'), (('--src=' + wt,), '/', 'names'), (('worktrees/zqlane/build',), b.repo, 'names'),
                           (('scratch/zqlane/', ), b.base, 'names'), ((wt + '-cell/build', b.S + '/zqlane.old'), wt + '-cell', None)):
        b.spawn(*wait, *args, cwd=cwd)
        at = '/proc/%d/' % b.procs[-1].pid
        until(lambda: os.readlink(at + 'cwd') == cwd and 'sleep(60)' in open(at + 'cmdline').read())
        eq(lrun(b, wt), 0)
        for n in ('build', 'scratch/zqlane/plants'):
            has(b, n, 'KEEP' if why else 'REMOVE', "a process %s" % why if why else 'its own')
        b.procs[-1].kill()
        b.procs[-1].wait()


@case
def lane_piped(b):
    """`scratchprune --lane X | grep | tail`, run in the worktree: both readers stand there and are no user of it. One that reads
    somebody else's pipe is."""
    wt = lane_box(b)
    wait = [sys.executable, '-c', 'import time; time.sleep(60)']
    r1, w1 = os.pipe()
    r2, w2 = os.pipe()
    saved = os.dup(1)
    try:
        b.spawn(*wait, cwd=wt, stdin=r1, stdout=w2)
        b.spawn(*wait, cwd=wt, stdin=r2, stdout=subprocess.DEVNULL)
        os.close(w2)
        os.dup2(w1, 1)
        eq(lrun(b, wt), 0)
        has(b, 'build', 'REMOVE', 'its own')
        r3, w3 = os.pipe()
        b.spawn(*wait, cwd=wt, stdin=r3, stdout=subprocess.DEVNULL)
        eq(lrun(b, wt), 0)
        has(b, 'build', 'KEEP', 'a process stands')
        os.close(r3)
        os.close(w3)
    finally:
        os.dup2(saved, 1)
        for f in (saved, r1, w1, r2):
            os.close(f)


@case
def lane_held(b):
    """What came while the items were held: a document on the lane's branch, its worktree gone; a file open in the new build."""
    wt = lane_box(b)
    eq(lrun(b, wt, '--apply'), 0)
    eq(len(b.held()), 2)
    put(wt + '/build/obj/a', BIG)
    with open(wt + '/build/obj/a') as f:
        b.spawn(sys.executable, '-c', 'import time; time.sleep(60)', cwd='/', stdin=f)
    until(lambda: 'sleep(60)' in open('/proc/%d/cmdline' % b.procs[0].pid).read())
    put(wt + '/docs/dev/lanes/zqlane_report.md', 'see scratch/zqlane/plants/a\n')
    git(wt, 'add', 'docs/dev/lanes/zqlane_report.md')
    git(wt, 'commit', '-qm', 'r')
    assert b.run('--purge', shift=30 * H) == 1 and 'in use by a process' in b.out, b.out
    eq(len(b.held()), 2, b.out)
    b.procs[0].kill()
    b.procs[0].wait()
    git(b.repo, 'worktree', 'remove', '--force', wt)
    for how in ('--purge', '--apply'):
        eq(b.run(how, shift=30 * H), 1, b.out)
        eq([open(h + '/a').read() == BIG for h in b.held()], [True], 'the scratch item stays, the build goes: ' + b.out)


@case
def lane_cited(b):
    """What the lane's own, unmerged report names stays."""
    wt = lane_box(b)
    put(b.S + '/zqlane/plants/log', BIG)
    put(wt + '/build-ev/a', BIG)
    put(wt + '/build-rel/log', BIG)
    git(wt, 'checkout', '-q', '--detach')    # only the worktree's HEAD has the report
    put(wt + '/docs/dev/lanes/zqlane_report.md', 'see scratch/zqlane/plants/log and worktrees/zqlane/build-ev/a\n`build-rel/log`; made in build/.\n')
    git(wt, 'add', 'docs/dev/lanes/zqlane_report.md')
    git(wt, 'commit', '-qm', 'r')
    eq(lrun(b, wt, '--apply'), 0)
    has(b, 'build-ev', 'KEEP', 'committed document names it')
    has(b, 'build-rel', 'KEEP', 'report names it')
    has(b, 'build', 'HELD', 'its own')
    assert os.path.exists(b.S + '/zqlane/plants/log') and os.path.exists(wt + '/build-ev/a'), b.out
    assert not os.path.exists(b.S + '/zqlane/plants/a'), b.out


@case
def lane_stages(b):
    """A second run at once, a run killed half way, another disk; the plain run deletes after a day, a lane never does."""
    wt = lane_box(b)
    put(b.S + '/zqlane/more/a', BIG)

    def elsewhere(m):
        floor(m)
        m.same_disk = lambda *a: False
    eq(lrun(b, wt, '--apply', hook=elsewhere), 2)
    assert 'another file system' in b.out and not b.held(), b.out
    st = b.base + '/.scratchprune'
    os.makedirs(st, exist_ok=True)
    with open(st + '/lock', 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        eq(lrun(b, wt, '--apply'), 75)

    def killed(m):
        floor(m)
        move, n = m.R.move, []

        def once(*a, **k):
            if n:
                raise KeyboardInterrupt
            n.append(move(*a, **k))
        m.R.move = once
    try:
        lrun(b, wt, '--apply', hook=killed)
    except KeyboardInterrupt:
        pass
    eq(len(b.held()), 1)
    eq(b.run('--undo', b.runname()), 0, b.out)
    assert os.path.exists(b.S + '/zqlane/more/a') and os.path.exists(b.S + '/zqlane/plants/a') and not b.held(), b.out
    eq(lrun(b, wt, '--apply'), 0)
    eq(len(b.held()), 3, b.out)
    eq(lrun(b, wt, '--apply', hook=floor), 0)
    eq(len(b.held()), 3, 'a lane deletes nothing')
    git(b.repo, 'worktree', 'remove', '--force', wt)
    eq(b.run('--apply', shift=30 * H), 0, b.out)
    eq(b.held(), [], b.out)


@case
def lane_badkeep(b):
    """A keep line that cannot be read as meant keeps everything."""
    wt = lane_box(b)
    keep(wt, 'build --')
    eq(lrun(b, wt, '--apply'), 0)
    has(b, 'build', 'KEEP', 'has no reason')
    has(b, 'scratch/zqlane/plants', 'KEEP', 'has no reason')
    assert os.path.exists(wt + '/build/obj/a') and not b.held(), b.out
    put(wt + '/build-b/a', BIG)
    d = wt + '/docs/dev/lanes/zqlane_deliver.txt'
    for text in ('keep: build -- needed\n  build-b -- needed too\n', 'keep: build -- needed\n  build-b\n', 'keep: build -- needed\n- keep: build-b -- too\n',
                 '- keep: build-b -- needed\n', 'owed: none\nKeep: build-b -- needed\n'):
        put(d, 'report: docs/dev/lanes/zqlane_report.md\n' + text)
        eq(lrun(b, wt), 0)
        for n in ('build', 'build-b', 'scratch/zqlane/plants'):
            has(b, n, 'KEEP', 'keep:')


@case
def lane_done(b):
    """scripts/lanecheck: what is left is an issue, a keep line is shown, a bad one is an issue, and the lane passes."""
    wt = lane_box(b)
    with open(b.tool + '/scratchprune') as f:
        src = f.read()
    put(b.tool + '/scratchprune', src.replace('LANE_FLOOR = 100 << 20', 'LANE_FLOOR = 16 << 10'))
    put(wt + '/docs/dev/lanes/zqlane_report.md', '# r\n')
    git(wt, 'add', 'docs/dev/lanes/zqlane_report.md')
    git(wt, 'commit', '-qm', 'r')
    env = dict(os.environ, PCREC_TMPDIR=b.base, PCREC_BOXQUEUE_DIR=b.q)

    def check(*a):    # --dir: a parent of the tool names the worktree, as a lane's shell does
        p = subprocess.run([sys.executable, '-I', b.tool + '/lanecheck', *a, '--dir', wt + '/build/lanecheck', 'zqlane'], cwd=wt, env=env, capture_output=True, text=True, timeout=60)
        return p.returncode, p.stdout + p.stderr
    rc, out = check()
    assert rc == 1 and 'behind: build ' in out and 'behind: scratch/zqlane/plants ' in out and '--lane zqlane --apply' in out, out
    keep(wt, 'build --', 'nothing-there -- why', 'scratch/zqlane/../zqother -- why', '/etc -- why')
    rc, out = check()
    assert rc == 1 and 'build has no reason' in out and 'nothing-there does not exist' in out and out.count('is not a path in your worktree') == 2, out
    put(wt + '/docs/dev/lanes/zqlane_deliver.txt', 'report: docs/dev/lanes/zqlane_report.md\nkeep: build -- the manager runs it\n'
        'keep: scratch/zqlane -- logs of the owed run\n')
    rc, out = check()
    assert rc == 0 and 'kept by you: build -- the manager runs it' in out, out
    os.rename(wt + '/docs/dev/lanes/zqlane_deliver.txt', wt + '/docs/dev/lanes/zqtwo_deliver.txt')
    rc, out = check('--deliver', wt + '/docs/dev/lanes/zqtwo_deliver.txt')
    assert rc == 1 and 'move them there' in out and 'kept by you' not in out, out
    os.remove(wt + '/docs/dev/lanes/zqtwo_deliver.txt')
    put(wt + '/docs/dev/lanes/zqlane_deliver.txt', 'report: docs/dev/lanes/zqlane_report.md\n')
    os.remove(b.base + '/scratch/zqlane/plants/a')
    put(b.myq + '/pending/1-job', 'zqlane\n')
    rc, out = check()
    assert rc == 0 and 'job names this lane' in out, 'a job pending: the lane can still end\n' + out


@case
def table_doubt(b):
    """A rule that raises keeps."""
    b.lane('zqa')
    d = b.folder('zqa')
    os.makedirs(d + '/r/objects')
    os.makedirs(d + '/r/refs')
    put(d + '/r/HEAD', 'junk')    # looks like a repository, and git cannot read it
    b.run()
    has(b, 'zqa', 'KEEP', 'could not be checked: git cat-file failed')


def one(name):
    b = Box()
    try:
        CASES[name](b)
        eq(snap(b.T + '/precious', True), b.precious, 'THE PRECIOUS TREE CHANGED')
        return None
    except Exception as x:
        import traceback
        return '%s\n%s' % (x, ''.join(traceback.format_tb(x.__traceback__)[-2:]))
    finally:
        b.close()


def main(args):
    if args[:1] in (['--fault'], ['--fault-after-green']):    # the second: the full run has just seen its case green
        f = FAULTS[int(args[1])]
        t = open(SCRIPTS + '/' + f[0]).read()
        if t.count(f[1]) != 1:
            print('the fault does not apply: %r occurs %d times' % (f[1], t.count(f[1])))
            return 2
        r = one(f[3]) if args[0] == '--fault' else None
        if r:
            print('its case %s is red without the fault: %s' % (f[3], r.splitlines()[0][:150]))
            return 2
        Box.fault = f
        r = one(f[3])
        print((r or 'NOT CAUGHT').splitlines()[0][:150])
        return 0 if r else 1
    names, bad, red = args or list(CASES), 0, set()

    def child(*a):
        p = subprocess.run([sys.executable, '-I', __file__, *a], capture_output=True, text=True, timeout=120)
        return p.returncode, p.stdout + p.stderr
    if len(names) == 1:
        r = one(names[0])
        print('%s: %s%s' % ('FAIL' if r else 'PASS', names[0], ': ' + r if r else ''))
        return 1 if r else 0
    with ThreadPoolExecutor(4) as ex:
        for n, (rc, out) in zip(names, ex.map(child, names)):
            print(out.strip() if rc in (0, 1) and out.strip() else 'FAIL: %s: rc=%d %s' % (n, rc, out))
            if rc:
                bad += 1
                red.add(n)
        print('scratchprune.test: %d cases, %d failed' % (len(names), bad))
        if not args:
            miss = 0
            for i, (rc, out) in enumerate(ex.map(lambda i: child('--fault' if FAULTS[i][3] in red else '--fault-after-green', str(i)), range(len(FAULTS)))):
                miss += rc != 0
                f = FAULTS[i]
                print('%s: fault %d (%s, %s: %s): %s' % ('PASS' if rc == 0 else 'FAIL', i, f[0], f[3], f[1].strip().splitlines()[0][:60], out.strip()[:200]))
            print('scratchprune.test: %d planted faults, %d caught' % (len(FAULTS), len(FAULTS) - miss))
            bad += miss
    return 1 if bad else 0


if __name__ == '__main__':
    # A folder that ANY process on the box names is kept, and somebody's shell may well be quoting this file: the folder
    # names get a part of their own in each run.
    with open(__file__) as src:
        code = src.read().replace('z' 'q', 'z' 'q' + os.urandom(4).hex())
    exec(compile(code, __file__, 'exec'), {'__name__': 'cases', '__file__': __file__})
elif __name__ == 'cases':
    sys.exit(main(sys.argv[1:]))

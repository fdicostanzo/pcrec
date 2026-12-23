#!/usr/bin/env python3
"""scratchprune's self-test. Every case gets a fresh marked test root under the real scratch root, beside a `precious` tree
that is compared byte for byte after the case; the tool runs in this process, from a copy, with its clock moved forward.
Then the planted faults: one safety rule broken in the copy at a time, and the case named beside it must go red.

  scratchprune_cases.py            all cases, then all faults (3 processes)
  scratchprune_cases.py CASE..     these cases only        --fault N   fault N only: exit 0 = caught
"""
import contextlib, fcntl, glob, importlib.util, io, os, pwd, re, shutil, signal, socket, stat, subprocess, sys, tempfile, time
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
        put(self.base + '/.pcrec-scratch-root', self.base + '\n')
        for n in ('f', 'd/g', 'd/e/h'):
            put(self.T + '/precious/' + n, 'precious ' + n)
        os.symlink('d', self.T + '/precious/l')
        self.precious = snap(self.T + '/precious', True)
        os.makedirs(self.tool)
        for n in ('scratchprune', 'saferemove.py'):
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
        put(r + '/docs/dev/reviews/INDEX.md', '- 2026-01-01 r0 none (code): text\n')
        self.commit('init')

    def commit(self, msg, when=None):
        git(self.repo, 'add', '-A')
        git(self.repo, 'commit', '-qm', msg, when=when)

    def lane(self, name, merged=True):
        git(self.repo, 'checkout', '-q', '-b', 'lane/' + name)
        put(self.repo + '/f_' + name)
        self.commit(name)
        git(self.repo, 'checkout', '-q', 'main')
        if merged:
            git(self.repo, 'merge', '-q', '--no-ff', '-m', 'm', 'lane/' + name)

    def review(self, r, topic, indexed=True, when=None):
        put(self.repo + '/docs/dev/reviews/2026-12-23-%s-%s.md' % (r, topic))
        with open(self.repo + '/docs/dev/reviews/INDEX.md', 'a') as f:
            f.write('- 2026-12-23 %s %s (code): text\n' % (r, topic if indexed else 'other'))
        self.commit(topic, when or int(time.time()) + H)

    def folder(self, name, *files):
        for f in files or ('a/b/f', 'g'):
            put('%s/%s/%s' % (self.S, name, f), 'content of ' + f)
        return self.S + '/' + name

    def spawn(self, *a, **k):
        self.procs.append(subprocess.Popen(a, **k))

    def run(self, *args, shift=5 * H, hook=None, env=None):
        """The tool, in this process. hook(module) runs once it is loaded. Returns (rc, output)."""
        old = dict(os.environ)
        os.environ.update(PCREC_TMPDIR=self.base, PCREC_BOXQUEUE_DIR=self.q)
        os.environ.update(env or {})
        m, out, argv = load(self.tool + '/scratchprune', 'sp'), io.StringIO(), sys.argv
        m.now = lambda: time.time() + shift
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
    put(b.repo + '/.gitignore', 'worktrees/\n')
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
    for n in 'zqrev zqcode zqfoo zqfoo-design zqbar zqnoidx zqlate zqnone'.split():
        b.folder('crit-' + n)
    b.run()
    has(b, 'crit-zqrev', 'REMOVE', 'review r1 filed')
    has(b, 'crit-zqcode', 'REMOVE', 'review r2 filed')
    has(b, 'crit-zqfoo-design', 'REMOVE', 'review r3 filed')
    has(b, 'crit-zqfoo', 'KEEP', 'no filed review')    # the filed one has a folder of its own
    has(b, 'crit-zqbar', 'KEEP', 'no filed review')
    has(b, 'crit-zqnoidx', 'KEEP', 'no filed review')
    has(b, 'crit-zqlate', 'KEEP', 'changed after its review')
    has(b, 'crit-zqnone', 'KEEP', 'no filed review')


@case
def table_in_use(b):
    names = 'zqcwd zqopen zqexe zqcmd zqqueue zqrun zqglob'.split()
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
    time.sleep(0.4)
    b.run()
    for n in ('zqcwd', 'zqopen', 'zqexe'):
        has(b, n, 'KEEP', 'in use by a process')
    has(b, 'zqcmd', 'KEEP', 'a process names it')
    for n in ('zqqueue', 'zqrun', 'zqglob'):
        has(b, n, 'KEEP', 'queued or running job')
    for p in b.procs:
        p.kill()
        p.wait()
    b.procs = []
    os.close(w)
    os.close(r)
    os.unlink(b.q + '/pending/100-main-a')
    os.unlink(b.q + '/running/200-kit-b/job')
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
    b.run('-C', b.T + '/precious')
    has(b, 'zqa', 'KEEP', 'everything is kept')
    b.run(env={'PCREC_BOXQUEUE_DIR': b.T + '/noqueue'})
    has(b, 'zqa', 'KEEP', 'everything is kept')
    put(b.q + '/pending/1-x-y')
    os.chmod(b.q + '/pending/1-x-y', 0)
    b.run()
    has(b, 'zqa', 'KEEP', 'everything is kept')
    os.unlink(b.q + '/pending/1-x-y')
    os.unlink(b.keepfile)
    b.run()
    has(b, 'zqa', 'KEEP', 'everything is kept')


@case
def cited(b):
    for n in ('zqa', 'zqb'):
        b.lane(n)
    a = b.folder('zqa', 'keep.txt', 'x/keep2.txt', 'x/go', 'x/y/go', 'dir/in/f', 'dir2/f', 'logs/r1.log', 'logs/r2.log', 'logs/r.txt', 'go/f', 'jobs/f')
    os.symlink('../go/f', a + '/x/ln')
    b.folder('zqb', 'f')
    put(b.S + '/zqfile.log')
    put(b.repo + '/docs/x.md', 'see scratch/zqa/keep.txt, `$PCREC_TMPDIR/scratch/zqa/x/keep2.txt:12`. And\n(/var/tmp/pcrec-%s/scratch/zqa/dir/)\n'
        'scratch/zqa/logs/{r1,r2}.log scratch/<lane>/jobs scratch/zqb/ scratch/zqa/x/ln scratch/zqfile.log scratch/zqb/none\n' % USER)
    # the root's own name is `root` here
    put(b.repo + '/docs/y.md', 'root/scratch/zqa/dir2/f')
    b.commit('docs')
    ino = os.stat(a + '/keep.txt').st_ino
    b.run('--apply')
    has(b, 'zqa', 'HELD', 'what documents name stays')
    has(b, 'zqb', 'HELD', 'lane merged')
    eq(sorted(os.path.relpath(p, a) for p in glob.glob(a + '/**', recursive=True) if not os.path.isdir(p)),
       ['dir/in/f', 'dir2/f', 'go/f', 'keep.txt', 'logs/r1.log', 'logs/r2.log', 'x/keep2.txt', 'x/ln'])
    eq(os.stat(a + '/keep.txt').st_ino, ino)
    b.run()
    has(b, 'zqa', 'KEEP', 'only what committed documents name')
    b.run('--age', '3', '--apply', shift=100 * H)
    assert os.path.exists(b.S + '/zqfile.log') and os.path.exists(a + '/keep.txt'), 'the age rule took a cited file'


# ---------------------------------------------------------------- the stages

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
    eq(b.run('--runs'), 0)
    assert run in b.out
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
        time.sleep(0.3)

    def merge_undone(d):
        os.makedirs(b.repo + '/worktrees/zqe5')
    acts = [swap_top, swap_sub, add, change, replace, busy]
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
        real, done = os.rename, []

        def rename(a, z, **k):
            if not done:
                done.append(1)
                real(b.S + '/zqa', b.T + '/aside')
                os.mkdir(b.S + '/zqa')
                put(b.S + '/zqa/new', 'new')
            return real(a, z, **k)
        m.os.rename = rename
    eq(b.run('--apply', hook=hook), 1, b.out)
    eq(os.listdir(b.S + '/zqa'), ['new'])
    eq(b.held(), [])


@case
def changed_in_hold(b):
    """Whatever is new or changed in the holding area is never deleted, nor is anything behind a link put there."""
    b.lane('zqa')
    b.folder('zqa', 'a/f', 'b/f', 'c/f', 'd/f', 'e/s/f', 'h/f', 'k/f', 'm/s')
    os.mkdir(b.S + '/zqa/n')
    b.run('--apply')
    d, = b.held()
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
    eq(b.run('--purge', shift=25 * H), 1, b.out)
    eq(sorted(os.path.relpath(x, d) for x in glob.glob(d + '/**', recursive=True) if not x.startswith(d + '/d/')),
       ['.', 'a', 'a/new', 'b', 'b/f', 'c', 'c/f', 'd', 'e', 'e/s', 'e/s/f', 'h', 'h/f', 'k', 'k/f', 'n'])
    eq(b.run('--purge', shift=25 * H), 1, 'said again')
    eq(b.run('--undo', b.runname()), 0, b.out)
    eq(open(b.S + '/zqa/a/new').read(), 'new')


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
    eq(b.run('--undo', b.runname()), 0, b.out)
    eq(sorted(os.listdir(b.S + '/zqa')), ['a', 'g'])


def killed(b, args, where, k, shift):
    """Run the tool in a child that dies by SIGKILL at the k-th call of `where`. False when it ended before that."""
    pid = os.fork()
    if pid == 0:
        try:
            left = [k]

            def hook(m):
                at = m.os if where in ('unlink', 'rmdir', 'rename', 'mkdir') else m.R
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


# ---------------------------------------------------------------- the root

@case
def roots(b):
    b.lane('zqa')
    b.folder('zqa')
    before = snap(b.base, True)
    os.symlink(b.base, b.T + '/ln')
    un = b.T + '/unmarked'
    os.makedirs(un + '/scratch/zqa')
    os.symlink(b.base + '/.pcrec-scratch-root', b.T + '/precious_marker')
    marks = {'wrongname': b.base + '\n', 'empty': '', 'nonl': None}
    for n, t in marks.items():
        os.makedirs(b.T + '/' + n + '/scratch/zqa')
        put(b.T + '/' + n + '/.pcrec-scratch-root', b.T + '/' + n if t is None else t)
    os.makedirs(b.T + '/lm/scratch/zqa')
    put(b.T + '/marker', b.T + '/lm\n')
    os.symlink(b.T + '/marker', b.T + '/lm/.pcrec-scratch-root')
    os.makedirs(b.T + '/ls')
    put(b.T + '/ls/.pcrec-scratch-root', b.T + '/ls\n')
    os.symlink(b.S, b.T + '/ls/scratch')
    os.makedirs(b.T + '/isrepo/scratch/zqa')
    os.makedirs(b.T + '/isrepo/.git')
    put(b.T + '/isrepo/.pcrec-scratch-root', b.T + '/isrepo\n')
    outside = tempfile.mkdtemp(prefix='sptest_outside.', dir=REALROOT)    # marked, but not under scratch/
    os.makedirs(outside + '/scratch/zqa')
    put(outside + '/.pcrec-scratch-root', outside + '\n')
    try:
        bad = ['', '/', '//', '.', os.path.expanduser('~'), os.path.dirname(os.path.dirname(SCRIPTS)), b.repo, '/var/tmp', '/var/tmp/..', REALROOT + '/scratch',
               b.T, b.base + '/', b.base + '/.', b.base + '/../root', '/' + b.base, b.S, b.T + '/ln', un, b.T + '/wrongname', b.T + '/empty', b.T + '/nonl',
               b.T + '/lm', b.T + '/ls', b.T + '/isrepo', b.T + '/none', b.base + '\n', outside]
        for r in bad:
            for a in (['--apply'], [], ['--age', '3', '--apply'], ['--purge']):
                eq(b.run(*a, env={'PCREC_TMPDIR': r}, shift=100 * H), 2, 'root %r %s: %s' % (r, a, b.out))
        for r in (un, outside) + tuple(b.T + '/' + n for n in ('wrongname', 'empty', 'nonl', 'lm', 'isrepo')):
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
        real = m.World
        m.World = lambda root, repo: real(root, b.repo)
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
        assert not m.same(entries[0], s), 'owner at the re-check'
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
    import gzip
    rows = gzip.open(b.T + '/lists/whole.gz').read().splitlines(True)
    for n, t in (('noend', rows[:-1]), ('short', rows[1:]), ('none', [])):
        with gzip.open(b.T + '/lists/%s.gz' % n, 'wb') as f:
            f.write(b''.join(t))
        refused(m, m.ListFile.read, l, n + '.gz')
    os.close(l)
    os.close(fd)


# ---------------------------------------------------------------- the age rule

@case
def age(b):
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
    mid = time.time() - 0.5
    put(b.base + '/zqmixed/d/new')
    put(b.S + '/mgr/zqthree')
    shift = 3 * 86400 - (time.time() - mid)    # the line falls between the old and the new
    for a in ('0', '-1'):
        eq(b.run('--age', a, '--apply', shift=1000 * H), 2)
    eq(b.run('--age', '3', '--apply', '--quiet', shift=shift - 2), 0, b.out)
    eq(b.out, '', 'nothing is old yet')

    def noref(m):    # some process on the box may well say `ref`
        real = m.named
        m.named = lambda text: (real(text)[0] - {'ref'}, real(text)[1])
    eq(b.run('--age', '3', '--apply', '--quiet', shift=shift, hook=noref), 0, b.out)
    eq(b.out, "scratchprune: 1 entries kept (could not be checked or removed), first: 'zqsock': a socket, fifo or device: 'zqsock/s'\n")
    eq(sorted(os.listdir(b.base)), ['.dot', '.pcrec-scratch-root', '.scratchprune', 'ref', 'scratch', 'zqmixed', 'zqsock'])
    eq(sorted(os.listdir(b.S)), sorted(['mgr', 'two words', 'new\nline', '-rf', '*', 'zqkeep']))
    eq(sorted(os.listdir(b.S + '/mgr')), ['zqone', 'zqthree', 'zqtwo'], 'mgr/ is young as a whole')
    b.run('--purge', b.runname(), shift=shift)    # held seconds ago by the real clock, days ago by ours
    eq(b.held(), [])
    b.run('--apply', shift=shift)    # the plain run: mgr's children one by one
    eq(sorted(os.listdir(b.S + '/mgr')), ['zqthree'])
    # an age run purges its own kind only: the big deletions wait for a plain run
    b.run('--age', '30', '--apply', shift=30 * H)
    eq(len(b.held()), 2)


# ---------------------------------------------------------------- the text of the tools

RM = re.compile(r'(?:^|[;&|({!`]|\b(?:then|do|else|if|xargs|exec|sudo|command|nice|env))\s*(?:\S*/)?rm\s+(.*)')


def bad_rm(line):
    """rm that recurses, or whose target is only a variable. `rm -f "$d/name"` has a literal part and passes."""
    if line.lstrip().startswith('#'):
        return False
    if re.search(r'rmtree|os\.system|shell\s*=\s*True|\s-delete\b|find\b.*-exec\s+rm|[\'"]rm[\'"]|os\.removedirs', line):
        return True
    for m in RM.finditer(line):
        words = re.split(r'\s+', re.split(r'[;&|)]', m[1])[0].strip())
        if any(re.match(r'-[a-zA-Z]*[rR]|--recursive', w) for w in words):
            return True
        if any(re.fullmatch(r'"?\$(\w+|\{[^}]*\}|@|\*)"?(/?\*)?', w) for w in words):
            return True
    return False


@case
def no_rm(b):
    for l in ('rm -rf "$x"', '  if rm -rf -- "$d"; then', 'rm -f $x', 'rm "$x"', 'a; rm -fR /x', 'xargs rm -r', 'rm ${d}/*', 'find x -exec rm {} +', 'find "$d" -delete',
              'shutil.rmtree(d)', "subprocess.run(['rm', d])", '/bin/rm --recursive x', 'rm -- "${x:?}"'):
        assert bad_rm(l), 'the check misses: ' + l
    for l in ('# rm -rf "$x"', 'echo "no rm -rf fallback"', 'rm -f "$d/one.log"', 'rm /literal/path', 'form -r x', 'git worktree remove "$p"'):
        assert not bad_rm(l), 'the check refuses: ' + l
    for n in ('tmpdir.sh', 'wtprune', 'scratchprune', 'saferemove.py'):
        path = b.tool + '/' + n if os.path.exists(b.tool + '/' + n) else SCRIPTS + '/' + n
        text = open(path).read()
        code = re.sub(r'""".*?"""', '', text, flags=re.S) if n in ('scratchprune', 'saferemove.py') else text
        for i, l in enumerate(code.splitlines(), 1):
            assert not bad_rm(l), '%s: %s' % (n, l.strip())
            if n != 'saferemove.py' and not l.lstrip().startswith('#'):
                assert not re.search(r'os\.(unlink|remove|rename|replace)\b', l), '%s removes by itself: %s' % (n, l.strip())
            assert not re.search(r'\bchmod\b', l) or l.lstrip().startswith('#'), '%s: chmod: %s' % (n, l.strip())


# ---------------------------------------------------------------- planted faults: (file, old, new, the case that must go red)

SP, SR = 'scratchprune', 'saferemove.py'
FAULTS = [
    # the remover
    (SR, "os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC\nMAX", "os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC\nMAX", 'roots'),
    (SR, "                if not same(e, s, moved and path == unit):", "                if False:", 'changed_in_hold'),
    (SR, "            if (s.st_dev, s.st_ino) != dirs.get(stack[-1][0]):", "            if False:", 'changed_in_hold'),
    (SR, "(kind, s.st_dev, s.st_ino, s.st_uid) != (e[1], e[2], e[3], os.getuid())", "(kind, s.st_dev, s.st_uid) != (e[1], e[2], os.getuid())", 'changed_in_hold'),
    (SR, "(kind, s.st_dev, s.st_ino, s.st_uid) != (e[1], e[2], e[3], os.getuid())", "(kind, s.st_dev, s.st_ino) != (e[1], e[2], e[3])", 'not_ours'),
    (SR, "return s.st_ctime_ns == e[6] or moved or s.st_nlink < e[7]", "return True", 'changed_in_hold'),
    (SR, "return s.st_ctime_ns == e[6] or moved or s.st_nlink < e[7]", "return s.st_ctime_ns == e[6] or moved", 'hard_links'),
    (SR, "    if s is None or not same(entry, s, moved):\n        raise", "    if s is None:\n        raise", 'changed_after_list'),
    (SR, "    if not same(entry, os.stat(dname, dir_fd=dfd, follow_symlinks=False), True):", "    if False:", 'changed_at_rename'),
    (SR, "            if p in ('', '.', '..') or '/' in p:", "            if False:", 'not_ours'),
    (SR, "    if there(dfd, dname) is not None:", "    if False:", 'undo_taken'),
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
    (SP, "or f.read(4096) != os.fsencode(self.base) + b'\\n':", "or False:", 'roots'),
    (SP, "os.open(MARKER, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,", "os.open(MARKER, os.O_RDONLY | os.O_NONBLOCK,", 'roots'),
    (SP, "        if any(R.there(d, n) for", "        if False and any(R.there(d, n) for", 'roots'),
    (SP, "        if R.mounts_under(self.base):", "        if False:", 'roots'),
    (SR, "    if '/' not in pts:", "    if False:", 'roots'),
    (SP, "        if not root.marked:\n", "        if False:\n", 'roots'),
    (SP, "    if a.repo and root.real:", "    if False:", 'roots'),
    (SP, "os.environ.get('PCREC_TMPDIR', real)", "os.environ.get('PCREC_TMPDIR') or real", 'roots'),
    # limits, lock, stages
    (SP, "len(todo) > cap[0] or size > cap[1]", "size > cap[1]", 'limits'),
    (SP, "len(todo) > cap[0] or size > cap[1]", "len(todo) > cap[0]", 'limits'),
    (SP, "a.count != len(todo):", "a.count is None:", 'limits'),
    (SP, "            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)", "            pass", 'two_at_once'),
    (SP, "if r[2] < HOLD_H * 3600 and not a.now]", "if False]", 'stages'),
    (SP, "if s >= HOLD_H * 3600 and n.startswith(kind))", "if n.startswith(kind))", 'stages'),
    (SP, "if s >= HOLD_H * 3600 and n.startswith(kind))", "if s >= HOLD_H * 3600)", 'age'),
    (SP, "            if why or c.facts.key() != before:", "            if False:", 'changed_before_hold'),
    (SP, "c.facts, c.live = look(w, c), (w.held(), w.queued())", "c.facts = look(w, c)", 'changed_before_hold'),
    (SP, "    if a.age is not None and a.age < 1 or", "    if", 'age'),
    # what is finished
    (SP, "RULES = ((r_shape, 0), ", "RULES = (", 'age'),
    (SP, "    if c.rule == 'finished' and not c.isdir:", "    if False:", 'table_lanes'),
    (SP, "(r_list, 0), ", "", 'table_lanes'),
    (SP, "(r_use, 0), ", "", 'table_in_use'),
    (SP, "for l in ['cwd', 'exe'] + ['fd/'", "for l in ['cwd'] + ['fd/'", 'table_in_use'),
    (SP, "+ ['fd/' + x for x in os.listdir(d + 'fd')]:", "+ []:", 'table_in_use'),
    (SP, "        return 'a process names it'", "        pass", 'table_in_use'),
    (SP, "(r_queue, 0), ", "", 'table_in_use'),
    (SP, "'/running/*/job', ", "", 'table_in_use'),
    (SP, "(r_quiet, 0), ", "", 'table_lanes'),
    (SP, "(r_whole, 1), ", "", 'table_contents'),
    (SP, "(r_worktree, 1),\n", "\n", 'table_contents'),
    (SP, "        if t == full or t.startswith(full + '/'):\n            return 'a git", "        if False:\n            return 'a git", 'table_contents'),
    (SP, "        if os.path.lexists(t) and not t.startswith(full + '/'):", "        if False:", 'table_contents'),
    (SP, "         (r_repo, 1), ", "         ", 'table_contents'),
    (SP, "'cat-file', '--batch-all-objects', '--batch-check').splitlines() if l.split()[1] == b'commit']", "'rev-list', '--all', '--objects', '--filter=object:type=commit').splitlines()]", 'table_contents'),
    (SP, "(r_cited, 0))", ")", 'cited'),
    (SP, "for p in w.cited if p.startswith(c.path + '/')), emit", "for p in ()), emit", 'cited'),
    (SP, "    if os.path.lexists(w.repo + '/worktrees/' + c.name):", "    if False:", 'table_lanes'),
    (SP, "        if ref not in w.merged:", "        if False:", 'table_lanes'),
    (SP, "        if ref not in w.merged:", "        if not any(m.startswith(ref) for m in w.merged):", 'table_lanes'),
    (SP, "        if w.branches[ref] in w.mainline and c.name not in w.reports:", "        if False:", 'table_lanes'),
    (SP, "        if max(hits)[0] < f.newest:", "        if False:", 'table_reviews'),
    (SP, "for s in SUFFIXES if R.there(w.root.scratch, c.name + s) is None for", "for s in SUFFIXES for", 'table_reviews'),
    (SP, " and re.search(r'\\b%s[ -]%s(?![\\w-])' % (m[1], re.escape(m[2])), index)", "", 'table_reviews'),
    (SP, "if f.newest >= now() - c.days * 86400 else None", "if False else None", 'age'),
    (SP, "d + n not in ('scratch', 'ref')", "d + n not in ('scratch',)", 'age'),
    # doubt is a KEEP
    (SP, "        if self.repo not in out:", "        if False:", 'cannot_look'),
    (SP, "        if p.returncode not in ok or p.stderr:", "        if p.returncode not in ok:", 'cannot_look'),
    (SP, "        if p.returncode not in ok or p.stderr:", "        if False:", 'cannot_look'),
    (SP, "        if not saw:", "        if False:", 'cannot_look'),
    (SP, "        os.listdir(q + '/pending')    # no queue, no answer", "        pass", 'cannot_look'),
    (SP, "            c.loud = 1\n            why = 'could not be checked: %s' % (x or type(x).__name__)", "            why = None", 'table_doubt'),
]


@case
def table_doubt(b):
    """A rule that raises keeps."""
    b.lane('zqa')
    d = b.folder('zqa')
    os.makedirs(d + '/r/objects')
    os.makedirs(d + '/r/refs')
    put(d + '/r/HEAD', 'junk')    # looks like a repository, and git cannot read it
    b.run()
    has(b, 'zqa', 'KEEP', 'could not be checked: git cannot read')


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
    if args[:1] == ['--fault']:
        f = FAULTS[int(args[1])]
        t = open(SCRIPTS + '/' + f[0]).read()
        if t.count(f[1]) != 1:
            print('the fault does not apply: %r occurs %d times' % (f[1], t.count(f[1])))
            return 2
        Box.fault = f
        r = one(f[3])
        print((r or 'NOT CAUGHT').splitlines()[0][:150])
        return 0 if r else 1
    names, bad = args or list(CASES), 0

    def child(*a):
        p = subprocess.run([sys.executable, '-I', __file__, *a], capture_output=True, text=True, timeout=120)
        return p.returncode, p.stdout + p.stderr
    if len(names) == 1:
        r = one(names[0])
        print('%s: %s%s' % ('FAIL' if r else 'PASS', names[0], ': ' + r if r else ''))
        return 1 if r else 0
    with ThreadPoolExecutor(3) as ex:
        for n, (rc, out) in zip(names, ex.map(child, names)):
            print(out.strip() if rc in (0, 1) and out.strip() else 'FAIL: %s: rc=%d %s' % (n, rc, out))
            bad += rc != 0
        print('scratchprune.test: %d cases, %d failed' % (len(names), bad))
        if not args:
            miss = 0
            for i, (rc, out) in enumerate(ex.map(lambda i: child('--fault', str(i)), range(len(FAULTS)))):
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

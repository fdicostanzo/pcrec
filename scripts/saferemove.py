#!/usr/bin/env python3
"""saferemove.py: the ONE place in our clean-up tools that removes anything (D226).

Users: scripts/scratchprune (and through it scripts/tmpdir.sh's age prune), scripts/wtprune and scripts/borrowtree. They DECIDE; this
module acts. There is no rm, no shell, no recursive remove and no "find and delete" here or in them:
  * scan() walks a tree without following a link and reports every entry: path, type, device, inode, size, times, links.
  * a list of those entries is written to disk (ListFile) BEFORE anything moves or goes.
  * move() renames one listed entry into a holding area, never over something; remove() unlinks the files of a list one at a time, relative to an
    open directory, each re-checked just before; a directory goes by rmdir, which fails unless it is empty.
So what is not on the list, or is no longer what the list says, stays, and every folder above it stays with it.
Never chmod: a tree we may not read, write or enter is a PROBLEM, and a problem keeps the whole candidate.
What remains open: between the re-check and the unlink of ONE file there is no lock; the holding area is closed to others.

Command line, for wtprune only (at once, no holding area):
  saferemove.py --dir REPO/worktrees NAME                  a directory that is no worktree
  saferemove.py --worktree REPO/worktrees NAME HEAD [--dirty SAVED]   a git worktree that was judged at commit HEAD;
      --dirty: with modified or untracked files, a copy of which was made at SAVED (seconds since 1970)
Exit: 0 gone, 1 refused or something stayed, 3 refused only because it has modified or untracked files.
"""
import ctypes, errno, gzip, json, os, re, stat, subprocess, sys, time, zlib

NAME = re.compile(r'[A-Za-z0-9_][A-Za-z0-9_.-]*\Z')    # a candidate's name: one plain component
DIRF = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
MAXDEPTH = 200    # deeper is a problem (one open descriptor per level)
TESTERS = {'t@t', 'c@x', 'x@x', 'a@b', 'selftest@invalid', 't@example.invalid'}    # who commits in a repository a test made


class Refused(Exception):
    pass


def stamp(ns, digits):
    """A name's time from ONE clock reading: two readings can stand on both sides of a second, and the names then sort in the wrong order (K273)."""
    return '%s-%0*d' % (time.strftime('%Y%m%dT%H%M%S', time.localtime(ns // 10**9)), digits, ns % 10**9 // 10**(9 - digits))


def descend(fd, parts):
    """A new descriptor for the directory fd/parts, no link followed at any step."""
    fd = os.dup(fd)
    try:
        for p in parts:
            if p in ('', '.', '..') or '/' in p:
                raise Refused('bad path component %r' % p)
            new = os.open(p, DIRF, dir_fd=fd)
            os.close(fd)
            fd = new
        return fd
    except BaseException:
        os.close(fd)
        raise


def open_root(path):
    """A directory given by an absolute, physical path: no link in it, ours."""
    if not path.startswith('/') or os.path.normpath(path) != path or path == '/' or '\n' in path:
        raise Refused('not an absolute plain path: %r' % path)
    try:
        slash = os.open('/', DIRF)
        try:
            fd = descend(slash, path[1:].split('/'))
        finally:
            os.close(slash)
    except OSError as e:
        raise Refused('%s: %s (a link, or not there)' % (path, e.strerror))
    if os.fstat(fd).st_uid != os.getuid() or os.getuid() == 0:
        os.close(fd)
        raise Refused('%s is not ours, or we are root' % path)
    return fd


def mounts_under(path):
    """Mount points at or below path (a bind mount shows the same device number, so st_dev alone is not enough)."""
    if sys.platform != 'linux':
        return []    # no bind mounts there; the device number tells
    with open('/proc/self/mountinfo', encoding='utf8', errors='surrogateescape') as f:
        pts = [re.sub(r'\\([0-7]{3})', lambda m: chr(int(m[1], 8)), l.split(' ')[4]) for l in f]
    if '/' not in pts:
        raise Refused('the mount list cannot be read')
    return [p for p in pts if p == path or p.startswith(path + '/')]


class Facts:
    def __init__(self):
        self.n = self.bytes = 0      # what would go: entries and disk bytes
        self.newest = 0              # newest ctime of anything in the tree
        self.problem = None          # first reason why the tree cannot be handled
        self.ino = None
        self.units = []              # the subtrees that can go as one (all of it, unless some paths stay)
        self.repos, self.pointers = [], []    # git repositories; .git files and links
        self.own = None              # repository(): the first of repos that no test made, '' for none, None: not asked

    def key(self):
        return (self.n, self.bytes, self.newest, self.ino, self.units, self.problem)


class Stop(Exception):
    pass


def row(path, s):
    """A list entry: path, type ('?': no file, directory or link, or not ours), device, inode, size, mtime, ctime, links."""
    m = s.st_mode
    kind = 'd' if stat.S_ISDIR(m) else 'l' if stat.S_ISLNK(m) else 'f' if stat.S_ISREG(m) else '?'
    return [path, kind if s.st_uid == os.getuid() else '?', s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink]


def scan(base, rel, stay=frozenset(), emit=None, stop=None):
    """Walk base/rel. `stay`: paths (relative to base) that keep their place. `stop`: end at the first entry changed later."""
    f, uid, dev = Facts(), os.getuid(), os.fstat(base).st_dev
    above = {k[:i] for k in stay for i, c in enumerate(k) if c == '/'}
    isdir, islnk, isreg = stat.S_ISDIR, stat.S_ISLNK, stat.S_ISREG

    def problem(path, why):
        if f.problem is None:
            f.problem = '%s: %s' % (why, ascii(path))

    def visit(dfd, name, path, s, stays, inside, depth):
        mode, t = s.st_mode, s.st_ctime
        if t > f.newest:
            f.newest = t
            if stop is not None and t > stop:
                raise Stop
        d = isdir(mode)
        if s.st_uid != uid:
            problem(path, 'not our file')
        if s.st_dev != dev:
            problem(path, 'on another file system')
            return
        if not (d or isreg(mode) or islnk(mode)):
            problem(path, 'a socket, fifo or device')
        stays = stays or path in stay
        if not stays and path not in above:
            f.n += 1
            f.bytes += s.st_blocks * 512
            if not inside:
                f.units.append(path)
                inside = True
            if emit:
                emit(row(path, s))
        if name == '.git' and not d and not stays:
            f.pointers.append(path)
        if not d:
            return
        if mode & 0o700 != 0o700:
            problem(path, 'a directory we may not read, write or enter')
        if depth > MAXDEPTH:
            problem(path, 'too deep')
            return
        try:
            fd = os.open(name, DIRF, dir_fd=dfd)
        except OSError as e:
            return problem(path, e.strerror)
        try:
            if os.fstat(fd).st_ino != s.st_ino:
                problem(path, 'replaced while we looked')
                return
            seen, sub = set(), path + '/'
            with os.scandir(fd) as it:
                for e in it:
                    n = e.name
                    if n == 'objects' or n == 'refs' or n == 'HEAD':
                        seen.add(n)
                    visit(fd, n, sub + n, e.stat(follow_symlinks=False), stays, inside, depth + 1)
            if not stays and (len(seen) == 3 or name == '.git' and 'objects' in seen):
                f.repos.append(path)
        except OSError as e:
            problem(path, e.strerror)
        finally:
            os.close(fd)

    parent = descend(base, rel.split('/')[:-1])
    try:
        name = rel.split('/')[-1]
        s = os.stat(name, dir_fd=parent, follow_symlinks=False)
        f.ino = s.st_ino
        try:
            visit(parent, name, rel, s, False, False, 0)
        except Stop:
            pass
    finally:
        os.close(parent)
    return f


class ListFile:
    """The written list: one JSON line per entry, then a last line that names the units. No last line = never acted on."""

    @staticmethod
    def write(dfd, name, make):
        """make(emit) scans and returns Facts; the list is on the disk when this returns."""
        fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600, dir_fd=dfd)
        with os.fdopen(fd, 'wb') as raw:
            with gzip.GzipFile(fileobj=raw, mode='wb', compresslevel=1, filename='') as z:
                f = make(lambda e: z.write(json.dumps(e).encode() + b'\n'))
                z.write(json.dumps({'units': f.units, 'n': f.n}).encode() + b'\n')
            raw.flush()
            os.fsync(raw.fileno())
        os.fsync(dfd)
        return f

    @staticmethod
    def read(dfd, name):
        """(units, entries); raises when the list is not whole."""
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=dfd)
        with os.fdopen(fd, 'rb') as raw, gzip.GzipFile(fileobj=raw) as z:
            try:
                rows = [json.loads(l) for l in z]
            except (OSError, EOFError, ValueError, zlib.error) as x:
                raise Refused('the list %s cannot be read: %s' % (name, x))
        end = rows.pop() if rows else None
        if not isinstance(end, dict) or end['n'] != len(rows):
            raise Refused('the list %s is not whole' % name)
        if set(end['units']) - {e[0] for e in rows}:
            raise Refused('the list %s has no line for one of its own folders' % name)
        if any(c in ('', '.', '..') for p in end['units'] + [e[0] for e in rows] for c in p.split('/')):
            raise Refused('the list %s holds a path that leaves its folder' % name)
        return end['units'], rows


def same(e, r, moved=False):
    """Is what stands there (r, its row) still what the list says (e)? A directory is its inode: its times move as its files go."""
    if r[1:4] != e[1:4] or r[1] == '?':
        return False
    if r[1] == 'd':
        return True
    # our own rename, and the removal of another name of the same file, move the ctime
    return r[4:6] == e[4:6] and (r[6] == e[6] or moved or r[7] < e[7])


def there(dfd, name):
    try:
        return os.stat(name, dir_fd=dfd, follow_symlinks=False)
    except FileNotFoundError:
        return None


def rename(sfd, sname, dfd, dname):
    """A rename that never replaces what stands at the new place, whoever put it there and when."""
    f = getattr(ctypes.CDLL(None, use_errno=True), 'renameat2', None)
    if f is None:
        raise Refused('this system has no rename that never replaces')
    if f(sfd, os.fsencode(sname), dfd, os.fsencode(dname), 1):    # 1: RENAME_NOREPLACE
        e = ctypes.get_errno()
        raise Refused('the place is taken: %s' % ascii(dname)) if e == errno.EEXIST else OSError(e, os.strerror(e))


def move(sfd, sname, dfd, dname, entry, moved=False):
    """Rename one listed entry (same disk, no copy) to a place that must be free."""
    s = there(sfd, sname)
    if s is None or not same(entry, row('', s), moved):
        raise Refused('changed since the list: %s' % ascii(entry[0]))
    rename(sfd, sname, dfd, dname)
    if not same(entry, row('', os.stat(dname, dir_fd=dfd, follow_symlinks=False)), True):
        rename(dfd, dname, sfd, sname)
        raise Refused('replaced while we moved it: %s' % ascii(entry[0]))


def compare(dfd, top, unit, entries):
    """The tree at dfd/top against the list of `unit`: ([paths that are gone], [(path, what is new or changed there)], its Facts)."""
    was, other = {e[0]: e for e in entries}, []

    def see(r):
        path = unit + r[0][len(top):]
        e = was.pop(path, None)
        if e is None or not same(e, r, moved=path == unit):
            other.append((path, 'new since the list' if e is None else 'changed since the list'))
    f = scan(dfd, top, emit=see)
    if f.problem:
        other.append((unit, f.problem))
    return list(was), other, f


def remove(dfd, top, unit, entries, moved=False, last=None):
    """Remove the listed tree `unit`, which stands at dfd/top. `entries`: the list's entries at or below unit, in list
    order (a directory before what is in it). `last`: a path that goes only when all before it went and nothing else is beside it. Returns (gone, [what
    stays and why])."""
    dirs = {e[0]: (e[2], e[3]) for e in entries if e[1] == 'd'}
    stack, gone, left = [], 0, []    # stack: the open directories from the unit down to the one we work in

    def parent(path):
        want = path.rpartition('/')[0]
        if stack and stack[-1][0] == want:
            return stack[-1][1]
        while stack and not want.startswith(stack[-1][0] + '/') and want != stack[-1][0]:
            os.close(stack.pop()[1])
        while not stack or stack[-1][0] != want:
            at, name, path = (stack[-1][1], want[len(stack[-1][0]) + 1:].split('/')[0], stack[-1][0] + '/') if stack else (dfd, top, '')
            fd = os.open(name, DIRF, dir_fd=at)
            stack.append((path + name if path else unit, fd))
            s = os.fstat(fd)
            if (s.st_dev, s.st_ino) != dirs.get(stack[-1][0]):
                os.close(stack.pop()[1])
                raise Refused('its directory was replaced')
        return stack[-1][1]

    try:
        for e in reversed(entries):
            path = e[0]
            try:
                if path == last and (left or os.listdir(parent(path)) != [path.rpartition('/')[2]]):
                    raise Refused('stays with the rest')
                if path == unit:
                    while stack:
                        os.close(stack.pop()[1])
                    at, name = dfd, top
                else:
                    at, name = parent(path), path.rpartition('/')[2]
                s = there(at, name)
                if s is None:
                    continue
                if not same(e, row(path, s), moved and path == unit):
                    raise Refused('changed since the list')
                if e[1] == 'd':
                    os.rmdir(name, dir_fd=at)
                else:
                    os.unlink(name, dir_fd=at)
                gone += 1
            except FileNotFoundError:
                continue
            except (OSError, Refused) as x:
                left.append((path, 'not empty' if isinstance(x, OSError) and x.errno == errno.ENOTEMPTY else str(x)))
    finally:
        while stack:
            os.close(stack.pop()[1])
    return gone, left


def forget(run_fd, names, subdir):
    """Drop a finished run's own files: its holding directory, which must be empty (rmdir fails if not), then its lists."""
    if there(run_fd, subdir) is not None:
        os.rmdir(subdir, dir_fd=run_fd)
    for n in names:
        os.unlink(n, dir_fd=run_fd)


# ---------------------------------------------------------------- somebody else's work in a tree

def git(where, *a, given=None, env=(), ok=(0,)):
    """git's answer; a failure or a word on stderr is a refusal."""
    rest = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    p = subprocess.run(['git', *where, *a], input=given, capture_output=True, timeout=120, env=dict(rest, LC_ALL='C', GIT_OPTIONAL_LOCKS='0', **dict(env)))
    if p.returncode not in ok or p.stderr:
        raise Refused('git %s failed: %s' % (a[0], p.stderr.decode('utf8', 'replace').strip()[:100]))
    return p.stdout


def pointer(base, path, f, lost=False):
    """Why base/path stays: a .git file or link in it is somebody's worktree, unless its target is in here too or gone. `lost`:
    gone is no excuse (a repository can be away for a moment, and wtprune has no holding area)."""
    for p in f.pointers:
        g = base + '/' + p
        with open(g, errors='surrogateescape') if not os.path.islink(g) else open(os.devnull) as h:
            t = os.readlink(g) if os.path.islink(g) else h.read(9999).strip().removeprefix('gitdir: ')
        t = os.path.realpath(os.path.join(os.path.dirname(g), t))
        if (lost or os.path.lexists(t)) and not t.startswith(base + '/' + path + '/'):
            return 'another repository\'s worktree is in it: ' + ascii(p)


def repository(base, f):
    """Why the tree stays: a repository in it that no test made."""
    if f.own is None:
        f.own = next((p for p in f.repos if not made_by_a_test(base + '/' + p)), '')
    if f.own:
        return 'a repository that no test made is in it: ' + ascii(f.own)


def made_by_a_test(gitdir):
    """Every commit object in it, reachable or not, is by a tester's address (none at all: nothing to lose)."""
    at = ['--git-dir=' + gitdir]
    env = {'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_NO_LAZY_FETCH': '1'}
    ids = [l.split()[0] for l in git(at, 'cat-file', '--batch-all-objects', '--batch-check', env=env).splitlines() if l.split()[1] == b'commit']
    if len(ids) > 500:
        return False
    text = git(at, 'cat-file', '--batch', given=b'\n'.join(ids) + b'\n', env=env) if ids else b''
    who = re.findall(rb'^(?:author|committer) .*<([^>\n]*)> \d+ [-+]\d+$', text, re.M)
    return len(who) >= 2 * len(ids) and all(a.decode('utf8', 'replace') in TESTERS for a in who)


# ---------------------------------------------------------------- wtprune's two acts

class Dirty(Refused):
    pass


def record_of(repo, path, head, dirty):
    """What `git worktree remove` asks before it removes, asked of git just before we do. Returns the worktree's record."""
    with open(path + '/.git') as h:
        rec = os.path.realpath(os.path.join(path, h.read(9999).strip().removeprefix('gitdir: ')))
    if os.path.dirname(rec) != os.path.realpath(repo + '/.git/worktrees'):
        raise Refused('not a worktree of this repository')
    with open(rec + '/gitdir') as h:
        if os.path.realpath(os.path.join(rec, h.read(9999).strip())) != path + '/.git':
            raise Refused('its record names another place')
    if os.path.lexists(rec + '/locked'):
        raise Refused('git worktree locked')
    if b'\n160000 ' in b'\n' + git(['-C', path], 'ls-files', '-s') or os.path.isdir(rec + '/modules') and os.listdir(rec + '/modules'):
        raise Refused('it has a submodule')
    if git(['-C', path], 'rev-parse', 'HEAD').decode().strip() != head:
        raise Refused('its HEAD moved after it was judged')
    if not dirty and git(['-C', path], 'status', '--porcelain', '--untracked-files=normal', '--ignore-submodules=none'):
        raise Dirty('it has modified or untracked files')
    return rec


def drop_record(repo, rec):
    """git forgets the one worktree that is gone. `git worktree prune` takes every record without a directory, so it runs
    only when ours is the only one."""
    def prune(*a):
        p = subprocess.run(['git', '-C', repo, 'worktree', 'prune', *a], capture_output=True, text=True, timeout=120, env=dict(os.environ, LC_ALL='C'))
        return [l for l in (p.stdout + p.stderr).splitlines() if l]
    gone = prune('-n', '-v')
    if len(gone) == 1 and gone[0].startswith('Removing worktrees/%s: ' % os.path.basename(rec)):
        gone = prune()
    if os.path.lexists(rec):
        print('  it is gone, but git keeps its record. Look, then run git worktree prune: %s' % '; '.join(gone))


def for_wtprune(root, name, head=None, saved=None):
    """The tree root/name goes, root being REPO/worktrees. wtprune has judged it: a worktree at commit `head`, or (None) a
    directory. `saved`: when its changes were copied; None: it must have none. True when all of it went."""
    worktree = head is not None
    parts, repo = name.split('/'), os.path.dirname(root)
    if not all(NAME.match(p) for p in parts) or len(parts) > 1 and not worktree:
        raise Refused('bad name %r' % name)
    if os.path.basename(root) != 'worktrees' or not os.path.isdir(repo + '/.git'):
        raise Refused('%s is not the worktrees/ of a repository' % root)
    fd = open_root(root)
    if mounts_under(root + '/' + name):
        raise Refused('a file system is mounted in it')
    at = descend(fd, parts[:-1])
    s = there(at, parts[-1])
    if s is None or not stat.S_ISDIR(s.st_mode):
        raise Refused('not a directory')
    if there(fd, '.wtprune.lists') is None:
        os.mkdir('.wtprune.lists', 0o700, dir_fd=fd)
    lists, lname = descend(fd, ['.wtprune.lists']), '%s-%s.gz' % ('_'.join(parts), stamp(time.time_ns(), 9))
    f = ListFile.write(lists, lname, lambda emit: scan(fd, name, emit=emit))
    own = name + '/.git'    # a worktree's own .git file goes last: until then git still knows the worktree
    if worktree and own in f.pointers:
        f.pointers.remove(own)
    why = f.problem or pointer(root, name, f, lost=True) or repository(root, f)
    if why:
        raise Refused(why)
    if saved is not None and f.newest > saved - 0.02:    # a file's time is the last clock tick, some ms back
        raise Refused('something in it changed after its changes were saved')
    rec = record_of(repo, root + '/' + name, head, saved is not None) if worktree else None
    entries = ListFile.read(lists, lname)[1]
    entries.sort(key=lambda e: 0 if e[0] == name else 1 if e[0] == own else 2)
    gone, left = remove(at, parts[-1], name, entries, last=own)
    for path, why in left[:5]:
        print('  stays: %s: %s' % (ascii(path), why))
    print('  %d of %d entries removed, list worktrees/.wtprune.lists/%s' % (gone, f.n, lname))
    if left and worktree and os.path.lexists(root + '/' + own):
        print('  git still knows it as a worktree: `git -C worktrees/%s checkout -- .` brings its tracked files back' % name)
    if rec and not left:
        drop_record(repo, rec)
    return not left


if __name__ == '__main__':
    a = sys.argv[1:]
    if not (len(a) == 3 and a[0] == '--dir' or a[:1] == ['--worktree'] and (len(a) == 4 or len(a) == 6 and a[4] == '--dirty' and re.match(r'\d+(\.\d+)?\Z', a[5]))):
        sys.exit('usage: saferemove.py --dir REPO/worktrees NAME | --worktree REPO/worktrees NAME HEAD [--dirty SAVED] (for scripts/wtprune)')
    try:
        sys.exit(0 if for_wtprune(a[1], a[2], *a[3:4], *map(float, a[5:])) else 1)
    except (Refused, OSError, subprocess.SubprocessError) as x:
        print('  refused: %s' % x)
        sys.exit(3 if isinstance(x, Dirty) else 1)

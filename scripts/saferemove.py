#!/usr/bin/env python3
"""saferemove.py: the ONE place in our clean-up tools that removes anything (D226).

Users: scripts/scratchprune (and through it scripts/tmpdir.sh's age prune) and scripts/wtprune --dir. They DECIDE; this
module acts. There is no rm, no shell, no recursive remove and no "find and delete" here or in them:
  * scan() walks a tree without following a link and reports every entry: path, type, device, inode, size, times, links.
  * a list of those entries is written to disk (ListFile) BEFORE anything moves or goes.
  * move() renames one listed entry into a holding area; remove() unlinks the files of a list one at a time, relative to an
    open directory, each re-checked just before; a directory goes by rmdir, which fails unless it is empty.
So what is not on the list, or is no longer what the list says, stays, and every folder above it stays with it.
Never chmod: a tree we may not read, write or enter is a PROBLEM, and a problem keeps the whole candidate.
What remains open: between the re-check and the unlink of ONE file there is no lock; the holding area is closed to others.

Command line, for wtprune only:  saferemove.py --worktrees-dir REPO/worktrees NAME
"""
import errno, gzip, json, os, re, stat, sys, time, zlib

NAME = re.compile(r'[A-Za-z0-9_][A-Za-z0-9_.-]*\Z')    # a candidate's name: one plain component
DIRF = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
MAXDEPTH = 200    # deeper is a problem (one open descriptor per level)


class Refused(Exception):
    pass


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

    def key(self):
        return (self.n, self.bytes, self.newest, self.ino, self.units, self.problem)


class Stop(Exception):
    pass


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
                emit([path, 'd' if d else 'l' if islnk(mode) else 'f', s.st_dev, s.st_ino, s.st_size,
                      s.st_mtime_ns, s.st_ctime_ns, s.st_nlink])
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
        return end['units'], rows


def same(e, s, moved=False):
    """Is what stands there (s) still what the list says (e)? A directory is its inode: its times move as its files go."""
    kind = 'd' if stat.S_ISDIR(s.st_mode) else 'l' if stat.S_ISLNK(s.st_mode) else 'f' if stat.S_ISREG(s.st_mode) else '?'
    if (kind, s.st_dev, s.st_ino, s.st_uid) != (e[1], e[2], e[3], os.getuid()):
        return False
    if kind == 'd':
        return True
    if (s.st_size, s.st_mtime_ns) != (e[4], e[5]):
        return False
    # our own rename, and the removal of another name of the same file, move the ctime
    return s.st_ctime_ns == e[6] or moved or s.st_nlink < e[7]


def there(dfd, name):
    try:
        return os.stat(name, dir_fd=dfd, follow_symlinks=False)
    except FileNotFoundError:
        return None


def move(sfd, sname, dfd, dname, entry, moved=False):
    """Rename one listed entry (same disk, no copy) to a place that must be free."""
    s = there(sfd, sname)
    if s is None or not same(entry, s, moved):
        raise Refused('changed since the list: %s' % ascii(entry[0]))
    if there(dfd, dname) is not None:
        raise Refused('the place is taken: %s' % ascii(dname))
    os.rename(sname, dname, src_dir_fd=sfd, dst_dir_fd=dfd)
    if not same(entry, os.stat(dname, dir_fd=dfd, follow_symlinks=False), True):
        os.rename(dname, sname, src_dir_fd=dfd, dst_dir_fd=sfd)
        raise Refused('replaced while we moved it: %s' % ascii(entry[0]))


def remove(dfd, top, unit, entries, moved=False):
    """Remove the listed tree `unit`, which stands at dfd/top. `entries`: the list's entries at or below unit, in list
    order (a directory before what is in it). Returns (gone, [what stays and why])."""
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
                if path == unit:
                    while stack:
                        os.close(stack.pop()[1])
                    at, name = dfd, top
                else:
                    at, name = parent(path), path.rpartition('/')[2]
                s = there(at, name)
                if s is None:
                    continue
                if not same(e, s, moved and path == unit):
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


def worktrees_dir(root, name):
    """wtprune --dir: the directory root/name, root being REPO/worktrees. wtprune has judged it."""
    if not NAME.match(name):
        raise Refused('bad name %r' % name)
    if os.path.basename(root) != 'worktrees' or not os.path.isdir(os.path.dirname(root) + '/.git'):
        raise Refused('%s is not the worktrees/ of a repository' % root)
    fd = open_root(root)
    if mounts_under(root + '/' + name):
        raise Refused('a file system is mounted in it')
    s = there(fd, name)
    if s is None or not stat.S_ISDIR(s.st_mode):
        raise Refused('not a directory')
    if there(fd, '.wtprune.lists') is None:
        os.mkdir('.wtprune.lists', 0o700, dir_fd=fd)
    lists, lname = descend(fd, ['.wtprune.lists']), '%s-%s.gz' % (name, time.strftime('%Y%m%dT%H%M%S'))
    f = ListFile.write(lists, lname, lambda emit: scan(fd, name, emit=emit))
    if f.problem:
        raise Refused(f.problem)
    gone, left = remove(fd, name, name, ListFile.read(lists, lname)[1])
    for path, why in left[:5]:
        print('  stays: %s: %s' % (ascii(path), why))
    print('  %d of %d entries removed, list worktrees/.wtprune.lists/%s' % (gone, f.n, lname))
    return 1 if left else 0


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[1] != '--worktrees-dir':
        sys.exit('usage: saferemove.py --worktrees-dir REPO/worktrees NAME (for scripts/wtprune --dir)')
    try:
        sys.exit(worktrees_dir(sys.argv[2], sys.argv[3]))
    except (Refused, OSError) as x:
        print('  refused, nothing more removed: %s' % x)
        sys.exit(1)

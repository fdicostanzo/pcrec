#!/usr/bin/env python3
"""tests/findings/analyzer_alloc.py -- every allocation of pcrec-analyze failed in turn (K250).

  analyzer_alloc.py ROOT WORKDIR CC

Builds analyze/ around the command line's injector (tests/core/alloc_inject.h,
cli_alloc_shim.c) and, for each form of the tool, fails allocation 1, 2, ...
until the run makes no more. Each trial must end with rc 2, the one message
and NOTHING on stdout: never a signal, never part of a bundle. (A file that
cannot be opened for want of memory is said by the form's own message, with the
path and that reason.)
Each form has a floor of allocations, so it cannot pass without reaching the
growth it is here for. Exit 1 on any failure.
"""
import concurrent.futures, os, subprocess, sys

MESSAGE = "pcrec-analyze: out of memory\n"
UNOPENED = "Cannot allocate memory"   # strerror, of the one fopen
JOBS = min(os.cpu_count() or 1, int(os.environ.get("ANALYZE_ALLOC_JOBS", "4")))
LIMIT = 20000   # no form's run allocates this often
SITES = 4       # the allocator's functions, each failed by some form


def build(root, work, cc):
    core = os.path.join(root, "tests/core")
    flags = [cc, "-O1", "-g", "-std=gnu11"]
    objs = []
    for src in ("analyze/main.c", "analyze/count.c", "shared/sha256.c", "shared/message.c"):
        objs.append(os.path.join(work, os.path.basename(src)[:-2] + ".o"))
        subprocess.run(flags + ["-include", os.path.join(core, "alloc_inject.h"), "-c", "-o", objs[-1],
                                os.path.join(root, src)], check=True)
    binary = os.path.join(work, "analyze_alloc")
    subprocess.run(flags + ["-o", binary, os.path.join(core, "cli_alloc_shim.c")] + objs, check=True)
    return binary


def run(binary, args, fail_at, site):
    """(returncode, stdout, stderr, the failed allocation's site or '')."""
    with open(site, "w"):
        pass
    r = subprocess.run(["bash", "-c", 'exec 3>"$0"; exec "$@"', site, binary] + args,
                       env=dict(os.environ, PCREC_FAIL_AT=str(fail_at)),
                       capture_output=True, timeout=60)
    with open(site) as f:
        return r.returncode, r.stdout, r.stderr.decode(errors="replace"), f.read().strip()


def forms(binary, work):
    """(label, argv, the rc of an unhindered run, the allocations it makes at least)."""
    def put(name, data):
        path = os.path.join(work, name)
        with open(path, "wb") as f:
            f.write(data)
        return path

    # over 64 KiB (the read buffer grows) of over 64 code points (the table grows)
    line = "".join(chr(c) for c in range(0x100, 0x150)) + "abc\n"
    text = put("sample.txt", (line * 500).encode())
    prov = ["--retrieved", "2026-12-24", "--source", "s", "--url", "u", "--ref", "r", "--license", "l",
            "--fidelity", "adapted", "--adaptation", "a"]
    scan = ["--name", "x", "--scan", "freq,cpfreq,bigram"] + prov

    def good(args, path):
        rc, out, err, _ = run(binary, args, 0, os.path.join(work, "site"))
        if rc or not out:
            sys.exit("FAIL: analyzer alloc: the unhindered run %s: rc %d, %s" % (args, rc, err))
        return put(path, out)

    parts = [good(scan + ["--shard", "%d/2" % k, text], "part%d.rxt" % k) for k in (1, 2)]
    whole = good(scan + [text], "whole.rxt")
    with open(whole, "rb") as f:
        body = f.read()
    head, rest = body.split(b"\n", 1)
    authored = put("authored.rxt", head + b"\n    include <default>\n    description |\n        two\n"
                   b"        lines\n" + rest +
                   b"            license-note n\n            attribution a\n")   # the fields no scan writes
    return [
        ("scan", scan + [text], 0, 15),
        ("scan of one shard", scan + ["--shard", "2/2", text], 0, 15),
        ("--merge", ["--merge", "--name", "x"] + parts, 0, 500),
        ("--check", ["--check", whole, text], 0, 250),
        ("--digest-only", ["--digest-only", text], 0, 3),
        ("--dump-doc", ["--dump-doc", authored], 0, 250),
    ]


def trial(binary, args, n, work):
    site = os.path.join(work, "site%d" % (n % (JOBS * 8)))
    rc, out, err, where = run(binary, args, n, site)
    if not where:
        return None
    said = err == MESSAGE or (err.startswith("pcrec-analyze: ") and UNOPENED in err)
    why = None
    if rc != 2 or not said or out:
        why = "allocation %d (%s): rc %d, message %r, %d bytes on stdout" % (n, where, rc, err, len(out))
    return where, err == MESSAGE, why


def main():
    root, work, cc = sys.argv[1:4]
    os.makedirs(work, exist_ok=True)
    binary = build(root, work, cc)
    failed, sites = False, set()
    with concurrent.futures.ThreadPoolExecutor(JOBS) as pool:
        for label, args, want_rc, floor in forms(binary, work):
            rc, out, err, _ = run(binary, args, 0, os.path.join(work, "site"))
            bad, done, total, said = [], False, 0, 0
            if rc != want_rc or not out:
                bad.append("the unhindered run: rc %d, message %r" % (rc, err))
            for first in range(1, LIMIT, JOBS * 8):
                for r in pool.map(lambda n: trial(binary, args, n, work), range(first, first + JOBS * 8)):
                    if r is None:
                        done = True
                        continue
                    if r[1]:
                        sites.add(r[0].strip())
                    total += 1
                    said += r[1]
                    if r[2]:
                        bad.append(r[2])
                if done or len(bad) > 8:
                    break
            else:
                bad.append("the run still allocates at %d: raise LIMIT" % LIMIT)
            if not bad and said < floor:
                bad.append("only %d allocations of its own failed (floor %d)" % (said, floor))
            for b in bad[:8]:
                print("FAIL: analyzer alloc: %s: %s" % (label, b))
            failed = failed or bool(bad)
            if not bad:
                print("PASS: analyzer alloc: %s: %d calls failed in turn, each rc 2, the message, empty stdout"
                      % (label, total))
    allocator = {s for s in sites if "analyze/count.c:" in s}
    if not failed and len(allocator) < SITES:
        print("FAIL: analyzer alloc: %d of the allocator's %d functions were failed: %s"
              % (len(allocator), SITES, sorted(sites)))
        failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

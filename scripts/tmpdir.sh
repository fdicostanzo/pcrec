# scripts/tmpdir.sh — the ONE definition of pcrec's temporary-file root.
#
# Why (Frank 2026-10-28): /tmp on the Linux dev box is a small RAM tmpfs with a
# per-user quota; killed mech runs and lane scratch filled it and a `make test`
# went red with gcc "Disk quota exceeded". /var/tmp is on the disk.
#
# PCREC_TMPDIR  the root; default /var/tmp/pcrec-<user> (per user, mode 0700,
#               created on first use). Override with PCREC_TMPDIR=...
# TMPDIR        forced to PCREC_TMPDIR for everything sourcing this file (a
#               caller's TMPDIR=/tmp does NOT win; the override is PCREC_TMPDIR).
#               The Makefile gets the same value via `sh scripts/tmpdir.sh
#               --print` and exports it to every recipe.
# scratch/<lane>/  lane scratch (docs/dev/lanes/BOILERPLATE.md).
#
# Sourced (POSIX sh, no bashisms) it sets and exports the two variables and
# defines pcrec_tmp_prune; executed with --print it prints the root (created);
# executed with --prune [DAYS] it runs the prune.
#
# PRUNE: removes entries in which nothing changed for PCREC_TMP_PRUNE_DAYS
# (UNMEASURED default 3 days; nobody has measured how long a legitimate run
# keeps scratch) and that no process has as cwd, open or running. "Changed" is
# ctime: a copied or unpacked tree brings its old mtimes along. Candidates are
# the root's direct children and, inside scratch/, its direct children. It
# touches nothing outside the root, never the root's 'ref' child (the read-only
# PCRE2 reference copy; [TMP-PRUNE-REF]), and refuses an empty / relative / "/"
# root and one with a newline in its name.
# A GUARD THAT CANNOT LOOK ANSWERS "KEEP" (reviews r285, r288). Each entry is
# judged once, as it stands: a directory that cannot be read, a socket file (its
# listener shows no path), a process list that did not reach its end (no /proc:
# the Mac), a name the list cannot spell (a newline) all keep the entry. What
# was expired but kept that way, or would not go, is said in ONE line on stderr;
# a clean prune is silent.
# NOT SEEN: a process whose /proc entry we may not read. That is other users'
# (the root is mode 0700) and those of our own that dropped or hold privileges
# (prctl non-dumpable, a capability). They cannot keep everything instead: the
# session's own `systemd --user` and `(sd-pam)` are always two of them.

pcrec_tmp_root() {
    if [ -z "${PCREC_TMPDIR:-}" ]; then
        PCREC_TMPDIR=/var/tmp/pcrec-$(id -un)
    fi
    ( umask 077; mkdir -p "$PCREC_TMPDIR" ) 2>/dev/null
    export PCREC_TMPDIR
}

# _pp_judge ENTRY: sets _pp_v to `free`, `used`, or anything else = could not tell
_pp_judge() {
    # r = something changed lately, s = a socket file, ? = find could not look everywhere
    _pp_v=$(find "$1" -ctime "-$_pp_days" -printf r -quit -o -type s -printf s 2>/dev/null || echo '?')
    case "$_pp_v" in *r*) _pp_v=used; return ;; ?*) return ;; esac
    case "$1" in *"
"*) return ;; esac
    # Every link of every process, and find's errors among them (it flushes its output before each). /proc/self/cwd is
    # named LAST: its line proves that find saw /proc and got to the end. Processes that ended or that we may not read
    # are normal; any other error is not. (find, not readlink: uutils readlink drops all but one operand)
    _pp_v=$(LC_ALL=C find /proc/[0-9]*/cwd /proc/[0-9]*/exe /proc/[0-9]*/fd/ /proc/self/cwd -maxdepth 1 -type l -printf '%l\t%p\n' 2>&1 |
        _PP_E=$1 LC_ALL=C awk '
            BEGIN { e = ENVIRON["_PP_E"] }
            index($0, e "/") == 1 || index($0, e "\t") == 1 { held = 1 }
            /^find: / && !/: (No such file or directory|No such process|Permission denied)$/ { blind = 1 }
            { last = /\t\/proc\/self\/cwd$/ }
            END { print held ? "used" : last && !blind ? "free" : "blind" }')
}

pcrec_tmp_prune() {
    _pp_days=${1:-${PCREC_TMP_PRUNE_DAYS:-3}}    # UNMEASURED default
    case "${PCREC_TMPDIR:-}" in /?*) ;; *) return 0 ;; esac
    case "$_pp_days" in *[!0-9]*) echo "tmpdir.sh: prune: '$_pp_days' is not a number of days; nothing pruned" >&2; return 0 ;; esac
    # the PHYSICAL root: /proc spells every path that way. The x keeps a newline at its end.
    _pp_root=$(cd "$PCREC_TMPDIR" 2>/dev/null && pwd -P && echo x) || return 0
    _pp_root=${_pp_root%??}
    case "$_pp_root" in /|//|'') return 0 ;; *"
"*) echo "tmpdir.sh: prune: a newline in the root's name; nothing pruned" >&2; return 0 ;; esac
    _pp_left=0 _pp_first=
    for _pp_e in "$_pp_root"/* "$_pp_root"/scratch/*; do
        [ -e "$_pp_e" ] || continue
        [ "$_pp_e" = "$_pp_root/scratch" ] && continue
        [ "$_pp_e" = "$_pp_root/ref" ] && continue    # the read-only PCRE2 reference copy
        case "$_pp_e" in "$_pp_root"/scratch/*) [ -h "$_pp_root/scratch" ] && continue ;; esac    # a linked scratch/ is outside
        _pp_judge "$_pp_e"
        [ "$_pp_v" = used ] && continue
        if [ "$_pp_v" = free ]; then
            # Only now open its directories (read-only trees). Neither command follows a link or enters another mount.
            find "$_pp_e" -xdev -type d ! -perm -u=rwx -exec chmod u+rwx {} \; 2>/dev/null
            rm -rf --one-file-system --preserve-root=all "$_pp_e" 2>/dev/null
        fi
        if [ -e "$_pp_e" ] || [ -h "$_pp_e" ]; then
            _pp_left=$((_pp_left + 1)); [ -n "$_pp_first" ] || _pp_first=$_pp_e
        fi
    done
    [ "$_pp_left" = 0 ] || printf 'tmpdir.sh: prune: %s expired entries kept (could not be checked or removed), first: %s\n' \
        "$_pp_left" "$(printf '%s' "$_pp_first" | tr '\n' '?')" >&2
}

pcrec_tmp_root
TMPDIR=$PCREC_TMPDIR
export TMPDIR

case "${1:-}" in
    --print) [ "${0##*/}" = tmpdir.sh ] && echo "$PCREC_TMPDIR" ;;
    --prune) [ "${0##*/}" = tmpdir.sh ] && pcrec_tmp_prune "${2:-}" ;;
esac

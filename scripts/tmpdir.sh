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
# PRUNE: removes entries older than PCREC_TMP_PRUNE_DAYS (UNMEASURED default 3
# days; nobody has measured how long a legitimate run keeps scratch) that hold
# no recent file and that no process has as cwd, open or running. Candidates are
# the root's direct children and, inside scratch/, its direct children. It
# touches nothing outside the root, never the root's 'ref' child (the read-only
# PCRE2 reference copy; [TMP-PRUNE-REF]), and refuses an empty / relative / "/"
# root.
# A GUARD THAT CANNOT LOOK ANSWERS "KEEP" (review r285): an entry that still
# cannot be read after its directories were opened, a process list that does not
# show the prune's own open file (no /proc: the Mac), a name the list cannot
# spell (a newline) and an unreadable day count all keep the entry. What was
# expired but kept that way, or would not go, is said in ONE line on stderr; a
# clean prune is silent. An unreadable entry that turns out to be in use keeps
# the owner bits it was opened with. Not seen: processes of other users (the
# root is mode 0700).

pcrec_tmp_root() {
    if [ -z "${PCREC_TMPDIR:-}" ]; then
        PCREC_TMPDIR=/var/tmp/pcrec-$(id -un)
    fi
    ( umask 077; mkdir -p "$PCREC_TMPDIR" ) 2>/dev/null
    export PCREC_TMPDIR
}

# _pp_recent ENTRY: 0 = holds a recent file, 1 = looked everywhere and it does not, 2 = could not look
_pp_recent() {
    if _pp_f=$(find "$1" -mtime "-$_pp_days" -print -quit 2>/dev/null); then
        [ -n "$_pp_f" ]
    else
        [ -n "$_pp_f" ] || return 2
    fi
}

# _pp_held ENTRY: 0 = a process has it as cwd, open or running, 1 = looked and none has, else could not look.
# The list is fresh at each call. find's own stdout is $_pp_busy, so a list without that path is blind.
# (find, not readlink: uutils readlink drops all but one operand)
_pp_held() {
    case "$1" in *"
"*) return 2 ;; esac
    find /proc/self/fd/ /proc/[0-9]*/cwd /proc/[0-9]*/exe /proc/[0-9]*/fd/ -maxdepth 1 -type l -printf '%l\n' 2>/dev/null > "$_pp_busy"
    _PP_E=$1 _PP_B=$_pp_busy LC_ALL=C awk '
        BEGIN { p = ENVIRON["_PP_E"]; b = ENVIRON["_PP_B"] }
        $0 == b { seen = 1 }
        index($0, p) == 1 { c = substr($0, length(p) + 1, 1); if (c == "" || c == "/") held = 1 }
        END { exit held ? 0 : seen ? 1 : 2 }' "$_pp_busy"
}

pcrec_tmp_prune() {
    _pp_root=${PCREC_TMPDIR:-}
    _pp_days=${1:-${PCREC_TMP_PRUNE_DAYS:-3}}    # UNMEASURED default
    case "$_pp_root" in /?*) ;; *) return 0 ;; esac
    case "$_pp_days" in *[!0-9]*) echo "tmpdir.sh: prune: '$_pp_days' is not a number of days; nothing pruned" >&2; return 0 ;; esac
    # the PHYSICAL root: /proc spells every path that way
    _pp_root=$(cd "$_pp_root" 2>/dev/null && pwd -P) || return 0
    case "$_pp_root" in /|//|'') return 0 ;; esac
    _pp_busy=$(mktemp "$_pp_root/.busy.XXXXXX") || return 0
    _pp_left=0 _pp_first=
    for _pp_e in "$_pp_root"/* "$_pp_root"/scratch/*; do
        [ -e "$_pp_e" ] || continue
        [ "$_pp_e" = "$_pp_root/scratch" ] && continue
        [ "$_pp_e" = "$_pp_root/ref" ] && continue    # the read-only PCRE2 reference copy
        case "$_pp_e" in "$_pp_root"/scratch/*) [ -h "$_pp_root/scratch" ] && continue ;; esac    # a linked scratch/ is outside
        # As it stands: a recent file or a process keeps the entry, modes untouched.
        _pp_recent "$_pp_e" && continue
        _pp_held "$_pp_e" && continue
        # Open its directories (old read-only trees), then ask both guards
        # AGAIN: only two clear "no"s remove. find does not follow symlinks, so
        # nothing outside the entry is chmod'ed; \; runs before the descent, so
        # an unreadable directory is opened too.
        find "$_pp_e" -type d ! -perm -u=rwx -exec chmod u+rwx {} \; 2>/dev/null
        _pp_r=0; _pp_recent "$_pp_e" || _pp_r=$?
        [ "$_pp_r" = 0 ] && continue
        _pp_h=0; _pp_held "$_pp_e" || _pp_h=$?
        [ "$_pp_h" = 0 ] && continue
        [ "$_pp_r$_pp_h" = 11 ] && rm -rf -- "$_pp_e" 2>/dev/null
        if [ -e "$_pp_e" ] || [ -h "$_pp_e" ]; then
            _pp_left=$((_pp_left + 1)); [ -n "$_pp_first" ] || _pp_first=$_pp_e
        fi
    done
    [ "$_pp_left" = 0 ] || printf 'tmpdir.sh: prune: %s expired entries kept (could not be checked or removed), first: %s\n' \
        "$_pp_left" "$(printf '%s' "$_pp_first" | tr '\n' '?')" >&2
    rm -f "$_pp_busy"
}

pcrec_tmp_root
TMPDIR=$PCREC_TMPDIR
export TMPDIR

case "${1:-}" in
    --print) [ "${0##*/}" = tmpdir.sh ] && echo "$PCREC_TMPDIR" ;;
    --prune) [ "${0##*/}" = tmpdir.sh ] && pcrec_tmp_prune "${2:-}" ;;
esac

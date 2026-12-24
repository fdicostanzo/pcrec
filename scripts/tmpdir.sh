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
# PRUNE: entries in which nothing changed (ctime) for PCREC_TMP_PRUNE_DAYS (UNMEASURED default 3 days; nobody has
# measured how long a legitimate run keeps scratch) go. Candidates are the root's direct children and scratch/'s, never
# 'ref' (the read-only PCRE2 reference copy; [TMP-PRUNE-REF]) or a dot name. Since D226 this file only asks:
# `scratchprune --age DAYS --apply --quiet` decides, moves them to its holding area (undo) and deletes them a day later,
# by list, never recursively. What keeps an entry, and which roots are refused: docs/dev/cleanup/scratchprune.md. A clean
# prune is silent; what was expired but could not be checked or removed is said in ONE line on stderr.

pcrec_tmp_root() {
    if [ -z "${PCREC_TMPDIR:-}" ]; then
        PCREC_TMPDIR=/var/tmp/pcrec-$(id -un)
    fi
    ( umask 077; mkdir -p "$PCREC_TMPDIR" ) 2>/dev/null
    export PCREC_TMPDIR
}

# Where this file is: bash says it when sourced; a plain sh knows only when it runs this file itself.
_pp_self=${BASH_SOURCE:-$0}
case "$_pp_self" in /*) ;; *) _pp_self=$PWD/$_pp_self ;; esac

pcrec_tmp_prune() {
    _pp_tool=${_pp_self%/*}/scratchprune
    if [ "${_pp_self##*/}" != tmpdir.sh ] || [ ! -f "$_pp_tool" ]; then
        echo "tmpdir.sh: prune: scratchprune not found beside this file; nothing pruned" >&2; return 0
    fi
    python3 -I "$_pp_tool" --age "${1:-${PCREC_TMP_PRUNE_DAYS:-3}}" --apply --quiet || :
}

pcrec_tmp_root
TMPDIR=$PCREC_TMPDIR
export TMPDIR

case "${1:-}" in
    --print) [ "${0##*/}" = tmpdir.sh ] && echo "$PCREC_TMPDIR" ;;
    --prune) [ "${0##*/}" = tmpdir.sh ] && pcrec_tmp_prune "${2:-}" ;;
esac

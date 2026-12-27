# tests/lib/sedi.sh -- sourced, never run: in-place editing that GNU and BSD tools both do (K270).
# GNU `sed -i SCRIPT FILE` reads as a backup suffix on BSD sed, so no script here uses `-i` without
# an attached suffix (tests/lib/run_gen_timeout_tests.sh section 9 holds it). No temp file, no
# removal; the file keeps its mode. Text only (NUL bytes are lost). A failed command leaves FILE alone.
# Unlike GNU `-i` it writes THROUGH a symlink or hard link and fails on a read-only file.
#
#   inplace FILE CMD [ARG..]      FILE becomes the stdout of `CMD ARG.. FILE`
#   sedi [SED-OPTS] SCRIPT FILE   inplace with sed, ONE file (the SCRIPT must still be one both seds accept)
inplace() {
    local f=$1 out
    shift
    out=$("$@" "$f" && printf x) || return
    printf '%s' "${out%x}" > "$f"
}
sedi() {
    local f=${!#}
    # ONE file: a second one would be read as input and written into the last, silently
    [ $# -ge 2 ] && [ ! -f "${@:$#-1:1}" ] || { echo "sedi: one SCRIPT and ONE file: $*" >&2; return 2; }
    inplace "$f" sed "${@:1:$#-1}"
}

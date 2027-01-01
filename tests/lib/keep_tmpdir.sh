# tests/lib/keep_tmpdir.sh -- SOURCED: scripts/tmpdir.sh for a script that a wrapper hands a scratch TMPDIR
# (the mech matrix's $work, a SAB_REACH's $REACH_TMP, run_g2.sh's). The shell twin of pcrec_tmproot.py: the root
# is a FLOOR, not a destination -- a caller TMPDIR under it is kept; unset or outside (the Mac's /var/folders,
# /tmp) becomes the root. A script nobody hands a directory to sources scripts/tmpdir.sh itself.
_kt_caller=${TMPDIR:-}
. "$(dirname "${BASH_SOURCE[0]}")/../../scripts/tmpdir.sh"
_kt_root=$PCREC_TMPDIR
case $_kt_caller in
    */..|*/../*) ;;
    "$_kt_root"|"$_kt_root"/*) TMPDIR=$_kt_caller ;;
esac

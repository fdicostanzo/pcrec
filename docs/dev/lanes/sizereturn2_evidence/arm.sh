# the arm's own lines, cut from the suite ($1) and run on one artifact ($2, its stderr $2.err)
stamp() { grep -oE "^#define RX_$1 .*" "$2" 2>/dev/null | head -1 | sed "s/^#define RX_$1 //" | tr -d '"'; }
art="$2"; p=witness; n_sel_cross=0; sel_ex=""; sel=$(stamp ENGINE_SEL "$art"); eng=$(stamp ENGINE "$art"); vmpf=$(stamp VM_PREFILTER "$art"); lang=$(stamp VM_PREFILTER_LANG "$art")
eval "$(sed -n '/^        case "\$sel" in$/,/^        esac$/p' "$1" | awk '/case "\$sel" in/{n++} n==2')"
echo "sel=$sel vmpf=$vmpf cross=$n_sel_cross $sel_ex"

"""lane capdesign: the C fact's values (recount.tsv `offsets`, printed by today's --emit-facts) of every admitted pattern against
libpcre2, through fixcap_fact.py's oracle (three match loops). cfact_oracle.py recount.tsv OUT.tsv; then `fixcap_fact.py oracle OUT.tsv HAND`."""
import csv, sys
csv.field_size_limit(1 << 24)
w = open(sys.argv[2], "w"); w.write("verdict reason groups how origin enc flags ncaps pattern_esc\n".replace(" ", "\t"))
for r in csv.DictReader(open(sys.argv[1]), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r["engine"] == "vm" and r["why"].startswith("capture group") and r["trial_engine"] == "dfa" and "u" not in r["flags"]:
        g = ",".join(x.split("=", 1)[1] for x in r["offsets"].split(";"))
        w.write("\t".join(["admit", "", g, "c", r["src"], r["enc"], r["flags"], r["ncaps"], r["pattern_esc"]]) + "\n")

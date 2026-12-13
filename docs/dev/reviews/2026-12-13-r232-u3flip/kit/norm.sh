#!/bin/bash
# kit/norm.sh FILE: rewrite the abi number ONLY on lines that name the abi
# (provenance "(abi N)", PCREC_RX_ABI_H guard/#error, ".abi = N").
sed -E -e '/\(abi [0-9]+\)|PCREC_RX_ABI_H|\.abi *=/ s/\b11[67]\b/ABI/g' "$1"

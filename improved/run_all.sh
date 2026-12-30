#!/bin/sh
# Usage: sh run_all.sh <article.pdf> <bls 2010-20.zip> <db_17_0.zip> <folder of GPML 3.2, unpacked>
# PYTHON and OCTAVE name the programs (default: python3; octave-cli; for a conda environment: OCTAVE="conda run -n octave octave-cli"). About ten minutes, most of it for Table 2.
set -e
[ $# -eq 4 ] || { echo "four inputs are needed (the article PDF, the BLS zip, the O*NET zip, the GPML folder): see the first lines of this script and ../README.md"; exit 1; }
[ -f "$1" ] || { echo "missing: the article PDF ($1). Not in this repository. Get it from the publisher or the second author's page: see ../README.md"; exit 1; }
[ -f "$2" ] || { echo "missing: the BLS file 2010-20.zip ($2). Not in this repository. Download it in a browser from https://www.bls.gov/emp/projections-archive/2010-20.zip"; exit 1; }
[ -f "$3" ] || { echo "missing: the O*NET file db_17_0.zip ($3). Not in this repository. Download it from https://www.onetcenter.org/dl_files/db_17_0.zip"; exit 1; }
[ -d "$4" ] || { echo "missing: the unpacked GPML 3.2 folder ($4). Not in this repository. Download it from http://gaussianprocess.org/gpml/code/matlab/release/oldcode.html"; exit 1; }
here=$(cd "$(dirname "$0")" && pwd); out="$here/out"; mkdir -p "$out"
PY=${PYTHON:-python3}; OC=${OCTAVE:-octave-cli}; export PYTHONDONTWRITEBYTECODE=1
gpml=$(cd "$4" && pwd); need() { [ -s "$1" ] || { echo "stopped: $1 was not made"; exit 1; }; }; quiet() { grep -v "Function evaluation\|Linesearch\|warning\|^    startup\|04_classifier.m at line" || true; }
cd "$here/code"
abs() { case "$1" in /*) echo "$1";; *) echo "$OLDPWD/$1";; esac; }
pdf=$(abs "$1"); bls=$(abs "$2"); onet=$(abs "$3")
$PY 01_parse_appendix.py "$pdf" "$out/appendix_a.csv" | tee "$out/01_appendix_checks.txt"
$PY 02_features.py "$onet" "$bls" "$out/appendix_a.csv" "$out/features_levels_as_given.csv" --keep-not-relevant > "$out/02_features_levels_as_given_checks.txt"
$PY 02_features.py "$onet" "$bls" "$out/appendix_a.csv" "$out/features.csv" | tee "$out/02_features_checks.txt"
$PY 03_shares.py "$out/appendix_a.csv" "$bls" "$out/appendix_a.csv" "$out/shares_printed_probabilities.csv" | tee "$out/03_shares_printed_probabilities.txt"
$OC --norc "$here/code/04_classifier.m" "$gpml" "$out/features.csv" "$out/appendix_a.csv" "$out" predict 2>&1 | quiet | tee "$out/04_classifier.txt"
need "$out/probabilities_main.csv"
$OC --norc "$here/code/04_classifier.m" "$gpml" "$out/features_levels_as_given.csv" "$out/appendix_a.csv" "$out" predict as_given 2>&1 | quiet | tee "$out/04_classifier_levels_as_given.txt"
need "$out/probabilities_as_given.csv"
$PY 05_compare.py "$bls" "$out/appendix_a.csv" "$out"
$PY 06_printed_precision.py "$bls" "$out/appendix_a.csv" "$out/probabilities_ard.csv" "$out/shares_ard_two_decimals.csv"
$PY "$here/test/second_route.py" "$onet" "$bls" "$out/appendix_a.csv" "$out" | tee "$out/second_route.txt"
$OC --norc "$here/code/04_classifier.m" "$gpml" "$out/features.csv" "$out/appendix_a.csv" "$out" table2 2>&1 | quiet
need "$out/table2.csv"
cat "$out/table2.csv"

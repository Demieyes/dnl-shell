#!/bin/sh
# The whole upload build, simulate, weigh (weigh.py), then write the upload files.
# Run from the math-sdk folder:  sh games/dnl_seven_husbands/run_all.sh
PY=${PY:-python}
G=games/dnl_seven_husbands
$PY $G/run.py publish noopt notest || exit 1
$PY $G/weigh.py || exit 1
$PY $G/run.py publish nosims noopt

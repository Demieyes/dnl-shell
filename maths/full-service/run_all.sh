#!/bin/sh
# The whole upload build, simulate, weigh (weigh.py), then write the upload files.
# Run from the math-sdk folder:  sh games/dnl_full_service/run_all.sh
PY=${PY:-python}
G=games/dnl_full_service
$PY $G/run.py publish noopt notest || exit 1
$PY $G/weigh.py || exit 1
$PY $G/run.py publish nosims noopt

#!/bin/sh
# The whole upload build: simulate, weigh (weigh.py), then the upload files and the SDK's checks.
# Run from the math-sdk folder:  sh games/dnl_ribbit_ronin/run_all.sh
PY=${PY:-python}
G=games/dnl_ribbit_ronin
$PY $G/run.py || exit 1
$PY $G/weigh.py || exit 1
$PY $G/calm_tease.py $G/library/publish_files || exit 1
$PY $G/run.py finish

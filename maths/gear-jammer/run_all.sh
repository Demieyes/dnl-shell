#!/bin/sh
# The whole upload build, one mode at a time so a mode that fails to converge is retried
# on its own. Run from the math-sdk folder:  sh games/dnl_gear_jammer/run_all.sh
PY=${PY:-python}
G=games/dnl_gear_jammer
[ -n "$SKIPSIMS" ] || $PY $G/run.py publish noopt notest || exit 1
$PY $G/measure_all.py || exit 1
for mode in base boost attack spins swarm super ultra; do
  ok=0
  for try in 1 2 3; do
    if $PY $G/run.py nosims only=$mode; then ok=1; break; fi
    echo "optimiser failed for $mode (try $try)"
  done
  [ $ok = 1 ] || { echo "GAVE UP on $mode"; exit 1; }
  echo "DONE $mode"
done
$PY $G/run.py publish nosims noopt

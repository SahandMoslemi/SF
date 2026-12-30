#!/bin/bash
# Three different games play themselves at the same time. Pictures: Build/SelfPlay/result/<number>
cd "$(dirname "$0")/SpaceFarm/Build/SelfPlay" && rm -rf result
bad=0; ids=()
for s in ${*:-5 6 7}; do
  timeout 300 ./SpaceFarm.exe -seed $s -screen-fullscreen 0 -screen-width 1600 -screen-height 740 -logFile player$s.log > /dev/null 2>&1 & ids+=($!)
done
for i in "${ids[@]}"; do wait $i || bad=1; done
for f in result/*/result.txt; do echo "== $f: $(grep -c ^PASS $f) passed"; grep -v ^PASS $f; done
exit $bad

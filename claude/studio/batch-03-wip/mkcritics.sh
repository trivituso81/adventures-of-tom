#!/bin/bash
# usage: mkcritics.sh <id> <pic> <outdir> "<words>" [failed...] -- passed...
cd /home/claude/adventures-of-tom
id=$1; pic=$2; out=$3; words=$4; shift 4
failed=(); passed=(); mode=f
for a in "$@"; do if [ "$a" = "--" ]; then mode=p; elif [ $mode = f ]; then failed+=("$a"); else passed+=("$a"); fi; done
T="the catridge blow is waaay to big and hes just holding it in his arms; looks like hes kissing or blowing on its side; hold it in both hands, the blown in end facing up; cartridge matches the NES original, sticker the right way, in my game's visual identity; from a distance it looks too black inside the cartridge; the expressions are so outlandishly cartoonish and sometimes scary that's disturbing and loses the look and feel of the game"
for c in c1 c2; do
 python3 -I tools/polish/picbrief.py --pic "$pic" --id "$id" --move "${MOVE:-Cartridge Blow}" --words "$words" --tom "${TOM:-$T}" ${failed:+--failed "${failed[@]}"} ${passed:+--passed "${passed[@]}"} --out $out/$c 2>&1 | tail -1
done

#!/bin/sh
# film.sh <folder in renders/valley2> <w> <h> <samples> <wide|tall> <film|depth> [frames]
D="$(cd "$(dirname "$0")/.." && pwd -W)"; O="$D/renders/valley2/$1"; shift
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b "$D/renders/valley2/valley.blend" -P "$D/roof/shoot_film.py" -- "$O" "$@" 2>&1 | grep -E "^done|Error|Traceback|File "

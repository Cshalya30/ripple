#!/bin/sh
# shoot.sh <folder in renders/roof> <w> <h> <samples> <views>
D="$(cd "$(dirname "$0")/.." && pwd -W)"; O="$D/renders/roof/$1"; shift; mkdir -p "$O"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b "$D/renders/valley2/valley.blend" -P "$D/roof/shoot_roof.py" -- "$O" "$@" 2>&1 | grep -E "^done|Error|error|Traceback|File "

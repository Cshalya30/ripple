#!/bin/sh
# valley.sh build | valley.sh shoot <name> <w> <h> <samples> [phone]
D="$(cd "$(dirname "$0")/.." && pwd -W 2>/dev/null || pwd)"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
if [ "$1" = build ]; then "$B" -b --factory-startup -P "$D/scripts/scene_valley.py" -- "$D/renders/valley"
else "$B" -b "$D/renders/valley/valley.blend" -P "$D/scripts/shoot_valley.py" -- "$D/renders/valley/$2.png" "$3" "$4" "$5" $6; fi

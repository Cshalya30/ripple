#!/bin/sh
# hall.sh <out.png> <w> <h> <samples> <view,view>: build the hall and draw quick looks of it
D="$(cd "$(dirname "$0")" && pwd -W)"; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P "$D/hall.py" -- "$D/hall.blend" "$@" 2>&1 | grep -E "^objects|Error|Traceback|File |line "

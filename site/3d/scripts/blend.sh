#!/bin/sh
# blend.sh <script> <out folder in renders/valley2> <args...>: run one of the valley's camera scripts
D="$(cd "$(dirname "$0")/.." && pwd -W 2>/dev/null || pwd)"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; P="$1"; O="$2"; shift 2; mkdir -p "$D/renders/valley2/$O"
"$B" -b "$D/renders/valley2/valley.blend" -P "$D/scripts/$P" -- "$D/renders/valley2/$O" "$@" 2>&1 | grep -E "^done|Error|error|Traceback|File "

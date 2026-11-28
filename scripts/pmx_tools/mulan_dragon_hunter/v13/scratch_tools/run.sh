#!/bin/bash
# usage: [WORK=<scratch folder>] bash run.sh <tag> [stages] [shots]
#   -> builds into $WORK/out/, log $WORK/build/<tag>.log, sheet $WORK/view/<tag>.jpg (WORK defaults to $TEMP/mulan13)
W="${WORK:-${TEMP:-/tmp}/mulan13}"
V="E:/code/othercode/ripper_tpose/scripts/pmx_tools/mulan_dragon_hunter/v13"
TAG="${1:-t}"
STAGES="${2:-head}"
SHOTS="${3:-head}"
mkdir -p "$W/out/r" "$W/build" "$W/view"
cd "$W" || exit 1
rm -f "$W"/out/r/*.png
"/d/Program Files/blender-3.6.15-windows-x64/blender.exe" -b --python "$V/build.py" -- --out "$W/out" --stages "$STAGES" --shots "$SHOTS" ${EXTRA} > "$W/build/$TAG.log" 2>&1
grep -E "^PART|^BASE|^DONE|Error|Traceback|File \"E:|Exception|^STAGE|^WARN" "$W/build/$TAG.log" | head -60
python -I "$V/scratch_tools/search/sheet.py" "$W/view/$TAG.jpg" ${CELL:-640} ${COLS:-3} "$W"/out/r/*.png

#!/bin/sh
# Rebuild every character and the art lab
cd "$(dirname "$0")" && /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python build.py 2>&1 | grep -E "MODEL|WROTE|Error|error|line [0-9]" ; python3 lab.py && python3 into_game.py

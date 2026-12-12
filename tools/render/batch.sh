#!/bin/bash
cd /home/claude/ss/render
for v in night paper signal rescue; do python3 slate3d.py shot=hero variant=$v res=1.1 spp=48 out=$PWD/f_hero_$v.png 2>&1 | grep -E "RENDERED|Error|Traceback"; done
python3 slate3d.py shot=back variant=night res=1.0 spp=48 out=$PWD/f_back.png 2>&1 | grep -E "RENDERED|Error|Traceback"
python3 slate3d.py shot=group res=1 spp=48 out=$PWD/f_group.png 2>&1 | grep -E "RENDERED|Error|Traceback"
python3 slate3d.py shot=macro variant=night res=1 spp=64 out=$PWD/f_macro.png 2>&1 | grep -E "RENDERED|Error|Traceback"
python3 slate3d.py shot=spin variant=signal spp=24 n=36 out=$PWD/spin/s.png 2>&1 | grep -E "RENDERED|Error|Traceback"
echo ALLDONE

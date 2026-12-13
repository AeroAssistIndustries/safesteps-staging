#!/bin/bash
cd /home/claude/ss/render
run(){ python3 slate3d.py "$@" 2>&1 | grep -E "RENDERED|Error|Traceback"; }
run shot=nursery variant=paper res=1 spp=72 out=$PWD/f_nursery.png
run shot=pet variant=signal res=1 spp=64 out=$PWD/f_pet.png
run shot=kit variant=signal res=1 spp=56 out=$PWD/f_kit.png
run shot=box variant=night res=1 spp=56 out=$PWD/f_box.png
echo DONE4

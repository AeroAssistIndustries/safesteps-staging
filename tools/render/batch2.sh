#!/bin/bash
cd /home/claude/ss/render
run(){ python3 slate3d.py "$@" 2>&1 | grep -E "RENDERED|Error|Traceback"; }
run shot=exploded variant=night res=1 spp=48 out=$PWD/f_exploded.png
run shot=ports variant=night res=1 spp=64 out=$PWD/f_ports.png
run shot=tv variant=night res=1 spp=64 out=$PWD/f_tv.png
run shot=night variant=night res=1 spp=72 out=$PWD/f_nightroom.png
run shot=hang variant=night res=1 spp=56 out=$PWD/f_hang.png
run shot=stick variant=night res=1 spp=56 out=$PWD/f_stick.png
run shot=stand variant=signal res=1 spp=56 out=$PWD/f_stand.png
run shot=plug variant=night res=1 spp=56 out=$PWD/f_plug.png
run shot=foot variant=night res=1.0 spp=48 out=$PWD/f_foot.png
run shot=back variant=night res=1.0 spp=48 out=$PWD/f_back2.png
echo SCENESDONE
run shot=spin variant=signal spp=24 n=36 out=$PWD/spin2/s.png
echo ALLDONE

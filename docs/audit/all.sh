#!/bin/bash
# every check after a build, one after the other; results in /tmp/final/*.txt     all.sh [map] [game]
mkdir -p /tmp/final;cd /home/claude/v11/audit
run(){ n=$1;shift;s=$(date +%s);timeout 2400 "$@" > /tmp/final/$n.txt 2>&1;echo "$n exit $? $(( $(date +%s)-s )) s"; }
if [[ "$*" == *map* ]];then
run audit python3 audit.py;run numeric python3 numeric.py;run pipes python3 pipes.py;run overlap python3 overlap.py - .8;run treeway python3 treeway.py;run roofabs python3 roofabs.py - 30;run roofshape python3 roofshape.py - 40;run solid python3 solidcheck.py;run trap python3 trap.py
run slits python3 slits.py - 12
(cd ..;run bundle python3 bundle.py)
run trapcheck python3 trapcheck.py
python3 holes.py 0 2 > /tmp/final/holes0.txt 2>&1 & python3 holes.py 1 2 > /tmp/final/holes1.txt 2>&1 & wait;run holes python3 holes_report.py 'holes_[0-9]*.npy' 25
fi
if [[ "$*" == *game* ]];then
run gamecheck python3 gamecheck.py;run touch python3 ../touch.py;run recover python3 recover.py;run fallback python3 fallback.py;run memory python3 memory.py /home/claude/v11/publish 0123 8;run stream python3 stream.py 01;EMU=1 run stream_emu python3 stream.py 1;run monkey python3 monkey.py 240 1;run partview python3 partview.py /tmp/final/partview.jpg 1 '216,-338,20,3,1.7,70;75,262,10,3,1.7,70;-36,190,-50,3,1.7,70;190,95,0,12,14,70;-180,200,180,8,12,70'
fi
echo finished

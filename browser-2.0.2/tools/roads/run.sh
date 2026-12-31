set -e
D=/home/claude/w204/browser-2.0.2/dist
cd /home/claude/rd
if [ "$1" != "js" ]; then python3 export.py roads.bin | tail -${2:-3} | cut -c1-400; fi
node test_draw.cjs | head -2
cp roads.bin road-signs.webp js/roads.js $D/;cp /home/claude/yd/js/yards.js $D/
python3 /home/claude/yd/patch203.py $D/ /home/claude/basdorf-check/browser-2.0.2/dist/index.html | tail -1
python3 patch204.py $D/

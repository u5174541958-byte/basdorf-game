# builds the web edition 2.0.5 in the working copy: yards and roads as before, then the audit patch
set -e
D=/home/claude/w205/browser-2.0.2/dist
cp /home/claude/rd/roads.bin /home/claude/rd/road-signs.webp /home/claude/rd/js/roads.js $D/
cp /home/claude/yd/yards.bin /home/claude/yd/js/yards.js $D/
rm -f $D/plants.js $D/plants.bin $D/leaf205.webp;if [ -n "$PLANTS" ];then cp /home/claude/vg/plants.js /home/claude/vg/plants.bin /home/claude/vg/leaf205.webp $D/;fi;cp /home/claude/fx/fix.js $D/;cp /home/claude/au/fix.bin $D/
python3 /home/claude/yd/patch203.py $D/ /home/claude/basdorf-check/browser-2.0.2/dist/index.html | tail -1
python3 /home/claude/rd/patch204.py $D/
python3 /home/claude/fx/patch205.py $D/
cp /home/claude/lt/lite.js /home/claude/lt/lite.bin $D/
python3 /home/claude/lt/patch_lite.py $D/
cp /home/claude/rl/real.js /home/claude/rl/real.bin $D/
python3 /home/claude/rl/patch_real.py $D/
python3 /home/claude/lt/patch_day.py $D/

# builds the web edition 2.0.7 in the working copy: yards and roads as before, then the audit patch
set -e
D=${OUT:-/home/claude/w206/browser-2.0.2/dist}
cp /home/claude/rd/roads.bin /home/claude/rd/road-signs.webp /home/claude/rd/js/roads.js $D/
cp /home/claude/yd/yards.bin /home/claude/yd/js/yards.js $D/
export PLANTS=1;rm -f $D/leaf205.webp;cp /home/claude/vg/plants.js $D/;cp /home/claude/vg/leaf205.webp $D/leaf206.webp;gzip -9 -n -c /home/claude/vg/plants.bin > $D/plants.bin;cp /home/claude/fx/fix.js $D/;python3 /home/claude/rl/fixcut.py /home/claude/au/fix.bin $D/fix.bin
python3 /home/claude/yd/patch203.py $D/ /home/claude/basdorf-check/browser-2.0.2/dist/index.html | tail -1
python3 /home/claude/rd/patch204.py $D/
python3 /home/claude/fx/patch205.py $D/
cp /home/claude/lt/lite.js /home/claude/lt/lite.bin $D/
python3 /home/claude/lt/patch_lite.py $D/
cp /home/claude/rl/real.js /home/claude/rl/real.bin $D/
python3 /home/claude/rl/patch_real.py $D/
python3 /home/claude/lt/patch_day.py $D/
python3 /home/claude/vg/patch_plants.py $D/
cp /home/claude/ct/controls.js /home/claude/ct/lanes.bin $D/
python3 /home/claude/ct/patch_controls.py $D/
python3 /home/claude/rl/patch206.py $D/
python3 /home/claude/ct/patch207.py $D/

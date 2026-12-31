set -e
cd /home/claude/yd
python3 plan1.py > /tmp/p1.txt; head -4 /tmp/p1.txt | cut -c1-300
python3 plan2.py a | tail -2 | cut -c1-200; python3 plan2.py b > /tmp/p2.txt; head -1 /tmp/p2.txt | cut -c1-900
python3 export.py yards.bin | tail -4 | cut -c1-330; node test_draw.cjs | head -1
cp yards.bin js/yards.js /home/claude/w203/browser-2.0.2/dist/
python3 patch203.py /home/claude/w203/browser-2.0.2/dist/ /home/claude/basdorf-check/browser-2.0.2/dist/index.html
timeout 590 python3 walk.py /home/claude/w203/browser-2.0.2/dist 60 | cut -c1-230

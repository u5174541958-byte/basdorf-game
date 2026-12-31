# geometry of the present build -> holes, shifts, fix.bin
set -e
cd /home/claude/au
bash /home/claude/fx/run.sh | tail -1
python3 dump.py /home/claude/w205/browser-2.0.2/dist geo | tail -1
python3 holes.py holes.pkl > /tmp/h0.txt; head -1 /tmp/h0.txt
python3 cover.py > /tmp/cover.txt
python3 plan_holes.py holes_rays.pkl | tail -1
python3 holes.py holes_b.pkl patches.npz > /tmp/h1.txt
python3 plan_holes.py holes_rays.pkl holes_b_rays.pkl | tail -1
python3 prune.py 5 | grep "round\|kept"
python3 hidetest.py | tail -2
python3 holes.py holes_p.pkl patches.npz > /tmp/h2.txt; head -1 /tmp/h2.txt
python3 nudge.py n | head -1
python3 nudge.py f | head -1
python3 flat.py > /tmp/flat.txt
python3 halves.py
python3 extra_fix.py | tail -1
python3 mkfix.py > /dev/null
python3 holes.py holes_z.pkl fixall.npz > /tmp/h3.txt; head -1 /tmp/h3.txt
python3 mkfix.py holes_z.pkl | tail -1
python3 redundant.py > /tmp/red.txt; head -1 /tmp/red.txt
python3 mkfix.py holes_z.pkl drop
bash /home/claude/fx/run.sh | tail -1

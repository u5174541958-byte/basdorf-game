# photo layer and light from the present yard plan, then the web build
set -e
cd /home/claude/rl; python3 kit.py | tail -1 | cut -c1-200; python3 objs.py | tail -3 | cut -c1-300; python3 pack.py
cd /home/claude/lt; python3 poles.py | head -2 | tail -1 | cut -c1-80; python3 plan.py | tail -2 | head -1; python3 pack.py
bash /home/claude/fx/run.sh | tail -1

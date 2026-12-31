# everything that depends on the yard plan: street trees, hedges, cars, colours, objects, light, web edition
set -e
cd /home/claude/lt; python3 poles.py | tail -1 | cut -c1-120
cd /home/claude/rl; python3 trees.py | tail -1 | cut -c1-200; python3 trees2.py | tail -1 | cut -c1-200; python3 fill.py 400 | tail -1 | cut -c1-200; python3 trees2.py all | tail -1 | cut -c1-200; python3 avenue_swap.py | tail -1; python3 species.py | tail -4
python3 cars.py | tail -1 | cut -c1-200; python3 bushes.py | tail -1 | cut -c1-200; python3 paint.py | tail -2 | cut -c1-300
bash build.sh

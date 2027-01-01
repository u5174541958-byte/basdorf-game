#!/bin/bash
# Browser edition -> map packs and shaders of the Unity edition. Takes about five minutes, needs Chrome, Python 3 with playwright, numpy, Pillow, etcpak.
# Single steps can be repeated alone: after a change of houses, yards or roads 1, 4 and 5 are enough; after a change of shaders 1, 2 and 7.
set -e
cd "$(dirname "$0")"
python3 export/harvest.py                 # 1 all map parts, models, shader texts
python3 shaders/glsl.py                   # 2
python3 export/textures.py                # 3 pictures
python3 export/misc.py;python3 export/clear.py   # 4 shops, lamps, platforms, places without grass
python3 pack/parts.py                     # 5 Assets/StreamingAssets/basdorf/part_*.bpk
python3 pack/textures.py;python3 pack/misc.py    # 6 tex_*.bpk, base.bpk
python3 shaders/mkunity.py                # 7 Assets/Basdorf/Resources/Shaders

#!/bin/bash
# Browser edition -> map packs and shaders of the Unity edition. CAREFUL: the repairs of the map made for 2.1.0 are only in the finished part_*.bpk, a full run loses them.
# Single steps can be repeated alone: after a change of houses, yards or roads 1, 4 and 5 are enough; after a change of shaders 1, 2 and 7.
set -e
cd "$(dirname "$0")"
python3 export/harvest.py                 # 1 all map parts, models, shader texts
python3 shaders/glsl.py                   # 2
python3 export/textures.py                # 3 pictures
python3 export/misc.py;python3 export/clear.py   # 4 shops, lamps, platforms, places without grass
python3 pack/parts.py                     # 5 Assets/StreamingAssets/basdorf/part_*.bpk
python3 pack/textures.py;python3 pack/misc.py    # 6 tex_*.bpk, base.bpk
python3 shaders/mkunity.py                # 7 TownSurface, ReweSurface, DmSurface, CutRule in Assets/Basdorf/Resources/Shaders
cd plants;python3 runbake.py;python3 trees.py;python3 pack.py;python3 foliage.py;cd ..      # 8 plants*.bpk (all models), town.bpk
python3 photo/ground.py;python3 photo/walls.py                                             # 9 ground_*.bpk, walls_*.bpk
python3 life/tracks.py;python3 life/cut_booms.py;python3 life/free_tracks.py;python3 life/clear.py;python3 pack/parts.py   # 10 tracks free for the trains
python3 life/solidpts.py;python3 life/pack.py                                              # 11 life.bpk
python3 pack/thin.py                                                                       # 12 what nobody reads any more
python3 pack/surfaces.py;python3 pack/touchups.py                                          # 13 surface.bpk: even borders of streets, pavements and yards

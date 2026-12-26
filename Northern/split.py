"""Portable parts for Git transport. Do not mix parts across builds."""
from frame import root
import hashlib
folder=root/'Northern'/'Binary';folder.mkdir(exist_ok=True)
b=(root/'Assets/Data/Zones/0_1/world.bytes').read_bytes()
for i in range(4): (folder/f'north{i}.bin').write_bytes(b[i*len(b)//4:(i+1)*len(b)//4])
(folder/'sha256.txt').write_text(hashlib.sha256(b).hexdigest())

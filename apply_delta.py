"""Reconstitute the checked 0.7 Unity data from 0.6 and the binary delta."""
from pathlib import Path
from struct import unpack_from
import hashlib
base=Path('unity-06/game.data').read_bytes()
assert hashlib.sha256(base).hexdigest()=='1409d064b93e32801e585dc724ce845dc156347f7fbdc0b6016568075b2373a8'
p=Path('/tmp/update.bin').read_bytes()
assert hashlib.sha256(p).hexdigest()=='e5f5fbb07d709d8bb9e13aea7351f6783c0ee6c3f4eadc2d8e5ce24ea7ee18f8'
out=bytearray();i=4
while i<len(p):
 n=unpack_from('<I',p,i)[0];i+=4
 if n>>31:
  n &= 0x7fffffff;out.extend(p[i:i+n]);i+=n
 else:
  off=unpack_from('<I',p,i)[0];i+=4;out.extend(base[off:off+n])
assert len(out)==unpack_from('<I',p)[0]
assert hashlib.sha256(out).hexdigest()=='63731f5e737f68838c4aa623add9179c6fcf86f856a4fb2a8c824f68e35dc762'
Path('/tmp/game.data').write_bytes(out)

from pathlib import Path
import requests
for n in [2,3]:
 p=Path(f'sources/gba/map{n}.bin')
 if not p.exists():
  r=requests.get(f'https://raw.githubusercontent.com/pret/pokeemerald/master/graphics/rayquaza_scene/scene_{n}/bg.bin',timeout=15)
  r.raise_for_status();p.write_bytes(r.content)
 print(n,p.stat().st_size)

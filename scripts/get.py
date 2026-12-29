from PIL import Image
import requests,io,concurrent.futures as cf,sys,pathlib
def get(line):
 name,url=line.strip().split(' ',1);p=pathlib.Path('sources/'+name)
 if list(p.parent.glob(p.name+'.*')):return
 try:
  r=requests.get(url,timeout=16);r.raise_for_status();im=Image.open(io.BytesIO(r.content));im.load()
  p.with_suffix('.'+im.format.lower()).write_bytes(r.content);print(name,im.size,flush=True)
 except Exception as e:print(name,str(e)[:40],flush=True)
list(cf.ThreadPoolExecutor(10).map(get,open('scripts/urls.txt')))

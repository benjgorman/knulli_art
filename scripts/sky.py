from PIL import Image
from pathlib import Path
import struct
def sky(i,n):
 out=Image.new('RGB',(256,256))
 for j,(v,) in enumerate(struct.iter_unpack('<H',Path(f'sources/gba/map{n}.bin').read_bytes())):
  t=v&1023;x=t*8%i.width;y=t*8//i.width*8
  a=i.crop((x,y,x+8,y+8))
  if v&1024:a=a.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  if v&2048:a=a.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  out.paste(a,(j%32*8,j//32*8))
 return out.convert('RGBA')
if __name__=='__main__':
 for n in [2,3]:sky(Image.open(f'sources/gba/scene{n}.png'),n).save(f'/tmp/bg{n}.png')

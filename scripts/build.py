from pathlib import Path
from PIL import Image as I, ImageDraw,ImageFont,ImageFilter,ImageOps,ImageEnhance
import json,zipfile
import cv2,numpy as np
from xml.etree import ElementTree as ET
D=Path('deploy/userdata/theme-customizations/art-book-next/artwork')
D.mkdir(exist_ok=True,parents=True)
S=(454,1080)
mask=I.open('preview/original/nes.png').getchannel('A')
used=[]
def src(name,part=0):
 p=next(Path('sources').glob(name+'.*'));used.append(name)
 i=I.open(p)
 if part:i.seek(int(i.n_frames*part))
 return i.convert('RGBA')
def gradient(a,b):
 return ImageOps.colorize(I.linear_gradient('L').resize(S),'#'+a,'#'+b).convert('RGBA')
def fit(i,w):
 return i.resize((w,round(w*i.height/i.width)),I.Resampling.LANCZOS)
def place(i,w,x,y,shadow=True):
 i=fit(i,w);xy=(int(x-w/2),y)
 if shadow:
  sh=I.new('RGBA',S);sh.paste((0,0,12,170),(xy[0],y+12,xy[0]+w,y+12+i.height),i.getchannel('A'));base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(13)))
 base.alpha_composite(i,xy)
def cut(i,t):
 m=i.convert('L').point(lambda x:255 if x>t else 0)
 for xy in [(0,0),(0,i.height-1),(i.width-1,0),(i.width-1,i.height-1)]:
  if m.getpixel(xy)==255:ImageDraw.floodfill(m,xy,128)
 i.putalpha(m.point(lambda x:0 if x==128 else 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1)))
 return i.crop(i.getbbox())
def photo(i,cx,h=1080):
 i=fit(i,round(i.width*h/i.height));x=round(cx*i.width-255)
 return i.crop((x,0,x+454,1080))
def ratio(k):
 _,_,w,h=map(float,ET.parse('preview/original/'+k+'.svg').getroot().attrib['viewBox'].replace(',',' ').split())
 return w/h
names={}
def save(k,label):
 names[k]=label
 dark=I.new('RGBA',S,(0,0,10,0))
 a=I.new('L',(1,1080));a.putdata([round(105*max(0,1-abs(y-540)/244)) for y in range(1080)])
 dark.putalpha(a.resize(S));base.alpha_composite(dark)
 assert base.getchannel('A').getextrema()==(255,255),k
 base.putalpha(mask);base.save(D/(k+'.png'),optimize=True)
def wider(i,h,cx,anchor=250):
 j=fit(i,round(i.width*h/i.height));x=round(cx*j.width-anchor)
 j=j.crop((x,0,x+454,j.height))
 # Feather the source edges into a darker, defocused full-bleed backdrop.
 out=photo(i,cx).filter(ImageFilter.GaussianBlur(20))
 out=ImageEnhance.Brightness(out).enhance(.58)
 m=I.new('L',(1,h));m.putdata([round(255*min(1,(h-y)/143)) for y in range(h)])
 j.putalpha(m.resize(j.size));out.alpha_composite(j)
 return out
def extend(j,top,reach=999):
 # Carry the picture past its own edges with a mirrored copy that softens with distance.
 # `reach` limits how far in the mirror looks, so characters are not repeated.
 a=np.array(j.convert('RGB'));n=1080-top-j.height;y=np.arange(1080);r=y-top;h=j.height-1
 wave=lambda v:np.abs((v+reach)%(2*reach)-reach)
 pad=a[np.clip(np.where(r<0,wave(-r),np.where(r>h,h-wave(r-h),r)),0,h)]
 out=pad.astype('float32');d=np.maximum(np.maximum(top-y,y-(top+j.height-1)),0)
 for r,near,far in [(3,-14,16),(9,14,60),(18,50,130)]:
  edge=np.where(d>0,d,-np.minimum(np.abs(y-top),np.abs(top+j.height-1-y)) if n>0 else -np.abs(y-top))
  w=np.clip((edge-near)/(far-near),0,1)[:,None,None]
  out=out*(1-w)+cv2.GaussianBlur(pad,(0,0),r)*w
 return I.fromarray(np.rint(out).astype('uint8')).convert('RGBA')
base=wider(src('xbox/wiki23'),909,.517,250);save('xbox','Xbox')
# World 1-1 rebuilt on one 5x pixel grid, with every piece of scenery whole.
first,second=src('nes/start1'),src('nes/start2');blue=first.getpixel((136,60))
grid=I.new('RGBA',(91,216),blue)
def piece(a,box,x,y,scale=1):
 a=a.crop(box);a.putdata([(0,0,0,0) if c==blue else c for c in a.get_flattened_data()])
 grid.alpha_composite(a.resize((a.width*scale,a.height*scale),I.Resampling.NEAREST),(x,y))
piece(first,(136,32,168,56),50,9)
piece(first,(144,144,224,160),4,118)
piece(first,(80,189,128,208),3,161)
piece(second,(62,144,96,176),40,148)
piece(first,(151,193,167,208),9,165)
for y in (180,212):piece(first,(0,208,91,min(240,208+216-y)),0,y)
grid.alpha_composite(src('nes/pixel143').resize((32,32),I.Resampling.NEAREST),(25,42))
base=grid.resize((455,1080),I.Resampling.NEAREST).crop((0,0,454,1080))
save('nes','NES')
def muted(i,blur=4,light=.68):
 return ImageEnhance.Brightness(ImageEnhance.Color(i).enhance(.79)).enhance(light).filter(ImageFilter.GaussianBlur(blur))
def fade(i,start,end):
 m=I.new('L',(1,i.height));m.putdata([int(255*max(0,min(1,(end-y)/(end-start)))) for y in range(i.height)])
 i.putalpha(m.resize(i.size));base.alpha_composite(i)
# The jungle group art, zoomed out so both Kongs clear the logo even at handheld size.
# Squawks and the red leaves, from the matching wide scan, carry the scene on below it.
def lean(name,scale,at,to):
 a=cv2.GaussianBlur(np.array(src(name).convert('RGB')),(0,0),max(1.2,.62/scale));k=np.deg2rad(5.9)
 M=scale*np.array([[np.cos(k),-np.sin(k)],[np.sin(k),np.cos(k)]]);M=np.c_[M,np.array(to)-M@np.array(at)]
 return cv2.warpAffine(a,M,S,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
upper=lean('snes/jungle',.45,(350,1268),(258,229));lower=lean('snes/dkcjp',.72,(672,1790),(194,860))
w=np.clip((np.arange(1080)-500)/80,0,1)[:,None,None]
base=I.fromarray(np.rint(upper*(1-w)+lower*w).astype('uint8')).convert('RGBA').filter(ImageFilter.UnsharpMask(2,70,2))
save('snes','SNES')
# Round off the stair-stepped polygon edges in the 1280x895 screenshot.
a=np.array(src('n64/castle2').convert('RGB'));a=cv2.resize(a,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
a=cv2.GaussianBlur(cv2.medianBlur(cv2.medianBlur(a,9),9),(0,0),1.8)
base=photo(I.fromarray(a).convert('RGBA'),.287).filter(ImageFilter.UnsharpMask(2,90,2))
base=ImageEnhance.Color(base).enhance(1.19)
place(src('n64/wiki5'),279,267,66)
save('n64','Nintendo 64')
base=muted(photo(src('gbc/dxcover').crop((0,74,198,280)),.53),6,.78)
place(cut(src('gbc/wiki4'),218),377,292,55)
save('gbc','Game Boy Colour')
from sky import sky
i=sky(src('gba/scene3'),3).crop((0,24,240,136))
# Emerald battle sprites stay pixel-sharp over the cutscene sky.
storm=ImageOps.colorize(i.convert('L'),'#071b40','#eef8ea',mid='#2c7ec0')
base=photo(storm.convert('RGBA'),.49).filter(ImageFilter.GaussianBlur(6))
def sprite(name,x,y,scale,flip=False):
 a=src('gba/'+name+'-battle')
 if flip:a=ImageOps.mirror(a)
 a=a.resize((64*scale,64*scale),I.Resampling.NEAREST)
 place(a,a.width,x,y)
sprite('rayquaza',268,61,5)
sprite('groudon',114,642,3,True)
sprite('kyogre',263,753,3)
save('gba','Game Boy Advance')
# Full-size character renders over the light burst and sea from the opening scene.
base=ImageEnhance.Brightness(photo(src('wii/wiki13').crop((0,0,2500,880)),.5)).enhance(.8);base.putalpha(255)
base=I.blend(base,I.new('RGBA',S,'#141a52'),.24)
a=src('wii/mario-render');a=fit(a.crop(a.getbbox()),400).rotate(-5.9,I.Resampling.BICUBIC,expand=True);place(a,a.width,262,28)
a=src('wii/pikachu-render');place(a.crop(a.getbbox()),344,206,662)
save('wii','Wii')
base=wider(src('ports/hero2x').crop((210,72,1864,1160)),872,.445,246)
save('ports','Ports')
base=muted(photo(src('megadrive/md6').crop((44,0,180,100)),.67),10,.78)
i=src('megadrive/other-orig')
m=I.new('L',i.size)
ImageDraw.Draw(m).polygon([(0,413),(117,432),(96,413),(113,383),(23,432),(22,370),(81,351),(76,315),(147,326),(179,315),(237,259),(256,284),(260,341),(277,349),(288,311),(297,314),(295,348),(318,315),(327,315),(312,352),(342,331),(347,338),(326,362),(350,360),(349,370),(327,375),(310,400),(314,420),(294,423),(271,456),(288,454),(324,413),(367,310),(411,280),(393,300),(450,274),(421,411),(396,467),(338,488),(372,560),(362,570),(290,518),(259,496),(272,556),(263,592),(248,610),(221,551),(216,520),(218,504),(185,497),(167,518),(153,535),(122,539),(110,502),(81,504),(0,473)],fill=255)
from PIL import ImageChops
i.putalpha(ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(1)),i.getchannel('A')))
place(i.crop(i.getbbox()),404,230,643);place(src('megadrive/sonic-orig'),425,277,32);save('megadrive','Mega Drive')
# The 1280x720 shot of the same downhill run keeps the taxi and arrow sharp.
d=np.array(src('dreamcast/street1').convert('RGB'))
# Lift out the green destination arrow whole, then fill each row behind it
# from the sea and sky on either side so the real horizon carries across.
box=(slice(28,160),slice(570,716));r,g,bl=d[box].astype(int).transpose(2,0,1)
shape=cv2.morphologyEx(((g>r+40)&(g>bl+20)).astype('uint8'),cv2.MORPH_CLOSE,np.ones((5,5),'uint8'))
outline=max(cv2.findContours(shape,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)
shape=cv2.drawContours(np.zeros_like(shape),[outline],-1,255,-1)
arrow=I.fromarray(np.dstack([d[box],cv2.GaussianBlur(cv2.erode(shape,np.ones((3,3),'uint8')),(0,0),.8)]))
arrow=arrow.crop(arrow.getbbox())
gap=np.zeros(d.shape[:2],'uint8');gap[box]=shape;gap=cv2.dilate(gap,np.ones((9,9),'uint8'))
arr=d.copy()
for yy in np.flatnonzero(gap.any(1)):
 run=np.flatnonzero(gap[yy]);left,right=run[0]-1,run[-1]+1
 for xx in range(left+1,right):
  w=(xx-left)/(right-left)
  arr[yy,xx]=np.rint((1-w)*d[yy,2*left-xx]+w*d[yy,min(838,2*right-xx)])
# Behind the fare timer, continue the windscreen, then mirror the street on the other side.
box=(slice(320,374),slice(686,776));r,g,bl=d[box].astype(int).transpose(2,0,1)
digits=np.zeros(d.shape[:2],'uint8')
digits[box]=cv2.dilate(((g>r+60)&(g>bl+60)).astype('uint8'),np.ones((9,9),'uint8'))*255
fill=arr[:,np.clip(1280-np.arange(1280),0,1279)].copy()
fill[:,686:717]=arr[:,655:686]
w=cv2.GaussianBlur(digits,(0,0),1.2)[...,None]/255
arr=np.rint(fill*w+arr*(1-w)).astype('uint8')
# The taxi keeps its true proportions; only the distance and near road are given extra room.
y,x=np.mgrid[0:1080,0:454].astype('float32')
sy=np.interp(y,[0,435,600,842,1080],[4,257,325,553,712]).astype('float32')
sx=(640+(x-209)/np.interp(y,[842,1080],[1.06,1.45])-np.maximum(0,600-y)*.08).astype('float32')
base=I.fromarray(cv2.remap(arr,sx,sy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)).convert('RGBA')
base=ImageEnhance.Brightness(base).enhance(1.2)
place(arrow,170,266,48,shadow=False)
save('dreamcast','Dreamcast')
# Preserve the full illustration height. Continue the ice and snow at the edges.
base=extend(fit(src('psx/polar').filter(ImageFilter.GaussianBlur(.7)),498).crop((39,4,493,729)),166,38)
save('psx','PlayStation')
base=muted(photo(src('auto-favorites/galaxy728'),.497),3,.73)
place(src('auto-favorites/wiki25'),310,259,60);save('auto-favorites','Favourites')
i=src('auto-lastplayed/supplied')
base=i.crop((613,963,988,1222)).resize(S).filter(ImageFilter.GaussianBlur(3))
j=fit(i,605).crop((26,0,480,739))
top=extend(j,82);j.putalpha(I.linear_gradient('L').resize(j.size).point(lambda v:min(255,(255-v)*14)))
base.alpha_composite(j,(0,82));base.paste(top.crop((0,0,454,110)),(0,0))
save('auto-lastplayed','Last Played')
# Bubble Bobble: C64 title-screen sprites on platforms tiled from its level art.
title=src('c64/title');tile=src('c64/level',.5).crop((104,67,112,79))
grid=I.new('RGBA',(91,216),'#17123f')
def platform(y,spans,light,dark):
 lum=np.array(tile)[:,:,:3].astype(int).sum(2)
 q=I.fromarray(np.array([(10,8,32,255),dark,light],'uint8')[(lum>150).astype(int)+(lum>500)])
 for a,b in spans:
  for x in range(a,b,8):grid.paste(q.crop((0,0,min(8,b-x),12)),(x,y))
def lift(box,x,y):
 a=title.crop(box);m=I.new('L',(a.width+2,a.height+2));m.paste(a.convert('L').point(lambda v:255 if v>20 else 0),(1,1))
 ImageDraw.floodfill(m,(0,0),128)
 a.putalpha(m.crop((1,1,a.width+1,a.height+1)).point(lambda v:0 if v==128 else 255));grid.alpha_composite(a,(x,y))
lilac,violet=(140,126,240,255),(84,68,190,255);gold,orange,brown=(249,238,89,255),(209,127,48,255),(120,62,28,255)
platform(102,[(0,40),(56,91)],lilac,violet);platform(142,[(0,24),(72,91)],lilac,violet)
platform(62,[(0,91)],gold,orange);platform(186,[(0,91)],gold,orange)
for y in (198,210):platform(y,[(0,91)],orange,brown)
green,blue=(26,29,45,42),(296,51,315,64)
for box,x,y in [(green,25,1),(blue,69,2),(blue,20,82),(green,62,86),(green,30,118),(blue,57,120)]:lift(box,x,y)
lift((0,140,66,192),18,12);lift((254,138,320,190),8,136)
base=grid.resize((455,1080),I.Resampling.NEAREST).crop((0,0,454,1080));save('c64','Commodore 64')
# Emulators: a wall of screens from the other systems, leaning with the panel edge.
wall=I.new('RGBA',(700,1300),'#090b18')
screens=['nes/start1','n64/castle2','snes/scenery','dreamcast/street4','megadrive/md6','gba/sky7','n64/extra96','c64/title','dreamcast/street1','nes/start1','gba/sky8','megadrive/md5','n64/castle13','snes/extra185','dreamcast/street10','gba/sky12','n64/castle1','n64/sky','n64/extra98','dreamcast/street8','snes/scenery','n64/extra96','gba/sky13','n64/castle2']
for n,k in enumerate(screens):
 a=ImageOps.fit(src(k),(204,153),I.Resampling.LANCZOS);r=I.new('L',a.size);ImageDraw.Draw(r).rounded_rectangle((0,0,203,152),11,fill=255);a.putalpha(r)
 wall.alpha_composite(a,(33+n%3*215,20+n//3*164-(n%3==1)*78))
wall=wall.rotate(-5.9,I.Resampling.BICUBIC,center=(350,650)).crop((123,110,577,1190))
base=ImageEnhance.Brightness(ImageEnhance.Color(wall).enhance(.9)).enhance(.86);base.putalpha(255)
base=I.blend(base,I.new('RGBA',S,'#101a4a'),.08)
save('auto-allgames','All Games')
# Emulators: two robots over a circuit board drawn at double size, leaning with the panel.
import random
rnd=random.Random(35);W,H=1500,2700
board=ImageOps.colorize(I.radial_gradient('L').resize((W,H)),'#0f5a45','#03141c').convert('RGBA');d=ImageDraw.Draw(board)
for y in range(0,H,36):
 for x in range(0,W,36):d.ellipse((x-2,y-2,x+2,y+2),fill='#125443')
glow=I.new('RGBA',(W,H));g=ImageDraw.Draw(glow)
def bus(x,lanes,bends,start,end):
 # Parallel tracks that jog together at 45 degrees and finish on ringed pads.
 for n in range(lanes):
  px,y=x+n*26,start+rnd.randrange(0,5)*22;points=[(px,y)]
  for at,shift in bends:
   turn=at+(n if shift<0 else lanes-n)*11;points+=[(px,turn),(px+shift,turn+abs(shift))];px+=shift
  points.append((px,end-rnd.randrange(0,6)*30))
  hot=rnd.random()<.4;q,c=(g,'#5dffb0') if hot else (d,'#1f8f69')
  q.line(points,fill=c,width=7,joint='curve')
  for a,b in (points[0],points[-1]):q.ellipse((a-13,b-13,a+13,b+13),fill=c);q.ellipse((a-5,b-5,a+5,b+5),fill='#03141c')
bus(330,5,[(420,90),(980,-120),(1700,150)],-40,2760)
bus(560,4,[(260,-60),(900,130),(1500,-90)],60,2300)
bus(760,6,[(520,110),(1180,-140),(1960,80)],-60,2740)
bus(1010,5,[(300,-80),(1050,90),(1620,-150)],-20,2500)
bus(470,3,[(1880,120)],1650,2760)
def chip(x,y,w,h,label):
 for k in range(y+22,y+h-10,34):
  for a in (x-26,x+w):d.rounded_rectangle((a,k,a+26,k+14),4,fill='#c9d3c2')
 d.rounded_rectangle((x,y,x+w,y+h),12,fill='#0a0d12',outline='#2a3740',width=4);d.ellipse((x+18,y+18,x+38,y+38),fill='#26313a')
 d.text((x+w/2,y+h/2),label,font=ImageFont.truetype('preview/Roboto-Bold.ttf',46),fill='#9fb4ad',anchor='mm')
board.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16)));board.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6)));board.alpha_composite(glow)
d=ImageDraw.Draw(board);chip(905,330,230,300,'PSP');chip(395,1560,220,240,'')
board=board.rotate(-5.9,I.Resampling.BICUBIC).crop((296,270,1204,2430))
base=board.resize(S,I.Resampling.LANCZOS);base.putalpha(255)
def solid(name):
 # Keep the figure and drop the soft floor shadow that comes with the render.
 a=src(name);a=a.resize((a.width//4,a.height//4),I.Resampling.LANCZOS);m=np.array(a.getchannel('A'))
 body=cv2.dilate((m>225).astype('uint8'),np.ones((5,5),'uint8'));count,ids,stats,_=cv2.connectedComponentsWithStats(body)
 a.putalpha(I.fromarray(np.where(ids==1+np.argmax(stats[1:,4]),m,0).astype('uint8')));return a.crop(a.getbbox())
a=solid('emulators/megaman');place(a,378,264,30)
a=solid('emulators/rob');place(a,304,199,662)
save('emulators','Emulators')
# Tools: Builder Mario leans with the panel so his whole ? block stays in view.
base=gradient('2f7fd0','0d2c66');lines=I.new('RGBA',S);d=ImageDraw.Draw(lines)
for k in range(0,1080,27):
 c=(255,255,255,70 if k%108==0 else 26);w=2 if k%108==0 else 1
 d.line((0,k,454,k),fill=c,width=w);d.line((k,0,k,1080),fill=c,width=w)
base.alpha_composite(lines)
blocks=src('nes/start1')
for n in range(6):
 a=blocks.crop((160,144,176,160) if n%2 else (144,144,160,160))
 a.putdata([(0,0,0,0) if c==blocks.getpixel((136,60)) else c for c in a.get_flattened_data()])
 base.alpha_composite(a.resize((80,80),I.Resampling.NEAREST).crop((20 if n==0 else 0,0,80,80)),(max(0,n*80-20),752))
a=src('tools/mario');a=a.crop(a.getbbox());a=fit(a,416).rotate(-5.9,I.Resampling.BICUBIC,expand=True);a=a.crop(a.getbbox())
place(a,a.width,276,51)
a=src('tools/hammer');place(a.crop(a.getbbox()),170,190,846)
save('tools','Tools')
order=list(names);order.remove('auto-allgames');order.insert(order.index('auto-favorites'),'auto-allgames')
names={k:names[k] for k in order}
sheet=I.new('RGB',(9*162,2*385),'#10131a');draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype('preview/Roboto-Bold.ttf',15)
for j,(k,label) in enumerate(names.items()):
 i=I.open(D/(k+'.png')).resize((151,360),I.Resampling.LANCZOS);x=j%9*162;y=j//9*385;sheet.paste(i,(x,y),i);draw.text((x+80,y+365),label,font=font,anchor='mt')
sheet.save('contact-sheet.png')
Path('scripts/used.json').write_text(json.dumps(list(dict.fromkeys(used))))
Path('preview/systems.js').write_text('const systems = '+json.dumps([dict(id=k,label=v,ratio=ratio(k),image='../'+str(D/(k+'.png')),logo='original/'+k+'.svg') for k,v in names.items()])+';')
with zipfile.ZipFile('Art-Book-Next-RG35XX-H.zip','w',zipfile.ZIP_DEFLATED) as z:
 for k in names:
  p=D/(k+'.png');z.write(p,p.relative_to('deploy'))

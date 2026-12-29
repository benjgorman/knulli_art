from pathlib import Path
from PIL import Image as I, ImageDraw, ImageFilter
from zipfile import ZipFile,ZIP_DEFLATED
import io,cairosvg,xml.etree.ElementTree as ET
root=Path('userdata/theme-customizations/art-book-next')
dest=Path('optional/accents')/root/'logos'
dest.mkdir(parents=True,exist_ok=True)
def svg(p,w=1400):
 return I.open(io.BytesIO(cairosvg.svg2png(url=str(p),output_width=w))).convert('RGBA')
def tint(i,color='white'):
 j=I.new('RGBA',i.size,color);j.putalpha(i.getchannel('A'));return j
def resize(i,w):
 return i.resize((w,round(w*i.height/i.width)),I.Resampling.LANCZOS)
def layer(i,w,x=192,y=96):
 j=resize(i,2*w);canvas.alpha_composite(j,(2*x-w,round(2*y-j.height/2)))
def band(i,y,y2):
 j=i.crop((0,y,i.width,y2));return j.crop(j.getbbox())
sizes={'xbox':250,'nes':250,'gbc':273,'snes':245,'n64':212,'wii':194,'dreamcast':288,'psx':280,'ports':256,'gba':273,'megadrive':272,'auto-favorites':276,'auto-lastplayed':285,'c64':290,'emulators':236,'tools':216,'auto-allgames':270}
for k,w in sizes.items():
 canvas=I.new('RGBA',(768,384))
 p=Path('preview/original')/(k+'.svg')
 i=svg(p);i=tint(i.crop(i.getbbox()))
 if k=='nes':
  layer(tint(band(i,0,365),'#ff3037'),w,192,87)
  layer(band(i,376,i.height),w,192,130)
 elif k=='snes':
  layer(i,w,192,88)
  layer(svg('sources/logos/pal.svg'),62,192,151)
 elif k=='n64':
  import numpy as np
  mark=I.open('sources/logos/n64-supplied.png').convert('RGBA')
  rgb=np.array(mark.convert('RGB'),dtype='float32')
  mark.putalpha(I.fromarray(np.clip((rgb.max(2)-rgb.min(2)-24)*3,0,255).astype('uint8')))
  text=band(mark,50,245)
  emblem=band(mark,250,1040)
  layer(tint(text),192,192,24)
  layer(emblem,120,192,112)
 elif k in ('gbc','gba'):
  shared=svg('preview/original/gbc.svg')
  layer(band(tint(shared.crop(shared.getbbox())),0,242),w,192,74)
  if k=='gba':
   layer(tint(band(i,253,i.height),'#b09aff'),226,192,133)
  else:
   tree=ET.parse(p);g=tree.getroot()[0]
   for e in list(g)[5:]:g.remove(e)
   letters=[]
   for path in list(g):
    for e in g:e.set('opacity','1' if e is path else '0')
    a=I.open(io.BytesIO(cairosvg.svg2png(bytestring=ET.tostring(tree.getroot()),output_width=1400))).convert('RGBA')
    letters.append((a.getbbox()[0],a))
   mark=I.new('RGBA',a.size)
   for (_,a),color in zip(sorted(letters,key=lambda t:t[0]),['#ff3958','#a28aff','#93df3a','#ffda26','#23d8cc']):
    mark.alpha_composite(tint(a,color))
   layer(mark.crop(mark.getbbox()),140,192,133)
 elif k=='xbox':
  mark=I.open('sources/logos/xbox.png').convert('RGBA').crop((92,73,406,319))
  # Retain the original green facets and remove the neutral black/grey field.
  a=I.new('L',mark.size)
  a.putdata([min(255,max(0,(g-b-2)*12)) if x<283 or y>16 else 0
             for n,(r,g,b,_) in enumerate(mark.get_flattened_data())
             for y,x in [divmod(n,mark.width)]])
  mark.putalpha(a)
  layer(mark,83,80)
  layer(i,211,237)
 elif k=='psx':
  mark=svg('sources/logos/playstation.svg')
  # Align to the capital letters, excluding the descender on the y.
  layer(mark.crop(mark.getbbox()),73,89,91)
  text=i.crop((422,0,i.width,i.height))
  layer(text.crop(text.getbbox()),198,232)
 elif k=='ports':
  mark=svg('sources/logos/terminal.svg')
  layer(mark.crop(mark.getbbox()),52,192,56)
  text=i.crop((488,0,i.width,i.height))
  layer(text.crop(text.getbbox()),175,192,117)
 elif k in ['dreamcast','auto-favorites','auto-lastplayed','auto-allgames']:
  end,col={'dreamcast':289,'auto-favorites':164,'auto-lastplayed':174,'auto-allgames':200}[k],{'dreamcast':'#ff6825','auto-favorites':'#ffda31','auto-lastplayed':'#bd84ff','auto-allgames':'#ff8a3d'}[k]
  i.paste(tint(i.crop((0,0,end,i.height)),col),(0,0))
  layer(i,w)
 elif k in ['megadrive','wii']:
  y0,y1,col={'megadrive':(0,251,'#258aff'),'wii':(0,159,'#43ccff')}[k]
  box=(940 if k=='wii' else 0,y0,i.width,y1)
  i.paste(tint(i.crop(box),col),box)
  layer(i,w)
 elif k=='c64':
  # The C= mark keeps its blue and red. The tiny 64 grows to the height of the lettering.
  i=svg(p,5600);i=tint(i.crop(i.getbbox()));u=i.width/1400
  mark=tint(i.crop((0,0,round(236*u),i.height)),'#4a9bff')
  flag=(round(131*u),mark.height//2,mark.width,mark.height);mark.paste(tint(mark.crop(flag),'#ff4048'),flag[:2])
  word=i.crop((round(250*u),0,round(1314*u),i.height));number=i.crop((round(1314*u),0,i.width,i.height))
  box=word.getbbox();number=number.crop(number.getbbox())
  number=resize(number,round(number.width*(box[3]-box[1])/number.height))
  line=I.new('RGBA',(round(1330*u)+number.width,i.height));line.paste(mark,(0,0));line.paste(word,(round(250*u),0));line.paste(number,(round(1330*u),box[1]))
  layer(line,w)
 elif k=='emulators':
  # A simple gamepad, drawn large and scaled down, pairs with the Ports terminal.
  pad=I.new('L',(960,600));d=ImageDraw.Draw(pad)
  d.rounded_rectangle((60,90,900,430),170,fill=255)
  d.polygon([(66,240),(330,400),(210,560),(110,570),(30,500)],fill=255);d.polygon([(894,240),(630,400),(750,560),(850,570),(930,500)],fill=255)
  d.ellipse((24,420,210,580),fill=255);d.ellipse((750,420,936,580),fill=255)
  d.rounded_rectangle((180,222,380,278),14,fill=0);d.rounded_rectangle((252,150,308,350),14,fill=0)
  for x,y in [(690,170),(690,330),(610,250),(770,250)]:d.ellipse((x-36,y-36,x+36,y+36),fill=0)
  mark=I.new('RGBA',pad.size,'#45e08c');mark.putalpha(pad)
  layer(mark.crop(mark.getbbox()),74,192,58)
  layer(i,w,192,117)
 elif k=='tools':
  i.paste(tint(i.crop((0,0,216,i.height)),'#ffae1f'),(0,0));layer(i,w)
 else:layer(i,w)
 shadow=I.new('RGBA',canvas.size,'black');shadow.putalpha(canvas.getchannel('A').filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4)).point(lambda t:round(t*.85)))
 shadow.alpha_composite(canvas);shadow.save(dest/(k+'.png'),optimize=True)
# Game lists fit the whole canvas, clear margins included, into a 230 x 50 slot, so the lettering came out tiny.
# w and h replace that slot's limits, and the image still keeps its proportions. offsetY centres the visible part.
# The theme sets none of the three itself, so they survive although colors.xml loads first.
WIDE,TALL=230,66 # visible logo limits, in pixels on a 480-line screen
DOWN=81-62.5 # the logo's centre moves from 62.5 to 81, which leaves room for the clock row above it
rules=[]
for k in sorted(sizes):
 a=I.open(dest/(k+'.png')).getchannel('A').point(lambda t:255 if t>230 else 0)
 x0,y0,x1,y1=a.getbbox()
 f=min(WIDE/(x1-x0),TALL/(y1-y0))
 rules.append(f'''    <image name="logo" if="${{system.theme}} == '{k}'">
      <w>1</w>
      <h>{a.height*f/480:.5f}</h>
      <offsetY>{((a.height-y0-y1)/2*f+DOWN)/480:.5f}</offsetY>
    </image>
''')
xml=root/'colors.xml'
text=(Path('optional/dimming')/xml).read_text()
view='  <view name="basic,detailed" ifSubset="system-logos:custom">\n'+''.join(rules)+'  </view>\n'
# The clock, network and battery row covered the artwork at the top right. The theme's own row is hidden and the same
# items sit at the top left instead, above the logo and starting level with the game names. On the main menu that is over
# a dimmed neighbour, clear of the selected panel. Only for the two layouts checked.
# The theme declares its network-icon option after this file loads, so until it is set both icons match and the last wins:
# Wi-Fi must come last.
# Paths start at themePath so they also resolve when the theme is loaded through the small file described below.
clock=''
for ratio,x in [('4-3',30/640),('16-9',35/853)]:
 clock+=f'''  <view name="system,basic,detailed" ifSubset="aspect-ratio:{ratio}|{ratio}-auto">
    <stackpanel name="system-indicators" extra="true">
      <visible>false</visible>
    </stackpanel>
    <stackpanel name="indicators-left" extra="true">
      <x>{x:.5f}</x>
      <w>0.4</w>
'''
 for size,h in [('small',16),('default',20),('large',24),('xlarge',30)]:
  clock+=f'''      <y ifSubset="font-size:{size}">{(25-h/2)/480:.5f}</y>
      <h ifSubset="font-size:{size}">{h/480:.5f}</h>
'''
 def words(tag,sizes):
  return f'''      <{tag} name="left-{tag}">
        <color>ffffffaa</color>
        <fontPath>${{themePath}}/${{fontBold}}</fontPath>
'''+''.join(f'        <fontSize ifSubset="font-size:{a}">{b/480:.5f}</fontSize>\n' for a,b in sizes)+f'''        <lineSpacing>1</lineSpacing>
      </{tag}>
'''
 clock+='''      <orientation>horizontal</orientation>
      <separator>0.015625</separator>
      <zIndex>11</zIndex>
'''+words('clock',[('small|default',16),('large',20),('xlarge',24)])+'''      <networkIcon name="left-network">
        <maxSize>1 1</maxSize>
        <color>ffffffaa</color>
        <networkIcon ifSubset="network-icon:ethernet">${themePath}/_inc/images/network-icon-wired.svg</networkIcon>
        <networkIcon ifSubset="network-icon:default">${themePath}/_inc/images/network-icon-on.svg</networkIcon>
        <planemodeIcon>${themePath}/_inc/images/network-icon-off.svg</planemodeIcon>
      </networkIcon>
      <batteryIcon name="left-battery">
        <maxSize>1 1</maxSize>
        <color>ffffffaa</color>
        <full>${themePath}/_inc/images/battery-icon-100.svg</full>
        <at75>${themePath}/_inc/images/battery-icon-75.svg</at75>
        <at50>${themePath}/_inc/images/battery-icon-50.svg</at50>
        <at25>${themePath}/_inc/images/battery-icon-25.svg</at25>
        <empty>${themePath}/_inc/images/battery-icon-0.svg</empty>
        <incharge>${themePath}/_inc/images/battery-icon-charging.svg</incharge>
      </batteryIcon>
'''+words('batteryText',[('small|default',16),('large',20),('xlarge',26)])+'''    </stackpanel>
  </view>
'''
# A gamepad after the battery reading, shown only when an extra controller is connected. KNULLI's own indicator draws one
# icon per controller and always counts the built-in buttons. One icon step is made a full screen width, so the first
# lands off the left edge, the second beside the battery, and any others off the right edge.
# The theme hides this indicator after this file loads, so apply-settings-remote.sh adds a small file that shows it again.
# KNULLI draws that indicator over everything, so while a game launches it would sit on the black screen until the game
# appears. A black cover hides it then: its clip area is a far corner, so nothing shows normally, but KNULLI ignores
# clip areas during the launch animation. Items in the screen view are drawn after the indicator, so the cover is on top.
from PIL import ImageFont
bold=lambda n:ImageFont.truetype('preview/Roboto-Bold.ttf',n)
pad=''
for ratio,left,W in [('4-3',30,640),('16-9',35,480*16/9)]:
 cover=''
 pad+=f'''  <view name="screen" ifSubset="aspect-ratio:{ratio}|{ratio}-auto">
    <controllerActivity name="controllerActivity">
      <imagePath>${{themeCustomizationsPath}}icons/controller.svg</imagePath>
      <color>ffffffaa</color>
      <activityColor>ffffff</activityColor>
      <hotkeyColor>ffffff</hotkeyColor>
      <horizontalAlignment>left</horizontalAlignment>
'''
 for size,h,a,b in [('small',16,16,16),('default',20,16,16),('large',24,20,20),('xlarge',30,24,26)]:
  # Clear of the longest 24-hour row, 100%. KNULLI enlarges theme text by 1.31 on screens under 720 lines, which on the
  # handheld turns size 16 into 19. The Wi-Fi and battery icons take 1.5 of the height between them.
  # On the handheld the gap after a two-digit reading matches the others in the row, so 100% just touches the icon. Over HDMI,
  # where it is usually charging, the icon stays clear of 100%.
  if ratio=='4-3':a,b=[{16:19,20:26,24:31,26:34}[n] for n in (a,b)]
  x=left+bold(a).getlength('00:00')+1.5*h+3*7.5+bold(b).getlength('100%')+(-.1*h if ratio=='4-3' else h/4)
  pad+=f'''      <pos ifSubset="font-size:{size}">{x/W-1:.5f} {(25-h/2)/480:.5f}</pos>
      <size ifSubset="font-size:{size}">1.2 {h/480:.5f}</size>
      <itemSpacing ifSubset="font-size:{size}">{1-h/W:.5f}</itemSpacing>
'''
  cover+=f'''      <pos ifSubset="font-size:{size}">{(x-h)/W:.5f} {(25-1.5*h)/480:.5f}</pos>
      <size ifSubset="font-size:{size}">{3*h/W:.5f} {3*h/480:.5f}</size>
'''
 pad+=f'''    </controllerActivity>
    <image name="controller-cover" extra="true">
      <path>${{themeCustomizationsPath}}icons/controller-cover.png</path>
{cover}      <clipRect>0.99 0.99 0.005 0.005</clipRect>
      <autoFade>false</autoFade>
      <zIndex>100</zIndex>
    </image>
  </view>
'''
icon=Path('optional/accents')/root/'icons/controller.svg'
icon.parent.mkdir(exist_ok=True)
icon.write_text('''<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">
<path fill="#ffffff" fill-rule="evenodd" d="M26 20 H70 C82 20 87 28 89 39 L94 66 C96 78 82 84 74 75 L64 62 H32 L22 75 C14 84 0 78 2 66 L7 39 C9 28 14 20 26 20 Z M25 30 V37 H18 V45 H25 V52 H33 V45 H40 V37 H33 V30 Z M61 41 m-5.5 0 a5.5 5.5 0 1 0 11 0 a5.5 5.5 0 1 0 -11 0 Z M75 41 m-5.5 0 a5.5 5.5 0 1 0 11 0 a5.5 5.5 0 1 0 -11 0 Z"/>
</svg>
''')
# The gamepad's own shape in the middle third, grown by two handheld pixels and softened, so the icon just goes dark. A
# round cover showed as a dot on light artwork.
S=192;blob=I.new('L',(S,S));blob.paste(svg(icon,S//3).getchannel('A'),(S//3,S//3))
blob=blob.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(3)).point(lambda v:min(255,round(v*1.5)))
cover=I.new('RGBA',(S,S));cover.putalpha(blob);cover.save(icon.with_name('controller-cover.png'),optimize=True)
text=text.replace('</theme>',view+clock+pad+'</theme>');ET.fromstring(text)
(Path('optional/accents')/xml).write_text(text)
with ZipFile('Art-Book-Next-Dimmed.zip') as old, ZipFile('Art-Book-Next-Accents.zip','w',ZIP_DEFLATED) as z:
 for n in old.namelist():z.writestr(n,text if n==str(xml) else old.read(n))
 for k in sizes:z.write(dest/(k+'.png'),root/'logos'/(k+'.png'))
 for n in ['controller.svg','controller-cover.png']:z.write(icon.with_name(n),root/'icons'/n)
from PIL import Image
import glob
a=Image.new('RGB',(768,9*158),'#242736')
for j,f in enumerate(sorted(glob.glob('optional/accents/*/*/*/logos/*.png'))):
 i=Image.open(f).resize((384,192));a.paste(i,(j%2*384,j//2*158-16),i)
a.save('preview/logo-sheet.png')
# Game list headers at handheld size: three in the theme's own slot first, then every logo at its new size.
from PIL import ImageFont
font=ImageFont.truetype('preview/Roboto-Bold.ttf',18)
sheet=I.new('RGB',(4*330,5*170),'#333')
for j,e in enumerate(ET.fromstring(text).findall('view[@name="basic,detailed"]/image')):
 logo=I.open(dest/(e.get('if').split("'")[1]+'.png'))
 for side,(h,dy) in enumerate([(50,0),(float(e.findtext('h'))*480,float(e.findtext('offsetY'))*480)]):
  tile=I.new('RGBA',(320,165),'#111111');w=min(round(h*2),230 if side==0 else 640);h=round(w/2)
  i=logo.resize((w,h),I.Resampling.LANCZOS);i.putalpha(i.getchannel('A').point(lambda t:round(t*2/3)))
  full=I.new('RGBA',tile.size);full.paste(i,(160-w//2,round(62.5+dy-h/2)));tile.alpha_composite(full)
  ImageDraw.Draw(tile).text((30,130),'First game in the list',font=font,fill='white')
  if side==0:
   if j<3:sheet.paste(tile.convert('RGB'),(j*330,0))
  else:sheet.paste(tile.convert('RGB'),((j+3)%4*330,(j+3)//4*170))
sheet.save('preview/game-list-logos.png')

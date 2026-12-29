from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image,ImageChops,ImageFilter
from zipfile import ZipFile
import io,cairosvg
import xml.etree.ElementTree as ET
with ZipFile('Art-Book-Next-RG35XX-H.zip') as z:
 assert len(z.namelist())==17 and not z.testzip()
 for name in z.namelist():
  assert name.startswith('userdata/theme-customizations/art-book-next/artwork/')
  assert z.read(name)==Path('deploy',name).read_bytes()
  i=Image.open(io.BytesIO(z.read(name)))
  assert i.size==(454,1080) and i.mode=='RGBA'
  assert not ImageChops.difference(i.getchannel('A'),Image.open('preview/original/nes.png').getchannel('A')).getbbox()
# Dimming only: the selected panel must stay in the carousel, with no overlay or saturation change.
for name in ['Art-Book-Next-Dimmed.zip','Art-Book-Next-Accents.zip']:
 with ZipFile(name) as z:
  assert not z.testzip()
  xml=ET.fromstring(z.read('userdata/theme-customizations/art-book-next/colors.xml'))
 assert xml.findtext('.//carousel/minLogoOpacity')=='0.25'
 assert not xml.findall('view[@name="system"]/image') and not [e for e in xml.iter() if 'saturation' in e.tag.lower()]
 # Game list logo sizes: one rule for every logo, and only in the package that has the logos.
 rules=xml.findall('view[@name="basic,detailed"]/image')
 covers=xml.findall('view[@name="screen"]/image')
 assert len(xml.findall('.//image'))==len(rules)+len(covers)
 with ZipFile(name) as z:logos=[Path(n).stem for n in z.namelist() if '/logos/' in n]
 assert sorted(e.get('if') for e in rules)==sorted(f"${{system.theme}} == '{k}'" for k in logos)
 # Clock row: in the package with the logos only, on screen and clear of the logo below (48).
 rows=xml.findall('view[@name="system,basic,detailed"]')
 assert len(rows)==(2 if logos else 0)
 for v in rows:
  hidden,row=v.findall('stackpanel')
  assert hidden.get('name')=='system-indicators' and hidden.findtext('visible')=='false'
  assert [e.tag for e in row if len(e)]==['clock','networkIcon','batteryIcon','batteryText']
  assert row.findall('networkIcon/networkIcon')[-1].text.endswith('network-icon-on.svg')
  for y,h in zip(row.findall('y'),row.findall('h')):
   assert y.get('ifSubset')==h.get('ifSubset') and 9<float(y.text)*480 and (float(y.text)+float(h.text))*480<=40.1
 # Extra controller icon: the first icon off the left edge, the second in clear space by the clock, the third off the right.
 pads=xml.findall('view[@name="screen"]/controllerActivity')
 assert len(pads)==(2 if logos else 0)
 for e,W in zip(pads,(640,480*16/9)):
  for a,b,c in zip(e.findall('pos'),e.findall('size'),e.findall('itemSpacing')):
   x,y=[float(v) for v in a.text.split()];h=float(b.text.split()[1])*480;x*=W;step=h+float(c.text)*W
   assert a.get('ifSubset')==b.get('ifSubset')==c.get('ifSubset')
   assert x+h<0 and x+step+h<=W/2 and x+2*step>=W and 9<y*480 and y*480+h<=40.1
   # On the handheld a two-digit reading ends at x 167 and the other gaps are 8 or 9 (measured from its own screenshots).
   if W==640 and a.get('ifSubset')=='font-size:default':assert 175.5<=x+step<=177,x+step
 # The black cover is centred on the icon and three times its size, solid where the icon is, and clipped to a corner it
 # never reaches, so it can only show while a game launches.
 assert len(covers)==len(pads)
 for e,c,W in zip(pads,covers,(640,480*16/9)):
  assert c.get('extra')=='true' and c.findtext('autoFade')=='false' and c.findtext('path').endswith('icons/controller-cover.png')
  cx,cy,cw,ch=[float(v) for v in c.findtext('clipRect').split()];assert 0<cx<cx+cw<1 and 0<cy<cy+ch<1
  assert len(c.findall('pos'))==len(c.findall('size'))==4
  for a,b,s,p,q in zip(e.findall('pos'),e.findall('size'),e.findall('itemSpacing'),c.findall('pos'),c.findall('size')):
   assert a.get('ifSubset')==p.get('ifSubset')==q.get('ifSubset')
   x,y=[float(v) for v in a.text.split()];h=float(b.text.split()[1])*480;x=x*W+h+float(s.text)*W+h/2;y=y*480+h/2
   px,py=[float(v) for v in p.text.split()];w,t=[float(v) for v in q.text.split()]
   assert abs((px+w/2)*W-x)<.1 and abs((py+t/2)*480-y)<.1 and abs(w*W-3*h)<.1 and abs(t*480-3*h)<.1
   assert px+w<cx and py+t<cy
 with ZipFile(name) as z:
  icons=[n for n in z.namelist() if '/icons/' in n]
  assert [Path(n).name for n in icons]==(['controller.svg','controller-cover.png'] if logos else [])
  if logos:
   im=Image.open(io.BytesIO(z.read(icons[1])));a=im.getchannel('A');S=im.width
   # Solid wherever the icon draws anything, with one handheld pixel to spare. The icon is the middle third of the cover.
   assert im.mode=='RGBA' and im.convert('RGB').getextrema()==((0,0),)*3
   shape=Image.new('L',(S,S));shape.paste(Image.open(io.BytesIO(cairosvg.svg2png(z.read(icons[0]),output_width=S//3))).getchannel('A'),(S//3,S//3))
   shape=shape.point(lambda v:255 if v>8 else 0).filter(ImageFilter.MaxFilter(7))
   assert ImageChops.multiply(ImageChops.invert(a),shape).getextrema()[1]<=12
   assert a.crop((0,0,S,1)).getextrema()[1]<=1 and a.crop((0,0,1,S)).getextrema()[1]<=1
 for e in rules:assert e.get('name')=='logo' and float(e.findtext('w'))==1 and .1<float(e.findtext('h'))<.5 and abs(float(e.findtext('offsetY')))<.1
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking'])
 page=b.new_page(viewport={'width':1400,'height':970})
 page.on('pageerror',lambda e:print(e))
 page.goto(Path('preview/index.html').resolve().as_uri())
 page.wait_for_function('ready',timeout=6000)
 page.evaluate('step(2)')
 def capture():
  return Image.open(io.BytesIO(page.locator('#custom').screenshot())).convert('RGB')
 dimmed=capture()
 page.locator('#dim').uncheck()
 normal=capture()
 page.locator('#dim').check()
 assert dimmed.crop((276,0,364,425)).tobytes()==normal.crop((276,0,364,425)).tobytes()
 assert dimmed.crop((0,40,200,400)).tobytes()!=normal.crop((0,40,200,400)).tobytes()
 page.evaluate('step(-2)')
 page.screenshot(path='preview/comparison.png')
 out=Image.new('RGB',(1280,1200))
 for j in range(17):
  assert page.evaluate('index')==j
  im=Image.open(io.BytesIO(page.locator('#custom').screenshot()))
  out.paste(im.resize((320,240)),(j%4*320,j//4*240))
  page.keyboard.press('ArrowRight')
 assert page.evaluate('index')==0
 page.keyboard.press('ArrowLeft')
 assert page.evaluate('index')==16
 page.keyboard.press('h');page.keyboard.press('l');page.locator('#compare').click()
 assert page.locator('#stock').is_hidden() and not page.locator('#help').is_checked() and not page.locator('#logo').is_checked()
 out.save('preview/screens.jpg',quality=93)
 b.close()

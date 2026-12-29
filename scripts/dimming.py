from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET
root=Path('userdata/theme-customizations/art-book-next')
p=Path('optional/dimming')/root/'colors.xml'
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text('''<theme>
  <formatVersion>7</formatVersion>
  <view name="system" ifSubset="system-view-artwork:custom">
    <carousel name="systemcarousel">
      <minLogoOpacity>0.25</minLogoOpacity>
    </carousel>
  </view>
</theme>
''')
assert ET.parse(p).findtext('.//minLogoOpacity')=='0.25'
with ZipFile('Art-Book-Next-Dimmed.zip','w',ZIP_DEFLATED) as z:
 for f in sorted((Path('deploy')/root/'artwork').glob('*.png')):z.write(f,f.relative_to('deploy'))
 z.write(p,root/'colors.xml')
with ZipFile('Art-Book-Next-Dimmed.zip') as z,ZipFile('Art-Book-Next-RG35XX-H.zip') as a:
 assert not z.testzip() and len(z.namelist())==18
 assert all(z.read(f)==a.read(f) for f in a.namelist())

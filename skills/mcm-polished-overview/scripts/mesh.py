from lxml import etree as E
from pathlib import Path
from PIL import Image
import subprocess,json
s=E.parse(str(next(Path('..').glob('*.svg'))))
r=s.getroot()
layer=next(e for e in r if '贯穿背景' in ''.join(e.attrib.values()))
for x in list(layer)[6:]:layer.remove(x)
for y in list(r):
 if y is not layer and E.QName(y).localname not in ('defs','title','desc'):r.remove(y)
s.write('background.svg',encoding='utf-8')
subprocess.run(['inkscape','background.svg','--export-filename=background.png','--export-background=#ffffff','--export-background-opacity=1'],check=True)
im=Image.open('background.png').convert('RGB')
rows=[]
n=104
for i in range(n):
 y0=940*i/n;y1=940*(i+1)/n;py=int((y0+y1)/2)
 X=[round(v*2199/72) for v in range(73)]
 stops=[(round(x*100000/2199),'%02x%02x%02x'%im.getpixel((x,py))) for x in X]
 rows.append((y0,y1,stops))
Path('mesh.json').write_text(json.dumps(rows))

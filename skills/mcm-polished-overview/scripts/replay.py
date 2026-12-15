"""Replay the frozen herb-workflow example into a fresh workspace."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from shutil import copyfile, which
from subprocess import run
from zipfile import ZipFile
import json, sys
from lxml import etree as E

p=ArgumentParser(description=__doc__)
p.add_argument('--out',type=Path,required=True,help='New directory. Existing output is never replaced.')
p.add_argument('--reference',type=Path,help='Local optional 4400×1769 raster; never fetched automatically.')
a=p.parse_args()
source=Path(__file__).resolve().parent
out=a.out.resolve()
ref=a.reference.resolve(strict=True) if a.reference else None
if not which('inkscape'): p.error('Inkscape CLI must be on PATH')
work=out/'build'
out.mkdir(parents=True,exist_ok=False)
work.mkdir()

def call(*args):
    run(args,cwd=work,check=True)

call(sys.executable,str(source/'draw_herb.py'),str(out))
svg=out/'药材径向干燥-流程主图.svg'
copyfile(svg,work/'halo.svg')
call('inkscape','halo.svg','--batch-process','--actions=select-by-element:text;object-to-path;export-filename:outlined.svg;export-text-to-path;export-do')
call(sys.executable,str(source/'mesh.py'))
copyfile(source/'offsets.json',work/'offsets.json')
pptx=out/'药材径向干燥-原生可编辑.pptx'
call(sys.executable,str(source/'convert.py'),str(pptx),*(['--reference',str(ref)] if ref else []))
s=E.parse(str(svg))
labels=[n.text for n in s.xpath('//*[local-name()="text"]')]
with ZipFile(pptx) as z:
    assert z.testzip() is None
    tree=E.fromstring(z.read('ppt/slides/slide1.xml'))
    tr=tree.xpath('//*[local-name()="spTree"]')[0]
    group=tr.xpath('./*[local-name()="grpSp"]')[0]
    boxes=group.xpath('.//*[local-name()="txBody"]')
    assert labels==[''.join(box.xpath('.//*[local-name()="t"]/text()')) for box in boxes]
    assert len(boxes)==91
    assert not group.xpath('.//*[local-name()="pic" or local-name()="blip"]')
    assert len(tr.xpath('./*[local-name()="pic"]'))==int(ref is not None)
def sha(p):return sha256(p.read_bytes()).hexdigest()
m={'schema':1,'fixture':'herb-workflow-2026-12-14','reference_included':ref is not None,'svg_sha256':sha(svg),'pptx_sha256':sha(pptx),'native_text_boxes':len(boxes),'native_freeforms':len(group.xpath('.//*[local-name()="custGeom"]')),'reproduction_bitmap_count':0}
(out/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(m,ensure_ascii=False,indent=2))

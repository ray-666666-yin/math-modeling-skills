from math import *
from lxml import etree as E
from svgpathtools import parse_path,Line,CubicBezier,QuadraticBezier,Arc
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from pathlib import Path
import re,sys,json
A='http://schemas.openxmlformats.org/drawingml/2006/main'
P='http://schemas.openxmlformats.org/presentationml/2006/main'
from PIL import Image
from io import BytesIO
import argparse
parser=argparse.ArgumentParser(description='Build the native editable 2026 herb workflow PPTX.')
parser.add_argument('output')
parser.add_argument('--reference',help='Optional locally supplied 4400×1769 PNG reference, not distributed.')
cli=parser.parse_args()
ref=Image.open(cli.reference).convert('RGB') if cli.reference else None
if ref is not None and ref.size!=(4400,1769): parser.error('reference must be 4400 × 1769 pixels')
yoff=906.5 if ref is not None else 0
svg=E.parse(str(next(Path('..').glob('*.svg')))).getroot()
def loc(e):return E.QName(e).localname
def tag(node,ns,n,attrs=None,**kw): return E.SubElement(node,f'{{{ns}}}{n}',{k:str(v) for k,v in (attrs or {}).items()}|{k:str(v) for k,v in kw.items()})
def a(node,n,**kw):return tag(node,A,n,kw)
def p(node,n,**kw):return tag(node,P,n,kw)
def ident(z):return z
def tf(s,f):
    for op,b in re.findall(r'(\w+)\(([^)]+)\)',s or ''):
        v=list(map(float,re.split(r'[,\s]+',b.strip())))
        if op=='translate': q=complex(v[0],v[1] if len(v)>1 else 0);fn=lambda z,q=q:z+q
        elif op=='rotate': q=complex(cos(radians(v[0])),sin(radians(v[0]))); h=complex(*v[1:]) if len(v)==3 else 0; fn=lambda z,q=q,h=h:(z-h)*q+h
        elif op=='scale': sx,sy=v[0],v[-1];fn=lambda z,sx=sx,sy=sy:complex(z.real*sx,z.imag*sy)
        else: raise ValueError((op,b))
        f=lambda z,f=f,fn=fn:f(fn(z))
    return f
def length(z):return round(z*9525)
def intpct(x):return round(x*100000)
grad={e.get('id'):e for e in svg.iter() if loc(e) in ('linearGradient','radialGradient')}
def srgb(parent,c,op):
    col=a(parent,'srgbClr',val=c.strip('#').upper())
    if op!=1:a(col,'alpha',val=intpct(op))
    return col
def paint(parent,c,op,f,bbox):
    if not c or c=='none':a(parent,'noFill')
    elif c.startswith('url'):
        e=grad[c[5:-1]]
        radial=loc(e)=='radialGradient'
        g=a(parent,'gradFill',rotWithShape=0); stops=a(g,'gsLst')
        for st in e:
            pos=float(st.get('offset')); col=st.get('stop-color'); alpha=float(st.get('stop-opacity','1'))*op
            if radial:pos=pos
            srgb(a(stops,'gs',pos=intpct(pos)),col,alpha)
        stops[:]=sorted(stops,key=lambda x:int(x.get('pos')))
        if radial:
            a(a(g,'path',path='circle'),'fillToRect',l=50000,t=50000,r=50000,b=50000)
            a(g,'tileRect')
        else:
            x,y,X,Y=bbox
            dx=(float(e.get('x2').rstrip('%'))-float(e.get('x1').rstrip('%')))/100
            dy=(float(e.get('y2').rstrip('%'))-float(e.get('y1').rstrip('%')))/100
            # SVG objectBoundingBox: normal after inverse-transpose, including local affine transform.
            u=f(1)-f(0);v=f(1j)-f(0);det=u.real*v.imag-u.imag*v.real
            ux=dx/max(1e-5,X-x);uy=dy/max(1e-5,Y-y)
            gx=(v.imag*ux-u.imag*uy)/det;gy=(-v.real*ux+u.real*uy)/det
            a(g,'lin',ang=round(degrees(atan2(gy,gx))%360*60000)%21600000,scaled=0)
    else:srgb(a(parent,'solidFill'),c,op)
def bbox(cmds):
    xs=[v.real for _,*Pts in cmds for v in Pts];ys=[v.imag for _,*Pts in cmds for v in Pts]
    return (min(xs),min(ys),max(xs),max(ys))
def cmds_path(d):
    out=[]
    for path in parse_path(d).continuous_subpaths():
        if not path:continue
        close=path[0].start==path[-1].end
        out.append(('M',path[0].start))
        for seg in path:
            for s in (seg.as_cubic_curves(max(1,ceil(abs(seg.delta)/50))) if isinstance(seg,Arc) else [seg]):
                if isinstance(s,Line):out.append(('L',s.end))
                elif isinstance(s,QuadraticBezier):out.append(('Q',s.control,s.end))
                elif isinstance(s,CubicBezier):out.append(('C',s.control1,s.control2,s.end))
                else:raise ValueError(type(s))
        if close:out.append(('Z',))
    return out
def cmds(e):
    if loc(e)=='path':return cmds_path(e.get('d'))
    if loc(e)=='ellipse':
        x,y,rx,ry=[float(e.get(k)) for k in ('cx','cy','rx','ry')]
        c=complex(x,y);out=[('M',c+rx)]
        k=4*(sqrt(2)-1)/3
        unit=[1,1j,-1,-1j,1]
        scale=lambda z:c+complex(z.real*rx,z.imag*ry)
        for u,v in zip(unit,unit[1:]):out.append(('C',scale(u+k*v),scale(v+k*u),scale(v)))
        return out+[('Z',)]
    x,y,w,h=[float(e.get(k)) for k in ('x','y','width','height')]
    r=min(float(e.get('rx','0')),w/2,h/2);X=x+w;Y=y+h
    if r<.001:return [('M',complex(x,y)),('L',complex(X,y)),('L',complex(X,Y)),('L',complex(x,Y)),('Z',)]
    return cmds_path(f'M{x+r} {y} H{X-r} A{r} {r} 0 0 1 {X} {y+r} V{Y-r} A{r} {r} 0 0 1 {X-r} {Y} H{x+r} A{r} {r} 0 0 1 {x} {Y-r} V{y+r} A{r} {r} 0 0 1 {x+r} {y}Z')
last=20
def shape(parent,name,is_text=False,is_group=False):
    global last
    last+=1
    base=p(parent,'grpSp' if is_group else 'sp')
    n=p(base,'nvGrpSpPr' if is_group else 'nvSpPr')
    p(n,'cNvPr',id=last,name=name)
    fn=p(n,'cNvGrpSpPr' if is_group else 'cNvSpPr')
    if is_text:fn.set('txBox','1')
    p(n,'nvPr')
    pr=p(base,'grpSpPr' if is_group else 'spPr')
    return base,pr
def xfrm(pr,box,ang=None,grp=False):
    x,y,w,h=box
    t=a(pr,'xfrm',**({'rot':round(ang%360*60000)%21600000} if ang else {}))
    a(t,'off',x=length(x),y=length(y));a(t,'ext',cx=max(1,length(w)),cy=max(1,length(h)))
    if grp:
        a(t,'chOff',x=length(x),y=length(y));a(t,'chExt',cx=max(1,length(w)),cy=max(1,length(h)))
    return t
def rectgeom(pr):
    a(a(pr,'prstGeom',prst='rect'),'avLst')
def pathgeom(pr,cmd,x,y,w,h):
    c=a(pr,'custGeom')
    for key in ('avLst','gdLst','ahLst','cxnLst'):a(c,key)
    a(c,'rect',l='l',t='t',r='r',b='b')
    # Coordinate unit is 0.001px inside shape; preserve fractional values without long XML.
    pp=a(a(c,'pathLst'),'path',w=max(1,round(w*1000)),h=max(1,round(h*1000)))
    for op,*points in cmd:
        o=a(pp,{'M':'moveTo','L':'lnTo','Q':'quadBezTo','C':'cubicBezTo','Z':'close'}[op])
        for z in points:a(o,'pt',x=round((z.real-x)*1000),y=round((z.imag-y)*1000))
collected=[]
def graphic(parent,e,f,name,orig=None,radials=True):
    if orig is None: orig=cmds(e)
    local=bbox(orig)
    fil=e.get('fill','none')
    if radials and fil.startswith('url') and loc(grad[fil[5:-1]])=='radialGradient':
        return radial_shape(parent,e,f,name,orig,grad[fil[5:-1]])
    cm=[(op,*(f(z) for z in pts)) for op,*pts in orig]
    x,y,X,Y=bbox(cm);w=max(.06,X-x);h=max(.06,Y-y)
    _,pr=shape(parent,name); xfrm(pr,(x,y,w,h));pathgeom(pr,cm,x,y,w,h)
    op=float(e.get('opacity','1'))
    paint(pr,e.get('fill','black'),op,f,local)
    sw=float(e.get('stroke-width','1')); st=e.get('stroke','none')
    u=f(1)-f(0);v=f(1j)-f(0); sc=sqrt(abs(u.real*v.imag-u.imag*v.real))
    if st!='none':
        ln=a(pr,'ln',w=length(sw*sc),cap='rnd',cmpd='sng',algn='ctr')
        paint(ln,st,op,f,local)
        dash=e.get('stroke-dasharray')
        if dash:
            d,g=map(float,dash.split());a(a(ln,'custDash'),'ds',d=intpct(d/sw),sp=intpct(g/sw))
        a(ln,'round')
def c_rgb(c):return [int(c[i:i+2],16) for i in (1,3,5)]
def gradient_sample(table,t):
    for (r0,c0,a0),(r1,c1,a1) in zip(table,table[1:]):
        if t<=r1:
            u=(t-r0)/(r1-r0)
            return ([a*(1-u)+b*u for a,b in zip(c0,c1)],a0*(1-u)+a1*u)
    return table[-1][1:]
def radial_shape(parent,e,f,name,orig,gr):
    x,y,X,Y=bbox(orig)
    center=complex((x+X)/2,(y+Y)/2)
    # Pure vector elliptical gradients. Explicit solid-alpha bands preserve radial
    # opacity across PPT and Impress; the panel owns all bands as a single group.
    group,pr=shape(parent,name+' · 径向光影',is_group=True)
    o=float(e.get('opacity','1'))
    table=[(float(q.get('offset')),c_rgb(q.get('stop-color')),float(q.get('stop-opacity','1'))*o) for q in gr]
    alpha0=table[-1][2]; prev=[0,0,0]; ap=0
    N=80 if alpha0<1 else 54
    for i in range(N):
        r=(N-i)/N
        desired,alpha=gradient_sample(table,max(0,r-.5/N))
        if alpha0>=.999:
            color=desired; current=1
        else:
            current=(alpha-ap)/(1-ap)
            if current<1e-6: continue
            color=[(alpha*v-(1-current)*ap*w)/current for v,w in zip(desired,prev)]
        el=E.Element('path',fill='#'+''.join(f'{round(max(0,min(255,x))):02x}' for x in color),opacity=str(current))
        prc=[(op,*(center+(v-center)*r for v in pts)) for op,*pts in orig]
        graphic(group,el,f,'渐变阶',orig=prc,radials=False)
        ap=alpha;prev=desired
    if e.get('stroke') and e.get('stroke')!='none':
        el=E.Element('path',fill='none',stroke=e.get('stroke'),opacity=str(o))
        el.set('stroke-width',e.get('stroke-width','1'))
        graphic(group,el,f,'原轮廓',orig=orig,radials=False)
    fit_group(group,pr)
halo_src={}
for ee in E.parse('outlined.svg').iter():
    if loc(ee)=='path' and ee.get('aria-label') and 'paint-order:stroke' in ee.get('style',''):
        halo_src[ee.get('aria-label')]=ee.get('d')
def label(parent,e,f):
    z=f(complex(float(e.get('x')),float(e.get('y'))))
    u=f(1)-f(0); v=f(1j)-f(0); scale=abs(u); angle=degrees(atan2(u.imag,u.real))
    s=float(e.get('font-size'))*scale
    family=e.get('font-family').split(',')[0]
    text=e.text
    if e.get('stroke') and text in halo_src:
        under=E.Element('path',d=halo_src[text],fill=e.get('stroke'),stroke=e.get('stroke'))
        under.set('stroke-width',e.get('stroke-width'))
        graphic(parent,under,f,'底部浅色描边 · '+text)
    center=e.get('text-anchor')=='middle'; right=e.get('text-anchor')=='end'
    assert e.get('text-anchor') in ('start','middle','end')
    # Designed as baselines rather than textbox centers; compensate for internal ascent.
    default={'Liberation Serif':.89,'Noto Sans CJK SC':1.16,'Noto Serif CJK SC':1.151}[family]
    offs=offsets.get(family,default)*s
    w=(len(text)+.60)*s;h=1.54*s
    xc=0 if center else (-.5*w if right else .5*w)
    yc=h/2-offs
    co=complex(cos(radians(angle)),sin(radians(angle)))
    zz=z+complex(xc+{'温度场 T':3.28,'含水率场 C':3.31,'初值约束 Logistic 拟合环境边界':5.74,'临界根约为 206899.916 s':2.86,'从 Q2 模型独立重算':6.60}.get(text,0),yc)*co
    sp,pr=shape(parent,text,True); xfrm(pr,(zz.real-w/2,zz.imag-h/2,w,h),angle);rectgeom(pr)
    a(pr,'noFill');a(a(pr,'ln'),'noFill')
    tb=p(sp,'txBody')
    b=a(tb,'bodyPr',lIns=0,rIns=0,tIns=0,bIns=0,wrap='none',anchor='t',vertOverflow='overflow')
    a(b,'noAutofit');a(tb,'lstStyle')
    pa=a(tb,'p')
    pp=a(pa,'pPr',algn='ctr' if center else ('r' if right else 'l'),marL=0,marR=0,indent=0)
    # Keep an explicit run font so no theme substitution applies.
    size=round(s*.75*100)
    seq=[(text,family)]
    if family=='Liberation Serif':
        seq=[(q,'Noto Serif' if q in '₊₋' else family) for q in re.split('([₊₋])',text) if q]
    for q,ff in seq:
        r=a(pa,'r')
        rp=a(r,'rPr',lang='zh-CN',sz=size,b='1' if int(e.get('font-weight','400'))>=650 else '0',i='1' if e.get('font-style')=='italic' else '0',kern=10)
        paint(rp,e.get('fill'),1,ident,(0,0,1,1))
        a(rp,'latin',typeface=ff);a(rp,'ea',typeface=ff);a(rp,'cs',typeface=ff)
        t=a(r,'t');t.text=q
    a(pa,'endParaRPr',lang='zh-CN',sz=size)
    collected.append((last,text,z.real,z.imag,s,family,angle))
def contents(parent,e,f):
    anonymous=0
    els=list(e)
    if '贯穿背景' in ''.join(e.attrib.values()):
        gb,pp=shape(parent,'连续底色 · 可整体移动的原生渐变',is_group=True)
        for i,(y0,y1,stops) in enumerate(json.loads(Path('mesh.json').read_text())):
            _,pr=shape(gb,f'底色渐变 {i+1:02}')
            xfrm(pr,(0,yoff+y0,2200,y1-y0+.035))
            rectgeom(pr)
            g=a(pr,'gradFill',rotWithShape=0)
            sl=a(g,'gsLst')
            for at,co in stops:srgb(a(sl,'gs',pos=at),co,1)
            a(g,'lin',ang=0,scaled=0)
            a(a(pr,'ln'),'noFill')
        xfrm(pp,(0,yoff,2200,940),grp=True); els=els[6:]
    for el in els:
        k=loc(el)
        if k=='g':
            name=el.get('{http://www.inkscape.org/namespaces/inkscape}label')
            if not name: anonymous+=1;name=f'细节 {anonymous:02}'
            g,pr=shape(parent,name,is_group=True)
            contents(g,el,tf(el.get('transform'),f)); fit_group(g,pr)
        elif k=='text':label(parent,el,f)
        elif k in ('path','rect','ellipse'):
            kind={'path':'曲线','ellipse':'椭圆','rect':'底框'}[k]
            graphic(parent,el,f,f'{kind} {last+1:04}')
        else:assert k in ('defs','desc','title'),k
def fit_group(g,pr):
    bs=[]
    for child in g:
        for match in child.xpath('./*[local-name()="spPr" or local-name()="grpSpPr"]/*[local-name()="xfrm"]'):
            off=match.find('{'+A+'}off');ext=match.find('{'+A+'}ext')
            xl=int(off.get('x'));yl=int(off.get('y'))
            bs.append((xl,yl,xl+int(ext.get('cx')),yl+int(ext.get('cy'))))
    x=min(b[0] for b in bs);y=min(b[1] for b in bs); X=max(b[2] for b in bs);Y=max(b[3] for b in bs)
    xfrm(pr,(x/9525,y/9525,(X-x)/9525,(Y-y)/9525),grp=True)
offsets=json.loads(Path('offsets.json').read_text()) if Path('offsets.json').exists() else {}
with ZipFile(Path(__file__).resolve().parents[1]/'assets'/'base.pptx') as zin,ZipFile(cli.output,'w',ZIP_DEFLATED,compresslevel=6) as zout:
    for name in zin.namelist():
        raw=zin.read(name)
        if name=='ppt/presentation.xml':
            root=E.fromstring(raw)
            root.find('{'+P+'}sldSz').set('cy',str(length(940+yoff)))
            raw=E.tostring(root,encoding='utf-8',xml_declaration=True)
        if ref is None and name=='ppt/slides/_rels/slide1.xml.rels':
            root=E.fromstring(raw)
            for rel in root:
                if rel.get('Type','').endswith('/image'): root.remove(rel);break
            raw=E.tostring(root,encoding='utf-8',xml_declaration=True)
        if name=='ppt/media/image.png':
            if ref is None: continue
            stream=BytesIO();ref.save(stream,format='PNG',compress_level=5);raw=stream.getvalue()
        if name=='ppt/slides/slide1.xml':
            r=E.fromstring(raw); tr=r.find('.//{'+P+'}spTree')
            pic=tr.find('{'+P+'}pic')
            tr.remove(pic)
            g,pr=shape(tr,'药材径向干燥｜展开原生矢量与文字',is_group=True)
            contents(g,svg,lambda z:z+yoff*1j); xfrm(pr,(0,yoff,2200,940),grp=True)
            if ref is not None:
                pic.find('.//{'+P+'}cNvPr').set('name','用户提供的上方参考图（仅对照）')
                _,mask=shape(tr,'对照留白｜白色隔带')
                xfrm(mask,(0,884.5,2200,22)); rectgeom(mask)
                paint(mask,'#ffffff',1,ident,(0,0,1,1)); a(a(mask,'ln'),'noFill')
                tr.append(pic)
            raw=E.tostring(r,encoding='utf-8',xml_declaration=True)
        zout.writestr(ZipInfo(name,date_time=(2026,1,1,0,0,0)),raw,compress_type=ZIP_DEFLATED,compresslevel=6)
Path('text_geometry.json').write_text(json.dumps(collected,ensure_ascii=False))
print('Total native shapes/groups',last-20,'text boxes',len(collected))

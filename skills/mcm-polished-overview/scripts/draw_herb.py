# coding: utf-8
from math import *
from random import Random
from html import escape
from pathlib import Path
from scipy.special import j0
import os,subprocess,sys
root=Path(sys.argv[1]).resolve()
root.mkdir(parents=True,exist_ok=True)
os.chdir(root)
W,H=2200,940
doc=[]
add=doc.append
rng=Random(90); U=rng.uniform
ink="#292f36"; edge="#534942"; gold="#988154"; och="#99552e"; blue="#1d587b"; teal="#206b67"; sea="#388490"; red="#b63f3c"; smoke="#4e5860"; pale="#fffdf1"
cn="Noto Sans CJK SC, Source Han Sans SC, Microsoft YaHei, sans-serif"
sc="Noto Serif CJK SC, Source Han Serif SC, SimSun, serif"
rom="Liberation Serif,Times New Roman,serif"; math="DejaVu Serif, Noto Serif CJK SC, serif"
add(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="{W}" height="{H}" viewBox="0 0 {W} {H}" stroke-linecap="round" stroke-linejoin="round"><title>药材径向干燥的热湿传递、终点判定与收缩模型</title><desc>从左至右，简化基准、耦合求解、固定半径下的终点、由第二问独立扩展的收缩模型与数值验证。数据来自归档计算。图形均为独立编辑的矢量对象。</desc><defs>')
def grad(k,colors,d="v"):
    kind="radialGradient" if d=="r" else "linearGradient"
    attr={"h":'x1="0%" y1="0%" x2="100%" y2="0%"',"v":'x1="0%" y1="0%" x2="0%" y2="100%"',"d":'x1="12%" y1="4%" x2="88%" y2="96%"',"r":'cx="50%" cy="50%" r="50%"'}[d]
    add(f'<{kind} id="{k}" {attr}>')
    for i,c in enumerate(colors.split()):
        a=c.split('/')
        add(f'<stop offset="{i/(len(colors.split())-1):.3f}" stop-color="#{a[0]}" stop-opacity="{a[1] if len(a)>1 else 1}"/>')
    add(f'</{kind}>')
for k,c,d in [
("sky","fcf1d6 f8f4e5 e6f1ed d6eef5 d9eaf5 c5e2ed","h"),("mint","edf6ec/0 eafaff/.18 f8f6df/.85","v"),("vapor","ffffff/.2 ffffff/.88","v"),("warm","ffc069/.95 ffcc8c/0","r"),("cool","99d6e3/.78 bde4f1/0","r"),("cast","686155/.35 686155/0","r"),("glow","ffffef/.96 ffffff/0","r"),
("sign","fff8df f2e5c8 ebd8b5","v"),("sign2","fafbd2 e7edb9 dfe9b5","v"),("note","fffef6 fffbf1 f4f0df","d"),("thin","fffef9 f4f7f3 e0ecf1","v"),("yellow","ffffe9 f2f4d2 e0ecc8","v"),
("brass","846143 d0a261 f7d898 e5b876 a77645","h"),("steel","a0afb0 d8e5e4 fdfbf0 bccacd 8b9fa7","h"),("rail","8fa9ae e9f2eb f8f5e2 b0c2c7 7c919b","v"),("wood","ae7748 edbc80 d99859 aa6036 804325","v"),("skin","e2ad6c f9d093 d18a49 b06638 844627","v"),("root","fef3c6 f9dfa4 f4cd8b f7dda6 e7b273","r"),("fan","fff9df d3e0d7 9db5bb 819da9","d"),("enamel","f2f7db c4d9c5 a0c2ba 719da1","v"),("oven","b59471 e9c295 fce2b1 fef2d6 f3d49e","d"),("glass","fffbe9 e6f6f0 c4e7e3 afd3d8","d"),("leaf","d6de91 9fc17f 5a9673 376657","d"),("leaf2","dfe2a0 bdc980 8ba95f 627a53","d"),
("amber","fff2a4 f7cb71 ee924d","d"),("drop","f9ffff a4dfed 5cafd4","d"),("ring","fffdf1 e3f2ea b6d9d3 95c7c7","r"),("ring2","fff5c7 ecc480 e2a968","r"),("rose","f8a889 e57462 c65445","d"),("teal","98cebc 4b9e97 397c7f","d"),("fade","75b8d7/.32 cde4ea/.04","v")]:grad(k,c,d)
add('</defs>')
def paint(s): return f'url(#{s[1:]})' if s.startswith('@') else s
def att(f='none',s='none',w=1,o=1,d=''):
    return f'fill="{paint(f)}"'+(f' stroke="{paint(s)}" stroke-width="{w}"' if s!='none' else '')+(f' opacity="{o}"' if o!=1 else '')+(f' stroke-dasharray="{d}"' if d else '')
def g(name="",tf="",layer=False,o=1):
    add('<g'+(f' inkscape:label="{name}"' if name else '')+(' inkscape:groupmode="layer"' if layer else '')+(f' transform="{tf}"' if tf else '')+(f' opacity="{o}"' if o!=1 else '')+'>')
def end():add('</g>')
def layer(name):g(name,layer=True)
def p(d,*a,**kw):add(f'<path d="{d}" {att(*a,**kw)}/>')
def line(x,y,u,v,s=ink,w=2,o=1,d=""):p(f'M{x:.2f} {y:.2f} L{u:.2f} {v:.2f}','none',s,w,o,d)
def el(x,y,rx,ry,*a,**kw):add(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" {att(*a,**kw)}/>')
def c(x,y,r,*a,**kw):el(x,y,r,r,*a,**kw)
def rect(x,y,w,h,r,*a,**kw):add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {att(*a,**kw)}/>')
def t(x,y,z,size=27,col=ink,b=400,ff=cn,a="middle",it=0,halo=None):
    add(f'<text x="{x}" y="{y}" font-size="{size}" font-family="{ff}" text-anchor="{a}" fill="{col}" font-weight="{b}"'+(' font-style="italic"' if it else '')+(f' paint-order="stroke" stroke="{halo}" stroke-width="5"' if halo else '')+'>'+escape(str(z))+'</text>')
def ser(x,y,z,size=28,col=blue,b=700,**kw):t(x,y,z,size,col,b,sc,**kw)
def num(x,y,z,size=30,col=blue,b=700,**kw):t(x,y,z,size,col,b,rom,**kw)
def sym(x,y,z,size=27,col=ink,**kw):t(x,y,z,size,col,400,rom,it=1,**kw)
def pts(q):return " ".join(f'{x:.2f},{y:.2f}' for x,y in q)
def poly(q,*a,**kw):p('M'+pts(q)+'Z',*a,**kw)
def arr(x,y,u,v,s=edge,w=2.8,h=13,o=1):
    ang=atan2(v-y,u-x);a=cos(ang);b=sin(ang)
    line(x,y,u-.78*h*a,v-.78*h*b,s,w,o)
    poly([(u,v),(u-h*a-h*b*.42,v-h*b+h*a*.42),(u-.82*h*a,v-.82*h*b),(u-h*a+h*b*.42,v-h*b-h*a*.42)],s,s,.9,o)
def flow(path,x,y,deg=90,cl="#a4773c"):
    for w,col,o in [(19,'#efaf49',.11),(11,'#fff6c9',.9),(6.7,cl,.85),(3.1,'#fff4b5',1)]:p(path,'none',col,w,o)
    g(tf=f'translate({x},{y}) rotate({deg})')
    p('M1 0 L-18 -10 L-14 -2 L-14 2 L-18 10Z','#ffe6a2',cl,2.3);end()
def plaque(x,y,w,h,f='@note',s=gold,sw=2.5,r=4,j=1.9,shadow=True):
    a,b=x+w,y+h
    d=f'M{x+r} {y} Q{x+w*.33} {y+j} {a-r} {y-.4} Q{a+1} {y} {a} {y+r} Q{a-j} {y+h*.4} {a+.2} {b-r} Q{a+.4} {b} {a-r} {b} Q{x+w*.51} {b-j} {x+r} {b+.4} Q{x-.25} {b} {x} {b-r} Q{x+j} {y+h*.45} {x} {y+r} Q{x} {y-.5} {x+r} {y}Z'
    if shadow:
        g(tf='translate(2.5,4.5)');p(d,'#745a3f','none',0,.14);end()
        p(d,'none','#fffef1',6,.77)
    p(d,f,s,sw)
    if h>=44:p(f'M{x+6} {y+6} Q{x+w*.5} {y+8} {a-7} {y+5}','none','#ffffff',2,.78)
def rivet(x,y,r=5):
    c(x,y,r,'@rail',edge,1.3);line(x-r*.5,y+r*.5,x+r*.5,y-r*.5,edge,1.25,.9)
def pipe(path,width=24):
    for k,s in [(1,edge),(.85,'#82969c'),(.61,'#b8c5c4'),(.3,'#eaf0e7'),(.09,'#fffdef')]:p(path,'none',s,width*k)
def drop(x,y,r=1,ang=0):
    g(tf=f'translate({x} {y}) rotate({ang}) scale({r})')
    p('M0 -19 C-3 -11 -13 -3 -13 5 C-13 21 13 23 13 5 C13 -4 4 -11 0 -19Z','@drop','#477c8f',2)
    p('M-6 0 Q-12 9 -4 12','none','#ffffff',2.6);end()
def leaf(x,y,length,ang,bend=1,f='@leaf'):
    g(tf=f'translate({x} {y}) rotate({ang}) scale({length/100:.3f} {bend*length/100:.3f})')
    p('M0 0 C28 -29 59 -32 100 -10 C79 -9 72 7 52 13 Q30 20 0 0Z',f,'#4b684d',2.25)
    p('M-4 1 Q41 -8 91 -10','none','#465f48',1.9)
    p('M3 -4 Q37 -28 75 -17','none','#f9f5b9',2,.57)
    for i in range(4):
        h=20+15*i;z=-3-i*1.6
        p(f'M{h} {z} q5 -8 13 {-14+i} M{h+3} {z} q9 7 16 {14-i*2}','none','#466b51',1.3,.72)
    end()
def sprig(x,y,ang=0,m=1):
    g("药材枝叶",f"translate({x} {y}) rotate({ang}) scale({m})")
    p("M0 0 C-22 -33 -13 -84 -53 -166","none","#4d6849",5)
    p("M0 0 C-23 -33 -15 -84 -54 -166","none","#d1c87a",2)
    for i,(a,b,l,r,sg) in enumerate([(-12,-33,81,-156,1),(-17,-61,104,-23,-1),(-22,-85,104,-139,1),(-32,-115,84,-34,-1),(-45,-146,72,-105,1),(-43,-143,68,-62,-1)]):leaf(a,b,l,r,sg,'@leaf' if i%3 else '@leaf2')
    end()
def face(x,y,rx,ry,rot=0,m=1):
    # Irregular bark, cambium and wood rays in the transverse plane
    g('药材断面',f'translate({x},{y}) rotate({rot}) scale({rx/100:.4f},{ry/100:.4f})')
    def radius(q):return 1+.021*sin(5*q)+.026*sin(3*q-.3)+.012*cos(9*q)+.006*cos(17*q)
    def xy(q,r):return (cos(q)*r*radius(q),sin(q)*r*radius(q))
    def ring(r,f,s,w):poly([xy(a*pi/80,r) for a in range(160)],f,s,w)
    ring(100,'#bc7943',edge,2.8/m);ring(94,'#fae4ab','#96512a',1.7/m);ring(88,'@root','#ca9652',1.6/m)
    for i in range(66):
        a=i*pi/33+U(-.025,.025); r=U(6,69)
        p('M'+pts([xy(a,r),xy(a+.021,r+(86-r)*.45),xy(a+U(-.02,.025),U(77,89))]),'none',rng.choice(['#dfa164','#ac743c','#ffeeb9','#fff5d4']),U(.7,2.7),U(.52,.89))
        if i%3==0:
            v=U(45,79)
            for k in range(3):el(*xy(a+k*.032,v+U(-4,4)),U(.5,1.8),U(.9,2),'#915629','none',1,.63)
    for r in (23,48,64,81):ring(r,'none','#d3a05b',1.1)
    for i in range(20):
        a=U(0,2*pi);line(*xy(a,95),*xy(a+.04,100),'#714528',2)
    ring(12,'#dc9955','#ad6c39',1.6)
    end()
layer('01 · 贯穿背景与气流')
rect(0,0,W,H,0,"@sky");rect(0,0,W,H,0,'@mint')
el(440,318,781,579,'@warm','none',1,.62);el(1370,547,950,590,'@cool','none',1,.62)
el(985,340,661,561,'@glow','none',1,.75);el(2141,706,461,606,'@warm','none',1,.41)
for i in range(6):
    y=165+i*112
    p(f'M-12 {y} C300 {y-135} 442 {y+99} 750 {y-5} S1078 {y-72} 1328 {y+23} S1867 {y-141} 2240 {y-40}','none','#fffefa',U(11,62),U(.12,.28))
for x,y,s in [(1770,836,1),(810,921,.65),(-65,901,.9),(1320,950,.66),(2000,321,.5)]:
    g(tf=f'translate({x} {y}) scale({s})')
    p('M-390 219 Q-410 -5 -207 30 C-175 -41 -81 -66 -34 -31 Q68 -206 221 -97 Q334 -165 394 -62 Q520 -68 555 227Z','@vapor','none',0,.72)
    end()
for i in range(415):
    x,y=U(0,W),U(0,H);c(x,y,U(.45,2.9),'#ffffff','none',0,U(.26,.94))
# Ductwork and drying shelf provide a common setting across panels
pipe('M-14 137 H452 Q476 137 476 161 V172',22)
pipe('M1714 -14 V14 Q1714 125 1835 125 H2119 Q2147 125 2147 153 V970',33)
for y in [172,245,810,875,914]:rect(2124,y,46,12,3,'@steel',edge,2)
for x in [35,106,295,430]:rect(x,121,11,31,2,'@rail',edge,1.8)
p('M-14 896 Q528 881 992 901 T2220 897 V961 H-14Z','#d6c8a0','none',0,.36)
for y in [899,916,939]:
    p(f'M-14 {y} Q593 {y-9} 967 {y} T2230 {y-3}',"none","#957857",1.6,.55)
for i in range(106):
    x,y=U(0,2200),U(901,938);line(x,y,x+U(2,41),y+U(-1,1),'#927359',U(.6,2.5),.38)
end()

def dial(x,y,r,ang=-44,lab='°C',stop=False):
    g("计时表" if stop else "仪表",f'translate({x},{y}) rotate({8 if stop else -5}) scale({r/50:.4f})')
    if stop:
        el(0,-62,13,14,'none',edge,4)
        rect(-5,-61,10,17,2,'@steel',edge,2);rect(-10,-67,20,8,2,'@rail',edge,2)
        g(tf='rotate(46)');rect(-8,-58,16,12,2,'@rose',edge,2);end()
    else:rect(-10,43,20,22,3,'@brass',edge,2)
    c(2,3,51,'#674d38','none',0,.26);c(0,0,50,'@fan',edge,2.8);c(0,0,42,'@note',edge,1.8)
    if not stop:p('M12 -33 A35 35 0 0 1 35 3','none','#d17a5e',6)
    for i in range(0,60 if stop else 47):
        a=radians(6*i-(90 if stop else 228))
        a1=31 if i%5==0 else 34
        line(a1*cos(a),a1*sin(a),38*cos(a),38*sin(a),edge,2 if i%5==0 else 1.2)
    if stop:
        line(0,0,17,12,edge,3.5)
    else:num(0,24,lab,17,edge)
    g(tf=f'rotate({ang})');p('M-3 9 L0 -33 L3 9Z',red,'#91493b',1);end()
    c(0,0,4.5,'@brass',edge,1.5)
    p("M-37 -26 Q-18 -52 10 -45","none","#ffffff",2.6,.9);end()
def cylinder(x,y):
    g('柱状药材与外皮',f'translate({x} {y}) rotate(8)')
    el(-84,93,201,40,'@cast')
    p('M0 -112 C-49 -106 -128 -104 -183 -97 C-271 -74 -266 79 -182 98 L-1 112Z','@skin',edge,3.1)
    for i in range(54):
        v=U(-90,94)
        u=-178-59*sqrt(1-(v/98)**2)+U(0,119)
        w=U(14,87)
        p(f'M{u:.2f} {v:.2f} q{w*.36:.2f} {U(-7,7):.2f} {w:.2f} {U(-4,4):.2f}',"none",rng.choice(['#fce098','#7f4427','#884328','#ffdd8c']),U(.85,3.2),U(.3,.89))
    for x1,y1 in [(-215,-19),(-169,32),(-164,-58),(-89,81),(-119,-10),(-204,54),(-91,-76)]:
        p(f'M{x1} {y1} q-10 6 1 12 q20 2 22 -8 q-13 -7 -23 -4Z','#a4592b','#7f492d',1.5,.86)
        p(f'M{x1+1} {y1+3} q10 -3 16 0','none','#ffdb8a',2)
    for j in range(6):
        p(f'M{-175+j*20} {-90+j*.7} Q{-194+j*20} -72 {-187+j*20} -52',"none","#955b33",1.8,.78)
    face(0,0,91,112)
    end()
def fan(x,y,r):
    g('热风风机',f'translate({x} {y}) scale({r/100:.4f} {r/83:.4f})')
    c(0,0,103,'@rail',edge,3);c(0,0,91,'#58737b',edge,2.2);c(0,0,84,'#6c878d','#bfd2cd',1.7)
    for i in range(5):
        g(tf=f"rotate({72*i+17})")
        p('M-8 -7 Q-63 -53 -24 -76 Q-2 -86 25 -74 Q41 -67 27 -53 C10 -30 14 -8 9 -3Z','@fan','#424c4b',2.5)
        p('M-32 -53 Q-32 -78 0 -75','none','#ffffec',2.5,.75);end()
    c(0,0,18,'@fan',edge,2);c(0,0,10,'@brass',edge,1.5);rivet(0,0,6)
    for i in range(8):rivet(97*cos(i*pi/4),97*sin(i*pi/4),3.8)
    for v in (36,55,73):
        c(0,0,v,'none','#f8f9dd',1.5,.55)
    end()
layer('02 · 干燥室与药材横断面')
el(268,582,358,52,"@cast")
# Enamel cabinet with dimensional return and twin gauges
p('M-31 209 L8 173 Q15 163 36 163 H455 Q483 163 487 188 L495 540 L463 575 H-30Z','@enamel',edge,3.1)
rect(-28,190,495,384,26,'@enamel',edge,3.1)
p('M-18 197 H436 Q456 197 458 216 V545',"none","#fffdea",3.3,.86)
rect(-33,224,467,312,21,"@steel",edge,2.6)
rect(-27,235,451,289,14,"@oven",edge,2.8)
p('M-6 253 H396 Q412 253 412 269 V509','none','#945e40',4,.43)
for x in [28,149,263,406]:rivet(x,209,4.4);rivet(x,555,4.4)
for i in range(6):line(477,343+i*18,485,334+i*18,edge,3.4)
for y in (270,455):
    rect(446,y,24,45,5,'@rail',edge,2);rivet(458,y+9,3);rivet(458,y+36,3)
dial(68,161,47,37);dial(173,165,40,-37,'%')
# Heater grille, blower, tray
fan(56,373,88)
for i in range(13):line(-3+32*i,470,42+32*i,515,'#8b6651',3)
for y in [482,498,512]:
    rect(-6,y,426,6,1,'@rail','#746157',1.3)
for i in range(3):
    d=f'M{-23+i*4} {i*14+436} C62 {463+i*12} 158 {425+i*8} 199 {447+i*9}'
    p(d,'none','#f8bc61',3.2,.67)
cylinder(349,392)
for j,(x,y,a) in enumerate([(119,303,-8),(127,344,-8),(125,399,5)]):
    g(tf=f'translate({x} {y}) rotate({a})')
    p('M-12 1 C28 14 52 -13 90 -5 L84 -14 L109 -2 L87 11 L91 3 C53 -4 32 23 -12 7Z','@amber','#ac5c2d',1.6)
    p('M3 5 Q24 7 53 0','none','#fff9d9',2.5);end()
t(93,279,'热风',27,och,700,halo='#fff2d3')
for j,(x,y) in enumerate([(245,279),(290,269),(334,258)]):
    g(tf=f'translate({x} {y}) rotate({j*7-14})')
    p('M0 2 C-20 -23 18 -34 0 -57 L-6 -51 L-6 -76 L14 -60 L7 -59 C31 -36 -8 -21 0 2Z','#93d3db','#377e8d',1.8)
    p('M5 -44 Q9 -51 3 -59','none','#ffffff',1.7);end()
drop(363,222,.8,16);drop(375,194,.52,17)
t(421,210,'水汽',24,blue,700,halo='#f2f4dd')
# Air exchange label and axis connection
plaque(54,517,317,59,'@thin',gold,2.3,4,2.4)
t(213,556,'药材表面与空气换热、传质',23,ink,500)
p('M273 515 L292 475 L308 464','none',edge,2.2);c(308,464,4.2,edge)
sprig(32,620,17,.74)
# Dimensional callout hairlines linking the physical and computational section
for a,b,d,e in [(361,282,682,274),(335,503,671,585)]:
    line(a,b,d,e,'#fffdf1',5,.88);line(a,b,d,e,edge,1.9,.94,"8 6")
end()
layer('03 · 简化物性与两条解法')
flow("M250 575 V598",250,609)
plaque(69,611,383,56,'@note',gold,2.4)
ser(260,649,'简化物性，分开求解两场',28,ink)
flow('M256 669 V680 H134 V690',134,699)
flow('M256 680 H378 V690',378,699)
plaque(22,700,228,186,"@thin",gold,2.3,3,4.5)
plaque(266,700,222,186,"@note",gold,2.3,3,-3)
ser(135,735,'温度场 T',27,blue)
ser(376,735,'含水率场 C',27,och)
# J0 examples, explicitly basis modes, not measured time series
line(52,800,220,800,smoke,1.6);arr(52,829,52,746,smoke,1.65,9)
for idx,(q,col) in enumerate([(2.40482556,blue),(5.52007811,red)]):
    p("M"+pts([(52+156*i/100,800-43*j0(q*i/100)) for i in range(101)]),"none",col,3)
sym(205,824,"r/R",20,smoke);t(182,759,"示意",18,smoke)
for x in [311,372,433]:line(x,751,x,832,'#887358',1,.53,'3 4')
for y in [764,818]:line(302,y,447,y,'#887358',1.1,.61,"3 4")
p("M311 764 H433 M372 818 V764","none",och,3.1)
for x in [311,372,433]:
    c(x,764,6.5,'#e2a763',och,1.9);c(x,818,4,'#fffaf2',och,1.6)
c(372,818,6.1,och);sym(461,824,'n',21,smoke);sym(461,771,'n+1',18,smoke)
t(412,801,'示意',18,smoke)
t(135,866,'贝塞尔模态',25,ink,500)
t(376,866,'守恒隐式差分',25,ink,500)
end()

layer('04 · 耦合模型与径向有限体积')
# Shared solution branches at the Q2 output, not at the end of Q3
flow('M960 788 H1004 Q1022 788 1022 770 V159 Q1022 139 1043 139 H1230 V181',1230,190)
flow('M1230 139 H1662 V181',1662,190)
c(1230,139,6,'#fff4ad','#946535',2)
# Boundary data sheet
plaque(540,146,437,96,'@thin',gold,2.5,4,-3)
t(758,183,'从题给初态重算',29,ink,700)
t(758,222,'初值约束 Logistic 拟合环境边界',25,ink)
flow('M693 244 V248',693,258)
# Capillary thermometer, binding clip
g('温度计','translate(540,191) rotate(12)')
rect(-13,-64,26,117,12,'@rail',edge,2.4);rect(-6,-57,12,104,6,'#fffdf2',smoke,1.5)
for i in range(9):line(-3,i*9-46,4 if i%2 else 1,i*9-46,edge,1.2)
line(0,-7,0,46,'#c45244',6)
c(0,50,17,'#f4ddba',edge,2);c(0,50,12,'@rose','#92403c',1.4);c(-4,45,3,'#fff8e1');end()
# Hand-lens frame and magnified annular control volume
g('环形控制体与网格','translate(689,435)')
el(9,10,184,185,"@cast")
g(tf='rotate(-45)')
rect(-19,160,38,56,9,'@brass',edge,3)
rect(-23,201,46,158,20,'@wood',edge,3.4)
for i in [201,216,338]:rect(-24,i,48,10,3,'@brass',edge,2)
for i in range(5):line(-16+i*7,235+U(-7,7),-16+i*7,325+U(-2,3),'#704730',1.5,.64)
end()
c(0,0,178,'@brass',edge,3)
c(0,0,171,'@rail',edge,2.1);c(0,0,163,'@glass','#5d675e',2.2);c(0,0,149,'@ring','#395c63',2.8)
# Highlight one full annulus with 8 equal radial intervals
dr=149/8
c(0,0,dr*5.5,'none','#ecab62',dr)
for i in range(1,8):c(0,0,dr*i,'none',('#966135' if i in [5,6] else '#3e7780'),2.1 if i in [5,6] else 1.6)
p('M-141 -71 A158 158 0 0 1 -51 -150','none','#ffffff',4,.9)
p('M154 27 A154 154 0 0 1 111 107','none','#ffffff',2.7,.92)
for a in [pi*1.29,pi*1.75,pi*.25,pi*.78]:rivet(174*cos(a),174*sin(a),3.4)
# One radius with cell center dots
arr(-7,0,155,0,edge,2.3,12)
for i in range(8):
    c((i+.5)*dr,0,3.5 if i!=5 else 5.5,ink if i!=5 else red,'#fffdf0',1.15)
c(0,0,3.9,'#fffdf8',ink,1.4)
sym(-16,-9,'0',24,ink,halo='#edf6ef');sym(135,29,'R',25,ink,halo='#f0f4e4')
sym(66,-12,'r',26,ink,halo='#f4f9ee')
p('M-8 4 L-42 40 H-100','none',smoke,1.7)
t(-57,67,'轴心对称',23,ink,500,halo='#f1f7ef')
p('M-74 -72 L-62 -112 H53','none',och,1.9)
t(-3,-84,'环形控制体',23,och,700,halo='#fff8e1')
end()
# True annular sector inset with flux and interface names
p('M780 414 L798 410 A112 112 0 0 1 798 460 L780 456 A94 94 0 0 0 780 414Z','none',och,2.1)
for q in [(798,410,870,335),(798,460,870,522)]:line(*q,'#83613d',1.7,.95,'6 5')
g('单元界面与通量','translate(933 429)')
plaque(-70,-136,143,276,'@note',gold,2.2,2,-3)
t(1,-102,'界面通量',23,ink,700)
p("M-42 -52 Q-16 -4 -42 47 L30 64 Q64 -2 30 -69Z",'@amber',och,2.1)
p('M-7 -60 Q21 -4 -7 55','none',och,1.4,.84,'4 5')
arr(-62,-3,-5,-3,blue,3.2,13);arr(16,-3,67,-3,blue,3.2,13)
c(6,-3,6.3,red,pale,1.8);sym(7,28,'rᵢ',25,ink,halo='#f6c27c')
sym(-49,-20,'J₋',24,blue);sym(17,-20,'J₊',24,blue)
sym(-39,88,'r₋',24,ink);sym(34,88,'r₊',24,ink)
t(0,126,'单元示意',20,smoke)
end()
# Model and integration below the enlarged section
plaque(555,621,402,83,'@note',gold,2.4,4,-3)
t(755,654,'局部温度与含水率决定',26,ink)
sym(755,691,'D(T, C)',36,blue)
flow('M755 707 V731',755,739)
plaque(525,740,451,146,'@thin',gold,2.5,3,5)
ser(750,781,'径向有限体积离散',30,blue)
line(549,797,953,797,'#8a8468',1.35,.7)
t(750,835,'刚性常微分方程组',26,ink)
num(750,871,'BDF–Newton',30,ink)
end()

layer('05 · 全域最大干基含水率与严格判据')
plaque(1066,190,332,59,'@note',gold,2.4,4,2)
t(1221,230,'沿用 Q2，半径固定',27,ink,500)
flow('M1230 252 V275',1230,285)
# Maximum moisture sketch on a folded chart
g('干燥终点判据示意')
d='M1047 281 Q1228 285 1400 280 L1432 314 Q1428 476 1433 601 Q1255 597 1045 603 Q1049 450 1047 281Z'
g(tf='translate(3 4)');p(d,'#795633','none',0,.19);end()
p(d,'@thin',gold,2.5);p('M1400 280 L1399 315 L1432 314Z','#e8d9b1',gold,2)
ser(1236,327,'全域最大干基含水率',29,blue)
# Unabridged strict domain maximum
num(1103,378,'max',32,ink,400)
num(1103,399,'0 ≤ r ≤ R',18,ink,400)
sym(1198,378,'C(r, t)',33,ink)
num(1311,378,'< 0.15',33,red)
num(1389,378,'kg/kg',22,ink,400)
# Schematic maximum curve, one open crossing marker; no fictitious axes or samples
rect(1136,512,260,44,0,'#bbe1ce','none',0,.62)
arr(1136,557,1136,416,smoke,2.0,10);arr(1136,557,1401,557,smoke,2,10)
p('M1137 427 C1181 435 1232 491 1286 512 S1364 536 1392 539 L1392 556 H1137Z','@fade')
p('M1137 427 C1181 435 1232 491 1286 512 S1364 536 1392 539','none',blue,4.3)
line(1136,512,1398,512,red,2.5,.93,'8 6');line(1286,512,1286,557,red,2,.8,'4 5')
c(1286,512,5.6,'#ffffff',red,2.8)
num(1086,520,'0.15',24,red)
sym(1080,435,'C',24,blue);num(1104,441,'max',16,blue)
sym(1392,582,'t',25,ink);t(1286,586,'临界根',20,red,500)
t(1332,435,'判据示意',22,smoke)
t(1244,458,'未达标',21,och)
t(1319,550,'达标',20,teal,500)
end()
# Mechanical stopwatch over the chart seam
dial(1419,244,45,34,'',True)
flow('M1241 605 V631',1241,643)
g('未舍入值与采用秒数')
plaque(1065,646,358,233,'@note',gold,2.6,3,-5)
ser(1244,684,'首次达标整秒',27,ink)
num(1244,737,'206900 s',51,blue)
line(1085,751,1402,751,'#b1a282',1.7,1,"6 4")
t(1244,786,'临界根约为 206899.916 s',24,ink)
t(1244,821,'舍入前的最大值约为',24,ink)
num(1244,858,'0.1499999755 kg/kg',30,red)
end()
end()
layer('06 · 从耦合模型扩展到收缩域')
plaque(1470,190,375,81,'@note',gold,2.5,4,-2)
t(1658,222,'从 Q2 模型独立重算',27,ink,700)
t(1658,255,'引入径向收缩和题给物性',25,ink)
flow('M1658 274 V305',1658,318)
# Fresh and shrunken cross sections with matching circumference guide
g("收缩前后药材截面")
el(1651,491,235,34,'@cast')
for x,y,r in [(1551,403,90),(1765,403,63)]:
    g(tf=f'translate({x} {y})')
    if x>1600:
        c(0,0,90,'#f8f9f2','#6b766f',2,.8,'8 6')
    for i in [21,16,10,4]:
        c(-i*.65,i*.75,r,'@wood','#88522e' if i!=21 else edge,1.9)
    for a in range(56,223,6):
        ang=radians(a);u,v=r*cos(ang),r*sin(ang)
        line(u-12,v+15,u,v,'#603a1f',1.6,.7)
    face(0,0,r,r,0,.82)
    arr(0,0,r,0,edge,2.5,11);c(0,0,4.4,ink)
    sym(r*.43,-9,'R₀' if x<1600 else 'R(t)',26,ink,halo='#ffe5af')
    end()
arr(1652,402,1695,402,teal,4,15)
for a in [-1.12,-.2,1.15]:
    arr(1765+86*cos(a),403+86*sin(a),1765+66*cos(a),403+66*sin(a),blue,2,8)
t(1659,526,'截面与坐标映射示意',22,smoke,500)
end()
# Radial material mapping sheet. Grey open circles are fixed external sampling points.
plaque(1469,552,377,221,'@thin',gold,2.4,3,4)
ser(1658,590,'干物质守恒',29,blue)
t(1658,625,'用材料坐标固定计算域',25,ink)
for j,l in enumerate([236,172]):
    y=656+53*j
    t(1504,y+8,['初始','当前'][j],21,smoke)
    for i in range(6):
        x=1544+i*l/6
        col=['#c2e0d9','#afd2c7','#94c9c2','#edbb7d','#7eb5b2','#65a39f'][i]
        rect(round(x,3),y-9,round(l/6,3),18,0,col,'#457778',1.25)
    if j==0:
        for i in range(7):
            line(1544+i*l/6,y+10,1544+i*172/6,y+43,'#76704a',1.45,.8,'4 3')
    else:
        for i in range(2):c(1741+i*34,y,5.5,'none',smoke,1.6)
    sym(1813,y+8,'R₀' if j==0 else 'R(t)',22,ink)
t(1658,755,'映回实际半径，域外留空',24,ink)
flow('M1656 776 V796',1656,810)
plaque(1478,810,357,69,'@note',gold,2.5,4,-3)
t(1558,854,'达标整秒',25,ink,700)
num(1724,857,'183927 s',38,blue)
end()

layer("07 · 交叉验证与历史计时")
# An illustrated click board with a spring clip, track and a pencil
g("复核记录夹")
rect(1879,171,293,685,18,'@wood',edge,2.5)
rect(1884,177,282,672,15,'none','#f8ce8d',2,.8)
g(tf='rotate(-2 2014 490)');rect(1884,199,277,628,2,'#e4e8cd',gold,1.8);end()
plaque(1891,193,268,639,'@yellow','#8f764a',2,3,3,False)
p('M1944 211 L1944 185 Q1944 159 1991 161 Q1997 130 2026 130 Q2058 131 2061 161 Q2109 160 2109 184 V211Z','@rail',edge,2.6)
rect(1936,199,181,18,5,'@rail',edge,2.3)
c(2026,157,11,'@brass',edge,1.8);c(2026,157,5,'#61605b')
for x in [1960,2090]:rivet(x,185,5)
for j,(label,sub) in enumerate([('守恒检查','核对边界通量与收支'),('网格加密','比较同一位置的场值'),('两种算法复核','在共同输出点比较')]):
    y=260+j*105
    rect(1908,y-20,22,22,2,"#fffefa","#7b804e",1.7)
    p(f'M1912 {y-13} l8 10 l17 -23','none',teal,4)
    t(1945,y,label,26,ink,700,cn,'start')
    t(2026,y+41,sub,23,ink)
    line(1906,y+61,2145,y+61,'#928451',1.4,.78,'6 4')
# Verified data from practice/history, bars begin at zero on a shared linear scale
ser(2026,574,'求解耗时比',27,blue)
num(2026,608,'Picard–CN / BDF',25,ink,400)
for j,ratio in enumerate([37.27,10.52]):
    y=635+j*75
    num(1931,y+21,['Q2','Q4'][j],24,ink)
    rect(1960,y,ratio*4.45,24,1,['@rose','@teal'][j],['#ab5344','#366f69'][j],1.5)
    num(1961,y+48,str(ratio)+' ×',24,[red,teal][j],700,a='start')
line(1959,628,1959,743,smoke,1.6)
t(2026,805,'三次计时取中位数',21,smoke)
end()
g("铅笔","translate(2145,688) rotate(14)")
rect(-13,-166,26,161,3,'#df9847',edge,2.2)
rect(-11,-164,8,158,0,'#ffda85')
line(5,-163,5,-6,'#a56033',1.7)
p('M-13 -5 L0 34 L13 -5 L6 -9 L0 -4 L-7 -9Z','#f6d794',edge,1.8)
p('M-4 22 L0 34 L4 22Z',edge,edge,1)
rect(-13,-192,26,24,5,'@rose',edge,2)
rect(-14,-178,28,18,2,'@rail',edge,2)
for y in [-175,-170,-165]:line(-12,y,12,y,edge,1)
end()
# Slivered root pieces and leaves at the edge of the shared workbench
sprig(2213,954,-20,.73)
sprig(88,948,86,.52)
for x,y,r,angle in [(40,905,53,-21),(1854,916,43,-15),(2135,914,61,16),(2052,921,41,-8)]:
    g(tf=f'translate({x} {y}) rotate({angle})')
    el(0,16,r,r*.44,'@wood',edge,2);el(0,9,r,r*.44,'@wood',edge,1.8)
    for j in range(-4,5):line(j*r/5,16+sqrt(1-(j/5)**2)*r*.44,j*r/5,1+sqrt(1-(j/5)**2)*r*.44,'#76482e',1.3)
    face(0,0,r,r*.46,0,.59);end()
end()
layer('08 · 阶段标题牌与图注')
for i,(x,w,q,z) in enumerate([(28,456,'Q1','药材径向干燥'),(518,480,'Q2','热湿耦合求解'),(1038,396,'Q3','干燥终点判定'),(1470,373,'Q4','收缩模型扩展'),(1874,299,'','数值验证')]):
    if i==0:flow("M485 66 H506",518,66,0)
    plaque(x,27,w,76,'@sign' if i<4 else '@sign2','#917441',2.8,9,3.8)
    for u in [x+16,x+w-16]:rivet(u,65,4.3)
    mid=x+w/2
    if q:
        num(mid-124,78,q,41,'#714224')
        line(mid-82,44,mid-82,86,'#a5824e',1.9)
        ser(mid+39,78,z,35,ink)
    else:ser(mid,78,z,35,ink)
el(1100,916,735,59,'@glow')
t(1100,927,'达标时间、判定值与耗时比取自归档计算。截面、网格与判据图均为示意。',22,ink,400,cn,halo='#f6f1e1')
end()
add('</svg>')
name='药材径向干燥-流程主图'
svg=root/(name+'.svg')
svg.write_text('\n'.join(doc))

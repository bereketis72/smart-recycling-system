"""Deterministic preliminary layout drawing; not a fabrication drawing."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/images/kavisli_yerlesim_on_olcu_2026_10_17.png'
im = Image.new('RGB', (1720, 1160), '#f6f4ee')
d = ImageDraw.Draw(im)
font_path = 'C:/Windows/Fonts/arial.ttf'
bold_path = 'C:/Windows/Fonts/arialbd.ttf'
def f(n=22, bold=False):
    return ImageFont.truetype(bold_path if bold else font_path, n)
def text(x, y, s, n=22, color='#153b40', bold=False):
    d.text((x,y), s, font=f(n,bold), fill=color)
def line(points, color='#57777b', width=3):
    d.line(points, fill=color, width=width)
def arrow(a,b,color='#267e78',width=3):
    line([a,b],color,width)
    ang=math.atan2(b[1]-a[1],b[0]-a[0])
    for delta in [-.45,.45]:
        q=(b[0]-12*math.cos(ang+delta),b[1]-12*math.sin(ang+delta))
        line([q,b],color,width)
def dim(a,b,label,tx,ty):
    arrow(a,b); arrow(b,a); text(tx,ty,label,20,bold=True)

text(50,25,'KAVİSLİ KUTULAR + KAMERA / MOTOR TAŞIYICISI',34,bold=True)
text(50,76,'ÖN YERLEŞİM ÖNERİSİ — Kesim veya satın alma listesi değildir.',23,color='#a34725')
text(50,124,'ÜSTTEN GÖRÜNÜŞ',26,bold=True)
ox,oy,s=65,215,5.3
def p(x,y): return (ox+x*s,oy+y*s)
d.rectangle([p(0,0),p(150,120)], fill='#e4d2b4',outline='#967b54',width=3)
dim(p(0,-7),p(150,-7),'150 cm',405,154)
dim(p(-5,0),p(-5,120),'120 cm',12,181)
pivot=(75,25)
px,py=p(*pivot)
# Footprint of proposed frame: 50 x 35, centered on pivot.
d.rectangle([p(50,7.5),p(100,42.5)],fill='#dee5e6',outline='#667479',width=3)
for x in [50,100]:
    for y in [7.5,42.5]:
        d.rectangle([p(x-1,y-1),p(x+1,y+1)],fill='#53666c')
text(ox+7,oy+10,'ARKA',18,bold=True)
text(px-108,oy+43,'Taşıyıcı: 50 × 35 cm',20,bold=True)
text(px-89,oy+75,'Kamera / kapak üstte',18)
d.ellipse((px-8,py-8,px+8,py+8),fill='#c06a26')
text(px+13,py-12,'Dönüş ekseni',18,bold=True)
# Arc sample and box footprints (20 x 20 nominal, oriented radially).
arc=[]
for deg in range(-44,45):
    t=math.radians(deg)
    arc.append(p(75+65*math.sin(t),25+65*math.cos(t)))
line(arc,'#21877f',4)
centers=[]
footprints=[]
for i,deg in enumerate([-44,-22,0,22,44],1):
    t=math.radians(deg)
    cx,cy=75+65*math.sin(t),25+65*math.cos(t)
    centers.append((cx,cy))
    ux,uy=math.cos(t),-math.sin(t)
    vx,vy=math.sin(t),math.cos(t)
    poly=[p(cx+a*ux+b*vx,cy+a*uy+b*vy) for a,b in [(-10,-10),(10,-10),(10,10),(-10,10)]]
    footprints.append([((x-ox)/s,(y-oy)/s) for x,y in poly])
    d.polygon(poly,fill='#fffefb',outline='#49696c',width=3)
    q=p(cx,cy)
    line([(px,py),q],'#9eaca4',2)
    d.ellipse((q[0]-4,q[1]-4,q[0]+4,q[1]+4),fill='#21877f')
    text(q[0]-10,q[1]+10,str(i),28,bold=True)
    # Downward sensor marker, diagram only.
    sensor=p(cx-8*vx,cy-8*vy)
    d.ellipse((sensor[0]-8,sensor[1]-5,sensor[0]+8,sensor[1]+5),fill='#2a6484')
# Actual chute at center target, plus pivot supported at frame.
poly=[p(70,25),p(80,25),p(80,90),p(70,90)]
d.polygon(poly,fill='#fdf6dc',outline='#b27b24',width=3)
arrow(p(75,48),p(75,83),'#b27b24',4)
text(px+35,oy+265,'65 cm',23,color='#9e641d',bold=True)
text(px+35,oy+296,'yatay erişim',18,color='#9e641d')
text(110,872,'Yeşil yay: kanal çıkışının hedef izi • Numaralar fiziksel kutu etiketleri',20)
text(110,904,'Kutular: varsayılan 20 × 20 cm taban / 25 cm yükseklik',20)

text(940,124,'YANDAN GÖRÜNÜŞ — 3. KUTU',26,bold=True)
sx,sy,ss=945,800,5.5
def side(y,z): return (sx+y*ss,sy-z*ss)
line([side(0,0),side(120,0)],'#967b54',10)
for yy in [7.5,42.5]:
    line([side(yy,0),side(yy,90)],'#69777d',12)
line([side(7.5,90),side(42.5,90)],'#69777d',12)
# Camera looking down to the inspection tray.
d.rectangle([side(20,85),side(30,80)],fill='#233c40')
arrow(side(25,79),side(25,74),'#267e78',3)
text(1210,284,'Kamera: ayarlı bağlantı',21,bold=True)
text(1210,314,'Yükseklik / görüş testte',18)
line([side(30,82),(1200,300)],'#57777b',2)
d.rectangle([side(17,74),side(33,71)],fill='#fcfcf8',outline='#678082',width=2)
d.rectangle([side(12,73),side(17,68)],fill='#337bc2')
text(1210,365,'SG90: bırakma kapağı',21,bold=True)
line([side(14,70),(1200,380)],'#57777b',2)
# Rigid supported pivot and separate servo.
d.rectangle([side(20,66),side(30,63)],fill='#444f53')
line([side(25,61),side(25,68)],'#40535a',6)
d.rectangle([side(29,62),side(37,55)],fill='#23333b')
text(1210,426,'MG995 + ayrı yatak',21,bold=True)
text(1210,456,'Servo yalnız yönlendirir',18)
line([side(33,60),(1200,442)],'#57777b',2)
# Sloping chute: inlet65 outlet35; horizontal65 (not length65).
d.polygon([side(25,65),side(90,35),side(90,32),side(25,62)],fill='#fff5dc',outline='#b27b24',width=3)
arrow(side(46,54),side(74,41),'#b27b24',4)
d.rectangle([side(80,25),side(100,0)],fill='#fffefb',outline='#49696c',width=3)
text(*side(85,15),'3',27,bold=True)
dim(side(104,0),side(104,25),'25 cm',1533,700)
text(1020,840,'Taşıyıcı dış zarfı: 50 en × 35 derinlik × 90 yükseklik (cm)',20,bold=True)
text(1020,875,'Kanal çıkışı: yaklaşık 35 cm • Giriş: yaklaşık 65 cm',20)
text(1020,907,'65 cm yatay erişim; eğimli kanal boyu yaklaşık 72 cm.',19)
text(50,979,'Ölçü varsayımları',25,bold=True)
text(50,1018,'Taban 150 × 120 cm. Yay yarıçapı 65 cm. Örnek yönler: −44°, −22°, 0°, +22°, +44°.',22)
text(50,1052,'Bu yönler servo komutu değildir. Profil kesiti, yatak, bağlantı plakaları ve kamera mesafesi henüz seçilmedi.',21)
text(50,1090,'Önce yapıştırmadan yerleşim → gerçek ölçü / çakışma kontrolü → malzeme ve kesim listesi.',22,color='#a34725',bold=True)
OUT.parent.mkdir(parents=True,exist_ok=True)
im.save(OUT)
print(OUT)
# Check nominal bin footprints stay on board and center distances share R.
for cx,cy in centers:
    assert abs(math.hypot(cx-75,cy-25)-65)<1e-8
assert 2*65*math.sin(math.radians(11)) > 20
def overlap(a,b):
    for shape in [a,b]:
        for i,q in enumerate(shape):
            r=shape[(i+1)%len(shape)]
            axis=(-(r[1]-q[1]),r[0]-q[0])
            pa=[x*axis[0]+y*axis[1] for x,y in a]
            pb=[x*axis[0]+y*axis[1] for x,y in b]
            if max(pa)<=min(pb) or max(pb)<=min(pa): return False
    return True
for i,a in enumerate(footprints):
    assert all(0<=x<=150 and 0<=y<=120 for x,y in a)
    for b in footprints[i+1:]: assert not overlap(a,b)
print('Nominal 20x20 footprints: on board, no overlaps, equal 65cm center radius. No physical acceptance claimed.')

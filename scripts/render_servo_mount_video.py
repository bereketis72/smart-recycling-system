"""Render an explanatory 3D MP4; no device control and no physical validation.

The measured flap is 20 x 35 cm. Other dimensions and the connector are
illustrative. The four walls, two hinges and two flap wings follow reference
photos. Nothing here asserts that an SG90 can hold the actual load.
"""
from pathlib import Path
import argparse
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'data' / 'video_tools'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

W, H = 1280, 720
WHITE, BLUE, ORANGE = (232, 235, 237), (34, 103, 209), (239, 140, 46)
GREY, BROWN = (152, 163, 176), (162, 122, 78)
FONT = Path('C:/Windows/Fonts/arial.ttf')
BOLD = Path('C:/Windows/Fonts/arialbd.ttf')


def ease(x):
    x = min(1.0, max(0.0, x))
    return x*x*(3-2*x)


def rotate(p, angle):
    x, y, z = p
    return np.array([x, y*math.cos(angle)+z*math.sin(angle),
                     -y*math.sin(angle)+z*math.cos(angle)])


def movement(t):
    if t < 19:
        return 0.0
    if t < 22:
        return math.radians(25)*ease((t-19)/3)
    if t < 24:
        return math.radians(25)
    if t < 27:
        return math.radians(25)*(1-ease((t-24)/3))
    return 0.0


def zoom(t):
    if t < 3:
        return 0.0
    if t < 5:
        return ease((t-3)/2)
    if t < 15:
        return 1.0
    if t < 17:
        return 1-ease((t-15)/2)
    if t < 19:
        return 0.0
    if t < 20:
        return ease(t-19)
    if t < 22:
        return 1.0
    if t < 23:
        return 1-ease(t-22)
    if t < 24:
        return 0.0
    if t < 25:
        return ease(t-24)
    if t < 27:
        return 1.0
    if t < 29:
        return 1-ease((t-27)/2)
    return 0.0


def explosion(t):
    if 7 <= t < 9:
        return ease((t-7)/2)
    if 9 <= t < 10:
        return 1.0
    if 10 <= t < 12:
        return 1-ease((t-10)/2)
    return 0.0


class Renderer:
    def __init__(self):
        self.font = ImageFont.truetype(str(FONT), 23)
        self.small = ImageFont.truetype(str(FONT), 19)
        self.heading = ImageFont.truetype(str(BOLD), 31)
        self.label_font = ImageFont.truetype(str(BOLD), 22)
        self.faces = []
        self.light = np.array([-0.5, 0.15, 1.0])
        self.light /= np.linalg.norm(self.light)
        self.view = np.array([-1.0, .72, .66])
        self.view /= np.linalg.norm(self.view)
        self.right = np.cross([0, 0, 1], self.view)
        self.right /= np.linalg.norm(self.right)
        self.up = np.cross(self.view, self.right)

    def project(self, p):
        p = np.array(p)-self.target
        return (W*.50 + np.dot(p, self.right)*self.scale,
                351 - np.dot(p, self.up)*self.scale)

    def face(self, vertices, color):
        pts = np.array(vertices, dtype=float)
        normal = np.cross(pts[1]-pts[0], pts[2]-pts[0])
        length = np.linalg.norm(normal)
        shade = .78 + .22*abs(np.dot(normal/length, self.light)) if length else 1
        fill = tuple(int(min(255, value*shade)) for value in color)
        depth = np.dot(pts.mean(axis=0), self.view)
        ghost=getattr(self,'ghost_mode',False) and color in (BLUE,BROWN)
        self.faces.append((depth, pts, fill, ghost))

    def box(self, x, y, z, dx, dy, dz, color, angle=None, shift=0):
        p = np.array([[x,y,z],[x+dx,y,z],[x+dx,y+dy,z],[x,y+dy,z],
                      [x,y,z+dz],[x+dx,y,z+dz],[x+dx,y+dy,z+dz],[x,y+dy,z+dz]])
        if angle is not None:
            p = np.array([rotate(v, angle) for v in p])
        p[:, 0] += shift
        for f in ([0,1,2,3],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]):
            self.face(p[f], color)

    def cylinder(self, x, y, z, radius, length, color, angle=None, n=14):
        # Cylinder's axis is x: exactly parallel to the hinge pins.
        rings=[]
        for xx in (x,x+length):
            ring=[np.array([xx,y+radius*math.cos(2*math.pi*i/n),
                            z+radius*math.sin(2*math.pi*i/n)]) for i in range(n)]
            if angle is not None:
                ring=[rotate(p,angle) for p in ring]
            rings.append(ring)
        self.face(rings[0],color)
        self.face(list(reversed(rings[1])),color)
        for i in range(n):
            j=(i+1)%n
            self.face([rings[0][i],rings[0][j],rings[1][j],rings[1][i]],color)

    def line(self, a, b, color=(71, 86, 104), width=2, dashed=False):
        a,b=np.array(self.project(a)),np.array(self.project(b))
        if dashed:
            steps=max(1,int(np.linalg.norm(b-a)/11))
            for i in range(0,steps,2):
                self.d.line([tuple(a+(b-a)*i/steps),tuple(a+(b-a)*min(i+1,steps)/steps)],fill=color,width=width)
        else:
            self.d.line([tuple(a),tuple(b)],fill=color,width=width)

    def label(self, text, point, anchor, align='left'):
        x,y=anchor
        bbox=self.d.textbbox((0,0),text,font=self.label_font)
        width=bbox[2]-bbox[0]
        if align=='right':
            x-=width
        self.d.line([self.project(point),(x+width*.5,y+15)],fill=(92,105,118),width=2)
        self.d.rounded_rectangle([x-9,y-5,x+width+9,y+32],radius=6,fill=(250,251,252),outline=(180,190,200))
        self.d.text((x,y),text,font=self.label_font,fill=(28,43,59))

    def scene(self,t):
        a,ex,q=movement(t),explosion(t),zoom(t)
        joint=q>.82
        self.target=np.array([0,25,-8])*(1-q)+np.array([-10.8,1,-.2])*q
        self.view=np.array([-1.0,.72,.66])
        self.view/=np.linalg.norm(self.view)
        self.right=np.cross([0,0,1],self.view)
        self.right/=np.linalg.norm(self.right)
        self.up=np.cross(self.view,self.right)
        span=140*(1-q)+(14+9*ex)*q
        self.scale=W*.82/span
        self.faces=[]
        self.ghost_mode=joint and ex<.15
        # Do not remove the full front wall from the general model. The macro
        # shot is explicitly cropped to the left rear corner only.
        if joint:
            self.box(-8,-.6,0,4,.6,2,WHITE)
            self.box(-10,0,-.6,4,3,.6,WHITE,a)
        else:
            self.box(-10,-.6,0,20,.6,21,WHITE)
            self.box(-10,0,0,.6,24,21,WHITE)
            self.box(9.4,0,0,.6,24,21,WHITE)
            self.box(-10,23.4,0,20,.6,21,WHITE)
            self.box(-10,0,-.6,20,35,.6,WHITE,a)
            self.box(-10,28,0,.6,7,3.3,WHITE,a)
            self.box(9.4,28,0,.6,7,3.3,WHITE,a)
            z=lambda yy:-18-(yy-24)*.3
            self.face([[-7,24,z(24)],[7,24,z(24)],[7,75,z(75)],[-7,75,z(75)]],WHITE)
            self.face([[-7,24,z(24)],[-7,75,z(75)],[-7,75,z(75)+3.5],[-7,24,z(24)+3.5]],WHITE)
            self.face([[7,24,z(24)],[7,75,z(75)],[7,75,z(75)+3.5],[7,24,z(24)+3.5]],WHITE)
            if 17<=t<22:
                self.box(-1.3,8,0,2.6,6,3.5,(83,169,202),a)
            if t>=22:
                yy=14+48*ease((t-22)/6)
                zz=-8+(z(yy)+.5+8)*ease((t-22)/1.8)
                self.box(-1.3,yy,zz,2.6,6,3.5,(83,169,202))
        # Existing hinge knuckles and leaves, with the moving leaves on flap.
        for start in (-7,4):
            if joint and start==4:
                continue
            self.cylinder(start,0,0,.35,2.8,GREY)
            self.box(start,-1,-.22,2.8,1,.18,GREY)
            self.box(start,0,-.22,2.8,1,.18,GREY,a)
        # Fixed mount / spacers: illustrative adaptation of the existing holder.
        self.box(-11.12,-1.15,-2.35,.22,2.3,4.1,BROWN)
        self.box(-10.9,-1.1,.95,.9,.5,.65,BROWN)
        self.box(-10.9,.6,.95,.9,.5,.65,BROWN)
        # Body separates leftwards only for exploded explanation.
        shift=-ex*4.3
        self.box(-13.55,-.72,-2.05,2.4,1.44,2.7,BLUE,shift=shift)
        self.box(-11.4,-.9,-2.3,.25,1.8,.45,BLUE,shift=shift)
        self.box(-11.4,-.9,.75,.25,1.8,.45,BLUE,shift=shift)
        self.cylinder(-11.2+shift,0,0,.6,.45,BLUE)
        self.cylinder(-10.75+shift,0,0,.25,.23,GREY)
        # Horn is NOT a rod joining two different pivots. Its center is on the
        # hinge line, and its outer hole attaches to the rigid flap tab.
        hx=-10.52-ex*1.7
        self.box(hx,-.8,-.22,.16,2.6,.44,(247,247,241),a)
        self.cylinder(hx,0,0,.40,.16,(247,247,241),a)
        self.cylinder(hx-.06,0,0,.19,.08,GREY,a)
        for yy in (-.5,.6,1,1.5):
            self.cylinder(hx-.025,yy,0,.065,.03,(60,69,78),a,n=9)
        # Proposed tab below the wall's lower edge; reinforcement belongs to flap.
        tx=-10.36-ex*.6
        self.box(tx,1.25,-.65,.22,.5,.65,ORANGE,a)
        self.box(tx,1.25,-.65,1.3+ex*.6,.5,.18,ORANGE,a)
        self.box(-9.8,1,-.82,1.2,1,.22,BROWN,a)
        self.cylinder(tx-.10,1.5,0,.12,.3,GREY,a)
        # Depth sorted real 3D polygons, not image pan/zoom.
        for _,pts,color,ghost in sorted(self.faces,key=lambda f:f[0]):
            screen=[self.project(p) for p in pts]
            if not ghost:
                self.d.polygon(screen,fill=color)
            self.d.line(screen+[screen[0]],fill=tuple(max(0,x-32) for x in color),width=1)
        if joint:
            self.line([-19,0,0],[-4,0,0],(193,78,49),2,True)
            self.label('Sabit gövde',[-12.5+shift,0,-.5],(40,153))
            self.label('Menteşeyle aynı eksen',[-10.52,0,0],(1235,137),'right')
            self.label('Beyaz dönen kol',rotate([hx,1,0],a),(45,537))
            self.label('Kapağa bağlı parça (öneri)',rotate([-9.9,1.5,-.5],a),(1235,545),'right')
            self.d.text((40,590),'Bağlantıyı görmek için motor gövdesi ve sabit destek şeffaf gösterilir.',font=self.small,fill=(79,94,110))
        else:
            self.label('SG90: sol dış yan',[-12.5,0,0],(45,150))
            self.label('Dört duvarlı gerçek hazne',[9,15,19],(1235,147),'right')
            self.label('Kapak ve iki yan kanat',rotate([-9,31,2],a),(45,550))
            self.label('Eğimli U kanal',[7,55,-27],(1235,550),'right')
        return a,ex

    def frame(self,t):
        self.im=Image.new('RGB',(W,H),(237,242,246))
        self.d=ImageDraw.Draw(self.im)
        self.d.rectangle([0,0,W,82],fill=(22,43,66))
        self.d.text((32,20),'Senin haznen · SG90 bağlantısı ve kapak hareketi',font=self.heading,fill=(255,255,255))
        self.scene(t)
        # Keep the title outside the 3D viewport even during camera transitions.
        self.d.rectangle([0,0,W,82],fill=(22,43,66))
        self.d.text((32,20),'Senin haznen · SG90 bağlantısı ve kapak hareketi',font=self.heading,fill=(255,255,255))
        if t<3:
            caption='Genel yerleşim: dört duvar, iki menteşe ve yan kanatlı kapak.'
        elif t<7:
            caption='Motor gövdesi sabit haznenin SOL DIŞ yanına bağlanır.'
        elif t<12:
            caption='Parçalar ayrık gösteriliyor: destek → servo → kol → kapak bağlantısı.'
        elif t<15:
            caption='Beyaz kol ve kapağa bağlı parça aynı eksende birlikte döner.'
        elif t<19:
            caption='İstenen başlangıç: nesne yokken de, nesne üzerindeyken de kapalı tut.'
        elif t<24:
            caption='Kanal hazır olunca az açılır; nesne eğimli kanala geçer.'
        elif t<27:
            caption='Motor ters döner; aynı bağlantı boş kapağı yukarı kaldırır.'
        else:
            caption='İstenen son durum: kapak kapalı kalır ve yeni nesneyi bekler.'
        self.d.rectangle([0,625,W,H],fill=(249,250,251))
        self.d.text((32,636),caption,font=self.font,fill=(23,43,61))
        self.d.text((32,680),'TASLAK · Bağlantı ölçüsü ve SG90 yükü doğrulanmadı. Ayrı kilit gösterilmedi.',font=self.small,fill=(121,64,28))
        return np.asarray(self.im)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'output/video/gercek-hazne-servo-baglanti.mp4')
    parser.add_argument('--fps',type=int,default=20)
    parser.add_argument('--duration',type=float,default=31)
    parser.add_argument('--stills-only',action='store_true')
    args=parser.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    renderer=Renderer()
    for t,name in ((1,'genel'),(9,'ayrik'),(13,'baglanti'),(21,'acilma'),(25,'kapanma')):
        Image.fromarray(renderer.frame(t)).save(args.out.parent/f'{name}.jpg',quality=92)
    if args.stills_only:
        print('Preview frames ready',flush=True)
        return
    stream=imageio_ffmpeg.write_frames(str(args.out),(W,H),fps=args.fps,
        codec='libx264',pix_fmt_out='yuv420p',quality=8,
        output_params=['-movflags','+faststart'],ffmpeg_log_level='error')
    stream.send(None)
    count=math.ceil(args.duration*args.fps)
    try:
        for i in range(count):
            stream.send(renderer.frame(i/args.fps))
            if i%100==0:
                print(f'RENDER {i}/{count}',flush=True)
    finally:
        stream.close()
    print(f'VIDEO_READY {args.out} bytes={args.out.stat().st_size}',flush=True)


if __name__=='__main__':
    main()

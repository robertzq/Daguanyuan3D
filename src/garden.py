"""大观园 · Imagined classical garden, in metres. Run with Python 3 and shapely>=2.1, fontTools.
Every shape is constructed here, including the calligraphy silhouettes. No downloaded models.
X east, Y north, Z up. Water zero. One static mesh per material.
"""
from pathlib import Path
from math import *
from contextlib import contextmanager
from collections import defaultdict
import math,json,pickle,random,time
import shapely as S
from shapely.geometry import Polygon,Point,LineString,box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
ROOT=Path(__file__).resolve().parents[1]
random.seed(170023)
u=random.uniform
pick=random.choice
R=.72
M=defaultdict(lambda:[[],[]])
# Ink, celadon, lacquer and silk, sRGB.
C=dict(Water='559f98',Window='ffdda0',Lantern='ff6533',Base='3f4a44',Band='cda664',Edge='45584b',
 Turf='95ad6d',Moss='819c5d',Grass='aaba71',Lawn='b4c47e',Bank='b9b399',Sand='e9d9b7',Stone='d6cdb7',Limestone='dfd7c3',Snow='f1ebd8',Paving='bfb9a4',Border='948e80',
 Slate='333f48',Tile='455862',TileB='4d616b',Ink='25343b',Crest='728086',Teal='316668',Glaze='387775',Gold='e3af56',Pine='1f5745',Beams='623c30',Red='a03f2e',Scarlet='c24b32',Doors='722e26',Brick='9a9b94',White='fbf4de',Cream='e9e0c7',Timber='a9764a',Thatch='c79a54',Reed='edca78',Night='193c3e',
 Bark='5e4835',Stem='63813e',Jade='53835a',Bamboo='6a9946',Leaf='8eaf4a',Sprout='adc957',Willow='a8c55a',Dark='305e42',Fir='396649',Forest='4c7b47',Green='5e914c',Olivine='739d4c',Tea='8eae53',Lime='afbd5e',Honey='d7b54e',Wheat='efd368',Pear='fff6dc',Pink='f9b5b0',Blush='ffdcce',Rose='e57883',Carmine='cf4656',Redbud='f25d6d',Lotus='ef7383',Rock='878d84',Cliff='747e78',Shale='68746f',Boulder='a5a698',Lichen='9ea282',Soil='927851')
T=(0,0,0,1,0)
@contextmanager
def at(x,y,z=0,a=0):
 global T
 old=T
 X,Y,Z,c,s=T; A,B=cos(a),sin(a)
 T=(X+c*x-s*y,Y+s*x+c*y,Z+z,c*A-s*B,s*A+c*B)
 yield
 T=old
def mesh(m,p,f):
 v,t=M[m]; k=len(v)
 X,Y,Z,c,s=T
 v.extend((X+c*x-s*y,Y+c*y+s*x,Z+z) for x,y,z in p)
 t.extend(tuple(k+i for i in face) for face in f)
def q(m,a,b,c,d):mesh(m,(a,b,c,d),[(0,1,2,3)])
def tri(m,a,b,c):mesh(m,(a,b,c),[(0,1,2)])
def box(m,x,y,z,w,d,h):
 # z always references bottom
 a,b=x-w/2,x+w/2;g,k=y-d/2,y+d/2
 mesh(m,[(xx,yy,zz) for zz in (z,z+h) for xx,yy in ((a,g),(b,g),(b,k),(a,k))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def linebox(m,a,b,z,d,h):
 x,y=a;X,Y=b
 with at((X+x)*.5,(Y+y)*.5,z,atan2(Y-y,X-x)):box(m,0,0,0,hypot(X-x,Y-y)+.015,d,h)
def tube(m,a,b,r,s=None,n=5,cap=False):
 if s==None:s=r
 x,y,z=a;dx,dy,dz=[B-A for A,B in zip(a,b)]
 l=sqrt(dx**2+dy**2+dz**2)
 if l<.0001:return
 dx,dy,dz=dx/l,dy/l,dz/l; h=hypot(dx,dy)
 ca,sa=(dx/h,dy/h) if h>1e-8 else (1.,0.)
 p=[]
 for (X,Y,Z),w in ((a,r),(b,s)):
  for i in range(n):
   A=(i+.5)*tau/n;D=w*cos(A);E=w*sin(A)
   p.append((X-sa*D-ca*dz*E,Y+ca*D-sa*dz*E,Z+h*E))
 f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 if cap:f.extend([tuple(reversed(range(n))),tuple(range(n,2*n))])
 mesh(m,p,f)
def pole(m,x,y,z,h,r,n=6):tube(m,(x,y,z),(x,y,z+h),r,n=n,cap=True)
def rings(m,layers,caps=True):
 n=len(layers[0]);z=(len(layers)-1)*n
 f=[(j+i,j+(i+1)%n,j+n+(i+1)%n,j+n+i) for j in range(0,z,n) for i in range(n)]
 if caps:f.extend([tuple(reversed(range(n))),tuple(range(z,z+n))])
 mesh(m,sum(layers,[]),f)
def circle(x,y,z,r,n=8,rot=0):return [(x+r*cos(i*tau/n+rot),y+r*sin(i*tau/n+rot),z) for i in range(n)]
def turn(m,x,y,z,layers,n=8):rings(m,[circle(x,y,z+b,a,n) for a,b in layers])
def shape(m,poly,z):
 if poly.is_empty:return
 for tr in S.constrained_delaunay_triangles(poly).geoms:
  a,b,c=orient(tr,1).exterior.coords[:-1];tri(m,(*a,z),(*b,z),(*c,z))
def sides(m,poly,z,b):
 for part in S.get_parts(poly):
  p=list(orient(part,1).exterior.coords)
  for a,d in zip(p,p[1:]):q(m,(*a,z),(*d,z),(*d,b),(*a,b))
def curve(pts,N=4,loop=False):
 P=[pts[-1] if loop else pts[0]]+list(pts)+([pts[0],pts[1]] if loop else [pts[-1]])
 V=[]
 for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
  for i in range(N):
   t=i/N
   V.append(tuple(y+.5*t*((z-x)+t*(2*x-5*y+4*z-w+t*(3*y-3*z+w-x))) for x,y,z,w in zip(a,b,c,d)))
 return V if loop else V+[pts[-1]]
def patch(pts):return Polygon(curve(pts,5,True)).buffer(0)
def creek(pts,r):return LineString(curve(pts)).buffer(r,quad_segs=6)
def count():return sum(len(face)-2 for vs,fs in M.values() for face in fs)
def report(n):print(n,count(),flush=True)
# Gold plaques use geometry outlines (no bitmap fonts or external textures).
font=TTFont('C:/Windows/Fonts/NotoSansSC-VF.ttf')
glyphs=font.getGlyphSet(location={'wght':700})
class Pen(BasePen):
 def __init__(self):super().__init__(glyphs);self.lines=[];self.poly=Polygon()
 def _moveTo(self,p):self.lines=[p]
 def _lineTo(self,p):self.lines.append(p)
 def _qCurveToOne(self,c,p):
  a=self.lines[-1]
  self.lines+=[tuple(.25*(i+2*j+k) for i,j,k in zip(a,c,p)),p]
 def _curveToOne(self,c,d,p):
  a=self.lines[-1]
  self.lines+=[tuple(.125*(i+3*j+3*k+l) for i,j,k,l in zip(a,c,d,p)),p]
 def _closePath(self):
  if len(self.lines)>2:self.poly=self.poly.symmetric_difference(Polygon(self.lines).buffer(0))
def plaque(name,x,y,z,s=.68):
 if not name:return
 w=s*(len(name)+.55);h=1.28*s
 box('Gold',x,y,z-h/2,w,.16,h);box('Night',x,y-.055,z-h*.455,w-.09,.15,h*.91)
 for k,g in enumerate(reversed(name)):
  pen=Pen();glyphs[font.getBestCmap()[ord(g)]].draw(pen)
  for facet in S.constrained_delaunay_triangles(pen.poly.simplify(5.)).geoms:
   tri('Gold',*[(x+s*(k-len(name)*.5+a/1000),y-.14,z+s*(b/1000-.38)) for a,b in orient(facet,1).exterior.coords[:-1]])
def lantern(x,y,z,s=1):
 # z = suspension point
 pole('Gold',x,y,z-.30*s,.30*s,.027,4)
 turn('Lantern',x,y,z,[(.12*s,-.94*s),(.30*s,-.81*s),(.30*s,-.44*s),(.12*s,-.30*s)],8)
 for h in (.29,.97):pole('Gold',x,y,z-h*s,.075*s,.158*s)
 tube('Scarlet',(x,y,z-1.24*s),(x,y,z-.96*s),.063*s,.038*s,5)
def rail(a,b,z,m='Red',high=.86,spacing=1.9,foot=True):
 x,y=a;X,Y=b;L=hypot(X-x,Y-y)
 with at(x,y,z,atan2(Y-y,X-x)):
  n=max(1,round(L/spacing))
  for i in range(n+1):
   v=L*i/n
   box(m,v,0,0,.14,.14,high+.1)
   box('Gold' if m in ('Red','Scarlet') else m,v,0,high+.09,.18,.18,.1)
   if i and foot:box(m,v-L/n/2,0,.19,.075,.08,high-.3)
  for z0 in (.14,high-.06):box(m,L*.5,0,z0,L,.11,.105)
def stairs(x,y,z,w,rise,n,step=.36):
 for i in range(n):box('Stone' if i%2 else 'Snow',x,y-step*(i+.5),z,w,step+.004,rise*(1-i/n))
def roof(w,d,h,m='Tile',fine=False,crown='Crest',hip=.78,lower=False):
 # Quartic corner lift, concave longitudinal slope, raised hip caps and batten rhythm.
 a=w/2;b=d/2;ridge=max(.75,a-b*hip)
 if m=='Thatch':crown='Timber';ridge=a*.87
 lift=min(1.14,h*.365) if m!='Thatch' else .13
 def point(t,j,k):
  # t along edge, j = 0 eaves .. 1 ridge. edge runs ccw
  if k==0:x=t*(a*(1-j)+ridge*j);y=-b*(1-j)
  else:x=a*(1-j)+ridge*j;y=t*b*(1-j)
  z=h*(.40*j+.60*j*j)+lift*abs(t)**4*(1-j)**3
  return (x,y,min(.84,z) if lower else z)
 for half in range(2):
  with at(0,0,0,pi*half):
   for k in (0,1):
    n=max(6,round((w if k==0 else d)/(.39 if fine else .63)))
    levels=4 if fine else 3
    B=[-1+2*i/n for i in range(n+1)]
    for i,(t,v) in enumerate(zip(B,B[1:])):
     tile=m if i%3 else {'Tile':'TileB','Teal':'Glaze','Thatch':'Reed'}.get(m,m)
     for j in range(levels):
      P=[point(t1,j1/levels,k) for t1,j1 in ((t,j),(v,j),(v,j+1),(t,j+1))]
      if k and j==levels-1:tri(tile,*P[:3])
      else:q(tile,*P)
     p=point(t,0,k);r=point(v,0,k)
     def low(p,d):return (*p[:2],p[2]-d)
     q('Ink',low(p,.24),low(r,.24),r,p)
     if fine or i%2==0:q(crown,low(p,.065),low(r,.065),r,p)
     q('Beams' if m!='Thatch' else m,low(r,.23),low(p,.23),(.4*p[0],.4*p[1],-.32),(.4*r[0],.4*r[1],-.32))
     if fine and m!='Thatch' and i>0 and i%2:
      for j in range(3):
       A,D=point(t,j/3,k),point(t,(j+1)/3,k)
       tube('Glaze' if m=='Teal' else 'Crest',A,D,.057,n=4)
   for i in (-1,1):
    P=[point(i,j/6,0) for j in range(7)]
    x,y,z=P[0];P.insert(0,(x+.18*i,y-.20,z+.29))
    for p,r in zip(P,P[1:]):tube(crown,p,r,.122,n=5)
    if fine:
     for j in (0,2,3):
      x,y,z=P[j];tube('Gold' if m=='Teal' else crown,(x,y,z),(x+i*.09,y-.09,z+.20),.105,.055,n=5,cap=True)
     x,y,z=P[1];tube('Gold',(x,y,z-.54),(x,y,z-.22),.094,.035,n=5,cap=True)
   if not lower:box(crown,ridge*.5,0,h-.04,ridge+.06,.35,.32)
   if m!='Thatch' and not lower:
    tube(crown,(ridge,0,h+.09),(ridge+.31,0,h+.52),.21,.09,6,True)
    tube(crown,(ridge+.30,0,h+.50),(ridge+.13,0,h+.65),.10,.06,5,True)
 box('Ink',0,0,-.34,w-.7,d-.7,.14)
def windows(w,h,n,front,wood,door=False,fine=True):
 for i in range(n):
  x=w*((i+.5)/n-.5);a=w/n-.32
  isdoor=door and i==n//2
  b=.09 if isdoor else h*.19;H=h*.86-b
  box(wood,x,0,b,a,.14,H)
  if isdoor:
   for t in (-.5,.5):
    box('Doors',x+t*a*.47,-.08,b+.12,a*.44,.08,.21*H)
    box('Gold',x+t*.24,-.14,b+H*.46,.065,.05,.18)
  if front or not isdoor:
   low=b+(.36*H if isdoor else .11);high=H+b-.10
   left=x-a*.5+.09;right=x+a*.5-.09
   def pane(A,B,C,D,m,y=-.083):q(m,(A,y,C),(B,y,C),(B,y,D),(A,y,D))
   pane(left,right,low,high,'Window')
   for j in range(1,(6 if fine else 4)):
    mid=left+(right-left)*j/(6 if fine else 4)
    pane(mid-.029,mid+.029,low,high,wood,-.14)
   for j in ((.2,.5,.8) if fine else (.5,)):
    mid=low+(high-low)*j
    pane(left,right,mid-.03,mid+.03,wood,-.145)
   if fine:
    for j in range(3):
     mid=left+(right-left)*(j+.5)/3;l=(right-left)/6;hh=(high-low)*.28
     c=(high+low)*.5
     for sign in (-1,1):
      for k in (-1,1):
       q(wood,(mid,-.15,c+sign*hh),(mid+k*l,-.15,c),(mid+k*l,-.15,c+.047),(mid,-.15,c+sign*hh+.047))
def hall(x,y,z,w=14,d=7,h=3.8,name='',style='Tile',a=0,n=5,fine=True,open=False,upper=False,steps=True,lower=False):
 # main dimensions wall-to-wall width & depth. timber peristyle sits outside.
 if w/n<1.45:n=3
 verm=style in ('Teal','Vermilion');thatch=style=='Thatch'
 wood='Red' if verm else ('Timber' if thatch else 'Beams')
 tile='Tile' if style in ('Vermilion','Brick') else style
 with at(x,y,z,a):
  base=.40 if not upper else .24
  W=w+1.75;D=d+1.75
  box('Border' if not upper else wood,0,0,0,W+.55,D+.55,base-.11)
  box('Stone' if not upper else 'Gold',0,0,base-.11,W+.77,D+.77,.11)
  if steps and not upper:stairs(0,-D/2-.39,0,min(4,w*.38),base,3,.31)
  if not open:box('Brick' if style=='Brick' else 'White',0,0,base,w,d,h)
  for j,(L,F,count) in enumerate(((w,d,n),(d,w,3 if d>7 else (1 if d<5 else 2)),(w,d,n),(d,w,3 if d>7 else (1 if d<5 else 2)))):
   with at(0,0,base,j*pi/2):
    if not open:
     with at(0,-F/2,0):windows(L,h,count,j==0,wood,j==0,fine and j==0)
     box(wood,0,-F/2,.04,L+.18,.19,.16)
     for k in (-1,1):box(wood,L*k/2,-F/2,0,.18,.18,h)
    for i in range(count+1 if j%2==0 else count-1):
     X=(L+1.46)*((i+int(j%2==1))/count-.5);Y=-F/2-.73
     pole(wood,X,Y,.08,h-.06,.14 if fine else .115,7)
     box('Stone',X,Y,.02,.4,.4,.21)
     box(wood,X,Y,h-.55,.46,.45,.21)
     if fine:
      box('Gold' if verm else 'Timber',X,Y,h-.37,.71,.48,.14)
      box('Teal' if verm else wood,X,Y,h-.26,1.06,.50,.19)
    box(wood,0,-F/2-.73,h-.29,L+1.78,.31,.34)
    if upper:rail((-(L+1.48)/2,-F/2-.77),((L+1.48)/2,-F/2-.77),0,wood,spacing=2.2,foot=False)
    if j==0 and not thatch:
     for k in (-1,1):lantern(k*(L+1.46)*.39,-F/2-1,h-.26,1 if fine else .78)
    if j==0:plaque(name,0,-F/2-.985,h-.59,.78 if w>16 else .61)
  with at(0,0,base+h+.23):
   roof(w+3.7,d+3.7,d*.32+.58,tile,fine,'Gold' if tile=='Teal' else 'Crest',lower=lower)
def pavilion(x,y,z,r,n=6,name='',double=False,on_bridge=False):
 with at(x,y,z):
  if not on_bridge:
   turn('Stone',0,0,0,[(r+.38,0),(r+.38,.18),(r+.22,.23),(r+.22,.38)],n)
  for j in range(n):
   with at(0,0,0,-pi/2+(j+.5)*tau/n):
    if on_bridge:
     # A square foot aligned with the paving, below a small rounded column shoe.
     with at(r,0,0,pi/4):
      box('Stone',0,0,0,.38,.38,.066)
      turn('Snow',0,0,.066,[(.18,0),(.18,.024),(.152,.058),(.15,.098),(.163,.108),(.163,.126)],12)
      pole('Red',0,0,.192,3.248,.127,12)
      pole('Gold',0,0,.199,.035,.134,12)
    else:
     pole('Red',r,0,.30,3.14,.117,7)
     box('Stone',r,0,.34,.38,.38,.25)
     if j%2==0:lantern(r,0,3.24,.68)
    box('Gold',r,0,3.08,.37,.37,.17)
   with at(0,0,0,j*tau/n):
    a=r*sin(pi/n);b=r*cos(pi/n)
    box('Red',0,-b,3.26,2*a+.16,.21,.23)
    if on_bridge:
     if j in (0,n//2):
      for s in (-1,1):lantern(s*(a-.41),-b,3.17,.64)
    elif j not in (0,n//2):rail((-a,-b),(a,-b),.38,'Red',spacing=1.25)
  for rr,hh,H in ([(r+1.28,3.36,2.08),(r*.85,4.95,2.12)] if double else [(r+1.26,3.38,2.68)]):
   for j in range(n):
    with at(0,0,hh,j*tau/n):
     def P(i,k):
      t=i/4;s=k/5
      return (rr*sin(pi/n)*t*(1-s),-rr*cos(pi/n)*(1-s),H*(.19*s+.81*s*s)+.63*t**4*(1-s)**3)
     for i in range(-4,4):
      for k in range(5):
       p,b,c,d=P(i,k),P(i+1,k),P(i+1,k+1),P(i,k+1)
       if k==4:tri('Tile',p,b,c)
       else:q('Tile' if i%2 else 'TileB',p,b,c,d)
      a,b=P(i,0),P(i+1,0)
      q('Red',(*a[:2],a[2]-.16),(*b[:2],b[2]-.16),b,a)
      tri('Beams',(*b[:2],b[2]-.16),(*a[:2],a[2]-.16),(0,0,-.02))
     for k in range(5):tube('Crest',P(4,k),P(4,k+1),.09,n=5)
     A=P(4,0);tube('Gold',A,(A[0]+.12,A[1]-.15,A[2]+.29),.09,.045,5,True)
     tube('Gold',(*A[:2],A[2]-.5),(*A[:2],A[2]-.08),.08,.025,5,True)
   if double and hh<4:pole('Red',0,0,4.,1.2,r*.48,n)
  turn('Gold',0,0,hh+H-.1,[(.31,0),(.16,.19),(.23,.38),(.13,.57),(.028,.87)],8)
  plaque(name,0,-r*cos(pi/n)-.17,2.99,.56)
def wall(a,b,h=2.1,gate=False,m='White',z=R,windows=False):
 X,Y=a;x,y=b;L=hypot(X-x,Y-y)
 with at((X+x)/2,(Y+y)/2,z,atan2(y-Y,x-X)):
  if gate:
   h=max(h,2.90)
   r=1.33
   # open moon gate: arch intrados and masonry spandrels on both faces
   for j in (-1,1):
    l=L/2-r;box(m,j*(L/2-l/2),0,0,l,.38,h)
    for i in range(14):
     a=pi*(i/14-.5);b=pi*((i+1)/14-.5)
     def P(t,f,k=0):return (r*sin(t),f,(r-.05)+j*sqrt(max(0,(r+k)**2-(r*sin(t))**2)))
     for side in (-1,1):
      y=.19*side;A=P(a,y);B=P(b,y)
      H=h if j==1 else -.05
      F=[A,B,(B[0],y,H),(A[0],y,H)]
      if j*side<0:F.reverse()
      q(m,*F)
     P1=P(a,-.201);P2=P(b,-.201)
     q('Border',P1,P2,P(b,.201),P(a,.201))
     for side in (-1,1):
      A=P(a,.205*side);B=P(b,.205*side)
      q('Border',A,B,P(b,.205*side,.125),P(a,.205*side,.125))
  else:box(m,0,0,0,L+.09,.38,h)
  for off in (-1,1) if gate else (0,):
   W=L*.5-1.36 if gate else L
   box('Border',off*(L-W)/2,0,0,W+.06,.44,.23)
  box('Slate',0,0,h-.01,L+.19,.67,.16)
  box('TileB',0,0,h+.14,L+.20,.43,.12)
  box('Crest',0,0,h+.25,L+.13,.16,.09)
  if windows:
   for j in range(round(L/4)):
    v=L*((j+.5)/round(L/4)-.5)
    if gate and abs(v)<2.5:continue
    with at(v,0,h*.53):
     box('Brick',0,0,-.53,1.18,.45,1.06)
     for s in (-1,1):
      q('Dark',(-.48,s*.23,-.43),(.48,s*.23,-.43),(.48,s*.23,.43),(-.48,s*.23,.43))
      for k in range(4):
       a=pi*.5*k;b=a+pi/2
       q('Cream',(.46*cos(a),s*.24,.43*sin(a)),(.46*cos(b),s*.24,.43*sin(b)),(.37*cos(b),s*.24,.34*sin(b)),(.37*cos(a),s*.24,.34*sin(a)))
def wallpath(pts,h=2.25,m='White',gate=-1,windows=False):
 for i,(a,b) in enumerate(zip(pts,pts[1:])):wall(a,b,h,i==gate,m,windows=windows)
def bridge(a,b,w=2.5,z=R,H=1.65,m='Snow',n=16,post_line=None):
 # single arch with ring of individual voussoirs and two rails
 L=math.dist(a,b)
 with at(*a,z,atan2(b[1]-a[1],b[0]-a[0])):
  for i in range(n):
   def Z(j):
    if post_line is None:return H*4*(1-j/n)*j/n
    # Keep the original arch. The continuous pavement levels out beneath the four feet.
    flat=post_line+.5
    t=max(0.,abs(L*j/n-L/2)-flat)/(L/2-flat)
    return H-(H+.09)*t*t*(2-t)
   def underside(j):return H+.22-.54-(2*j/n-1)**2*(H+1.72)
   x=L*i/n;y=L*(i+1)/n
   A=Z(i)+.09;B=Z(i+1)+.09;C=underside(i);D=underside(i+1)
   if post_line is None:
    q('Stone' if i%2 else m,(x,-w/2,A),(y,-w/2,B),(y,w/2,B),(x,w/2,A))
   else:
    # Same running bond from bank to bank. Avoid alternating full-width stripes.
    seams=[-w/2]+[w*s/8 for s in ([-3,-1,1,3] if i%2 else [-2,0,2])]+[w/2]
    for j,(l,r) in enumerate(zip(seams,seams[1:])):
     slab='Limestone' if (i//2+j+i%2)%2 else 'Stone'
     q(slab,(x,l,A),(y,l,B),(y,r,B),(x,r,A))
   q('Border',(x,w/2,C),(y,w/2,D),(y,-w/2,D),(x,-w/2,C))
   for k in (-1,1):
    t=k*w/2
    P=[(x,t,C),(y,t,D),(y,t,B),(x,t,A)]
    q('Stone' if i%3 else 'Paving',*(P if k==-1 else P[::-1]))
    q(m,(x,t*1.01,C),(y,t*1.01,D),(y,t*1.01,D+.23),(x,t*1.01,C+.23))
    if post_line is not None:
     # A single balustrade in line with the columns. Only the stone rails run between them.
     v=k*post_line
     for offset,size in ((.20,.077),(.865,.092)):
      tube(m,(x,v,A+offset),(y,v,B+offset),size,n=4)
     for at_x,h,j in [(x,A,i)]+([(y,B,n)] if i==n-1 else []):
      if isclose(abs(at_x-L/2),post_line):continue
      if j%3==0:
       box(m,at_x,v,h-.055,.178,.178,1.035)
       box('Stone',at_x,v,h+.98,.218,.218,.045)
       turn(m,at_x,v,h+1.025,[(.103,0),(.091,.075),(.047,.113)],8)
      else:
       box(m,at_x,v,h+.21,.071,.085,.65)
     continue
    for offset in (.24,.85):tube(m,(x,t,A+offset),(y,t,B+offset),.09,n=4)
    if i%2==0 or i==n-1:
     box(m,x,t,A-.08,.22,.22,1.08);box('Stone',x,t,A+1,.29,.29,.16)
  if post_line is None:
   for k in (-1,1):box(m,L,k*w/2,0,.22,.22,1.08)
 return z+H+.09
def walkbridge(pts,width=1.95,z=1.18,m='Red',roofed=False):
 for a,b in zip(pts,pts[1:]):
  L=math.dist(a,b)
  with at(*a,z,atan2(b[1]-a[1],b[0]-a[0])):
   box('Timber',L/2,0,-.30,L+.36,width+.16,.30)
   n=max(2,round(L/.64))
   for i in range(n):box('Beams',(i+.5)*L/n,0,.001,.028,width,.016)
   for k in (-1,1):
    w=width*k*.485;rail((0,w),(L,w),0,m,spacing=1.52,foot=False)
    n=max(1,round(L/2.9))
    for j in range(n+1):
     x=L*j/n
     box('Beams',x,w,-z-.3,.23,.23,z+.16)
     if roofed:
      box(m,x,w,0,.16,.16,2.79)
      box('Gold',x,w,2.4,.37,.35,.15)
    if roofed:
     box(m,L/2,w,2.60,L+.1,.2,.21)
     box('Ink',L/2,w*1.52,2.61,L+.24,.15,.18)
     for j in range(2):
      a1,b1=w*1.53*j/2,w*1.53*(j+1)/2
      z1,z2=(3.5,3.,2.78)[j:j+2]
      pts2=[(-.13,a1,z1),(L+.13,a1,z1),(L+.13,b1,z2),(-.13,b1,z2)]
      q('Tile' if j==0 else 'TileB',*(pts2 if k>0 else pts2[::-1]))
   if roofed:box('Crest',L/2,0,3.43,L+.32,.19,.21)
def blob(m,x,y,z,a,b,h,n=6,angle=None):
 # Broken silhouette with 2 asymmetric rings, a near-flat bottom and one crown
 if angle==None:angle=u(0,6)
 rings0=[]
 for j in range(2):
  p=[]
  for i in range(n):
   t=angle+i*tau/n+j*.36
   p.append((x+a*cos(t)*u(.73,1.14),y+b*sin(t)*u(.77,1.17),z+h*((-.39 if not j else .42)+u(-.2,.18))))
  rings0.append(p)
 P=rings0[0]+rings0[1]+[(x+.14*a,y-.15*b,z+h),(x,y,z-h*.91)]
 mesh(m,P,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[(i+n,(i+1)%n+n,2*n) for i in range(n)]+[((i+1)%n,i,2*n+1) for i in range(n)])
def rock(x,y,z,r,h=None,m=None):
 h=h or r*u(.72,1.52)
 blob(m or pick(['Rock','Boulder','Lichen','Cliff']),x,y,z+.32*h,r,r*u(.56,.98),h*.67,5)
def crag(x,y,z,r,h):
 # karst, with ledges, alternating hollows, ridges & detached crags
 layers=[]
 a=u(0,6)
 for j,k in enumerate([.96,.86,.56,.78,.49,.36]):
  ang=a+j*.14
  layers.append([(x+r*(.12*j/5+k*cos(i*tau/8+ang)*u(.74,1.22)),y+r*k*.73*sin(i*tau/8+ang)*u(.74,1.19),z+h*(j*.203-.10+u(-.055,.06))) for i in range(8)])
 rings(pick(['Cliff','Rock','Shale']),layers)
 for j in range(5):
  t=j*1.2+a
  rock(x+.8*r*cos(t),y+.55*r*sin(t),z,r*u(.32,.63),h*u(.18,.68))
def peak(x,y,w,d,h,top=0):
 # flattened mound with a terrace. Return height at a point on the slope
 k=top;N=21;ph=u(0,6)
 L=[]
 for i,(s,hh) in enumerate(((1,-.023),(.85,.32),(.55,.72),(max(k,.28),.97),(max(k-.08,.17),1.))):
  L.append([(x+s*w*cos(t)*(1+sin(5*t+ph)*.064),y+s*d*sin(t)*(1+sin(4*t+ph)*.065),R+h*(hh+(u(-.063,.053) if i in (1,2) else 0))) for t in [j*tau/N for j in range(N)]])
 rings('Moss',L)
 for j in range(14):
  t=u(0,tau);s=u(.56,.9)
  rock(x+s*w*cos(t),y+s*d*sin(t),R+h*max(0,(.92-s)*1.48),min(d,w)*u(.11,.26),h*u(.23,.55))
# Preserve the random stream when a camera requires pruning.
blossoms=[]
def tree(x,y,H=6,kind='oak',z=R):
 before=None
 if ((-44<x<-34 and -46<y<-37.9) or (3<x<16 and -49<y<-40.5)
     or (35<x<45 and -49<y<-41) or (-45<x<-36 and -14<y<-7.5)
     or (-53<x<-41 and 32<y<38) or (-84<x<-56 and -8<y<6)
     or (abs(x)<6 and -57<y<-45)):
  before={m:(len(v),len(f)) for m,(v,f) in M.items()}
 elif kind in ('peach','plum','apricot','plane','oak','gold'):blossoms.append((x,y,H,kind,z))
 raw_tree(x,y,H,kind,z)
 if before is not None:
  for m,(v,f) in M.items():
   i,j=before.get(m,(0,0));del v[i:];del f[j:]
def raw_tree(x,y,H=6,kind='oak',z=R):
 # Distinct crown topology and branch scaffold for broadleaf, willow, pine and blossoming trees.
 palettes={'oak':['Forest','Green','Olivine','Tea'],'pine':['Dark','Fir','Pine'],'willow':['Bamboo','Leaf','Willow'],'apricot':['Pear','Blush','Pink'],'peach':['Blush','Pink','Rose'],'plum':['Carmine','Redbud','Rose'],'gold':['Honey','Lime','Wheat'],'plane':['Tea','Lime','Olivine']}
 pine=kind=='pine';willow=kind=='willow';palette=palettes[kind]
 with at(x,y,z):
  a,b=u(-.10,.10)*H,u(-.08,.08)*H
  knee=(a,b,H*.37)
  tube('Bark',(0,0,-.14),knee,.041*H,.027*H,5)
  tube('Bark',knee,(a*.5,b*.5,H*.82),.028*H,.012*H,5)
  k=5 if pine else (4 if kind!='oak' else 3)
  phase=u(0,6)
  for i in range(k):
   t=i*2.41+phase
   ht=.51+i*.34/(k-1);r=.21 if i!=k-1 else .04
   e=(a+.75*H*r*cos(t),b+.75*H*r*sin(t),H*ht)
   tip=(a+H*r*cos(t),b+H*r*sin(t),H*(ht+.05))
   tube('Bark',(a,b,H*(ht-.16)),tip,.018*H,.009*H,4)
   v=H*u(.20,.27)
   if pine:v=H*(.3-.028*i)
   blob(pick(palette),*tip,v,v*u(.7,1.0),v*(.37 if pine else .78),5)
  if willow:
   for i in range(21):
    t=i*tau/21
    r=H*u(.21,.39);h=H*u(.52,.77)
    A=(a+r*.7*cos(t),b+r*.7*sin(t),h)
    B=(a+r*cos(t),b+r*sin(t),h-H*.10)
    Cc=(a+r*1.06*cos(t),b+r*1.06*sin(t),u(.08,.38)*H)
    col=pick(['Leaf','Willow','Bamboo'])
    tube(col,A,B,H*.018,H*.031,n=3);tube(col,B,Cc,H*.032,.014,n=3)
  elif kind not in ('oak','plane','pine'):
   for j in range(8):
    t=u(0,tau);r=u(.16,.34)*H
    X,Y,Z=a+r*cos(t),b+r*sin(t),u(.60,.90)*H
    blob(pick(palette),X,Y,Z,.073*H,.073*H,.05*H,4)
def bamboo(x,y,h):
 dx=u(-.11,.11)*h;dy=u(-.1,.1)*h
 tube('Stem',(x,y,R),(x+dx,y+dy,h+R),.057,.029,n=4)
 for i in range(5):
  r=.33+i*.15;angle=u(0,6);a=(x+dx*r,y+dy*r,R+h*r)
  b=(a[0]+.53*cos(angle),a[1]+.53*sin(angle),a[2]+.48)
  tube('Stem',a,b,.023,.012,n=3)
  for j in range(5):
   t=angle+u(-1.5,1.5);w=.115
   tri(pick(['Jade','Bamboo','Leaf']),b,(b[0]+.4*cos(t)-w*sin(t),b[1]+.4*sin(t)+w*cos(t),b[2]+.09),(b[0]+.81*cos(t),b[1]+.81*sin(t),b[2]+u(-.27,.35)))
def banana(x,y,z,h):
 tube('Green',(x,y,z),(x,y,z+h*.72),h*.057,h*.038)
 for i in range(11):
  t=i*2.4;r=h*(.53-i*.034);tip=h*(.38+i*.070)
  p=[]
  for j in range(6):
   s=j/5;w=sin(pi*s)*h*.097
   cx=x+r*s*cos(t);cy=y+r*s*sin(t);cz=z+h*.57*(1-s)+tip*s+.24*h*sin(pi*s)
   p.append(((cx-w*sin(t),cy+w*cos(t),cz),(cx,cy,cz+.49*w),(cx+w*sin(t),cy-w*cos(t),cz)))
  for a,b in zip(p,p[1:]):
   for j in range(2):q(('Leaf','Green')[j],a[j],a[j+1],b[j+1],b[j])
def lotus(x,y):
 r=u(.15,.46)
 m=pick(['Stem','Bamboo','Leaf','Jade'])
 layer=circle(x,y,u(.038,.076),r,7,u(.1,.5))
 for a,b in zip(layer,layer[1:]):tri(m,(x,y,.029),a,b)
 if u(0,1)<.135:
  h=u(.35,.78)
  tube('Stem',(x,y,0),(x,y,h),.019,n=4)
  for i in range(6):
   a=i*tau/6
   tri('Pink' if i%2 else 'Lotus',(x,y,h-.08),(x+.23*cos(a),y+.23*sin(a),h+.16),(x+.126*cos(a+1),y+.126*sin(a+1),h+.02))
  pole('Wheat',x,y,h-.04,.15,.06,5)
# Landscape. The three source chapters describe relationships, not a measured plan.
board=rect(-91,-76,91,76).buffer(6,quad_segs=8)
sides('Edge',board.buffer(-.16),.2,R)
for s,z1,z2,m in ((-.7,-3.68,-3.24,'Base'),(-.18,-3.24,-3.10,'Band'),(0,-3.10,-1.13,'Base'),(.01,-1.13,-.94,'Band'),(0,-.94,.20,'Base')):
 sides(m,board.buffer(s),z1,z2)
 if z2<0:shape(m,board.buffer(s),z2)
 else:shape(m,board.difference(board.buffer(-.17)),z2)
shape('Base',board.buffer(-.7),-3.68)
shape('Base',board.buffer(-.18).difference(board.buffer(-.7)),-3.24)
lake=patch([(-5,-23),(4,-21),(12,-24),(18,-21),(25,-15),(37,-13),(45,-7),(47,1),(44,10),(40,15),(38,23),(30,26),(24,24),(17,29),(6,30),(-5,31),(-13,29),(-17,23),(-22,21),(-29,21),(-38,15),(-34,6),(-36,-1),(-32,-11),(-23,-12),(-19,-18),(-13,-21)])
# Winding branches and garden runnels
southern=creek([(-25,-11),(-20,-21),(-17,-30),(-10,-36),(0,-37),(9,-36.5),(17,-31),(19,-19)],4.35)
east=creek([(18,-31),(24,-38),(29,-46),(41,-49),(54,-45),(61,-37),(64,-23),(57,-14),(44,-7)],2.68)
west=creek([(-15,-34),(-29,-41),(-45,-45),(-55,-42),(-67,-32),(-66,-22),(-62,-12),(-69,0),(-59,10),(-47,13),(-35,11)],2.59)
north=creek([(-36,12),(-45,20),(-49,29),(-39,35),(-27,36),(-15,29)],2.22)
wpool=patch([(-73,-33),(-78,-25),(-77,-17),(-69,-13),(-61,-19),(-62,-30)])
epool=patch([(56,-38),(64,-42),(71,-39),(73,-28),(65,-19),(57,-22)])
small1=creek([(-26,-39),(-30,-33),(-38,-32),(-47,-35),(-51,-31),(-53,-27)],.72)
small2=creek([(27,-44),(31,-37),(39,-36),(47,-37),(55,-35),(58,-39)],.84)
water=unary_union([lake,southern,east,west,north,wpool,epool,small1,small2]).buffer(.21).buffer(-.21).simplify(.14)
ground=board.buffer(-.15).difference(water)
shape('Water',water.buffer(.11),0)
shape('Turf',ground,R)
shape('Bank',water.buffer(.53).difference(water),R+.013)
for ring in [water.exterior]+list(water.interiors):
 pts=list(ring.coords)
 for i,(a,b) in enumerate(zip(pts,pts[1:])):
  q('Bank',(*b,-.50),(*a,-.50),(*a,R+.015),(*b,R+.015))
  # chipped coping and moss fringe
  for j in range(max(1,int(math.dist(a,b)/1.45))):
   t=u(.1,.9)
   if u(0,1)<.61:
    x=a[0]*t+b[0]*(1-t);y=a[1]*t+b[1]*(1-t)
    rock(x,y,.04,u(.36,1.22),u(.53,1.25))
# The gardens at the centre, outer ring and woodland are linked by meandering stone roads.
roads=[];plazas=[]
def path(points,w=1.55):roads.append(LineString(curve(points)).buffer(w/2,quad_segs=3))
def court(x,y,w,d):plazas.append(rect(x-w/2,y-d/2,x+w/2,y+d/2))
path([(0,-81),(0,-73),(-.4,-66),(-5,-61),(-6,-57),(-3,-51),(0,-47),(0,-31),(0,-27)],3.2)
path([(0,-68),(6,-65),(9,-59),(6,-52),(0,-47)],2.5)
path([(0,-27),(-7,-26),(-17,-16),(-18,-7),(-8,-2),(0,1),(8,-12),(12,-22),(0,-27)],1.85)
path([(0,-27),(-9,-28),(-13,-26),(-25,-19),(-30,-16),(-40,-16),(-51,-15),(-59,-13),(-58,-3),(-55,6),(-49,8),(-43,7),(-39,2),(-36,-10),(-31,-14),(-28,-19)],2.15)
path([(0,-28),(8,-27),(15,-24),(23,-21),(27,-18),(38,-17),(52,-19),(60,-17),(66,-13),(68,-9),(68,1)],2.12)
path([(-30,-16),(-29,-31),(-35,-39),(-40,-42),(-40,-50),(-31,-52),(-17,-48),(0,-47),(13,-49),(24,-56),(38,-54),(42,-51),(42,-40),(42,-29)],2.1)
path([(-40,-39),(-40,-21)],1.28)
path([(-40,-41),(-51,-38),(-55,-30),(-56,-23),(-54,-16)],1.42)
path([(-85,-21),(-82,-36),(-73,-43),(-68,-48),(-61,-57),(-46,-56),(-40,-50)],1.94)
path([(-56,-25),(-70,-24),(-77,-26),(-83,-22),(-84,-12),(-78,0),(-71,6),(-64,7),(-59,3),(-59,-5),(-48,-9),(-47,0)],1.84)
path([(-71,6),(-69,12),(-69,19)],1.62)
path([(-83,1),(-85,12),(-85,25),(-77,34),(-62,32),(-54,31),(-47,37),(-47,49)],2.02)
path([(-55,6),(-52,17),(-57,26),(-54,31)],1.91)
path([(-46,38),(-36,38),(-26,40),(-16,35),(-9,34),(0,34),(17,34),(27,31),(38,31),(44,22),(50,18),(54,18),(54,29)],2.18)
path([(0,33),(0,44),(0,61)],4.75)
path([(-40,8),(-33,18),(-27,24),(-23,29),(-18,34)],1.55)
path([(-42,38),(-37,34),(-36,26),(-29,22)],1.56)
path([(22,35),(28,41),(36,46),(50,43),(58,45),(67,46),(67,59)],2.08)
path([(67,46),(73,42),(75,30),(69,20),(68,13),(62,12),(54,18),(49,12),(50,2),(53,-6),(60,-10),(68,-9)],1.84)
path([(68,-9),(78,-13),(81,-25),(78,-40),(70,-49),(56,-55),(39,-54)],1.98)
path([(60,-17),(57,-27),(58,-37),(51,-41),(43,-41)],1.38)
path([(-54,-17),(-60,-18),(-64,-16),(-71,-8),(-80,-5)],1.54)
# Hardscape footprints
for spec in [(0,-74,24,12),(-40,-26,21,10),(42,-29,25,13),(-47,49,23,15),(0,50,44,26),(0,35.2,26,7),(-47,-2,18,12),(54,28,18,11),(68,2,26,17),(67,57,19,12)]:court(*spec)
road=unary_union(roads).simplify(.17)
street=road.intersection(ground).simplify(.075)
shape('Border',street,R+.027)
shape('Sand',street.buffer(-.12,quad_segs=2).simplify(.06),R+.041)
hard=unary_union(plazas).intersection(ground)
shape('Paving',hard,R+.043)
shape('Stone',hard.buffer(-.24,quad_segs=1),R+.057)
for x,y,r in [(-41,-64,16),(-71,-49,12),(70,-61,15),(-79,42,7),(75,20,9),(23,-56,9),(-20,-57,6),(-30,-9,5),(0,-27,4),(43,-50,5),(-44,15,7),(12,28,7),(58,40,5)]:
 P=Polygon([(x+cos(i*tau/16)*r*u(.6,1.15),y+sin(i*tau/16)*r*u(.6,1.15)*.74) for i in range(16)])
 shape(pick(['Grass','Lawn','Moss']),P.intersection(ground),R+.009)
report('terrain')
# Enclosing wall and gates
perimeter=[(-12,-74),(-68,-74),(-82,-70),(-91,-55),(-91,48),(-86,66),(-70,74),(63,74),(82,69),(91,54),(91,-56),(81,-70),(63,-74),(12,-74)]
wallpath(perimeter,3.0)
for a,b in zip(perimeter,perimeter[1:]):
 for i in range(round(math.dist(a,b)/6.)):
  x,y=LineString([a,b]).interpolate(i/max(1,round(math.dist(a,b)/6)),normalized=True).coords[0]
  box('Brick',x,y,R,.61,.61,3.20)
  box('Slate',x,y,R+3.08,.82,.82,.23)
hall(0,-74,R,22,5.4,4.8,'大觀園','Vermilion',n=5,open=True)
for i in (-2,-1,1,2):
 x=4.69*i
 box('Doors',x,-74,R+.4,4.68,.36,4.6)
 for sign in (-1,1):
  box('Red',x+sign*1.09,-74.22,R+.59,2.11,.10,4.15)
  for j in range(4):
   for k in range(3):
    box('Gold',x+sign*(.4+k*.66),-74.29,R+1.2+j*.97,.087,.075,.087)
  tube('Gold',(x+sign*.31,-74.35,R+2.08),(x+sign*.31,-74.35,R+2.44),.056,n=6)
 box('Gold',x,-74.29,R+.72,4.38,.06,.05)
for x in (-10.5,10.5):
 box('Border',x,-78,R,1.26,1.26,.57);turn('Stone',x,-78,R+.57,[(.50,0),(.32,.32),(.23,1),(.54,1.23),(.44,1.32)],8)
 box('Window',x,-78,R+1.88,.58,.58,.66)
 turn('Slate',x,-78,R+2.52,[(.74,0),(.67,.10),(.17,.37),(.06,.61)],6)
# Qin Fang and the smaller bridges
qin_post=2.
qin_surface=bridge((0,-44.5),(0,-29.5),4.55,R,1.71,'Snow',30,post_line=qin_post)
pavilion(0,-37,qin_surface,qin_post*sqrt(2),4,'沁芳亭',on_bridge=True)
for a,b in [((-18,-25),(-26,-17)),((13,-24),(25,-21)),((-40,-50),(-40,-39)),((42,-53),(42,-44)),((-60,-13),(-71,-8)),((-37,31),(-36,39))]:
 bridge(a,b,2.32,R,1.14,'Stone',12)
for a,b in [((-40,-34),(-40,-29)),((42,-39),(42,-34)),((-31,-34),(-27,-33))]:bridge(a,b,1.75,R,.24,'Snow',8)
walkbridge([(-54,31),(-53,28),(-49,28),(-48,31),(-44,31),(-44,35)],1.8,1.03,'Red')
walkbridge([(-43,8),(-44,12),(-40,14),(-40,18),(-33,19)],1.87,1.05,'Scarlet')
walkbridge([(-58,-25),(-65,-25),(-69,-22),(-75,-22),(-81,-26)],2.05,1.08,'Red')
walkbridge([(56,-36),(62,-36),(64,-32),(69,-32),(75,-29)],2.,1.05,'Timber')
pavilion(-69,-22,1.09,2.45,6)
pavilion(65,-32,1.09,2.33,6)
report('walls bridges')
# Principal court. Lofted upper hall, raised promenade, ceremonial arch & paired towers.
box('Border',0,53,R,31,16,1.61);box('Snow',0,53,R+1.61,31.5,16.55,.21)
stairs(0,44.67,R,10,1.82,7,.41)
for side in (-1,1):
 rail((5.1*side,44.9),(15.49*side,44.9),R+1.82,'Snow',spacing=1.6)
 rail((15.49*side,44.91),(15.49*side,61.13),R+1.82,'Snow')
 for j in range(8):box('Snow',side*5,44.61-j*.41,R+1.72-j*.24,.29,.29,.81)
 tube('Snow',(side*5,44.6,R+2.5),(side*5,41.65,R+.81),.14,n=4)
hall(0,53,R+1.82,23,10,5.45,'顧恩思義','Teal',n=7,lower=True)
hall(0,53,R+9.47,16.4,6.7,3.88,'大觀樓','Teal',n=5,upper=True,steps=False)
# set the upper floor on a timber drum
box('Red',0,53,R+7.55,18,8.1,1.92)
for sign,label in ((-1,'含芳閣'),(1,'綴錦閣')):
 x=21.2*sign
 hall(x,53,R,8.7,7.2,4.,'', 'Vermilion',n=3,fine=False,lower=True)
 hall(x,53,R+5.5,7.1,5.45,3.23,label,'Teal',n=3,steps=False,upper=True)
 box('Red',x,53,R+4.2,7.9,6.15,1.3)
 walkbridge([(x,48),(x,41),(sign*16,36),(sign*8.7,36)],2.25,1.16,'Red',True)
 for i in range(2):
  X=sign*(6.7+i*5.2)
  turn('Snow',X,41,R,[(.68,0),(.68,.41),(.44,.54),(.38,.89),(.63,1.09),(.63,1.21)],8)
  turn('Gold',X,41,R+1.21,[(.25,0),(.60,.37),(.63,.81),(.37,1.13),(.57,1.25)],10)
  tree(X,39,3.22,'pine')
for i in (-1,0,1):
 x=i*5.35
 with at(x,35.65,R):
  h=6.27 if i==0 else 4.68;w=6.2 if i==0 else 4.48
  for sign in (-1,1):
   X=sign*w/2
   box('Snow',X,0,0,.9,.9,.86);pole('Red',X,0,.81,h-.6,.23,7)
   lantern(X-.56*sign,-.13,h-1.22,.97)
  box('Red',0,0,h-1.3,w+.27,.35,1.38)
  for j in range(3):box('Gold',0,-.193,h-1.28+j*.54,w+.3,.09,.05)
  if i==0:plaque('省親別墅',0,-.39,h-.71,.89)
  with at(0,0,h+.13):roof(w+.99,2.53,1.27,'Teal',False,'Gold')
# tall waterside hall, footbridge connected on each side
box('Beams',28,5,.85,15.8,10.8,.41)
for x in range(21,36,3):
 for y in (.12,9.8):box('Beams',x,y,-.26,.37,.37,1.16)
hall(28,5,1.26,11,6,3.6,'藕香榭','Vermilion',n=3,steps=False)
for y in (-.24,10.24):rail((20.32,y),(35.68,y),1.26,'Red')
for x in (20.3,35.7):
 for y,Y in ((-.24,4),(6,10.24)):rail((x,y),(x,Y),1.26,'Red')
walkbridge([(35.71,5),(42,5),(48,9)],2.05,1.26,'Red',True)
walkbridge([(20.3,5),(17.7,5),(17.7,10),(22,10),(22,15),(29,15),(29,20),(34,20),(34,28)],1.86,1.26,'Timber')
walkbridge([(17.7,5),(17.7,-2),(23,-6),(23,-11),(29,-14)],2.12,1.26,'Red',True)
report('principal')
# Seven residents' precincts and the mountain retreat. The open side of a court faces south.
# Xiao Xiang: slender lattice windows, meandering spring and bamboo in the courtyards.
wallpath([(-53,-37.8),(-27,-37.8),(-27,-17),(-53,-17),(-53,-37.8)],2.23,gate=0,windows=True)
hall(-40,-23,R,13.1,5.83,3.32,'瀟湘館',n=3)
walkbridge([(-48.1,-24),(-50,-25),(-50,-32),(-47,-34)],1.55,1.02,'Beams',True)
for x,y,N in [(-30,-27,24),(-31,-21,19),(-50,-20,16),(-45,-34,20),(-34,-35,15),(-55,-28,18),(-54,-37,10)]:
 for j in range(N):bamboo(x+u(-1.28,1.28),y+u(-1.85,1.85),u(3.3,7.18))
for x,y in [(-35,-30),(-47,-29),(-33,-35),(-53,-25)]:
 rock(x,y,R,1.25,2.14)
 for i in range(4):rock(x+u(-1.4,1.4),y+u(-1.3,1.3),R,u(.32,.72))
for x,y in [(-44,-32),(-31,-30),(-48,-19)]:banana(x,y,R,2.54)
# Yi Hong: crabapple, banana, white bridge, a red verandah, garden screen.
wallpath([(27,-41),(57,-41),(57,-17.83),(27,-17.83),(27,-41)],2.45,gate=0,windows=True)
hall(42,-24.8,R,15.8,6.75,3.94,'怡紅院','Vermilion')
hall(31.9,-26.5,R,8.3,3.73,3.10,'','Vermilion',-pi*.5,n=3,fine=False)
walkbridge([(52,-24),(54,-25),(54,-32.7),(51,-34.5)],1.75,1.13,'Red',True)
for x,y,h in [(35,-33,5.7),(49,-31,6.18),(52,-37.5,4.1),(32,-38,3.2)]:
 turn('Stone',x,y,R,[(1.3,0),(1.32,.35),(1.44,.42),(1.44,.52)],10)
 if x==35:
  banana(x,y,R+.51,h);banana(x+1.23,y+.41,R+.35,h*.68)
 else:tree(x,y,h,'plum' if x==49 else 'peach',R+.43)
for x,y in [(37,-34),(36,-32),(48,-33),(53,-38)]:rock(x,y,R,.80,1.18)
# Tall cool-brick Heng Wu. A sequence of thread-like creepers hangs from the stone.
wallpath([(-62,38.5),(-32,38.5),(-32,59),(-62,59),(-62,38.5)],2.45,'Brick',gate=0,windows=True)
hall(-47,53,R,17.8,6.15,3.96,'蘅蕪苑','Brick')
for X,Y in [(-59,46),(-35,47)]:hall(X,Y,R,7.,3.2,2.9,'','Brick',pi/2 if X==-59 else -pi/2,n=3,fine=False)
for x,y,r,h in [(-46,43.1,3.4,6.4),(-49.9,42.15,1.9,3.7),(-43.4,44.7,1.8,3.58),(-53,46,1.68,3.4),(-38.9,43.6,1.8,2.85)]:
 crag(x,y,R,r,h)
 for j in range(9):
  a=j*tau/9
  P=[]
  for k in range(6):
   t=.93-k*.15
   b=a+.09*sin(k*1.7)
   dist=r*(1.02-.71*t+.12*sin(k*2.3))
   A=(x+dist*cos(b),y+dist*.77*sin(b),R+h*t)
   if P:tube('Stem',P[-1],A,.052,n=3)
   P.append(A)
   for l in (-1,1):tri(pick(['Leaf','Jade','Green','Honey']),A,(A[0]+.14*l,A[1]+l*.08,A[2]+.07),(A[0]+.24*l,A[1]+l*.17,A[2]-.17))
 for i in range(10):
  t=i*.628;blob(pick(['Leaf','Lime','Bamboo','Jade']),x+r*cos(t),y+.62*r*sin(t),R+.36,.69,.6,.50,4)
# Dao Xiang has thatch and reed fences instead of the white walls.
hall(-69.3,22.1,R,13.52,5.23,3.18,'稻香村','Thatch',.03,n=3)
hall(-79.,19.8,R,6.25,3.4,2.72,'','Thatch',pi/2-.12,n=3,fine=False)
for a,b in [((-82,10),(-72,10)),((-66,10),(-57,13)),((-57,13),(-56,24)),((-56,24),(-74,29)),((-74,29),(-82,26)),((-82,26),(-82,10))]:
 linebox('Stem',a,b,R,.39,.6)
 for h in (.35,.73):linebox('Timber',a,b,R+h,.13,.08)
 n=round(math.dist(a,b)/.56)
 for i in range(n):
  x,y=LineString([a,b]).interpolate(i/n,normalized=True).coords[0]
  tube('Timber',(x,y,R),(x+u(-.16,.16),y+.04,R+u(.83,1.15)),.057,.043,4)
for x,y,w,d in [(-78,12.7,6.4,3.6),(-61.4,15.64,6.12,4.21),(-61.3,21.4,5.23,5.69),(-77,6.6,5.1,3.7),(-73,6.7,2.52,3.13)]:
 box('Soil',x,y,R+.04,w,d,.08)
 for j in range(8):box(pick(['Lime','Leaf','Wheat','Honey']),x+w*((j+.5)/8-.5),y,R+.12,w/9.65,d-.29,u(.16,.32))
# Village well, windlass, tavern flag
turn('Border',-72,14,R,[(.88,0),(.85,.66),(1.,.74),(1.,.87)],12)
pole('Night',-72,14,R+.86,.014,.71,10)
for x in (-72.87,-71.13):pole('Timber',x,14,R+.36,1.96,.066)
tube('Beams',(-73.18,14,R+2.02),(-70.9,14,R+2.02),.15,n=8,cap=True)
pole('Timber',-72,14,R+.88,1.17,.028,4)
pole('Timber',-67,11,R,6.83,.09)
tube('Timber',(-67,11,R+6.6),(-65,11,R+6.6),.063,n=4)
for i in range(6):
 x=-66.85+i*.28
 q('Reed' if i not in (0,5) else 'Red',(x,11+.14*sin(i),R+4.64),(x+.28,11+.14*sin(i+1),R+4.64),(x+.28,11+.14*sin(i+1),R+6.58),(x,11+.14*sin(i),R+6.58))
plaque('酒',-66,10.82,R+5.61,.82)
for x,y in [(-76,15.3),(-59,11.2),(-64,13.4),(-79,25.51),(-71,27.5),(-63,26),(-55,17.2),(-78,30.1),(-59,29),(-82,8.1)]:tree(x,y,u(4.3,6.79),'apricot')
# Qiu Shuang's broad courtyard and tall parasol trees.
wallpath([(53.5,-9.9),(82.5,-9.9),(82.5,13),(53.5,13)],2.04,gate=0,windows=True)
hall(68,5,R,17.24,7.,3.8,'秋爽齋',n=3)
walkbridge([(79,6),(80,-.1),(80,-6),(75,-8)],1.73,1.05,'Beams',True)
for x,y in [(59,-4),(76,-5),(57,8),(83,-5)]:tree(x,y,8.3,'plane')
for x,y in [(61,-6),(65,-6),(71,-6),(75,-6)]:
 box('Cream',x,y,R+.05,2.3,1.43,.38)
 for j in range(6):blob(pick(['Pear','Pink','Green','Jade']),x+u(-.84,.84),y+u(-.46,.46),R+.66,.53,.51,.41,5)
# Ying Chun's upper storey and Xi Chun's painting room.
hall(-47,.22,R,12.13,6.19,3.56,'','Vermilion',n=5,lower=True)
hall(-47,.22,R+5.09,10.39,4.82,3.34,'綴錦樓','Vermilion',upper=True,n=3,steps=False)
box('Red',-47,.22,R+3.9,11.6,5.9,1.19)
wallpath([(-55,-8),(-55,6),(-39,6)],1.97,windows=True)
walkbridge([(-42,-5),(-39,-5),(-38,-1),(-37,4)],1.83,1.08,'Red')
hall(54,30.8,R,12.8,5.6,3.35,'蓼風軒',n=3)
walkbridge([(46,30),(43,29),(42,23),(46,21)],1.72,1.08,'Beams',True)
wallpath([(45,36),(64,36),(64,25),(60,21)],2.12,windows=True)
# Long Cui hermitage, slender pagoda spire and red plum.
wallpath([(55,46.9),(79,46.9),(79,67.2),(55,67.2),(55,46.9)],2.51,gate=0)
hall(67,60.2,R,13.12,6.75,3.97,'櫳翠庵',n=3)
hall(76,54.1,R,6.1,3.24,2.85,'','Tile',-pi/2,n=3,fine=False)
for x,y in [(61,53),(72,51.24),(59,48.7),(75,65.6)]:tree(x,y,u(4.3,6.25),'plum')
turn('Stone',58.43,61,R,[(1.41,0),(1.41,.41),(.95,.6),(.87,2.4),(1.4,2.54),(.65,3.12),(.62,3.66),(1.15,3.76),(.61,4.31),(.48,4.64),(.83,4.73),(.37,5.1),(.21,5.56),(.07,6.02)],8)
# The two moon viewing sites. Low eaves close to the pond, open pavilion on a hill.
peak(-24,29.7,10.17,6.21,7.42,.61)
pavilion(-24,29,R+7.42,3.15,6,'凸碧堂',True)
box('Border',-25,21.72,.46,13.9,7.7,.51)
for x in (-31,-27,-23,-19):box('Beams',x,18,-.21,.3,.3,1.13)
hall(-25,21.83,.97,9.68,3.94,3.01,'凹晶溪館',n=3,steps=False)
rail((-31.6,17.99),(-18.4,17.99),.97,'Timber')
for i in range(24):
 t=i/23
 x=-17.04-4.10*t;y=27.82+3.18*sin(t*pi*.57)
 box('Stone',x,y,R+7.61*t-.50,1.66,1.14,.51)
report('residences')
# Irregular wooded knolls provide a high background behind the roofs.
hills=[
 (-76,54,14,17,10),(-60,66,14,6,7),(-40,66,14,6,6),(-29,57,4.4,10,5.2),
 (-18,67,12,5.4,6),(6,67,17,5.3,7.65),(32,61,9.1,11.7,10.9),(45,57,8.4,12.7,7.7),
 (84,39,6.1,16.3,8.2),(82,21,6,8,4.3),(85,-37,4.42,15,6.72),
 (68,-62,15,9,8.32),(48,-66,15.6,5.83,5.6),(23,-65,11,5.61,4.56),
 (-26,-65,15,5.41,5.1),(-56,-66,16,5.1,5.61),(-80,-52,8.5,14.5,8.3),
 (-85,-7,5.1,11,5.3),(-27,11.5,4.6,3.4,2.45)]
# An island is enclosed by water at the foot of Purple Water Chestnut Islet.
islet=Point(-27,11.5).buffer(1,quad_segs=12)
from shapely.affinity import scale
islet=scale(islet,xfact=5.12,yfact=3.84,origin=(-27,11.5))
shape('Moss',islet,R);sides('Rock',islet,-.19,R)
for i,(x,y,w,d,h) in enumerate(hills):
 peak(x,y,w,d,h,.38)
 if i in (0,6,11):
  pavilion(x,y,R+h,2.77 if i!=6 else 3.1,6,'',i==6)
 else:
  crag(x,y,R+h,min(w,d)*.37,h*.69)
  tree(x+min(w,d)*.22,y-1,u(4.6,7.23)*(.48 if i==18 else 1),'pine',R+h-.38)
 for j in range(9):
  angle=j*2.3999;s=u(.47,.87)
  X=x+w*cos(angle)*s;Y=y+d*sin(angle)*s
  z=R+h*(.72-1.30*(s-.55))-.43
  tree(X,Y,u(2.7,5.8)*(.52 if i==18 else 1),pick(['pine','oak','pine']),z-.28)
# A stone screen frames the concealed turn in the entry path.
for x,y,r,h in [(.1,-58,4.14,8.5),(3.7,-57.54,3.62,6.14),(2.4,-61,2.05,5.11),(-2.45,-59.73,1.72,4.89),(-10.5,-59,3.62,6.6),(-13.23,-55.09,4.46,7.34),(-20,-54.17,3.11,5.3),(13.33,-56,3.38,6.36),(17.4,-54,2.85,4.29)]:
 crag(x,y,R,r,h)
 tree(x+.4,y-.19,u(2.43,4.7),'pine',R+h*.79)
rock(-6.26,-58,R+4.19,4.12,2.55,'Cliff')
box('Boulder',-3.03,-62.2,R,.94,.5,2.28)
with at(-3.03,-62.49,R+.4):
 for j,ch in enumerate('處幽通徑曲'):plaque(ch,0,.04,.36*j,.26)
# Paired shore plantings, little rock ledges, reed silhouettes and lotus beds.
for x,y in [(-33,-8),(-21,-13),(-16,-19),(-10,-24),(5,-25),(14,-27),(25,-16),(36,-15),(48,-5),(45,14),(40,21),(28,28),(14,30),(-15,27),(-33,21),(-8,-43),(9,-43),(-10,-31),(9,-31),(-23,-32),(24,-32),(-58,-19),(-59,-33),(-72,-11),(74,-21),(72,-43)]:
 if not water.contains(Point(x,y)):tree(x,y,u(4.47,7.15),'willow')
for x,y in [(-33,3),(-28,-9),(-18,-14),(-7,-20),(7,-18),(14,-10),(33,-9),(40,1),(39,12),(30,11),(25,22),(9,27),(-15,19),(-26,16),(-72,-18),(-67,-31),(67,-24),(65,-38),(-9,-38),(10,-37),(-45,30),(32,-47),(-56,-42)]:
 for j in range(32):
  X=x+u(-4.5,4.5);Y=y+u(-2.29,2.29)
  if water.contains(Point(X,Y)) and not islet.contains(Point(X,Y)):lotus(X,Y)
for x,y in [(-26,-11),(-35,-4),(-17,21),(13,29),(43,-8),(35,25),(-6,-42),(6,-42),(-72,-29),(72,-34),(-63,-39),(-45,-41),(59,-26),(32,-42),(17,-14)]:
 for i in range(13):
  X=x+u(-1.82,1.82);Y=y+u(-.95,.95)
  if water.contains(Point(X,Y)):rock(X,Y,-.11,u(.42,1.31),u(.43,1.62))
  for k in range(5):
   t=u(0,6);r=u(.23,.94)
   tri(pick(['Leaf','Stem','Bamboo']), (X-.072,Y,.03),(X+.072,Y,.03),(X+r*cos(t),Y+r*sin(t),u(.65,1.57)))
report('hills')
# Secondary garden structures and a grove of peach blossom in the southwest.
pavilion(-63,-52,R,3.57,8,'桃花塢')
walkbridge([(-58,-56),(-54,-59),(-39,-59),(-34,-56)],2.14,1.12,'Red',True)
pavilion(41,-57,R,3.1,6,'牡丹亭')
wallpath([(-68,-43),(-54,-50),(-45,-51)],1.93,gate=0,windows=True)
wallpath([(16,-49),(25,-59),(33,-59)],1.91,gate=0,windows=True)
walkbridge([(74,-14),(78,-19),(78,-31)],2.,1.12,'Beams',True)
walkbridge([(-87,12),(-87,27),(-78,35)],1.88,1.09,'Beams',True)
# Stone paving with individual treads. Discard tiles in water, over bridges and stairs.
for road_seg in [ [(-40,-39),(-40,-33),(-40,-27)],[(42,-43),(42,-30)],[(0,-70),(-.4,-66),(-5,-61),(-6,-57),(-3,-51),(0,-47)],[(0,-30),(0,-27)],[(0,33),(0,41)],[(-47,38),(-49,40),(-51,43),(-50,46),(-47,48)],[(67,47),(67,55)],[(68,-9),(68,0)],[(54,18),(54,26)], [(-69,10),(-69,18)]]:
 line=LineString(curve(road_seg))
 for i in range(int(line.length/.59)):
  a=line.interpolate(i*.59);b=line.interpolate(i*.59+.49)
  if water.distance(a)<.33:continue
  with at(a.x,a.y,R+.061,atan2(b.y-a.y,b.x-a.x)):box(pick(['Snow','Cream','Paving']),.26,0,0,.51,u(1.10,1.42),.039)
# Round lotus tables and individual drum stools.
def table(x,y):
 turn('Stone',x,y,R+.06,[(.38,0),(.25,.12),(.17,.55),(.60,.70),(.72,.72),(.72,.81)],9)
 for i in range(4):
  t=i*tau/4
  turn('Stone',x+1.16*cos(t),y+1.16*sin(t),R+.06,[(.23,0),(.31,.24),(.25,.47),(.31,.5)],6)
for a in [(-44,-30),(46,-32),(72,-3),(-63,-46),(59,25),(-10,-49),(29,32),(61,18)]:table(*a)
# Exclusion footprints preserve open courts and directed sightlines.
avoid=[(-54,-38,-26,-17),(26,-42,58,-17),(-63,37,-31,60),(-82,9,-55,29),(52,-11,83,14),(-56,-10,-37,7),(41,19,65,37),(54,46,80,68),(-33,17,-15,36),(-27,32,27,62),(-14,-80,14,-64),(-16,-63,18,-52),(-70,-57,-58,-47),(35,-62,46,-53),(-2,-46,3,-26)]
occupied=unary_union([rect(*a) for a in avoid]+[road.buffer(.67),water.buffer(.45)]+[Point(X,Y).buffer(min(W,D)*.62) for X,Y,W,D,H in hills])
openland=Polygon(perimeter).buffer(-2.45).difference(occupied)
S.prepare(openland)
used=[]
for x,y,r,N,kinds in [(-48,-54,20,41,['peach','apricot','peach']),(-72,-38,12,17,['oak','plum','peach']),(54,-53,19,28,['apricot','oak','peach']),(25,-47,14,16,['peach','willow']),(-70,32,15,20,['apricot','oak']),(-10,29,8,8,['gold','oak']),(45,42,15,18,['plum','pine']),(72,39,13,11,['pine','plum']),(54,15,11,12,['plane','gold']),(0,0,115,384,['pine','oak','oak','plane','oak','oak','oak','gold','peach','apricot','oak','oak'])]:
 n=0
 for i in range(N*21):
  if n==N or len(used)>459:break
  X=x+u(-r,r);Y=y+u(-r,r)
  if not openland.contains(Point(X,Y)) or any((X-v)**2+(Y-w)**2<9.6 for v,w in used):continue
  kind=pick(kinds)
  h=u(3.52,7.8) if kind in ('pine','oak','plane') else u(3.17,5.81)
  tree(X,Y,h,kind)
  used.append((X,Y));n+=1
  if u(0,1)<.41:rock(X+u(-1.2,1.2),Y+u(-1.2,1.2),R,u(.55,1.23),u(.75,1.87))
report('trees')
# Low flower borders, powder-coloured gravel, banks of azaleas.
for X,Y in used:
 if u(0,1)<.72:
  for j in range(4):
   x,y=X+u(-1.9,1.96),Y+u(-1.85,1.83)
   if water.contains(Point(x,y)):continue
   blob(pick(['Leaf','Bamboo','Green','Forest','Tea','Jade','Jade','Lime']),x,y,R+.38,u(.63,1.42),u(.65,1.4),u(.48,.97),4)
for x,y in [(-33,-27),(-43,-35),(-45,-32),(51,-30),(35,-32),(-52,-4),(-50,-4),(-42,-4),(58,25),(61,27),(71,55),(63,56),(-74,-37),(47,-52),(46,-54),(-47,-56),(57,13),(18,31),(39,29),(72,25),(-35,42),(-59,43),(-16,-47),(13,-45),(12,-51),(-38,-13),(24,-27)]:
 for i in range(17):
  X=x+u(-1.57,1.57);Y=y+u(-.85,.85)
  if water.contains(Point(X,Y)):continue
  blob(pick(['Green','Bamboo','Jade']),X,Y,R+.36,.64,.57,.48,4)
  if i%2:blob(pick(['Blush','Rose','Pear','Honey']),X,Y,R+u(.72,.99),.34,.29,.29,4)
# Night promenade lights
for i,(X,Y) in enumerate([(-6,-68),(6,-68),(-4,-45),(4,-45),(-4,-29),(4,-29),(-27,-18),(27,-19),(-43,-40),(-37,-40),(39,-43),(45,-43),(-50,37),(-44,37),(64,45),(70,45),(65,-12),(71,-12),(-56,4),(53,16),(-59,31),(-74,-44),(-17,34),(17,34),(-4,33),(4,33),(-76,4),(77,-42),(48,-9),(29,-54),(-8,-52),(8,-52)]):
 box('Stone',X,Y,R,.6,.6,.44)
 pole('Beams',X,Y,R+.43,2.7,.086)
 tube('Beams',(X-.53,Y,R+3.01),(X+.52,Y,R+3.01),.075,n=4)
 lantern(X+.4*(-1)**i,Y,R+3.07,.93)
# Additional brushwork on flowering trees. A twig ends in a fan of petals.
for x,y,h,kind,z in blossoms:
 col={'peach':['Pink','Blush','Rose'],'plum':['Redbud','Pink','Rose'],'apricot':['Blush','Pink','Pear'],'plane':['Lime','Leaf','Tea'],'oak':['Forest','Olivine','Green'],'gold':['Lime','Honey','Wheat']}[kind]
 heavy=kind in ('peach','plum','apricot')
 for k in range(9 if heavy else 3):
  t=k*2.4+sin(x+y);r=u(.20,.34)*h
  X=x+r*cos(t);Y=y+r*sin(t);Z=z+h*u(.56,.84)
  if heavy and k%2==0:tube('Bark',(x+.10*h*cos(t),y+.10*h*sin(t),Z-.45),(X,Y,Z-.09),.033,.018,3)
  for i in range(3):
   a=i*2.09;k0=.059*h if heavy else .081*h
   P=(X+k0*cos(a),Y+k0*sin(a),Z+u(-.04,.18))
   tri(pick(col),(X,Y,Z-.09),P,(X+.81*k0*cos(a+.96),Y+.81*k0*sin(a+.96),Z+k0*.72))
  if heavy:
   t=u(0,6);r=u(.68,2.9);v=u(.052,.13)
   px=x+r*cos(t);py=y+r*sin(t)
   if not water.contains(Point(px,py)):tri(pick(col),(px-v,py,R+.076),(px+v,py,R+.076),(px,py+v*1.6,R+.081))
# Cut-stone terraces, pine ledges and rock outcrops around the two moon-viewing rooms
for x,y,z,r,h in [(-32,25,2.07,2.83,5.14),(-18,26,1.7,2.45,5.38),(-21,25,3.14,1.91,4.56),(-27,25.7,4.92,1.75,3.82),(-23.21,25.34,4.74,1.91,3.86),(-15.91,26.21,1.3,1.91,3.45)]:
 crag(x,y,z,r,h)
 for i in range(4):blob(pick(['Dark','Green','Moss']),x+u(-.45,.45),y-.52,z+h*.82,.94,.71,.45,5)
for x,y,w,d,h in hills:
 for k in range(3):
  t=(k-1)*.76-pi/2
  X=x+cos(t)*.67*w;Y=y+sin(t)*.69*d
  Z=R+h*.32
  rock(X,Y,Z,min(w,d)*.23,h*.5)
  for i in range(5):blob(pick(['Fir','Forest','Green','Moss']),X+u(-1.3,1.3),Y+u(-.84,.84),Z+u(.07,.31)*h,1.41,1.16,.92,5)
# Viewing pier for the short spur north of Qin Fang. Preserve the centre of the lake.
box('Stone',0,-23.61,.46,10,5.78,.45)
for x in (-4.77,-1.58,1.58,4.77):box('Border',x,-20.92,-.31,.45,.45,.87)
rail((-4.83,-20.88),(4.83,-20.88),.91,'Snow')
for x in (-4.83,4.83):rail((x,-20.88),(x,-24.48),.91,'Snow')
table(0,-22.68)
# Window sill accents and an interlocked set of pavers on the entry terrace.
for x,y,z,w in [(-40,-23,R,13.1),(42,-24.8,R,15.8),(68,5,R,17.24),(67,60.2,R,13.12),(54,30.8,R,12.8),(-47,53,R,17.8)]:
 for i in (-1,1):
  X=x+i*w*.37;Y=y-5.38
  pole('Stone',X,Y,z+.038,.367,.35,7)
  turn('Teal',X,Y,z+.4,[(.24,0),(.31,.11),(.4,.43),(.23,.62),(.30,.71)],7)
  for j in range(5):
   a=j*1.25;P=(X+.42*cos(a),Y+.42*sin(a),z+u(1.37,1.72))
   tube('Stem',(X,Y,z+1),P,.024,n=3)
   blob(pick(['Pear','Pink','Rose','Lime']),*P,.19,.19,.13,4)
for i in range(13):
 for j in range(2):
  x=(i-6)*1.32;y=-79.37+j*.55
  box('Paving' if (i+j)%3 else 'Cream',x,y,R+.052,1.29,.53,.035)
# Verandah ridge tiles, eave corbels and lanterns on the arcades
for x,y,z,s in [(21,42,3.41,.77),(-21,42,3.41,.77),(15.7,35.51,3.76,.81),(-15.7,35.51,3.76,.81),(42,4,3.71,.87),(18.8,-1.9,3.76,.89),(23.94,-9.32,3.71,.84)]:
 lantern(x,y,z,s)
report('final')
assert count() < 450000
for m,(v,f) in M.items():
 assert m in C,m
 assert all(isfinite(c) for p in v for c in p)
print('Materials',len(M),'trees',len(used))
out=ROOT/'src/garden.pickle'
garden_only={m:(C[m],v,f) for m,(v,f) in M.items()}
garden_bytes=pickle.dumps(garden_only,protocol=5)
if not out.exists() or out.read_bytes()!=garden_bytes:
 out.write_bytes(garden_bytes)
# Keep the garden and the two mansions as separate layers in one Blender scene.
M.clear()
import manors
manors.make(globals())
report('Manors')
for m,(v,f) in M.items():
 assert m in C,m
 assert all(isfinite(c) for p in v for c in p)
with (ROOT/'src/manors.pickle').open('wb') as stream:
 pickle.dump({m:(C[m],v,f) for m,(v,f) in M.items()},stream,protocol=5)

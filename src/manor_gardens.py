"""Fragments of the two older household gardens. Coordinates in metres east/north.

Chapter 3 describes the compact house, wings, verandahs and scattered stones at
Jia She's. Chapter 5 supplies the flowering plums and family tea in the Ning
garden. Chapter 16 mentions both gardens as sources of material for the larger
park. These corners intentionally evoke their earlier use; the footprints,
paths and water edge are interpretative. Perimeter walls belong to the manors.
"""
from math import atan2, cos, hypot, pi, sin, tau
from random import Random


def gardens(g):
    """Add the two garden precincts. Make no changes to garden.py's random stream."""
    at, mesh, q, tri, box, tube, turn, shape, sides = (
        g[k] for k in ('at','mesh','q','tri','box','tube','turn','shape','sides'))
    patch, creek = g['patch'], g['creek']
    R = g['R']
    rng = Random(31605)
    u, pick = rng.uniform, rng.choice

    def slab(m, x, y, z, w, d):
        q(m,(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),
          (x+w/2,y+d/2,z),(x-w/2,y+d/2,z))

    def road(points,w=1.12):
        p = creek(points,w/2).simplify(.065)
        shape('Border',p,R+.027)
        shape('Sand',p.buffer(-.088,quad_segs=1).simplify(.041),R+.041)

    def stepping(x,lo,n,d=.68):
        for i in range(n):
            with at(x+u(-.09,.09),lo+i*d,R+.063,u(-.045,.045)):
                slab(pick(['Cream','Snow','Stone']),0,0,0,u(1.02,1.26),d*.83)

    def tuft(m,x,y,z,r,b,h,n=5):
        # Five-sided folded crowns with a shifted apex keep large clusters cheap.
        a=u(0,tau)
        ring=[(x+r*cos(a+i*tau/n)*u(.78,1.18),y+b*sin(a+i*tau/n)*u(.82,1.15),
               z+u(-.23,.28)*h) for i in range(n)]
        mesh(m,ring+[(x+r*.13,y+b*.1,z+h),(x-r*.14,y,z-h*.75)],
             [(i,(i+1)%n,n) for i in range(n)]+[((i+1)%n,i,n+1) for i in range(n)])

    def stones(x,y,r,h,z=R):
        # Slanted limestone, narrow at the waist. Small ledges carry moss.
        a=u(0,6.)
        layers=[]
        for j,(size,height,dx) in enumerate(((.73,-.105,0),(.9,.24,0),
                                               (.58,.55,.09),(.86,.74,.15),(.42,.94,.20))):
            pts=[]
            for k in range(6):
                t=k*tau/6+a+j*.143
                pts.append((x+r*(size*cos(t)*u(.72,1.32)+dx),y+r*.78*size*sin(t),
                            z+h*(height+u(-.055,.05))))
            layers.append(pts)
        g['rings'](pick(['Cliff','Lichen','Rock']),layers)
        for i in range(3):
            t=a+i*2.05
            tuft(pick(['Shale','Boulder','Rock']),x+.72*r*cos(t),y+.52*r*sin(t),
                 z+.18*h,r*.46,r*.45,h*u(.21,.46))
        tuft('Moss',x+r*.18,y,z+.935*h,.35*r,.31*r,h*.079)

    def bamboo(x,y,n=7):
        for i in range(n):
            a=x+u(-.95,.95); b=y+u(-.85,.85)
            h=u(3.1,6.35); dx=u(-.54,.54); dy=u(-.51,.51)
            tube('Stem',(a,b,R),(a+dx,b+dy,R+h),.061,.033,n=3)
            for j in range(4):
                k=.44+j*.17
                A=(a+k*dx,b+k*dy,R+h*k)
                t=2.4*j+i*.62
                B=(A[0]+.41*cos(t),A[1]+.41*sin(t),A[2]+.32)
                tri('Stem',A,(A[0]+.049,A[1]+.006,A[2]+.19),B)
                for side in (-1,0,1):
                    p=t+side*.81
                    tri(pick(['Jade','Bamboo','Leaf']),B,
                        (B[0]+.3*cos(p)-.14*sin(p),B[1]+.3*sin(p)+.14*cos(p),B[2]+.09),
                        (B[0]+.84*cos(p),B[1]+.84*sin(p),B[2]+u(-.3,.23)))

    def tree(x,y,h,kind='pine'):
        pine=kind=='pine'
        colors={'pine':['Fir','Pine','Dark'],'red':['Rose','Redbud','Carmine'],
                'pink':['Pink','Rose','Blush'],'white':['Pear','Blush','Pear'],
                'laurel':['Green','Forest','Tea']}[kind]
        phi=u(0,tau)
        joint=(x+.10*h*cos(phi),y+.10*h*sin(phi),R+.37*h)
        tube('Bark',(x,y,R),joint,.039*h,.026*h,n=5)
        tube('Bark',joint,(x,y,R+.88*h),.029*h,.011*h,n=4)
        for j in range(4):
            t=phi+j*2.4; k=(.59+j*.10)
            r=h*(.213 if j<3 else .044)
            dx,dy=r*cos(t),r*sin(t)
            tip=(x+dx,y+dy,R+k*h)
            tube('Bark',(x+.06*h*cos(phi),y+.06*h*sin(phi),R+h*(k-.19)),tip,
                 .017*h,.008*h,n=4)
            a=h*(.267-.013*j if pine else .204)
            tuft(pick(colors),*tip,a,a*.93,a*(.34 if pine else .66),6)
            if not pine:
                for i in range(2):
                    b=t+i*2.1-.97
                    tuft(pick(colors),tip[0]+.69*a*cos(b),tip[1]+.69*a*sin(b),
                         tip[2]+u(.03,.5)*a,.51*a,.50*a,.39*a,4)
        if kind in ('white','red','pink'):
            for j in range(15):
                a=u(0,tau);r=u(.25,h*.43)
                X=x+r*cos(a);Y=y+r*sin(a)
                tri(pick(colors),(X-.054,Y,R+.074),(X+.084,Y-.044,R+.076),(X,Y+.12,R+.078))

    def lamp(x,y,z,s=.86):
        tube('Gold',(x,y,z-.3*s),(x,y,z),.025,n=3)
        turn('Lantern',x,y,z,[(.119*s,-.91*s),(.286*s,-.73*s),(.286*s,-.43*s),(.13*s,-.26*s)],6)
        tube('Gold',(x,y,z-1.14*s),(x,y,z-.88*s),.058,.035,n=4)

    def scroll_roof(w,d,h):
        # A shallow hipped roof with lifted corners, tile courses and a curled ridge.
        a=w*.5; b=d*.5; ridge=max(.56,a-b*.72)
        for sign in (0,1):
            with at(0,0,0,pi*sign):
                for end in (False, True):
                    n=round((d if end else w)/.61)
                    def vertex(k,j):
                        t=2*k/n-1
                        f=j/3
                        x=a*(1-f)+ridge*f
                        y=b*(1-f)
                        z=h*(.37*f+.63*f*f)+.57*abs(t)**4*(1-f)**3
                        return (x if end else x*t,y*t if end else -y,z)
                    for k in range(n):
                        for j in range(3):
                            m='TileB' if k%3==1 else 'Tile'
                            v1,v2=vertex(k,j),vertex(k+1,j)
                            c=vertex(k+1,j+1);e=vertex(k,j+1)
                            if end and j==2:tri(m,v1,v2,c)
                            else:q(m,v1,v2,c,e)
                        p,r=vertex(k,0),vertex(k+1,0)
                        q('Ink',(*p[:2],p[2]-.17),(*r[:2],r[2]-.17),r,p)
                        tri('Beams',(*r[:2],r[2]-.17),(*p[:2],p[2]-.17),(0,0,-.24))
                    if not end:
                        for k,s in ((0,-1),(n,1)):
                            for j in range(3):
                                tube('Crest',vertex(k,j),vertex(k,j+1),.083,n=4)
                            tip=vertex(k,0)
                            tube('Crest',tip,(tip[0]+s*.18,tip[1]-.15,tip[2]+.23),.11,.069,n=4)
                tube('Crest',(ridge,0,h+.03),(ridge+.31,0,h+.39),.17,.055,n=4)
        box('Crest',0,0,h-.035,ridge*2,.25,.21)

    def house():
        with at(-17,-116,R):
            box('Border',0,0,.015,12.45,6.11,.32)
            box('Stone',0,0,.335,12.71,6.28,.13)
            for i in range(3):box('Snow',0,-3.32-i*.31,.05,3.15,.32,.316-.098*i)
            box('White',0,0,.465,10.85,4.98,3.31)
            for i in range(4):
                front=i==0
                w,d=((10.85,4.98) if not i%2 else (4.98,10.85))
                n=3 if i%2==0 else 2
                with at(0,0,0,i*pi/2):
                    box('Beams',0,-d/2-.52,3.536,w+1.34,.19,.33)
                    for j in range(n+1):
                        x=(w+1.04)*(j/n-.5)
                        if j in (0,n) and i%2:continue
                        box('Beams',x,-d/2-.52,.465,.206,.206,3.25)
                        box('Brick',x,-d/2-.52,.465,.349,.349,.182)
                        if front:
                            box('Timber',x,-d/2-.52,3.35,.416,.311,.211)
                            box('Beams',x,-d/2-.52,3.47,.684,.332,.15)
                    for j in range(n):
                        x=w*((j+.5)/n-.5);width=w/n-.4
                        lo=.46 if front and j==1 else 1.09
                        box('Beams',x,-d/2-.03,lo,width,.128,3.43-lo)
                        a=x-width/2+.12;b=x+width/2-.12;h=1.19
                        def pane(m,X0,X1,Z0,Z1,Y):
                            q(m,(X0,Y,Z0),(X1,Y,Z0),(X1,Y,Z1),(X0,Y,Z1))
                        pane('Window',a,b,h,3.31,-d/2-.107)
                        for k in range(1,6 if front else 4):
                            X=a+(b-a)*k/(6 if front else 4)
                            pane('Beams',X-.031,X+.031,h,3.31,-d/2-.123)
                        for z in ((1.54,2.23,2.96) if front else (2.23,)):
                            pane('Beams',a,b,z-.033,z+.033,-d/2-.127)
                        if front:
                            for k in range(3):
                                mid=a+(b-a)*(k+.5)/3;step=(b-a)/6
                                for s in (-1,1):
                                    for t in (-1,1):
                                        pane0=2.23+t*.68
                                        Y=-d/2-.14
                                        q('Beams',(mid,Y,pane0),(mid+s*step,Y,2.23),
                                          (mid+s*step,Y,2.295),(mid,Y,pane0+.065))
            for s in (-1,1):lamp(4.82*s,-3.03,3.587)
            with at(0,0,4.006):scroll_roof(13.74,7.41,2.32)

    def gallery(a,b,width=1.51,h=2.51):
        length=hypot(b[0]-a[0],b[1]-a[1]); n=max(2,round(length/2.62))
        with at(*a,R,atan2(b[1]-a[1],b[0]-a[0])):
            box('Stone',length/2,0,.031,length+.39,width+.38,.204)
            for s in (-1,1):
                for i in range(n+1):box('Beams',i*length/n,s*width*.50,.23,.144,.144,h-.15)
                box('Red',length/2,s*width*.50,h-.15,length,.18,.20)
                box('Ink',length/2,s*width*.81,h-.06,length+.52,.14,.15)
                for j in range(2):
                    y0=s*width*.41*j;y1=s*width*.41*(j+1)
                    z0,z1=(h+.71,h+.29,h+.09)[j:j+2]
                    pts=[(-.25,y0,z0),(length+.25,y0,z0),(length+.25,y1,z1),(-.25,y1,z1)]
                    q('Tile' if j==0 else 'TileB',*(pts if s>0 else pts[::-1]))
            box('Crest',length/2,0,h+.665,length+.62,.14,.146)
            for X in (-.22,length+.22):
                tri('Brick',(X,-width*.8,h),(X,width*.8,h),(X,0,h+.686))

    def kiosk(x,y,z,r,red=False):
        with at(x,y,z):
            n=6 if red else 4
            wood='Red' if red else 'Beams'
            turn('Border',0,0,0,[(r+.49,0),(r+.49,.24)],n)
            turn('Stone',0,0,.24,[(r+.52,0),(r+.52,.13)],n)
            for i in range(n):
                with at(0,0,0,i*tau/n):
                    a=r*sin(pi/n);b=r*cos(pi/n)
                    box(wood,a,-b,.37,.18,.18,2.73)
                    box('Stone',a,-b,.37,.35,.35,.19)
                    box(wood,0,-b,2.934,2*a+.22,.21,.199)
                    if i not in (0,n//2):
                        for h in (.56,1.08):box(wood,0,-b,h,2*a,.105,.097)
                        for k in (-1,0,1):box(wood,k*a*.5,-b,.57,.086,.082,.51)
                    if i%2==0:lamp(a,-b,3.044,.71)
                    def eave(k,j):
                        t=k/3;f=j/4
                        return ((r+1.02)*sin(pi/n)*t*(1-f),
                                -(r+1.02)*cos(pi/n)*(1-f),
                                3.124+.59*t**4*(1-f)**3+2.23*(.26*f+.74*f*f))
                    for k in range(-3,3):
                        for j in range(4):
                            p,d,c,b=eave(k,j),eave(k+1,j),eave(k+1,j+1),eave(k,j+1)
                            if j==3:tri('Tile',p,d,c)
                            else:q('Tile' if k%2==0 else 'TileB',p,d,c,b)
                        p,d=eave(k,0),eave(k+1,0)
                        q(wood,(*p[:2],p[2]-.147),(*d[:2],d[2]-.147),d,p)
                        tri('Beams',(*d[:2],d[2]-.147),(*p[:2],p[2]-.147),(0,0,2.965))
                    for j in range(4):tube('Crest',eave(3,j),eave(3,j+1),.081,n=4)
                    tip=eave(3,0)
                    tube('Gold',tip,(tip[0]+.11,tip[1]-.13,tip[2]+.27),.085,.041,n=4)
            turn('Gold',0,0,5.29,[(.21,0),(.131,.13),(.18,.28),(.023,.50)],7)
            if red:
                # A small stone table set for tea.
                turn('Stone',0,0,.37,[(.32,0),(.19,.12),(.18,.53),(.65,.63),(.65,.75)],8)
                for k in (-1,1):
                    turn('Paving',1.14*k,0,.37,[(.27,0),(.31,.21),(.261,.42)],6)
                    turn('Snow',.331*k,0,1.12,[(.063,0),(.094,.134)],6)
                turn('Teal',0,.18,1.12,[(.105,0),(.141,.136),(.069,.203)],7)

    # Western garden enclosed by the Rong house. Keep the route from the south clear.
    slab('Paving',-17,-120.93,R+.044,15.23,14.03)
    slab('Stone',-17,-120.91,R+.052,14.87,13.71)
    road([(-17,-131.66),(-17,-129),(-17,-120.1)],1.85)
    stepping(-17,-132.03,18)
    road([(-17,-127.21),(-23,-127.4),(-26.4,-124.84),(-26.48,-115.3),
          (-25,-108),(-21,-103),(-21,-98.09)],1.52)
    road([(-16,-127.84),(-10.83,-127),(-8.8,-118.4),(-10.32,-111.45),
          (-14,-107.1),(-13,-101.3),(-11,-97.35),(-14,-94.08),(-21,-97.63)])
    road([(-21,-103.2),(-18.62,-105.77),(-13.96,-106.74)])
    house()
    # A smaller west wing, with the opposite verandah open to the bamboo court.
    with at(-25.8,-122.46,R,pi/2):
        box('Stone',0,0,.03,7.4,4.19,.25)
        box('White',0,.26,.279,6.46,3.04,2.61)
        for k in range(4):
            box('Beams',2.18*(k-1.5),-1.82,.277,.15,.15,2.62)
        box('Beams',0,-1.82,2.731,6.75,.17,.19)
        box('Ink',0,0,2.898,7.16,3.92,.118)
        for k in (-1,0,1):
            x=k*2.14
            box('Beams',x,-1.29,.72 if k else .28,1.93,.12,1.72 if k else 2.16)
            q('Window',(x-.842,-1.37,.91),(x+.842,-1.37,.91),
              (x+.842,-1.37,2.35),(x-.842,-1.37,2.35))
            for j in (-.42,0,.42):
                q('Beams',(x+j-.029,-1.385,.91),(x+j+.029,-1.385,.91),
                  (x+j+.029,-1.385,2.35),(x+j-.029,-1.385,2.35))
            q('Beams',(x-.85,-1.389,1.57),(x+.85,-1.389,1.57),
              (x+.85,-1.389,1.64),(x-.85,-1.389,1.64))
        with at(0,0,3.08):scroll_roof(8.03,4.92,1.44)
    gallery((-25.7,-118.36),(-25.7,-115.47))
    gallery((-8.27,-126.84),(-8.27,-116.79))
    kiosk(-21,-98,R,2.74)
    for x,y,r,h in [(-22.7,-124.5,1.14,2.12),(-11.48,-124.83,.93,1.42),
                    (-18.12,-107.17,1.61,3.36),(-23.32,-108.82,1.66,2.91),
                    (-14.57,-100.4,1.96,4.33),(-16.54,-99.02,1.02,2.23),
                    (-24.47,-93.7,1.58,2.98),(-25.96,-101.37,1.59,3.99)]:
        stones(x,y,r,h)
    for x,y in [(-27.09,-110.38),(-26.96,-96.8),(-10.31,-93.05),(-12.18,-104.33),
                (-15.07,-92.41),(-18.26,-111.04),(-10.3,-111.09),(-24.63,-130.13)]:
        bamboo(x,y,6)
    for x,y,h,k in [(-20.8,-129.32,4.12,'laurel'),(-12,-129.46,4.28,'pine'),
                    (-21.54,-122.35,4.32,'pine'),(-10.29,-122.84,3.79,'laurel'),
                    (-24.44,-106.05,5.76,'pine'),(-14.44,-101.6,4.54,'pine'),
                    (-9.35,-100.46,6.92,'pine'),(-26.3,-91.6,4.34,'laurel'),
                    (-20.71,-91.58,4.5,'pine'),(-11.62,-108.32,3.96,'pine')]:
        tree(x,y,h,k)
    # The Ning court. A pale approach, flowering plums and a pavilion over a raised pond.
    road([(78,-131.66),(78,-125.24),(76,-119.21),(78.48,-114.62),(77,-110.82)],1.62)
    stepping(78,-132.06,11)
    road([(76,-119.42),(71,-119.01),(69.13,-115),(68.7,-104),(70.72,-98.38),
          (75,-94.34),(82.23,-93.72),(86.34,-98.29),(87.63,-110),(85.64,-115.3),
          (82.09,-121),(78,-125.83)],1.4)
    road([(81,-98.54),(81.12,-93.61)],1.64)
    road([(78.44,-114.53),(83,-113.71),(86.45,-114.16)])
    p=patch([(70.94,-105.97),(73.78,-110.19),(79.67,-110.68),(84.41,-108.52),
             (85.6,-103.4),(83.5,-98.21),(80.25,-97.53),(76.69,-99.55),
             (72.1,-99.09),(71.92,-102.13)]).simplify(.147)
    # A stone curb makes the waterline independent of the continuous manor floor.
    outer=p.buffer(.49,quad_segs=2).simplify(.09)
    sides('Brick',outer,R+.01,R+.31)
    sides('Border',p,R+.045,R+.31)
    shape('Bank',outer.difference(p),R+.31)
    shape('Water',p,R+.136)
    kiosk(81,-99,R+.29,2.78,True)
    # Narrow bridge with a dogleg. The last section reaches the pavilion's southern bay.
    bridge=[(77,-111.74),(77,-106.75),(81,-106.75),(81,-101.61)]
    for ix,(a,b) in enumerate(zip(bridge,bridge[1:])):
        length=hypot(b[0]-a[0],b[1]-a[1])
        with at(*a,R+.571,atan2(b[1]-a[1],b[0]-a[0])):
            box('Timber',length/2,0,-.23,length+1.56,1.58,.209+.005*ix)
            for i in range(1,round(length/.43)):
                slab('Beams',i*.43,0,.008,.034,1.57)
            for s in (-1,1):
                y=s*.756
                # Offset the corners to keep the opening free of cross rails.
                off0=(.76 if s==-1 else -.76) if ix==1 else (.76 if ix==2 and s==1 else (-.76 if ix==2 else 0))
                off1=length+((-.76 if s==-1 else .76) if ix==0 else ((-.76 if s==1 else .76) if ix==1 else 0))
                for j in range(4):
                    x=off0+(off1-off0)*j/3
                    box('Red',x,y,-.55,.116,.116,1.41)
                    box('Gold',x,y,.84,.16,.16,.09)
                for h in (.163,.756):box('Red',(off0+off1)/2,y,h,off1-off0,.097,.092)
    for i in range(3):box('Stone',77,-112.67-.32*i,R+.06,1.87,.32,.466-i*.153)
    gallery((69.18,-118.44),(69.18,-104.54))
    for x,y,r,h in [(71.26,-111.31,1.27,2.19),(73.4,-98.34,1.55,2.82),
                    (85.18,-108.62,1.32,2.13),(85.05,-105.54,.94,1.51),
                    (87.81,-94.18,1.21,2.1),(73.57,-122.27,.91,1.45),
                    (83.06,-125.79,1.24,1.79)]:
        stones(x,y,r,h)
    for i,(x,y) in enumerate([(72,-129.44),(75,-126.9),(71.37,-124.22),(68.9,-127.09),
                              (81.94,-129.56),(85,-128.17),(87.09,-124.36),(81.13,-123.26),
                              (73.37,-116.41),(82.84,-117.12),(85.93,-120.34),(76.63,-115.0),
                              (73.17,-112.77),(87.57,-113.56),(87.63,-103.93),(86.3,-95.45),
                              (81.52,-91.6),(77,-92.04),(72.57,-94.7),(68.54,-96.08)]):
        tree(x,y,u(3.53,5.93),('red','pink','white','red','pink')[i%5])
    for X,Y in [(74.16,-103.12),(73.82,-107.34),(82.89,-108.24),(83.55,-103.24)]:
        for j in range(8):
            x=X+u(-1.13,1.13);y=Y+u(-.87,.87)
            r=u(.12,.33)
            pts=[(x+r*cos(tau*i/6),y+r*sin(tau*i/6),R+.183) for i in range(6)]
            mesh(pick(['Stem','Bamboo','Leaf']),pts,[(0,1,2,3,4,5)])
    # Small lanterns along the winding path. Their square cap and shaft use the
    # same materials as the main garden, including the night-light window layer.
    for x,y in [(-19.26,-127.3),(-14.74,-127.3),
                (74.71,-114.17),(79.92,-114.28)]:
        turn('Stone',x,y,R,[(.47,0),(.38,.17),(.195,.27),(.13,1.),(.42,1.13)],5)
        box('Window',x,y,R+1.13,.42,.42,.49)
        turn('Tile',x,y,R+1.60,[(.67,0),(.62,.094),(.145,.29),(.05,.51)],5)
    for x,y in [(-25.94,-105.63),(-17,-100.44),(-12.15,-128.75),(-14.43,-110.65),
                (75.44,-127.52),(72.53,-115.62),(85.74,-120.85),(73.69,-97.08)]:
        for k in range(3):
            tuft(pick(['Green','Lime','Bamboo','Leaf']),x+u(-.62,.62),y+u(-.49,.49),
                 R+.40,.73,.67,.58,4)

"""荣宁二府 · 与大观园相接的宅第。

第三回：西角门、垂花门、向南大厅、五间正房、贾赦旧园。
第十六回：小巷隔府，荣府东院与宁府会芳园相接以造省亲别院。
第五十三回：正堂前数重仪门，西侧另院置贾氏宗祠，黑栅、石甬、松柏、鼎彝。
比例根据大观园地台推拟，建筑轮廓、屋顶规制、院落进深和花木为示意。
"""
from math import pi,cos,sin,atan2,hypot,tau
import random
import shishi

def make(g):
    def take(*keys): return [g[k] for k in keys]
    at,mesh,q,tri,box,tube,pole,rings,turn,circle,shape,sides = take('at','mesh','q','tri','box','tube','pole','rings','turn','circle','shape','sides')
    raw_tree,blob,wall,plaque,stairs,lantern,roof,rail,report,board,rect,R = take('raw_tree','blob','wall','plaque','stairs','lantern','roof','rail','report','board','rect','R')
    random.seed(165303)
    u=random.uniform
    pick=random.choice
    # Resolve the paving outlines once. Layers of coplanar quads shimmer at distant views.
    surfaces={}
    def flat(m,x,y,w,d,z):
        surfaces.setdefault((z,m),[]).append(rect(x-w/2,y-d/2,x+w/2,y+d/2))
    def finish_surface():
        S=g['S']
        ground=extension(-.15)
        for (z,m),parts in sorted(surfaces.items(),reverse=True):
            poly=S.union_all(parts)
            exposed=ground.intersection(poly)
            if exposed.area>.00001:
                for region in S.get_parts(exposed):
                    if region.geom_type=='Polygon':shape(m,region,R)
            ground=ground.difference(poly)
        shape('Turf',ground,R)

    def panel(m,x,y,z,w,h):
        q(m,(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h))
    def garden(x,y,w,d,m='Moss'):
        flat('Border',x,y,w+.31,d+.31,R+.028)
        flat(m,x,y,w,d,R+.032)
    def paving(x,y,w,d,m='Paving',n=0):
        flat('Border',x,y,w+.34,d+.34,R+.037)
        flat(m,x,y,w,d,R+.043)
        for i in range(n):
            flat('Border',x,y+(i+.5-n*.5)*d/n,w,.024,R+.048)
        if n:
            for s in (-1,1):flat('Stone',x+s*(w/2-.18),y,.235,d,R+.049)
    def canopy(w,d,h,m='Tile',crown='Crest',fancy=0):
        # Curved hips, lifted eaves and relief ridge tiles. Smaller roofs share the same section.
        a=w/2;b=d/2;r=max(.57,a-.71*b)
        for k in (0,1):
            with at(0,0,0,pi*k):
                for end in (False,True):
                    def p(t,j):
                        x,y=(a*(1-j)+r*j,b*t*(1-j)) if end else ((a*(1-j)+r*j)*t,-b*(1-j))
                        return (x,y,h*(j*.36+j*j*.64)+min(h*.31,.88)*(abs(t)**4)*(1-j)**3)
                    n=max(4,round((d if end else w)/(1.35 if not fancy else .72)))
                    n+=n%2
                    for i in range(n):
                        t=-1+i*2/n;v=t+2/n
                        tile=m if i%3 else ('Glaze' if m=='Teal' else 'TileB')
                        a1=p(t,0);a2=p(v,0);b1=p(t,.48);b2=p(v,.48)
                        def lower(a,v=.176):return (*a[:2],a[2]-v)
                        q(tile,a1,a2,b2,b1)
                        if end:tri(tile,b1,b2,p(v,1))
                        else:q(tile,b1,b2,p(v,1),p(t,1))
                        q('Ink',lower(a1),lower(a2),a2,a1)
                        q('Beams',lower(a2),lower(a1),(.52*a1[0],.52*a1[1],-.25),(.52*a2[0],.52*a2[1],-.25))
                        if fancy:
                            q(crown,lower(a1,.063),lower(a2,.063),a2,a1)
                            if i%2:
                                for a0,b0 in [(a1,b1),(b1,p(t,1))]:tube(crown,a0,b0,.045,n=3)
                for sign in [-1,1]:
                    def hip(j):return(sign*(a*(1-j)+r*j),-b*(1-j),h*(.36*j+.64*j*j)+min(h*.31,.88)*(1-j)**3)
                    pts=[hip(j) for j in (0,.25,.5,.75,1)]
                    for f,t in zip(pts,pts[1:]):tube(crown,f,t,.105,n=4)
                    x,y,z=pts[0];tube(crown,pts[0],(x+.162*sign,y-.181,z+.277),.132,.052,n=4)
                    if fancy:
                        for x,y,z in pts[:3]:tube('Gold' if m=='Teal' else crown,(x,y,z+.05),(x+.093*sign,y-.09,z+.312),.113,.066,n=4)
                        pole('Gold',pts[0][0],pts[0][1],pts[0][2]-.445,.278,.066,5)
                tube(crown,(r,0,h+.05),(r+.288,0,h+.521),.197,.097,5,True)
                if fancy:tube(crown,(r+.288,0,h+.521),(r+.127,0,h+.619),.095,.061,5,True)
        box(crown,0,0,h-.047,r*2+.12,.283,.268)
        box('Ink',0,0,-.291,w*.75,d*.72,.128)
    def light(x,y,z,s=1):
        turn('Lantern',x,y,z,[(.122*s,-.807*s),(.287*s,-.61*s),(.284*s,-.293*s),(.12*s,-.16*s)],5)
        tube('Gold',(x,y,z-.993*s),(x,y,z),.043*s,n=3)
    def column(x,y,h,m,rich=0):
        tube(m,(x,y,.07),(x,y,h),.161 if rich else .111,n=6 if rich else 5)
        box('Stone',x,y,.01,.429 if rich else .328,.429 if rich else .328,.268 if rich else .166)
        if rich:
            box(m,x,y,h-.758,.54,.474,.238)
            box('Gold',x,y,h-.537,.778,.588,.163)
            box('Teal',x,y,h-.383,1.034,.494,.179)
            for s in [-1,1]:tube(m,(x,y,h-.751),(x+.61*s,y,h-.364),.129,.093,n=4)
    def lattice(x,y,z,w,h,m='Red',type=0):
        # Painted muntins, ruyi diamonds and recessed panel doors.
        panel(m,x,y,z,w,h)
        if type<0:
            for s in (-1,1):
                panel('Doors',x+s*w*.234,y-.013,z+.108,w*.407,h-.213)
                panel('Gold',x+.123*s,y-.04,z+h*.49,.055,.212)
                if type==-2:
                    X=x+s*w*.23;W=w*.383
                    for t,H in [(.113,.261),(.448,.464)]:
                        panel('Beams',X,y-.025,z+t*h,W,H*h)
                        panel('Red',X,y-.045,z+t*h+.058,W-.108,H*h-.117)
                    panel('Window',X,y-.064,z+.471*h,W-.192,.409*h)
                    for j in range(1,6):panel(m,X+(W-.179)*(j/6-.5),y-.084,z+.464*h,.05,h*.429)
                    for j in range(1,4):panel(m,X,y-.091,z+h*(.464+j*.104),W-.167,.051)
                    for offset in [.162,.324]:panel('Gold',X,y-.062,z+h*offset,W*.761,.022)
                    for k in [-1,1]:
                        panel('Gold',X+k*W*.38,y-.062,z+.162*h,.025,h*.169)
                        for j in [-1,1]:
                            q('Timber',(X,y-.062,z+h*.245+j*.202),(X+k*.227,y-.062,z+h*.245),(X+k*.227,y-.062,z+h*.245+.041),(X,y-.062,z+h*.245+j*.202+.041))
                    panel('Gold',x+s*.123,y-.069,z+h*.387,.116,.237)
                    tube('Timber',(x+s*.123,y-.069,z+h*.431),(x+s*.123,y-.163,z+h*.431),.048,n=5,cap=True)

            return
        b=z+.17*h;H=h*.74;W=w-.207
        panel('Window',x,y-.014,b,W,H)
        v=6 if type else 4
        for j in range(1,v):panel(m,x+W*(j/v-.5),y-.032,b,.057,H)
        for j in ((.22,.52,.8) if type else (.5,)):panel(m,x,y-.035,b+j*H,W,.059)
        if type:
            for j in range(3):
                xx=x+W*(j-1)/3;zz=b+H*.515
                for s in [-1,1]:
                    for t in [-1,1]:
                        f=xx+s*W/6;g0=zz+t*H*.233
                        q(m,(f,y-.04,zz),(xx,y-.04,g0),(xx,y-.04,g0+.048),(f,y-.04,zz+.048))
    def hall(x,y,w,d,h=3.28,name='',a=0,n=5,rich=0,verm=False,green=False,open=False,base=.38):
        wood='Red' if verm else 'Beams'
        with at(x,y,R,a):
            box('Border',0,0,0,w+1.79,d+1.94,base-.11)
            box('Stone',0,0,base-.11,w+2.16,d+2.28,.11)
            stairs(0,-d*.5-1.136,0,min(w*.37,5.17),base,4 if rich else 2,.34)
            if not open:box('White',0,0,base,w,d,h)
            else:
                for s in [-1,1]:
                    box('White',s*(w*.306),0,base,w*.389,d,h)
                    box(wood,s*w*.107,0,base,.146,d+.07,h)
            for side in range(4):
                L,F=(w,d) if side%2==0 else (d,w)
                count=n if side%2==0 else 2
                with at(0,0,base,side*pi/2):
                    box(wood,0,-F/2-.515,h-.349,L+1.36,.284,.349)
                    box(wood,0,-F/2,.117,L+.149,.15,.259)
                    if rich:box('Gold',0,-F/2-.67,h-.227,L+1.476,.086,.05)
                    for j in range(count):
                        xx=L*((j+.5)/count-.5)
                        if side%2==0 and j==count//2 and open:continue
                        lattice(xx,-F/2-.024,.393,L/count-.32,h*.832-.385,wood,(-2 if rich and side==0 else -1) if j==count//2 and side%2==0 else (1 if rich and side==0 else 0))
                    if side%2==0:
                        for j in range(count+1):column((L+1.13)*(j/count-.5),-F/2-.545,h,wood,rich and side==0)
                        if side==0:
                            for s in [-1,1]:
                                (lantern if rich else light)(s*(L+1.03)*.379,-F/2-.813,h-.319,1.13 if rich else .806)
                            if name:plaque(name,0,-F/2-.946,h-.719,.853 if w>15 else .63)
                            if rich:
                                for k in [-1,1]:
                                    for i in [1,2]:
                                        xx=k*(w+1.11)*(i/5)
                                        panel('Teal',xx,-F/2-.713,h-.556,w/5-.336,.305)
                                        for j in range(5):
                                            rx=xx+(j-2)*w*.033
                                            for ts in [1,-1]:
                                                for ss in [1,-1]:
                                                    q('Gold',(rx,-F/2-.726,h-.404+.125*ts),(rx+ss*.244,-F/2-.726,h-.404),(rx+ss*.244,-F/2-.726,h-.376),(rx,-F/2-.726,h-.376+.125*ts))
                                    if not name:
                                        lantern(k*(L+1.03)*.139,-F/2-.898,h-.412,.93)
                                if not name:
                                    box('Teal',0,-F/2-.719,h-.621,2.783,.162,.497)
                                    panel('Gold',0,-F/2-.804,h-.605,2.707,.457)
                                    panel('Night',0,-F/2-.819,h-.578,2.64,.407)
                                    for i in range(7):
                                        X=(i-3)*.357
                                        for t in [-1,1]:
                                            for u0 in [-1,1]:
                                                q('Gold',(X,-F/2-.849,h-.407+.152*t),(X+.164*u0,-F/2-.849,h-.407),(X+.164*u0,-F/2-.849,h-.368),(X,-F/2-.849,h-.368+.152*t))
                    elif rich:
                        column(0,-F/2-.54,h,wood)
            with at(0,0,base+h+.21):
                canopy(w+3.45,d+3.45,.52+d*.314,'Teal' if green else 'Tile','Gold' if green else 'Crest',rich)
    def wing(x,y,w,d=4.33,a=0,n=5,verm=False,h=2.92):
        m='Red' if verm else 'Beams'
        with at(x,y,R,a):
            box('Stone',0,0,0,w+1.24,d+1.44,.26)
            box('White',0,0,.22,w,d,h)
            for k in [0,1]:
                with at(0,0,.24,k*pi):
                    for j in range(n):
                        xx=w*((j+.5)/n-.5)
                        lattice(xx,-d/2-.03,.4,w/n-.233,h-.823,m,-1 if j==n//2 else 0)
                    if k==0:
                        for j in range(n+1):
                            xx=(w+.81)*(j/n-.5)
                            tube(m,(xx,-d/2-.465,.0),(xx,-d/2-.465,h),.117,n=4)
                        for s in [-1,1]:light(s*w*.365,-d/2-.628,h-.227,.721)
                    box(m,0,-d/2-.425,h-.245,w+1.063,.201,.218)
            with at(0,0,h+.404):canopy(w+2.24,d+2.47,d*.318)
    def corridor(a,b,w=2.15,m='Red',h=2.8):
        x,y=a;X,Y=b;length=hypot(X-x,Y-y)
        n=max(2,round(length/3.09))
        with at((X+x)/2,(Y+y)/2,R,atan2(Y-y,X-x)):
            box('Stone',0,0,0,length+.205,w+.09,.219)
            box('Crest',0,0,h+.824,length+.43,.19,.136)
            for k in [-1,1]:
                for j in range(n+1):
                    v=length*(j/n-.5)
                    tube(m,(v,k*w*.426,.21),(v,k*w*.426,h),.102,n=4)
                    if k<0 and j%3==1:light(v,k*w*.526,h-.11,.74)
                box(m,0,k*w*.436,h-.189,length+.151,.183,.266)
                box('Ink',0,k*(w*.5+.397),h-.011,length+.476,.173,.186)
                for j in range(n*2):
                    x0=(length+.49)*(j/(n*2)-.5);x1=x0+(length+.49)/(n*2)
                    for r,t,z0,z1 in [(0,.5,h+.85,h+.42),(.5,1,h+.42,h+.131)]:
                        u,v=r*k*(w*.5+.418),t*k*(w*.5+.418)
                        pts=[(x0,u,z0),(x1,u,z0),(x1,v,z1),(x0,v,z1)]
                        q('Tile' if j%3 else 'TileB',*(pts if k==1 else pts[::-1]))
            for t in [-1,1]:
                x=t*(length/2+.245)
                tri('Ink',(x,0,h+.85),(x,-w*.5-.418,h+.131),(x,w*.5+.418,h+.131))

    def folio(x,y,h=3.9,a=2.99,m='Doors',studs=False):
        box(m,x,y,0,a,.258,h)
        box('Beams',x,y-.127,.031,.058,.09,h)
        for k in [-1,1]:
            xx=x+k*a*.25
            panel('Red' if m=='Doors' else 'Ink',xx,y-.135,.16,a*.456,h-.32)
            if studs:
                for i in range(5):
                    for j in range(7):
                        X=xx+(i-2)*a*.092;Z=h*(.127+.123*j)
                        if abs(X-x)<.538 and abs(Z-h*.47)<.42:continue
                        pts=[(X+.063*cos(t*pi/3),y-.143,Z+.063*sin(t*pi/3)) for t in range(6)]
                        mesh('Gold',pts+[(X,y-.194,Z)],[(i,(i+1)%6,6) for i in range(6)])
            X=x+k*.312;Z=h*.476
            for i in range(8):
                def p(t,x,y,z,r):return (x+r*sin(t*pi/4),y,z+r*cos(t*pi/4))
                tri('Gold',(X,y-.15,Z),p(i+1,X,y-.15,Z,.206),p(i,X,y-.15,Z,.206))
                tube('Gold',p(i,X,y-.235,Z-.161,.149),p(i+1,X,y-.235,Z-.161,.149),.024,n=3)
            tube('Timber',(X,y-.143,Z),(X,y-.269,Z),.092,.056,n=6,cap=True)
    def portal(x,name):
        with at(x,-179,R):
            box('Border',0,0,0,16.4,7.31,.567);box('Stone',0,0,.56,16.77,7.63,.148)
            stairs(0,-3.8,0,10.46,.708,6,.387)
            for s in [-1,1]:
                tube('Snow',(s*5.32,-6.08,.115),(s*5.32,-3.71,.772),.234,n=4,cap=True)
                box('Red',s*6.81,0,.7,2.118,.617,5.16)
                box('Doors',s*7.69,0,.7,.428,5.48,5.16)
            with at(0,0,.709):
                for t in [-1,0,1]:
                    folio(3.822*t,0,4.168,3.809,'Doors',True)
                    box('Teal',3.822*t,0,4.161,3.841,.32,.82)
                    for i in range(3):
                        xx=3.822*t+(i-1)*1.043
                        for z0 in [4.276,4.792]:panel('Gold',xx,-.171,z0,.949,.047)
                        for j in [-1,1]:
                            panel('Gold',xx+j*.468,-.171,4.28,.042,.547)
                            for s in [-1,1]:
                                q('Gold',(xx,-.173,4.55+j*.186),(xx+s*.301,-.173,4.557),(xx+s*.301,-.173,4.587),(xx,-.173,4.58+j*.186))
                for s in [-1,1]:
                    for j in [-5.733,-1.911,1.911,5.733]:
                        column(j,s*2.735,5.243,'Red',1)
                        pole('Gold',j,s*2.735,.229,.129,.195,8)
                    for j in [-7.696,7.696]:column(j,s*2.735,5.243,'Red')
                    box('Red',0,s*2.735,4.939,15.666,.41,.411)
                    box('Gold',0,s*2.947,5.011,15.763,.073,.066)
                    box('Teal',0,s*2.961,5.089,15.778,.101,.181)
                    for k in [-1,1]:
                        lantern(4.728*k,3.136*s,4.951,1.401)
                        lantern(6.729*k,3.136*s,4.951,1.177)
                plaque(name,0,-3.143,4.396,1.035)
                with at(0,0,5.541):roof(18.733,8.84,3.16,'Tile',True,'Crest')
            # Ridge guards, ear tiles and gold bosses on the gate's painted beam.
            for s in [-1,1]:
                for j in range(3):
                    xx=s*(4.768+j*1.29)
                    for v in [-1,1]:
                        for t in [-1,1]:
                            q('Gold',(xx,-3.035,5.826+.124*t),(xx+v*.557,-3.035,5.826),(xx+v*.557,-3.035,5.872),(xx,-3.035,5.872+.124*t))
                for t in [-1,1]:
                    # Raised dragon-mouth silhouettes on either end of the ridge.
                    x0=5.919*s
                    if t<0:
                        tube('Slate',(x0,0,9.492),(x0+.359*s,0,10.149),.296,.176,n=6,cap=True)
                        tube('Crest',(x0+.362*s,0,10.116),(x0+.141*s,0,10.537),.177,.103,6,True)
                        tube('Crest',(x0+.129*s,0,10.532),(x0-.213*s,0,10.481),.102,.054,6,True)
                        tube('Slate',(x0-.157*s,0,9.61),(x0-.627*s,0,9.683),.23,.152,6,True)
                    tube('Gold',(x0-.11*s,.203*t,9.781),(x0-.11*s,.279*t,9.781),.077,.055,6,True)
                    for l in [.062,.155,.246]:
                        X=s*(9.366-3.447*l);Y=t*4.42*(1-l);Z=6.25+3.16*(.4*l+.6*l*l)+1.14*(1-l)**3
                        tube('Slate',(X,Y,Z+.136),(X+.217*s,Y+.162*t,Z+.324),.144,.112,5,True)
                        tube('Crest',(X+.174*s,Y+.194*t,Z+.293),(X+.219*s,Y+.267*t,Z+.503),.106,.059,5,True)
                box('Brick',s*9.24,0,0,2.821,.69,4.07)
                box('Slate',s*9.24,0,4.064,2.978,.97,.206)
                for t in [8.694,10.184]:
                    box('Stone',s*t,0,0,.371,.802,4.078)
                box('Cream',s*9.45,-.355,1.309,1.107,.01,1.777)
        shishi.pair(g,x,-185.6,z=R,spacing=12.638,scale=1.)
    def innergate(x,y,w=8.29,d=3.06,h=3.386,m='Red',rich=False,name='',n=3,fancy=False):
        with at(x,y,R):
            box('Stone',0,0,0,w+.754,d+.89,.247)
            stairs(0,-d*.5-.441,0,min(w*.43,4.383),.248,2,.355)
            for k in [-1,1]:
                box('White',k*w*.444,0,.226,w*.134,d*.717,h)
                for j in range(n+1):
                    u0=(j/n-.5)*w
                    column(u0,k*d*.486,h+.233,m,rich and k==-1)
                box(m,0,k*d*.49,h-.084,w+.173,.236,.307)
                if rich:box('Gold',0,k*(d*.49+.137),h-.03,w+.217,.063,.052)
            for j in range(n):
                if j==n//2:continue
                xx=w*((j+.5)/n-.5)
                box(m,xx,0,.24,w/n,.199,h)
                if rich:lattice(xx,-.117,.536,w/n-.265,h-.563,m,1)
            for k in [-1,1]:(lantern if rich else light)(k*w*.332,-d/2-.281,h-.056,1.078 if rich else .829)
            if name:plaque(name,0,-d/2-.35,h-.328,.718)
            with at(0,0,h+.427):
                canopy(w+1.94,d+1.879,d*.428+.413,'Tile','Crest',rich)
            if fancy:
                for k in [-1,1]:
                    X=k*(w*.227);Y=-d/2-.719
                    pole('Scarlet',X,Y,h-.981,1.234,.10,6)
                    turn('Gold',X,Y,h-1.186,[(.032,0),(.19,.219),(.152,.391),(.212,.48)],7)
                    box('Teal',X,Y,h-.151,.69,.417,.151)
                box('Red',0,-d/2-.676,h-.067,w*.633,.294,.268)
    def pathwall(x1,x2,y,entries=(),h=2.58,m='White'):
        cur=x1
        for xx,w in list(entries)+[(x2,0)]:
            if xx-w/2>cur+.06:wall((cur,y),(xx-w/2,y),h,False,m)
            cur=xx+w/2
    def divider(x,y1,y2,openings=(),h=2.42):
        with at(x,0,0,pi/2):pathwall(y1,y2,0,openings,h)
    # Abut the existing rounded base, retaining its bevel, bands and top elevation.
    outline=rect(-91,-200,91,-76).buffer(6,quad_segs=8).union(board)
    def extension(shrink):
        return outline.buffer(shrink).difference(board.buffer(shrink)).intersection(rect(-99,-207,99,-75.99))
    for n,z,b,m in [(-.7,-3.68,-3.24,'Base'),(-.18,-3.24,-3.10,'Band'),(0,-3.10,-1.13,'Base'),(.01,-1.13,-.94,'Band'),(0,-.94,.20,'Base'),(-.16,.2,R,'Edge')]:
        sides(m,extension(n),z,b)
    shape('Base',extension(-.7),-3.68)
    shape('Base',extension(-.18).difference(extension(-.7)),-3.24)

    # Gate forecourts, public street and the lane shared by both estates.
    flat('Sand',0,-193.3,191.62,21.075,R+.01)
    flat('Border',0,-195.24,192.61,9.929,R+.019)
    flat('Paving',0,-195.24,192.62,9.519,R+.022)
    for k in [-1,1]:
        flat('Stone',0,-195.24+k*4.319,192.53,.449,R+.024)
        flat('Brick',0,-195.24+k*5.14,192.53,.172,R+.024)
        flat('Border',0,-195.24+k*2.004,192.53,.081,R+.024)
        for j in range(86):
            x=(j-42.5)*2.217
            flat(pick(['Stone','Cream','Paving']),x,-195.24+3.698*k,2.178,.521,R+.024)
    for j in range(64):flat('Border',(j-31.5)*2.969,-195.24,.039,7.816,R+.026)
    paving(0,-136.399,5.29,109.404,'Stone',42)
    q('Stone',(-2.645,-81.86,R+.03),(2.645,-81.86,R+.03),(2.645,-80.45,R+.03),(-2.645,-80.45,R+.03))
    for s in (-1,1):
        x=48*s
        flat('Bank',x,-133,89.91,94.128,R+.012)
        divider(93*s,-179,-86,(),3.07)
        divider(s*3.29,-179,-86,[(-158,3.1),(-91.307,3.98)],3.07)
        v=(3.29,93) if s>0 else (-93,-3.29)
        pathwall(*v,-86,[(s*46.,4.13)])
        for i in range(6):
            xx=4.44*s;y=-171.39+i*14.345
            if i!=1:raw_tree(xx,y,u(3.25,4.63),'oak')
    for x,sign,name in [(-46,-1,'敕造荣国府'),(49,1,'敕造宁国府')]:
        paving(x,-184.892,26.424,11.347,'Stone')
        paving(x,-132.84,4.783,95.336,'Stone',54)
        portal(x,name)
        ends=(3.29,93) if sign>0 else (-93,-3.29)
        ent=[(x-15,4.94),(x,21.18),(x+15,4.94)]
        if sign<0:ent.append((-17,6.333))
        pathwall(*ends,-179,ent,3.667,'Brick')
        for k in [-1,1]:
            innergate(x+k*15,-179,4.93,2.306,3.21,'Beams',False,n=1)
            paving(x+k*15,-176.132,2.911,28.928,'Stone',19)
            for j in [22.6,31.5]:
                if sign<0 and k>0:continue
                raw_tree(x+k*j,-183.217,u(5.12,6.7),'plane')
            for j in [10.49,18.076]:
                a=x+k*j
                if sign==-1 and k==-1 and j>17:continue
                box('Stone',a,-185.07,R,.579,.579,.456)
                pole('Red',a,-185.07,R+.34,3.47,.114)
                box('Beams',a,-185.07,R+3.81,1.322,.145,.141)
                for t in (-1,1):light(a+t*.562,-185.07,R+3.829,1.183)
    report('Street gates and foundations')

    def divider_gate(x,y1,y2,gate_at,h=2.56):
        divider(x,y1,y2,[(gate_at,4.444)],h)
        with at(x,gate_at,0,pi/2):innergate(0,0,4.45,1.869,2.867,'Beams',n=1)
    def planter(x,y,m):
        turn('Stone',x,y,R+.049,[(.486,0),(.48,.139),(.327,.273),(.64,.622)],6)
        turn('Teal',x,y,R+.664,[(.612,0),(.651,.124),(.452,.266)],7)
        for i in range(6):
            a=i*tau/6;h=R+u(1.084,1.519);t=(x+.431*cos(a),y+.431*sin(a),h)
            tube('Stem',(x,y,R+.711),t,.034,n=3)
            blob(pick([m,'Blush','Pear']),*t,.197,.182,.19,4)
    def instrument(x,y):
        # A bronze ritual cauldron with feet and tall handles.
        turn('Snow',x,y,R+.036,[(.819,0),(.819,.214),(.662,.36)],8)
        for k in [-1,1]:
            for j in [-1,1]:tube('Pine',(x+k*.355,y+j*.289,R+.363),(x+k*.304,y+j*.25,R+.883),.101,.119,n=6)
            X=x+.498*k
            for j in [-1,1]:pole('Teal',X,y+j*.186,R+1.378,.446,.061)
            tube('Teal',(X,y-.186,R+1.828),(X,y+.186,R+1.828),.059,n=5)
        turn('Pine',x,y,R+.715,[(.307,0),(.552,.21),(.633,.542),(.589,.689),(.672,.735),(.671,.816)],10)
        for h in (1.13,1.26,1.481):pole('Gold',x,y,R+h,.041,.649,10)
        pole('Night',x,y,R+1.535,.017,.594,10)
    def row_lamps(x,y1,y2,w,n,m='Red'):
        for k in [-1,1]:
            xx=x+w/2*k
            for i in range(n):
                y=y1+(y2-y1)*i/max(1,n-1)
                box('Snow',xx,y,R+.023,.452,.452,.359)
                pole(m,xx,y,R+.361,2.462,.083,5)
                box(m,xx,y,R+2.812,.877,.109,.129)
                light(xx-k*.367,y,R+2.861,.831)
    # 荣国府 · 角门至贾母院为折行，正路贯穿向南大厅和内仪门。
    pathwall(-92.85,-62,-134,[(-77,8.23)])
    divider(-62.6,-173,-86,[(-159,4.951),(-137.72,4.93),(-94.1,4.2)])
    divider(-30.2,-174,-86,[(-158.38,4.),(-137.46,3.72),(-92.,3.28)])
    pathwall(-30.2,-3.22,-133,[(-17,6.477)])
    innergate(-17,-133,6.49,2.69,2.879,'Beams')
    innergate(-17,-179,6.35,3.244,3.823,'Night')
    for s in [-1,1]:
        box('Night',-17+s*1.391,-178.93,R+.224,.301,2.79,3.531)
        box('Gold',-17+s*1.391,-180.349,R+1.95,.148,.116,.219)
    paving(-17,-155.391,3.038,45.871,'Stone',42)
    for y in [-164.015,-148.809]:
        pathwall(-30.18,-3.41,y,[(-17,5.296)])
        innergate(-17,y,5.361,2.158,2.811,'Beams')
    for x in [-25.44,-8.839]:
        wing(x,-155.292,8.811,3.93,pi/2 if x<-17 else -pi/2,n=3)
        for y in [-171,-141]:garden(x,y,6.98,8.98,'Grass');raw_tree(x,y,u(5.67,7.41),'plane')
    paving(-77.129,-137.13,3.179,65.11,'Stone',54)
    paving(-69.348,-162.436,15.758,3.458,'Stone')
    paving(-70.824,-137.975,16.786,2.68,'Stone')
    innergate(-77,-134,8.32,3.497,3.709,'Red',True,fancy=True)
    for k in [-1,1]:
        corridor((-77+4.32*k,-133.16),(-77+10.686*k,-133.16),1.947,'Beams')
        corridor((-77+10.686*k,-133.16),(-77+10.686*k,-126.013),2.297,'Beams')
        corridor((-77+10.686*k,-126.013),(-77+4.693*k,-126.013),2.169,'Beams')
        wing(-77+k*10.856,-117.588,11.087,3.808,-k*pi/2,n=3,verm=True)
        garden(-77+k*5.551,-120.764,4.712,5.724,'Grass')
        raw_tree(-77+k*5.655,-121.414,5.239,'peach' if k>0 else 'apricot')
        planter(-77+k*4.736,-112.183,'Rose')
    # An open passage and painted screen are set back from the flowering gate.
    wing(-77,-125.989,7.334,2.697,n=3,h=2.525)
    box('Gold',-77,-128.09,R+.331,5.231,.16,2.488)
    box('Pine',-77,-128.184,R+.386,5.059,.11,2.363)
    for j in range(5):
        xx=-77+(j-2)*1.014
        panel('Gold',xx-.47,-128.248,R+.454,.043,2.216)
        tri('Teal',(xx-.431,-128.26,R+.682),(xx+.427,-128.26,R+.682),(xx+.1,-128.26,R+u(1.49,2.456)))
    hall(-77,-106,15.831,7.493,4.115,'',n=5,rich=1,verm=True,base=.634)
    wing(-76.051,-91.742,18.736,4.679,pi,5,True)
    corridor((-63.124,-94.282),(-54.68,-94.282),2.239,'Beams')
    wing(-86.73,-151.341,18.451,4.086,pi/2,5,False)
    wing(-76.614,-172.877,14.699,4.021,pi,5,False)
    garden(-69.091,-150.42,8.78,17.16)
    garden(-84.339,-144.039,5.65,10.349)
    for x,y in [(-67.39,-144.531),(-69.471,-152.612),(-83.967,-140.517),(-71.831,-157.42),(-87.208,-168.56)]:raw_tree(x,y,u(4.859,6.91),'oak')
    report('Rong west and east courts')
    # Central axis of the Rong residence.
    pathwall(-62.55,-30.1,-164.741,[(-46,9.418)])
    innergate(-46,-164.741,9.559,3.491,3.714,'Red',False)
    pathwall(-62.55,-30.1,-130.577,[(-46,10.316)])
    innergate(-46,-130.577,10.349,3.574,3.569,'Red')
    hall(-46,-145,18.213,8.143,4.887,'',n=5,rich=1,verm=True,open=True,base=.747)
    hall(-46,-105,18.711,8.421,5.347,'荣禧堂',n=5,rich=1,verm=True,green=True,base=.894)
    for k in [-1,1]:
        wing(-46+k*12.405,-119.491,13.461,4.511,-k*pi/2,5,True,3.386)
        corridor((-46+12.915*k,-158.358),(-46+12.915*k,-138.779),2.392,'Beams')
        corridor((-46+12.915*k,-158.358),(-46+6.108*k,-158.358),1.927,'Beams')
        garden(-46+k*7.269,-155.477,4.938,5.177,'Grass')
        raw_tree(-46+k*7.274,-155.561,u(4.98,5.97),'plane')
        planter(-46+k*4.137,-111.314,'Redbud')
        garden(-46+k*6.634,-122.926,4.419,6.791,'Grass')
        raw_tree(-46+k*6.81,-124.508,5.216,'oak')
        wing(-46+k*12.779,-104.747,4.522,5.884,n=3,verm=True,h=3.212)
    paving(-46,-114.085,14.9,5.139,'Stone')
    row_lamps(-46,-173,-169,8.95,2)
    row_lamps(-46,-126,-118.416,7.274,3)
    wing(-48.018,-91.035,16.687,4.239,pi,5)
    for x in [-56.369,-34.586]:
        for y in [-169.6,-135.656,-95.84]:raw_tree(x,y,u(4.51,5.694),'oak')
    report('Rong central axis')

    # 宁府中轴 · 多重门厅、朱红高照、连廊、正堂。
    divider(33.758,-172.761,-86,[(-156.19,4.732),(-136.78,4.81),(-103.57,4.069)])
    divider(64.763,-173.315,-86,[(-158.925,4.933),(-135.868,3.918),(-95.722,3.83)])
    pathwall(33.71,64.79,-165,[(49,9.52)])
    innergate(49,-165,9.664,3.619,3.677,'Red',True)
    hall(49,-149,17.446,7.283,4.347,n=5,rich=True,verm=True,open=True,base=.687)
    hall(49,-136.454,12.939,4.847,3.959,n=5,rich=False,verm=True,open=True,base=.609)
    hall(49,-126.282,15.464,4.592,4.056,n=5,rich=False,verm=True,open=True,base=.506)
    pathwall(33.71,64.79,-118.,[(49,10.314)])
    innergate(49,-118.,10.465,2.606,3.537,'Red',True)
    hall(49,-100,18.324,8.146,5.245,n=5,rich=True,verm=True,open=False,base=.813)
    for s in [-1,1]:
        # Curved lateral returns and covered galleries along the main route.
        corridor((49+s*12.274,-157.133),(49+s*12.274,-124.441),2.229)
        corridor((49+s*12.274,-157.133),(49+s*6.703,-157.133),1.938)
        corridor((49+s*12.274,-124.441),(49+s*8.718,-124.441),2.046)
        corridor((49+s*6.013,-114.841),(49+s*11.812,-114.841),1.787)
        corridor((49+s*10.628,-102.905),(49+s*12.042,-102.905),2.046)
        wing(49+s*11.453,-109.686,7.189,4.166,-s*pi/2,3,True,3.259)
        wing(49+s*11.998,-96.221,4.61,5.291,n=3,verm=False,h=3.414)
        garden(49+s*7.51,-159.838,4.78,3.884)
        raw_tree(49+s*7.463,-160.354,5.463,'pine')
        for y in [-139.383,-131.647]:
            raw_tree(49+s*9.463,y,5.677,'oak')
        for y in [-170.5,-121.,-89.992]:
            raw_tree(49+s*10.41,y,5.245,'plane')
        planter(49+s*4.066,-106.333,'Redbud')
        instrument(49+s*5.885,-111.045)
    paving(49,-108.535,15.995,5.167,'Paving')
    row_lamps(49,-172.774,-169.,8.719,2)
    row_lamps(49,-161.719,-155.489,7.139,3)
    row_lamps(49,-143.941,-140.561,7.471,2)
    row_lamps(49,-133.667,-129.68,7.061,2)
    row_lamps(49,-114.87,-109.675,7.151,3)
    report('Ning avenue')
    # 西院黑油栅与贾氏宗祠，五间门、白石甬道、松柏、铜鼎和抱厦。
    pathwall(3.29,33.794,-139.,[(19,16.663)])
    innergate(19,-139.,16.743,3.849,4.118,'Beams',True,'贾氏宗祠',5)
    for s in [-1,1]:
        for i in range(24):
            x=19+s*(2.167+i*.503)
            box('Night',x,-143.739,R,.139,.164,1.906)
            tube('Night',(x,-143.739,R+1.902),(x,-143.739,R+2.104),.103,.011,n=4)
        for h in [.416,1.552]:
            box('Night',19+s*7.938,-143.739,R+h,11.83,.156,.144)
        for i in range(4):
            x=19+s*(2.006+i*3.93)
            box('Night',x,-143.739,R,.283,.279,2.197)
            pole('Gold',x,-143.739,R+2.174,.128,.197,6)
        garden(19+s*8.346,-125.322,8.969,19.515)
        for i in range(4):
            raw_tree(19+s*(6.589 if i%2==0 else 8.016),-132.463+4.727*i,u(6.83,7.771),'pine')
        for y in [-99.37,-93.341]:
            raw_tree(19+s*8.06,y,u(5.51,7.226),'pine')
        for y in [-127.451,-120.45]:instrument(19+s*3.34,y)
        corridor((19+s*12.036,-110.16),(19+s*12.036,-99.81),2.026,'Beams',3.01)
        for i in range(4):
            x=19+s*11.51;y=-119.433-4.064*i
            turn('Dark',x,y,R,[(.371,0),(.43,1.312),(1.14,1.856),(.839,3.114),(.072,5.353)],6)
    paving(19,-124.233,4.174,34.895,'Snow',32)
    paving(19,-116.714,16.651,5.918,'Stone')
    hall(19,-107.,16.932,8.35,5.778,'慎终追远',n=5,rich=True,verm=False,green=False,base=1.027)
    # The narrower attached veranda leaves the hall's ridge and upper panel legible.
    with at(19,-113.45,R):
        box('Border',0,0,.022,11.27,5.49,.878)
        box('Snow',0,0,.879,11.596,5.814,.148)
        stairs(0,-2.911,0,4.593,1.029,6,.379)
        for s in [-1,1]:
            for i in range(4):column((i-1.5)*3.283,s*1.831,4.136,'Beams',True)
            box('Beams',0,s*1.831,3.816,10.37,.336,.396)
            rail((2.532*s,-2.666),(5.373*s,-2.666),1.028,'Snow',.771,1.728,False)
            rail((5.373*s,-2.666),(5.373*s,1.555),1.028,'Snow',.771,1.728,False)
        plaque('星辉辅弼',0,-2.092,3.704,.719)
        with at(0,0,4.414):canopy(12.076,5.125,1.409,'Tile','Crest',1)
    report('Ancestral court')
    # Separate service courts and the garden plots on the back corners.
    pathwall(64.814,93.,-133.,[(78,7.286)])
    innergate(78,-133.,7.286,2.914,3.121,'Beams')
    pathwall(64.817,92.997,-164.,[(78,6.314)])
    innergate(78,-164.,6.347,2.344,3.074,'Beams')
    paving(78,-151.822,3.299,37.748,'Stone',23)
    paving(71.878,-172.628,13.996,3.094,'Stone')
    paving(19,-152.529,3.68,22.238,'Stone',21)
    paving(26.651,-157.981,14.756,3.158,'Stone')
    wing(18.376,-171.093,19.809,4.828,pi,7,True,3.146)
    wing(77.428,-172.987,15.735,4.051,pi,5,False)
    for k in [-1,1]:
        wing(78+k*9.482,-149.788,17.633,4.612,-k*pi/2,5,False)
        wing(19+k*9.837,-153.446,12.083,3.976,-k*pi/2,5,False)
        garden(19+k*5.307,-151.428,2.273,8.417,'Grass')
        for y in [-151.318,-161.657]:
            raw_tree(19+k*5.768,y,u(4.619,5.915),'oak')
        for y in [-158.411,-151.192,-143.066,-136.981]:
            raw_tree(78+k*4.477,y,u(5.182,6.392),'apricot' if y<-148 else 'plane')
        for x in [9.879,27.246,69.784,85.556]:
            raw_tree(x+k*1.975,-166.756,u(3.92,4.85),'plane')
    report('Auxiliary')
    import manor_gardens
    manor_gardens.gardens(g)
    report('Back gardens')
    # The two north posterns lead into a planted shared walk on either side of the central lane.
    flat('Border',0,-84.03,141.77,2.14,R+.022)
    flat('Sand',0,-84.03,141.61,1.776,R+.028)
    for k in [-1,1]:
        flat('Sand',k*46.,-85.966,2.676,3.162,R+.039)
        for j,xx in enumerate([7.548,13.336,18.935,24.77,30.373,34.942,40.63,46.674,54.384,60.239,66.981,72.354,78.898,84.113,89.482]):
            x=k*xx;y=-78.612+1.612*sin(j*2.232+k)
            kind=pick(['oak','oak','plane','pine','plane'])
            if j in [1,7,8]:kind='apricot'
            raw_tree(x,y,u(4.071,6.612),kind)
            for i in range(2):
                blob(pick(['Forest','Green','Olivine','Tea']),x+u(-1.16,1.16),y+u(-1.07,.37),R+.396,u(.79,1.376),u(.681,1.175),u(.537,1.12),4)
        for x in [5.17,22.215,42.813,63.582]:
            y=-82.507;x*=k
            box('Stone',x,y,R,.531,.531,.417)
            tube('Beams',(x,y,R+.397),(x,y,R+2.769),.081,n=5)
            box('Beams',x,y,R+2.71,.891,.121,.157)
            light(x-k*.368,y,R+2.718,.914)
        for y in [-94.811,-111.371,-135.847,-151.438]:
            x=k*2.91
            box('Red',x,y,R+2.136,.786,.133,.139)
            light(x-k*.331,y,R+2.149,.772)
        for x in [10.537,20.763,73.884,83.673]:
            raw_tree(x*k,-202.304,u(3.982,5.354),'plane')
    for x,y in [(-73.279,-137.478),(-80.792,-137.478),(-63.56,-181.956),(-58.417,-181.956)]:
        planter(x,y,'Redbud')
    finish_surface()

"""South-facing carved guardian lions, emitted straight into garden.mesh.

The east lion plays with a brocade ball, the west lion tends a cub. See
https://m.cflac.org.cn/SrcollNews/201907/t20190724_451186.html
"""
from math import sin, cos, pi, tau


def pair(g, x, y, z=0., spacing=6., scale=1.):
    """Centre between plinths, bottom at z. Each 1.48 x 1.80 x 2.90 m."""
    emit = g['mesh'] if isinstance(g, dict) else g.mesh
    for side in (-1,1):
        def mesh(mat, pts, faces):
            emit(mat, [(x+side*(spacing/2+a*scale), y+b*scale, z+c*scale) for a,b,c in pts],
                 [f if side>0 else tuple(reversed(f)) for f in faces])

        def loft(mat, layers, cap=True):
            n=len(layers[0]); last=n*(len(layers)-1)
            fs=[(a+i,a+(i+1)%n,a+n+(i+1)%n,a+n+i)
                for a in range(0,last,n) for i in range(n)]
            if cap:
                fs += [tuple(reversed(range(n))),tuple(range(last,last+n))]
            mesh(mat,sum(layers,[]),fs)

        def turn(mat, layers, n=8):
            loft(mat,[[(a+r*cos(tau*i/n),b+s*sin(tau*i/n),c)
                       for i in range(n)] for a,b,c,r,s in layers])

        def bulb(mat,a,b,c,r,s,h,n=7,k=3):
            # Low-poly lobes with a single shared point at each pole.
            rings=[[(a+r*cos(tau*i/n)*sin(pi*j/k),b+s*sin(tau*i/n)*sin(pi*j/k),
                     c-h*cos(pi*j/k)) for i in range(n)] for j in range(1,k)]
            p=sum(rings,[]);end=len(p)
            fs=[(j+i,j+(i+1)%n,j+n+(i+1)%n,j+n+i)
                for j in range(0,end-n,n) for i in range(n)]
            fs += [(end,(i+1)%n,i) for i in range(n)]
            fs += [(end+1,end-n+i,end-n+(i+1)%n) for i in range(n)]
            mesh(mat,p+[(a,b,c-h),(a,b,c+h)],fs)

        def flower(a,b,c,r,mat,n=6):
            p=[(a+r*(1 if i%2==0 else .54)*cos(i*pi/n),b,
                c+r*(1 if i%2==0 else .54)*sin(i*pi/n)) for i in range(2*n)]
            mesh(mat,p+[(a,b-.021,c)],[(i,(i+1)%(n*2),n*2) for i in range(2*n)])

        # Stepped xumizuo with chamfered corners and lotus reliefs.
        def tier(h,r):
            t=r+.16; d=.067
            return [(-r+d,-t,h),(r-d,-t,h),(r,-t+d,h),(r,t-d,h),
                    (r-d,t,h),(-r+d,t,h),(-r,t-d,h),(-r,-t+d,h)]
        for mat,prof in [('Paving',[(0,.74),(.09,.74),(.155,.677)]),
                         ('Snow',[(.149,.692),(.19,.692),(.25,.60)]),
                         ('Stone',[(.246,.594),(.568,.594)]),
                         ('Snow',[(.551,.603),(.628,.699),(.663,.699)]),
                         ('Paving',[(.66,.688),(.711,.732)]),
                         ('Snow',[(.711,.733),(.788,.733),(.821,.685)])]:
            loft(mat,[tier(h,r) for h,r in prof])
        for i in range(-2,3):
            flower(.202*i,-.755,.406,.095 if i else .137,'Snow',4)
        # Bent rear haunches, rising breast and wrapped tail.
        turn('Snow',[(0,.20,.824,.388,.39),(0,.227,1.097,.423,.457),
                     (0,.212,1.35,.34,.395),(0,.052,1.552,.368,.414),
                     (0,-.032,1.804,.404,.43),(0,-.103,2.08,.311,.341)],9)
        turn('Stone',[(0,.515,.909,.109,.108),(.314,.657,1.04,.107,.109),
                      (.373,.627,1.231,.084,.103),(.22,.593,1.438,.089,.103),
                      (.068,.544,1.562,.088,.086)],6)
        bulb('Snow',.092,.561,1.596,.144,.105,.196,6)
        for s in (-1,1):
            bulb('Stone',s*.332,.295,1.162,.229,.342,.362,7,4)
            bulb('Snow',s*.404,.064,.926,.153,.259,.109,7,3)
            raised=s==-1
            h=1.29 if raised else .833
            a=s*.287
            turn('Snow',[(a,-.452,h+.075,.145,.162),
                         (a,-.336,h+.223,.122,.142),
                         (a,-.19,1.571,.155,.181),
                         (s*.255,-.122,1.815,.172,.18)],7)
            bulb('Snow',a,-.529,h+.109,.201,.205,.126,7)
            for toe in (-1,0,1):
                bulb('Stone',a+.102*toe,-.684+.025*abs(toe),h+.069,.069,.086,.077,5,3)
        # Bell pendant suspended from the carved collar.
        turn('Paving',[(0,-.056,1.835,.417,.429),(0,-.071,1.928,.417,.432)],10)
        turn('Stone',[(0,-.517,1.524,.104,.082),(0,-.517,1.588,.115,.09),
                      (0,-.512,1.708,.053,.044),(0,-.475,1.827,.042,.048)],7)
        bulb('Border',0,-.534,1.515,.036,.042,.047,5,3)
        # Squared mask, swept brows, lower jaw and fangs.
        turn('Snow',[(0,-.206,1.952,.25,.274),(0,-.226,2.138,.395,.339),
                     (0,-.232,2.432,.425,.344),(0,-.201,2.655,.365,.316),
                     (0,-.16,2.77,.212,.229)],10)
        bulb('Stone',0,-.484,2.051,.302,.181,.121,9)
        bulb('Cliff',0,-.565,2.146,.257,.134,.085,9)
        for s in (-1,1):
            bulb('Stone',s*.426,-.164,2.638,.115,.117,.174,6)
            bulb('Paving',s*.436,-.245,2.648,.062,.045,.101,5,3)
            bulb('Stone',s*.305,-.395,2.272,.139,.118,.139,6)
            bulb('Snow',s*.123,-.562,2.259,.165,.154,.116,8)
            bulb('Paving',s*.194,-.511,2.455,.126,.077,.122,7)
            bulb('White',s*.194,-.563,2.455,.089,.069,.088,7)
            bulb('Shale',s*.184,-.623,2.45,.044,.019,.052,6,3)
            for i in range(3):
                bulb('Snow',s*(.10+i*.093),-.565+i*.043,2.548+.04*i,
                     .083,.066,.059 if i!=2 else .092,5,3)
            turn('White',[(s*.169,-.677,2.092,.009,.009),(s*.185,-.672,2.218,.037,.038)],5)
        bulb('Border',0,-.67,2.357,.138,.087,.072,8)
        for s in (-1,1):
            bulb('Cliff',s*.068,-.74,2.353,.032,.017,.019,5,3)
        # Thirteen frontal curls and smaller curls down the nape.
        for i in range(13):
            t=pi/2+(i-6)*.368
            a=.462*cos(t);c=2.377+.414*sin(t);b=-.306+.039*cos(2*t)
            bulb('Stone',a,b,c,.143,.145,.109,6,3)
            flower(a,b-.114,c,.079,'Snow',5)
        for zc,r,n in [(2.218,.401,5),(2.465,.436,5),(2.666,.346,4)]:
            for i in range(n):
                t=(i+.5)*pi/n
                bulb('Stone',r*cos(t),-.143+r*sin(t),zc,.162,.16,.173,5,2)
        if side>0:
            bulb('Paving',-.291,-.511,1.058,.251,.257,.252,10,6)
            for i in range(8):
                t=i*tau/8
                flower(-.291+.157*cos(t),-.718,1.058+.157*sin(t),.059,'Snow',4)
            flower(-.291,-.769,1.058,.116,'Snow',8)
        else:
            bulb('Stone',-.279,-.421,1.027,.205,.286,.192,8)
            bulb('Snow',-.258,-.639,1.149,.171,.158,.17,8)
            for s in (-1,1):
                bulb('Snow',-.268+.111*s,-.661,.921,.071,.129,.081,5,3)
                bulb('Stone',-.258+.141*s,-.624,1.267,.064,.044,.071,5,3)
                bulb('Shale',-.257+.072*s,-.771,1.17,.025,.021,.026,5,3)
            bulb('Paving',-.258,-.774,1.09,.089,.06,.05,6,3)

extends Control
const ship=preload("res://route.gd").SHIP
const body=preload("res://art/Body.ttf")
const title=preload("res://art/Title.ttf")
const cream=Color("fff8e9")
const soft=Color("e0e9e7")
const gold=Color("f4d290") if ship else Color("f4d6a2")
const ink=Color("081d33") if ship else Color("102f29")
const dark=Color("051424") if ship else Color("071d19")
const panel=Color("0d263bea") if ship else Color("11332ceb")
const subtle=Color("fff8eb35")
var app
var w
var h
var slim
var portrait
var pad
var hover=""
var hits=[]
var top_gradient
var bottom_gradient
func _ready():
    for top in [true,false]:
        var g=Gradient.new()
        var dark0=Color(dark,.0)
        g.colors=PackedColorArray([Color(dark,.73),Color(dark,.34),dark0] if top else [dark0,Color(dark,.67),Color(dark,.98)])
        g.offsets=PackedFloat32Array([0.,.45,1.] if top else [0.,.49,1.])
        var gt=GradientTexture2D.new()
        gt.width=4;gt.height=196
        gt.fill_to=Vector2(0,1);gt.gradient=g
        if top:top_gradient=gt
        else:bottom_gradient=gt
func hit(p):
    for i in range(hits.size()-1,-1,-1):
        if hits[i][1].has_point(p):return hits[i][0]
    return ""
func area(x,y,a,b):return Rect2(round(x),round(y),round(a),round(b))
func mark(key,r):
    hits.append([key,r])
func box(r,c,corner=8,stroke=Color.TRANSPARENT):
    var s=StyleBoxFlat.new()
    s.set_corner_radius_all(corner)
    s.bg_color=c
    if stroke.a>0.:
        s.border_color=stroke
        s.set_border_width_all(1)
    draw_style_box(s,r)
func line(p,q,c=gold,t=1.5):draw_line(p,q,c,t,true)
func text(x,y,s,sz=14,c=cream,book=false,align=0):
    var f=title if book else body
    var width=f.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x
    draw_string(f,Vector2(round(x-width*align*.5),round(y+(f.get_ascent(sz)-f.get_descent(sz))*.5)),s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz,c)
func lines(x,y,s,sz,width,dy,c=soft,centred=false):
    var row=""
    var n=0
    var px=0.
    for ch in s:
        var advance=body.get_string_size(ch,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x
        if px+advance>width and row!="" and ch not in "，。！？、）”":
            text(x,y+n*dy,row,sz,c,false,1 if centred else 0)
            row="";px=0.;n+=1
        row+=ch
        px+=advance
    text(x,y+n*dy,row,sz,c,false,1 if centred else 0)
    return n+1
func circ(p,r,c,t=1.45):draw_arc(p,r,0.,TAU,40,c,t,true)
func dot(p,r,c):draw_circle(p,r,c,true,-1,true)
func icon(p,key,c):
    if key=="prev" or key=="next":
        var d=1. if key=="next" else -1.
        line(p-Vector2(7*d,0),p+Vector2(7*d,0),c)
        for j in [-1.,1.]:line(p+Vector2(d,6*j),p+Vector2(7*d,0),c)
    elif key=="menu":
        for j in [-5,0,5]:
            dot(p+Vector2(-7,j),1.2,c)
            line(p+Vector2(-3,j),p+Vector2(8,j),c)
    elif key=="play":
        if app.journey:
            for dx in [-3,3]:line(p+Vector2(dx,-6),p+Vector2(dx,6),c,2.5)
        else:draw_colored_polygon(PackedVector2Array([p+Vector2(-4,-7),p+Vector2(7,0),p+Vector2(-4,7)]),c)
    elif key=="markers":
        var a=p-Vector2(0,3)
        circ(a,6,c);dot(a,2.,c)
        for j in [-1,1]:line(a+Vector2(j*5,3),p+Vector2(0,8),c)
    elif key=="info":
        circ(p,8,c);dot(p-Vector2(0,3.7),1.,c);line(p,p+Vector2(0,4),c)
    elif key=="hide":
        for i in [-1,1]:
            for j in [-1,1]:
                var a=p+Vector2(i,j)*(4. if app.hidden_ui else 8.)
                var d=5 if app.hidden_ui else -5
                line(a,a+Vector2(0,j*d),c)
                line(a,a+Vector2(i*d,0),c)
    elif key=="index":
        for i in [-1,1]:line(p+Vector2(-6,6*i),p+Vector2(6,-6*i),c)
    elif key=="home":
        line(p+Vector2(-7,-2),p+Vector2(0,-8),c)
        line(p+Vector2(0,-8),p+Vector2(7,-2),c)
        for i in [-6,6]:line(p+Vector2(i,-3),p+Vector2(i,6),c)
        line(p+Vector2(-6,6),p+Vector2(6,6),c)
    elif key=="plus" or key=="minus":
        line(p-Vector2(6,0),p+Vector2(6,0),c)
        if key=="plus":line(p-Vector2(0,6),p+Vector2(0,6),c)
func button(key,r,s="",active=false,with_icon=true,sz=14):
    mark(key,r)
    var hot=key==hover
    var col=ink if active else (gold if hot else cream)
    box(r,gold if active else (Color(cream,.105) if hot else Color.TRANSPARENT),7)
    var p=r.get_center()
    if with_icon:icon(p if s=="" else Vector2(r.position.x+19,p.y),key,col)
    if s!="":text(p.x+(10 if with_icon else 0),p.y,s,sz,col,false,1)
func heading():
    if ship:
        var p=Vector2(pad+17,pad+20)
        var points=PackedVector2Array()
        for k in 10:points.append(p+Vector2.UP.rotated(k*PI/5.)*(17 if k%2==0 else 7))
        draw_colored_polygon(points,gold)
        circ(p,21,Color(gold,.63),1.)
        text(pad+50,pad+11,"泰坦尼克号",21,cream,true)
        text(pad+51,pad+35,"R M S   T I T A N I C    /    1 9 1 2",10,gold)
    else:
        box(area(pad,pad,26,48),Color("a7372b"),4,Color("f6dec296"))
        text(pad+13,pad+14,"红",15,cream,true,1)
        text(pad+13,pad+33,"楼",15,cream,true,1)
        text(pad+40,pad+13,"大 观 园",27,cream,true)
        text(pad+41,pad+40,"红 楼 梦   ·   宁 荣 二 府",11,gold)
    if portrait:
        var right=w-pad
        var space=right-pad-182
        box(area(pad,pad+54,space,36),panel,8,subtle)
        for i in 3:
            var code=["rong","ning","garden"][i]
            button("area-"+code,area(pad+3+(space-6.)*i/3.,pad+57,(space-6.)/3.,30),["荣府","宁府","入园"][i],app.page==app.zones[code],false,12)
        var r=area(right-128,pad,84,38)
        box(r,panel,8,subtle);button("menu",r,"目录",false,true,13)
        return
    var lx=w-pad-42-10-112-10-191
    var room_width=minf(258.,lx-pad-187.)
    var width=(room_width-8.)/3.
    box(area(lx-12-room_width,pad,room_width,40),panel,9,subtle)
    for i in 3:
        var code=["rong","ning","garden"][i]
        button("area-"+code,area(lx-8-room_width+width*i,pad+4,width,32),["荣国府","宁国府","大观园"][i],app.page==app.zones[code],false,13 if width>49 else 11)
    box(area(lx,pad,191,40),panel,9,subtle)
    for i in 3:
        button("light"+str(i),area(lx+4+i*61,pad+4,61,32),light_label(i),app.stage.target==i,false,13)
    var r=area(lx+201,pad,112,40)
    box(r,panel,9,subtle);button("menu",r,"船上导览" if ship else "府园导览",false,true,13)
func light_label(i):
    return (["晴昼","落日","星夜"] if ship else ["晴日","晚霞","灯夜"])[i]
func right_tools():
    var hh=42. if not slim else 38.
    var count=5 if not slim else 3
    var x=w-pad-hh
    var y=clampf(h*.45-hh*count*.5,81.,h-146.-hh*count)
    if portrait:
        y=pad+54
        var b=area(w-pad-172,y,172,36)
        box(b,panel,9,subtle)
        for i in 3:button("light"+str(i),area(b.position.x+3+55*i,y+3,55,30),light_label(i),app.stage.target==i,false,12)
        y=maxf(pad+106.,h*.43-hh*1.5)
    var keys=["plus","minus","home","markers","info"] if not slim else ["home","markers","info"]
    box(area(x,y,hh,hh*count),panel,9,subtle)
    for k in count:
        var key=keys[k]
        var r=area(x+3,y+k*hh+3,hh-6,hh-6)
        button(key,r,"",key=="markers" and app.markers)
        if k<count-1:line(Vector2(x+10,r.end.y+3),Vector2(x+hh-10,r.end.y+3),subtle,1.)
        if hover==key and not slim:
            var msg={"plus":"放大","minus":"缩小","markers":"景点标记","home":"回到全景","info":"关于作品"}[key]
            box(area(x-87,r.position.y+3,78,30),panel,6)
            text(x-48,r.get_center().y,msg,12,cream,false,1)
func caption():
    var item=app.places[app.page]
    var total=app.places.size()
    var label=item.title if app.page>0 else ("北大西洋" if ship else "两府一园")
    var num="%02d   /   %02d"%[app.page+1,total]
    if app.reading:num="黛玉进府    %s / 5"%str(app.STORY.find(item.slug)+1)
    var bar_y=h-pad-4.
    if portrait:
        var x=w*.5
        if app.reading:
            text(x,h-221,num,13,gold,false,1)
            num="%02d   /   05"%(app.STORY.find(item.slug)+1)
        text(x,h-192,label,25,cream,true,1)
        lines(x,h-159,item.text,13,w-48,21,soft,true)
        var xx=w*.5-140
        var yy=h-67
        text(xx+32,yy+20,num,13,gold,false,1)
        for i in 2:
            var r=area(xx+80+i*151,yy,41,41)
            box(r,Color(cream,.059),10,subtle)
            button("prev" if i==0 else "next",r)
        button("play",area(xx+128,yy,96,41),"暂停" if app.journey else "漫游",true,true,14)
    else:
        var wide=w>1020.
        var gap=20 if not slim else 13
        var caption_y=h-pad-85 if not slim else h-pad-73
        text(pad,caption_y,label,30 if not slim else 23,cream,true)
        var pixels=title.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,30 if not slim else 23).x
        text(pad+pixels+gap,caption_y+3,num,13,gold)
        lines(pad,caption_y+39 if not slim else caption_y+29,item.text,15 if wide else 13,min(w-330.,566.),24 if wide else 20)
        var xx=w-pad-240
        var yy=h-pad-61
        if app.idle<6. and not app.journey and not slim:
            text(w-pad,yy-26,"拖动旋转    ·    滚轮缩放    ·    右键平移",12,soft,false,2)
        for i in 2:
            var r=area(xx+i*192,yy,48,44)
            box(r,Color(cream,.055),9,subtle)
            button("prev" if i==0 else "next",r)
        button("play",area(xx+58,yy,124,44),"暂停漫游" if app.journey else "自动漫游",true)
    var start=pad
    var step=(w-pad*2.)/total
    var y=h-11 if portrait else h-pad+2
    for j in total:
        var r=area(start+step*j,y-8,step,16)
        var key="go"+str(j)
        var active=j==app.page
        var c=gold if active else (cream if key==hover else subtle)
        line(Vector2(r.position.x,y),Vector2(r.end.x-4,y),c,3. if active else 2.)
        mark(key,r)
        if active and app.journey:
            var px=r.position.x+(r.size.x-4.)*app.elapsed/9.2
            dot(Vector2(px,y),3.,cream)

func districts():
    if app.phase<.92:return
    for code in ["garden","rong","ning"]:
        var j=app.zones[code]
        var pos=app.location(j)
        if app.camera.is_position_behind(pos):continue
        var p=app.camera.unproject_position(pos)/app.unit
        var cx=p.x
        var cy=p.y-30 if portrait else p.y-43
        if cx<54 or cx>w-54 or cy<(123 if portrait else 90) or cy>h-(230 if portrait else 168):continue
        var key="area-"+code
        var hot=hover==key
        var wide=90 if portrait else 112
        var r=area(cx-wide*.5,cy-18,wide,36)
        line(p,Vector2(cx,cy+17),Color(ink,.55),3.)
        line(p,Vector2(cx,cy+17),gold,1.4)
        dot(p,4,ink);dot(p,2.6,gold)
        box(r,gold if hot else Color(ink,.94),6,Color(gold,.9))
        var left=r.position.x+17
        dot(Vector2(left,cy),10.,Color("9c392a"))
        text(left,cy,{"rong":"西","ning":"东","garden":"北"}[code],12,cream,true,1)
        text(cx+11,cy,app.places[j].title,15 if portrait else 17,ink if hot else cream,true,1)
        mark(key,r)
func pins():
    var used=[]
    var labels=[]
    var total=app.places.size()
    for j in range(1,total):
        if ship and j in [3,7,10]:continue
        var pos=app.location(j)
        if app.camera.is_position_behind(pos):continue
        var p=app.camera.unproject_position(pos)/app.unit
        if p.y<72 or p.y>h-(211 if portrait else 124) or p.x<15 or p.x>w-15:continue
        var name_str=app.places[j].title
        var width=name_str.length()*(12 if slim else 14)+20
        var chosen=Rect2()
        var offset=1 if j%2==0 else -1
        for dy in [-47*offset,54*offset,-92*offset,101*offset,-24*offset]:
            var rr=area(clamp(p.x-width*.5,6,w-width-8),p.y+dy-15,width,30)
            if rr.position.y<(118 if portrait else 79) or rr.end.y>h-(209 if portrait else 143):continue
            if rr.end.x>w-pad-44 and abs(rr.get_center().y-h*.45)<126:continue
            var good=true
            for other in used:
                if rr.grow(4).intersects(other):good=false;break
            if good:chosen=rr;break
        if chosen.has_area():
            used.append(chosen)
            labels.append([chosen,name_str,"go"+str(j)])
            line(p,chosen.get_center(),Color(ink,.55),3.)
            line(p,chosen.get_center(),cream,1.)
            dot(p,4.,ink);dot(p,2.8,gold)
    for item in labels:
        var r=item[0]
        var active=hover==item[2]
        box(r,gold if active else panel,6,Color(gold,.64))
        text(r.get_center().x,r.get_center().y,item[1],12 if slim else 14,ink if active else cream,true,1)
        mark(item[2],r)
func modal():
    hits.clear();mark("index",area(0,0,w,h))
    draw_rect(area(0,0,w,h),Color(dark,.57))
    var cols=2 if portrait or app.note else (3 if h>515 else 4)
    var rows=ceili(app.places.size()/float(cols))
    var rh=minf(50.,(h-129.)/rows)
    var mw=minf(w-26.,555. if cols==2 else 743.)
    var mh=rh*rows+101 if not app.note else minf(h-34.,355.)
    var x=(w-mw)/2.
    var y=(h-mh)/2.
    var rr=area(x,y,mw,mh)
    box(rr,Color(ink,.995),13,Color(gold,.51));mark("blank",rr)
    var heading_text="关于作品" if app.note else ("船上导览" if ship else "府园导览")
    text(x+21,y+33,heading_text,22,gold,true)
    if not app.note:button("story",area(x+mw-170,y+14,111,37),"黛玉进府",true,false,14)
    button("index",area(x+mw-52,y+12,40,40))
    line(Vector2(x+20,y+63),Vector2(x+mw-20,y+63),subtle,1.)
    if app.note:
        var a="以一九一二年的泰坦尼克号为蓝本，参照船舶尺寸、甲板记录与历史照片重建外观。烟气、海况与照明为艺术模拟，部分甲板设备和舷窗作了简化。" if ship else "《红楼梦》第三回写黛玉先过宁府，往西到荣府。第十六回写会芳园接入荣府东大院。第五十三回写宗祠在宁府西侧。院落尺度和园路为推想。"
        var n=lines(x+22,y+90,a,14,mw-46,23)
        var b="单指旋转，双指平移或缩放。点标记可前往景点。" if slim else "拖动旋转，右键平移，滚轮缩放。方向键切换视角，空格漫游，H 隐藏界面，L 显示标记。"
        lines(x+22,y+105+n*23,b,13,mw-46,22,gold)
        button("credits",area(x+17,y+mh-57,mw-34,40),"查看史料与制作说明" if ship else "查看原著与制作说明",true,false)
        return
    var width=(mw-26.)/cols
    for i in app.places.size():
        var rx=x+13+(i%cols)*width
        var ry=y+76+floori(float(i)/cols)*rh
        var r=area(rx,ry,width-4,rh-4)
        var key="go"+str(i)
        mark(key,r)
        var selected=i==app.page
        if selected or key==hover:box(r,Color(gold,.2 if selected else .11),6)
        var c=r.get_center()
        text(rx+10,c.y,"%02d"%(i+1),11,gold)
        var label=app.places[i].title if i>0 else ("全船巡览" if ship else "两府一园")
        text(rx+36,c.y,label,14 if portrait else 16,cream,true)
        if selected:dot(Vector2(r.end.x-10,c.y),3.,gold)
func _draw():
    if not app:return
    hits=[]
    w=app.layout.x;h=app.layout.y
    slim=app.small
    portrait=w<742
    pad=16 if slim else 30
    if app.hidden_ui:
        var restore=area(w-pad-38,pad,38,38)
        box(restore,Color(dark,.29))
        button("hide",restore)
        return
    draw_texture_rect(top_gradient,area(0,0,w,152 if portrait else 135),false)
    draw_texture_rect(bottom_gradient,area(0,h-(278 if portrait else 211),w,278 if portrait else 211),false)
    if app.markers:pins()
    elif app.overview and not app.journey:districts()
    heading()
    var hide=area(w-pad-39,pad,39,39)
    box(hide,panel,9,subtle);button("hide",hide)
    right_tools()
    caption()
    if app.menu or app.note:modal()


extends Node3D
const Route=preload("res://route.gd")
const ship=Route.SHIP
const places=Route.PLACES
var camera
var stage
var hud
var page=0
var focus=Vector3.ZERO
var radius=100.
var pitch=30.
var yaw=0.
var from={}
var dest={}
var phase=1.
var journey=false
var elapsed=0.
var screen=Vector2(1440,900)
var unit=1.
var layout=Vector2.ZERO
var small=false
var menu=false
var hidden_ui=false
var markers=false
var press=""
var origin=Vector2.ZERO
var previous=Vector2.ZERO
var pan=false
var dragged=false
var touches={}
var touching=false
var last_touch=-4000
var idle=0.
var note=false
var perspective=40.
var zones={}
var overview=true
var launched=false
const STORY=["ning-gate","rong-gate","west-gate","flower-gate","matriarch"]
var reading=false
func start_story(immediate=false):
    markers=false
    reading=true
    journey=true
    jump(zones[STORY[0]],immediate)
    update_link()
func advance(step):
    if not reading:
        jump(page+step)
        return
    var j=STORY.find(places[page].slug)+step
    if j>=STORY.size() or j<0:
        reading=false
        journey=false
        jump(0)
        return
    jump(zones[STORY[j]])
func stop_story():
    reading=false
    journey=false
    update_link()
func visit_zone(slug):
    reading=false
    if zones.has(slug):
        journey=false
        markers=false
        jump(zones[slug])
func update_link():
    if not launched or not OS.has_feature("web"):return
    var slot="daiyu" if reading else places[page].get("slug","")
    JavaScriptBridge.eval("(function(){let u=new URL(location.href);u.searchParams.delete('place');"+("u.searchParams.set('place','"+slot+"');" if slot!="" else "")+"history.replaceState(null,'',u.href)})()",true)

func _ready():
    camera=Camera3D.new()
    add_child(camera)
    camera.near=.18
    camera.far=6100
    camera.current=true
    stage=preload("res://stage.gd").new()
    add_child(stage)
    stage.setup($Model,camera)
    var layer=CanvasLayer.new()
    add_child(layer)
    hud=preload("res://folio.gd").new()
    hud.app=self
    hud.mouse_filter=Control.MOUSE_FILTER_IGNORE
    layer.add_child(hud)
    hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    for i in places.size():
        if places[i].has("slug"):zones[places[i].slug]=i
    var link=""
    if OS.has_feature("web"):link=str(JavaScriptBridge.eval("new URL(window.location.href).searchParams.get('place') || ''",true))
    page=zones.get(link,0)
    resize_window()
    launched=true
    if link=="daiyu":start_story(true)
    stage.step(.01,radius)
    print("READY ",places.size()," views")
func resize_window():
    screen=get_viewport().get_visible_rect().size
    var dpr=1.
    if OS.has_feature("web"):dpr=clampf(float(JavaScriptBridge.eval("window.devicePixelRatio || 1",true)),1.,4.)
    var css=screen/dpr
    small=css.x<800 or css.y<510 or css.aspect()<1.05
    unit=dpr*clampf(minf(css.x/1340.,css.y/804.),.86,1.42)
    if small:unit=dpr*clampf(minf(css.x/390.,css.y/735.),.77,1.15)
    layout=screen/unit
    hud.scale=Vector2.ONE*unit
    stage.resize(screen)
    perspective=42. if ship else 43.
    if screen.aspect()<1.1:perspective=55.
    camera.fov=perspective
    jump(page,true)
func location(i):
    var p=places[i]
    return Vector3(p.x,p.z,-p.y)
func jump(i,now=false):
    page=posmod(i,places.size())
    menu=false
    elapsed=0.
    var data=places[page]
    overview=page==0
    if not journey:update_link()
    var aspect=screen.aspect()
    var dist=float(data.distance)
    var side=float(data.yaw)
    var angle=float(data.pitch)
    if page==0:
        if ship:
            dist*=clampf(1.46/aspect,.98,1.37)
            if aspect<1.1:
                side=lerpf(65.,43.,clampf((aspect-.44)/.66,0.,1.))
                angle=21.
                dist=maxf(229.,158./aspect)
        else:
            dist*=maxf(1.02,1.415/aspect)
            if aspect<1.1:dist*=.72
    elif aspect<1.18:
        dist*=maxf(1.04,.867/aspect)
    if ship and page in [7,10] and aspect<1.55:dist*=maxf(1.,1.375/maxf(.85,aspect))
    var target=location(page)
    if page==0:
        var portrait=aspect<1.10
        side=0.
        angle=63. if portrait else 48.
        if portrait:
            target.z=96.
            dist=maxf(344.,219./aspect)
        else:
            target.z=102.
            dist=361.*maxf(1.,1.04/aspect)
    elif data.slug in ["ning","rong"]:
        target.z=147.
        if aspect<1.10:
            side=6. if data.slug=="rong" else -6.
            dist=maxf(155.,116./aspect)
            angle=59.
        else:dist=149.
    elif data.title=="大观园":
        target.z=17.
        angle=41.5
        side=6.
        if aspect<1.1:dist=maxf(247.,221./aspect)
        else:dist=249.*maxf(1.,1.46/aspect)
    elif aspect>=1.1:
        dist*=1.07
    elif data.slug in ["ning-gate","rong-gate","rongxi","ning-hall","matriarch","flower-gate","west-gate"]:
        dist=minf(dist,data.distance*1.62)
        if data.slug in ["ning-gate","rong-gate"]:angle=14.
        if data.slug in ["rongxi","ning-hall","flower-gate","matriarch"]:
            dist=minf(dist,data.distance*1.23)
            angle+=6.
    from={"at":focus,"radius":radius,"pitch":pitch,"yaw":yaw}
    dest={"at":target,"radius":dist,"pitch":angle,"yaw":yaw+wrapf(side-yaw,-180.,180.)}
    phase=1. if now else 0.
    if now:interpolate(1.)
    idle=0.
    hud.queue_redraw()

func interpolate(u):
    var k=smoothstep(0.,1.,u)
    var distance=from.at.distance_to(dest.at)
    var leap=sin(k*PI)*minf(1.,distance/62.)
    focus=from.at.lerp(dest.at,k)
    radius=lerpf(from.radius,dest.radius,k)+leap*minf(55.,distance*.57)
    yaw=lerpf(from.yaw,dest.yaw,k)
    pitch=lerpf(from.pitch,dest.pitch,k)+leap*(9. if ship else 16.)
    pose()
func pose():
    var a=deg_to_rad(yaw)
    var b=deg_to_rad(pitch)
    var up=Vector3(sin(a)*cos(b),sin(b),cos(a)*cos(b))
    camera.near=clampf(radius*.014,.12,6.2)
    camera.position=focus+up*radius
    camera.look_at(focus,Vector3.UP)
    if markers or overview:hud.queue_redraw()
func _process(dt):
    if camera==null:return
    var dims=get_viewport().get_visible_rect().size
    if dims!=screen and dims.x>2. and dims.y>2.:resize_window()
    var delta=minf(dt,.12)
    idle+=delta
    if idle>5.9 and idle<6.3:hud.queue_redraw()
    if phase<1.:
        phase=minf(1.,phase+delta*.64)
        interpolate(phase)
    elif journey and not menu and not note:
        elapsed+=delta
        yaw+=delta*(.82 if reading else 2.45)
        pose()
        if elapsed>9.2:
            if reading and places[page].slug==STORY[-1]:stop_story()
            else:advance(1)
        hud.queue_redraw()
    stage.step(delta,radius)
func cancel_move():
    if journey:stop_story()
    phase=1.
    hud.queue_redraw()
func magnify(factor):
    cancel_move()
    radius=clampf(radius*factor,7. if ship else 4.5,920.)
    pose()
func shift(delta):
    var flat=Vector3(sin(deg_to_rad(yaw)),0.,cos(deg_to_rad(yaw)))
    focus+=(flat*delta.y-camera.global_basis.x*delta.x)*radius*.80/screen.y
    focus.x=clampf(focus.x,-139.,139.)
    focus.z=clampf(focus.z,-95.,225.)
func act(key):
    idle=0.
    if key.begins_with("go") or key.begins_with("area-") or key in ["home","reset","markers"]:reading=false
    if key=="story":start_story()
    elif key.begins_with("area-"):
        visit_zone(key.substr(5))
    elif key.begins_with("go"):
        journey=false
        jump(int(key.substr(2)))
    elif key.begins_with("light"):
        stage.light(int(key.substr(5)))
    else:
        match key:
            "menu":
                if menu:menu=false
                else:menu=true;note=false
            "index":menu=false;note=false
            "home":journey=false;jump(0)
            "next":advance(1)
            "prev":advance(-1)
            "hide":hidden_ui=not hidden_ui;menu=false;note=false
            "markers":
                markers=not markers
                if markers and page!=0:journey=false;jump(0)
            "info":note=not note;menu=false
            "play":
                journey=not journey;elapsed=0.;menu=false
                if not journey:update_link()
            "credits":OS.shell_open("https://www.rbthusky.cn/"+("titanic" if ship else "daguanyuan")+"/licenses.html")
            "plus":magnify(.78)
            "minus":magnify(1./.78)
            "reset":journey=false;jump(page)
    hud.queue_redraw()
func start(pos,is_pan):
    press=hud.hit(pos/unit)
    previous=pos;origin=pos;pan=is_pan;dragged=false
func move(pos):
    if pos.distance_to(origin)>4.*unit:dragged=true
    if dragged and press=="":
        cancel_move()
        var d=pos-previous
        if pan:shift(d)
        else:
            yaw-=d.x*.29/unit
            pitch=clampf(pitch+d.y*.23/unit,1.1,88.)
        pose()
    previous=pos
func finish(pos):
    if not dragged and press!="" and press==hud.hit(pos/unit):act(press)
    press="";dragged=false
func _input(event):
    if not hud:return
    if event is InputEventKey and event.pressed and not event.echo:
        match event.keycode:
            KEY_ESCAPE:
                if menu or note:act("index")
                elif hidden_ui:act("hide")
                else:act("home")
            KEY_G:visit_zone("garden")
            KEY_N:visit_zone("ning")
            KEY_F:visit_zone("rong")
            KEY_HOME:act("home")
            KEY_D:act("story")
            KEY_SPACE:act("play")
            KEY_H:act("hide")
            KEY_M,KEY_TAB:act("menu")
            KEY_R:act("reset")
            KEY_L:act("markers")
            KEY_LEFT,KEY_Q:act("prev")
            KEY_RIGHT,KEY_E:act("next")
            KEY_UP,KEY_PLUS,KEY_EQUAL:act("plus")
            KEY_DOWN,KEY_MINUS:act("minus")
            KEY_1,KEY_2,KEY_3:act("light"+str(event.keycode-KEY_1))
    if event is InputEventScreenTouch:
        last_touch=Time.get_ticks_msec()
        if event.pressed:
            touches[event.index]=event.position
            if touches.size()==1:start(event.position,false)
            else:touching=true;press="";dragged=true
        else:
            touches.erase(event.index)
            if touches.is_empty():
                if not touching:finish(event.position)
                touching=false
        return
    if event is InputEventScreenDrag:
        if not touches.has(event.index):return
        if touches.size()==2 and not menu and not note:
            var a=touches.values()
            var prev=a[0]-a[1]
            touches[event.index]=event.position
            var b=touches.values()
            var cur=b[0]-b[1]
            if cur.length()>12. and prev.length()>12.:
                magnify(prev.length()/cur.length())
                yaw+=rad_to_deg(prev.angle_to(cur))
                shift((b[0]+b[1]-a[0]-a[1])*.5)
                pose()
        elif not touching:
            touches[event.index]=event.position
            move(event.position)
        return
    if Time.get_ticks_msec()-last_touch<700:return
    if event is InputEventMouseButton:
        if event.button_index in [1,2,3]:
            if event.pressed:start(event.position,event.button_index!=1 or event.shift_pressed)
            else:finish(event.position)
        elif event.pressed and not menu and not note and event.button_index in [4,5]:
            magnify(.85 if event.button_index==4 else 1./.85)
    elif event is InputEventMouseMotion:
        if event.button_mask!=0:move(event.position)
        var key=hud.hit(event.position/unit)
        if hud.hover!=key:
            hud.hover=key
            Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if key!="" and key!="blank" else Input.CURSOR_ARROW)
            hud.queue_redraw()
    elif event is InputEventMagnifyGesture and not menu and not note:magnify(1./event.factor)


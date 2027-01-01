extends Node3D
const Ship=preload("res://route.gd").SHIP
const Drift=preload("res://traces.gd")
var sky
var sea
var sun
var fill
var eye
var scene
var reflected
var looking
var backdrop
var lightmats=[]
var paint=[]
var ornaments
var target=0
var warmth=0.
var night=0.
var dirty=true
var timer=0.
var last_eye=Transform3D()
var last_stamp=-10.
var lamps=[]
var surfaces=[]
# Paint a sparse illumination field around the lanterns, using their imported positions.
func garden_lights():
    var atlas=Image.create_empty(448,704,false,Image.FORMAT_RGB8)
    for p in lamps:
        var cx=roundi(224+p.x*2.)
        var cy=roundi(224+p.z*2.)
        for x in range(maxi(0,cx-11),mini(448,cx+12)):
            for y in range(maxi(0,cy-11),mini(704,cy+12)):
                var dd=(cx-x)*(cx-x)+(cy-y)*(cy-y)
                if dd>121:continue
                var power=.82*exp(-dd*.061)*(1.-smoothstep(81.,121.,dd))
                var prior=atlas.get_pixel(x,y)
                if power>prior.r:atlas.set_pixel(x,y,Color(power,p.y/16.,0.))
    var pools=ImageTexture.create_from_image(atlas)
    for m in surfaces:m.set_shader_parameter("pools",pools)
var direction=Vector3.ZERO

func proc(shader):
    var sm=ShaderMaterial.new()
    sm.shader=shader
    sm.set_shader_parameter("ship",Ship)
    return sm
func setup(root_model,camera):
    eye=camera
    var world=Environment.new()
    world.background_mode=Environment.BG_COLOR
    world.background_color=Color("afcaba")
    world.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    eye.environment=world
    sun=DirectionalLight3D.new()
    sun.shadow_enabled=true
    sun.shadow_bias=.025
    sun.shadow_normal_bias=1.65
    sun.shadow_opacity=.77
    sun.directional_shadow_mode=DirectionalLight3D.SHADOW_ORTHOGONAL
    sun.light_angular_distance=0.
    add_child(sun)
    fill=DirectionalLight3D.new()
    fill.light_color=Color("c7e0ff")
    fill.rotation_degrees=Vector3(-26,136,0)
    add_child(fill)
    reflected=SubViewport.new()
    reflected.size=Vector2i(810,540)
    reflected.world_3d=World3D.new()
    reflected.transparent_bg=true
    reflected.render_target_update_mode=SubViewport.UPDATE_ONCE
    add_child(reflected)
    looking=Camera3D.new()
    reflected.add_child(looking)
    looking.current=true
    backdrop=MeshInstance3D.new()
    var ball=SphereMesh.new()
    ball.radius=4700.
    ball.height=9400.
    backdrop.mesh=ball
    sky=proc(preload("res://sky.gdshader"))
    backdrop.material_override=sky
    backdrop.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(backdrop)
    sea=proc(preload("res://water.gdshader"))
    sea.set_shader_parameter("mirror",reflected.get_texture())
    if Ship:
        var water=MeshInstance3D.new()
        water.mesh=PlaneMesh.new()
        water.mesh.size=Vector2(7100.,7100.)
        water.material_override=sea
        water.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        add_child(water)
    var count=0
    var names=[]
    for item in root_model.find_children("*","MeshInstance3D",true,false):
        if not item.mesh:continue
        var clone=MeshInstance3D.new()
        clone.mesh=item.mesh
        clone.transform=item.global_transform
        clone.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        clone.extra_cull_margin=130.
        var duplicate_it=true
        for i in item.mesh.get_surface_count():
            var source=item.get_active_material(i)
            if not source or not source is BaseMaterial3D:continue
            var key=source.resource_name
            if key.is_empty():key=String(item.name)
            names.append(key)
            if key.begins_with("Water") and not Ship:
                item.set_surface_override_material(i,sea)
                item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
                duplicate_it=false
                continue
            var material=source.duplicate()
            material.roughness=.87
            material.metallic=0.
            material.metallic_specular=.14
            material.cull_mode=BaseMaterial3D.CULL_DISABLED
            if key=="Glass":material.roughness=.39
            item.set_surface_override_material(i,material)
            var lamp=key.begins_with("Glow_") or key.begins_with("Window") or key.begins_with("Lantern")
            var refl=ShaderMaterial.new()
            refl.shader=preload("res://mirror.gdshader")
            refl.set_shader_parameter("colour",material.albedo_color)
            if lamp:
                count+=1
                material.emission_enabled=true
                material.emission=Color("ffcd79")
                if key.contains("Port") and not key.contains("Porthole"):material.emission=Color("ff3920")
                if key.contains("Starboard"):material.emission=Color("53ffb6")
                if key.contains("Lantern"):material.emission=Color("ff682c")
                lightmats.append([material,material.albedo_color,key])
                refl.set_shader_parameter("emission",1.)
                if key.contains("Lamp") or key.contains("Lantern"):
                    # Coalesce nearby vertices so each lamp gets one halo.
                    var bins={}
                    var step=1.65 if Ship else 1.
                    var points=item.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
                    for v in points:
                        var worldpoint=item.global_transform*v
                        var cell=(worldpoint/step).round()
                        if not bins.has(cell):bins[cell]=[Vector3.ZERO,0]
                        bins[cell][0]+=worldpoint
                        bins[cell][1]+=1
                    for cell in bins:
                        if bins[cell][1]>=5:lamps.append(bins[cell][0]/bins[cell][1])
            if not lamp:
                var pigment=ShaderMaterial.new()
                pigment.shader=preload("res://pigment.gdshader")
                pigment.set_shader_parameter("dye",material.albedo_color)
                pigment.set_shader_parameter("trees",key in ["Leaf","Bamboo","Sprout","Willow","Rose","Pink","Blush","Pear","Honey"])
                surfaces.append(pigment)
                item.set_surface_override_material(i,pigment)
            paint.append(refl)
            clone.set_surface_override_material(i,refl)
        if duplicate_it:reflected.add_child(clone)
        else:clone.free()
    garden_lights()
    ornaments=Drift.new()
    add_child(ornaments)
    ornaments.setup(Ship,lamps)
    print("MODEL ",names.size()," surfaces, ",count," emissive, ",lamps.size()," flares. ",names)
    light(0,true)
    step(.0,250.)

func light(index,immediate=false):
    target=index
    if immediate:
        night=1. if index==2 else 0.
        warmth=1. if index==1 else 0.
    dirty=true
func resize(dims):
    var factor=minf(1.,917./max(dims.x,dims.y))
    reflected.size=Vector2i((dims*factor).round())
    dirty=true

func step(dt,range_m):
    timer+=minf(dt,.16)
    var new_w=move_toward(warmth,1. if target==1 else 0.,dt*.93)
    var new_n=move_toward(night,1. if target==2 else 0.,dt*.89)
    if new_w!=warmth or new_n!=night:
        warmth=new_w;night=new_n;dirty=true
    if dirty:
        var daydir=Vector3(.63,.72,.54) if Ship else Vector3(-.49,.84,.57)
        var sunset=Vector3(-.81,.125,-.82) if Ship else Vector3(-.38,.172,-1.)
        var moon=Vector3(-.77,.34,-.98) if Ship else Vector3(.38,.41,-.93)
        direction=daydir.lerp(sunset,warmth).lerp(moon,night).normalized()
        # Retain a soft key at night to separate the decks from the sea.
        var keydir=daydir.lerp(Vector3(-.84,.52,.17),warmth).lerp(Vector3(.28,.72,-.61),night)
        sun.look_at(-keydir,Vector3.UP)
        sun.light_color=Color("fff3de").lerp(Color("ffb261"),warmth).lerp(Color("94baff"),night)
        sun.light_energy=lerpf(.245,.14,night)+.046*warmth
        fill.light_energy=.035*(1.-night*.58)
        var env=eye.environment
        env.ambient_light_color=Color("ddeaff").lerp(Color("eedbef"),warmth).lerp(Color("81a4dc"),night)
        env.ambient_light_energy=.398-.053*warmth-.142*night
        for mat in [sky,sea]:
            mat.set_shader_parameter("sun_dir",direction)
            mat.set_shader_parameter("dusk",warmth)
            mat.set_shader_parameter("night",night)
        var lamps_k=clampf(night+warmth*.51,0.,1.)
        for surface in surfaces:surface.set_shader_parameter("lit",lamps_k)
        for entry in lightmats:
            var m=entry[0]
            m.emission_energy_multiplier=lamps_k*(1.27 if entry[2].contains("Lamp") else .91)
            if Ship and not entry[2].contains("Lamp"):
                m.albedo_color=Color("283e52").lerp(entry[1],lamps_k)
        for m in paint:m.set_shader_parameter("night",lamps_k)
    sky.set_shader_parameter("sec",timer)
    sea.set_shader_parameter("sec",timer)
    ornaments.step(timer,night+warmth*.48)
    backdrop.position=eye.position
    sun.directional_shadow_max_distance=range_m+(158. if range_m>150 else 57.)
    if dirty or not last_eye.is_equal_approx(eye.transform):
        if timer-last_stamp>.038 or dirty:
            last_eye=eye.transform
            looking.transform=last_eye
            looking.fov=eye.fov
            looking.near=eye.near
            looking.far=eye.far
            reflected.render_target_update_mode=SubViewport.UPDATE_ONCE
            last_stamp=timer
    dirty=false


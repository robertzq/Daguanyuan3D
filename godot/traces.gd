extends Node3D
var effects=[]
var rng=RandomNumberGenerator.new()
func particles(mode,points):
    var mesh=MultiMesh.new()
    mesh.transform_format=MultiMesh.TRANSFORM_3D
    mesh.use_custom_data=true
    mesh.instance_count=points.size()
    var quad=QuadMesh.new()
    quad.size=Vector2.ONE
    mesh.mesh=quad
    for i in points.size():
        mesh.set_instance_transform(i,Transform3D(Basis.IDENTITY,points[i]))
        mesh.set_instance_custom_data(i,Color((i+.2)/points.size(),rng.randf(),rng.randf(),rng.randf()))
    var out=MultiMeshInstance3D.new()
    out.multimesh=mesh
    out.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    out.custom_aabb=AABB(Vector3(-250,-40,-150),Vector3(500,200,300))
    var mat=ShaderMaterial.new()
    mat.shader=preload("res://traces.gdshader")
    mat.set_shader_parameter("effect",mode)
    out.material_override=mat
    add_child(out)
    effects.append([out,mat,mode])

func setup(ship,points):
    rng.seed=19120410
    if ship:
        for x in [56.2,19.8,-16.3]:
            var pts=[]
            for i in 50:pts.append(Vector3(x,42.7,0.))
            particles(0,pts)
    else:
        for k in [1,2]:
            var pts=[]
            for i in (1450 if k==1 else 790):
                pts.append(Vector3(rng.randf_range(-91.,91.),.75,rng.randf_range(-76.,76.)))
            particles(k,pts)
    if points.size():particles(3,points)
func step(t,night):
    for fx in effects:
        fx[0].visible=fx[2]<2 or night>.015
        if not fx[0].visible:continue
        fx[1].set_shader_parameter("night",night)
        fx[1].set_shader_parameter("sec",t)


shader_type spatial;
render_mode unshaded,cull_disabled,fog_disabled;
uniform vec3 colour:source_color;
uniform float night;
uniform float emission;
varying float above;
void vertex(){
    vec4 pos=MODEL_MATRIX*vec4(VERTEX,1.);
    above=pos.y;
    pos.y=-pos.y;
    POSITION=PROJECTION_MATRIX*VIEW_MATRIX*pos;
}
void fragment(){
    if(above<.04)discard;
    vec3 c=colour*mix(vec3(.63,.72,.79),vec3(.11,.146,.233),night);
    ALBEDO=c+vec3(1.,.521,.168)*emission*(.16+.96*night);
}

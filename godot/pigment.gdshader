shader_type spatial;
render_mode cull_disabled,specular_disabled,diffuse_lambert;
uniform vec3 dye : source_color;
uniform sampler2D pools : filter_linear,repeat_disable;
uniform float lit=0.;
uniform bool trees=false;
varying vec3 location;
void vertex(){
    location=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    if(trees){
        float wind=sin(TIME*1.37+location.x*.48)+sin(TIME*.81+location.z*.83);
        VERTEX.x+=wind*.059*smoothstep(.80,5.,location.y);
    }
}
void fragment(){
    vec2 u=(location.xz+vec2(112.))/vec2(224.,352.);
    vec3 path=texture(pools,u).rgb;
    float room=exp(-abs(path.g*16.-location.y)*.28);
    vec3 reflected=vec3(1.,.47,.168)*path.r*(.65+.71*room)*(.25+dye*.80);
    ALBEDO=dye;
    EMISSION=reflected*lit;
    ROUGHNESS=1.;
}

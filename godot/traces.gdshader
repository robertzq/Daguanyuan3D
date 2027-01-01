shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,fog_disabled;
#include "res://horizon.gdshaderinc"
varying vec4 v;
uniform int effect;
void vertex(){
    vec4 data=INSTANCE_CUSTOM;
    float id=float(INSTANCE_ID);
    vec3 center=MODEL_MATRIX[3].xyz;
    float size=1.;
    float yscale=1.;
    v=data;
    if(effect==0){
        float age=fract(data.r+sec*.096);
        float rise=sqrt(max(.0,age));
        center+=vec3(-74.*age-11.*age*age,21.*rise+5.*age,6.*age);
        center+=vec3(sin(7.*age+data.b*6.28)*3.5,cos(7.*age+data.g*6.28)*3.25,cos(6.*age+data.b*6.28)*5.)*(.06+rise);
        size=5.55+rise*15.;
        yscale=.9;
        v.x=age;
    }else if(effect==1){
        float t=sec*(.057+.026*data.b);
        float age=fract(t+data.r);
        center.y+=14.*(1.-age);
        center.x+=age*8.+sin(t*29.+data.a*6.)*.68;
        center.z+=1.3*cos(t*25.+id);
        size=.076+data.g*.172;
        yscale=.16+.53*abs(sin(t*61.+data.g*6.));
        v.x=age;
        v.w=t*21.+data.b*6.28;
    }else if(effect==2){
        float t=sec+data.g*14.;
        center+=vec3(sin(t*.562+data.a)*1.7,1.45+.59*sin(t*.94),cos(t*.34+data.b)*1.62);
        size=.46+data.g*.37;
        v.x=.55+.45*sin(t*2.13);
    }else{
        size=2.44+data.g*1.61;
        v.x=.9+.10*sin(sec*2.+data.g*26.);
    }
    vec4 pos=VIEW_MATRIX*vec4(center,1.);
    pos.xy+=VERTEX.xy*size*vec2(1.,yscale);
    POSITION=PROJECTION_MATRIX*pos;
}
void fragment(){
    vec2 uv=UV-.5;
    float d=length(uv);
    if(effect==0){
        float amount=fbm((uv+v.yz*2.)*4.+sec*.08);
        float density=smoothstep(.0,.36,.33+amount*.24-d);
        vec3 c=mix(vec3(.102,.10,.098),vec3(.67,.624,.61),.60*v.x+.19*amount);
        ALBEDO=mix(c,c*vec3(.23,.26,.33),night);
        ALPHA=density*mix(.33,.0,pow(v.x,.71))*smoothstep(0.,.033,v.x)*mix(.51,1.28,amount);
    }else if(effect==1){
        vec2 a=uv*mat2(vec2(cos(v.w),sin(v.w)),vec2(-sin(v.w),cos(v.w)));
        ALBEDO=mix(vec3(1.,.56,.57),vec3(1.,.932,.883),v.y)*(1.-night*.49);
        ALPHA=(1.-smoothstep(.32,.47,length(a*vec2(.9,1.43))))*smoothstep(.0,.1,v.x)*(1.-smoothstep(.85,1.,v.x));
    }else{
        vec3 c=effect==2?vec3(1.,.989,.50):vec3(1.,.586,.204);
        ALBEDO=c;
        ALPHA=(pow(clamp(1.-d*2.,0.,1.),3.)*.85+(1.-smoothstep(.03,.093,d))*.7)*night*v.x;
    }
}

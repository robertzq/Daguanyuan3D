shader_type spatial;
render_mode unshaded,cull_disabled,fog_disabled;
#include "res://horizon.gdshaderinc"
uniform sampler2D mirror : filter_linear,repeat_disable;
varying vec3 point;
void vertex(){
    point=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
    vec3 r=normalize(point-CAMERA_POSITION_WORLD);
    vec2 p=point.xz;
    float t=sec;
    float el=max(.0,-r.y);
    float away=distance(CAMERA_POSITION_WORLD,point);
    vec2 chop=ship?vec2(1.24,.66):vec2(.72,2.75);
    vec2 motion=ship?vec2(.194*t,.073*t):vec2(.08*t,-.18*t);
    vec2 q=chop*p+motion;
    float f=value(.215*q+.11*motion);
    float field=value(q*.61+f*2.6);
    float detail=value(q*1.7+vec2(-motion.y,motion.x)+field*2.6);
    float wrinkle=value(q*vec2(3.18,3.52)+motion*2.+detail);
    float footprint=length(fwidth(p));
    detail=mix(detail,.5,smoothstep(.25,1.8,footprint)*.94);
    wrinkle=mix(wrinkle,.5,smoothstep(.10,.9,footprint)*.95);
    field=mix(field,.5,smoothstep(.61,4.6,footprint)*.96);
    float ripple=(f*.19+field*.32+detail*.35+wrinkle*.14-.50);
    float amount=ship?.82:.52;
    vec2 slope=vec2(ripple,(field-f)*.35+(wrinkle-detail)*.22);
    vec3 n=normalize(vec3(slope.x*amount,1.,slope.y*amount));
    vec3 bounce=reflect(r,n);
    bounce.y=abs(bounce.y);
    vec3 deep=ship?vec3(.021,.202,.331):vec3(.102,.36,.352);
    vec3 jade=ship?vec3(.020,.409,.486):vec3(.267,.591,.484);
    vec3 base=mix(deep,jade,clamp(.34+(f-.5)*.45+(field-.5)*.58,0.,1.));
    base=mix(base,vec3(.146,.205,.326),dusk*.74);
    base=mix(base,vec3(.008,.054,.102),night*.98);
    float fresnel=pow(1.-clamp(mix(el,dot(-r,n),.58),.0,1.),3.);
    vec3 result=mix(base,sky_color(bounce),.108+.665*fresnel);
    // A second, reduced view supplies true reflected silhouettes and window light.
    vec2 st=SCREEN_UV+slope*vec2(.084,.177)*amount*clamp(185./max(away,1.),.45,2.);
    vec4 reflected=texture(mirror,st);
    float mask=smoothstep(.0,.04,min(min(st.x,st.y),1.-max(st.x,st.y)));
    float charm=.57+.29*fresnel;
    result=mix(result,reflected.rgb,reflected.a*mask*charm);
    float glint=max(.0,dot(bounce,sun_dir));
    vec3 tint=mix(mix(vec3(.76,.952,1.),vec3(1.,.632,.279),dusk),vec3(.53,.72,1.),night);
    result+=tint*(.48*pow(glint,36.)+.88*pow(glint,330.)+1.3*pow(glint,700.))*(1.-reflected.a*.92);
    result+=(detail-.45)*.056*(1.-night*.7);
    if(ship){
        float aft=133.-p.x;
        float beam=14.28*smoothstep(-3.,86.,aft)*smoothstep(-2.,66.,266.-aft);
        float edge=abs(p.y)-beam;
        float salt=fbm((p+vec2(t*6.,0.))*vec2(.27,.76));
        float grain=value(p*1.4+vec2(6.*t,0.)+field);
        float foam=smoothstep(.30,.83,salt*.69+grain*.37);
        float wake=smoothstep(202.,302.,aft);
        float breadth=12.2+.14*max(0.,aft-251.);
        float trace=1.-smoothstep(1.,breadth,abs(p.y+3.*(f-.5)));
        float wash=trace*wake*(1.-smoothstep(250.,617.,aft));
        float nose=sin(clamp(aft/92.,0.,1.)*3.14159);
        float wind=abs(p.y)-.213*aft;
        float crests=1.-smoothstep(.0,4.5+.021*max(.0,aft),abs(wind+3.*(f-.5)));
        float side=(1.-smoothstep(.0,6.+4.*f,abs(edge)))*smoothstep(-3.,6.,aft)*(1.-smoothstep(239.,274.,aft));
        float forward=max(.0,1.-smoothstep(1.,8.,length(vec2(aft,p.y))));
        float white=wash*1.2+crests*smoothstep(0.,36.,aft)*(1.-smoothstep(40.,350.,aft))*.74;
        white+=side*(.47+.82*nose)+forward;
        vec3 spray=mix(vec3(.91,.997,1.),vec3(.90,.791,.729),dusk*.62)*(1.-.72*night);
        result=mix(result,spray,clamp(white*(.117+foam*.94),0.,.98));
        result=mix(result,horizon(r),smoothstep(685.,2340.,away));
    }else{
        float ring=abs(fract(length(mod(p+vec2(32.),64.)-32.)*.79-t*.30)-.5);
        result+=vec3(.031,.05,.044)*smoothstep(.3,.6,f)*(1.-smoothstep(.0,.065,ring));
    }
    ALBEDO=max(result,vec3(.0));
}

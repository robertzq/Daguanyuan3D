uniform bool ship = false;
uniform vec3 sun_dir = vec3(-.6,.5,-.6);
uniform float dusk = 0.;
uniform float night = 0.;
uniform float sec = 0.;
float hash2(vec2 p) {
    vec3 a=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
float value(vec2 p){
    vec2 i=floor(p),a=fract(p);
    a=a*a*(3.-2.*a);
    return mix(mix(hash2(i),hash2(i+vec2(1,0)),a.x),mix(hash2(i+vec2(0,1)),hash2(i+vec2(1)),a.x),a.y);
}
float fbm(vec2 v){
    mat2 m=mat2(vec2(1.68,1.20),vec2(-1.20,1.68));
    float a=value(v)*.52;
    v=m*v;
    a+=value(v)*.27;
    v=m*v;
    a+=value(v)*.14;
    return a+value(m*v)*.07;
}
vec3 horizon(vec3 ray){
    vec3 c=ship?vec3(.85,.911,.939):vec3(.937,.944,.826);
    float face=pow(max(dot(ray,sun_dir),0.),4.);
    c=mix(c,mix(vec3(.919,.515,.42),vec3(1.,.762,.50),face),dusk);
    c=mix(c,vec3(.099,.198,.318),night);
    return c;
}
vec3 sky_color(vec3 ray){
    vec3 dawn=mix(vec3(.66,.787,.792),vec3(.267,.538,.615),smoothstep(.05,.99,ray.y));
    vec3 day=ship?vec3(.128,.395,.659):dawn;
    vec3 zenith=mix(day,vec3(.227,.286,.523),dusk);
    zenith=mix(zenith,vec3(.009,.022,.08),night);
    vec3 sky=mix(horizon(ray),zenith,1.-exp(-max(0.,ray.y)*(ship?4.:4.7)));
    float glint=max(0.,dot(sun_dir,ray));
    sky+=vec3(.92,.604,.256)*(.143*dusk+.09)*(pow(glint,8.)+.58*pow(glint,40.))*(1.-night);
    return sky;
}

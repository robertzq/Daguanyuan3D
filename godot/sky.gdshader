shader_type spatial;
render_mode unshaded,cull_disabled,fog_disabled;
#include "res://horizon.gdshaderinc"
varying vec3 d;
void vertex(){d=VERTEX;}
void fragment(){
    vec3 r=normalize(d);
    float h=r.y;
    vec3 c=sky_color(r);
    float s=length(r-sun_dir);
    float a=mix(.023,.04,dusk);
    vec3 glow=mix(vec3(1.,.78,.475),vec3(.71,.83,1.),night);
    c+=glow*(.22*exp(-9.*s)+.29*exp(-33.*s));
    c=mix(c,mix(vec3(1.,.993,.84),vec3(.925,.97,1.),night),1.-smoothstep(a-.001,a+.001,s));
    vec2 p=r.xz/(.11+max(.0,h))*vec2(.99,1.35)+vec2(.011*sec,.001*sec);
    float density=fbm(p+fbm(p*.56)*.54);
    vec3 cloud=mix(vec3(.996,.985,.943),vec3(.562,.701,.814),smoothstep(.56,.78,density));
    cloud=mix(cloud,mix(vec3(1.,.793,.647),vec3(.486,.356,.467),smoothstep(.44,.68,density)),dusk);
    cloud=mix(cloud,vec3(.168,.204,.339),night);
    float weight=smoothstep(.48,.666,density)*smoothstep(.023,.15,h);
    c=mix(c,cloud,weight*(ship?.81:.51)*(1.-.73*night));
    c=mix(c,mix(vec3(1.,.99,.813),vec3(.931,.954,1.),night),1.-smoothstep(a-.001,a+.001,s));
    if(night>.01){
        vec2 loc=vec2(atan(r.x,r.z),asin(clamp(h,-1.,1.)))*139.;
        float mag=hash2(floor(loc));
        float star=1.-smoothstep(.0,.18,length(fract(loc)-.5));
        c+=vec3(.87,.907,1.)*smoothstep(.977,1.,mag)*star*night*smoothstep(.02,.24,h)*(1.-weight);
    }
    if(!ship){
        // Hills recede in three planes of atmospheric perspective.
        for(int j=0;j<3;j++){
            float k=float(j);
            float crest=fbm(r.xz*(3.2+k*2.)+vec2(k*24.,6.))-0.34;
            float line=.125-k*.05+crest*(.25-k*.03);
            vec3 pigment=mix(vec3(.552,.714,.682),vec3(.279,.50,.446),k*.5);
            pigment*=mix(vec3(1.),vec3(.18,.29,.51),night);
            pigment=mix(pigment,vec3(.322,.297,.349),dusk*.93);
            float air=.41+.49*(1.-smoothstep(-.195,line+.03,h));
            c=mix(c,mix(pigment,horizon(r),air),1.-smoothstep(line-.002,line+.002,h));
        }
        c=mix(c,mix(mix(vec3(.62,.765,.639),vec3(.695,.54,.435),dusk),vec3(.064,.125,.143),night),1.-smoothstep(-.79,-.05,h));
        // Ink ridges and a soft paper ground surround the elevated model.
        vec2 v=r.xz/(.55+abs(h));
        vec2 scroll=vec2(v.x*.9+v.y,v.x-.9*v.y);
        float mountains=fbm(scroll*3.+vec2(.15,0.)+fbm(scroll*1.85)*.41);
        float wash=smoothstep(-.04,.36,-h);
        float shade=mix(.56,.20,night);
        vec3 paper=mix(vec3(.855,.873,.771),vec3(.106,.204,.202),night);
        paper=mix(paper,vec3(.915,.761,.605),dusk);
        vec3 pine=mix(vec3(.207,.412,.373),vec3(.017,.051,.080),night);
        pine=mix(pine,vec3(.291,.245,.304),dusk);
        float band=floor(mountains*14.)/14.;
        float amount=mix(band,mountains,.75);
        vec3 ink=mix(paper,pine,smoothstep(.25,.78,amount)*shade+night*.25);
        float haze=fbm(vec2(scroll.x*7.,scroll.y*12.));
        c=mix(c,ink+(haze-.5)*.055,wash);
    }else{
        c=mix(horizon(r),c,smoothstep(.0,.019,h));
    }
    ALBEDO=clamp(c,0.,1.);
}

# daylight 2.0.5: clear summer air, deeper tones, darker asphalt
import sys
D=sys.argv[1] if len(sys.argv)>1 else '/home/claude/w205/browser-2.0.2/dist/'
s=open(D+'index.html',encoding='utf8').read()
def once(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:160]);s=s.replace(a,b)
once(" float f=1.-exp(-depth*density);\n vec3 scatter=fogC(v);"," float noon=smoothstep(1.9,2.2,sunC.g)*(1.-step(3.5,sunC.r));\n float f=1.-exp(-depth*density*mix(1.,.33,noon)-noon*depth*depth*5.2e-7);\n vec3 scatter=fogC(v)*mix(1.,.90,noon);")
once(" return pow(clamp(film,0.,1.),vec3(.4545));}\nvec3 beam("," vec3 g=pow(clamp(film,0.,1.),vec3(.4545));\n g=mix(g,g*g*(3.-2.*g),.42*noon);\n return mix(vec3(dot(g,vec3(.3,.59,.11))),g,1.+.10*noon);}\nvec3 beam(")
once(" alb*=1.-track*(.10+.14*field-.07*n2.r);\n"," alb*=1.-track*(.10+.14*field-.07*n2.r);\n {float lm=dot(alb,vec3(.33));alb=mix(alb,mix(vec3(lm),alb,.72)*vec3(.985,1.,1.02),a);float k=mix(.45,1.,noonLight());alb*=mix(1.,.150*(1.-exp(-lm/.150))/max(lm,.001),a*k)*(1.-.17*v*smoothstep(.08,.28,lm));}\n")
# a deeper blue by day, a greyer sky with the glow of the city by night
once("c=mix(vec3(l),c,.87);o=vec4(pow(clamp(c,0.,1.),vec3(.4545)),1.);}`;","c=max(vec3(0.),mix(vec3(l),c,sunC.w>.5||night>.3||sunC.r>3.5?.87:1.14));vec3 g=pow(clamp(c,0.,1.),vec3(.4545));if(sunC.g>1.9&&sunC.r<3.5)g=mix(g,g*g*(3.-2.*g),.30);o=vec4(g,1.);}`;")
once("c*=mix(vec3(.044,.075,.165),vec3(1.),day);","c*=mix(vec3(.044,.066,.126),vec3(1.),day);")
once("vec3 cold=mix(vec3(.36,.51,.72),","vec3 cold=mix(vec3(.38,.50,.66),")
# walls in the shade: warm light from the sunny ground, less blue from the sky (bounce)
once(" float evening=smoothstep(.25,1.,sunC.g)*(1.-smoothstep(1.5,2.3,sunC.g));\n"," {float k=smoothstep(1.9,2.2,sunC.g)*(1.-step(3.5,sunC.r));irradiance=mix(irradiance,vec3(dot(irradiance,vec3(.3,.59,.11)))*vec3(.97,1.,1.06),.42*k)+k*vec3(.085,.074,.050)*(1.-abs(t))*.9;}\n float evening=smoothstep(.25,1.,sunC.g)*(1.-smoothstep(1.5,2.3,sunC.g));\n")
# manhole covers are iron, not paper
once("vec3 t=texture(tX,vec3(vU,7.)).rgb;alb=t*tint;al=1.;ro=.5;","vec3 t=texture(tX,vec3(vU,7.)).rgb;alb=t*tint;al=1.;ro=.5;if(abs(N.y)>.7){alb*=.42;ro=.8;}")  # covers
# rough ground and roofs do not shine like silk against the sun
once("vec3 light(vec3 alb,vec3 n,vec3 wp,float ro,","float SHEEN=1.;\nfloat noonLight(){return smoothstep(1.9,2.2,sunC.g)*(1.-step(3.5,sunC.r));}\nvec3 light(vec3 alb,vec3 n,vec3 wp,float ro,")
once("vec3 c=(dif*(1.-F)+min(D*G,60.)*F)*sunC.rgb*nl*sh;","vec3 c=(dif*(1.-F*SHEEN)+min(D*G,60.)*F*SHEEN)*sunC.rgb*nl*sh;")
once("rgb*Fr*ao*mix(1.,.135,darkness())","rgb*Fr*ao*SHEEN*mix(1.,.135,darkness())")
once(" vec3 c0=light(alb,n,vW,ro,.035,ao,0.,sh);\n"," {float k=noonLight();SHEEN=mix(1.,mix(.16,.46,a),k);ro=mix(ro,max(ro,.86),k);}\n vec3 c0=light(alb,n,vW,ro,.035,ao,0.,sh);SHEEN=1.;\n")
once(" vec3 c=light(alb,n,vW,ro,f0,ao,me,shadow(vW,N))+em;"," if(me<.05&&ro>.45&&(m<=3||m==7||m==8||m==6)){float k=noonLight();SHEEN=mix(1.,m==3?.30:.45,k);if(m==3){alb=mix(alb,mix(vec3(dot(alb,vec3(.3,.59,.11))),alb,.76)*.80,k);}}\n vec3 c=light(alb,n,vW,ro,f0,ao,me,shadow(vW,N))+em;")
# contact shading: many small steps instead of eight fixed ones, so that posts and benches get a soft dark foot and not a second outline
i=s.index("float contact(vec2 uv){");j=s.index("void main(){",i)
s=s[:i]+"""float contact(vec2 uv){
 float z=depthAt(uv);
 if(z>58.||z<.42)return 1.;
 float pixel=z*uLens.y,r=clamp(.44/pixel,3.,30.),turn=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),step_=fract(52.9829189*fract(dot(gl_FragCoord.yx+7.,vec2(.06711056,.00583715))));
 int dirs=uLens.z>2.5?6:4,rings=uLens.z>2.5?4:3;float occ=0.,sum=0.;
 for(int i=0;i<dirs;i++){float a=(float(i)+turn)*3.14159265/float(dirs);vec2 d=vec2(cos(a),sin(a));
  for(int k=0;k<rings;k++){float t=(float(k)+.35+.65*step_)/float(rings),w=1.25-t;occ+=w*corner(uv,round(d*max(1.,r*t)),z,pixel);sum+=w;}}
 return 1.-min(.46,occ/sum*1.05)*smoothstep(.42,.95,z)*(1.-smoothstep(24.,58.,z));
}
"""+s[j:]
open(D+'index.html','w',encoding='utf8').write(s);print('day patched')

# 2.0.6 plants: twigs seen edge-on fade away, softer and lighter shade inside the crowns and under the trees
import sys,os
D=sys.argv[1];s=open(D+'index.html',encoding='utf8').read()
AMB=os.environ.get('AMB','.42');LEAF=os.environ.get('LEAF','1.62')
def once(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:160]);s=s.replace(a,b)
# a strip of leaves that is seen from its edge would be a smear: it fades out, the twigs behind it take over
once(" vec4 t=texture(tL,vU);bool leaf=vC.b>.5;float a=t.a;if(leaf){"," vec4 t=texture(tL,vU);bool leaf=vC.b>.5;float a=t.a;vec3 card=normalize(cross(dFdx(vW),dFdy(vW)));if(leaf){")
once("*2048.)*.5))-.45)/w+.5,0.,1.);}else a=1.;","*2048.)*.5))-.45)/w+.5,0.,1.);if(vF<1.5)a*=smoothstep(.07,.33,abs(dot(card,normalize(cam.xyz-vW))));}else a=1.;")
# red-leaved trees keep a normal bark
once("vec3 alb=t.rgb*mix(vec3(1.),vT,leaf?1.:.4);","vec3 alb=t.rgb*mix(vec3(1.),abs(vT.r-vT.g)>.4&&!leaf?vec3(.8):vT,leaf?1.:.4);")
# tufts of grass in the colour of the lawn they stand on, not lighter than it
once("*mix(1.,clamp(g,.4,1.9),.35);}else if(leaf)","*mix(1.,clamp(g,.4,1.9),.35)*mix(1.,.70,1.-darkness())*mix(vec3(1.),vec3(.93,1.,.86),1.-darkness());}else if(leaf)")
# light inside the crown: leaves pass the light on to each other
once(" c+=alb*amb(n)*ao*(leaf?1.24:1.);"," float inner=leaf&&vF<1.5?mix(.36,1.,ao):ao;c+=alb*amb(n)*inner*(leaf?vF<1.5?mix(1.24,%s,(1.-darkness())):1.24:1.);"%LEAF)
once("  c+=alb*vec3(.043,.072,.034)*(1.-darkness())*ao;","  c+=alb*vec3(.050,.080,.036)*(1.-darkness())*mix(.45,1.,ao)*1.5;")
once(" vec3 c=alb*(sunC.rgb*nl*sh*mix(.6,1.,ao)+amb(n)*ao*1.12)"," vec3 c=alb*(sunC.rgb*nl*sh*mix(.6,1.,ao)+amb(n)*ao*mix(1.12,1.42,1.-darkness()))")
# summer noon: more light from the sky and the sunny ground in the shade
once("*vec3(.97,1.,1.06),.42*k)+k*vec3(.085,.074,.050)*(1.-abs(t))*.9;}","*vec3(.97,1.,1.06),.42*k)+k*vec3(.085,.074,.050)*(1.-abs(t))*.9;irradiance*=1.+%s*k;}"%AMB)
# the canopy map darkens the ground where no shadow map is drawn; by day the shadow map does that work already
once(" ao*=1.-.43*shelter;"," ao*=1.-mix(.43,.12,noonLight()*(1.-smoothstep(60.,110.,dist)))*shelter;")
once(" float w=max(0.,1.-a-c-v-l),ao=d2.g;"," float w=max(0.,1.-a-c-v-l),ao=mix(d2.g,1.,.58*noonLight());")
once("vec3 soil=mix(plant,vec3(.097,.070,.032)*(.76+n2.r*.42),wood);","vec3 soil=mix(plant,vec3(.097,.070,.032)*(.76+n2.r*.42)*(1.+.75*noonLight()*smoothstep(.2,.9,wood)),wood);")
once(" alb*=1.-.13*shelter;\n"," alb*=1.-.13*shelter*(1.-noonLight());\n")
open(D+'index.html','w',encoding='utf8').write(s);print('plants patched')

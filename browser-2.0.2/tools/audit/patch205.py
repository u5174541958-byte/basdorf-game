# audit 2.0.5: index.html of 2.0.4 -> 2.0.5
import sys
D=sys.argv[1] if len(sys.argv)>1 else '/home/claude/w205/browser-2.0.2/dist/'
s=open(D+'index.html',encoding='utf8').read()
def once(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]);s=s.replace(a,b)
once('<script src="yards.js?v=204"></script><script src="roads.js?v=204"></script>','<script src="fix.js?v=205"></script><script src="yards.js?v=205"></script><script src="roads.js?v=205"></script>')
# ---- repairs of the town mesh
once('  await Yards.load(this,map);this.alive();tick("Дворы и заборы");','  await Fix.load(this,map);this.alive();\n  await Yards.load(this,map);this.alive();tick("Дворы и заборы");')
once("   J.oldWalls=detail.walls;J.oldPaving=detail.pavingTris;extra.push(...detail.out)\n  }\n","   J.oldWalls=detail.walls;J.oldPaving=detail.pavingTris;extra.push(...detail.out)\n  }\n  const mend=Fix.tris(p,!!J.a.wr);if(mend)extra.push(mend);\n")
once("  const v=this.vao(own,buf,ix,20);toss(b);","  Fix.shift(p,!!J.a.wr,buf,buf.byteLength/20-(mend?mend.tri.length*3:0),ix);\n  const v=this.vao(own,buf,ix,20);toss(b);")
once("  for(const [ch,at,values] of this.map.roadPass?.[J.c.join(',')]||[])a.set(values,ch*n2+at);\n","  for(const [ch,at,values] of this.map.roadPass?.[J.c.join(',')]||[])a.set(values,ch*n2+at);\n  Fix.ground(J.c.join(','),a,n2);\n")
# ---- depth: 1 at the eye, 0 far away, 32 bit floating point
once(" compile(){const T={"," compile(){const gl=this.gl,rz=this.rz=Fix.depth(gl,this.smp),turn=(t,a,b)=>rz?t.replace(a,b):t;const T={")
once("sky:[VS_SKY,FS_SKY]","sky:[turn(VS_SKY,'.99999','0.'),FS_SKY]");once("out:[VS_CUBE,FS_OUT]","out:[VS_CUBE,turn(FS_OUT,'precision highp float;','#define TURNED\\nprecision highp float;')]")
once("""float depthAt(vec2 uv){
 float z=texture(tP,clamp(uv,uK.zw,uK.xy-uK.zw)).x;
 return .12/(1.-z*(1.-uLens.x));
}""","""float depthAt(vec2 uv){
 float z=texture(tP,clamp(uv,uK.zw,uK.xy-uK.zw)).x;
#ifdef TURNED
 return .12/(z*(1.-uLens.x)+uLens.x);
#else
 return .12/(1.-z*(1.-uLens.x));
#endif
}""")
once("    float z=texture(tP,clamp(u,uK.zw,uK.xy-uK.zw)).r;\n","    float z=texture(tP,clamp(u,uK.zw,uK.xy-uK.zw)).r;\n#ifdef TURNED\n    z=1.-z;\n#endif\n")
once("T.r.push(rb(gl.RGBA8,gl.COLOR_ATTACHMENT0),rb(gl.DEPTH_COMPONENT24,gl.DEPTH_ATTACHMENT));","T.r.push(rb(gl.RGBA8,gl.COLOR_ATTACHMENT0),rb(this.rz?gl.DEPTH_COMPONENT32F:gl.DEPTH_COMPONENT24,gl.DEPTH_ATTACHMENT));")
once("gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,w,h);","gl.texStorage2D(gl.TEXTURE_2D,1,this.rz?gl.DEPTH_COMPONENT32F:gl.DEPTH_COMPONENT24,w,h);")
once("if(!this.ms&&!T.d)T.r.push(rb(gl.DEPTH_COMPONENT24,gl.DEPTH_ATTACHMENT));","if(!this.ms&&!T.d)T.r.push(rb(this.rz?gl.DEPTH_COMPONENT32F:gl.DEPTH_COMPONENT24,gl.DEPTH_ATTACHMENT));")
once("VP=mul(PR,V),F=this.fr;F.set(VP,0);","VP=mul(PR,V),F=this.fr,rz=this.rz;F.set(rz?mul(Fix.persp(cam.fov,W/H,.12,q.far*1.25),V):VP,0);")
once("gl.clearColor(.6,.7,.8,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.depthMask(true);","gl.clearColor(.6,.7,.8,1);if(rz){rz.clipControlEXT(rz.LOWER_LEFT_EXT,rz.ZERO_TO_ONE_EXT);gl.clearDepth(0)}gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.depthFunc(rz?gl.GEQUAL:gl.LEQUAL);gl.depthMask(true);")
once("gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-1,-3);","gl.enable(gl.POLYGON_OFFSET_FILL);if(rz)gl.polygonOffset(1,3);else gl.polygonOffset(-1,-3);")
once("  this.show(W,H,cam.fov)}","  if(rz){rz.clipControlEXT(rz.LOWER_LEFT_EXT,rz.NEGATIVE_ONE_TO_ONE_EXT);gl.clearDepth(1);gl.depthFunc(gl.LEQUAL)}\n  this.show(W,H,cam.fov)}")
# flat marks and stickers come 0.15 mm per metre towards the eye, so that they win against the surface they lie on
once("vU=vM>=33.&&vM<40.?clamp(uv,vec2(.00145),vec2(.99855)):aU;vC=aC;vT=iT;gl_Position=VP*vec4(vW,1.);}`;\nconst FS_OBJ=HEAD+LIGHT+`","vU=vM>=33.&&vM<40.?clamp(uv,vec2(.00145),vec2(.99855)):aU;vC=aC;vT=iT;gl_Position=VP*vec4(vW+(cam.xyz-vW)*uPull,1.);}`;\nconst FS_OBJ=HEAD+LIGHT+`")
once("const VS_OBJ=HEAD+SERVICE_PANE+`\n","const VS_OBJ=HEAD+SERVICE_PANE+`\nuniform float uPull;\n")
once("this.drawTown(cs,2);if(fs.length)","gl.uniform1f(uo.uPull,1.5e-4);this.drawTown(cs,2);if(fs.length)")
once("gl.depthMask(true);gl.disable(gl.BLEND);gl.disable(gl.POLYGON_OFFSET_FILL);\n  gl.disable(gl.CULL_FACE);const a2c=this.ms;","gl.depthMask(true);gl.uniform1f(uo.uPull,0);gl.disable(gl.BLEND);gl.disable(gl.POLYGON_OFFSET_FILL);\n  gl.disable(gl.CULL_FACE);const a2c=this.ms;")
# far away houses are drawn from both sides: their simple shells have openings
once("if(fs.length){gl.uniform1i(uo.uFar,1);this.drawTown(fs,0);gl.uniform1i(uo.uFar,0)}\n","if(fs.length){gl.uniform1i(uo.uFar,1);gl.disable(gl.CULL_FACE);this.drawTown(fs,0);gl.enable(gl.CULL_FACE);gl.uniform1i(uo.uFar,0)}\n")
# ---- plants (paused: PLANTS=1 puts the new trees and bushes in)
import os
if os.environ.get("PLANTS"):
    once("await Roads.prep(map);this.alive();this.buildGeo(openPart(raw));","await Roads.prep(map);await Plants.prep(map);this.alive();this.buildGeo(openPart(raw));")
    once("const gl=this.gl,n=J.a.mp[1]/3,pos=J.get('mp'),nm=J.get('mn'),uv=J.get('mu'),col=J.get('mc'),b=new ArrayBuffer(n*24)","const gl=this.gl,n=J.a.mp[1]/3,pos=J.get('mp'),nm=J.get('mn'),uv=J.get('mu'),col=J.get('mc');let b=new ArrayBuffer(n*24)")
    once("  const v=this.mod=this.mk('VertexArray');gl.bindVertexArray(v);","  let ids;[b,ids]=Plants.join(b,idx,J.models);\n  const v=this.mod=this.mk('VertexArray');gl.bindVertexArray(v);")
    once("gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,J.get('mi'),gl.STATIC_DRAW);const inst=v=>","gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ids,gl.STATIC_DRAW);const inst=v=>")
    once("blob=k=>{if(k==='x'+TJ.atlas)return Roads.picture();","blob=k=>{if(k==='x'+TJ.atlas)return Roads.picture();if(k==='leaf'&&Plants.on)return Plants.picture();")
if os.environ.get('PLANTS'):once('<script src="fix.js?v=205"></script>','<script src="fix.js?v=205"></script><script src="plants.js?v=205"></script>')
# ---- version
s=s.replace('2.0.4 WEB PREVIEW','2.0.5 WEB PREVIEW').replace('2.0.4 Web Preview','2.0.5 Web Preview').replace('Technical 2.0.4 — Web Preview','Technical 2.0.5 — Web Preview')
open(D+'index.html','w',encoding='utf8').write(s);print('patched',D,s.count('2.0.5'),s.count('2.0.4'))

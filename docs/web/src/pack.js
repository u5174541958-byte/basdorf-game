// ---------- texture compression for tablets and phones: ASTC 4x4, made on the graphics chip while loading. 16 bytes for 16 pixels instead of 64.
// Flag 4 gives the ground and roof photos the same tone as the 16 bit pictures on a computer.
// One line of colours per block. Opaque blocks: 8 steps on the line; blocks with transparency: 4 steps. End points 8 bit.
const FS_PACK=`#version 300 es
precision highp float;precision highp int;precision highp sampler2D;
uniform sampler2D tP,tF;uniform ivec4 uL;out uvec4 o;
vec3 enc(vec3 c){return mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));}
void main(){
 ivec2 b=ivec2(gl_FragCoord.xy)*4;vec4 p[16],m=vec4(0.),lo=vec4(255.),hi=vec4(0.);
 for(int i=0;i<16;i++){ivec2 q=min(b+ivec2(i&3,i>>2),uL.yz-1);vec4 c=texelFetch(tP,q,uL.x);if((uL.w&1)!=0)c.rgb=enc(c.rgb);c.a=(uL.w&8)!=0?texelFetch(tF,q,uL.x).r:(uL.w&2)!=0?c.a:1.;c*=255.;if((uL.w&4)!=0)c.rgb=max(c.rgb-vec3(3.5,1.5,3.5),0.)*vec3(1.0282,1.0119,1.0282);p[i]=c;m+=c;lo=min(lo,c);hi=max(hi,c);}
 m/=16.;bool al=lo.a<254.5;float N=al?3.:7.;mat4 C=mat4(0.);for(int i=0;i<16;i++){vec4 d=p[i]-m;C[0]+=d*d.x;C[1]+=d*d.y;C[2]+=d*d.z;C[3]+=d*d.w;}
 vec4 g=vec4(C[0][0],C[1][1],C[2][2],C[3][3]),v=g.x>=g.y&&g.x>=g.z&&g.x>=g.w?C[0]:g.y>=g.z&&g.y>=g.w?C[1]:g.z>=g.w?C[2]:C[3];
 for(int i=0;i<6;i++){vec4 q=abs(v);float k=max(max(q.x,q.y),max(q.z,q.w));if(k<1e-4)break;v=C*(v/k);}
 vec4 e0=m,e1=m;float l=dot(v,v);if(l>1e-6){v/=sqrt(l);float a=1e9,z=-1e9;for(int i=0;i<16;i++){float t=dot(p[i]-m,v);a=min(a,t);z=max(z,t);}e0=clamp(m+v*a,0.,255.);e1=clamp(m+v*z,0.,255.);}
 for(int k=0;k<2;k++){vec4 d=e1-e0;float q=dot(d,d);if(q<.5)break;float A=0.,B=0.,D=0.;vec4 X=vec4(0.),Y=vec4(0.);
  for(int i=0;i<16;i++){float w=floor(clamp(dot(p[i]-e0,d)/q,0.,1.)*N+.5)/N,u=1.-w;A+=u*u;B+=u*w;D+=w*w;X+=u*p[i];Y+=w*p[i];}
  float t=A*D-B*B;if(t<1e-3)break;e0=clamp((X*D-Y*B)/t,0.,255.);e1=clamp((Y*A-X*B)/t,0.,255.);}
 e0=floor(e0+.5);e1=floor(e1+.5);if(dot(e1.rgb,vec3(1.))<dot(e0.rgb,vec3(1.))){vec4 s=e0;e0=e1;e1=s;}
 vec4 d=e1-e0;float q=dot(d,d);uvec4 r=uvec4(0u),a=uvec4(e0),z=uvec4(e1);
 for(int i=0;i<16;i++){uint w=q<.5?0u:uint(floor(clamp(dot(p[i]-e0,d)/q,0.,1.)*N+.5));
  if(al)r.w|=(w&1u)<<uint(31-2*i)|(w>>1)<<uint(30-2*i);
  else for(int j=0;j<3;j++){int k=3*i+j;uint t=(w>>uint(j))&1u;if(k<32)r.w|=t<<uint(31-k);else r.z|=t<<uint(63-k);}}
 r.x=(al?0x18042u:0x10053u)|a.r<<17|z.r<<25;r.y=z.r>>7|a.g<<1|z.g<<9|a.b<<17|z.b<<25;r.z|=z.b>>7;if(al)r.z|=a.a<<1|z.a<<9;o=r;}`;
class Packer{
 constructor(G,max){const gl=this.gl=G.gl,s=max/4;this.x=G.astc;this.p=G.fin(G.prog(VS_CUBE,FS_PACK,{tP:15,tF:14}));this.va=gl.createVertexArray();this.t=gl.createTexture();gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,this.t);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA32UI,s,s);
  this.fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,this.fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.t,0);gl.bindFramebuffer(gl.FRAMEBUFFER,null);this.out=new Uint32Array(s*s*4)}
 // one level of a texture as compressed bytes; flags: 1 sRGB colour, 2 own transparency, 4 photo tone, 8 transparency from the picture al
 level(src,al,l,w,h,fl){const gl=this.gl,bw=w+3>>2,bh=h+3>>2;this.draw(src,al,l,w,h,fl);
  gl.readPixels(0,0,bw,bh,gl.RGBA_INTEGER,gl.UNSIGNED_INT,this.out);gl.bindVertexArray(null);gl.bindFramebuffer(gl.FRAMEBUFFER,null);return new Uint8Array(this.out.buffer,0,bw*bh*16)}
 draw(src,al,l,w,h,fl){const gl=this.gl,bw=w+3>>2,bh=h+3>>2;gl.bindFramebuffer(gl.FRAMEBUFFER,this.fb);gl.viewport(0,0,bw,bh);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.useProgram(this.p);gl.activeTexture(gl.TEXTURE14);gl.bindTexture(gl.TEXTURE_2D,al);gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,src);gl.uniform4i(this.p.u.uL,l,w,h,fl);gl.bindVertexArray(this.va);gl.drawArrays(gl.TRIANGLES,0,3)}
 // one level of src straight into the texture bound to a unit, at x,y. The bytes stay on the graphics chip, so nothing has to wait
 into(unit,src,l,s,x,y,fl){const gl=this.gl,b=s+3>>2,n=b*b*16;if(this.slow){const d=this.level(src,null,l,s,s,fl);gl.activeTexture(gl.TEXTURE0+unit);gl.compressedTexSubImage2D(gl.TEXTURE_2D,l,x,y,s,s,0x93B0,d);return}
  if(!this.pb){this.pb=gl.createBuffer();gl.bindBuffer(gl.PIXEL_PACK_BUFFER,this.pb);gl.bufferData(gl.PIXEL_PACK_BUFFER,128*128*16,gl.STREAM_COPY)}else gl.bindBuffer(gl.PIXEL_PACK_BUFFER,this.pb);this.draw(src,null,l,s,s,fl);gl.readPixels(0,0,b,b,gl.RGBA_INTEGER,gl.UNSIGNED_INT,0);gl.bindVertexArray(null);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindBuffer(gl.PIXEL_PACK_BUFFER,null);
  gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER,this.pb);gl.activeTexture(gl.TEXTURE0+unit);gl.compressedTexSubImage2D(gl.TEXTURE_2D,l,x,y,s,s,0x93B0,n,0);gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER,null)}
 free(){const gl=this.gl;if(this.pb)gl.deleteBuffer(this.pb);gl.deleteFramebuffer(this.fb);gl.deleteTexture(this.t);gl.deleteVertexArray(this.va);gl.deleteProgram(this.p);this.out=null}
}

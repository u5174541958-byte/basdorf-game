// lets a browser without ASTC show what a tablet would show: the blocks made by pack.js are unpacked again here.
(()=>{const P=WebGL2RenderingContext.prototype,L=[0,9,18,27,37,46,55,64],S=[0,21,43,64],U={0x93B0:0x8058,0x93D0:0x8C43};window.__pack=1;window.__astc={blocks:0,bad:0,bytes:0};
const wrap=(n,f)=>{const o=P[n];P[n]=function(...a){return f(this,o,a)}};
wrap('getExtension',(g,o,a)=>a[0]=='WEBGL_compressed_texture_astc'?{}:o.apply(g,a));
wrap('texStorage2D',(g,o,a)=>{a[2]=U[a[2]]||a[2];return o.apply(g,a)});wrap('texStorage3D',(g,o,a)=>{a[2]=U[a[2]]||a[2];return o.apply(g,a)});
const dec=(d,w,h)=>{const o=new Uint8Array(w*h*4),bw=w+3>>2,bh=h+3>>2,v=new DataView(d.buffer,d.byteOffset,d.byteLength);if(d.byteLength!=bw*bh*16)throw Error('size');__astc.bytes+=d.byteLength;
 for(let y=0;y<bh;y++)for(let x=0;x<bw;x++){const p=(y*bw+x)*16,a=v.getUint32(p,true),b=v.getUint32(p+4,true),c=v.getUint32(p+8,true),e=v.getUint32(p+12,true),al=(a&0x1ffff)==0x18042;__astc.blocks++;if(!al&&(a&0x1ffff)!=0x10053)__astc.bad++;
  const A=[a>>>17&255,b>>>1&255,b>>>17&255,al?c>>>1&255:255],B=[(a>>>25|b<<7)&255,b>>>9&255,(b>>>25|c<<7)&255,al?c>>>9&255:255];if(A[0]+A[1]+A[2]>B[0]+B[1]+B[2])__astc.bad++;
  for(let i=0;i<16;i++){const X=x*4+(i&3),Y=y*4+(i>>2);let w;if(al)w=S[(e>>>31-2*i&1)|(e>>>30-2*i&1)<<1];else{let t=0;for(let j=0;j<3;j++){const k=3*i+j;t|=(k<32?e>>>31-k&1:c>>>63-k&1)<<j}w=L[t]}const q=(Y*WW+X)*4;if(X<WW&&Y<HH)for(let k=0;k<4;k++)o[q+k]=A[k]*(64-w)+B[k]*w+32>>6}}
 return o};let WW=0,HH=0;
wrap('compressedTexSubImage3D',(g,o,a)=>{const[t,l,x,y,z,w,h,n,f,d]=a;WW=w;HH=h;g.texSubImage3D(t,l,x,y,z,w,h,n,g.RGBA,g.UNSIGNED_BYTE,dec(d,w,h))});
wrap('compressedTexSubImage2D',(g,o,a)=>{let[t,l,x,y,w,h,f,d,at]=a;WW=w;HH=h;const pb=g.getParameter(g.PIXEL_UNPACK_BUFFER_BINDING);
 if(typeof d=='number'){const u=new Uint8Array(d);g.getBufferSubData(g.PIXEL_UNPACK_BUFFER,at||0,u);d=u;g.bindBuffer(g.PIXEL_UNPACK_BUFFER,null)}
 g.texSubImage2D(t,l,x,y,w,h,g.RGBA,g.UNSIGNED_BYTE,dec(d,w,h));if(pb)g.bindBuffer(g.PIXEL_UNPACK_BUFFER,pb)})})();

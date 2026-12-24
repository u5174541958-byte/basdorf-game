// Movement and coverage of leaf cards, shared by foliage, its shadow and grass.
#ifndef BASDORF_LEAF_INCLUDED
#define BASDORF_LEAF_INCLUDED
sampler2D _Leaves,_LeafNormals;
float2 LeafUV(float2 uv){return float2(uv.x,1.-uv.y);}
// w world position, y height above the root, p position in the model, c vertex colour
float3 Sway(float3 w,float y,float3 p,float4 c){
 float t=_Time.y,h=saturate(y*.09);
 w.x+=sin(t*1.1+w.z*.13+w.x*.21)*.055*h*h+sin(t*3.3+p.x*3.1+p.y*2.3)*.022*c.g;
 w.z+=cos(t*.9+w.x*.17)*.05*h*h+sin(t*2.9+p.z*3.7+p.y)*.02*c.g;return w;
}
// alpha sharpened to one pixel; small mip levels get more coverage so that crowns do not thin out
float LeafCover(float a,float2 uv,bool leaf){
 float w=max(fwidth(a),.03),l=log2(max(max(length(ddx(uv)),length(ddy(uv)))*2048.,1e-4))*.5;
 return leaf?saturate((a*(1.+.35*max(0.,l))-.45)/w+.5):1.;
}
#endif

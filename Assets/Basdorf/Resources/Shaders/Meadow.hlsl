// Colour of lawns and meadows at a place: blades of grass and the ground between them share it.
#ifndef BASDORF_MEADOW
#define BASDORF_MEADOW
#include "Basdorf.hlsl"
Texture2D tQ;SamplerState samplertQ;
float3 MeadowTint(float2 p){
 float a=tQ.SampleLevel(samplertQ,p*.021,0.).r,b=tQ.SampleLevel(samplertQ,p.yx*.0061+.37,0.).g,c=tQ.SampleLevel(samplertQ,p*.11,0.).b;float dry=smoothstep(.42,.78,b*.62+a*.38),lush=smoothstep(.40,.72,a*.6+c*.4);
 float3 t=lerp(float3(.066,.108,.024),float3(.046,.092,.018),lush);t=lerp(t,float3(.118,.120,.042),dry*.50);return t*(.86+.28*c);
}
#endif

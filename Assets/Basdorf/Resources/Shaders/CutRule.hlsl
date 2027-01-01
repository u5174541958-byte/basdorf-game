// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
Texture2DArray tX;SamplerState samplertX;
void CutRule(float vM,float2 vU){int m=int(vM+.5);if(m==76||m==170)discard;float l=m==74?6.:m>32&&m<38?float(m-32):-1.;if(l>=0.&&tX.Sample(samplertX,float3(vU,l)).a<.4)discard;}

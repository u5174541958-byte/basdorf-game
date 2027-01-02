// The mirrors of the car show what a camera at the tail sees. _BfMir: middle of the left, inner and right glass in the world; _BfRear: half width and height of the picture at one metre, 1 = there is a picture.
#ifndef BF_MIRROR
#define BF_MIRROR
Texture2D tRear;float4 _BfMir[3],_BfRear,_BfRearX,_BfRearY,_BfRearZ;
/// w: a place on the glass. false: no mirror here, or nobody looks from the seat
bool Mirror(float3 w,float3 eye,out float3 c){
 c=0.;if(_BfRear.z<.5)return false;int k=0;float d=9.;[unroll]for(int i=0;i<3;i++){float e=distance(w,_BfMir[i].xyz);if(e<d){d=e;k=i;}}if(d>.32)return false;
 float3 at=_BfMir[k].xyz,to=normalize(_BfRearZ.xyz+_BfRearX.xyz*(k==0?.15:k==2?-.15:0.)+_BfRearY.xyz*(k==1?.045:.015)),n=normalize(normalize(eye-at)+to),v=normalize(w-eye),r=v-2.*dot(v,n)*n;float z=dot(r,_BfRearZ.xyz);if(z<.05)return false;
 float2 u=float2(dot(r,_BfRearX.xyz)/(z*_BfRear.x),dot(r,_BfRearY.xyz)/(z*_BfRear.y))*.5+.5;c=tRear.SampleLevel(sampler_LinearClamp,saturate(u),0.).rgb*.92;return true;
}
#endif

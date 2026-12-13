// SPDX-License-Identifier: GPL-3.0-or-later
// Reconstruct the camera ray from the unjittered world transform and each
// shutter sample's projection. The sun map tests visibility along that ray.
// Only the offline plate camera pays for the 28 stratified steps.
export const scattering = /* glsl */ `
#include <packing>
uniform mat4 sunFromEye,worldFromEye,invLens;
uniform sampler2D sunlight;
uniform vec3 sunColor,sunDir;
uniform float dust,phaseShift;
vec3 airLight(float z){
  vec3 v=(invLens*vec4(st*2.-1.,1.,1.)).xyz;
  vec3 ray=normalize((worldFromEye*vec4(v,0.)).xyz);
  float mu=clamp(dot(ray,sunDir),0.,1.);
  float path=min(100.,z*length(v)/max(.01,-v.z));
  vec3 from=sunFromEye[3].xyz;
  vec3 stepRay=(sunFromEye*vec4(normalize(v)*path,0.)).xyz;
  vec3 sunRay=(worldFromEye*vec4(normalize(v)*path,0.)).xyz;
  float pathStart=worldFromEye[3].z;
  float lit=0.;
  float r=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+phaseShift);
  for(int i=0;i<28;i++){
    float t=(float(i)+r)/28.;
    vec3 q=from+t*stepRay;
    float height=pathStart+t*sunRay.z;
    float air=exp(-.097*max(0.,height-1.));
    float cover=1.-smoothstep(.445,.5,max(abs(q.x-.5),abs(q.y-.5)));
    float s=unpackRGBAToDepth(texture2D(sunlight,clamp(q.xy,.0001,.9999)));
    lit+=air*mix(.4,step(q.z-.00003,s),cover);
  }
  float phase=.12+mu*mu*(.22+pow(mu,9.)*.57);
  return sunColor*dust*phase*lit*(1.-exp(-.021*path))/28.;
}
`

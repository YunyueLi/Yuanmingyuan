// SPDX-License-Identifier: GPL-3.0-or-later
// A shutter for the live application. Advance the world only once, integrate
// subpixel views before the display transform, then let the browser lay out
// text and controls once at their unshifted native positions.
export function shutter(cam,pass){
 const from=cam.clone(),to=cam.clone()
 let started=false
 const taps=[[.0625,-.1875],[-.0625,.1875],[.3125,.0625],[-.1875,-.3125],[-.3125,.3125],[-.4375,-.0625],[.1875,.4375],[.4375,-.4375]]
 const quad=[[-.125,-.375],[.375,-.125],[-.375,.125],[.125,.375]]
 return function(width,height,focus,stop,dust,count){
   to.copy(cam,false)
   const continuous=started&&from.position.distanceToSquared(to.position)<1.8&&
     from.quaternion.angleTo(to.quaternion)<.1&&Math.abs(to.fov-from.fov)<2.5
   const travel=continuous?from.position.distanceTo(to.position):0
   const rotation=continuous?from.quaternion.angleTo(to.quaternion):0
   const arc=rotation+travel/Math.max(focus,1)
   const pattern=count===8||arc>.0045?taps:quad
   const extent=arc>0?Math.min(.48,.0049/arc):0
   const n=pattern.length
   try{
    for(let k=0;k<n;k++){
      const f=continuous?extent*(n-1-k)/(n-1):0
      cam.position.lerpVectors(to.position,from.position,f)
      cam.quaternion.slerpQuaternions(to.quaternion,from.quaternion,f)
      cam.fov=to.fov+(from.fov-to.fov)*f
      cam.updateProjectionMatrix()
      cam.projectionMatrix.elements[8]+=2*pattern[k][0]/width
      cam.projectionMatrix.elements[9]+=2*pattern[k][1]/height
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
      const mm=18/(cam.aspect*Math.tan(Math.PI*cam.fov/360))
      pass(width,height,focus,mm,stop,false,k,n,dust)
    }
   }finally{
    cam.position.copy(to.position);cam.quaternion.copy(to.quaternion)
    cam.fov=to.fov;cam.updateProjectionMatrix();cam.updateMatrixWorld()
   }
   from.copy(to,false);started=true
   return n
 }
}

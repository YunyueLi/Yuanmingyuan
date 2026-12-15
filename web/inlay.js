// SPDX-License-Identifier: GPL-3.0-or-later
// North-up inset. Engraving and enamel are separate from the live survey canvas.
const NS='http://www.w3.org/2000/svg'
const point=(r,a)=>[r*Math.sin(a),-r*Math.cos(a)].map(x=>x.toFixed(3)).join(' ')
function compass(){
 const svg=document.createElementNS(NS,'svg')
 svg.setAttribute('viewBox','-130 -130 260 260')
 svg.classList.add('engraved')
 svg.setAttribute('aria-hidden','true')
 let body='<defs><linearGradient id="brassEdge" gradientUnits="userSpaceOnUse" x1="-33" y1="-108" x2="37" y2="107"><stop stop-color="#fff4cf"/><stop offset=".28" stop-color="#d6ae6e"/><stop offset=".64" stop-color="#a47440"/><stop offset=".88" stop-color="#ffe6ac"/><stop offset="1" stop-color="#d4b57e"/></linearGradient></defs>'
 body+='<g fill="none"><circle r="104" stroke="#162826" stroke-width="15"/><circle r="104" stroke="url(#brassEdge)" stroke-width="10" opacity=".15"/><g stroke="url(#brassEdge)"><circle r="97" stroke-width="2.2"/><circle r="100" stroke-width=".7"/><circle r="110" stroke-width="2"/><circle r="114" stroke-width=".8" opacity=".9"/>'
 let marks=''
 for(let i=0;i<120;i++){
   const a=i*Math.PI/60
   marks+='M'+point(i%10===0?98:i%5===0?100:104,a)+'L'+point(108.5,a)
 }
 body+='<path d="'+marks+'" stroke="#ead09b" stroke-width="1.15"/>'
 for(let i=0;i<12;i++){
   const major=i%3===0
   body+='<g transform="rotate('+i*30+')"><path d="M0 -98l5.4-8L0 '+(major?-120:-114)+'l-5.4 '+(major?14:8)+'Z" fill="#1c3230" stroke="#e3c48a" stroke-width="1.35"/><path fill="'+(i===0?'#e58d66':'#f4d69a')+'" stroke="none" d="M0-102l2.3-4-2.3-6-2.3 6Z"/></g>'
 }
 body+='</g></g>'
 svg.innerHTML=body
 return svg
}
// The petals echo the stepped lozenges at the corners of the hall lattice.
function badge(){
 return '<svg class="filigree" aria-hidden="true" viewBox="-48 -48 96 96"><g fill="none" stroke-width="1.2"><path class="enamel" d="M0-39 15-24H18V-21H21V-18H24L39 0 24 18H21V21H18V24H15L0 39 -15 24H-18V21H-21V18H-24L-39 0 -24-18H-21V-21H-18V-24H-15Z"/><path d="M-36-7 -7-36M7-36 36-7M36 7 7 36M-7 36 -36 7M-10-27Q0-20 10-27M-10 27Q0 20 10 27"/><path class="stone" d="M0-35 3-30 0-27 -3-30ZM-35 0 -30 3 -27 0 -30-3ZM35 0 30 3 27 0 30-3ZM0 35 3 30 0 27 -3 30Z" stroke="none" fill="currentColor"/></g></svg>'
}
export function dial(){
 stars()
 document.querySelector('.chart button').append(compass())
 for(const button of document.querySelectorAll('.ways button'))button.insertAdjacentHTML('afterbegin',badge())
}

// Aligned to the true horizontal and vertical diameters. Only the fine minute
// division turns. The four points and the eight smaller bezels stay aligned.
function stars(){
 let marks=''
 for(let i=0;i<12;i++){
   const equinox=i%3===0
   const star=equinox?'M0-267Q1-256 11-252Q1-249 0-236Q-1-249-11-252Q-1-256 0-267Z':'M0-258L4-252 0-246 -4-252Z'
   marks+='<g transform="rotate('+i*30+')">'
   if(equinox){
     marks+='<path d="M-16-246Q-9-244-4-237L0-225 4-237Q9-244 16-246M0-225V-198" stroke-width=".55"/>'
     marks+='<circle cy="-211" r="2.2" fill="#223737"/><path d="M-3-196 0-189 3-196Z" fill="currentColor" stroke="none"/>'
   }
   marks+='<path d="'+star+'" fill="#172822" stroke="#f6d392" stroke-width=".75"/><circle cy="-252" r="'+(equinox?2.8:1.45)+'" fill="#ffe4b1" stroke="none"/></g>'
 }
 document.getElementById('lodestars').innerHTML=marks
}

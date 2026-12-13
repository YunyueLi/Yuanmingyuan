// SPDX-License-Identifier: GPL-3.0-or-later
// Decorative metalwork is drawn at device resolution. The miniature plan stays north-up.
const NS='http://www.w3.org/2000/svg'
const arc=(r,ang)=>[r*Math.sin(ang*Math.PI/180),-r*Math.cos(ang*Math.PI/180)].map(a=>a.toFixed(3)).join(' ')
export function dial(){
 const svg=document.createElementNS(NS,'svg')
 svg.setAttribute('viewBox','-130 -130 260 260');svg.classList.add('engraved');svg.setAttribute('aria-hidden','true')
 let body='<defs><linearGradient id="bronze" x1="0" x2="0" y1="0" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#fff6cf"/><stop offset=".51" stop-color="#b58c4e"/><stop offset="1" stop-color="#f6dc9d"/></linearGradient></defs>'
 body+='<g fill="none" stroke="url(#bronze)"><circle r="104" stroke="#132427" stroke-opacity=".85" stroke-width="12"/><circle r="98" stroke-width="1.5"/><circle r="102" stroke-width=".75"/><circle r="110" stroke-width="1.05"/>'
 let lines=''
 for(let i=0;i<120;i++){
  lines+='M'+arc(i%10===0?99:i%5===0?102:104.7,i*3)+'L'+arc(108,i*3)
 }
 body+='<path d="'+lines+'" stroke-width=".88"/>'
 for(let i=0;i<12;i++){
   if(!i)continue
   body+='<g transform="rotate('+i*30+')"><path fill="#213331" d="M0-98l4-8 -4-10 -4 10Z"/><path d="M0-101l1.7-5 -1.7-5 -1.7 5Z" fill="#ffe8ac" stroke="none"/></g>'
 }
 body+='<g transform="rotate(195)"><path d="M-18-110L-5-112 0-119 5-112 18-110" fill="none"/></g></g>'
 svg.innerHTML=body;document.querySelector('.chart button').append(svg)
 for(const button of document.querySelectorAll('.ways button')){
  button.insertAdjacentHTML('afterbegin','<svg viewBox="-50 -50 100 100" aria-hidden="true" class="filigree"><g stroke="currentColor" fill="none" stroke-width="1.2"><path d="M-41 0 -25-15 -22-15 -19-22 -15-22 0-41 15-22 19-22 22-15 25-15 41 0 25 15 22 15 19 22 15 22 0 41 -15 22 -19 22 -22 15 -25 15Z"/><path d="M-40-9L-9-40 M9-40L40-9 M40 9L9 40 M-9 40L-40 9"/><path d="M-9-35Q0-27 9-35M-9 35Q0 27 9 35"/></g></svg>')
 }
}

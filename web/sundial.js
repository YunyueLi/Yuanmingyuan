// SPDX-License-Identifier: GPL-3.0-or-later
// Solar time for a midsummer study. Garden +Y is the project north, +X east.
// Declination and latitude are fixed estimates, not a reconstruction of weather.
const by=id=>document.getElementById(id)
const phases='子丑寅卯辰巳午未申酉戌亥'
const marks=[0,300,405,540,720,900,1035,1140,1230,1440]
const sky=[
 [0,.32,.31,0xf0ac85,0x96b8de,0x514c51,0x3c536a,.0038,1,0],
 [.32,.77,.6,0xffc687,0xb5cedc,0x968385,0xd6b7a7,.007,.34,.73],
 [2.81,1.28,.54,0xffd798,0xc7dcec,0xe0bd95,0xd2d2c9,.004,0,.52],
 [3.97,1.12,.24,0xffebc9,0xc7e2fd,0xfcc99c,0xdadbd1,.0024,0,0],
 [4.28,1.24,.01,0xffefd4,0xc7e2fd,0xf4d4ab,0xc5d7de,.0019,0,0],
 [4.0,1.17,.32,0xffe3b3,0xc3dff9,0xfcd19f,0xd6d6cd,.00224,0,0],
 [4.09,1.17,.88,0xffce88,0xbed7f2,0xf5b889,0xe3cdac,.00291,0,0],
 [.49,.72,1,0xff9152,0x9faecd,0xe6ac84,0xc49b84,.00348,.37,0],
 [0,.37,.41,0xd1dfff,0x98b9ea,0x715e60,0x41566d,.00376,1,0],
 [0,.32,.31,0xf0ac85,0x96b8de,0x514c51,0x3c536a,.0038,1,0]]
const clip=x=>Math.min(1,Math.max(0,x))
function smooth(x){x=clip(x);return x*x*(3-2*x)}
export const hoursLabel=minute=>phases[Math.floor((minute+60)/120)%12]+'时　'+[Math.floor(minute/60)%24,Math.floor(minute)%60].map(n=>String(n).padStart(2,'0')).join('∶')
export function sunAt(minute){
 const h=(minute/720-1)*Math.PI,d=.358,phi=.698
 const sn=Math.sin,cs=Math.cos
 const axis=[-cs(d)*sn(h),cs(phi)*sn(d)-sn(phi)*cs(d)*cs(h),sn(phi)*sn(d)+cs(phi)*cs(d)*cs(h)]
 let i=1
 while(marks[i]<minute&&i<marks.length-1)i++
 const q=smooth((minute-marks[i-1])/(marks[i]-marks[i-1]))
 const mix=(a,b)=>a+(b-a)*q
 const n=j=>mix(sky[i-1][j],sky[i][j])
 const rgb=j=>[16,8,0].reduce((a,s)=>a+(Math.round(mix((sky[i-1][j]>>s)&255,(sky[i][j]>>s)&255))<<s),0)
 return {axis,sun:n(0)*smooth(axis[2]/.082),bounce:n(1),amber:n(2),color:rgb(3),sky:rgb(4),earth:rgb(5),fog:rgb(6),haze:n(7),dusk:n(8),mist:n(9)}
}
export function sundial(change){
 const panel=by('sundial'),slider=by('sunTime'),play=by('passDay')
 const dial=by('sunFace')
 const clock={minute:null,running:false,state:null,open:()=>panel.open}
 // The miniature arc follows the actual solar elevation rather than a linear clock.
 const path=m=>[24+m*552/1440,52-43*sunAt(m).axis[2]]
 let lines=''
 for(let i=0;i<=96;i++){
    const x=24+i*5.75
    lines+='<path d="M'+x+' 88v-'+(i%8===0?10:i%4===0?6:2.8)+'" opacity="'+(i%4===0?.92:.55)+'"/>'
    if(i%8===0)lines+='<text x="'+x+'" y="110" fill="currentColor" stroke="none">'+phases[i/8%12]+'</text>'
 }
 dial.innerHTML='<defs><linearGradient id="dayBand"><stop stop-color="#a0b2da"/><stop offset=".215" stop-color="#e19964"/><stop offset=".5" stop-color="#fff4c3"/><stop offset=".792" stop-color="#e19964"/><stop offset="1" stop-color="#a0b2da"/></linearGradient></defs>'+
   '<g fill="none" stroke="currentColor" stroke-width=".82"><path d="M13 52h574" opacity=".32" stroke-dasharray="2,4"/>'+lines+
   '<path d="M'+Array.from({length:97},(_,i)=>path(i*15).join(',')).join('L')+'" stroke-width="1.6" stroke="url(#dayBand)"/>'+
   '<path id="plumb" stroke-dasharray="1 3"/><g id="disc"><circle r="6" fill="currentColor"/><circle r="9" opacity=".7"/><circle r="12" opacity=".2"/></g><path id="needle" fill="currentColor"/></g>'
 function update(){
   const m=clock.minute
   if(m===null)return
   const [x,y]=path(m)
   slider.value=m;slider.setAttribute('aria-valuetext',hoursLabel(m))
   by('sunReading').textContent=hoursLabel(m)
   by('disc').setAttribute('transform','translate('+x+' '+y+')')
   by('plumb').setAttribute('d','M'+x+' '+y+'V89')
   by('needle').setAttribute('d','M'+(x-3.4)+' 90h6.8l-3.4 4Z')
   play.setAttribute('aria-pressed',String(clock.running))
   play.textContent=clock.running?'停驻此刻':'昼夜流转'
 }
 function set(minute,advance=false){
    if(!Number.isFinite(minute)||minute<0||minute>=1440){
      clock.state=clock.minute=null;clock.running=false;return
    }
    clock.running=advance;clock.minute=minute;clock.state=sunAt(minute)
    if(panel.open)update()
    change(clock.state,hoursLabel(minute))
 }
 slider.oninput=()=>set(+slider.value)
 play.onclick=()=>set(clock.minute,!clock.running)
 for(const btn of panel.querySelectorAll('[data-minute]'))btn.onclick=()=>set(Number(btn.dataset.minute))
 clock.show=id=>{
   panel.showModal()
   if(clock.minute===null)set([1035,1245,493,720,355,840][id])
   update();slider.focus({preventScroll:true})
 }
 clock.step=dt=>{
   if(!clock.running)return
   set((clock.minute+dt*5)%1440,true)
 }
 clock.set=set
 return clock
}

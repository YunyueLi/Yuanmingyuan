// SPDX-License-Identifier: GPL-3.0-or-later
// Shared scale for the sun arc, camera, and cinema transport. Updating a readout
// from a moving camera or the media clock does not send a second input event.
;(() => {
  for (const el of document.querySelectorAll('[role=slider][data-scale]')) {
    const low = Number(el.getAttribute('aria-valuemin'))
    const step = Number(el.dataset.step || 1)
    let high = Number(el.getAttribute('aria-valuemax')), value
    function set(raw) {
      const x = Number(raw)
      if (!Number.isFinite(x)) return
      const n = Math.max(low, Math.min(high, +(low + step * Math.round((x-low)/step)).toFixed(6)))
      if (n === value) return
      value=n
      el.setAttribute('aria-valuenow',String(n))
      el.style.setProperty('--level',(n-low)*100/(high-low)+'%')
      if (el.dataset.scale==='angle'||el.dataset.scale==='exposure') {
        const text = el.dataset.scale==='angle' ? n.toFixed(1)+'°' : (n>0?'+':'')+n.toFixed(2)+' EV'
        document.getElementById(el.id+'Read').textContent=text
        el.setAttribute('aria-valuetext',text)
      }
    }
    Object.defineProperties(el,{
      value:{get:()=>String(value),set},
      max:{get:()=>high,set:n=>{
        if (!Number.isFinite(+n)||+n<=low) return
        high=+n;el.setAttribute('aria-valuemax',String(n))
        const current=value;value=undefined;set(current)
      }}
    })
    set(el.getAttribute('aria-valuenow')??low)
    function change(x){
      const previous=value
      set(x)
      if(value!==previous)el.dispatchEvent(new Event('input',{bubbles:true}))
    }
    function drag(e) {
      const r=el.getBoundingClientRect(),pad=Number(el.dataset.pad||0)
      change(low+(high-low)*(e.clientX-r.left-pad)/Math.max(1,r.width-2*pad))
    }
    el.addEventListener('pointerdown',e=>{
      if(!e.isPrimary||e.button!==0)return
      e.preventDefault();el.focus({preventScroll:true});el.setPointerCapture(e.pointerId);drag(e)
    })
    el.addEventListener('pointermove',e=>{if(el.hasPointerCapture(e.pointerId))drag(e)})
    el.addEventListener('pointerup',e=>{
      if(el.hasPointerCapture(e.pointerId)){drag(e);el.releasePointerCapture(e.pointerId)}
    })
    el.addEventListener('keydown',e=>{
      if(e.altKey||e.metaKey||e.ctrlKey)return
      const stepSize=e.shiftKey?step*10:step
      const next={ArrowRight:value+stepSize,ArrowUp:value+stepSize,ArrowLeft:value-stepSize,ArrowDown:value-stepSize,Home:low,End:high,PageUp:value+10*stepSize,PageDown:value-10*stepSize}
      if(Object.hasOwn(next,e.key)){e.preventDefault();e.stopPropagation();change(next[e.key])}
    })
  }
})()

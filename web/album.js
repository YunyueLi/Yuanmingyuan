'use strict'
const $=id=>document.getElementById(id)
const $$=selector=>Array.from(document.querySelectorAll(selector))
const available=window.photographs
const num=n=>String(n).padStart(2,'0')
const icon=n=>'<svg aria-hidden="true"><use href="#'+n+'"/></svg>'
// The HTML entry point pins the player, pictures and films to one release.
const revision=window.gardenEdition?.revision?'?v='+window.gardenEdition.revision:new URL(document.currentScript.src).search
const previewOnly=document.body.hasAttribute('data-lite')
const online=document.body.hasAttribute('data-stream')
const preview=id=>'preview/'+id+'.webp'+revision
const still=id=>previewOnly?preview(id):'gallery/'+id+'.png'+revision
const tiny=id=>'web/plates/'+id+'.jpg'+revision
const album=['圆明园','万方安和'], annex=['圆明园','东岸值房']
const records=[
 ['dusk-27','柳岸初灯',30,album,'水殿','小舟泊在南阶下。隔着柳梢，廊灯的倒影一直落到荷丛里。'],
 ['27','东南岸',27,album,'水殿','顺着垂柳望向码头，石阶旁是万方安和朝南的明间。'],
 ['24','南池',40,album,'水殿','船行到池心，西一路的山墙和南一路的正面便能一眼望尽。'],
 ['2','屋脊',26,album,'水殿','三十三间屋宇连成一体。四翼从中宇伸出，各自向一侧转折。'],
 ['扇面湖','扇面湖',33,['圆明园','前湖'],'湖山','从东南上空看湖形。一道斜堤由南向北穿过水面，远处是大宫门。两岸依图推定。'],
 ['斜堤','斜堤',31,['圆明园','前湖'],'湖山','沿御路走向湖汊。堤上的弯折把宫门广场藏在柳荫之后。'],
 ['西岸','西岸',35,['圆明园','前湖'],'湖山','前湖诗碑立在西岸。碑址和须弥座参照旧照与文献推定，所录诗句以楷体代书。'],
 ['东荷','东荷',75,['圆明园','前湖'],'湖山','由斜堤下到东侧浅水，看岸草和荷丛之间留出的水道。'],
 ['扇湖风荷','扇湖风荷',78,['圆明园','前湖'],'湖山','东湖的浅滩上，一朵新荷刚刚露出花心。'],
 ['大宫门','大宫门',27.6,['圆明园','宫门区'],'宫苑','御道两边各守一狮。低处的日光擦过檐下的旋子彩画，石缝里的湿气还未散尽。'],
 ['出入贤良','出入贤良门',35,['圆明园','内御河'],'宫苑','御河在前朝两重门之间略向北弯。沿石桥北行，正对出入贤良门。'],
 ['正大光明','正大光明',26.8,['圆明园','前朝'],'宫苑','沿明间御路看正殿，月台上的铜炉与檐柱分列两侧。'],
 ['御座团龙','御座团龙',52,['圆明园','正大光明'],'宫苑','从东侧近看团龙、绣套与羽屏。装饰取意于同类清宫陈设。'],
 ['殿内宝座','殿内宝座',21.9,['圆明园','正大光明'],'宫苑','踏上月台进殿，循明间中轴望向宝座和座后的屏风。'],
 ['奉三无私','奉三无私',25,['圆明园','九洲清晏'],'宫苑','穿过前殿，在九洲清晏中路的第二进停下。'],
 ['蓬岛瑶台','蓬岛瑶台',33,['圆明园','福海'],'湖山','从福海南面临水望去，楼阁在三岛之间错落展开。'],
 ['方壶胜境','方壶胜境',33.2,['圆明园','福海'],'湖山','舟近北岸，先见迎薰亭的石阶探入水中，再往上才是层层殿宇。'],
 ['引桥','凝祥亭与引桥',31,['圆明园','方壶胜境'],'湖山','从西侧水面看三孔石桥，近岸亭子与对面楼廊错开。'],
 ['方一桥','方一桥',29,['圆明园','方壶胜境'],'湖山','从石桥北埠向东看，桥栏拾级转折，湖石间长出一片湿地草木。'],
 ['方一桥水口','西桥水口',25,['圆明园','方壶胜境'],'湖山','移至水口西侧。单券从两岸拱起，券面按半径砌筑，券背条石错缝相接。'],
 ['桥下','券下回望',24,['圆明园','方壶胜境'],'湖山','贴着水面向东看。石券压低了视野，桥洞框住岸上的宫墙和檐角。'],
 ['汀芷','汀芷',31,['绮春园','鉴碧亭'],'湖山','顺着蒲穗和红蓼之间的水隙看向方亭。'],
 ['海岳湖面','海岳南埠',43,['长春园','湖心'],'湖山','从湖上看南面泊岸处，越过石阶，两重圆台逐层抬高。'],
 ['海岳开襟','海岳开襟',43,['长春园','西湖'],'湖山','双重圆坛托起方楼，第三层的十字脊在四面都能看见山花。'],
 ['檐铃','檐铃',69.0,['长春园','海岳开襟'],'湖山','从东南角仰望悬在檐下的风铎。形制据清代同类实物推演。'],
 ['铜铎云纹','铜铎云纹',84,['长春园','海岳开襟'],'湖山','贴近铃壁看铜色、云纹和透孔。远处的湖光从孔间穿过。'],
 ['海晏堂','海晏堂',22.2,['长春园','西洋楼'],'西洋楼','正门开在二楼，弧形石阶左右分开，围合十二时辰水法。'],
 ['大水法','大水法',22.8,['长春园','西洋楼'],'西洋楼','从观水法御座前向北看，鹿角喷泉之后是石龛下的七级跌水。'],
 ['鉴碧亭','鉴碧亭',42,['绮春园','鉴碧亭'],'湖山','临水的重檐方亭立在岛上，四边廊下都能回望湖岸。'],
 ['12','南码头',44,album,'水殿','石阶正对栏杆开口。从水面拾级而上，可以望见匾下的明间。'],
 ['18','回纹',34,album,'水殿','廊外是荷塘，廊内的隔扇把日影投到脚下。'],
 ['4','南明间',25,album,'水殿','屏座朝南，案前陈放着香炉和笔筒。'],
 ['20','书斋',30,album,'水殿','绕到明间一侧，折屏背后还能看见隔水的廊柱。'],
 ['31','圆光罩',29,album,'水殿','从北连宇回望中宇，圆光罩框住座屏背面。'],
 ['6','莲房',73,album,'水殿','码头西南，花瓣舒展，旁边的莲房已经结实。'],
 ['47','东岸值房',33,annex,'东岸','北房、抱厦和两侧值房围合成院。南面的高圆窗与院门错开。'],
 ['41','入院',27,annex,'东岸','从板桥外折向南门，打开的门扇框住北房的窗格。'],
 ['48','午茶',63,annex,'东岸','榆木桌上的提梁壶和白釉小盏，取意于值房的日用起居。'],
 ['dusk-37','舟中',18,album,'水殿','坐在小舟上回望明间，缆桩与盘绳近在眼前。'],
 ['dusk-18','夜廊',34,album,'水殿','天色渐暗，纱灯照亮隔扇，栏杆外还能辨出荷叶。'],
 ['三园','三园山水',26,['圆明三园','地形研究'],'湖山','从南面俯瞰咸丰年间的三园布局。福海居中，长春园在东，绮春园在东南。未建景区只呈现山水与林地，园外接续现代西山高程。'],
 ['京西山水','京西山水',33,['圆明三园','西山'],'湖山','由东向西，越三园看清漪园与西山。远山采用现代地形，湖岸、田野与配植为推演。'],
 ['庭柏','寺院四进',24,['绮春园','正觉寺'],'宫苑','从寺前东南侧回看，山门、天王殿、正殿、文殊亭与最上楼沿中路展开。'],
 ['正觉寺','正觉寺',29,['绮春园','正觉寺'],'宫苑','从寺前横路进山门，东西钟鼓楼夹着通向天王殿的石道。'],
 ['正觉殿','正觉殿',26,['绮春园','正觉寺'],'宫苑','七间正殿，后有抱厦。依建筑史研究推作单檐庑殿，瓦色为推演。'],
 ['文殊亭','文殊亭',23,['绮春园','正觉寺'],'宫苑','绕出抱厦，在高台上看八角重檐。亭内无内柱，南北隔扇各开两扇。'],
 ['殊像阁','殊像阁',10.1,['绮春园','正觉寺'],'宫苑','由南面隔扇向北望，青狮、莲台和背光居中。超广角用于辨认亭内的空间关系。'],
 ['骑狮文殊','骑狮文殊',14.26,['绮春园','正觉寺'],'宫苑','从东南侧仰看宝冠与火焰背光。姿态和尺度依据园方研究报告推演，两胁侍尚缺。'],
 ['绮春园宫门','绮春园宫门',35,['绮春园','新宫门'],'宫苑','从宫门外的西南角望向明间。门前的甬路和石阶，通往门内的月牙河。'],
 ['月牙河','月牙河',26,['绮春园','宫门内'],'宫苑','从桥西看二宫门。宫墙绕河而行，中央一座石桥贯通两重门。另有三桥图样。'],
 ['迎晖殿','迎晖殿',19,['绮春园','前朝'],'宫苑','走出门屋，月台前的石铺庭院豁然开阔。两旁游廊转入后院。'],
 ['堂内','迎晖殿内',30,['绮春园','迎晖殿'],'宫苑','透过前檐隔扇看花鸟座屏和帷幔。殿内陈设依同类清宫实物推演。'],
 ['水车房','水车房',25,['长春园','蓄水楼'],'西洋楼','循铜管进入东端操作房。地面留出水池，阀组和齿轮是依据同时代机械的演示。'],
 ['汲水轮','木齿交接',46,['长春园','水车房'],'西洋楼','水平主轮沿轮缘植入木齿，咬合立轮带动提杆。一周之中，立轮转过两周。'],
 ['锡海','锡海',43,['长春园','蓄水楼'],'西洋楼','从东面高处沿池望去。锡海高过兽首，借水面落差为喷泉供水。'],
 ['午马','午马',53,['长春园','海晏堂'],'西洋楼','精炼红铜铸成的马首，衬着白石雕刻的衣褶。午时，水从口中喷向池心。'],
 ['丑牛','丑牛',55,['长春园','海晏堂'],'西洋楼','从侧前方看鼻翼、眼睑与犄角。铜色、石身和接缝是展示推演。'],
 ['水力钟','十二时辰',22,['长春园','海晏堂'],'西洋楼','从池沿看生肖分列两侧。进入行游后可选择一个时辰，观察单首喷水。'],
 ['东夹道','东夹道',33,['圆明园','大宫门'],'宫苑','转过八字墙，横向的夹道从砖门内向东伸展。两侧小门分别开向南北院。'],
 ['杏岛木桥','杏岛木桥',26,['圆明园','杏花春馆'],'湖山','沿东南堤离开水殿，隔水的一座木桥把小径接到杏花春馆。'],
 ['涧壑余清','涧壑余清',31,['圆明园','杏花春馆'],'湖山','隔着门前池水看向首院，进门可见春雨轩。'],
 ['春雨轩','春雨轩',24,['圆明园','杏花春馆'],'宫苑','穿入门屋，庭院四面被回廊和正轩围合。'],
 ['蕙气清阴','蕙气清阴',28,['圆明园','春雨轩'],'宫苑','入轩侧望，窗棂之间的光落在室内。陈设和木作按同类建筑推演。'],
 ['藤岸','藤岸',44,album,'水殿','从南池贴水回望西岸。藤叶从石缝向下垂生，苇丛后是柳树和林下灌木。'],
 ['叶式洗','叶式洗',55,['圆明园','春雨轩'],'宫苑','卷曲叶缘围住一泓清水。参照故宫藏清乾隆仿哥釉叶式洗，原物与此处并无确证联系。'],
 ['荷心','荷心',116,album,'水殿','荷瓣间能看见细密的花药和淡黄色的花托。'],
 ['青房','青房',117,album,'水殿','花瓣落后，长大的莲房里，青色果实从孔隙间露出。'],
 ['荷汀并影','荷汀并影',82,album,'水殿','一枝正开，一枝已结青房。两根长梗从南池西缘的水下斜出。'],
 ['荷脉','荷脉',85,album,'水殿','细脉从叶柄相接处散开。水聚成珠，叶脉随叶面起伏。'],
 ['dusk-24','薄暮',40,album,'水殿','回到南池，一盏盏廊灯在水面留下长短不一的倒影。']
].filter(([id])=>Object.hasOwn(available,id))
const reduced=matchMedia('(prefers-reduced-motion:reduce)')
const scrollMode=()=>reduced.matches?'instant':'smooth'
const strip=$('strip'),viewer=$('inspect'),picker=$('picker'),movie=$('movie'),cinema=$('cinema')
let active=0,flight=0,quietTimer,noticeTimer,filter='全部',fullOwner=false
let zoom=1,panX=0,panY=0,drag=null
function notice(text){
 $('notice').textContent=text;$('notice').hidden=false
 clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('notice').hidden=true,2800)
}
function mark(buttons,index){
 buttons.forEach((b,i)=>i===index?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current'))
}
function makeButton(label,callback){
 const b=document.createElement('button')
 b.setAttribute('aria-label',label);b.title=label;b.onclick=callback;return b
}
// Deep links to the cinema need neither the still nor the thumbnail strip until dismissal.
let pendingAlbum=['#premiere','#film','#water','#springs'].includes(location.hash)
const thumbs=records.map(([id,name],i)=>{
 const b=makeButton('第 '+(i+1)+' 幅《'+name+'》',()=>choose(i))
 const im=new Image();if(!pendingAlbum)im.src=tiny(id);im.alt='';im.draggable=false
 b.className='thumb';b.append(im);strip.append(b);return b
})
function align(smooth=true){
 const thumb=thumbs[active]
 if(!thumb)return
 const box=thumb.getBoundingClientRect(),shell=strip.getBoundingClientRect()
 if(box.right>=shell.right-5||box.left<=shell.left+5){
  strip.scrollBy({left:box.left-shell.left+(box.width-shell.width)/2,behavior:smooth?scrollMode():'instant'})
 }
}
function reelControls(){
 $('leftStrip').disabled=strip.scrollLeft<2
 $('rightStrip').disabled=strip.scrollLeft+strip.clientWidth>=strip.scrollWidth-2
}
strip.onscroll=reelControls
for(const [btn,amount] of [['leftStrip',-.78],['rightStrip',.78]]){
 $(btn).onclick=()=>strip.scrollBy({left:strip.clientWidth*amount,behavior:scrollMode()})
}
strip.addEventListener('wheel',e=>{
 if(Math.abs(e.deltaY)<=Math.abs(e.deltaX))return
 e.preventDefault();strip.scrollLeft+=e.deltaY
},{passive:false})
function choose(i,save=true){
 if(pendingAlbum){
  pendingAlbum=false
  thumbs.forEach((b,j)=>b.firstChild.src=tiny(records[j][0]))
 }
 active=(i+records.length)%records.length
 const [id,name,mm,[garden,site],,text]=records[active]
 if(save)history.replaceState(null,'','#photo-'+encodeURIComponent(id))
 const original=still(id),file=online?preview(id):original,caption=name+'。'+text,token=++flight
 $('title').textContent=name
 $('gardenName').textContent=garden
 $('siteName').textContent=site
 $('siteName').hidden=site===name
 $('description').textContent=text
 $('enterPhoto').href='index.html?still='+encodeURIComponent(id)
 $('lens').textContent=Number((available[id]||mm).toFixed(2))+' mm'
 $('currentPhoto').textContent=num(active+1)
 $('photoCount').textContent='共 '+records.length+' 幅'
 $('fullNumber').textContent=num(active+1)
 $('fullName').textContent=name
 $('save').href=$('original').href=original
 $('save').download=$('original').download=name+(previewOnly?'-2048x1152.webp':'-3840x2160.png')
 const dusk=id.startsWith('dusk-')
 const twin=records.findIndex(r=>r[0]===(dusk?id.slice(5):'dusk-'+id))
 $('compare').hidden=twin<0
 $('compare').innerHTML=icon(dusk?'time':'moon')+(dusk?'看白昼':'看薄暮')
 $('compare').onclick=()=>choose(twin)
 $('mainImage').style.opacity=0
 $('preview').src=tiny(id);$('large').src=tiny(id)
 const img=new Image()
 img.onload=()=>{
  if(token!==flight)return
  $('mainImage').src=img.src
  if(zoom<=1)$('large').src=img.src
  $('mainImage').style.opacity=1
 }
 img.onerror=()=>{
   if(token!==flight)return
   if(img.getAttribute('src')!==original){img.src=original;return}
   notice('照片未能载入，当前显示缩略图。')
 }
 img.src=file
 $('mainImage').alt=$('large').alt=caption
 mark(thumbs,active);align(save);reelControls();setZoom(1)
 if(viewer.open)awaken()
 document.title='圆明三园影像志《'+name+'》'
}
for(const b of $$('[data-turn]'))b.onclick=()=>choose(active+Number(b.dataset.turn))
function grid(){
 const buttons=Array.from($('tabs').children)
 buttons.forEach(b=>b.setAttribute('aria-pressed',String(filter===b.textContent)))
 const target=$('grid')
 target.replaceChildren()
 records.forEach(([id,name,,,section],i)=>{
  if(filter!=='全部'&&filter!==section)return
  const b=makeButton(name,()=>{picker.close();choose(i)})
  if(i===active)b.setAttribute('aria-current','true')
  const im=new Image();im.src=tiny(id);im.alt='';im.loading='lazy'
  const label=document.createElement('span');label.innerHTML='<small>'+num(i+1)+'</small>'+name
  b.append(im,label);target.append(b)
 })
 target.scrollTop=0
}
for(const section of new Set(['全部',...records.map(row=>row[4])])){
 const b=makeButton(section,()=>{filter=section;grid()})
 b.textContent=section;$('tabs').append(b)
}
$('all').onclick=()=>{filter='全部';grid();picker.showModal();$('grid').querySelector('[aria-current]')?.scrollIntoView({block:'nearest'})}

function transform(){
 const w=viewer.clientWidth,h=viewer.clientHeight,r=Math.min(w/16,h/9)
 const limitX=Math.max(0,(r*16*zoom-w)/2),limitY=Math.max(0,(r*9*zoom-h)/2)
 panX=Math.max(-limitX,Math.min(panX,limitX));panY=Math.max(-limitY,Math.min(panY,limitY))
 $('large').style.transform='translate3d('+panX+'px,'+panY+'px,0) scale('+zoom+')'
}
function setZoom(z,x=innerWidth/2,y=innerHeight/2){
 const next=Math.min(12,Math.max(1,z))
 panX+=(x-innerWidth/2-panX)*(1-next/zoom)
 panY+=(y-innerHeight/2-panY)*(1-next/zoom)
 zoom=next;transform()
 if(online&&zoom>1&&viewer.open&&$('large').getAttribute('src')!==still(records[active][0]))$('large').src=still(records[active][0])
 viewer.classList.toggle('zoomed',zoom>1)
 $('magnify').querySelector('span').textContent=zoom>1?'适合屏幕':'原尺寸'
}
function toggleZoom(e){
 const exact=(previewOnly?2048:3840)/Math.min(innerWidth,innerHeight*16/9)
 setZoom(zoom>1?1:Math.max(1.5,exact),e?.clientX,e?.clientY)
}
function awaken(){
 viewer.classList.remove('quiet');clearTimeout(quietTimer)
 quietTimer=setTimeout(()=>{if(viewer.open&&!drag)viewer.classList.add('quiet')},2800)
}
$('magnify').onclick=()=>toggleZoom()
function inspect(){
 viewer.showModal();setZoom(1);awaken()
 if(document.fullscreenEnabled&&!document.fullscreenElement){
  document.documentElement.requestFullscreen().then(()=>{fullOwner=true}).catch(()=>{})
 }
}
viewer.onclose=()=>{
 clearTimeout(quietTimer)
 if(fullOwner&&document.fullscreenElement)document.exitFullscreen().catch(()=>{})
 fullOwner=false
}
document.addEventListener('fullscreenchange',()=>{
 if(!document.fullscreenElement&&fullOwner&&viewer.open){fullOwner=false;viewer.close()}
})
viewer.addEventListener('pointermove',e=>{if(e.pointerType==='mouse')awaken()})
viewer.addEventListener('focusin',awaken)
$('viewport').onwheel=e=>{
 e.preventDefault();setZoom(zoom*Math.exp(-e.deltaY*.002),e.clientX,e.clientY);awaken()
}
$('view').onclick=$('expand').onclick=inspect
let lastTap=0,skipClick=false
for(const zone of [$('view'),$('viewport')]){
 zone.addEventListener('pointerdown',e=>{
  if(e.button!==0||!e.isPrimary)return
  zone.setPointerCapture(e.pointerId)
  drag={x:e.clientX,y:e.clientY,a:panX,b:panY};skipClick=false
 })
 zone.addEventListener('pointermove',e=>{
  if(!drag||!zone.hasPointerCapture(e.pointerId))return
  if(viewer.open&&zoom>1){panX=drag.a+e.clientX-drag.x;panY=drag.b+e.clientY-drag.y;transform()}
 })
 zone.addEventListener('pointercancel',()=>{drag=null})
 zone.addEventListener('pointerup',e=>{
  if(!drag||!e.isPrimary)return
  const dx=e.clientX-drag.x,dy=e.clientY-drag.y
  drag=null;skipClick=Math.hypot(dx,dy)>8
  if(zoom===1&&Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy)*1.3)choose(active+(dx<0?1:-1))
  if(viewer.open&&!skipClick){
   const now=performance.now()
   if(now-lastTap<320&&lastTap>0){toggleZoom(e);awaken();lastTap=0}
   else{lastTap=now;if(viewer.classList.contains('quiet'))awaken();else viewer.classList.add('quiet')}
  }
 })
 zone.addEventListener('click',e=>{if(skipClick&&e.detail>0){e.stopImmediatePropagation();skipClick=false}},true)
}
const takes=window.sequence
let starts=[],currentChapter=-1
function play(){
 const name=movie.src
 movie.play().then(()=>$('playFilm').hidden=true).catch(e=>{
    if(e.name!=='AbortError'&&movie.src===name&&cinema.open)$('playFilm').hidden=false
 })
}
$('playFilm').onclick=play
movie.onplaying=()=>{
 $('playFilm').hidden=true
 if(document.activeElement===$('playFilm'))movie.focus({preventScroll:true})
}
const timeText=s=>num(Math.floor(s/60))+':'+num(Math.floor(s%60))
function readTransport(){
 const v=$('scrub'),t=movie.currentTime
 const at=Number.isFinite(movie.duration)?filmIndex():0
 v.value=at
 v.style.setProperty('--at',100*at/Math.max(1,Number(v.max))+'%')
 $('playTime').textContent=timeText(t)
 v.setAttribute('aria-valuetext',timeText(t)+'，第 '+(at+1)+' 帧')
}
function updateTransport(){
 const toggle=$('toggleFilm'),mute=$('muteFilm')
 toggle.setAttribute('aria-label',movie.paused?'放映':'暂停')
 toggle.innerHTML=icon(movie.paused?'play':'stopclock')
 mute.setAttribute('aria-label',movie.muted?'取消静音':'静音')
 mute.title=movie.muted?'取消静音（M）':'静音（M）'
 mute.innerHTML=icon(movie.muted?'silence':'soundon')
 readTransport()
}
let cinemaFull=false
function fillScreen(){
 if(document.fullscreenElement)document.exitFullscreen().catch(()=>{})
 else if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().then(()=>{cinemaFull=true}).catch(()=>movie.webkitEnterFullscreen?.())
 else movie.webkitEnterFullscreen?.()
}
function toggleFilm(){movie.paused?play():movie.pause()}
movie.controls=false
movie.onclick=()=>{if(!movie.controls)toggleFilm()}
document.addEventListener('fullscreenchange',()=>{
 if(!document.fullscreenElement)cinemaFull=false
 movie.controls=document.fullscreenElement===movie
 if(!movie.controls)revealScreen()
})
$('toggleFilm').onclick=toggleFilm
$('muteFilm').onclick=()=>{movie.muted=!movie.muted}
$('enlargeFilm').onclick=fillScreen
for(const e of ['loadedmetadata','playing','pause','volumechange','ended','emptied'])movie.addEventListener(e,updateTransport)
$('scrub').oninput=e=>{
 if(!Number.isFinite(movie.duration))return
 movie.currentTime=(+e.target.value+.5)/24
 readTransport();pausedTools()
}
const rail=$('chapters')
// Use the same caption text for HTTP and local file playback. The cue times
// come from the two release SRTs, measured in milliseconds on the film clock.
const captions=window.gardenEdition?.captions
const languages=['zh','en'],legend={zh:'画内中文',en:'English'}
let captionLanguage='zh',captionFrame=null,captionEnabled=false
try{
 const saved=localStorage.getItem('yuan.captions')
 if(languages.includes(saved))captionLanguage=saved
}catch{}
function displayCaption(t=movie.currentTime){
 const line=$('filmCaptions'),when=Math.round(1000*t)
 const text=captionEnabled&&captionLanguage==='en'&&captions?.[captionLanguage]?.find(([a,b])=>a<=when&&when<b)?.[2]||''
 if(line.textContent!==text)line.textContent=text
 line.hidden=!text
}
function updateCaptions(premiere){
 captionEnabled=!!(premiere&&captions)
 const btn=$('captionMode')
 btn.hidden=!captionEnabled
 btn.textContent=captionLanguage==='zh'?'中':captionLanguage==='en'?'EN':'字'
 btn.dataset.language=captionLanguage
 btn.title='字幕（C）　'+legend[captionLanguage]+'　切换至'+legend[languages[(languages.indexOf(captionLanguage)+1)%languages.length]]
 btn.setAttribute('aria-label',btn.title)
 $('filmCaptions').lang=captionLanguage==='en'?'en':'zh-CN'
 displayCaption()
}
function stepCaptions(){
 if(!captionEnabled)return
 captionLanguage=languages[(languages.indexOf(captionLanguage)+1)%languages.length]
 try{localStorage.setItem('yuan.captions',captionLanguage)}catch{}
 updateCaptions(true)
}
$('captionMode').onclick=stepCaptions
function followCaption(){
 if(captionFrame!==null||movie.paused||!captionEnabled||!movie.requestVideoFrameCallback)return
 captionFrame=movie.requestVideoFrameCallback((_,frame)=>{
   captionFrame=null
   displayCaption(frame.mediaTime)
   followCaption()
 })
}
function stopCaption(){
 if(captionFrame!==null)movie.cancelVideoFrameCallback?.(captionFrame)
 captionFrame=null
 displayCaption()
}
movie.addEventListener('playing',followCaption)
for(const event of ['pause','ended','emptied','error'])movie.addEventListener(event,stopCaption)
for(const event of ['seeking','seeked','loadeddata'])movie.addEventListener(event,()=>displayCaption())
if(!movie.requestVideoFrameCallback)movie.addEventListener('timeupdate',()=>displayCaption())
function railEdges(){
 $('priorCuts').disabled=rail.scrollLeft<1
 $('nextCuts').disabled=rail.scrollLeft+rail.clientWidth>rail.scrollWidth-1
}
for(const [id,k] of [['priorCuts',-1],['nextCuts',1]]){
 $(id).onclick=()=>rail.scrollBy({left:k*rail.clientWidth*.78,behavior:scrollMode()})
}
rail.addEventListener('scroll',railEdges,{passive:true})
new ResizeObserver(railEdges).observe(rail)
movie.ontimeupdate=()=>{
 readTransport()
 const n=starts.findLastIndex(offset=>movie.currentTime>=offset)
 if(n===currentChapter||n<0)return
 currentChapter=n;const list=[...$('chapters').children]
 mark(list,n)
 const scroller=$('chapters'),btn=list[n]
 $('cutNumber').textContent=num(n+1)
 $('cutTitle').textContent=btn.textContent
 const {left,right}=btn.getBoundingClientRect(),box=scroller.getBoundingClientRect()
 if(left<box.left||right>box.right)scroller.scrollBy({left:(left+right-box.left-box.right)*.5,behavior:movie.paused?'instant':scrollMode()})
}
function progress(){
 if(!cinema.open)return
 const button=$('chapters').children[currentChapter]
 if(button)button.style.setProperty('--elapsed',Math.max(0,Math.min(100,(movie.currentTime-Number(button.dataset.start))/Number(button.dataset.length)*100))+'%')
}
movie.addEventListener('timeupdate',progress)
// All films use a constant 24 Hz time base. Seek to the middle of a
// frame, so fractional times cannot fall on either side of a cut.
const filmFrames=()=>Math.round(movie.duration*24)
const filmIndex=()=>Math.min(filmFrames()-1,Math.floor(movie.currentTime*24+.00001))
function pausedTools(){
 const show=cinema.open&&movie.paused&&movie.readyState>=1&&Number.isFinite(movie.duration)&&!movie.error
 $('inspectFrames').hidden=!show
 $('spec').hidden=show
 if(!show)return
 const i=filmIndex(),total=filmFrames()
 $('frameNumber').textContent='第 '+String(i+1).padStart(String(total).length,'0')+' 帧　/　'+total
 $('earlier').disabled=i<=0
 $('later').disabled=i>=total-1
}
function advance(by){
 if(!cinema.open||!Number.isFinite(movie.duration)||movie.readyState<1)return
 movie.pause()
 const i=Math.min(filmFrames()-1,Math.max(0,filmIndex()+by))
 movie.currentTime=(i+.5)/24
 pausedTools()
}
for(const event of ['loadedmetadata','play','pause','seeked','ended','emptied','error'])movie.addEventListener(event,pausedTools)
$('earlier').onclick=()=>advance(-1)
$('later').onclick=()=>advance(1)
cinema.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.isComposing)return
 if(e.code==='KeyC'&&captionEnabled){e.preventDefault();if(!e.repeat)stepCaptions();return}
 if(e.code==='KeyF'){
   e.preventDefault()
   fillScreen()
   return
 }
 if(e.code==='KeyM'&&!movie.controls){e.preventDefault();if(!e.repeat)movie.muted=!movie.muted;return}
 if(e.code==='Period'||e.code==='Comma'){
    e.preventDefault();advance(e.code==='Period'?1:-1)
 }else if(e.code==='Space'&&!movie.controls&&!e.target.closest('button:focus-visible')){
    e.preventDefault();if(!e.repeat)toggleFilm()
 }
})
let seekOnLoad=null
movie.addEventListener('loadedmetadata',()=>{
 const spec=$('specData');spec.hidden=false
 spec.querySelector('.resolution').textContent=movie.videoWidth+' × '+movie.videoHeight
 spec.querySelector('.filmDetail').textContent=location.hash==='#premiere'&&movie.videoWidth===1920&&movie.videoHeight===1080?'Blender Cycles':'实时引擎逐帧拍摄'
 $('clip').title=['保存影片',...Array.from(spec.children,x=>x.textContent)].join('　')

 if(seekOnLoad===null)return
 const t=seekOnLoad;seekOnLoad=null
 movie.pause();movie.currentTime=t
})
function clearCue(){
 const url=new URL(location.href)
 if(!url.searchParams.has('t'))return
 url.searchParams.delete('t')
 history.replaceState(null,'',url)
}
function showFilm(short=false){
 if(picker.open)picker.close()
 if(viewer.open)viewer.close()
 const premiere=location.hash==='#premiere',spring=location.hash==='#springs',reel=premiere?'premiere':spring?'springs':short?'water':'film'
 const name=premiere?'圆明园':spring?'听泉':short?'水殿':'入苑'
 for(let item of $$('#editions a'))item.setAttribute('aria-pressed',String(item.textContent===name))
 $('cutNumber').textContent=''
 $('cutTitle').textContent=''
 const sequence=premiere?window.premiereSequence:spring?window.springSequence:short?window.lakeSequence:takes
 const duration=sequence.reduce((seconds,[,length])=>seconds+length,0)
 $('scrub').max=Math.round(duration*24)-1
 $('fullTime').textContent=timeText(duration)
 $('duration').textContent=Number(duration.toFixed(2))+' 秒'
 $('specData').hidden=true
 $('filmError').hidden=true
 movie.poster=premiere?'gallery/圆明园封面.jpg'+revision:tiny(reel)
 $('clip').href=movie.src=(premiere?"https://yuanmingyuan.ungetsu.net/gallery/%E5%9C%86%E6%98%8E%E5%9B%AD.mp4":'gallery/'+name+'.mp4')+revision
 updateCaptions(premiere)
 const cue=new URLSearchParams(location.search).get('t')
 const frame=cue===null?null:Number(cue)
 seekOnLoad=null
 if(frame!==null&&Number.isFinite(frame)){
   movie.pause()
   seekOnLoad=Math.min(duration-1/48,Math.max(0,frame))
 }
 $('enterClip').onclick=()=>{
   movie.pause()
   if(!Number.isFinite(movie.duration))return
   // Avoid truncating a frame boundary (2/24 rounded to .0833 loses a frame).
   const t=Math.min(movie.duration-1/48,movie.currentTime)
   const url=new URL(location.href)
   url.searchParams.set('t',String(t));history.replaceState(null,'',url)
   location.href='index.html?reel='+reel+'&t='+t
 }
 movie.setAttribute('aria-label','圆明三园漫游影片《'+name+'》')
 $('playFilm').hidden=true;$('chapters').replaceChildren()
 let time=0;currentChapter=-1;starts=[]
 for(const [title,length] of sequence){
  const offset=time
  starts.push(offset);time+=length
  const b=makeButton(title,()=>{movie.currentTime=offset+.001;play()})
  b.style.setProperty('--length',length)
  b.style.setProperty('--elapsed','0%')
  b.dataset.start=offset;b.dataset.length=length
  b.textContent=title;$('chapters').append(b)
 }
 cinema.classList.toggle('wideReel',premiere)
 if(!cinema.open)cinema.showModal()
 movie.focus({preventScroll:true})
 rail.scrollLeft=0;railEdges();updateTransport()
 revealScreen()
 document.title='圆明三园漫游影片《'+name+'》'
 if(frame===null||!Number.isFinite(frame))play()
}
let dimTimer
function revealScreen(){
 clearTimeout(dimTimer);cinema.classList.remove('watching')
 if(movie.paused||!cinema.open)return
 dimTimer=setTimeout(()=>{
  if(!movie.paused&&cinema.open&&!cinema.querySelector('button:focus-visible,a:focus-visible,[role=slider]:focus-visible'))cinema.classList.add('watching')
 },2700)
}
for(const name of ['pointermove','pointerdown','focusin','keydown'])cinema.addEventListener(name,revealScreen)
for(const name of ['playing','pause','ended','seeking','error'])movie.addEventListener(name,revealScreen)
movie.onerror=()=>{
 if(!movie.hasAttribute('src'))return
 $('specData').hidden=true
 $('filmError').hidden=false
 pausedTools()
}
cinema.onclose=()=>{
 updateCaptions(false)
 if(cinemaFull&&document.fullscreenElement)document.exitFullscreen().catch(()=>{})
 clearCue();seekOnLoad=null
 movie.pause();movie.removeAttribute('src');movie.load()
 if(pendingAlbum)choose(active,false)
 if(['#premiere','#film','#water','#springs'].includes(location.hash))history.replaceState(null,'','#photo-'+encodeURIComponent(records[active][0]))
 document.title='圆明三园影像志《'+records[active][1]+'》'
}
for(const b of $$('.dismiss'))b.onclick=()=>b.closest('dialog').close()
$('filmLink').onclick=e=>{e.preventDefault();history.replaceState(null,'','#premiere');showFilm()}
function route(){
 if(['#premiere','#film','#water','#springs'].includes(location.hash)){showFilm(location.hash==='#water');return}
 if(cinema.open)cinema.close()
 let id=''
 try{id=decodeURIComponent(location.hash.slice(7))}catch{}
 choose(Math.max(0,records.findIndex(r=>r[0]===id)),false)
}
for(const link of $$('#editions a'))link.onclick=()=>{
 if(link.hash!==location.hash)clearCue()
}
window.onhashchange=route
window.addEventListener('resize',()=>{align(false);reelControls();if(viewer.open)transform()})
document.addEventListener('visibilitychange',()=>{if(document.hidden)movie.pause()})
document.addEventListener('keydown',e=>{
 if(e.altKey||e.metaKey||e.ctrlKey||picker.open||cinema.open)return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
  e.preventDefault();choose(active+(e.key==='ArrowRight'?1:-1))
 }else if(e.key.toLowerCase()==='f'){
  e.preventDefault();if(viewer.open)viewer.close();else inspect()
 }else if(viewer.open&&['+','=','-','0'].includes(e.key)){
  e.preventDefault();setZoom(e.key==='0'?1:zoom*(e.key==='-'?.8:1.25));awaken()
 }
})
route()

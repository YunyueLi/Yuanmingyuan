// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'
import {store} from './mesh.js'
export const destinations=[
 {id:'shore',name:'万方安和',sub:'从东南岸望水殿',region:'圆明园',view:[14.46,-42.6,2.12,6.61,-14.7,2.95,39],mode:'fly',text:'从柳梢下隔水回望南明间。水殿三十三间连成一体，沿廊折行，四翼各自围出一片水景。'},
 {id:'hallway',name:'南明间',sub:'万方安和书斋',region:'圆明园',view:[8.96,-20.82,2.73,8.96,-17.86,2.39,57],mode:'walk',text:'从外廊穿过敞开的隔扇。由左侧绕过座屏，再西行两间折向北，穿过假仙楼到中宇。'},
 {id:'bridge',name:'东北板桥',sub:'万方安和东岸',region:'圆明园',view:[29.68,17.92,2.58,17.92,17.92,2.64,58],mode:'walk',text:'过三孔板桥进入水殿。背向板桥，沿墙南行，可折入值房小院。三座桥的共存年代仍待考证。'},
 {id:'east',name:'值房小院',sub:'水殿东侧',region:'圆明园',view:[36.90,16.79,2.63,41.2,22.3,2.68,61],mode:'walk',text:'北房东次间设榆木茶桌，东接抱厦。值房间数据图档和估单，门路与陈设含推演。'},
 {id:'pond',name:'南池泛舟',sub:'万方安和南码头',region:'圆明园',view:[8.96,-28.6,1.20,8.96,-18.2,2.35,63],mode:'boat',text:'水面取相对零点。转向西侧的荷丛，可沿水殿西岸绕行。'},
 {id:'lotus',name:'莲房',sub:'南池荷汀',region:'圆明园',view:[5.36,-26.20,1.25,5.142,-25.514,.70,19],mode:'fly',text:'盛夏花果并见。花瓣、花丝、莲子与凹穴均来自三维网格。'},
 {id:'roof',name:'水殿全貌',sub:'俯瞰万方安和',region:'圆明园',view:[34,-43,69,0,0,1.4,49],mode:'fly',text:'沿屋面辨识五间正宇与连接中宇的各路。地面台明与水下墙基分别处理。'},
 {id:'fan',name:'扇子湖',sub:'前湖斜堤',region:'圆明园',view:[422,-956.765,3.08,386,-888,2.65,58],mode:'walk',text:'一条斜堤分开东西两片湖面。循堤北行，从木栅东侧折向西，经过挡众木，再转向大宫门。'},
 {id:'westLake',name:'西湖水口',sub:'扇子湖西汊',region:'圆明园',view:[190,-922,1.2,162,-905,2.3,54],mode:'boat',text:'从水面回望西岸石碑。西北进水口的桥基有考古线索，盖板细部为推演。'},
 {id:'eastLake',name:'东湖风荷',sub:'斜堤东侧',region:'圆明园',view:[454,-957,1.2,441,-943,.85,53],mode:'boat',text:'斜堤在左，荷叶随水深由密转疏。泛舟时请沿明水向北，靠堤可换步行。'},
 {id:'stele',name:'前湖诗碑',sub:'扇子湖西岸',region:'圆明园',view:[157.2,-909.2,2.96,161.8,-904.5,2.39,42],mode:'walk',text:'西岸留有诗碑。面朝东看，水在碑身后，御道贴着岸向北。碑石设色与水纹据图推演。'},
 {id:'gate',name:'大宫门',sub:'宫门前广场',region:'圆明园',view:[279,-598,3.08,279,-564,5.8,39],mode:'walk',text:'面北穿明间，循御路行至内御河，三座石桥之后是出入贤良门。朝房环列，门前铜狮造型据同类实物推演。'},
 {id:'inner',name:'出入贤良门',sub:'内御河畔',region:'圆明园',view:[279,-530,3.08,279,-500,5,47],mode:'walk',text:'过桥之后循中路穿门，可从丹陛仰望正大光明殿。御河高程及局部河线取近似。'},
 {id:'hall',name:'正大光明',sub:'前朝月台',region:'圆明园',view:[279,-492,3.08,279,-452,6.4,44],mode:'walk',text:'从中路踏跺登上月台。正殿面阔七间，两侧配殿相向。可由明间步入，折至次间，绕过宝座。'},
 {id:'throne',name:'殿内宝座',sub:'正大光明殿明间',region:'圆明园',view:[279,-457.61,4.36,279,-450,5.50,55],mode:'walk',text:'屏扇与宝座立于殿中。孔雀羽屏与匾额参照文献，屏上纹样、台座雕饰及色彩由同类器物推演。'},
 {id:'ferry',name:'前湖渡口',sub:'寿山口',region:'圆明园',view:[252,-423,3.08,276,-355,4.45,52],mode:'walk',text:'西折经南大桥绕过前湖，或在此登舟，望向对岸的九洲清晏。岸线与泊舟处按图推定。'},
 {id:'cross',name:'前湖泛舟',sub:'北望九洲清晏',region:'圆明园',view:[252,-415.2,1.2,276,-350,4.5,50],mode:'boat',text:'向北偏东驶向石阶。过前湖后由次间绕座，穿奉三无私，再到后湖。'},
 {id:'nine',name:'九洲清晏',sub:'前湖北岸',region:'圆明园',view:[276,-347.6,3.08,276,-328,5.05,54],mode:'walk',text:'由南向北，依次经过前殿、奉三无私和后殿。道光年间更易过殿宇和院墙，现据改建后的布局推演。'},
 {id:'three',name:'奉三无私',sub:'九洲清晏中院',region:'圆明园',view:[272,-312,3.08,276,-285,5.21,44],mode:'walk',text:'从院中望向奉三无私。穿堂后沿侧路绕行，至北岸看后湖。'},
 {id:'isles',name:'蓬岛瑶台',sub:'福海中岛',region:'圆明园',view:[1009,139.8,3.04,1009,161.6,5.33,48],mode:'walk',text:'从中岛向北看正殿和两翼。出西后门过折板桥可到西北岛，向东沿南院另一座板桥可上六方亭。'},
 {id:'isleBridge',name:'蓬二桥',sub:'通往东南岛',region:'圆明园',view:[1034,140.4,3.04,1063,152,5.1,44],mode:'walk',text:'折桥随岸线转向，隔水望六方亭。桥位综合地盘样和桥梁研究图。'},
 {id:'fountain',name:'海晏堂',sub:'十二生肖水法',region:'长春园',view:[1617,510,3.30,1653,510,7.8,47],mode:'walk',text:'立于水池西侧，面向海晏堂。按 B 观看十二时辰轮流出水，或切换正午齐喷。沿两旁弧梯可登上楼前平台。'},
 {id:'pump',name:'水车房',sub:'海晏堂东汲水间',region:'长春园',view:[1718.44,514.95,3.607,1713.96,512.28,4.89,50],mode:'walk',text:'水车房内，立轴的木齿咬合两侧小轮，连杆把旋转换成往复运动。机械按十八世纪欧式提水法推演。'},
 {id:'cistern',name:'锡海',sub:'俯瞰蓄水楼',region:'长春园',view:[1684,522,18,1697,510,9.1,45],mode:'fly',text:'从海晏堂后侧俯视蓄水楼。楼中高池蓄水，借高差供给堂前水法。水车与传动装置的形制据功能推演。'},
 {id:'cascade',name:'大水法',sub:'从观水法北望',region:'长春园',view:[1771,498.2,3.30,1771,523,6.6,46],mode:'walk',text:'由观水法向北，越过鹿犬喷水组像可望远瀛观。两侧水塔、拱龛与水线依据铜版画推演。'},
 {id:'upper',name:'远瀛观',sub:'楼前高台',region:'长春园',view:[1771,538,7.3,1771,556,10.44,52],mode:'walk',text:'大水法以北登台回望，沿左右两翼可下阶。室内与台阶标高尚待测绘核验。'},
 {id:'fuhai',name:'福海',sub:'圆明园东部湖区',region:'圆明园',view:[997,90,1.2,1012,133,4.65,41],mode:'boat',text:'向北行舟，到中岛南阶登岸。水脉、岛形与标高仍在校订。'},
 {id:'heaven',name:'方壶胜境',sub:'福海北湾',region:'圆明园',view:[1182,462,66,1242,555,3.5,45],mode:'fly',text:'俯瞰三座水亭与三进楼殿。由南面泊舟，经迎薰亭循中路北行，往宜春殿登楼。'},
 {id:'haven',name:'迎薰亭',sub:'方壶胜境南码头',region:'圆明园',view:[1242,506.24,3.30,1242,517,5.6,57],mode:'walk',text:'经石桥向北，穿过迎薰亭。出亭循石引道望宜春殿，楼梯在殿内西梢间。'},
 {id:'spring',name:'宜春殿',sub:'方壶胜境西梯',region:'圆明园',view:[1233.6,550.9,4,1233.6,557.1,6.95,65],mode:'walk',text:'从西端登二十二级木梯，在平台向右转往明间，回望福海。楼梯形式与位置为推演。'},
 {id:'heavenUp',name:'宜春殿上层',sub:'南望迎薰亭',region:'圆明园',view:[1242,551.32,8.18,1242,518,3.6,61],mode:'walk',text:'从楼上南望迎薰亭。下楼时转身沿北墙向西，至西梢间沿梯南行。'},
 {id:'changchun',name:'海岳开襟',sub:'长春湖心',region:'长春园',view:[1564,159,21,1528,202,12.3,44],mode:'fly',text:'圆台临水，四面皆有码头。三层楼阁采用咸丰时的形制，西梯用双跑折返，具体步数与装修含推演。'},
 {id:'moon',name:'海岳南埠',sub:'海岳开襟南侧',region:'长春园',view:[1528,154,3.23,1528,202,11,50],mode:'walk',text:'循中线向北穿过配殿，两重圆台以石阶相接。入主楼左转，沿西梯可上三楼。'},
 {id:'westStair',name:'海岳西梯',sub:'海岳开襟主楼',region:'长春园',view:[1524.684,198.9,5.51,1524.684,203.4,8.2,72],mode:'walk',text:'直行登梯，在平台向右转，循相邻的楼梯折回。上到二层，再从左侧梯段出发。'},
 {id:'peak',name:'海岳三层',sub:'凭栏望长春湖',region:'长春园',view:[1528,204.56,17.03,1528,187,13.21,65],mode:'walk',text:'在第三层向南回看圆台。此处凭栏可辨楼阁、配殿与四面的湖岸。'},
 {id:'moonBoat',name:'长春湖',sub:'舟上望海岳开襟',region:'长春园',view:[1528,141,1.2,1528,202,9,45],mode:'boat',text:'面向圆台南面行舟，靠近岸阶后可登岸。'},
 {id:'havenBoat',name:'方壶水路',sub:'福海北湾',region:'圆明园',view:[1242,493,1.2,1242,550,8,55],mode:'boat',text:'北望三座水亭，循迎薰亭中线靠岸，再登石阶。'},
 {id:'xing',name:'杏花春馆',sub:'万方安和东南',region:'圆明园',view:[106,-67,2.76,106,-50,4,52],mode:'walk',text:'从万方安和东南岸沿路向东，再折向北，走近杏花春馆。'},
 {id:'temple',name:'正觉寺',sub:'绮春园南侧',region:'绮春园',view:[1341.00718,-957.95790,3,1339.5,-931,5.2,51],mode:'walk',text:'寺院另辟南向山门。入寺后沿中路经天王殿、正殿，至重檐八角的文殊亭。沿门前横路向东可到绮春园宫门。'},
 {id:'wisdom',name:'文殊亭',sub:'正觉寺后院',region:'绮春园',view:[1334.18579,-835.94844,3.96,1333.25,-819.18,8.2,57],mode:'walk',text:'由正殿背面望向八角亭。上檐和下檐分成两重，檐口从每一面向八个翼角挑起。'},
 {id:'qGate',name:'绮春园宫门',sub:'门前广场',region:'绮春园',view:[1600.3235,-915.6754,3.08,1595.5,-880,5.4,49],mode:'walk',text:'由门前广场沿御路入园，过桥后穿过二宫门，向北抵达迎晖殿。'},
 {id:'yinghui',name:'迎晖殿',sub:'绮春园正殿',region:'绮春园',view:[1589.3366,-834.4148,3.08,1586.6569,-814.5951,5.9,51],mode:'walk',text:'由殿前循中路登阶，穿过明间，从西侧绕过陈设，可至后方中和堂。'},
 {id:'qichun',name:'鉴碧亭',sub:'绮春园方岛',region:'绮春园',view:[1462,-816,2.23,1456,-778,5.87,43],mode:'fly',text:'重檐方亭四面各三间，外有一圈回廊。参考园方记载和原址重建尺度，屋面与设色含推演。'},
 {id:'jade',name:'鉴碧亭回廊',sub:'方岛南廊',region:'绮春园',view:[1456.82,-784.51,3.47,1456,-777,3.7,55],mode:'walk',text:'循廊步入亭中，从四面的柱间回看湖面。'},
 {id:'west',name:'京西山水',sub:'遥望玉泉山与西山',region:'圆明三园',view:[5790,-1650,2320,-1600,-120,-280,36],mode:'fly',text:'从东面越过三园看向西山。左侧为清漪园昆明湖。远山取自现代高程，湖岸、田畴和林缘为远景推演，园外村落未建。地形来自 Mapzen，USGS 与 NOAA。方位参照 © OpenStreetMap 贡献者。',terrain:true},
 {id:'sky',name:'三园山水',sub:'从南面俯瞰三园',region:'圆明三园',view:[920,-1820,2150,941,-220,0,51],mode:'fly',text:'按统一的米制坐标查看三园。西面的圆明园、东北的长春园与东南的绮春园共用同一片连续地形。',terrain:true}
]
export function bed(x,y){
 const n=x>=-124&&x<106&&y>=-194&&y<76
 const g=store.grids[n?'near':'far'];if(!g)return -3
 const i=n?(x+124)*4:(500+x)/2,j=n?(194+y)*4:(820-y)/2
 const a=Math.floor(i),b=Math.floor(j)
 if(a<0||b<0||a>=g.cols-1||b>=g.rows-1)return 0
 const u=i-a,v=j-b,k=b*g.cols+a,f=g.data,w=g.cols
 return ((f[k]*(1-u)+f[k+1]*u)*(1-v)+(f[k+w]*(1-u)+f[k+w+1]*u)*v)*(n?.001:.01)
}
// The first header in each pack describes the lowest ordinary floor. Additional
// headers sample only upper rooms, stairwells and crossings at higher resolution.
// Never depend on the order in which the browser decompresses the packages.
const groundKeys=['walk','walk_xing','walk_nine','axis','court29','posts29','walk_jade','walk_temple','walk_qichun','link36','walk_west','walk_fanghu','walk_moon','walk_isle','walk_fan']
function cell(g,x,y){
 if(!g)return
 const i=Math.round((x-g.x)/g.step),j=Math.round((y-g.y)/g.step)
 if(i>=0&&j>=0&&i<g.cols&&j<g.rows)return g.data[j*g.cols+i]*.001
}
function ground(x,y){
 const grids=store.grids
 // West approach to 杏四. During an incremental update the old pond under
 // the new road can survive in the original, finer 万方安和 grid.
 if(x>26.8&&x<52&&y<-16&&y>=-32&&grids.walk_xing&&cell(grids.walk,30,-19)<.075)
  return cell(grids.walk_xing,x,y)
 for(const key of groundKeys){
  const h=cell(grids[key],x,y)
  if(h!==undefined)return h
 }
 return bed(x,y)
}
const moonLevels=['level_moon2','level_moon3','level_moonA','level_moonB'],westLevels=['level_yuanying','level_haiyan'],towerLevels=['level_fanghu']
function levels(x,y){
 if(x>=1521&&x<=1535&&y>=195&&y<=209)return moonLevels
 if(x>=1230&&x<=1254&&y>=549&&y<=616)return towerLevels
 if(x>=1639&&x<=1796&&y>=488&&y<=565)return westLevels
}
// Prefer the previous support, not the eased camera height. An invalid sample
// on one floor must not open a hole into a neighbouring, unrelated storey.
export function floorAt(x,y,foot=0){
 if(!Number.isFinite(x+y+foot))return -1
 const keys=levels(x,y),g=store.grids
 if(keys&&!g[keys[0]])return oldFloor(x,y,foot)
 let z=ground(x,y)
 if(!keys)return z
 // The stone foundations underneath the curved stair and the raised plaza
 // have no usable room below them. Do not walk through the solid base.
 if(x>1651.25&&x<1655.1&&Math.abs(y-510)<4.01||
    x>1752&&x<1790&&y>525.77&&y<563||
    x>1747.27&&x<1794.73&&y>534.85&&y<540.39)z=-1
 for(const key of keys){
  const h=cell(g[key],x,y)
  if(!(h>.075))continue
  if(z<=.075||Math.abs(h-foot)<Math.abs(z-foot))z=h
 }
 // Furniture, walls and the stair void can hide the requested floor.
 // A lower exposed room (or the ceiling above) is not a replacement for it.
 if(z>.075&&foot>.075&&Math.abs(foot-z)>1.12){
  const high=keys===moonLevels?15.45:keys===towerLevels?7.32:x>1700?6.05:6.67
  if(z>foot||foot<high+1.12)return -1
  const inside=keys===moonLevels?Math.max(Math.abs(x-1528),Math.abs(y-202))<4.34:
   keys===towerLevels?Math.abs(x-1242)<10.5&&[556,582,609].some(a=>Math.abs(y-a)<5.7):
   x>1655&&x<1666.61&&Math.abs(y-510)<20.46
  if(inside&&z<high-1.12)return -1
 }
 return z
}
// Entry at a known destination may use a narrow threshold. An arbitrary
// landing also needs room to walk out. Reject isolated table tops, rails,
// narrow ridges and support islands too small to turn around on.
export function landing(x,y,foot=0){
 const z=floorAt(x,y,foot)
 if(!(z>.075))return -1
 let count=0,open=0,edges=0
 for(let k=0;k<8;k++){
  const a=k*Math.PI*.25,dx=Math.cos(a),dy=Math.sin(a)
  let h=z
  for(let j=1;j<=12;j++){
   const next=floorAt(x+dx*j*.078,y+dy*j*.078,h)
   if(!(next>.075)||Math.abs(next-h)>=.35)break
   h=next
   if(j===1)edges++
   if(j===5)count++
   if(j===12)open++
  }
 }
 return edges>=5&&count>=3&&open>=1?z:-1
}
// A release containing first-generation grids can still use its original
// stair centre lines until the corresponding geometry has been rebaked.
function oldFloor(x,y,foot){
 if(Math.abs(x-1242)<10.45&&y>=550.3&&y<561.7){
    if(Math.abs(x-1233.6)<.86&&y>=552.6&&y<559.64)return 2.42+.19*Math.min(22,1+Math.floor((y-552.6)/.32))
    if(foot>4.75)return 6.6
    if(Math.abs(x-1233.6)<.86&&y<552.6)return 2.42
 }
 if(Math.abs(x-1528)<6.1&&Math.abs(y-202)<6.1){
   const a=x-1528,b=y-202
   if(a>=-3.93&&a<=-1.51&&b>=-2.43&&b<=2.73){
    if(b>=2.54||a< -3.78||a> -1.66||b<1.53&&Math.abs(a+2.728)<.115)return -1
    const left=a< -2.728,progress=b>=1.53?1:left?(b+2.43)/3.96:1+(1.53-b)/3.96
    const z1=3.93+.18*Math.ceil(progress*18),z2=10.41+.18*Math.ceil(progress*14)
    return Math.abs(foot-z2)<Math.abs(foot-z1)?z2:z1
   }
   if(foot>8.6){
    const top=foot>13,limit=top?4.25:5.75
    if(Math.max(Math.abs(a),Math.abs(b))>limit)return -1
    return top?15.45:10.41
   }
   if(a< -1.5&&a> -4&&b>=-3.56&&b< -2.43)return 3.93
 }
 if(x>1638&&x<1677&&y>490&&y<530&&YMY.stairs){
    if(x>=1652.9&&x<1666.2&&Math.abs(y-510)<3.82&&(x<1655.4||foot>4))return 6.67
    for(let line of YMY.stairs){
      let best=3.4,h
      for(const p of line){
        const d=(x-p[0])**2+(y-p[1])**2
        if(d<best){best=d;h=p[2]}
      }
      if(h!==undefined)return h
    }
 }
 if(Math.abs(x-1771)<22.85&&y>=525.59&&y<561){
   if(y<534.77&&Math.abs(Math.abs(x-1771)-21.273)<1.55)return 1.72+4*(y-525.59)/9.18
   if(y>=534.77&&y<560)return 5.72+Math.max(0,Math.min(.31,(y-548.1)*.34))
 }
 return ground(x,y)
}
// 3.90 m skiff, turning radius 1.97 m. The outer sample ring is slightly
// circumscribed to remain conservative midway between consecutive rays.
const hull=Array.from({length:16},(_,i)=>[2.02*Math.cos(i*Math.PI/8),2.02*Math.sin(i*Math.PI/8)])
export function wet(x,y){
 if(x< -493||x>2519||y< -1238||y>810)return false
 const a=Math.abs(x-1528),b=Math.abs(y-202),t=Math.min(a,b),r=Math.max(a,b)
 if(Math.hypot(a,b)<41.18||t<12.04&&r<50.48||t<5.78&&r<54.27)return false
 if(x>1160&&x<1305&&y>500&&y<626&&floorAt(x,y)>.08)return false
 if(Math.hypot(x-1456,y+778)<22.4)return false
 // 明渠、木梁与矮拱不够坐姿通过。南大桥中央留有通船的高孔。
 if(Math.abs(x-43)<9.04&&Math.abs(y+44.5)<3.78||
    Math.abs(x-279)<11.14&&Math.abs(y+516)<5.24||
    Math.abs(x-206)<4.42&&Math.abs(y+351)>1.39&&Math.abs(y+351)<12.27)return false
 // Stone landings project beyond the mapped bank, over the riverbed.
 if(Math.abs(x-252)<6.82&&y>-427.57&&y<-417.75||
    Math.abs(x-276)<6.82&&(y>-357.25&&y<-347.43||y>-237.57&&y<-227.75))return false
 if(Math.abs(x-1592)<7&&Math.abs(y+856)<7){
  const a=x-1595.5,b=y+880
  if(Math.abs(a*.990983+b*.133986)<5.14&&Math.abs(b*.990983-a*.133986-24)<4.94)return false
 }
 if(x>941&&x<1088&&y>112&&y<220&&floorAt(x,y)>.08)return false
 if(Math.abs(x)<32&&Math.abs(y)<32){
  for(let i=0;i<4;i++){
   if(x>=-5.8&&x<=23.8&&Math.abs(y+17.92)<5.99||Math.abs(x)<5.99&&Math.abs(y)<17.92)return false
   ;[x,y]=[-y,x]
  }
  if(Math.abs(x-8.96)<3.8&&y< -21&&y> -26.75||x>19.7&&x<31&&Math.abs(Math.abs(y)-18.4)<3.8||Math.abs(x+17.92)<3.1&&y>20&&y<29)return false
 }
 if(bed(x,y)>-.31)return false
 for(let j=0;j<hull.length;j++)if(bed(x+hull[j][0],y+hull[j][1])>-.31)return false
 return true
}
// Each berth has a walkable step and a separate sound-water position.
// Keep the skiff on the water while the eye crosses the gunwale. Do not
// move the visitor to the district's photographic bookmark.
const quays=[
 ['hallway','pond',8.96,-23.79,-27.28],
 ['ferry','cross',252,-420.61,-417.30],
 ['nine','cross',276,-354.58,-357.66],
 ['isles','fuhai',1009,128.28,123.42],
 ['haven','havenBoat',1242,507.48,505.17],
 ['moon','moonBoat',1528,151.02,147.23]
]
function atFan(x,y){return x>145&&x<553&&y>-1067&&y< -858&&store.grids.walk_fan}
const radii=Array.from({length:24},(_,k)=>[Math.sin(k*Math.PI/12),Math.cos(k*Math.PI/12)])
function exchange(m){
 if(m.crossing||m.mode==='fly')return
 const water=m.mode==='boat',{x,y}=m.p
 if(!water&&m.moored){
   const {berth,boatId}=m.moored
   if(Math.hypot(berth.x-x,berth.y-y)<9.45&&wet(berth.x,berth.y))
     return {id:boatId,x:berth.x,y:berth.y}
 }
 for(const [land,sea,u,a,b] of quays){
   if(Math.hypot(x-u,y-(water?b:a))>6.15||Math.hypot(x-u,y-(water?a:b))>9.45)continue
   if(water?landing(u,a)<.08:!wet(u,b))continue
   return {id:water?land:sea,x:u,y:water?a:b}
 }
 if(!atFan(x,y))return
 // Sound the bank in the local neighbourhood, including the western inlet.
 // Avoid the stone cover over the inlet and isolated ridges along the shore.
 if(y> -884&&x>197&&x<219)return
 const west=(u,v)=>u<462-(v+1033)*85/162
 const lake=west(x,y),id=water?(x<191?'stele':'fan'):(lake?'westLake':'eastLake')
 for(let j=0;j<17;j++){
   const r=2.6+.4*j
   for(const [dx,dy] of radii){
     const u=x+r*dx,v=y+r*dy
     if(west(u,v)!==lake||v> -884&&u>197&&u<219)continue
     if(water){
       const h=floorAt(u,v)
       if(h>.36&&h<1.7&&landing(u,v,h)>.36&&floorAt(u+.39*dx,v+.39*dy,h)>.31)return {id,x:u,y:v}
     }else if(wet(u,v)&&wet(u+.4*dx,v+.4*dy))return {id,x:u,y:v}
   }
 }
}
const clamp=T.MathUtils.clamp
export function controls(cam,canvas,onChange,tell){
 const k=new Set(),p=cam.position
 const m={p,mode:'fly',yaw:0,pitch:0,fov:56,fy:56,fp:0,fa:0,vel:new T.Vector3(),zoom:1,tx:0,ty:0,trip:null,id:'shore',step:0,active:true,pace:1,look:.00265}
 const velocity=new T.Vector3(),step=new T.Vector3()
 let eyeSpeed=0,focused=true,padReady=false,blockedPad=false
 const pad={x:0,y:0,rx:0,ry:0,lift:0,boost:false,held:0}
 function clearPad(){pad.x=pad.y=pad.rx=pad.ry=pad.lift=pad.held=0;pad.boost=false}
 // Manual input, the heading of the body and the guided camera have
 // separate state. Looking sideways during a walk never moves the feet.
 let lookX=0,lookY=0,head=0,tilt=0,guide=null,linger=0
 function takeOver(){
  if(m.trip?.sample){
   m.yaw=m.fa;m.pitch=m.fp
   m.resumePath=m.trip.distance<m.trip.total-.15?m.trip:null
  }
  m.trip=null;guide=null;lookX=lookY=linger=0
 }
 function stop(){k.clear();m.yaw=m.fa;m.pitch=m.fp;m.vel.set(0,0,0);m.tx=m.ty=m.tz=eyeSpeed=0;drag=false;clearPad();padReady=false}
 // Poll only standard mappings. Resume from a neutral stick after a focus
 // change or a destination jump, so a held button cannot trigger a second jump.
 function stickScale(x,y){
  const r=Math.hypot(x,y)
  if(r<=.15)return 0
  const t=Math.min(1,(r-.15)/.85)
  return t*(.36+.64*t)/r
 }
 function gamepad(){
  const nav=window.navigator
  if(blockedPad||!nav?.getGamepads||!focused||document.hidden)return
  let pads
  try{pads=nav.getGamepads()}catch{blockedPad=true;clearPad();return}
  let input
  for(const p of pads)if(p?.connected&&p.mapping==='standard'&&p.axes.length>=4){input=p;break}
  if(!input){clearPad();padReady=false;return}
  const [x,y,u,v]=input.axes,b=input.buttons
  const l=stickScale(x,y),r=stickScale(u,v)
  const lift=(b[7]?.value||0)-(b[6]?.value||0)
  const bits=(b[0]?.pressed?1:0)|(b[14]?.pressed?2:0)|(b[12]?.pressed?4:0)|(b[15]?.pressed?8:0)
  if(!padReady){
   if(l||r||bits||Math.abs(lift)>.1)return
   padReady=true
  }
  pad.x=x*l;pad.y=-y*l;pad.rx=u*r;pad.ry=-v*r
  pad.lift=Math.sign(lift)*Math.max(0,Math.abs(lift)-.06)/.94
  pad.boost=!!b[5]?.pressed
  const pressed=bits&~pad.held;pad.held=bits
  if(l||Math.abs(pad.lift)>.04)takeOver()
  if(pressed&1)window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyF',key:'f',cancelable:true}))
  else if(pressed&14)mode(pressed&2?'walk':pressed&4?'fly':'boat')
 }
 // Solve the critical spring exactly over each movement substep. The target
 // remains the measured stair tread; camera easing never selects a floor.
 function easeEye(dt,rate){
  const z=support+1.58,d=p.z-z,b=eyeSpeed+rate*d,f=Math.exp(-rate*dt)
  eyeSpeed=(eyeSpeed-rate*b*dt)*f
  p.z=z+clamp((d+b*dt)*f,-.29,.142)
  if(Math.abs(p.z-z)<1e-6&&Math.abs(eyeSpeed)<.0001){eyeSpeed=0;p.z=z}
 }
 // Probe the leading arc of a small body. A point test lets the eye pass
 // through a wall whenever the near plane straddles the grid cell.
 function clear(x,y,z,dx,dy){
  const f=floorAt(x+dx,y+dy,z)
  return f>.075&&Math.abs(f-z)<.41
 }
 function room(x,y,z,dx,dy){
  const a=.152*dx,b=.152*dy
  return clear(x,y,z,a,b)&&clear(x,y,z,.69*(a-b),.69*(b+a))&&clear(x,y,z,.69*(a+b),.69*(b-a))
 }
 let support=null,lastX,lastY
 let drag=false,px=0,py=0,instant=false
 const sensitivity=()=>clamp(m.fov/45,.22,1)
 const free=()=>{takeOver();m.active=true}
 function jump(d,soft=true){
  if(typeof d==='string')d=destinations.find(e=>e.id===d)
  if(!d)return
  stop();free();m.resumePath=null;m.crossing=m.moored=m.berthYaw=null
  const [x,y,z,a,b,c,f]=d.view
  support=d.mode==='walk'?floorAt(x,y,z-1.58):null
  if(d.mode==='walk'&&!(support>.075)){
   support=null;onChange();tell('此处无法落脚，请移至岸上或廊内');return
  }
  const newZ=support===null?z:support+1.58
  lastX=x;lastY=y;m.id=d.id
  // Preserve a boat from the actual paused frame, without moving the fly
  // camera onto its centreline. null means the film shows open water.
  m.filmBoat=d.filmBoat
  if(d.filmBoat)m.moored={berth:new T.Vector3(...d.filmBoat),yaw:0,boatId:d.id}
  const dir=Math.atan2(a-x,b-y),tilt=Math.atan2(c-newZ,Math.hypot(a-x,b-y))
  m.yaw=m.fa=dir;m.pitch=m.fp=tilt;m.fov=m.fy=f;m.mode=d.mode;p.set(x,y,newZ)
  m.step=0;instant=true;onChange(d)
 }
 function mode(to){
  if(to===m.mode||m.crossing)return
  if(m.mode!=='fly'&&to!=='fly'){
   const next=exchange(m)
   if(next){
    const {id,x,y}=next
    const z=to==='walk'?landing(x,y)+1.58:1.2
    stop();free()
    const start=p.clone(),end=new T.Vector3(x,y,z),berth=to==='boat'?end:start
    const yaw=to==='walk'&&store.boats.length?-store.boats[0].rotation.z:m.moored?.yaw??m.fa
    m.crossing={start,end,berth,yaw,to,id,boatId:m.id,age:0,seconds:Math.max(1.38,.89+start.distanceTo(end)*.265)}
    m.moored=null;onChange()
    return
   }
   if(m.mode==='boat'||atFan(p.x,p.y)){
    tell(m.mode==='boat'?'请再靠近岸边或码头':'请先走到水边再登舟')
    return
   }
  }
  stop();free();m.resumePath=null
  if(to==='boat'){
   if(!wet(p.x,p.y)){
     if(p.x>1375&&p.y>0&&Math.hypot(p.x-1528,p.y-202)<185)jump('moonBoat')
     else if(Math.hypot(p.x-1242,p.y-551)<180)jump('havenBoat')
     else if(Math.hypot(p.x-252,p.y+423)<249)jump('cross')
     else if(Math.hypot(p.x-1009,p.y-152)<168)jump('fuhai')
     else if(Math.hypot(p.x,p.y)<92)jump('pond')
     else {tell('离可泛舟的水面较远，可在舆图选码头');return}
     return
   }
   p.z=1.2;m.pitch=-.04
  }
  if(to==='walk'){
   const z=landing(p.x,p.y,p.z-1.58)
   if(m.id==='heaven'&&p.z>33&&Math.hypot(p.x-1182,p.y-462)<16)return jump('haven')
   if(m.id==='changchun'&&p.z>17&&Math.hypot(p.x-1564,p.y-159)<16)return jump('moon')
   if(z<.08){
    if(p.y<153&&Math.hypot(p.x-1528,p.y-148)<21){jump('moon');return}
    if(p.y<506&&Math.hypot(p.x-1242,p.y-505)<24){jump('haven');return}
    if((m.id==='qichun'&&p.y< -801)&&Math.hypot(p.x-1456,p.y+778)<64){jump('jade');return}
    if(p.y< -24&&Math.hypot(p.x-9,p.y+28.6)<23){jump('hallway');return}
    tell('此处无法落脚，请移至岸上或廊内');return
   }
   support=z;lastX=p.x;lastY=p.y
   p.z=z+1.58;m.pitch=clamp(m.pitch,-.37,.37)
  }
  if(to!=='walk')support=null
  if(to!=='fly')m.fy=clamp(m.fy,51,68)
  m.mode=to;m.moored=m.berthYaw=null;m.filmBoat=undefined;instant=true;onChange()
 }
 function animate(points,seconds,d){
  stop();m.mode='fly';m.id=d.id;onChange(d)
  m.trip={curve:new T.CatmullRomCurve3(points.map(v=>new T.Vector3(...v))),look:new T.CatmullRomCurve3(points.map(v=>new T.Vector3(...v.slice(3)))),seconds,elapsed:0}
 }
 function swivel(dx,dy){
  if(m.trip?.sample){
   lookX=clamp(lookX+dx,-Math.PI,Math.PI);lookY=clamp(lookY+dy,-1.42,1.42);linger=1.25
  }else{
   m.yaw+=dx;m.pitch=clamp(m.pitch+dy,-1.54,1.54)
  }
 }
 canvas.addEventListener('pointerdown',e=>{
  if(!m.active||drag!==false||document.pointerLockElement===canvas)return
  if(!m.trip?.sample)free()
  canvas.setPointerCapture(e.pointerId);drag=e.pointerId;px=e.clientX;py=e.clientY
 })
 canvas.addEventListener('pointermove',e=>{
  if(!m.active)return
  if(document.pointerLockElement===canvas||drag===e.pointerId){
   const locked=document.pointerLockElement===canvas
   const scale=m.look*sensitivity()
   swivel((locked?e.movementX:e.clientX-px)*scale,-(locked?e.movementY:e.clientY-py)*scale)
   px=e.clientX;py=e.clientY
  }
 })
 for(const n of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(n,e=>{if(e.pointerId===drag)drag=false})
 canvas.oncontextmenu=e=>e.preventDefault()
 canvas.addEventListener('wheel',e=>{e.preventDefault();if(m.active)m.fy=clamp(m.fy+clamp(e.deltaY,-80,80)*.08*sensitivity(),6,86)},{passive:false})
 window.addEventListener('keydown',e=>{if(!m.active||e.metaKey||e.altKey||e.ctrlKey)return
  if(/^(Key[WASDQE]|Arrow|Shift)/.test(e.code)){
   e.preventDefault()
   if(e.code.startsWith('Key')&&(m.mode==='fly'||!/[QE]$/.test(e.code)))free()
   k.add(e.code)
  }
 })
 window.addEventListener('keyup',e=>k.delete(e.code))
 window.addEventListener('blur',()=>{focused=false;stop()})
 window.addEventListener('focus',()=>{focused=true})
 window.addEventListener('gamepaddisconnected',()=>{clearPad();padReady=false})
 function tick(dt){
  const before=p.clone(),az=m.fa,el=m.fp,prev=m.fov
  if(m.active&&!m.crossing)gamepad()
  const axis=(a,b)=>Number(k.has(a))-Number(k.has(b))
  const fly=m.mode==='fly',boat=m.mode==='boat'
  if(!fly&&!boat&&!m.trip&&!m.crossing&&(support===null||p.x!==lastX||p.y!==lastY||Math.abs(p.z-1.58-support)>.82)){
   // A saved free camera can be restored immediately after jump().
   support=floorAt(p.x,p.y,p.z-1.58)
   if(!(support>.075)||Math.abs(support-p.z+1.58)>.82){
    stop();support=null;m.mode='fly';instant=true;onChange()
    tell('此处无法落脚，请移至岸上或廊内');return true
   }
  }
  const turn=dt*sensitivity(),gain=clamp(m.look/.00265,.4,2)
  const ax=(axis('ArrowRight','ArrowLeft')*1.62+pad.rx*2.12*gain)*turn
  const ay=(axis('ArrowUp','ArrowDown')*1.22+pad.ry*1.51*gain)*turn
  if(m.active&&(ax||ay))swivel(ax,ay)
  if(m.active&&m.crossing){
   const c=m.crossing,t=Math.min(1,(c.age+=dt)/c.seconds)
   // Smooth both ends, gain height early when stepping up, sit late on boarding.
   const h=t*t*(3-2*t)
   p.lerpVectors(c.start,c.end,h)
   p.z+=.167*(1.-Math.cos(t*Math.PI*2))
   if(t===1){
    stop();m.crossing=null;m.id=c.id;m.mode=c.to
    if(c.to==='walk'){support=p.z-1.58;lastX=p.x;lastY=p.y;m.moored=c}
    else {support=null;m.berthYaw=c.yaw}
    instant=true;onChange()
   }
  }else if(m.active&&m.trip?.sample){
   if(guide!==m.trip){guide=m.trip;head=m.fa;tilt=m.fp}
   const next=m.trip.sample(dt,m.pace)
   p.x=lastX=next.p[0];p.y=lastY=next.p[1];support=floorAt(p.x,p.y,support);p.z=next.p[2];eyeSpeed=0
   const d=next.yaw-head
   if(!guide.paused){
    head+=Math.atan2(Math.sin(d),Math.cos(d))*(-Math.expm1(-4.5*dt))
    tilt+=(next.pitch-tilt)*(-Math.expm1(-7*dt))
    if(drag===false&&(linger-=dt)<=0){const k=Math.exp(-2.8*dt);lookX*=k;lookY*=k}
   }
   m.yaw=head+lookX;m.pitch=clamp(tilt+lookY,-1.54,1.54)
   if(next.end){takeOver();onChange();tell('行至此处　可自由走动')}
  }else if(m.active&&m.trip){
   const tour=m.trip; tour.elapsed+=dt;const u=Math.min(1,tour.elapsed/tour.seconds)
   p.copy(tour.curve.getPointAt(u))
   const target=tour.look.getPointAt(u).sub(p)
   m.yaw=m.fa=Math.atan2(target.x,target.y);m.pitch=m.fp=Math.atan2(target.z,Math.hypot(target.x,target.y));m.fy=51
   if(u===1){m.trip=null;onChange()}
  }else if(m.active){
   m.pitch=clamp(m.pitch,-1.54,1.54)
   const boost=k.has('ShiftLeft')||k.has('ShiftRight')||pad.boost
   const f=axis('KeyW','KeyS')+m.ty+pad.y,r=axis('KeyD','KeyA')+m.tx+pad.x
   const lift=axis('KeyE','KeyQ')+(m.tz||0)+pad.lift
   const speed=(fly?clamp(3.6+Math.max(0,p.z-3)*.47,3.6,240)*(boost?1:sensitivity()**1.42):boat?2.6:1.61)*(boost?(fly?5:2.55):1)*m.pace
   // Steer along the camera's current arc, without the previous frame's yaw lag.
   const a=m.fa+(m.yaw-m.fa)*(-Math.expm1(-31*dt)),c=Math.cos(a),s=Math.sin(a),cf=fly?Math.cos(m.fp):1
   const goal=velocity.set(s*f*cf+c*r,c*f*cf-s*r,fly?lift+f*Math.sin(m.fp):0)
   if(goal.lengthSq()>1)goal.normalize()
   goal.multiplyScalar(speed)
   // A short forward sounding eases arrival before the bow reaches the bank.
   if(boat&&goal.lengthSq()>.05&&!wet(p.x+goal.x*.24,p.y+goal.y*.24))goal.multiplyScalar(.38)
   // Integrate the damped velocity analytically. Sampling only its end value
   // gives different braking distances at 20 and 120 frames per second.
   const idle=goal.lengthSq()<.00002,reverse=m.vel.dot(goal)<0
   const rate=boat?(reverse?8.2:idle?5.8:4.9):fly?(reverse?19:idle?16:13):(reverse?34:idle?32:21)
   const response=-Math.expm1(-rate*dt)
   step.copy(m.vel).sub(goal).multiplyScalar(response/rate).addScaledVector(goal,dt)
   m.vel.lerp(goal,response)
   if(m.vel.lengthSq()<.00002&&idle)m.vel.setScalar(0)
   if(fly){
    if(step.lengthSq()>0){
     p.add(step)
     // Outside of the registered gardens only aerial examination is supported.
     // The lower envelope rises continuously with distance from the traverse.
     p.x=clamp(p.x,-10600,7800);p.y=clamp(p.y,-6000,7170)
     const beyond=Math.max(0,-466-p.x,p.x-2494,-1202-p.y,p.y-790)
     p.z=clamp(p.z,.13+Math.min(1410,beyond*.214),6800)
    }
   }else{
    const count=Math.max(1,Math.ceil(step.length()/(boat?.048:.028)))
    const spring=18+8.5*clamp(m.vel.length()-1.18,0,8)
    const dx=step.x/count,dy=step.y/count
    for(let i=0;i<count;i++){
     if(dx){
      const x=p.x+dx
      if(boat){if(wet(x,p.y))p.x=x}
      else{const h=floorAt(x,p.y,support);if(h>.075&&Math.abs(h-support)<.35&&room(x,p.y,h,Math.sign(dx),0)){p.x=x;support=h}}
     }
     if(dy){
      const y=p.y+dy
      if(boat){if(wet(p.x,y))p.y=y}
      else{const h=floorAt(p.x,y,support);if(h>.075&&Math.abs(h-support)<.35&&room(p.x,y,h,0,Math.sign(dy))){p.y=y;support=h}}
     }
     if(!boat)easeEye(dt/count,spring)
    }
    // Preserve tangential motion on walls and shores, discard only the
    // blocked component. Reversing from a wall must not fight stored speed.
    if(dx&&p.x===before.x)m.vel.x=0
    if(dy&&p.y===before.y)m.vel.y=0
    if(!boat){lastX=p.x;lastY=p.y}
   }
  }
  m.step+=p.distanceTo(before)*3.65
  const direct=document.pointerLockElement===canvas||drag!==false
  let t=direct?1:-Math.expm1(-52*dt)
  m.fa+=(m.yaw-m.fa)*t;m.fp+=(m.pitch-m.fp)*t;m.fov+=(m.fy-m.fov)*(1-Math.exp(-13*dt))
  const near=!fly?.067:p.z>1850?4:p.z>600?1.8:p.z>90?.72:p.z>23?.34:.075
  if(Math.abs(cam.fov-m.fov)>.002||cam.near!==near||instant){cam.fov=m.fov;cam.near=near;cam.updateProjectionMatrix()}
  cam.lookAt(p.x+Math.sin(m.fa)*Math.cos(m.fp),p.y+Math.cos(m.fa)*Math.cos(m.fp),p.z+Math.sin(m.fp))
  for(let g of store.boats){
   const mooring=m.crossing||m.moored
   g.visible=!!mooring||m.mode==='boat'||(m.id==='shore'&&m.filmBoat===undefined)
   if(mooring){g.position.set(mooring.berth.x,mooring.berth.y,0);g.rotation.z=-mooring.yaw}
   else if(m.mode==='boat'){g.position.set(p.x,p.y,0);g.rotation.z=-m.fa}
   else{g.position.set(8.96,-28.6,0);g.rotation.z=0}
  }
  const changed=instant||Math.abs(m.fa-az)+Math.abs(m.fp-el)>.00001||Math.abs(m.fov-prev)>.003||p.distanceToSquared(before)>1e-8
  instant=false;return changed
 }
 return Object.assign(m,{tick,exchange:()=>exchange(m),modeTo:mode,stop,jump,animate,takeOver})
}

// Build the themed wildlife on the Pixel V2 rigs, including all seasonal poses.
const {fs,path,blank,load,cut,raw,paste,rect,root}=require('./lib')
const output=process.argv.find(a=>a.startsWith('--to='))
const target=output?path.resolve(output.slice(5)):root
const art=path.join(root,'hibit-art')
const seasons=['Spring','Summer','Autumn','Winter']
const spec=JSON.parse(fs.readFileSync(path.join(art,'seasons/manifest.json')))
const profiles={
 // Coat ramp, secondary color pair, predator palette (8+1), forest palette and fish.
 classic:['2f221e 633827 b66a35 e3a960 fff1cd','224780 558ac6','2c2229 6a3123 9e4225 c75f2a df863d edaa65 f6d29a fff3d8 fff7e4','704432 bf7839 e7b56d ffe9bd 273857','dfab56 815833'],
 storybook:['3b2736 775267 b58e94 e8d1b7 fff7dc','42713c b5cc52','302137 54356c 794593 985ba9 a078bc c2a1d9 f0c3af fff0cf fff7e2','795575 be9196 ead3b6 fff5d2 3d542b','cbb3ee 8259a1'],
 japanese:['33211e 6b3929 a7552e ce8348 ffe9c3','8e231a eb3b21','352331 8f332c c64428 dc7553 c59884 e3c3ac f1decb fff6e0 fff9ec','753931 b65a37 e6935a fff2d4 98221c','f5e3c3 cf4828'],
 country:['2a211f 523229 8c5230 d19958 f4dcab','ac451d ed862c','241d28 35303a 51404a 7b6461 a28473 d0914a f2d4af fff7d9 fffff2','523632 a46d43 d9a35c ffedcb 35262b','86afae 555751'],
 candyland:['661937 9c2552 d83674 f9709c ffebbb','77dcd6 fff9cc','183b29 286838 3d893b 5aae43 83cd55 a3e57a d1f399 effaba fff8db','a33763 e25d90 ff96ac fff0ca 602441','f88587 b63558'],
 cyberpunk:['130e25 302144 51376b 80548d e9a6db','12bfd2 fa45ac','17102b 312045 4c3369 6b4684 9362a6 c392cc 33deec fe43ab f386cc','322040 594476 19c8d5 f747b3 150f2d','2ad6e4 da3994'],
 future:['1e3040 42607a 9fbbc2 e2e3ce fffce5','1ba9ab d69c39','1e2b3a 496478 778c98 9caeb4 b5c4c7 d0deda fff9db 2dcabe e9ac51','405a6c a4c0c6 29c5b9 fff7d9 172e40','bcebed 279c9a']
}
const rgb=s=>s.split(' ').map(x=>parseInt(x,16))
const lum=n=>((n>>16)*3+((n>>8)&255)*6+(n&255))/10
function mix(a,b,f){
 return [16,8,0].reduce((v,k)=>v|(Math.round(((a>>k)&255)*(1-f)+((b>>k)&255)*f)<<k),0)
}
const color=(t,x,y)=>t.b.readUIntBE(4*(x+y*t.w),3)
const solid=(t,x,y)=>x>=0&&y>=0&&x<t.w&&y<t.h&&t.b[(x+t.w*y)*4+3]!==0
const pixel=(t,x,y,c)=>rect(t,x,y,1,1,c)
const clone=t=>cut(t,[0,0,t.w,t.h])
function points(t,c,coords,inside=true){
 for(const [x,y] of coords)if(!inside||solid(t,x,y))pixel(t,x,y,c)
}
function palette(t){
 let p=new Set()
 for(let k=0;k<t.b.length;k+=4)if(t.b[k+3])p.add(t.b.readUIntBE(k,3))
 return [...p].sort((a,b)=>lum(a)-lum(b))
}
function ramp(p,v){
 const t=Math.min(1,Math.max(0,v))*(p.length-1),i=Math.floor(t)
 return mix(p[i],p[Math.min(p.length-1,i+1)],t-i)
}
function seasonal(c,z){
 if(z==='Summer')return c
 return z==='Winter'?mix(c,0xb6cbe0,.16):z==='Autumn'?mix(c,0xd07328,.07):mix(c,0x99bc79,.05)
}
function paint(t,fn){
 const next=clone(t)
 for(let y=0;y<t.h;y++)for(let x=0;x<t.w;x++)if(solid(t,x,y))pixel(next,x,y,fn(color(t,x,y),x,y))
 return next
}
function stag(t,id,z,pose){
 const [coat,accent]=profiles[id].map(rgb),[A,B]=accent
 const down=pose===4
 const [cx,cy,ax,ay,eyeX,eyeY]=[
  [23,11,24,4,27,7],[23,13,25,7,29,11],[22,16,26,13,29,17],[21,19,25,20,26,24],[37,39,40,28,49,40]
 ][pose]
 // Keep all original value changes. Antlers and forehead have their own hue.
 const out=paint(t,(c,i,j)=>{
  let v=(lum(c)-30)/151
  if(id==='country'&&i>=cx-2&&i<cx+4&&j>=cy-3&&j<=cy+5)v*=.67
  if(id==='storybook'||id==='future')v=Math.sqrt(Math.max(0,v))*.98
  if(j<=ay&&i>=ax-3){
   if(id==='future'||id==='storybook')return ramp([0x523522,0xac7126,0xf2c456,0xffec9b],v*1.32)
   if(id==='cyberpunk')return ramp([0x05465e,A,0x87ffff],v*1.21)
   if(id==='country')v*=.71
  }
  return seasonal(ramp(coat,v),z)
 })
 const highlight=coat[4],d=coat[0]
 if(id==='classic'||id==='japanese'){
  const spots=id==='classic'?[[13,14],[16,15],[18,14]]:[[12,14],[14,16],[16,14],[18,16],[20,15]]
  points(out,highlight,down?[[14,32],[18,31],[19,33],[23,32],[27,33],[21,35]]:spots)
  points(out,A,[[cx-1,cy-1],[cx,cy],[cx+1,cy],[cx+2,cy+1],[cx+3,cy+1]])
  points(out,B,[[cx,cy-1],[cx+1,cy],[cx+2,cy],[cx+3,cy+1]])
  if(!down&&pose<2)points(out,B,[[cx+2,cy+2],[cx+2,cy+3]],false)
 }else if(id==='storybook'){
  points(out,0xdfaf49,down?[[15,33],[16,34],[17,33],[18,32],[21,33],[23,34]]:[[12,15],[13,16],[14,15],[16,14],[17,15]])
  points(out,A,[[cx-2,cy],[cx-1,cy],[cx,cy+1],[cx+1,cy+2],[cx+2,cy+2],[cx+3,cy+1]])
  points(out,B,[[cx-1,cy-1],[cx+1,cy+1],[cx+3,cy]])
  points(out,A,[[ax-2,ay-3],[ax+4,ay-1]],false)
  points(out,B,[[ax-3,ay-3],[ax+5,ay-2]],false)
 }else if(id==='country'){
  if(pose<2)points(out,coat[1],[[ax-4,ay-2],[ax-3,ay-1],[ax-2,ay-1],[ax-1,ay],[ax-4,ay-3],[ax-6,ay-3],[ax-5,ay-2]],false)
  points(out,coat[1],[[cx+3,cy+2],[cx+3,cy+3],[cx+2,cy+4],[cx+2,cy+5]],pose>=2)
 }else if(id==='candyland'){
  points(out,highlight,down?[[16,32],[23,33],[30,32],[33,34]]:[[13,15],[15,14],[18,16]])
  points(out,A,[[cx-1,cy],[cx,cy+1],[cx+1,cy+1],[cx+2,cy+1]])
 }else{
  const tech=id==='future'
  const stripe=down?[[12,35],[13,34],[14,34],[15,34],[16,35],[17,35],[18,36],[19,36],[20,36],[21,36],[22,35],[23,35],[24,34],[25,34],[26,34],[27,34],[28,35],[29,35]]:[[11,16],[12,15],[13,15],[14,15],[15,16],[16,16],[17,16],[18,15],[19,15]]
  points(out,tech?A:B,stripe)
  if(tech){
   let jx=down?32:pose<2?21:20,jy=down?37:pose<2?16:18
   points(out,d,[[jx-1,jy],[jx,jy-1],[jx+1,jy],[jx,jy+1]])
   pixel(out,jx,jy,A)
   points(out,B,[[jx+1,jy-1],[jx-1,jy+1],[jx,jy+1],[jx+1,jy]])
   if(!down)points(out,B,[[10,21],[21,22],[8,27],[21,27]])
  }else{
   points(out,A,[[11,17],[10,18],[11,19],[21,19],[21,20],[22,21],[cx,cy],[cx+1,cy+1],[cx+2,cy+1]])
  }
  if(!down){points(out,d,[[eyeX-1,eyeY],[eyeX,eyeY],[eyeX+1,eyeY]]);points(out,tech?A:B,[[eyeX,eyeY],[eyeX+1,eyeY]])}
 }
 return out
}
function predator(t,id,z,rest){
 const p=rgb(profiles[id][2]).map(c=>seasonal(c,z)),src=palette(t)
 const out=paint(t,(c,x,y)=>{
  const i=src.indexOf(c),k=Math.min(7,i)
  if(rest&&i===8)return p[8]
  if(id==='future')return p[[0,2,3,3,4,5,5,6][k]]
  if(id==='cyberpunk')return p[[0,1,2,3,3,4,5,5][k]]
  if(id==='japanese')return p[[0,4,5,5,6,6,7,7][k]]
  if(id==='country')return p[[0,1,1,2,3,4,6,7][k]]
  return p[k]
 })
 const dot=(n,coords)=>points(out,p[n],coords)
 const dy=rest?14:0
 if(id==='classic'||id==='japanese'){
  // Pale muzzle, pointed ears and fox brush.
  for(let y=0;y<t.h;y++)for(let x=0;x<t.w;x++)if(solid(t,x,y)){
   if((rest?x>47&&y>38:x>=48&&y>34)){
    const ix=src.indexOf(color(t,x,y))
    pixel(out,x,y,id==='classic'?p[ix<2?5:7]:p[ix<2?1:2])
   }
   if(y<dy+15&&(x<13||x>14))pixel(out,x,y,p[id==='classic'?1:2])
  }
  if(id==='japanese'){
   dot(3,[[11,dy+13],[17,dy+13],[18,dy+14]])
   dot(2,rest?[[8,39],[9,40],[10,40],[11,40],[35,31],[36,30],[37,30],[38,30],[39,31],[39,32],[38,33],[37,32]]:[[9,23],[10,24],[11,24],[12,23],[34,26],[35,25],[36,25],[37,25],[38,26],[38,27],[37,28],[36,27]])
   dot(1,[[8,dy+16],[9,dy+16],[10,dy+16]])
  }
  points(out,p[1],[[9,dy+9],[9,dy+8],[10,dy+9],[16,dy+9],[16,dy+8],[17,dy+9]],false)
 }else if(id==='country'){
  dot(7,rest?[[11,32],[12,32],[12,33],[13,33],[12,34],[11,35],[10,36],[11,36],[10,37],[9,37],[30,30],[31,31],[32,32],[33,33],[34,34]]:
  [[11,17],[12,17],[11,18],[11,19],[12,19],[10,20],[11,20],[10,21],[9,22],[10,22],[27,21],[28,22],[29,23],[30,24],[31,25],[32,26],[33,27]])
  for(let j=0;j<3;j++)for(let i=0;i<11;i++)dot(5,[[rest?20+i:15+i,(rest?39:29)-Math.floor(i*.72)+j]])
 }else if(id==='storybook'){
  for(const [x,y] of rest?[[36,31],[43,35],[26,34]]:[[33,25],[39,29],[19,24]])dot(6,[[x-1,y],[x+1,y],[x,y+1],[x,y-1],[x,y]])
  dot(7,rest?[[36,31],[43,35]]:[[33,25],[39,29]])
 }else if(id==='candyland'){
  dot(6,rest?[[30,33],[31,32],[32,31],[33,31],[34,32],[35,33]]:[[26,26],[27,25],[28,24],[29,24],[30,25],[31,26]])
 }else{
  const neon=id==='cyberpunk',a=neon?6:7,b=neon?7:3
  const [cx,cy]=rest?[26,36]:[22,28]
  const line=rest?[[29,34],[30,33],[31,32],[32,31],[33,31],[34,31],[35,31],[36,31],[37,32],[38,33],[39,33],[40,33]]:
   [[25,27],[26,26],[27,26],[28,25],[29,24],[30,24],[31,24],[32,24],[33,24],[34,24],[35,25],[36,26],[37,26],[38,26]]
  dot(neon?b:a,line)
  for(let j=-3;j<=3;j++)for(let i=-3;i<=3;i++){
   let r=i*i+j*j
   if(r<=10)dot(r>=8?1:r>=4?b:a,[[cx+i,cy+j]])
  }
  dot(6,[[cx-1,cy-1],[cx,cy-1]])
  if(!rest){
   dot(neon?7:0,[[6,19],[7,19],[8,19],[9,19],[10,19],[11,19],[12,19],[13,19],[8,20],[9,20],[10,20],[11,20]])
   dot(neon?5:a,[[8,19],[9,19],[10,19]])
   dot(a,[[36,31],[37,32],[38,33],[39,33],[39,34],[39,35],[22,39],[23,39],[24,39],[41,40],[42,40],[43,40]])
  }
 }
 // Use the native grid for breed-specific profiles. Keep the nose and the
 // four contact points in place in both poses.
 const remove=(x,y)=>{if(solid(out,x,y))out.b.writeUInt32BE(0,(y*out.w+x)*4)}
 function tip(x,y,w,h,dir,delta){
  const source=clone(out)
  for(let i=x;i<x+w;i++)for(let j=y;j<y+h;j++)remove(i,j)
  for(let i=x;i<x+w;i++)for(let j=y;j<y+h;j++)if(solid(source,i,j)){
   const f=(i-x)/w
   pixel(out,i+Math.round(delta*f),j+Math.round(dir*f*f),color(source,i,j))
  }
 }
 if(id==='classic'||id==='japanese'){
  if(!rest)tip(43,24,14,22,id==='classic'?-5:-7,0)
  else tip(44,32,12,14,id==='classic'?-2:-3,0)
  // Both foxes have triangular ears. The shrine fox carries the longer points.
  if(id==='japanese'){
   points(out,p[2],[[9,dy+7],[16,dy+7],[10,dy+8],[17,dy+8]],false)
   points(out,p[7],[[10,dy+11],[11,dy+12],[17,dy+11],[18,dy+12]])
  }
 }else if(id==='country'){
  points(out,p[1],[[8,dy+12],[7,dy+13],[7,dy+14],[8,dy+14],[17,dy+12],[18,dy+12],[19,dy+13],[20,dy+14]],false)
  for(let j=0;j<2;j++)for(let i=0;i<13;i++)remove(8+i,dy+10+j)
  if(!rest)tip(44,24,13,22,-4,0)
 }else if(id==='storybook'){
  if(!rest)tip(44,23,13,23,-9,0)
  else tip(44,35,12,11,-3,0)
  points(out,p[3],[[9,dy+10],[8,dy+9],[16,dy+10],[15,dy+9]],false)
 }else if(id==='future'||id==='cyberpunk'){
  const cp=id==='cyberpunk'
  if(!rest)tip(44,24,13,22,cp?-7:-4,0)
  for(let j=0;j<3;j++)for(let i=0;i<2;i++)pixel(out,(cp?16:15)+i,dy+9+j,p[j===0?(cp?7:6):1])
  if(!rest){
   for(let j=0;j<3;j++)for(let i=0;i<3-j;i++)remove(55-i,cp?37-j:40-j)
   dot(cp?6:7,[[45,31],[46,32],[47,33]])
  }
 }else if(id==='candyland'){
  if(!rest)tip(44,24,13,22,-3,0)
  points(out,p[2],[[8,dy+12],[8,dy+13],[17,dy+10],[18,dy+11],[19,dy+12]],false)
 }
 return out
}
function stamp(t,x,y,rows,p){
 rows.forEach((row,j)=>[...row].forEach((ch,i)=>{if(ch!=='.')pixel(t,x+i,y+j,p['dbhcn'.indexOf(ch)])}))
}
// These match the forest renderer's 22x16 doe, 12x9 leporids and 20x13 flyovers.
function glade(id){
 const p=rgb(profiles[id][3]),sheet=blank(66,32),frames={forestDoe:sheet}
 for(let winter=0;winter<2;winter++)for(let frame=0;frame<3;frame++){
  const t=blank(22,16),s=frame===1?1:0
  const q=winter?p.map(c=>seasonal(c,'Winter')):p
  const a=(x,y,...rows)=>stamp(t,x,y,rows,q)
  a(5-s,9,'d......d','d......d','.d.....d','.d....d','.n....n')
  a(2,5,'...hhhhhh....','c.hbbbbbbhhb.','ccbbbhhhbbbbb','.hbbbbbcccbbd','..bbbbcc..bd.','..db......bd.')
  a(4+s,10,'b.......b','b.......b','d.......b','d.......d','n.......n')
  if(frame===2)a(13,7,'bh..b...','bbh.hb..','.bbhhb..','..bbbnb.','...bccc.','....bc.n')
  else a(12,0,'...d..b...','...bh.h...','....bhb...','....bbbh..','...bbhnbbn','...bh..cc.','..bbh.....','.bbh......','bbh.......')
  if(id==='classic'){a(5,6,'c.c.c','.c.c');a(13,7,'nn','.n')}
  if(id==='japanese'){a(6,6,'c.c','.c.c');a(13,7,'nn','..n','..n')}
  if(id==='country'){a(11,6,'..d','.ddd','ddd','dd')}
  if(id==='storybook'){a(6,6,'.c.','chc','.c');a(12,7,'n.n','.n')}
  if(id==='cyberpunk'){a(5,6,'nnnnnn','..hhhn');a(12,7,'cc','.c');if(frame!==2)a(17,4,'dcc')}
  if(id==='future'){a(5,6,'cccccc','..hhhbhd','....bdhd');if(frame!==2)a(18,4,'nh')}
  if(id==='candyland')a(5,6,'c.h.c','.c.h')
  paste(sheet,t,22*frame,winter*16)
 }
 for(let k of ['kit','rabbit','hare']){
  const t=blank(12,9),q=p.map(c=>k==='hare'?mix(c,0xf7f2ed,.44):k==='kit'?mix(c,0xffda94,.1):c)
  const a=(x,y,...rows)=>stamp(t,x,y,rows,q)
  a(0,0,...(k==='kit'?['.......d....','......bb....']:['.....d..d...','.....bh.b...']),'......bhb...','...hhbbbbb..','..hbbbbbnb..','cbbbbhbcccn.','.hbbbbbcc...','..bbdd..b...','..dcc...dc..')
  if(id==='storybook')a(2,4,'.c','chc','.c')
  if(id==='classic')a(6,5,'dn','nd')
  if(id==='country')a(1,5,'dcc','.cc')
  if(id==='candyland')a(2,4,'ccc','chc','.cc')
  if(id==='future'){a(3,4,'chc','hdh','chc');a(7,4,'nh')}
  if(id==='cyberpunk'){a(7,4,'cnc');a(2,4,'.hh','h')}
  if(id==='japanese'){a(5,1,'n..n');a(6,5,'nn','.n')}
  if(id==='classic'||id==='country')a(4,1,'b')
  if(id==='storybook'||id==='japanese')a(4,0,'bh')
  if(id==='future'||id==='candyland')a(7,0,'h')
  if(id==='cyberpunk')a(4,2,'dd')
  frames['fauna-'+k]=t
 }
 for(const kind of ['bluebird','goose','swallow','chickadee','eagle'])for(let up of [false,true]){
  const t=blank(20,13),q=[...p]
  if(kind==='bluebird')[q[1],q[2]]=[q[2],q[1]]
  if(kind==='chickadee')[q[0],q[1]]=[q[1],q[0]]
  if(kind==='eagle')q[1]=mix(p[0],p[1],.4)
  const a=(x,y,...rows)=>stamp(t,x,y,rows,q)
  if(up)a(3,0,'..d........','.dbd....d..','..hbd...bd.','...hbddbb..','....hbbb...','.....hbb...')
  else a(3,2,'d..........','.hb........','..hbbd.....','....hbbbd..')
  a(0,5,'.......hhbb....','....bbbdbbbb...','..bbbbbbhbbbbb.','ddddd...bbbcc..')
  if(kind==='eagle'){a(0,7,'.cc','cc.');a(13,5,'.cc..','ccccn','.cc..')}
  else if(kind==='goose')a(12,4,'.....dd.','....ddcn','..ddd...','bbd.....')
  else a(12,5,'.db..','bdccn')
  if(up)a(5,8,'.bbd','bd..')
  else a(5,8,'..hbbd.','.hbbd..','.bbd...','bd.....','d......')
  if(id==='classic')a(7,5,'ch','..c')
  if(id==='storybook')a(8,5,'.c','chc')
  if(id==='country')a(8,5,'ddd','.dd')
  if(id==='japanese')a(11,6,'nn','.n')
  if(id==='future')a(8,5,'cc','hdh','chn')
  if(id==='cyberpunk')a(6,6,'hhccc','..hhh')
  if(id==='candyland')a(3,6,'chch','hchc')
  // Alternate crests, forked tails and wing tips with the existing two-frame beat.
  if(kind!=='goose'&&kind!=='eagle'){
   if(id==='classic')a(1,7,'d','dh')
   if(id==='storybook')a(13,4,'ch','hb')
   if(id==='japanese')a(2,9,'dd')
   if(id==='country')a(3,6,'bb')
   if(id==='future')a(2,7,'hh','dd')
   if(id==='cyberpunk')a(0,7,'nd','ch')
   if(id==='candyland')a(1,9,'ch')
  }
  frames['fauna-'+kind+(up?'-up':'-glide')]=t
 }
 const fish=blank(20,5)
 for(let j=0;j<2;j++)stamp(fish,j*10,0,j?['b.........','bb.ddddd..','.bddddddd.','bb.ddddd..','b.........']:['..........','b..ddddd..','bbddddddd.','b..ddddd..','..........'],rgb(profiles[id][4]))
 frames.pondTrout=fish
 return frames
}
function limit(t,n){
 // Preserve the original number of tones. Combine only near neighbours in RGB.
 const hist=new Map()
 for(let k=0;k<t.b.length;k+=4)if(t.b[k+3]){let c=t.b.readUIntBE(k,3);hist.set(c,1+(hist.get(c)||0))}
 const groups=[...hist].map(([c,w])=>({c,w,set:[c]}))
 while(groups.length>n){
  let best=Infinity,pair
  for(let i=0;i<groups.length;i++)for(let j=i+1;j<groups.length;j++){
   const a=groups[i],b=groups[j],v=[16,8,0].reduce((s,k)=>s+(((a.c>>k)&255)-((b.c>>k)&255))**2,0)*a.w*b.w/(a.w+b.w)
   if(v<best){best=v;pair=[i,j]}
  }
  const [i,j]=pair,a=groups[i],b=groups[j]
  a.c=mix(a.c,b.c,b.w/(a.w+b.w));a.w+=b.w;a.set.push(...b.set);groups.splice(j,1)
 }
 const map=new Map(groups.flatMap(g=>g.set.map(c=>[c,g.c])))
 return paint(t,c=>map.get(c))
}
function matchContrast(t,base){
 const value=m=>{
  let sum=0,count=0
  for(let y=0;y<m.h;y++)for(let x=0;x<m.w;x++)if(solid(m,x,y)){
   const v=lum(color(m,x,y))
   for(const [i,j] of [[1,0],[0,1]])if(solid(m,x+i,y+j)){
    sum+=Math.abs(v-lum(color(m,x+i,y+j)));count++
   }
  }
  return sum/count
 }
 const factor=Math.max(.72,Math.min(1.1,value(base)/value(t)))
 const shades=palette(t),mid=shades[Math.floor(shades.length*.6)]
 const remap=new Map(shades.map(c=>[c,mix(mid,c,Math.min(1,factor))]))
 return paint(t,v=>remap.get(v))
}
function step(t,dir){
 const o=clone(t)
 for(let y=37;y<t.h;y++){
  o.b.fill(0,y*t.w*4,(y+1)*t.w*4)
  for(let x=0;x<t.w;x++)if(solid(t,x,y)){
   let delta=x<20?-1:x<30?1:x<39?-.9:x<46?1:0
   pixel(o,x+Math.round((y-37)*delta*dir*.39),y,color(t,x,y))
  }
 }
 return o
}
const groups=['shared',...seasons]
async function main(){
 const sheets={},original={},insects={}
 for(const z of seasons)if(z!=='Summer')sheets[z]=await load(path.join(art,'seasons',z.toLowerCase()+'.webp'))
 const buck=await load(path.join(art,'scene/buck-drinking.png'))
 for(let k of ['animal-deer','animal-deer-fallen','animal-wolf','animal-wolf-fallen','ambButterflyWhiteA','ambButterflyWhiteB','ambButterflyYellowA','ambButterflyYellowB','ambFirefly']){
  const item=spec.slots[k],img=await load(path.join(art,item.base))
  if(k.startsWith('amb'))insects[k]=img
  else for(let z of seasons)(original[z]??={})[k]=item[z]==='base'?img:cut(sheets[z],item[z])
 }
 const dir=path.join(target,'hibit-art/wildlife')
 if(process.argv.includes('--write'))fs.mkdirSync(dir,{recursive:true})
 function emit(f,b){
  if(process.argv.includes('--write'))fs.writeFileSync(f,b)
  else if(f.endsWith('.js')?fs.readFileSync(f,'utf8').replace(/\r\n/g,'\n')!==b.toString():!fs.readFileSync(f).equals(b))throw Error(f)
 }
 const layout={}
 for(const id of Object.keys(profiles)){
  const shared=glade(id),pieces={shared},p=profiles[id].map(rgb)
  for(let [k,t] of Object.entries(insects)){
   let c=palette(t)
   const pair=k==='ambFirefly'?[p[1][0],p[0][4]]:k.includes('White')?[p[3][0],p[0][4]]:[p[1][0],p[1][1]]
   shared[k]=paint(t,v=>v===c[0]?pair[0]:pair[1])
  }
  for(let [index,z] of seasons.entries()){
   const f=pieces[z]={}
   for(let [name,t] of Object.entries(original[z])){
    const v=name.includes('wolf')?predator(t,id,z,name.endsWith('fallen')):stag(t,id,z,name.endsWith('fallen')?4:0)
    f[name]=matchContrast(limit(v,palette(t).length),t)
   }
   for(let j=0;j<3;j++){
    const base=cut(buck,[j*40,index*30,40,30])
    f['animal-buck-drink-'+j]=matchContrast(limit(stag(base,id,z,j+1),palette(base).length),base)
   }
   if(id==='future')for(let j=0;j<2;j++)f['animal-wolf-step-'+j]=step(f['animal-wolf'],j?1:-1)
   for(const [key,t] of Object.entries(f)){
    const ref=key.startsWith('animal-buck-drink-')?cut(buck,[Number(key.slice(-1))*40,index*30,40,30]):
     original[z][key.startsWith('animal-wolf-step')?'animal-wolf':key]
    if(t.w!==ref.w||t.h!==ref.h||palette(t).length!==palette(ref).length)throw Error([id,z,key,'grid or color count'])
    for(let i=3;i<t.b.length;i+=4)if(t.b[i]!==0&&t.b[i]!==255)throw Error([id,z,key,'soft edge'])
   }
  }
  const sheet=blank(384,300),coords={}
  let x=0,y=0,height=0
  const cells=groups.flatMap(g=>Object.entries(pieces[g]).map(([key,t])=>({g,key,t}))).sort((a,b)=>b.t.h-a.t.h)
  for(const {g,key,t} of cells){
   if(x+t.w>sheet.w){y+=height+1;height=0;x=0}
   paste(sheet,t,x,y);(coords[g]??={})[key]=[x,y,t.w,t.h]
   x+=t.w+1;height=Math.max(height,t.h)
  }
  const tag=id==='future'?'future':'standard'
  if(layout[tag]&&JSON.stringify(coords)!==JSON.stringify(layout[tag]))throw Error('frame layout')
  layout[tag]=coords
  const encoded=await raw(cut(sheet,[0,0,sheet.w,y+height])).webp({lossless:true,effort:5}).toBuffer()
  emit(path.join(dir,id+'.webp'),encoded)
  console.log(id,encoded.length)
 }
 const js='// Pixel V2 frame sizes. Generated by tools/style-wildlife/pixel-animals.js\nconst layout = '+JSON.stringify(layout,null,2).replace(/\[\s+(\d+),\s+(\d+),\s+(\d+),\s+(\d+)\s+\]/g,'[$1,$2,$3,$4]')+';\n'+loader
 const game=path.join(target,'game-code')
 if(process.argv.includes('--write'))fs.mkdirSync(game,{recursive:true})
 emit(path.join(game,'style-fauna.js'),Buffer.from(js))
}
const loader=`
export async function loadStyleFauna(name) {
  const image = new Image();
  image.src = new URL("../hibit-art/wildlife/" + name + ".webp?v=pixel-4", import.meta.url);
  await image.decode();
  const parts = {};
  const catalog = name === "future" ? layout.future : layout.standard;
  for (const [season, frames] of Object.entries(catalog)) {
    const slots = parts[season] = {};
    for (const [key, [x, y, w, h]] of Object.entries(frames)) {
      const cell = document.createElement("canvas");
      cell.width = w;
      cell.height = h;
      cell.getContext("2d").drawImage(image, x, y, w, h, 0, 0, w, h);
      slots[key] = cell;
    }
    if (slots["animal-wolf"]) slots.wolf = slots["animal-wolf"];
  }
  return parts;
}
`
main().catch(err=>{console.error(err);process.exitCode=1})

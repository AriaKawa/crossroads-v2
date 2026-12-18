const {emit,sharp,fs,path,root,dest,blank,raw,buf,load,cut,paste,rect,resize,trim,atlas,save}=require('./lib')
const styles={
 classic:'422538 b75937 f5b761 fff0cf 295ab9',
 storybook:'47305f 9966c9 d8abff fffeeb ffc443',
 japanese:'4f2732 ed503a f99459 fff7e8 b83135',
 country:'362738 905c44 eb8a37 f4e9d3 ea5127',
 cyberpunk:'150e33 513782 bd65e7 39faff ff19af',
 future:'233652 729abc e5fbff fff7db 19eece',
 candyland:'6e2859 e24f94 ffa9c9 fff3d5 46e1b8'
}
const svg=(w,h,art)=>buf(sharp(Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'">'+art+'</svg>')))
const pathD=(d,c,s='none',t=1.3)=>'<path d="'+d+'" fill="'+c+'" stroke="'+s+'" stroke-width="'+t+'" stroke-linecap="round" stroke-linejoin="round"/>'
const dot=(x,y,r,c,s='none')=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="'+s+'"/>'
function region(t,x,y,r,b){
 const f=cut(t,[x,y,r-x,b-y])
 // Only take the animal's connected silhouette. Detached dust in a gutter must not alter its registration.
 const {w,h}=f,mark=new Int32Array(w*h),px=f.b
 let best=0,largest=0,label=0
 for(let k=0;k<w*h;k++){
  if(mark[k]||px[4*k+3]<86)continue
  const queue=[k];mark[k]=++label
  for(let j=0;j<queue.length;j++){
   const v=queue[j]
   for(const u of [v-1,v+1,v+w,v-w,v+w+1,v+w-1,v-w-1,v-w+1]){
    if(u<0||u>=w*h||mark[u]||px[4*u+3]<86||Math.abs(v%w-u%w)>1)continue
    queue.push(u);mark[u]=label
   }
  }
  if(queue.length>largest){best=label;largest=queue.length}
 }
 for(let k=0;k<w*h;k++)if(mark[k]!==best)px[4*k+3]=0
 return trim(f)
}
async function foot(src,w,h,pw,ph,x=0,y=2){
 const out=blank(w,h),v=await resize(src,pw,ph)
 paste(out,v,(w-v.w)/2+x,h-v.h-y)
 return out
}
function gait(s){
 const o=blank(s.w,s.h)
 for(let y=0;y<s.h;y++)for(let x=0;x<s.w;x++){
  let k=(y*s.w+x)*4
  if(!s.b[k+3])continue
  let f=Math.max(0,(y/s.h-.64)/.36), dx=Math.round(f*[4,-4,3,-4][Math.min(3,Math.floor(x/s.w*4.7))])
  let m=k+4*dx
  if(x+dx>=0&&x+dx<s.w)s.b.copy(o.b,m,k,k+4)
 }
 return o
}
function frost(s,amount){
 let v=cut(s,[0,0,s.w,s.h])
 for(let k=0;k<v.b.length;k+=4)if(v.b[k+3]>20){
  let f=(v.b[k]+v.b[k+1]+v.b[k+2])/765
  for(let c=0;c<3;c++)v.b[k+c]+=Math.round(([219,239,255][c]-v.b[k+c])*amount*f)
 }
 return v
}
async function candy(kind){
 const down=kind==='down'
 const tail=pathD('M16 49 Q3 36 3 48 Q3 58 18 57','#fff1b6','#792946',2)
 const body=pathD('M16 44 Q28 37 63 42 Q70 53 65 62 Q41 61 25 65 Q7 66 16 44','#fb79ac','#792946',2)
 const legs=[16,27,52,61].map((x,i)=>pathD('M'+x+' 58l'+(i%2?4:-5)+' 22h6l2 -22',i%2?'#c13d76':'#ffadd1','#75234a',2)).join('')
 const head=pathD('M57 49 L70 21 L63 8 Q74 9 78 16 L91 6 L88 22 L102 33 Q97 40 83 35 L70 57','#ffa2c6','#732343',2)
  +pathD('M68 24L80 19L77 11L67 16Z','#46efcc','#693469')+dot(87,26,3,'#4d1934')+dot(99,32,2.5,'#612042')
 if(kind==='rabbit')return svg(68,88,pathD('M31 42 Q-3 -6 20 6 L39 34 Q34 1 49 8 L48 36 Q70 43 61 56 L51 60 Q55 68 58 80 L13 80 Q3 48 31 42','#ffabcc','#773857',2)+dot(10,66,8,'#fff8ee','#6b274b')+dot(27,61,12,'#ffecad','#cd376e')+pathD('M26 61 q6 -5 5 2 q-2 9 -10 2 q-6 -9 7 -14','none','#f05490',3)+dot(50,45,3,'#502449')+dot(40,34,5,'#42dfc1'))
 return svg(108,84,legs+tail+body+'<g transform="'+(down?'rotate(69 61 49)':'')+'">'+head+'</g>'+[24,33,42].map((x,i)=>dot(x,49+i%2*5,3,'#fff0a3')).join(''))
}
async function bird(p,kind,up,id){
 let [d,b,h,c,a]=p,e=kind==='eagle',g=kind==='goose',s=kind==='swallow',tiny=kind==='chickadee'
 let tech=['cyberpunk','future'].includes(id), ornate=id==='storybook'||id==='candyland'
 const tip=e?3:tiny?11:g?8:6,hinge=e?33:29
 const wings={
  classic:'M26 23 Q18 18 '+tip+' 4L18 6 L16 3 L24 6 L21 2 Q36 6 38 23Z',
  storybook:'M26 23 Q14 21 10 15 Q14 11 18 14 Q7 7 14 4 Q19 5 23 9 Q16 0 26 4 Q36 8 38 23Z',
  country:'M26 23Q13 18 6 7L14 10L12 5L21 10L18 4L27 9L26 5Q35 9 38 23Z',
  japanese:'M26 23 Q10 21 4 2 Q24 6 30 9 L38 23 Z',
  cyberpunk:'M26 23L7 2L23 9L19 2L36 13L38 23Z',
  future:'M26 23Q10 16 7 3L21 10L14 2Q37 9 38 23Z',
  candyland:'M26 23 C-1 9 18 0 24 10 C29 -4 39 9 38 23Z'
 }
 const wing=pathD(wings[id],e?b:h,d,1.6)
 +pathD('M28 21L18 10L29 15L25 8L35 19',tech?a:c,b)
 const tail=pathD(s?'M22 21 L2 22 L13 25 L2 34 L24 28':ornate?'M21 22Q-3 16 5 26Q-1 38 25 28':'M22 22L4 22L7 28L23 28',e?c:b,d)
 let head=g?pathD('M35 21Q47 21 48 12Q54 7 58 13L63 15L57 17L53 17Q48 29 33 29',c,d)+dot(54,13,1.5,d):pathD('M35 20 Q45 10 52 17 L60 20 L51 22 Q48 30 34 28',e?c:tiny?d:kind==='bluebird'?a:h,d)+dot(48,18,1.7,tiny?c:d)
 let body=pathD('M13 25Q23 16 42 20L47 26Q35 35 13 25',c,d)
 let mark=tech?dot(32,24,5,'#e7ae3b',d)+dot(32,24,3,a,d)+pathD('M39 23l8-3l5 0','none',a,1.7):
 id==='japanese'?dot(44,g?20:16,3,a)+dot(31,24,2,b):ornate?dot(31,24,4,a,d)+dot(31,24,1.8,c):pathD('M28 22L34 29L38 23',a)
 return svg(64,48,tail+head+body+'<g transform="'+(up?'':'translate(0 46) scale(1 -1)')+'">'+wing+'</g>'+mark)
}
async function fish(p,id){
 let [d,b,h,c,a]=p
 const t=blank(96,24),tech=id==='future'||id==='cyberpunk'
 for(let i=0;i<2;i++){
  let tail=pathD(i?'M35 12 L44 4 L42 11 L46 15 L35 14':'M36 12 L45 8 L42 14 L45 20 L33 14',a,d)
  let fin=pathD('M17 7L26 3L24 7 M21 16L25 22L28 16',h,d)
  let body=pathD('M3 13 Q12 2 27 7 L37 12 L28 17 Q12 20 3 13',c,d)
  let plate=pathD(tech?'M8 9 L18 7 L23 12 L33 12 L28 15 L18 14 Z':'M14 7 Q27 6 34 12 Q22 8 19 13Z',b)
  const stripe=tech?dot(20,12,3.2,a,d):dot(22,10,2,a)+dot(26,14,1.5,h)
  const detail={
   classic:pathD('M20 7L23 16M26 9L28 15','none',a,2),
   storybook:pathD('M28 10 Q32 1 41 3 Q37 9 28 10 M19 16 Q27 23 38 21 Q32 16 19 16',a,d),
   japanese:dot(13,8,3.3,a)+dot(23,14,3,b)+pathD('M9 15Q3 20 2 16','none',d,1),
   country:pathD('M10 14Q23 9 33 13','none',a,2)+dot(15,8,1,d)+dot(19,8,1,d),
   cyberpunk:pathD('M16 7 L23 2 L31 4 L26 8M8 9L19 8L14 13L7 13Z',a,d),
   future:pathD('M22 9L32 8L30 4L37 8L34 12L23 12Z',h,d)+dot(20,12,4,a,'#ac7539')+dot(20,12,1.6,c),
   candyland:pathD('M13 7Q19 8 18 17M21 7Q27 11 25 17M28 9Q33 11 31 15','none',b,3)
  }
  paste(t,await svg(48,24,tail+fin+body+plate+stripe+detail[id]+dot(10,11,1.8,d)),48*i,0)
 }
 return t
}
async function insects(p,frames,id){
 const [d,b,h,c,a]=p,geo=id==='future'||id==='cyberpunk'
 for(let mode of ['Yellow','White'])for(let phase of ['A','B']){
  const m=mode==='White',v=phase==='A'
  const wing=pathD(geo?'M9 10L2 3L2 9L5 11L5 15L9 12Z':'M9 10Q0 -4 2 8Q0 12 5 10Q2 18 9 13Z',m?c:a,d,.9)+dot(5,7,1.6,m?a:h)
  frames['ambButterfly'+mode+phase]=await svg(18,18,'<g transform="'+(v?'':'translate(4.5 -1) scale(.5 1)')+'">'+wing+'<g transform="translate(18 0) scale(-1 1)">'+wing+'</g></g>'+pathD('M9 7L9 13','none',d,1.6))
 }
 frames.ambFirefly=await svg(18,18,'<g opacity=".25">'+dot(9,9,8,a)+'</g>'+dot(9,9,4,a,b)+dot(9,9,2,c))
}
async function main(){
 const [herd,glade,ft]=await Promise.all(['herd','glade','future'].map(a=>load(__dirname+'/'+a+'.png')))
 const where=path.join(dest,'wildlife');fs.mkdirSync(where,{recursive:true})
 const all={}
 for(const [index,id] of Object.keys(styles).entries()){
  const p=styles[id].split(' ').map(v=>'#'+v),frames={},ff=id==='future',candyland=id==='candyland'
  function stage(t,j){
   const cols=t===herd?[0,267,545,849,1122]:[0,305,572,855,1122]
   const row=t===herd?[0,270,543,811,1091,1402]:[0,287,543,815,1082,1402]
   return region(t,cols[j],row[index],cols[j+1],row[index+1])
  }
  function F(j){
   let y=j>>2,x=j%4,cols=[0,367,725,1100,1448],rows=[0,360,663,1086]
   return region(ft,cols[x],rows[y],cols[x+1],rows[y+1])
  }
  if(!candyland){
   const buck=ff?F(0):stage(herd,0),dip=ff?F(3):stage(herd,1)
   const B=(im,w,h)=>foot(im,120,90,w,h,-3)
   frames['animal-deer']=await B(buck,ff?89:91,86)
   frames['animal-buck-drink-0']=ff?await B(F(1),94,83):await B(buck,93,81)
   frames['animal-buck-drink-1']=ff?await B(F(2),101,61):await B(dip,100,64)
   frames['animal-buck-drink-2']=await B(dip,101,54)
   frames['animal-deer-fallen']=await foot(ff?F(4):stage(glade,0),116,96,99,60)
   frames['animal-wolf']=await foot(ff?F(5):stage(herd,2),116,96,108,79)
   frames['animal-wolf-fallen']=await foot(ff?F(7):stage(herd,3),116,96,99,54)
   if(ff){
    frames['animal-wolf-step-0']=await foot(F(6),116,96,112,73)
    frames['animal-wolf-step-1']=await foot(F(5),116,96,108,77)
   }
  }
  const G=async(j)=>ff?F(j+7):candyland?trim(await candy(['','up','down','rabbit'][j])):stage(glade,j)
  const [idle,graze,rabbit]=await Promise.all([G(1),G(2),G(3)])
  const a=await foot(idle,96,74,83,71), step=gait(a),low=await foot(graze,96,74,88,ff?45:53)
  const sheet=blank(288,148)
  for(let [j,t] of [a,step,low].entries()){paste(sheet,t,j*96,0);paste(sheet,frost(t,.55),j*96,74)}
  frames.forestDoe=sheet
  frames['fauna-rabbit']=await foot(rabbit,58,72,51,69)
  frames['fauna-kit']=await foot(rabbit,58,63,54,61)
  frames['fauna-hare']=frost(await foot(rabbit,58,77,51,75),.77)
  for(let kind of ['bluebird','goose','eagle','swallow','chickadee']){
   for(let up of [true,false]){
    let key='fauna-'+kind+(up?'-up':'-glide')
    frames[key]=await bird(p,kind,up,id)
   }
  }
  frames.pondTrout=await fish(p,id)
  await insects(p,frames,id)
  const coords={},width=512
  let x=0,y=0,h=0
  for(const [key,t] of Object.entries(frames).sort((a,b)=>b[1].h-a[1].h)){
   if(x+t.w>width){x=0;y+=h+2;h=0}
   coords[key]=[x,y,t.w,t.h]
   x+=t.w+2;h=Math.max(h,t.h)
  }
  const im=blank(width,y+h)
  for(const [key,[x,y]] of Object.entries(coords))paste(im,frames[key],x,y)
  emit(path.join(where,id+'.webp'),await raw(im).webp({lossless:true,effort:5}).toBuffer())
  if(frames['animal-wolf'])coords.wolf=coords['animal-wolf']
  all[id]=coords
  console.log(id,Object.keys(coords).length)
 }
 const dir=path.join(dest,'../game-code')
 fs.mkdirSync(dir,{recursive:true})
 const specs={common:all.classic,candyland:all.candyland,future:all.future}
 for(let [k,v] of Object.entries(all))if(JSON.stringify(v)!==JSON.stringify(specs[k]||specs.common))throw Error(k)
 emit(dir+'/style-fauna.js','// Shared frame layout, with extra walk poses for Future. CandyLand keeps its hand-painted main animals.\nconst layout = '+JSON.stringify(specs,null,1).replace(/\[\s+(\d+),\s+(\d+),\s+(\d+),\s+(\d+)\s+\]/g,'[$1,$2,$3,$4]')+';\n'+loader)
}
const loader = `
export async function loadStyleFauna(name) {
  const sheet = new Image();
  sheet.src = new URL("../hibit-art/wildlife/" + name + ".webp?v=fauna-1", import.meta.url);
  await sheet.decode();
  const slots = {};
  for (const [key, [x, y, w, h]] of Object.entries(layout[name] || layout.common)) {
    const cell = document.createElement("canvas");
    cell.width = w;
    cell.height = h;
    cell.getContext("2d").drawImage(sheet, x, y, w, h, 0, 0, w, h);
    slots[key] = cell;
  }
  return slots;
}
`
main().catch(e=>{console.error(e);process.exitCode=1})

// Keep the reference pixel grids, including transparent gutters around rigs.
const {fs,path,load,blank,cut,paste,raw,root,rect}=require('./lib')
const {execFileSync}=require('node:child_process')
const rev='e7fb39e0ce24ee188c55a8a87b40f43ef8b5d264'
const options=Object.fromEntries(process.argv.slice(2).map(a=>a.split('=')))
const dst=path.resolve(options['--to']||root)
const read=(p)=>fs.readFileSync(path.join(root,'hibit-art',p))
const prior=(p)=>execFileSync('git',['-C',root,'show',rev+':hibit-art/'+p],{maxBuffer:40e6})
const groups={classic:'ck',storybook:'sb',country:'ct',japanese:'jp',candyland:'cl',future:'ft',cyberpunk:'cp'}
const catalog=JSON.parse(read('seasons/manifest.json')),sources={},seasons={}
const round=x=>Math.max(0,Math.min(255,Math.round(x)))
async function base(key,z){
 const item=catalog.slots[key]||catalog.extras[key]
 if(!item)return
 const frame=item[z]
 if(frame==='base')return sources[key]??=await load(read(item.base))
 if(typeof frame==='string')return base(frame,z)
 return frame&&cut(seasons[z],frame)
}
function contrast(t){
 const {w,h,b}=t
 let n=0,s=0
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const k=4*(y*w+x)
  if(b[k+3]<128)continue
  for(let i of [k+4,k+w*4]){
   if(i===k+4&&x===w-1||i>=b.length||b[i+3]<128)continue
   s+=Math.min(85,(Math.abs(b[k]-b[i])+Math.abs(b[k+1]-b[i+1])+Math.abs(b[k+2]-b[i+2]))/3)
   n++
  }
 }
 return n?s/n:0
}
function mean(t){
 const m=[0,0,0]
 let n=0
 for(let k=0;k<t.b.length;k+=4)if(t.b[k+3]>127){
  for(let i=0;i<3;i++)m[i]+=t.b[k+i]
  n++
 }
 return m.map(c=>c/Math.max(1,n))
}
function texture(t,ref,key){
 // Use the original freckle clusters and road grain, preserving each surface's hue.
 const a=mean(t),r=mean(ref),o=cut(t,[0,0,t.w,t.h])
 const blend=key==='grass'?.78:key==='road'?.90:.65
 for(let i=0;i<t.b.length;i+=4){
  const dr=ref.b[i]-r[0],dg=ref.b[i+1]-r[1],db=ref.b[i+2]-r[2]
  const light=dr*.32+dg*.56+db*.12
  for(let j=0;j<3;j++){
   let tone=a[j]+light*.82+[dr,dg,db][j]*.18
   o.b[i+j]=round(t.b[i+j]*(1-blend)+tone*blend)
  }
 }
 return o
}
function flowers(ref,id){
 const out=cut(ref,[0,0,ref.w,ref.h]),b=out.b
 for(let k=0;k<b.length;k+=4){
  if(!b[k+3])continue
  const r=b[k],g=b[k+1],blue=b[k+2],v=.34*r+.5*g+.16*blue
  if(g>r*.98&&g>blue*1.15||v<78){
   if(id==='future'){b[k]=round(r*.75);b[k+2]=round(blue*1.18)}
   continue
  }
  if(id==='classic'){b[k]=round(r*1.08);b[k+1]=round(g*.82);b[k+2]=round(blue*.65)}
  else{
   b[k]=round(v*.92+15);b[k+1]=round(v*1.06+26);b[k+2]=round(v*1.1+25)
   if(r>g*1.12&&g>blue*1.15){b[k]=round(v*.46);b[k+1]=round(v*1.12);b[k+2]=round(v+.11*r)}
  }
 }
 return out
}
// Draw props at the same stroke scale as Pixel V2's small, seven-tone lantern.
function lamp(t,id,winter){
 const o=blank(t.w,t.h)
 const candy=id==='candyland'
 const palette=(candy?'5c3329 944535 d04447 ff6564 fff0c7 f6ab46 fffacb':'302939 54495c 756979 988897 d3bbaf e49747 fff2a7').split(' ')
 const rows=candy?[
 '....000000......','...02444320.....','..0222444320....','.04222444420....',
 '.04440222444....','.0440.0222440...','.0220...02220...','.0220....00.....',
 '.0340.....0.....','.0440...01010...','.0440..0111110..','.0230..0556550..',
 '.0220..0566650..','.0340..0566650..','.0440..0556550..','.0420...01110...',
 '.0220....000....','.0220...........','.0440...........','.0440...........',
 '.0430...........','.0220...........','.0220...........','011110..........',
 '055550..........','000000..........'
 ]:[
 '.......0.......','......030......','.......0.......','......030......',
 '.....02120.....','....0332320....','...044322220...','..04333221110..',
 '003332222111100','011111111111110','...055666550...','...055666550...',
 '...055666550...','...055666550...','...011111110...','..04333333210..',
 '..01111111110..','.....02210.....','.....03210.....','.....03210.....',
 '.....03210.....','....0432210....','...043322110...','...011111110...',
 '..03333222210..','..00000000000..'
 ]
 let l=t.w,r=-1,d=0
 for(let y=0;y<t.h;y++)for(let x=0;x<t.w;x++)if(t.b[(y*t.w+x)*4+3]>=120){l=Math.min(l,x);r=Math.max(r,x);d=Math.max(d,y)}
 const ox=Math.round((l+r+1-rows[0].length)/2),oy=d+1-rows.length
 rows.forEach((row,y)=>[...row].forEach((n,x)=>{
  if(n!=='.')rect(o,ox+x,oy+y,1,1,winter&&y<9&&n==='4'?'fff6ec':palette[Number(n)])
 }))
 return o
}
function tone(t,ref,limit){
 // Match the strength of adjacent pixel changes within shapes. The outline mask,
 // transparent pixels, overall lighting, pivots and frame dimensions stay fixed.
 const desire=contrast(ref),current=contrast(t)
 if(!desire||!current||Math.abs(desire-current)<1.6)return t
 const {b,w,h}=t,low=new Int16Array(b.length)
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const k=4*(y*w+x)
  if(b[k+3]<128)continue
  let r=0,g=0,blue=0,n=0
  for(let v=Math.max(y-1,0);v<=Math.min(y+1,h-1);v++)for(let u=Math.max(x-1,0);u<=Math.min(x+1,w-1);u++){
   const q=4*(v*w+u)
   if(b[q+3]<128)continue
   r+=b[q];g+=b[q+1];blue+=b[q+2];n++
  }
  low[k]=round(r/n);low[k+1]=round(g/n);low[k+2]=round(blue/n)
 }
 const out=cut(t,[0,0,w,h])
 let gain=Math.max(-limit,Math.min(limit,(desire/current-1)*1.1))
 for(let pass=0;pass<2;pass++){
  for(let k=0;k<b.length;k+=4)if(b[k+3]>=128)for(let j=0;j<3;j++)
   out.b[k+j]=round(b[k+j]+Math.min(32,Math.max(-32,(b[k+j]-low[k+j])*gain)))
  const actual=contrast(out)
  if(Math.abs(actual-desire)<1||Math.abs(gain)>=limit)break
  gain=Math.max(-limit,Math.min(limit,gain+(desire-actual)/current))
 }
 return out
}
async function write(id,im){
 const dir=path.join(dst,'hibit-art',id),f=path.join(dir,'sprites.webp')
 const bytes=await raw(im).webp({lossless:true,effort:4}).toBuffer()
 if(process.argv.includes('--write')){fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(f,bytes)}
 else if(!bytes.equals(fs.readFileSync(f)))throw Error('Mismatch '+f)
 console.log(id,bytes.length)
}
async function variants(id){
 const readSet=f=>id==='classic'?fs.readFileSync(path.join(options['--classic'],f)):prior(id+'/'+f)
 const meta=JSON.parse(readSet('sprites.json')),sheet=await load(readSet('sprites.webp'))
 for(let [season,slots] of Object.entries(meta)){
  const z=season==='shared'?'Summer':season
  const crowns=await base('forest-canopies',z)
  for(let [key,area] of Object.entries(slots)){
   const t=cut(sheet,area)
   let next
   if(key==='forest-canopies'){
    next=clone(t)
    for(let i=0;i<12;i++){
     let r=[i%4*128,Math.floor(i/4)*140,128,140],tree=cut(t,r),ref=cut(crowns,r)
     paste(next,tone(tree,ref,.18),r[0],r[1])
    }
   }else if(key.startsWith('redwood-')||key.startsWith('woodland-')){
    const i=key.startsWith('redwood-')?Number(key.slice(8)):({'woodland-birch-0':1,'woodland-birch-1':4,'woodland-willow-0':6,'woodland-willow-1':3})[key]
    if(i==null||t.w!==128||t.h!==140)continue
    next=tone(t,cut(crowns,[i%4*128,Math.floor(i/4)*140,128,140]),.18)
   }else{
    if(!/^(worker-|oak|pine|willow|birch|cherryBlossom|wheat|berries|strawberry|orchard|flowers|lamp|road$|packedRoad|earth|grass|cobbleRoad|fence-atlas|undergrowth)/.test(key))continue
    const ref=await base(key,z)
    if(!ref||ref.w!==t.w||ref.h!==t.h)continue
    if(key==='flowers'&&['classic','future'].includes(id))next=flowers(ref,id)
    else if(key==='lamp'&&['candyland','japanese'].includes(id))next=lamp(t,id,z==='Winter')
    else if(['grass','road'].includes(key))next=texture(t,ref,key)
    else next=tone(t,ref,key.startsWith('worker-')?.34:.23)
   }
   paste(sheet,next,area[0],area[1])
  }
 }
 await write(id,sheet)
}
const clone=t=>cut(t,[0,0,t.w,t.h])
async function main(){
 for(let z of ['Spring','Autumn','Winter'])seasons[z]=await load(read('seasons/'+z.toLowerCase()+'.webp'))
 const buildings=await load(read('buildings/sprites.webp')),guide=JSON.parse(read('buildings/sprites.json'))
 for(let [id,tag] of Object.entries(groups)){
  if(options['--only']&&!options['--only'].split(',').includes(id))continue
  if(id!=='classic'||options['--classic'])await variants(id)
  if(options['--props'])continue
  const dir='buildings-'+tag
  const m=JSON.parse(prior(dir+'/sprites.json')),image=await load(prior(dir+'/sprites.webp'))
  let n=0
  for(let [season,entries] of Object.entries(m.frames))for(let [name,r] of Object.entries(entries)){
   let a=guide.frames[season][name]
   if(!a)throw Error(name+' '+season)
   const sample=cut(buildings,a),t=cut(image,r)
   const out=tone(t,sample,.23)
   paste(image,out,r[0],r[1]);n++
  }
  if(n!==216)throw Error(dir+' '+n)
  await write(dir,image)
 }
}
main().catch(e=>{console.error(e);process.exitCode=1})

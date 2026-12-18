const {blank,raw,buf,cut,paste,rect,resize,trim,atlas,save}=require('./lib')
// Thin the outside ink only. Keep isolated details, lettering and single-pixel rails.
function ink(t,id){
 const {w,h,b}=t,orig=Buffer.from(b)
 const dense=(x,y)=>x>=0&&x<w&&y>=0&&y<h&&orig[(y*w+x)*4+3]>=126
 const dark=(x,y)=>{let n=4*(y*w+x);return orig[n]*2+orig[n+1]*3+orig[n+2]<(id==='cl'?510:443)}
 const dirs=[[1,0],[-1,0],[0,1],[0,-1]]
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  let p=(y*w+x)*4
  if(!b[p+3]||!dark(x,y))continue
  for(let [dx,dy] of dirs){
   if(dense(x-dx,y-dy)||!dense(x+dx,y+dy)||!dense(x+dx*2,y+dy*2))continue
   if(dark(x+dx,y+dy)){
    b[p+3]=Math.round(orig[p+3]*.12)
    if(dark(x+2*dx,y+2*dy)&&dense(x+dx*3,y+dy*3)&&dark(x+3*dx,y+3*dy))
     b[p+(dy*w+dx)*4+3]=Math.min(b[p+(dy*w+dx)*4+3],135)
   }else b[p+3]=Math.round(orig[p+3]*.7)
   break
  }
 }
 return t
}
// Axis-aligned side elevations. Keep art-specific rooflines and lighting. A service
// column on the back edge marks orientation without tilting any walls or thresholds.
async function elevation(base,job,west,winter){
 const round=/^(well|wizard|fisher)$/.test(job), width=Math.round(base.w*(round?1:/^farm|^market|^wolves/.test(job)?.91:.86))
 const b=await resize(base,width,base.h)
 if(round)return west?buf(raw(b).flop()):b
 const k=Math.max(2,Math.min(3,Math.round(width/62))),h=b.h
 const out=blank(width+2*k,h)
 paste(out,b,2*k,0)
 const bottom=h-Math.round(h*(.055)), top=bottom-Math.round(h*.34)
 const box=(x,y,w,l,c)=>rect(out,x*k,top+y,w*k,l,c)
 const len=bottom-top,signal=west?'ff59cd':'48ecf7'
 box(1,0,5,len,'140d21');box(0,k,7,len-k*2,'140d21')
 box(1,k,5,len-k*2,'5c456c');box(2,k*2,3,len-k*3,'291e3d')
 box(1,k,5,k,winter?'e0f4ff':'bc87b5')
 box(1,k*2,1,len-4*k,'8a6685');box(2,k*3,3,k,signal)
 for(let y=k*6;y<len-4*k;y+=k*2)box(2,y,3,k,'63567d')
 box(1,len-3*k,5,k,'614773');box(2,len-2*k,3,k,'362349')
 return west?buf(raw(out).flop()):out
}
async function buildings(id){
 const {meta,sheet}=await atlas('buildings-'+id)
 const frames=[]
 for(const [z,slots] of Object.entries(meta.frames)){
  for(const [key,r] of Object.entries(slots)){
   let t=cut(sheet,r)
   if(id==='cp'&&/_[WE]$/.test(key)){
    const job=key.slice(0,-2), base=cut(sheet,slots[job])
    t=await elevation(base,job,key.endsWith('_W'),z==='Winter')
    if(z==='shared')meta.views[key]=+(t.w/base.w).toFixed(4)
   }
   frames.push({t:ink(t,id),slots,key})
  }
 }
 if(id!=='cp'){
  for(const {t,slots,key} of frames)paste(sheet,t,...slots[key].slice(0,2))
  return save('buildings-'+id,sheet)
 }
 let x=0,y=0,row=0,width=3072
 for(const {t,slots,key} of frames.sort((a,b)=>b.t.h-a.t.h)){
  if(x+t.w>width){x=0;y+=row+3;row=0}
  slots[key]=[x,y,t.w,t.h];x+=t.w+3;row=Math.max(row,t.h)
 }
 const result=blank(width,y+row)
 for(const {t,slots,key} of frames)paste(result,t,...slots[key].slice(0,2))
 await save('buildings-'+id,result,meta)
}
async function main(){for(const id of ['cp','ft','cl'])await buildings(id)}
main().catch(e=>{console.error(e);process.exitCode=1})

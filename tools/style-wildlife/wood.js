const {sharp,fs,path,root,dest,blank,raw,buf,load,cut,paste,rect,resize,trim,atlas,save}=require('./lib')
async function plant(img,i,winter) {
 // Cut where only the trunk crosses the guide. Continue its grain into small, flared roots.
 const stop=i<4?(winter?113:114):i<8?115:113
 const t=blank(128,140);paste(t,cut(img,[0,0,128,stop]),0,0)
 const base=(stop-1)*128, row=[]
 for(let j=45;j<83;j++)if(img.b[4*(base+j)+3]>150)row.push(j)
 if(!row.length||row.length>14)throw Error('trunk '+[winter,i,stop,row])
 const L=row[0],R=row.at(-1),mid=(R+L)/2
 const length=i<8?8:6
 for(let k=0;k<length;k++){
  let f=k/(length-1),a=Math.round(f*f*4)
  for(let j=L-a;j<=R+a;j++){
   let u=Math.max(L,Math.min(R,Math.round(mid+(j-mid)*(R-L)/(R-L+2*a))))
   let y=stop+k+(k===length-1&&Math.abs(j-mid)>2?-1:0)
   const target=4*(y*128+j),src=4*(base+u)
   let shade=(1-.32*f)*(j<=L-a||j>=R+a||k===length-1?.60:1)
   for(let c=0;c<3;c++)t.b[target+c]=Math.max(10,Math.round(img.b[src+c]*shade))
   t.b[target+3]=255
  }
 }
 const p=trim(t)
 const top=await resize(p,p.w*.86,p.h*.95,true)
 const out=blank(128,140)
 paste(out,top,64-top.w/2,134-top.h)
 return out
}
async function trees(){
 const {sheet,meta}=await atlas('future')
 for(let [z,slots] of Object.entries(meta)){
  const [cx,cy]=slots['forest-canopies']
  const trees=[]
  for(let i=0;i<12;i++){
   const key=slots['redwood-'+i]
   const tree=await plant(cut(sheet,key),i,z==='Winter')
   trees.push(trim(tree));paste(sheet,tree,...key.slice(0,2));paste(sheet,tree,cx+i%4*128,cy+Math.floor(i/4)*140)
  }
  for(let [k,i] of Object.entries({'woodland-birch-0':1,'woodland-birch-1':4,'woodland-willow-0':6,'woodland-willow-1':3}))
   paste(sheet,cut(sheet,slots['redwood-'+i]),...slots[k].slice(0,2))
  for(let [k,i] of Object.entries({oak:0,birch:5,pine:9,willow:2}))for(let suffix of ['','Winter']){
   if(!slots[k+suffix])continue
   let [x,y,w,h]=slots[k+suffix],t=trees[i],ratio=Math.min(w/t.w,h/t.h)*.9
   let b=await resize(t,t.w*ratio,t.h*ratio)
   paste(sheet,blank(w,h),x,y);paste(sheet,b,x+(w-b.w)/2,y+h-b.h)
  }
  if(z==='shared')for(let [k,set] of Object.entries({forest:[[1,43,34,53],[8,25,14,57]],timber:[[2,46,30,54]]})){
   let [x,y,w,h]=slots['ui-tile-'+k]
   let tile=blank(w,h),patch=cut(sheet,[...slots['ui-tile-house'].slice(0,2),20,20])
   for(let j=0;j<3;j++)for(let n=0;n<3;n++)paste(tile,(j+n)%2?await buf(raw(patch).flop()):patch,20*n,20*j)
   if(tile.w!==w||tile.h!==h)throw Error('icon')
   for(let [i,ht,m,b] of set){
    let t=trees[i],v=await resize(t,t.w*ht/t.h,ht)
    paste(tile,v,m-v.w/2,b-ht,true)
   }
   paste(sheet,tile,x,y)
  }
 }
 await save('future',sheet,meta)
}
trees().catch(e=>{console.error(e);process.exitCode=1})

const sharp=require('sharp'),fs=require('fs'),path=require('path')
const {execFileSync}=require('child_process')
const root=path.resolve(__dirname,'../..'),dest=path.join(root,'hibit-art')
const source='9105d76cace66be77c66d9836c9a9cab5008eafd'
const input=f=>execFileSync('git',['-C',root,'show',source+':'+f],{maxBuffer:80e6})
function emit(file,bytes){
 if(process.argv.includes('--write'))fs.writeFileSync(file,bytes)
 else if(!fs.readFileSync(file).equals(Buffer.from(bytes)))throw Error('Output mismatch at '+file)
}
function blank(w,h){return {w,h,b:Buffer.alloc(w*h*4)}}
function raw(t){return sharp(t.b,{raw:{width:t.w,height:t.h,channels:4}})}
async function buf(im){
 const {data:b,info}=await im.ensureAlpha().raw().toBuffer({resolveWithObject:true})
 return {b,w:info.width,h:info.height}
}
async function load(f){return buf(sharp(f))}
function cut(t,[x,y,w,h]){
 if(!(x>=0 && y>=0 && x+w<=t.w && y+h<=t.h))throw Error([x,y,w,h,t.w,t.h])
 const s=blank(w,h)
 for(let i=0;i<h;i++)t.b.copy(s.b,i*w*4,4*((y+i)*t.w+x),4*((y+i)*t.w+x+w))
 return s
}
function paste(t,s,x,y,transparent=false){
 x=Math.round(x);y=Math.round(y)
 if(x<0||x+s.w>t.w||y<0||y+s.h>t.h)throw Error('overflow '+[x,y,s.w,s.h,t.w,t.h])
 for(let i=0;i<s.h;i++){
  let j=4*((y+i)*t.w+x),k=4*i*s.w
  if(!transparent)s.b.copy(t.b,j,k,k+s.w*4)
  else for(let r=0;r<s.w;r++,k+=4,j+=4)if(s.b[k+3]>110)s.b.copy(t.b,j,k,k+4)
 }
}
function rect(t,x,y,w,h,color){
 if(typeof color==='string')color=parseInt(color.replace('#',''),16)
 for(let i=Math.max(0,y);i<Math.min(t.h,y+h);i++)for(let j=Math.max(0,x);j<Math.min(t.w,x+w);j++)t.b.writeUInt32BE(color*256+255,4*(i*t.w+j))
}
async function resize(s,w,h,nearest=false){return buf(raw(s).resize(Math.round(w),Math.round(h),{fit:'fill',kernel:nearest?'nearest':'lanczos3'}))}
function trim(t,a=92){
 let x=t.w,y=t.h,r=-1,d=-1
 for(let j=0;j<t.h;j++)for(let i=0;i<t.w;i++)if(t.b[4*(j*t.w+i)+3]>=a){x=Math.min(x,i);r=Math.max(r,i);y=Math.min(y,j);d=Math.max(d,j)}
 if(r<0)throw Error('empty')
 return cut(t,[x,y,r-x+1,d-y+1])
}
async function atlas(id){
 const file='hibit-art/'+id+'/sprites'
 const meta=JSON.parse(input(file+'.json')), sheet=await load(input(file+'.webp'))
 return {meta,sheet}
}
async function save(id,t,m){
 const p=path.join(dest,id);fs.mkdirSync(p,{recursive:true})
 if(m)emit(p+'/sprites.json',JSON.stringify(m))
 emit(p+'/sprites.webp',await raw(t).webp({lossless:true,effort:4}).toBuffer())
 console.log(id,t.w,t.h)
}
module.exports={emit,sharp,fs,path,root,dest,blank,raw,buf,load,cut,paste,rect,resize,trim,atlas,save}

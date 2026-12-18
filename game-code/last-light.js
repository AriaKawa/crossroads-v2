// Crossroads V2 • Last Light. All timing in ms. The board is frozen after
// the loss camera settles. No extra render targets are allocated during play.
export const LAST_LIGHT_MS = 5950;
const tones = {
  base: [-6, 0.6, 9],  // blue slate
  ck:   [ 1, 1,  0],    // neutral graphite
  jp:   [-2,-4, 13],    // indigo ink
  sb:   [ 8,-3,  7],    // heather
  ct:   [11, 4, -7],    // warm stone
  cl:   [15, 1,  3],    // rose ash
  cp:   [-9, 5,  6],    // oxidized steel
  ft:   [ 0, 9, 16]     // ice silver
};
const frames = new WeakMap();
const recording = new WeakMap();
function surface(w,h){
  const canvas=document.createElement('canvas');
  canvas.width=w;
  canvas.height=h;
  return canvas.getContext('2d',{willReadFrequently:true});
}

// Use exactly the floor geometry, including narrow driveways and older towns.
export function traceLastLightRoads(ctx,roads,drives,wide,narrow){
  const rec=recording.get(ctx);
  if(!rec)return;
  const pen=rec.pen, m=ctx.getTransform();
  pen.setTransform(m.a*rec.sx,m.b*rec.sy,m.c*rec.sx,m.d*rec.sy,m.e*rec.sx,m.f*rec.sy);
  pen.lineCap=pen.lineJoin="round";
  pen.lineWidth=wide;
  pen.stroke(roads);
  pen.lineWidth=narrow;
  pen.stroke(drives);
}

// Stamp opaque texels in painter's order. Dynamic shadows and terrain sheets
// are not buildings. The hook is scoped to a single context for one draw.
function capture(ctx,w,h,buildings,paint){
  const sx=w/ctx.canvas.width,sy=h/ctx.canvas.height;
  const pen=surface(w,h),records=[],ids=new Uint16Array(w*h);
  // Read alpha once per packed page instead of synchronously reading every draw.
  const page=document.createElement("canvas");
  page.width=page.height=1024;
  const stamp=page.getContext("2d"),batch=[];
  let u=0,v=0,row=0;
  function flush(){
    if(!batch.length)return;
    const data=stamp.getImageData(0,0,1024,v+row).data;
    for(const {left,top,width,height,name,structure,colStart,rowStart} of batch){
      const id=records.length+1;
      let x0=w,y0=h,x1=0,y1=0;
      for(let r=Math.max(0,-top);r<Math.min(height,h-top);r++){
        const first=(r+rowStart)*1024+colStart;
        for(let col=Math.max(0,-left);col<Math.min(width,w-left);col++){
          if(data[(first+col)*4+3]<165)continue;
          const X=left+col,Y=top+r;
          ids[Y*w+X]=id;
          x0=Math.min(x0,X);y0=Math.min(y0,Y);x1=Math.max(x1,X);y1=Math.max(y1,Y);
        }
      }
      if(x0<=x1)records.push({id,x0,y0,x1,y1,structure,name});
    }
    stamp.resetTransform();
    stamp.clearRect(0,0,1024,1024);
    u=v=row=batch.length=0;
  }
  const original=ctx.drawImage,own=Object.hasOwn(ctx,'drawImage');
  const named=new Map(Object.entries(buildings||{}).filter(([,v])=>v?.hd).map(([k,v])=>[v,k]));
  const names=new WeakMap();
  recording.set(ctx,{sx,sy,pen});
  try{
    ctx.drawImage=function(im,...args){
      original.call(this,im,...args);
      if(this.globalAlpha<.62||this.globalCompositeOperation!=='source-over'||records.length+batch.length>=65534)return;
      const n=args.length;
      const [x,y,iw,ih]=n===2?[...args,im.width,im.height]:args.slice(-4);
      const m=this.getTransform();
      const ax=m.a*sx,ay=m.b*sy,bx=m.c*sx,by=m.d*sy;
      const tx=ax*x+bx*y+m.e*sx,ty=ay*x+by*y+m.f*sy;
      const left=Math.floor(tx+Math.min(0,iw*ax)+Math.min(0,ih*bx));
      const top=Math.floor(ty+Math.min(0,iw*ay)+Math.min(0,ih*by));
      const width=Math.ceil(tx+Math.max(0,iw*ax)+Math.max(0,ih*bx))-left;
      const height=Math.ceil(ty+Math.max(0,iw*ay)+Math.max(0,ih*by))-top;
      if(width<2||height<2||width>256||height>256||left>=w||top>=h||left+width<=0||top+height<=0)return;
      if(u+width>1024){u=0;v+=row;row=0;}
      if(v+height>1024)flush();
      row=Math.max(row,height);
      stamp.setTransform(ax,ay,bx,by,m.e*sx-left+u,m.f*sy-top+v);
      stamp.imageSmoothingEnabled=this.imageSmoothingEnabled;
      stamp.drawImage(im,...args);
      if(!names.has(im))names.set(im,named.get(im)||im.src?.split('/').pop().split('?')[0]?.slice(0,60)||('canvas'+im.width+'x'+im.height));
      batch.push({left,top,width,height,structure:named.has(im),name:names.get(im),colStart:u,rowStart:v});
      u+=width;
    };
    const view=paint();
    flush();
    return {view,records,ids,roads:pen.getImageData(0,0,w,h).data};
  }finally{
    recording.delete(ctx);
    if(own)ctx.drawImage=original;else delete ctx.drawImage;
  }
}

function display(ctx,source,alpha=1){
  ctx.save();
  ctx.resetTransform();
  ctx.globalAlpha=alpha;
  ctx.imageSmoothingEnabled=false;
  ctx.drawImage(source,0,0,ctx.canvas.width,ctx.canvas.height);
  ctx.restore();
}
function still(state,style){
  const {surface:dst,w,h}=state;
  const data=dst.getImageData(0,0,w,h);
  const rgb=tones[style]||tones.base;
  for(let p=0;p<data.data.length;p+=4){
    const v=data.data,L=.26*v[p]+.62*v[p+1]+.12*v[p+2],a=Math.max(9,(L-76)*.955+56);
    for(let c=0;c<3;c++)v[p+c]=a+rgb[c]*Math.min(1,a/44,(265-a)/83);
  }
  dst.putImageData(data,0,0);
}
export function lastLight(ctx,loss,reduced,style,buildings,paint){
  const start=reduced?30:450;
  if(loss.elapsed<start)return paint();
  const {width,height}=ctx.canvas;
  if(width<2||height<2)return paint();
  let state=frames.get(loss);
  if(!state||state.width!==width||state.height!==height||state.style!==style||state.reduced!==reduced){
    const scale=Math.min(1,Math.sqrt(2100000/(width*height)),2400/Math.max(width,height));
    const D=width*height*scale*scale>1150000?2:1;
    const w=Math.max(8,Math.round(width*scale/D))*D,h=Math.max(8,Math.round(height*scale/D))*D;
    const dst=surface(w,h);
    state={width,height,w,h,surface:dst,style,reduced};
    frames.set(loss,state);
    loss.lightPending=false;
    try{
      const layers=reduced?{view:paint()}:capture(ctx,w,h,buildings,paint);
      state.view=layers.view;
      dst.drawImage(ctx.canvas,0,0,w,h);
      if(reduced){
        state.original=surface(w,h);
        state.original.drawImage(dst.canvas,0,0);
        still(state,style);
      }else{
        state.image=dst.getImageData(0,0,w,h);
        state.steps=lossScene(state.image.data,layers,D,w,h,tones[style]||tones.base);
      }
    }catch(error){
      console.warn('Last Light capture failed',error);
      state.fallback=true;
    }
  }
  if(state.steps){
    // Divide pathfinding and sprite work across frames instead of stalling the UI.
    const limit=performance.now()+12;
    try{
      do{
        const next=state.steps.next();
        if(next.done){
          state.effect=next.value;
          state.steps=null;
          break;
        }
      }while(performance.now()<limit);
    }catch(error){
      console.warn('Last Light preparation failed',error);
      state.fallback=true;
      state.steps=null;
    }
    loss.lightPending=!!state.steps;
  }
  if(state.fallback){
    const view=paint();
    ctx.save();
    ctx.resetTransform();
    ctx.filter='grayscale('+Math.min(1,(loss.elapsed-start)/(reduced?240:5100))+')';
    ctx.drawImage(ctx.canvas,0,0);
    ctx.restore();
    return view;
  }
  if(state.effect){
    const frame=state.effect.render(loss.elapsed);
    new Uint32Array(state.image.data.buffer).set(frame);
    state.surface.putImageData(state.image,0,0);
    if(loss.elapsed>=LAST_LIGHT_MS-50){state.effect=null;state.image=null;}
  }
  if(reduced)display(ctx,state.original.canvas);
  display(ctx,state.surface.canvas,reduced?Math.min(1,(loss.elapsed-start)/240):1);
  return state.view;
}
// Crossroads V2 | End-of-town animation. Coordinates are in world pixels.
function* lossScene(picture,layers,D,w,h,tone) {
 const W=w/D,H=h/D,N=w*h,clamp=x=>Math.min(1,Math.max(0,x));
 let seed=487413;
 const rand=()=>((seed=Math.imul(seed,1664525)+1013904223|0)>>>0)/4294967296;
 const table=Float32Array.from({length:512*512},()=>rand()-.5);
 function noise(x,y,size) {
   x/=size;y/=size;
   const ix=Math.floor(x),iy=Math.floor(y),m=(ix&511)+((iy&511)<<9),r=(ix+1&511)+((iy&511)<<9);
   let a=x-ix,b=y-iy;a*=a*(3-2*a);b*=b*(3-2*b);
   const f=table[m],g=table[m+512&262143];
   return (f+(table[r]-f)*a)*(1-b)+(g+(table[r+512&262143]-g)*a)*b;
 }
 // The road mask comes from the game's actual streets and driveways. Only
 // occupied cells can pass the infection along a road, including at bends.
 const P=W*H,dist=new Float32Array(P).fill(1e7),cost=new Float32Array(P);
 const river=new Uint8Array(P),road=new Uint8Array(P),vein=new Uint8Array(P);
 const tile=Math.max(14,Math.min(84,layers.view.s*W/layers.view.w));
 const unit=Math.max(.32,Math.min(1.12,tile/64));
 const step=Math.max(2,Math.round(tile/20)),cols=Math.ceil(W/step),rows=Math.ceil(H/step);
 const cells=cols*rows,street=new Uint8Array(cells),pace=new Float32Array(cells);
 const cell=(x,y)=>Math.floor(x/step)+Math.floor(y/step)*cols;
 const aimX=W*.48/step,aimY=H*.56/step;
 let source=-1,best=Infinity;
 const lanes=[];
 for(let y=0,k=0;y<H;y++)for(let x=0;x<W;x++,k++){
   if((k&16383)===0)yield;
   const i=4*(x+y*w)*D,r=picture[i],g=picture[i+1],b=picture[i+2];
   river[k]=b>125&&g>120&&b-r>23&&g-r>22;
   if(layers.roads[i+3]>90){
     road[k]=1;
     const c=cell(x,y);
     if(street[c])continue;
     street[c]=1;lanes.push(c);
     const d=(c%cols-aimX)**2+(Math.floor(c/cols)-aimY)**2;
     if(d<best){source=c;best=d;}
     // Sections alternate between fast runs and brief stalls.
     pace[c]=.32+2.65*clamp(.46+noise(x,y,tile*.82)*1.6+noise(x,y,tile*.22))**2;
   }
 }
 // A distance-ordered queue lets forks race independently without shortcuts
 // through a field. Disconnected towns get a fresh outbreak on their own road.
 const clock=new Float64Array(cells).fill(Infinity),heap=[];
 function offer(c,d){
   if(clock[c]<=d)return;
   clock[c]=d;
   let j=heap.length;
   while(j){
     const parent=(j-1)>>1;
     if(heap[parent].d<=d)break;
     heap[j]=heap[parent];j=parent;
   }
   heap[j]={c,d};
 }
 function take(){
   const first=heap[0],tail=heap.pop();
   if(heap.length){
     let j=0;
     while(2*j+1<heap.length){
       let a=2*j+1;
       if(a+1<heap.length&&heap[a+1].d<heap[a].d)a++;
       if(heap[a].d>=tail.d)break;
       heap[j]=heap[a];j=a;
     }
     heap[j]=tail;
   }
   return first;
 }
 if(source<0){
   source=cell(Math.floor(W/2),Math.floor(H/2));
   lanes.push(source);
 }
 let visits=0;
 for(const start of [source,...lanes]){
   if(isFinite(clock[start]))continue;
   const branch=[];
   offer(start,0);
   let reach=1;
   while(heap.length){
     if((visits++&2047)===0)yield;
     const {c,d}=take();
     if(d!==clock[c])continue;
     branch.push(c);
     reach=Math.max(reach,d);
     const x=c%cols,y=Math.floor(c/cols);
     for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){
       if(x+i<0||x+i>=cols||y+j<0||y+j>=rows)continue;
       const n=c+i+j*cols;
       if(street[n])offer(n,d+(i&&j?1.414:1)*pace[n]);
     }
   }
   const onset=start===source?590:1030+rand()*1100;
   const duration=Math.min(3010-onset,reach*step*302/tile);
   for(const c of branch)clock[c]=onset+duration*clock[c]/reach;
 }
 // Label the verge of each street. Nearest-road lookup is for dispatching
 // bites and sparks only. It never controls the shape of the dead ground.
 const nearest=new Int32Array(cells).fill(-1),gap=new Float32Array(cells).fill(1e7);
 for(const c of lanes){nearest[c]=c;gap[c]=0;}
 function borrow(c,n,d){
   if(gap[n]+d<gap[c]){gap[c]=gap[n]+d;nearest[c]=nearest[n];}
 }
 for(let i=0;i<2;i++){
   const dir=i?-1:1;
   for(let c=i?cells-1:0;c>=0&&c<cells;c+=dir){
     if((c&32767)===0)yield;
     const x=c%cols,y=c-dir*cols;
     if(x-dir>=0&&x-dir<cols)borrow(c,c-dir,1);
     if(y>=0&&y<cells){
       borrow(c,y,1);
       if(x)borrow(c,y-1,1.414);
       if(x<cols-1)borrow(c,y+1,1.414);
     }
   }
 }
 // Separate outbreaks start in little groups of trees, livestock and crops.
 // A distant copse can be hit before the next one over, leaving living islands.
 const pockets=new Map(),sprites=[null];
 function pocket(x,y){
   const pitch=tile*1.55;
   const key=Math.floor((x+noise(x,y,tile)*tile*.81)/pitch)+8192*Math.floor((y+noise(y,x,tile)*tile*.81)/pitch);
   let group=pockets.get(key);
   if(!group){
     const c=cell(x,y),r=clock[nearest[c]],blocks=gap[c]*step/tile;
     const t=Math.min(3060,r*.68+360+Math.min(650,blocks*168))+rand()*870;
     group={t,items:[]};pockets.set(key,group);
   }
   return group;
 }
 function bite(x,y,t){
    const k=Math.floor(x)+W*Math.floor(y);
    dist[k]=Math.min(t,dist[k]);
 }
 for(const item of layers.records){
   const {x0,x1,y0,y1,name,id,structure}=item;
   const cx=(x0+x1)/(2*D),foot=y1/D,height=(y1-y0+1)/D,size=(x1-x0+1)/D;
   const tree=/^canvas(33x39|64x72|35x48)|tree|pine|deciduous/i.test(name)||(!structure&&height>=size*1.1&&height>=9&&name.startsWith("canvas")),crop=name==='canvas22x18', fence=name==='fence-atlas.png',worker=name.includes('-body')||name.includes('-tool')||name.includes('-rod'),animal=name.includes('animal')||name==='canvas44x32';
   const c=cell(cx,foot),r=clock[nearest[c]],blocks=gap[c]*step/tile;
   const anchor=r+Math.min(700,blocks*260),delay=structure?40+rand()*267:35+rand()*210;
   const span=structure?152+rand()*110:tree?89+rand()*84:crop?69+rand()*54:worker||animal?104:Math.min(166,58+height*2.4);
   const s={cx,foot,height,size,structure,tree,crop,fence,worker,animal,anchor,delay,span,twist:rand()*11,name};
   if(worker){
     const partner=sprites.slice(-9).find(a=>a&&a.worker&&a.name.split('-')[0]===name.split('-')[0]&&Math.abs(a.cx-cx)<14&&Math.abs(a.foot-foot)<22);
     if(partner){sprites[id]=partner;continue;}
   }
   sprites[id]=s;
   if(structure)continue;
   if(blocks<.40){
     bite(cx,foot,s.anchor+s.delay+275);
   }else{
     pocket(cx,foot).items.push(s);
   }
 }
 // Stagger neighbouring doorways even if two branches arrive on the same frame.
 const houses=sprites.filter(s=>s?.structure).sort((a,b)=>a.anchor+a.delay-b.anchor-b.delay);
 let previous=0;
 const interval=Math.min(54,2550/Math.max(1,houses.length));
 for(const s of houses){
   s.anchor=Math.min(4370,Math.max(previous+interval,s.anchor+s.delay));
   s.delay=0;
   previous=s.anchor;
   bite(s.cx,s.foot,s.anchor+245);
 }
 // Pass the bite from one sprite to a nearby neighbour. Dense fields split
 // into parallel chains. Without this limit a large farm would stall the end.
 for(const {t,items} of pockets.values()){
   let cursor=0;
   while(items.length){
     let next=rand()*items.length|0,hit=t+rand()*273;
     for(let count=0;items.length&&count<9;count++){
       const s=items[next];
       items[next]=items[items.length-1];items.pop();
       hit=Math.max(hit,s.anchor-90);
       s.anchor=Math.min(4460,hit);s.delay=0;
       bite(s.cx,s.foot,s.anchor+85+rand()*205);
       if(!items.length)break;
       let closest=Infinity;
       for(let j=0;j<items.length;j++){
         const a=items[j];
         const d=((a.cx-s.cx)**2+(a.foot-s.foot)**2)*(.59+rand());
         if(d<closest){closest=d;next=j;}
       }
       hit+=33+rand()*65;
     }
     if((++cursor&31)===0)yield;
   }
 }
 // Linger at the kerb before entering the soil. Additional delayed roots
 // break up bare stretches independently, even outside the built-up town.
 const patch=tile*1.19;
 for(let y=0;y<H;y+=patch)for(let x=0;x<W;x+=patch){
   const px=Math.min(W-1,x+rand()*patch),py=Math.min(H-1,y+rand()*patch);
   bite(px,py,pocket(px,py).t+160+rand()*820);
 }
 for(let y=0,k=0;y<H;y++)for(let x=0;x<W;x++,k++){
   if((k&16383)===0)yield;
   const drift=noise(x,y,tile*.81);
   if(road[k]){
     dist[k]=clock[cell(x,y)]+1350+drift*1570;
     cost[k]=24;
   }else{
     cost[k]=(river[k]?1560:1440)/tile*Math.max(.24,1+drift*.97+noise(x,y,tile*.29)*1.33+noise(x,y,7)*.97+rand()*.23);
   }
 }
 function relax(k,dx,dy){
   const a=cost[k],l=k+dx,t=k+dy,q=t+dx,r=t-dx;
   dist[k]=Math.min(dist[k],dist[l]+.5*(a+cost[l]),dist[t]+.5*(a+cost[t]),dist[q]+.707*(a+cost[q]),dist[r]+.707*(a+cost[r]));
 }
 for(let pass=0;pass<2;pass++){
   for(let y=H-2;y>=0;y--){if((y&63)===0)yield;
     for(let k=y*W+1;k<(y+1)*W-1;k++)relax(k,-1,W);
     for(let k=(y+1)*W-2;k>y*W;k--)relax(k,1,W);
     dist[y*W]=dist[y*W+1]+1;dist[y*W+W-1]=dist[y*W+W-2]+1;
   }
   for(let y=1;y<H-1;y++){if((y&63)===0)yield;
     for(let k=y*W+1;k<(y+1)*W-1;k++)relax(k,-1,-W);
     for(let k=(y+1)*W-2;k>y*W;k--)relax(k,1,-W);
   }
 }
 // Compress only late arrivals so even the last pockets have time to settle.
 for(let k=0;k<P;k++){
   if(dist[k]>4070)dist[k]=4070+810*(1-Math.exp((4070-dist[k])/930));
 }
 // The veins taper toward the living tips. Each fissure follows its local outbreak.
 function sample(x,y){return dist[Math.round(Math.max(0,Math.min(W-1,x)))+W*Math.round(Math.max(0,Math.min(H-1,y)))];}
 function root(x,y,length,thick,angle,fork){
   let a=angle,age=rand()*8;
   for(let j=0;j<length;j++){
     const k=Math.floor(y)*W+Math.floor(x);
     if(x<2||x>=W-2||y<2||y>=H-2)break;
     const power=(.27+.73*Math.sqrt(1-j/length))*thick;
     const R=Math.ceil(power+1);
     if(x<R||y<R||x>=W-R||y>=H-R)break;
     for(let i=-R;i<=R;i++)for(let u=-R;u<=R;u++){
       const q=k+i*W+u;
       const v=clamp(1.16-Math.sqrt(i*i+u*u)/(power+.57));
       if(v>0)vein[q]=Math.max(vein[q],Math.round(v*255));
     }
     if(fork && j>17 && rand()<.056){
       // Start each side fracture at the trunk to keep the fissures connected.
       const reach=13+rand()*30;
       root(x,y,reach,.64,a+(rand()>.5?1.03:-1.03),false);
     }
     const target=Math.atan2(sample(x+6,y)-sample(x-6,y),sample(x,y+6)-sample(x,y-6));
     if(j%5===0)age=rand()*2-1;
     a+=Math.sin(target-a)*(fork ? .23 : .09)+age*.19+(rand()-.5)*.52;
     x+=Math.sin(a)*.95;y+=Math.cos(a)*.95;
   }
 }
 const trunks=Math.max(14,Math.round(187*Math.pow(P/1012736,.78)));
 for(let i=0;i<trunks;i++){
   if(!(i%16))yield;
   root(3+rand()*(W-6),3+rand()*(H-6),(55+rand()*133)*Math.min(1.13,Math.sqrt(P/650000)),.62+rand()*1.16,rand()*6.283,true);
 }
 const times=new Float32Array(P),crumble=new Float32Array(P);
 for(let y=0,k=0;y<H;y++)for(let x=0;x<W;x++,k++){
   if((k&16383)===0)yield;
   const grains=19*noise(x,y,2.4)+42*noise(x,y,5)+84*noise(x,y,15);
   const v=vein[k]/255;
   times[k]=road[k]?clock[cell(x,y)]+grains*.4-v*55:Math.max(735,dist[k]+grains-v*515);
   crumble[k]=noise(x,y,2.3)*.8+noise(x,y,5.3)*.5+noise(x,y,14)*.58;
 }
 const tMap=new Uint16Array(N),alive=new Uint32Array(picture.buffer,picture.byteOffset,N).slice(),dead=new Uint32Array(N),grain=new Uint8Array(N),kind=new Uint8Array(N),core=new Uint8Array(N);
 const rgba=(r,g,b)=>255<<24|Math.max(0,Math.min(255,b))<<16|Math.max(0,Math.min(255,g))<<8|Math.max(0,Math.min(255,r));
 const motes=[],ash=[];
 
 for(let y=0,p=0;y<h;y++)for(let x=0;x<w;x++,p++){
   if((p&16383)===0)yield;
   const i=p*4,X=Math.floor(x/D),Y=Math.floor(y/D),k=X+Y*W;
   let t=times[k];
   const r=picture[i],g=picture[i+1],b=picture[i+2],s=sprites[layers.ids[i>>2]],L=.26*r+.62*g+.12*b;
   const v=s?0:vein[k]/255;
   let wind=crumble[k];
   let type=river[k]?4:road[k]?2:0;
   if(s){
     type=s.structure?3:s.tree?5:1;
     const u=(x/D-s.cx)/Math.max(1,s.size),z=clamp((s.foot-y/D)/s.height);
     const roots=Math.abs(u)*.45+Math.sin(x/D*.46+s.twist+y/D*.089)*.08;
     const f=s.fence?(.4*z+.6*(u+.5)):z*.84+roots*.60;
     t=s.anchor+s.delay+s.span*clamp(f+wind*.40+noise(X,Y,1.2)*.11)+(s.structure&&r>218&&g>130&&g>b*1.24&&z<.56?66:0);
   }
   t+=wind*(s?15:39)+(rand()-.5)*9;
   tMap[p]=Math.max(1,t);
   grain[p]=Math.max(0,Math.min(255,128+wind*185+(rand()-.5)*46));
   core[p]=v*255;
   kind[p]=type;
   const edge=Math.max(0,Math.min(1,((X/W-.5)*1.47)**2+((Y/H-.5)*1.41)**2));
   // Ash palette keeps the original stepped lighting and every original outline.
   const cold=Math.min(246,Math.max(9,(L-76)*.955+56+(s?6:road[k]?-21:0)-v*21+wind*4))*(1-.23*edge);
   const shade=Math.min(1,cold/44,(265-cold)/83);
   dead[p]=rgba(cold+tone[0]*shade,cold+tone[1]*shade,cold+tone[2]*shade);
   if(x%D===0 && y%D===0){
     const odds=s?.structure ? .025:s?.tree ? .021:s?.crop ? .014:s?.worker||s?.animal ? .03:river[k] ? .004:road[k] ? .004:.00093;
     if(rand()<odds*Math.min(1.45,Math.max(.56,860000/P)) && L>41){
       const rad=rand(),dist=(s?.structure?38:s?.tree?31:17)*(1+rand()*1.8);
       let bright=1.22+rand()*.49;
       const top=Math.max(r,g,b),bottom=Math.min(r,g,b);
       const sat=(q)=>Math.min(255,Math.max(0,(q-bottom*.76)*bright*236/(top-bottom*.76+15)));
       motes.push({x:X,y:Y,t:t-70+rand()*99,vx:(rand()-.5)*17*unit,dy:dist*unit,tw:rand()*8,drift:(rand()*2-1)*unit,
          life:340+rand()*340+(s?.structure?205:0),r:sat(r),g:sat(g),b:sat(b),rad:rad>.9&&unit>.7?2:1,star:rad>.966&&unit>.52});
     }
     if(rand()<.00031)ash.push({x:X,y:Y,t:t+100+rand()*560,seed:rand()*11,z:rand(),life:900+rand()*1800});
   }
 }

 const wisps=[];
 for(const s of sprites) {
   if(!s)continue;
   let n=s.structure?(unit<.59?2:3):s.tree&&rand()<.39?1:s.crop&&rand()<.09?1:s.animal&&rand()<.6?1:0;
   if(!n)continue;
   let topColor=[0,0,0],score=0;
   for(let k=0;k<100;k++){
     const x=Math.floor((s.cx+(rand()-.5)*s.size*.87)*D),y=Math.floor((s.foot-rand()*s.height*.96)*D);
     if(x<0||y<0||x>=w||y>=h)continue;
     const i=(x+y*w)*4;
     if(sprites[layers.ids[i>>2]]!==s)continue;
     const r=picture[i],g=picture[i+1],b=picture[i+2],chroma=Math.max(r,g,b)-Math.min(r,g,b),q=chroma*2+Math.max(r,g,b)*.84;
     if(q>score){score=q;topColor=[r,g,b];}
   }
   if(score<75)continue;
   const tint=topColor.map(v=>Math.round(50+v*205/Math.max(...topColor)));
   for(let j=0;j<n;j++){
     const tall=s.structure&&j===0;
     wisps.push({x:s.cx+(j-1)*s.size*.19+rand()*5*unit,y:s.foot-s.height*(.5+rand()*.27),t:s.anchor+s.delay+s.span*(.48+j*.18)+rand()*85,
       life:(tall?810:485)+rand()*200,sz:((tall?60:s.structure?41:26)+rand()*16)*unit,arc:(rand()*5+4)*unit,wind:(rand()*34-14)*unit,th:rand()*6.28,tall,tint});
   }
 }
 for(let j=0;j<95;j++){
   const x=Math.floor(rand()*W),y=Math.floor(rand()*H);
   if(river[x+y*W])wisps.push({x,y,t:times[x+y*W],life:780,sz:40*unit,arc:11*unit,wind:6*unit,th:rand()*6.28,tall:false,tint:[70,224,255]});
 }
 const out=new Uint32Array(N);
 function spill(x,y,r,g,b,alpha,size=1){
   const xx=Math.round(x)*D,yy=Math.round(y)*D;
   if(xx<0||yy<0||xx+size*D>w||yy+size*D>h)return;
   for(let v=0;v<size*D;v++)for(let u=0;u<size*D;u++){
     const p=xx+u+(yy+v)*w,c=out[p];
     out[p]=rgba((c&255)*(1-alpha)+r*alpha,((c>>8)&255)*(1-alpha)+g*alpha,((c>>16)&255)*(1-alpha)+b*alpha);
   }
 }
 function render(now){
   for(let p=0;p<N;p++){
     const a=now-tMap[p];
     if(a<=-210){out[p]=alive[p];continue;}
     if(a>=370){out[p]=dead[p];continue;}
     const c=alive[p],d=dead[p],k=kind[p],n=(grain[p]-128)/128;
     const red=c&255,green=(c>>8)&255,blue=(c>>16)&255;
     const l=(red*.26+green*.62+blue*.12),veins=core[p]/255;
     // The last pigment pools right before it breaks away into particles.
     const lead=clamp((a+202)/177);
     const hold=clamp(1-Math.abs(a+48)/85);
     const stain=1+lead*.043+hold*.084,sat=1+lead*(k ? .52:.39);
     const bleach=clamp((a+11)/37),color=(1-bleach)*stain;
     const black=(k===2 ? .94:k===3||k===5 ? .69:.8)*clamp(1-Math.abs(a-34)/(k===2?111:72));
     const edge=clamp(1-Math.abs(a+8)/(k?17:10));
     const bright=clamp(1-Math.abs(a-86)/52);
     const ghost=clamp(1-Math.abs(a-178)/195);
     const rim=(k===2 ? 1.16:k ? .85:.5)*edge*(.69+n*.63+veins*.8);
     const fog=bright*((k===2 ? .23 : .42)+n*.14)+ghost*.14;
     const q=(1-black),u=color*q*sat,v=(1-sat)*color*l*q,m=bleach*q;
     let R=red*u+v+(d&255)*m;
     let G=green*u+v+((d>>8)&255)*m;
     let B=blue*u+v+((d>>16)&255)*m;
     const f=1-fog;
     R=R*f+fog*(126+tone[0]*1.7)+rim*(red*.45+119);
     G=G*f+fog*(149+tone[1]*1.7)+rim*(green*.45+123);
     B=B*f+fog*(169+tone[2]*1.7)+rim*(blue*.45+145);
     out[p]=rgba(R,G,B);
   }
   for(const o of ash) {
     let f=(now-o.t)/o.life;
     if(f<0||f>1)continue;
     const a=Math.sin(f*Math.PI)*.61;
     const x=o.x+Math.sin(o.seed+f*5)*9+16*f,y=o.y-f*(25+o.z*70);
     spill(x,y,189,213,226,a,o.z>.86?2:1);
   }
   for(const s of wisps) {
     const u=(now-s.t)/s.life;
     if (u<=0||u>1)continue;
     const [r,g,b]=s.tint,a=clamp(8*u)*clamp((1-u)*3.7);
     const head=1-Math.pow(1-u,1.36);
     const count=Math.max(8,Math.round((s.tall?28:16)*unit));
     for(let j=count;j>=0;j--){
       const f=Math.max(0,head-j*.011),z=1-j/count;
       const x=s.x+s.wind*f*f+s.arc*(.52+.48*f)*(Math.sin(s.th+f*7.6)-Math.sin(s.th))+f*f*4;
       const y=s.y-s.sz*f;
       if(f===0)continue;
       if(j%3===0&&unit>.5)spill(x-1,y-1,r,g,b,.088*z*a,3);
       spill(x,y,r,g,b,(.12+.85*z)*a,j<3&&s.tall&&unit>.65?2:1);
       if(j===0) {
         spill(x,y,255,255,233,a);
         if(s.tall && unit>.55 && u>.1 && u<.85){
           for(let z=1;z<4;z++){
             const glow=a*(1-z*.22)*(.79+.21*Math.sin(13*u));
             if(z<3){spill(x-z,y,r,g,b,glow);spill(x+z,y,r,g,b,glow);}
             spill(x,y-z,r,g,b,glow);spill(x,y+z,r,g,b,glow);
           }
         }
       }
     }
   }
   for(const o of motes){
     const u=(now-o.t)/o.life;
     if(u<0||u>1)continue;
     const a=clamp(9*u)*clamp((1-u)*2.4);
     const x=o.x+o.vx*u+o.drift*u*17+(Math.sin(o.tw+u*5.1)-Math.sin(o.tw))*(1.5+u*4)*unit;
     const y=o.y-o.dy*(.25*u+.75*u*u);
     const r=o.r,g=o.g,b=o.b;
     for(let j=1;j<=4;j++){
       const p=Math.max(0,u-j*.03);
       spill(o.x+o.vx*p+o.drift*p*17+(Math.sin(o.tw+p*5.1)-Math.sin(o.tw))*(1.5+p*4)*unit,o.y-o.dy*(.25*p+.75*p*p),r,g,b,a*(5-j)*.135);
     }
     if(o.star && u<.7){
       const extent=u<.24?2:1;
       for(let j=1;j<=extent;j++){spill(x+j,y,r,g,b,a*.64/j);spill(x-j,y,r,g,b,a*.64/j);spill(x,y+j,r,g,b,a*.75/j);spill(x,y-j,r,g,b,a*.75/j);}
     }
     spill(x,y,r,g,b,a,o.rad);
     if(o.rad>1||o.star)spill(x,y,255,248,216,a*(1-u)*.8);
   }
   return out;
 }
 return {render};
}


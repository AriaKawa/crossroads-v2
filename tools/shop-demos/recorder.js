// Appended to game-code/index-v2jp-1.js by record.cjs at capture time only (never shipped).
// Port of recordShop in crossroads-source crossroads-2/src/shop-record.ts, using the bundle's
// minified names: Ro newGame, zC full meta, ly botAim, Pa hardDrop, cy botTidy, y1 botFair,
// Ac step, is newFX, fC render, O config. Rename these if the bundle is rebuilt.
globalThis.recordShop=async(season=1,width=1280,bitrate=5600000,onlyStates=false)=>{
 const height=width*3/4;
 const canvas=document.createElement("canvas");canvas.width=width;canvas.height=height;
 const g=Ro(31632,zC);
 g.season=season;g.seasonClock=9000;
 for(let i=0;i<12;i++){ly(g);Pa(g);}
 const fx=is(),ui={hoverCell:null,armedDeed:null,hoverRow:null,valueView:false,reduced:false,treasuryAt:{x:0,y:0},title:true};
 const s=Math.floor(440/O.rows),bw=O.columns*s,bh=O.rows*s;
 const view={bx:(640-bw)/2,by:(480-bh)/2,s,bw,bh,w:640,h:480,mobile:false};
 const context=canvas.getContext("2d");
 const chunks=[];let failure;
 const encoder=onlyStates?null:new VideoEncoder({output:chunk=>{const bytes=new Uint8Array(chunk.byteLength);chunk.copyTo(bytes);chunks.push({bytes,time:Math.round(chunk.timestamp/1000),key:chunk.type==="key"});},error:e=>failure=e});
 encoder?.configure({codec:"vp09.00.51.08",width,height,bitrate,framerate:30,latencyMode:"quality"});
 const states=[];const stills={};
 for(let frame=0;frame<360;frame++){
  if(g.phase==="play"&&frame%12===0)ly(g);
  if(g.phase==="play"&&frame%12===6)Pa(g);
  if(frame%12===0)cy(g);
  if(g.phase==="fair")y1(g,"continue");
  Ac(g,80);g.events.length=0;
  if(!onlyStates)fC(context,g,view,fx,ui,frame*80,80);
  if(frame%30===0)states.push(JSON.stringify(g.grid));
  if(onlyStates)continue;
  if(frame===0||frame===180||frame===359)stills[frame]=canvas.toDataURL("image/png");
  const videoFrame=new VideoFrame(canvas,{timestamp:Math.round(frame*1000000/30),duration:33333});
  encoder.encode(videoFrame,{keyFrame:frame%30===0});videoFrame.close();
  if(frame%30===29)await encoder.flush();
 }
 if(onlyStates)return {states};
 await encoder.flush();encoder.close();if(failure)throw failure;
 const join=parts=>{const out=new Uint8Array(parts.reduce((n,p)=>n+p.length,0));let off=0;for(const p of parts){out.set(p,off);off+=p.length;}return out;};
 const uint=n=>{let hex=n.toString(16);if(hex.length%2)hex="0"+hex;return new Uint8Array(hex.match(/../g).map(x=>parseInt(x,16)));};
 const size=n=>{let len=1;while(n>=2**(7*len)-1)len++;const b=new Uint8Array(len);for(let i=len-1;i>=0;i--){b[i]=n%256;n=Math.floor(n/256)}b[0]|=1<<(8-len);return b;};
 const el=(id,data)=>join([uint(id),size(data.length),data]);
 const num=(id,n)=>el(id,uint(n)),txt=(id,s)=>el(id,new TextEncoder().encode(s));
 const dur=new Uint8Array(8);new DataView(dur.buffer).setFloat64(0,12000);
 const header=el(0x1a45dfa3,join([num(0x4286,1),num(0x42f7,1),num(0x42f2,4),num(0x42f3,8),txt(0x4282,"webm"),num(0x4287,2),num(0x4285,2)]));
 const info=el(0x1549a966,join([num(0x2ad7b1,1000000),el(0x4489,dur),txt(0x4d80,"Crossroads"),txt(0x5741,"Crossroads")]));
 const tracks=el(0x1654ae6b,el(0xae,join([num(0xd7,1),num(0x73c5,1),num(0x83,1),txt(0x86,"V_VP9"),num(0x23e383,33333333),el(0xe0,join([num(0xb0,width),num(0xba,height)]))])));
 const blocks=chunks.map(c=>el(0xa3,join([new Uint8Array([0x81,(c.time>>8)&255,c.time&255,c.key?0x80:0]),c.bytes])));
 const cluster=el(0x1f43b675,join([num(0xe7,0),...blocks]));
 const blob=new Blob([join([header,el(0x18538067,join([info,tracks,cluster]))])],{type:"video/webm"});
 const data=await new Promise(resolve=>{const reader=new FileReader();reader.onload=()=>resolve(String(reader.result).split(",")[1]);reader.readAsDataURL(blob)});
 return {data,states,stills};
};

// Records one seasonal shop replay with the live V2 bundle. See README.md.
// node tools/shop-demos/record.cjs <artStyle> <variant|""> <season 1-4> <output.webm>
const {chromium}=require("playwright");const fs=require("fs");const path=require("path");const {createHash}=require("crypto");
const [,,style,variant,season,out]=process.argv;
if(!style||!season||!out){console.error("usage: record.cjs <artStyle> <variant|\"\"> <season 1-4> <output.webm>");process.exit(2);}
const base=process.env.TEST_URL||"http://127.0.0.1:8123/";
const recorder=fs.readFileSync(path.join(__dirname,"recorder.js"),"utf8");
(async()=>{
  const browser=await chromium.launch();
  try{
    const page=await browser.newPage({viewport:{width:1280,height:960}});
    const errors=[];page.on("pageerror",e=>errors.push(e.message));
    await page.route("**/game-code/index-v2jp-1.js*",async r=>{const s=await(await r.fetch()).text();
      await r.fulfill({contentType:"text/javascript",body:s+"\n"+recorder});});
    await page.addInitScript(([s,v])=>{localStorage.clear();
      localStorage.setItem("crossroads2",JSON.stringify({artStyle:s}));
      localStorage.setItem("crossroads-v2-gold-styles",JSON.stringify([s]));
      if(v)localStorage.setItem("crossroads-v2-variant",v);},[style,variant]);
    await page.goto(base);
    await page.waitForFunction(()=>!document.body.classList.contains("booting")&&globalThis.recordShop,null,{timeout:90000});
    await page.waitForTimeout(3000);
    const r=await page.evaluate(s=>recordShop(s,1280,5600000),+season);
    const bytes=Buffer.from(r.data,"base64");fs.writeFileSync(out,bytes);
    console.log(JSON.stringify({file:path.basename(out),bytes:bytes.length,
      statesHash:createHash("sha256").update(JSON.stringify(r.states)).digest("hex"),
      sha256:createHash("sha256").update(bytes).digest("hex"),errors}));
    if(errors.length)process.exitCode=1;
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});

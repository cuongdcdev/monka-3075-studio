"use strict";
const $ = id => document.getElementById(id);
const ctx = $("screen").getContext("2d",{willReadFrequently:true});
const option = (el,text,val) => el.add(new Option(text,val));
const names = {
  settings:["Keyboard settings","Fn behavior and function key priority are separate controls.","Apply keyboard settings"],
  display:["Screen editor","Fit an image or animation to the keyboard display.","Upload to screen"],
  effect:["RGB lighting","Simulated preview. Your keyboard changes only when you apply.","Apply lighting"],
  base:["Key assignments","Choose a physical key and assign a new action.","Apply layer"]
};
const effects = ["Off","Static","Single on","Single off","Glitter","Falling","Colorful","Breathe",
  "Spectrum","Outward","Scroll","Roll","Rotate","Explode","Launch","Ripples","Flow","Pulse","Tilt","Shuttle","Per-key"];
const media = {play:"Play / pause",prev:"Previous",next:"Next",stop:"Stop",mute:"Mute",louder:"Volume up",quieter:"Volume down",disable:"Disabled"};
let page="display",keys=[], selected=55, ready=false,busy=false;
let colors={}, layers={base:{},fn:{}}, frames=[], current=0, timer=null, imported=null;
const message=(s,error=false)=>{$("message").textContent=s;$("message").classList.toggle("error",error)};
const layer=()=>$("layer").value, mode=()=>+$("mode").value;
const label=k=>k.code>=224?(k.code<228?"Left ":"Right ")+k.label:k.label;
const pad=n=>n.toString(16).padStart(2,"0");
const rgb=(r,g,b)=>"#"+[r,g,b].map(n=>pad(Math.round(n))).join("");
function save(blob,name){
  const a=document.createElement("a");
  a.href=URL.createObjectURL(blob);a.download=name;a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}
function surface(w=160,h=96){
  const c=document.createElement("canvas");c.width=w;c.height=h;return c;
}
// Original low-resolution landscape. One loop is 1.6 seconds.
function scene(style,i){
  const canvas=surface(),c=canvas.getContext("2d"),sun=style==="sun",phase=i*Math.PI/8;
  const rect=(x,y,w,h,color)=>{c.fillStyle=color;c.fillRect(Math.round(x),Math.round(y),w,h)};
  const sky=c.createLinearGradient(0,0,0,78);
  [sun?"#482d77":"#0d1947",sun?"#ed6887":"#414ea1",sun?"#ffd88c":"#f296ad"].forEach((v,k)=>sky.addColorStop(k/2,v));
  rect(0,0,160,96,sky);
  if(style==="badge"){
    rect(0,0,160,96,"#102239");rect(2,2,156,92,"#9fe6c9");rect(4,4,152,88,"#102239");
    for(let x=8;x<154;x+=8)rect(x,79,5,4,"#60aabc");
    return canvas;
  }
  for(let k=1;k<58;k++){
    const x=k*67%160,y=k*k*37%47;
    rect(x,y,1,1,"#c3d9ff");
    if((k+i)%19===0){rect(x-1,y,3,1,"#fff");rect(x,y-1,1,3,"#fff")}
  }
  const cy=32+Math.sin(phase)*3;
  for(let dy=-16;dy<=16;dy++){
    const dx=Math.round(Math.sqrt(256-dy*dy));
    if(dy>5 && dy%4===0)continue;
    rect(101-dx,cy+dy,dx*2+1,1,dy>6?"#ffbc91":"#fff4ce");
  }
  if(style==="orbit"){
    const x=101+32*Math.cos(phase),y=cy+8*Math.sin(phase)-9*Math.cos(phase);
    rect(x-2,y-2,5,5,"#fff");rect(x-1,y-1,3,3,"#69f9df");
  }
  function ridge(points,color){
    for(let j=1;j<points.length;j++){
      const [x1,y1]=points[j-1],[x2,y2]=points[j];
      for(let x=x1;x<x2;x++){
        const y=Math.round(y1+(y2-y1)*(x-x1)/(x2-x1));
        rect(x,y,1,96-y,color);
      }
    }
  }
  ridge([[0,40],[19,48],[39,29],[61,52],[73,42],[98,64],[130,39],[146,50],[160,32]],sun?"#8e467b":"#494486");
  ridge([[0,48],[13,39],[40,61],[50,53],[86,68],[118,58],[129,61],[160,43]],"#252e61");
  rect(0,66,160,30,"#5862a1");
  for(let k=0;k<102;k++){
    const y=k*13%30,x=(k*39+Math.round(4*Math.sin(k+phase)))%160;
    rect(x,66+y,2+k%10,1,x>79&&x<114?"#ffcaac":"#839add");
  }
  ridge([[0,56],[35,71],[71,83],[46,87],[52,96],[104,96],[111,89],[99,84],[137,72],[160,58]],"#101b3b");
  for(const [x,y,h] of [[4,72,44],[15,76,30],[24,78,39],[33,80,23],[51,86,16],[136,81,26],[149,75,40],[158,71,24]]){
    rect(x,y-h,1,h,"#101b3b");
    for(let j=1;j<h-3;j++){
      const w=Math.floor(j*.23)-(j%6===0?2:0);
      rect(x-w,y-h+j,2*w+1,1,"#101b3b");
    }
  }
  return canvas;
}
const companions={
  dog:"Mochi · Puppy",cat:"Pip · Kitten",penguin:"Byte · Penguin",frog:"Bean · Frog",
  ghost:"Boo · Ghost",fox:"Yuki · Snow fox",hamster:"Boba · Hamster",dragon:"Ember · Dragon",
  shihtzu:"Miso · Shih Tzu",panda:"Hehe · Panda",partydog:"Chips · Party pup",captain:"Scarlet · Captain"
};
let previewId=0,captionTimer,previewReady=false;
function petEvent(){
  const data={pet:$("art").value,state:$("mood").value};
  if($("petTitle").value)data.title=$("petTitle").value;
  if($("petMessage").value)data.message=$("petMessage").value;
  return data;
}
function petCanvas(data,i){
  const img=surface(),gc=img.getContext("2d"),pic=gc.createImageData(160,96);
  for(let j=0;j<15360;j++){
    const pos=256+30720*i+2*j,v=data[pos]|(data[pos+1]<<8);
    pic.data.set([(v>>11)*255/31,((v>>5)&63)*255/63,(v&31)*255/31,255],4*j);
  }
  gc.putImageData(pic,0,0);
  return img;
}
// Bottom strip: one tile per #art option. Pet tiles come from setupPets.
function artTile(value,name,icon){
  const b=document.createElement("button");
  b.title=name;b.dataset.pet=value;b.append(icon,name.replace(" · animated",""));$("pack").append(b);
  b.onclick=()=>{$("art").value=value;preset()};
}
function sceneThumb(style){
  const icon=surface(88,72),c=icon.getContext("2d");
  if(style==="badge"){
    c.drawImage(scene(style,0),0,0,88,72);
    c.font="bold 22px sans-serif";c.textAlign="center";c.textBaseline="middle";c.fillStyle="#fff";
    c.fillText("HELLO",44,34);
  }else c.drawImage(scene(style,style==="orbit"?8:0),57,4,88,72,0,0,88,72);
  return icon;
}
function importedTile(){
  let icon=$("pack").querySelector('[data-pet="file"] canvas');
  if(!icon){icon=surface(88,72);artTile("file",$("art").querySelector('[value="file"]').text,icon)}
  const c=icon.getContext("2d"),img=imported.frames[0].img,s=Math.max(88/img.width,72/img.height);
  c.fillStyle="#000";c.fillRect(0,0,88,72);
  c.drawImage(img,44-img.width*s/2,36-img.height*s/2,img.width*s,img.height*s);
}
// Scrolls the strip only, never the page.
function reveal(tile){
  const pack=$("pack"),a=tile.getBoundingClientRect(),r=pack.getBoundingClientRect();
  const left=Math.min(0,a.left-r.left-24)+Math.max(0,a.right-r.right+24);
  if(r.width&&left)pack.scrollBy({left,behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"});
}
function setupStrip(){
  for(const o of $("art").options)if(!Object.hasOwn(companions,o.value))artTile(o.value,o.text,sceneThumb(o.value));
  $("pack").addEventListener("focusin",e=>{if(e.target.matches(":focus-visible"))reveal(e.target)});
  $("pack").addEventListener("wheel",e=>{
    if(e.ctrlKey||Math.abs(e.deltaX)>=Math.abs(e.deltaY))return;
    const pack=$("pack"),old=pack.scrollLeft,end=pack.scrollWidth-pack.clientWidth;
    if(e.deltaY<0?old<=0:old>=end-1)return;
    e.preventDefault();
    pack.scrollLeft=old+e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?pack.clientWidth:1);
  },{passive:false});
}
function setupPets(){
  for(const [animal,name] of Object.entries(companions)){
    $("petList").append(new Option(name,animal));
    const b=document.createElement("button"),icon=surface(88,72);
    b.title=name;b.dataset.pet=animal;b.append(icon,name.split(" ")[0]);$("pack").append(b);
    b.onclick=()=>{$("art").value=animal;preset()};
    fetch("/pet/"+animal+"/idle").then(r=>r.arrayBuffer()).then(buf=>{
      const img=petCanvas(new Uint8Array(buf),0);
      icon.getContext("2d").drawImage(img,30,6,88,72,0,0,88,72);
    }).catch(()=>icon.hidden=true);
  }
  setupStrip();
  $("art").value="dog";
  for(const id of ["petTitle","petMessage"])$(id).oninput=()=>{
    previewId++;clearTimeout(captionTimer);setReady(false);
    captionTimer=setTimeout(preset,190);
  };
  $("stamp").onclick=()=>{
    const now=new Date(),clock=[now.getHours(),now.getMinutes()].map(v=>String(v).padStart(2,"0")).join(":");
    const title=$("petTitle").value.replace(/\s*\d\d:\d\d$/,"").trim();
    if(title.length>10)return message("Leave six spaces in the title for the time.",true);
    $("petTitle").value=(title+" "+clock).trim();preset();
  };
  $("eventJson").onclick=async()=>{
    const json=JSON.stringify(petEvent());
    try{
      await navigator.clipboard.writeText(json);
      message("Copied pet, state and labels. Editor overlays and timing are separate.");
    }catch{prompt("Copy event JSON",json)}
  };
  $("home").onclick=async()=>{
    if(!previewReady||busy||!confirm("Save this animation locally for --restore? This replaces your saved return screen on this computer. The keyboard stays unchanged."))return;
    lock(true);
    try{
      const r=await fetch("/home",{method:"POST",headers:{"X-Session":document.querySelector('meta[name="session"]').content},body:encode()});
      if(!r.ok)throw Error("Could not save return screen.");
      message("Return screen saved locally. Use --restore to upload it after a notification.");
    }catch(e){message(e.message,true)}finally{lock(false)}
  };
}
function setReady(ok){
  previewReady=ok;
  $("home").disabled=!ok||busy;
  $("eventJson").disabled=!ok||busy;
  $("apply").disabled=busy||!ready||(page==="display"&&!ok);
  if(!ok){$("estimate").textContent="Preparing preview…";$("transferSize").textContent=""}
}
function displayOptions(style){
  const isPet=Object.hasOwn(companions,style);
  $("petOptions").hidden=!isPet;
  if(!isPet)$("imageOptions").open=true;
  for(const b of $("pack").children){
    b.setAttribute("aria-pressed",b.dataset.pet===style);
    if(b.dataset.pet===style)reveal(b);
  }
}
const blocksFor=n=>Math.ceil((256+30720*n)/4096);
let secondsPerBlock=.132;
const estimated=n=>.35+blocksFor(n)*secondsPerBlock;
function timeLabel(sec){
  const n=Math.ceil(sec);
  return n<60?n+"s":Math.floor(n/60)+"m "+String(n%60).padStart(2,"0")+"s";
}
function estimate(count=frames.length){
  const blocks=blocksFor(count),kib=blocks*4;
  $("estimate").textContent="Est. upload ≈ "+timeLabel(estimated(count));
  $("transferSize").textContent=(kib<1024?kib+" KiB":(kib/1024).toFixed(2)+" MiB")+" · "+blocks+" USB blocks";
}
async function preset(){
  clearTimeout(captionTimer);
  const id=++previewId,style=$("art").value;
  displayOptions(style);message("");
  if(Object.hasOwn(companions,style)){
    setReady(false);
    try{
      const r=await fetch("/preview",{method:"POST",headers:{"X-Session":document.querySelector('meta[name="session"]').content},
        body:JSON.stringify(petEvent())});
      if(!r.ok)throw Error((await r.json()).error||"Pet artwork unavailable.");
      const data=new Uint8Array(await r.arrayBuffer());
      if(id!==previewId)return;
      frames=Array.from({length:data[0]},(_,i)=>({img:petCanvas(data,i),ms:2*data[1+i]}));
      showFrames(companions[style]);
    }catch(e){
      if(id===previewId){message(e.message,true);$("estimate").textContent="Preview unavailable"}
    }
    return;
  }
  if(style==="file"){
    if(imported){frames=imported.frames;showFrames(imported.name)}
    return;
  }
  if(style==="badge"&&!$("text").value)$("text").value="HELLO";
  frames=Array.from({length:["orbit","sun"].includes(style)?16:1},(_,i)=>({img:scene(style,i),ms:100}));
  showFrames($("art").selectedOptions[0].text);
}
function delay(f){return +$("timing").value||f.ms}
function draw(i=current){
  const f=frames[i];if(!f)return;
  const turns=$("rotate").selectedIndex, w=turns%2?96:160,h=turns%2?160:96;
  const s=Math[$("fit").value==="cover"?"max":"min"](w/f.img.width,h/f.img.height);
  const stretch=$("fit").value==="stretch";
  const dw=stretch?w:f.img.width*s,dh=stretch?h:f.img.height*s;
  ctx.fillStyle="#000";ctx.fillRect(0,0,160,96);
  ctx.save();ctx.translate(80,48);ctx.rotate(turns*Math.PI/2);
  ctx.drawImage(f.img,-dw/2,-dh/2,dw,dh);ctx.restore();
  if($("text").value){
    const size=Math.max(6,Math.min(80,+$("size").value));
    ctx.font="bold "+size+"px sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";
    ctx.lineWidth=2;ctx.strokeStyle="#0009";ctx.fillStyle=$("ink").value;
    const y=[48,5+size/2,91-size/2][$("align").selectedIndex];
    ctx.strokeText($("text").value,80,y,150);ctx.fillText($("text").value,80,y,150);
  }
  $("frame").textContent=(i+1)+" / "+frames.length;$("seek").value=i;
}
function pause(){clearTimeout(timer);timer=null;$("play").textContent="Play"}
function play(){
  if(frames.length<2)return;
  $("play").textContent="Pause";
  timer=setTimeout(()=>{current=(current+1)%frames.length;draw();play()},delay(frames[current]));
}
function showFrames(name){
  pause();current=0;
  $("source").textContent=name+" · "+frames.length+(frames.length===1?" frame":" frames");
  $("seek").max=frames.length-1;
  $("animation").hidden=$("play").disabled=$("seek").disabled=frames.length<2;
  draw();setReady(true);estimate();if(page==="display")play();
}
async function importArt(file){
  if(!file||busy)return;
  clearTimeout(captionTimer);previewId++;
  const previousReady=previewReady;
  setReady(false);
  pause();lock(true);message("Preparing artwork…");
  try{
    if(!["image/png","image/jpeg","image/gif","image/webp"].includes(file.type)||file.size>32*1024*1024)
      throw Error("Choose a PNG, JPEG, WebP or GIF up to 32 MB.");
    const next=[];
    function add(image,ms){
      const w=image.displayWidth||image.width,h=image.displayHeight||image.height;
      const scale=Math.min(1,480/Math.max(w,h));
      const c=surface(Math.max(1,Math.round(w*scale)),Math.max(1,Math.round(h*scale)));
      c.getContext("2d").drawImage(image,0,0,c.width,c.height);
      next.push({img:c,ms:Math.min(500,Math.max(30,Math.round(ms/2)*2))});
      image.close();
    }
    let info="";
    if(file.type==="image/gif"){
      if(!window.ImageDecoder)throw Error("Open this local URL in Chrome or Edge for animated GIF import.");
      const decoder=new ImageDecoder({type:file.type,data:await file.arrayBuffer()});
      try{
        await decoder.tracks.ready;
        const n=decoder.tracks.selectedTrack.frameCount;
        estimate(Math.min(255,n));
        if(n>255)info="Using the first 255 frames.";
        for(let i=0;i<Math.min(255,n);i++){
          const {image}=await decoder.decode({frameIndex:i});
          add(image,image.duration/1000||100);
        }
      }finally{decoder.close()}
    }else add(await createImageBitmap(file),100);
    if(!next.length)throw Error("No frames found.");
    if(!$("art").querySelector('[value="file"]'))option($("art"),"Imported image","file");
    imported={name:file.name,frames:next};
    importedTile();$("art").value="file";displayOptions("file");$("text").value="";frames=next;showFrames(file.name);message(info);
  }catch(e){
    if(previousReady){setReady(true);estimate();play()}
    else preset();
    message(e.message,true);
  }finally{lock(false)}
}
function encode(){
  const out=new Uint8Array(256+30720*frames.length).fill(255);
  out[0]=frames.length;
  let pos=256;
  frames.forEach((f,i)=>{
    draw(i);out[i+1]=Math.floor(delay(f)/2);
    const a=ctx.getImageData(0,0,160,96).data;
    for(let j=0;j<a.length;j+=4){
      const v=((a[j]&248)<<8)|((a[j+1]&252)<<3)|(a[j+2]>>3);
      out[pos++]=v&255;out[pos++]=v>>8;
    }
  });
  draw();return out;
}

function board(){
  const light=page==="effect";
  lights.stop();
  $("board").classList.toggle("lit",light);
  const map=layers[layer()];
  $("board").replaceChildren();
  for(const k of keys){
    const b=document.createElement("button"),v=map[k.i];
    b.textContent=k.label;
    b.title=label(k);b.dataset.slot=k.i;
    if(light){
      lights.attach(b,k);
    }else{
      b.disabled=k.i===96;
      b.classList.toggle("chosen",k.i===selected);b.classList.toggle("changed",!!v);
      if(v){
        const target=media[v.code]||keys.find(x=>x.code===v.code)?.label||$("target").querySelector('[value="'+v.code+'"]')?.text;
        b.title+=" → "+["Ctrl","Shift","Alt","Meta"].filter((_,j)=>v.mod&(1<<j)).concat(target).join("+");
        b.textContent=(v.mod?"⁺":"")+target.slice(0,5);
      }
      b.onclick=()=>{selected=k.i;binding()};
    }
    for(const [prop,n] of Object.entries({left:k.x/639,top:k.y/246,width:k.w/639,height:k.h/246}))
      b.style[prop]=(100*n)+"%";
    $("board").append(b);
  }
  if(light)lights.start();
  else $("instruction").textContent="Select a key to edit. Fn is reserved.";
  const count=Object.keys(map).length;
  $("edits").textContent=count+" custom assignment"+(count===1?"":"s")+" on "+layer()+" layer";
}
function binding(){
  const v=layers[layer()][selected]||{code:"",mod:0};
  $("physical").textContent=label(keys.find(k=>k.i===selected));
  $("target").value=v.code;
  $("mods").hidden=!Number(v.code);
  [...$("mods").querySelectorAll("input")].forEach((el,i)=>el.checked=!!(v.mod&(1<<i)));
  board();
}
function assign(){
  const t=$("target").value,mod=[...$("mods").querySelectorAll("input")].reduce((acc,c,i)=>acc+(c.checked?1<<i:0),0);
  if(!t)delete layers[layer()][selected];
  else layers[layer()][selected]={code:Number(t)||t,mod:Number(t)?mod:0};
  binding();
}
function switchTo(tab){
  pause();lights.stop();page=tab;
  document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("active",b.dataset.page===tab));
  for(const id in names)$(id).hidden=tab!==id;
  document.querySelector(".grid").hidden=tab==="settings";
  $("keyboard").hidden=tab==="display";$("preview").hidden=tab!=="display";
  $("transfer").hidden=tab!=="display";
  [$("heading").textContent,$("sub").textContent,$("apply").textContent]=names[tab];
  $("caption").textContent=tab==="display"?"Live preview":"MK3075 Pro v2";
  $("spec").hidden=tab==="effect";
  $("looks").hidden=tab!=="effect";$("motion").hidden=true;
  $("spec").textContent=tab==="display"?"160 × 96  /  RGB565":"81 keys  /  ANSI";
  if(tab==="display")play();else if(tab==="settings")preferences.refresh();else binding();
  $("apply").disabled=busy||!ready||(tab==="display"&&!previewReady);
  message("");
}
async function loadProfile(file){
  if(!file)return;
  try{
    if(file.size>32768)throw Error();
    const p=JSON.parse(await file.text());
    if(p.version!==1||!p.layers.base||!p.layers.fn)throw Error();
    for(const l of ["base","fn"]){
      const map=p.layers[l];
      if(!map||typeof map!=="object"||Array.isArray(map))throw Error();
      for(const [slot,v] of Object.entries(map)){
        if(!keys.some(k=>String(k.i)===slot&&k.i!==96)||!Number.isInteger(v.mod)||v.mod<0||v.mod>15||
           ![...$("target").options].some(o=>o.value&&o.value===String(v.code))||
           !(typeof v.code==="number"||Object.hasOwn(media,v.code)))throw Error();
      }
    }
    if(!keys.every(k=>/^#[a-f0-9]{6}$/i.test(p.colors[k.i])))throw Error();
    layers=p.layers;lights.replace(p.colors);binding();message("Loaded both layers and per-key colors into the editor.");
  }catch{message("Choose a valid MK3075 profile JSON.",true)}
}
function lock(on){
  busy=on;$("apply").disabled=$("clock").disabled=$("sample").disabled=busy||!ready;
  if(page==="display"&&!previewReady)$("apply").disabled=true;
  $("home").disabled=$("eventJson").disabled=on||!previewReady;
  $("refresh").disabled=on;
  document.querySelector(".grid").inert=on;document.querySelector("nav").inert=on;
  $("settings").inert=on;
}
async function refresh(){
  lock(true);
  try{
    const s=await (await fetch("/status")).json();
    ready=s.ready;$("state").textContent=s.text;$("hint").textContent=s.hint;
  }catch{ready=false;$("state").textContent="Offline";$("hint").textContent="Restart the local helper and open the new link."}
  $("refresh").classList.toggle("ready",ready);lock(false);
}
async function send(action){
  if(busy||!ready)return;
  let data={};
  const m=mode();
  if(action==="effect"){
    if(m===20){action="paint";data=colors}
    else data={mode:m,color:$("color").value,brightness:+$("bright").value,speed:+$("speed").value,
               direction:+$("direction").value,random:+$("random").checked};
  }else if(action==="settings"){
    data=preferences.confirmWrite();if(!data)return;
  }else if(action==="display"){
    if(!previewReady||!confirm("Replace screen slot 1 with "+frames.length+" frame(s)? Estimated upload time ≈ "+timeLabel(estimated(frames.length))+". The original cannot be read back. Leave the cable connected until complete."))return;
    pause();data=encode();
  }else if(action==="base"){
    action=layer();data=layers[action];
    if(!confirm("Replace the entire "+action+" layer with "+Object.keys(data).length+" custom assignments? All other keys in this layer will revert to defaults."))return;
  }else if(action==="clock"&&!confirm("Set the keyboard clock to local time and select display slot 1?"))return;
  lock(true);message("Communicating with keyboard…");
  let poll,uploading=action==="display",reading=false;
  const started=performance.now();
  if(action==="display"){
    $("progress").hidden=false;$("progress").value=0;
    $("estimate").textContent="Starting upload · ≈ "+timeLabel(estimated(frames.length));
    poll=setInterval(async()=>{
      if(reading)return;
      reading=true;
      try{
        const [i,n]=await (await fetch("/progress")).json();
        if(uploading&&i>0&&n===blocksFor(frames.length)){
          const elapsed=(performance.now()-started)/1000;
          const rate=i<3?secondsPerBlock:Math.max(.001,elapsed-.2)/i;
          $("progress").value=i/n;
          $("estimate").textContent=i===n?"Finishing upload…":Math.floor(100*i/n)+"% · ≈ "+timeLabel((n-i)*rate+.12)+" left";
          $("transferSize").textContent=i+" / "+n+" USB blocks";
          message("Uploading block "+i+" of "+n+"…");
        }
      }catch{}finally{reading=false}
    },350);
  }
  try{
    const response=await fetch("/"+action,{method:"POST",headers:{"X-Session":document.querySelector('meta[name="session"]').content},
      body:action==="display"?data:JSON.stringify(data)});
    const result=await response.json();
    if(!response.ok)throw Error(result.error||"USB communication failed");
    if(uploading){
      const elapsed=(performance.now()-started)/1000;
      secondsPerBlock=Math.max(.001,elapsed-.35)/blocksFor(frames.length);
      message("Screen upload complete in "+elapsed.toFixed(1)+"s.");
      return;
    }
    if(action==="sample"){
      lights.replace(result);message("Captured the current LED frame. Export a profile to keep it.");
    }else message("Keyboard acknowledged the "+({base:"Base layer",fn:"Fn layer",display:"screen upload",clock:"time sync",paint:"per-key colors",effect:"lighting change",settings:"keyboard settings"})[action]+".");
  }catch(e){message(e.message,true)}
  finally{uploading=false;clearInterval(poll);$("progress").hidden=true;lock(false);if(action==="display"){estimate();play()}}
}


async function init(){
  keys=await (await fetch("/layout.json")).json();
  effects.forEach((v,i)=>option($("mode"),v,i));
  option($("target"),"Default","");
  for(const k of keys)if(k.i!==96)option($("target"),label(k),k.code);
  for(const [n,v] of Object.entries({70:"Print Screen",71:"Scroll Lock",72:"Pause",74:"Home",77:"End",101:"Menu",231:"Right Meta"}))option($("target"),v,n);
  for(const [k,v] of Object.entries(media))option($("target"),v,k);
  ["Ctrl","Shift","Alt","Meta"].forEach(s=>{
    const l=document.createElement("label"),c=document.createElement("input");c.type="checkbox";c.onchange=assign;
    l.append(c,s);$("mods").append(l);
  });
  $("target").onchange=assign;$("layer").onchange=binding;
  $("reset").onclick=()=>{layers[layer()]={};binding()};
  $("quick").onchange=()=>{
    const p=$("quick").value;if(!p)return;
    const bind=(slot,code,mod=0)=>layers[layer()][slot]={code,mod};
    if(p==="esc")bind(55,41);
    if(p==="kde")bind(55,23,5);
    if(p==="win")bind(55,22,10);
    if(p==="mac"){bind(92,226);bind(93,227)}
    if(p==="media"){bind(8,"prev");bind(9,"play");bind(10,"next")}
    selected=p==="mac"?92:p==="media"?8:55;$("quick").value="";binding();
  };
  lights.init();preferences.init();setupPets();
  $("export").onclick=()=>save(new Blob([JSON.stringify({version:1,layers,colors},null,2)],{type:"application/json"}),"mk3075-profile.json");
  $("load").onclick=()=>$("profile").click();
  $("profile").onchange=e=>{loadProfile(e.target.files[0]);e.target.value=""};
  document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>switchTo(b.dataset.page));
  $("browse").onclick=()=>$("file").click();
  $("file").onchange=e=>{importArt(e.target.files[0]);e.target.value=""};
  $("drop").ondragover=e=>e.preventDefault();
  $("drop").ondrop=e=>{e.preventDefault();importArt(e.dataTransfer.files[0])};
  $("art").onchange=$("mood").onchange=preset;
  $("play").onclick=()=>timer?pause():play();
  $("seek").oninput=()=>{pause();current=+$("seek").value;draw()};
  $("save").onclick=()=>$("screen").toBlob(blob=>save(blob,"screen.png"));
  for(const id of ["text","ink","size","align","fit","rotate"])$(id).oninput=()=>draw();
  $("apply").onclick=()=>send(page);$("clock").onclick=()=>send("clock");
  $("sample").onclick=()=>send("sample");$("refresh").onclick=refresh;
  await preset();binding();if(location.hash==="#lighting")switchTo("effect");await refresh();
}
init().catch(e=>message(e.message,true));


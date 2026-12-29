"use strict";
// Preview only. The editor's Apply handler is the sole writer.
const lights=(()=>{
  const swatches={
    Rose:"#ff4166",Coral:"#ff784e",Honey:"#ffb533",Lemon:"#fff36d",
    Lime:"#a1fa48",Jade:"#30e88a",Mint:"#65e8bd",Ice:"#49eeff",
    Sky:"#44acff",Royal:"#4764ff",Iris:"#9363ff",Orchid:"#d975ff",
    Candy:"#ff60cc",Blush:"#ffafbd",Ivory:"#ffe4c2",White:"#ffffff"
  };
  // A null color means the keyboard chooses its own colors.
  const animations=[
    ["Rainbow",16,null,3,"#ff5887 #ffc955 #4bf7ba #5f93ff #cb74ff"],
    ["Rain",5,"#48cbff",4,"#142c71 #48cbff"],
    ["Embers",4,"#ff784e",2,"#732947 #ff784e"],
    ["Ripple",15,"#d975ff",3,"#481c79 #dc8dff #481c79"],
    ["Breathe",7,"#65e8bd",2,"#185a60 #65e8bd"],
    ["Vortex",12,null,4,"#c56bff #ff66c4 #ffba59 #41e4ff"]
  ];
  const gradients=[
    ["Sunset","#ffae58 #ff526b #a857ff"],
    ["Aurora","#5348ff #16cdf9 #75ffc1"],
    ["Sakura","#ff5fb1 #ffbbd2 #f9e1fd"],
    ["Lagoon","#073074 #007dcc #00ffe6"],
    ["Neon","#00f5ff #7137fe #ff25ba"],
    ["WASD","#436bd8 #ff9054"]
  ];
  const presets=[...animations,...gradients];
  const reactive=[2,3,13,14,15];
  const tau=2*Math.PI;
  const wrap=x=>x-Math.floor(x);
  const wave=x=>.5+.5*Math.cos(tau*x);
  const clamp=x=>Math.max(0,Math.min(1,x));
  const hash=x=>wrap(Math.sin(x*123.13)*3761.7);
  const channels=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));
  const rainbow=t=>[0,2,1].map(n=>42+213*clamp(Math.abs(wrap(t+n/3)*6-3)-1));
  const solidMap=fn=>Object.fromEntries(keys.map(k=>[k.i,fn(k)]));
  const history=[];
  let raf=0,last=null,t=0,paused=matchMedia("(prefers-reduced-motion: reduce)").matches;
  let cells=[],origin=null,active="",drag=null;
  const animated=()=>mode()>1&&mode()<20;
  const fixedRainbow=()=>[6,8].includes(mode());
  function stop(){
    cancelAnimationFrame(raf);raf=0;last=null;drag=null;
  }
  function start(){
    cells=keys.map((k,j)=>({
      key:k,el:$("board").children[j],x:(k.x+k.w/2)/639,y:(k.y+k.h/2)/246,
      noise:hash(k.i),shade:""
    }));
    const n=mode();
    $("caption").textContent="Preview · "+(active||effects[n]);
    $("motion").hidden=!animated();
    $("instruction").textContent=reactive.includes(n)?"Click a key to trigger the effect.":n===20?
      "Drag to paint · Ctrl+Z to undo.":n===0?"Backlight off.":"Actual colors and timing may vary.";
    $("board").classList.toggle("paintable",n===20);
    refresh();
  }
  function render(){
    const n=mode(),multi=fixedRainbow()||$("random").checked;
    const color=channels($("color").value),gain=.2*Number($("bright").value);
    const backwards=[1,2].includes(+$("direction").value);
    const center=origin||cells[[44,24,57,71,38][Math.floor(t)%5]];
    const age=wrap(t);
    for(const cell of cells){
      const {key,el,x,y,noise}=cell;
      let shade;
      if(n===20)shade=colors[key.i];
      else{
        const dx=x-center.x,dy=(y-center.y)*.40;
        const radius=Math.hypot(x-.5,(y-.5)*.40),distance=Math.hypot(dx,dy);
        const u=backwards?1-x:x;
        const hit=key===center.key?(1-age)**2:0;
        let hue=x-.25*y,level=1;
        switch(n){
          case 0:level=0;break;
          case 2:level=.035+.965*hit;hue=noise;break;
          case 3:level=1-hit;break;
          case 4:level=.045+.955*wave(t*(1+noise)+noise*5)**8;hue=noise+t*.09;break;
          case 5:{
            const col=Math.floor(x*16);
            level=.045+.955*(1-wrap(t*1.4+hash(col)-y*.72))**4;
            hue=hash(col)+t*.09;break;
          }
          case 6:hue=noise+.4*t;level=.5+.5*wave(t+noise);break;
          case 7:level=.035+.965*wave(t);hue=t*.22;break;
          case 8:hue=t*.34;break;
          case 9:hue=radius*2-t;level=.075+.925*wave(hue)**2;break;
          case 10:hue=(backwards?1-y:y)*.85-t;level=.12+.88*wave(hue)**2;break;
          case 11:hue=u*2+t;level=.13+.87*wave(hue)**2;break;
          case 12:hue=Math.atan2((y-.5)*.40,x-.5)/tau+t;level=.22+.78*wave(hue*2);break;
          case 13:level=.03+.97*clamp(1-distance/(.03+age))*(1-age);hue=distance-age;break;
          case 14:level=.04+.96*Math.exp(-((Math.abs(dx)-age)**2)*120-Math.abs(dy)*22)*(1-age);hue=x-t;break;
          case 15:level=.05+.95*Math.exp(-((distance-age*.87)**2)*225)*(1-age*.8);hue=distance-age;break;
          case 16:hue=u+t*.58;level=multi?1:.18+.82*wave(hue);break;
          case 17:level=.085+.915*wave(t*2-radius*3)**3;hue=t*.35-radius;break;
          case 18:hue=u+y*.4+t;level=.12+.88*wave(hue)**2;break;
          case 19:level=.04+.96*Math.exp(-((x-wave(t))**2)*43);hue=t+x*.25;break;
        }
        shade=rgb(...(multi?rainbow(hue):color).map(v=>v*level*gain));
      }
      if(cell.shade!==shade){
        el.style.setProperty("--led",shade);
        cell.shade=shade;
      }
    }
  }
  function tick(now){
    if(last===null)last=now;
    if(now-last>=32){
      const old=t;
      t+=Math.min(100,now-last)*[0,.18,.3,.48,.71,1.05][+$("speed").value]/1000;
      if(Math.floor(t)!==Math.floor(old))origin=null;
      last=now;render();
    }
    raf=requestAnimationFrame(tick);
  }
  function refresh(){
    stop();
    $("brightVal").textContent=$("bright").value;
    $("speedVal").textContent=$("speed").value;
    $("motionPlay").textContent=paused?"Play":"Pause";
    $("hex").value=$("color").value.toUpperCase();
    $("hex").removeAttribute("aria-invalid");
    for(const b of $("palette").children)
      b.setAttribute("aria-pressed",b.dataset.color===$("color").value&&!($("random").checked&&mode()!==20));
    for(const b of document.querySelectorAll("#looks button"))
      b.setAttribute("aria-pressed",b.dataset.name===active);
    if(page!=="effect")return;
    render();
    if(animated()&&!paused)raf=requestAnimationFrame(tick);
  }
  function configure(name="",dir){
    const n=mode(),vertical=n===10;
    active=name;origin=null;t=0;
    $("tuning").hidden=n===20||!n;$("paint").hidden=n!==20;
    $("swatch").hidden=!n||fixedRainbow();
    $("colorTitle").textContent=n===20?"Brush color":"Color";
    $("randomLabel").hidden=fixedRainbow();
    $("speed").parentElement.hidden=n===1;
    $("dir").hidden=![10,11,16,18].includes(n);
    $("direction").replaceChildren();
    (vertical?["Down","Up"]:["Left","Right"]).forEach((s,i)=>option($("direction"),s,vertical?3-i:i));
    if(dir!==undefined)$("direction").value=dir;
    $("undoPaint").disabled=!history.length;
    message("");if(page==="effect")board();else refresh();
  }
  function remember(){
    history.push({...colors});if(history.length>30)history.shift();
    $("undoPaint").disabled=false;
  }
  function replace(next,name=""){
    remember();colors=next;$("mode").value=20;configure(name);
  }
  function undo(){
    if(mode()!==20||!history.length)return;
    colors=history.pop();configure();
  }
  function changed(){
    active="";message("");$("caption").textContent="Preview · "+effects[mode()];refresh();
  }
  function choose(value){
    $("color").value=value;
    if(mode()===20){refresh();return}
    $("random").checked=false;changed();
  }
  function select(preset){
    const [name,setting,color,speed]=preset;
    if(typeof setting==="number"){
      $("mode").value=setting;$("random").checked=!color;
      if(color)$("color").value=color;
      $("speed").value=speed;$("bright").value=5;
      paused=matchMedia("(prefers-reduced-motion: reduce)").matches;
      configure(name);
    }else{
      const stops=setting.split(" ").map(channels);
      replace(solidMap(k=>{
        if(name==="WASD")return ["W","A","S","D"].includes(k.label)?"#ff9054":"#436bd8";
        const x=(k.x+k.w/2)/639,y=(k.y+k.h/2)/246;
        const p=clamp(name==="Aurora"?x*.8+.2*wave(y*.5+x):name==="Sakura"?y*.55+x*.45:x)*2;
        const i=Math.min(1,Math.floor(p));
        return rgb(...stops[i].map((v,j)=>v+(stops[i+1][j]-v)*(p-i)));
      }),name);
    }
  }
  function paint(k){
    if(colors[k.i]===$("color").value)return;
    if(!drag?.saved){remember();if(drag)drag.saved=true}
    colors[k.i]=$("color").value;
    if(active){
      active="";$("caption").textContent="Preview · Per-key";
      for(const b of $("staticLooks").children)b.setAttribute("aria-pressed",false);
    }
    message("");render();
  }
  function attach(el,k){
    const n=mode();
    el.disabled=n!==20&&!reactive.includes(n);
    if(n===20){
      el.onpointerdown=e=>{
        if(e.button!==0)return;
        drag={id:e.pointerId,saved:false};
        if(el.hasPointerCapture(e.pointerId))el.releasePointerCapture(e.pointerId);
        paint(k);
      };
      el.onpointerenter=e=>{if(drag?.id===e.pointerId&&e.buttons===1)paint(k)};
      el.onclick=e=>{if(!e.detail)paint(k)};
    }else if(reactive.includes(n)){
      el.onclick=()=>{
        origin=cells.find(c=>c.key===k);t=0;refresh();
      };
    }
  }
  function init(){
    colors=solidMap(()=>"#65e8bd");
    for(const [name,hex] of Object.entries(swatches)){
      const b=document.createElement("button");
      b.title=name+" · "+hex.toUpperCase();b.setAttribute("aria-label",name);
      b.dataset.color=hex;b.style.backgroundColor=hex;
      b.onclick=()=>choose(hex);$("palette").append(b);
    }
    for(const p of presets){
      const b=document.createElement("button");
      b.id=p[0].toLowerCase();b.dataset.name=p[0];b.textContent=p[0];
      b.style.setProperty("--ramp","linear-gradient(105deg,"+p.at(-1).split(" ").join(",")+")");
      b.onclick=()=>select(p);
      $(animations.includes(p)?"animatedLooks":"staticLooks").append(b);
    }
    $("shuffle").onclick=()=>{
      const choices=presets.filter(p=>p[0]!==active);
      select(choices[Math.floor(Math.random()*choices.length)]);
    };
    $("mode").onchange=()=>configure();
    for(const id of ["bright","speed","random","direction"])$(id).oninput=changed;
    $("color").oninput=()=>choose($("color").value);
    $("hex").oninput=e=>{
      const value=e.target.value.trim().replace(/^#/,"");
      if(/^[0-9a-f]{6}$/i.test(value))choose("#"+value);
      else e.target.setAttribute("aria-invalid","true");
    };
    $("hex").onblur=()=>refresh();
    $("motionPlay").onclick=()=>{paused=!paused;refresh()};
    $("freeze").onclick=()=>replace(Object.fromEntries(cells.map(c=>[c.key.i,c.shade])));
    $("clear").onclick=()=>replace(solidMap(()=>"#000000"));
    $("fill").onclick=()=>replace(solidMap(()=>$("color").value));
    $("undoPaint").onclick=undo;
    for(const event of ["pointerup","pointercancel","blur"])window.addEventListener(event,()=>drag=null);
    document.addEventListener("keydown",e=>{
      if(page==="effect"&&mode()===20&&!busy&&(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="z"&&
         !e.shiftKey&&!e.target.matches("input,select,textarea")){
        e.preventDefault();undo();
      }
    });
    select(animations[0]);
  }
  return {init,attach,start,stop,replace};
})();

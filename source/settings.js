"use strict";
const preferences=(()=>{
  const modes=["Fn translation disabled","Media keys first","F1–F12 first","Automatic"];
  async function refresh(){
    $("linuxKeys").hidden=true;
    try{
      const r=await fetch("/fnmode");
      const {platform,value}=await r.json();
      if(Number.isInteger(value)&&modes[value]){
        $("osInfo").textContent="Linux hid_apple · "+modes[value]+". If F1 adjusts brightness, choose F1–F12 first below.";
        $("fnMode").value=value;
        $("linuxKeys").hidden=false;
      }else if(platform==="darwin"){
        $("osInfo").textContent="In macOS, open System Settings → Keyboard → Keyboard Shortcuts → Function Keys and enable standard function keys.";
      }else if(platform==="win32"){
        $("osInfo").textContent="Windows · If Fn is latched, tap it once. For normal F1–F12 use Hold Fn. Check the keyboard’s Windows mode and any custom Base assignments if F1 still changes brightness.";
      }else{
        $("osInfo").textContent="No wired MK3075 using hid_apple was detected. Connect the keyboard in wired mode and reopen Settings. Check your desktop shortcuts if F1 still changes brightness.";
      }
    }catch{$("osInfo").textContent="Restart the local helper to check function key priority."}
  }
  async function applyOS(){
    const value=+$("fnMode").value;
    if(busy||!confirm("Change all hid_apple keyboards to “"+modes[value]+"” until the driver reloads? This changes only the Linux driver."))return;
    lock(true);
    try{
      const r=await fetch("/fnmode",{method:"POST",headers:{"X-Session":document.querySelector('meta[name="session"]').content},body:JSON.stringify(value)});
      const result=await r.json();
      if(!r.ok)throw Error(result.error||"Driver change failed.");
      await refresh();message("Linux priority updated. Click the test area and press F1.");
    }catch(e){message(e.message,true)}
    finally{lock(false)}
  }
  function confirmWrite(){
    const data={toggle:+$("toggleFn").checked,sleep:$("sleepLight").selectedIndex,response:+$("responseTime").value,
      game:+$("game").checked,tab:+$("noTab").checked,f4:+$("noF4").checked,win:+$("noWin").checked};
    const disabled=["noTab","noF4","noWin"].filter(id=>$(id).checked).map(id=>$(id).parentElement.textContent.trim());
    const game=data.game?"on"+(disabled.length?" (disable "+disabled.join(", ")+")":""):"off";
    return confirm("Replace profile 1 settings?\n\nFn behavior — "+(data.toggle?"Toggle":"Hold")+
      "\nGame mode — "+game+"\nBacklight sleep — "+$("sleepLight").value+
      "\nKey response — "+data.response+"\n\nThis experimental command cannot read back your old settings. Linux priority is managed separately.")?data:null;
  }
  function inline(el,line){
    const parts=line.split(/(\x60[^\x60]+\x60|\*\*[^*]+\*\*|\[[^\]]+\]\([^)]+\))/g);
    for(const part of parts){
      const link=part.match(/^\[([^\]]+)\]\(([^)]+)\)$/);
      if(link){
        const a=document.createElement("a");
        a.textContent=link[1];
        if(link[2].startsWith("https://")){a.href=link[2];a.target="_blank";a.rel="noopener noreferrer"}
        else if(["README.md","AUTOMATION.md"].includes(link[2])){
          a.href="#";a.onclick=e=>{e.preventDefault();openDoc(link[2])};
        }
        el.append(a);
      }else if(part.charCodeAt(0)===96||part.startsWith("**")){
        const n=part.startsWith("**")?2:1,b=document.createElement(n===2?"strong":"code");
        b.textContent=part.slice(n,-n);el.append(b);
      }else el.append(part);
    }
  }
  async function openDoc(name){
    const manual=$("manual");
    if(!$("docs").open)$("docs").showModal();
    manual.textContent="Loading…";
    manual.dataset.doc=name;
    try{
      const response=await fetch("/"+name);
      if(!response.ok)throw Error("Could not open the guide.");
      const source=await response.text();
      if(manual.dataset.doc!==name)return;
      manual.replaceChildren();
      let pre=null,table=null;
      for(const line of source.split(/\r?\n/)){
        if(line.startsWith("\x60\x60\x60")){
          if(pre)pre=null;
          else{pre=document.createElement("pre");manual.append(pre)}
          continue;
        }
        if(pre){pre.append(line+"\n");continue}
        if(line.startsWith("|")){
          if(!table){table=document.createElement("table");manual.append(table)}
          if(!line.startsWith("| ---")){
            const row=table.insertRow();
            for(const text of line.slice(1,-1).split("|"))inline(row.insertCell(),text.trim());
          }
          continue;
        }
        table=null;
        if(!line)continue;
        const h=line.match(/^(#{1,3}) /),el=document.createElement(h?"h"+h[1].length:"p");
        inline(el,h?line.slice(h[0].length):line.replace(/^- /,"• "));
        manual.append(el);
      }
      manual.scrollTop=0;
    }catch(e){manual.textContent=e.message}
  }
  function init(){
    $("game").onchange=()=>$("gameKeys").hidden=!$("game").checked;
    $("osApply").onclick=applyOS;
    $("testFn").onfocus=()=>$("testFn").textContent="Listening for function keys…";
    $("testFn").onkeydown=e=>{
      if(!/^(F([1-9]|1[0-2])|Brightness(Down|Up)|AudioVolume(Down|Up|Mute)|Media(PlayPause|TrackNext|TrackPrevious))$/.test(e.key))return;
      e.preventDefault();$("testFn").textContent="Received "+e.key;
    };
    document.querySelectorAll("[data-doc]").forEach(b=>b.onclick=()=>openDoc(b.dataset.doc));
    $("closeDocs").onclick=()=>$("docs").close();
  }
  return {init,refresh,confirmWrite};
})();

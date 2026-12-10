"""DREZZ CYBER DASHBOARD - Local Server Chat UI."""

CHAT_HTML = r"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#080d12">
<title>DREZZ // LOCAL NETWORK</title>
<style>
:root {
 --bg:#080d12;
 --panel:#0e171f;
 --panel2:#111e28;
 --line:#203440;
 --green:#00ffa3;
 --cyan:#00d9ff;
 --text:#d9e8ed;
 --muted:#78909c;
 --red:#ff5263;
 --yellow:#ffc857;
}
*{box-sizing:border-box}
html,body{margin:0;width:100%;height:100%;overflow:hidden}
body{
 background:var(--bg);color:var(--text);
 font-family:monospace,Consolas,Arial;
 font-size:14px;
}
button,input{font:inherit}
button{cursor:pointer}
#app{
 height:var(--app-height,100vh);
 display:flex;flex-direction:column;
 max-width:1200px;margin:auto;
}
.topbar{
 flex:none;display:flex;align-items:center;
 justify-content:space-between;gap:10px;
 padding:12px 14px;background:#0b131b;
 border-bottom:1px solid var(--line);
}
.brand{font-weight:bold;color:var(--green);font-size:17px}
.brand small{display:block;color:var(--muted);font-size:10px;margin-top:4px}
.status{font-size:11px;color:var(--green)}
.dot{
 display:inline-block;width:7px;height:7px;
 background:var(--green);border-radius:50%;
 margin-right:5px;box-shadow:0 0 8px var(--green)
}
.nav{
 display:flex;gap:5px;padding:8px;
 overflow-x:auto;background:#0b131b;
 border-bottom:1px solid var(--line);
}
.nav button{
 flex:none;padding:9px 12px;color:var(--muted);
 background:transparent;border:1px solid transparent;
 border-radius:5px;font-size:12px;
}
.nav button.active{
 color:var(--green);border-color:#17634b;
 background:#10251f;
}
.content{flex:1;min-height:0;overflow-y:auto;padding:12px}
.page{display:none}
.page.active{display:block}
.grid{
 display:grid;grid-template-columns:repeat(2,minmax(0,1fr));
 gap:9px;
}
.panel{
 min-width:0;background:var(--panel);
 border:1px solid var(--line);border-radius:7px;
 padding:12px;margin-bottom:10px;
}
.panel-title{
 color:var(--cyan);font-size:11px;
 letter-spacing:1px;margin-bottom:12px;
}
.metric{min-height:92px}
.metric .value{
 color:var(--green);font-size:22px;
 font-weight:bold;overflow-wrap:anywhere;
}
.metric .label{
 color:var(--muted);font-size:10px;
 margin-top:7px;text-transform:uppercase;
}
.metric .small{
 color:var(--muted);font-size:10px;margin-top:5px;
}
.bar{
 height:6px;background:#1b2a34;
 border-radius:8px;margin-top:10px;overflow:hidden;
}
.bar span{
 display:block;height:100%;width:0%;
 background:var(--green);
}
.info-line{
 display:flex;justify-content:space-between;
 gap:12px;padding:8px 0;
 border-bottom:1px solid #1b2a34;
 font-size:12px;
}
.info-line:last-child{border:0}
.info-line span:first-child{color:var(--muted)}
.info-line span:last-child{
 color:var(--green);text-align:right;overflow-wrap:anywhere;
}
.action{
 border:1px solid #17634b;background:#10251f;
 color:var(--green);padding:9px 12px;
 border-radius:5px;font-size:12px;
}
.action:disabled{opacity:.4}
.action.secondary{
 color:var(--cyan);border-color:#15546a;background:#10202a;
}
.action.danger{
 color:var(--red);border-color:#63303a;background:#29151a;
}
.actions{display:flex;flex-wrap:wrap;gap:7px}
#terminal{
 height:270px;overflow-y:auto;background:#050a0e;
 border:1px solid #1b3039;padding:10px;
 font-size:11px;line-height:1.7;
}
.log{overflow-wrap:anywhere}
.log .time{color:#607985}
.log .event{color:var(--green)}
.log .detail{color:#c3d4da}
#onlineList{display:flex;flex-direction:column;gap:7px}
.user{
 padding:9px;background:#101d25;
 border:1px solid var(--line);border-radius:5px;
 display:flex;justify-content:space-between;gap:8px;
}
.user b{color:var(--green);overflow-wrap:anywhere}
.user small{color:var(--muted)}
.qr-wrap{
 display:flex;flex-direction:column;align-items:center;
 gap:12px;padding:14px;
}
#qr{
 width:210px;height:210px;max-width:100%;
 background:white;border:8px solid white;
 border-radius:5px;object-fit:contain;
}
.url{
 width:100%;padding:10px;background:#080e13;
 border:1px solid var(--line);color:var(--cyan);
 overflow-wrap:anywhere;text-align:center;
}
#joinPage{
 position:fixed;inset:0;z-index:10;
 background:var(--bg);display:flex;
 align-items:center;justify-content:center;padding:22px;
}
#joinPage.hidden{display:none}
.join-box{
 width:100%;max-width:400px;
 padding:22px;background:var(--panel);
 border:1px solid var(--line);border-radius:8px;
}
.join-box h1{color:var(--green);font-size:20px}
.join-box p{color:var(--muted);font-size:12px;line-height:1.6}
.field{
 width:100%;padding:12px;background:#080e13;
 border:1px solid var(--line);color:var(--text);
 border-radius:5px;outline:none;
}
.field:focus{border-color:var(--green)}
#joinError{color:var(--red);font-size:11px;margin-top:9px}
#chatMessages{
 height:calc(var(--app-height,100vh) - 235px);
 min-height:160px;overflow-y:auto;
 background:#080e13;border:1px solid var(--line);
 padding:10px;border-radius:5px;
}
.message{
 margin:7px 0;max-width:90%;
 padding:9px 10px;background:#12212b;
 border:1px solid #203744;border-radius:5px;
 overflow-wrap:anywhere;
}
.message.mine{
 margin-left:auto;background:#10251f;
 border-color:#17634b;
}
.message .meta{font-size:10px;color:var(--cyan);margin-bottom:5px}
.message .body{white-space:pre-wrap;line-height:1.5}
.message a{display:block;color:var(--green);margin-top:7px}
.chat-form{
 display:flex;gap:7px;margin-top:9px;
}
.chat-form input{flex:1;min-width:0}
#uploadStatus{color:var(--muted);font-size:10px;margin-top:7px}
.empty{color:var(--muted);font-size:12px;padding:10px}
.footer{
 flex:none;padding:7px;text-align:center;
 color:#50636d;font-size:9px;
 border-top:1px solid var(--line);
}
@media(min-width:700px){
 .grid{grid-template-columns:repeat(4,minmax(0,1fr))}
 .content{padding:18px}
}
@media(max-height:430px){
 .topbar{padding:6px 10px}
 .nav{padding:4px}
 .content{padding:7px}
}
</style>
</head>
<body>
<div id="app">
 <header class="topbar">
  <div class="brand">
   DREZZ<span style="color:var(--cyan)"> //</span> NETWORK
   <small>LOCAL SERVER CONTROL PANEL</small>
  </div>
  <div class="status"><span class="dot"></span><span id="connection">CONNECTING</span></div>
 </header>

 <nav class="nav">
  <button class="active" data-page="dashboard">OVERVIEW</button>
  <button data-page="chat">CHAT</button>
  <button data-page="terminal">TERMINAL</button>
  <button data-page="users">USERS</button>
  <button data-page="network">NETWORK / QR</button>
 </nav>

 <main class="content">
  <section id="dashboard" class="page active">
   <div class="panel">
    <div class="panel-title">SYSTEM OVERVIEW</div>
    <div class="grid">
     <div class="panel metric">
      <div class="value" id="uptime">--</div>
      <div class="label">SERVER UPTIME</div>
     </div>
     <div class="panel metric">
      <div class="value" id="online">0</div>
      <div class="label">ONLINE CLIENTS</div>
     </div>
     <div class="panel metric">
      <div class="value" id="messages">0</div>
      <div class="label">TOTAL MESSAGES</div>
     </div>
     <div class="panel metric">
      <div class="value" id="files">0</div>
      <div class="label">TOTAL FILES</div>
     </div>
    </div>
   </div>

   <div class="panel">
    <div class="panel-title">STORAGE MONITOR</div>
    <div class="info-line"><span>Storage used</span><span id="storageUsed">--</span></div>
    <div class="info-line"><span>Storage free</span><span id="storageFree">--</span></div>
    <div class="info-line"><span>Database size</span><span id="databaseSize">--</span></div>
    <div class="info-line"><span>Uploaded files</span><span id="fileSize">--</span></div>
    <div class="bar"><span id="storageBar"></span></div>
    <div class="small" id="storagePercent">--</div>
   </div>

   <div class="panel">
    <div class="panel-title">SERVER INFORMATION</div>
    <div class="info-line"><span>Application</span><span>DREZZ LOCAL SERVER</span></div>
    <div class="info-line"><span>Status</span><span id="serverState">ONLINE</span></div>
    <div class="info-line"><span>Address</span><span id="serverAddress">--</span></div>
    <div class="info-line"><span>Port</span><span id="serverPort">8080</span></div>
   </div>

   <div class="panel">
    <div class="panel-title">QUICK ACTIONS</div>
    <div class="actions">
     <button class="action" id="refreshBtn">REFRESH DATA</button>
     <button class="action secondary" id="copyBtn">COPY SERVER LINK</button>
     <button class="action secondary" data-go="network">SHOW QR</button>
    </div>
   </div>
  </section>

  <section id="chat" class="page">
   <div class="panel">
    <div class="panel-title">LOCAL NETWORK CHAT</div>
    <div class="info-line"><span>Identity</span><span id="identity">Not joined</span></div>
    <div class="info-line"><span>Connection</span><span id="chatState">DISCONNECTED</span></div>
   </div>
   <div id="chatMessages"><div class="empty">Belum ada pesan.</div></div>
   <div class="chat-form">
    <input id="messageInput" class="field" maxlength="2000" placeholder="Ketik pesan...">
    <button class="action" id="sendBtn">SEND</button>
   </div>
   <div class="actions" style="margin-top:8px">
    <button class="action secondary" id="attachBtn">UPLOAD FILE</button>
    <button class="action secondary" id="olderBtn">LOAD OLDER</button>
    <button class="action danger" id="leaveBtn">CHANGE USER</button>
   </div>
   <input type="file" id="fileInput" hidden>
   <div id="uploadStatus"></div>
  </section>

  <section id="terminal" class="page">
   <div class="panel">
    <div class="panel-title">SERVER EVENT MONITOR</div>
    <div class="actions">
     <button class="action" id="terminalRefresh">REFRESH LOGS</button>
     <button class="action secondary" id="clearTerminal">CLEAR VIEW</button>
    </div>
   </div>
   <div id="terminal"><div class="empty">Waiting for server events...</div></div>
  </section>

  <section id="users" class="page">
   <div class="panel">
    <div class="panel-title">CONNECTED CLIENTS</div>
    <div class="info-line"><span>Active connections</span><span id="userCount">0</span></div>
    <div id="onlineList"><div class="empty">No users online.</div></div>
   </div>
  </section>

  <section id="network" class="page">
   <div class="panel">
    <div class="panel-title">NETWORK ACCESS</div>
    <div class="qr-wrap">
     <img id="qr" alt="QR code server">
     <div class="url" id="joinUrl">Loading server URL...</div>
     <div class="actions">
      <button class="action" id="networkCopy">COPY LINK</button>
      <button class="action secondary" id="openLink">OPEN LINK</button>
     </div>
     <div class="small">Scan QR menggunakan kamera perangkat lain pada jaringan yang sama.</div>
    </div>
   </div>
   <div class="panel">
    <div class="panel-title">NETWORK DETAILS</div>
    <div class="info-line"><span>Protocol</span><span>HTTP / WebSocket</span></div>
    <div class="info-line"><span>WebSocket</span><span>/ws</span></div>
    <div class="info-line"><span>Access mode</span><span>LOCAL NETWORK</span></div>
   </div>
  </section>
 </main>

 <footer class="footer">DREZZ LOCAL SERVER-CHAT // SYSTEM MONITOR</footer>
</div>

<div id="joinPage">
 <div class="join-box">
  <h1>DREZZ // AUTHENTICATION</h1>
  <p>Masukkan username untuk bergabung ke jaringan chat lokal.</p>
  <input id="username" class="field" maxlength="24" autocomplete="off" placeholder="USERNAME">
  <button class="action" id="joinBtn" style="width:100%;margin-top:10px">CONNECT TO SERVER</button>
  <div id="joinError"></div>
 </div>
</div>

<script>
(function(){
 const $=id=>document.getElementById(id);
 let ws=null,username="",joined=false,leaving=false;
 let retryTimer=null,retries=0,lastId=0,oldestId=0;
 let hasMore=false,loadingOlder=false,seen={};
 let serverUrl=location.origin;

 function height(){
  const h=window.visualViewport?window.visualViewport.height:window.innerHeight;
  document.documentElement.style.setProperty("--app-height",h+"px");
 }
 height();
 window.addEventListener("resize",height);
 if(window.visualViewport)window.visualViewport.addEventListener("resize",height);

 function showPage(name){
  document.querySelectorAll(".page").forEach(p=>p.classList.toggle("active",p.id===name));
  document.querySelectorAll(".nav button").forEach(b=>b.classList.toggle("active",b.dataset.page===name));
  if(name==="terminal")loadTerminal();
  if(name==="users")refreshDashboard();
 }
 document.querySelectorAll(".nav button").forEach(b=>{
  b.addEventListener("click",()=>showPage(b.dataset.page));
 });
 document.querySelectorAll("[data-go]").forEach(b=>{
  b.addEventListener("click",()=>showPage(b.dataset.go));
 });

 function setConnection(value){
  $("connection").textContent=value;
  $("chatState").textContent=value;
 }
 function send(obj){
  if(ws&&ws.readyState===WebSocket.OPEN){
   ws.send(JSON.stringify(obj));return true;
  }
  return false;
 }
 function formatBytes(n){
  n=Number(n)||0;
  if(n<1024)return n+" B";
  if(n<1048576)return (n/1024).toFixed(1)+" KB";
  if(n<1073741824)return (n/1048576).toFixed(1)+" MB";
  return (n/1073741824).toFixed(2)+" GB";
 }
 function duration(sec){
  sec=Math.max(0,Number(sec)||0);
  const d=Math.floor(sec/86400);
  const h=Math.floor(sec%86400/3600);
  const m=Math.floor(sec%3600/60);
  const s=Math.floor(sec%60);
  return (d?d+"d ":"")+(h? h+"h ":"")+(m?m+"m ":"")+s+"s";
 }
 function time(ts){
  return new Date((Number(ts)||Date.now()/1000)*1000).toLocaleTimeString();
 }
 function safeText(el,value){
  el.textContent=value==null?"--":String(value);
 }
 function copyUrl(){
  const value=serverUrl;
  if(navigator.clipboard&&window.isSecureContext){
   navigator.clipboard.writeText(value).then(()=>alert("Link tersalin")).catch(()=>fallbackCopy(value));
  }else fallbackCopy(value);
 }
 function fallbackCopy(value){
  const input=document.createElement("textarea");
  input.value=value;document.body.appendChild(input);
  input.select();
  try{document.execCommand("copy");alert("Link tersalin");}
  catch(e){alert("Salin link: "+value);}
  input.remove();
 }
 $("copyBtn").onclick=copyUrl;
 $("networkCopy").onclick=copyUrl;
 $("openLink").onclick=()=>window.open(serverUrl,"_blank");

 function refreshDashboard(){
  fetch("/api/dashboard").then(r=>{
   if(!r.ok)throw Error("Dashboard unavailable");
   return r.json();
  }).then(d=>{
   const s=d.server||{},db=d.database||{},st=d.storage||{};
   const clients=d.clients||{};
   const storage=st.used||{};
   const free=st.free||{};
   const total=st.total||{};
   safeText($("uptime"),duration(s.uptime_seconds));
   safeText($("online"),clients.online||0);
   safeText($("messages"),db.messages||0);
   safeText($("files"),db.files||0);
   safeText($("storageUsed"),storage.text||"--");
   safeText($("storageFree"),free.text||"--");
   safeText($("databaseSize"),formatBytes(db.database_bytes));
   safeText($("fileSize"),formatBytes(db.file_bytes));
   safeText($("storagePercent"),(st.used_percent||0)+"% used");
   $("storageBar").style.width=Math.min(100,Number(st.used_percent)||0)+"%";
   safeText($("serverState"),s.status||"ONLINE");
   safeText($("serverAddress"),d.network&&d.network.join_url||location.host);
   safeText($("serverPort"),s.port||location.port||"80");
   safeText($("userCount"),clients.online||0);
   renderUsers(clients.users||[]);
   if(d.network&&d.network.join_url){
    serverUrl=d.network.join_url;
    safeText($("joinUrl"),serverUrl);
    makeQR(serverUrl);
   }
  }).catch(()=>{
   setConnection("SERVER API ERROR");
  });
 }
 function renderUsers(users){
  const box=$("onlineList");box.textContent="";
  if(!users.length){
   box.innerHTML='<div class="empty">No users online.</div>';return;
  }
  users.forEach(u=>{
   const item=document.createElement("div");item.className="user";
   const left=document.createElement("b");left.textContent=u.username||"Unknown";
   const right=document.createElement("small");
   right.textContent=(u.address||"") +" · "+duration(u.uptime);
   item.append(left,right);box.appendChild(item);
  });
 }
 function makeQR(url){
  // QR image service fallback; the chat itself does not depend on this image.
  const image=$("qr");
  image.src="https://api.qrserver.com/v1/create-qr-code/?size=210x210&data="+encodeURIComponent(url);
  image.onerror=()=>{image.removeAttribute("src");};
 }
 $("refreshBtn").onclick=refreshDashboard;
 $("terminalRefresh").onclick=loadTerminal;
 $("clearTerminal").onclick=()=>{$("terminal").textContent="";};

 function loadTerminal(){
  fetch("/api/terminal").then(r=>r.json()).then(d=>{
   const box=$("terminal");box.textContent="";
   (d.logs||[]).forEach(entry=>{
    const line=document.createElement("div");line.className="log";
    const t=document.createElement("span");t.className="time";t.textContent="["+entry.time+"] ";
    const e=document.createElement("span");e.className="event";e.textContent=entry.event+" ";
    const detail=document.createElement("span");detail.className="detail";detail.textContent=entry.detail;
    line.append(t,e,detail);box.appendChild(line);
   });
   if(!box.childNodes.length)box.textContent="No events recorded.";
  }).catch(()=>{$("terminal").textContent="Unable to load terminal logs.";});
 }

 function connect(){
  clearTimeout(retryTimer);
  if(ws){try{ws.onclose=null;ws.close();}catch(e){}}
  setConnection("CONNECTING");
  const proto=location.protocol==="https:"?"wss://":"ws://";
  const socket=new WebSocket(proto+location.host+"/ws");
  ws=socket;
  socket.onopen=()=>{
   retries=0;
   socket.send(JSON.stringify({type:"join",username:username,last_id:lastId}));
  };
  socket.onmessage=e=>{
   let d;try{d=JSON.parse(e.data);}catch(err){return;}
   handle(d);
  };
  socket.onclose=()=>{
   if(ws!==socket)return;
   joined=false;
   if(leaving)return;
   setConnection("RECONNECTING");
   retries++;
   retryTimer=setTimeout(connect,Math.min(1000*Math.pow(1.6,retries),10000));
  };
  socket.onerror=()=>{};
 }
 function handle(d){
  if(d.type==="joined"){
   joined=true;username=d.username;
   try{localStorage.setItem("drezz_username",username);}catch(e){}
   $("identity").textContent=username;
   $("joinPage").classList.add("hidden");
   setConnection("CONNECTED");
   loadHistory();
   refreshDashboard();
  }else if(d.type==="history"){
   if(d.mode==="latest")resetMessages();
   addMessages(d.messages||[]);
   if(d.mode==="latest")hasMore=!!d.has_more;
  }else if(d.type==="message"){
   addMessages([d.message]);
  }else if(d.type==="file"){
   addFile(d.file);
  }else if(d.type==="system"){
   addSystem(d.username+" "+(d.event==="user_join"?"joined":"left"));
   refreshDashboard();
  }else if(d.type==="error"){
   if(d.code==="username_taken"||d.code==="ip_account_limit"){
    $("joinError").textContent=d.message||"Tidak bisa masuk.";
    leaving=true;
    try{ws.close();}catch(e){}
   }else{
    $("joinError").textContent=d.message||"Connection error";
   }
  }
 }
 function resetMessages(){
  $("chatMessages").textContent="";
  seen={};lastId=0;oldestId=0;
 }
 function addSystem(text){
  const item=document.createElement("div");item.className="empty";
  item.textContent="[SYSTEM] "+text;
  $("chatMessages").appendChild(item);
 }
 function addMessages(messages){
  const box=$("chatMessages");
  const stick=box.scrollHeight-box.scrollTop-box.clientHeight<100;
  messages.sort((a,b)=>a.id-b.id).forEach(m=>{
   if(!m||seen["m"+m.id])return;
   seen["m"+m.id]=true;
   const item=document.createElement("div");
   item.className="message"+(m.sender.toLowerCase()===username.toLowerCase()?" mine":"");
   const meta=document.createElement("div");meta.className="meta";
   meta.textContent=m.sender+" · "+time(m.ts);
   const body=document.createElement("div");body.className="body";
   body.textContent=m.text;
   item.append(meta,body);box.appendChild(item);
   lastId=Math.max(lastId,Number(m.id)||0);
   if(!oldestId||m.id<oldestId)oldestId=m.id;
  });
  if(stick)box.scrollTop=box.scrollHeight;
 }
 function addFile(f){
  if(!f||!f.id||seen["f"+f.id])return;
  seen["f"+f.id]=true;
  const item=document.createElement("div");item.className="message";
  const meta=document.createElement("div");meta.className="meta";
  meta.textContent=(f.sender||"Unknown")+" · "+time(f.uploaded_at);
  const body=document.createElement("div");body.className="body";
  body.textContent="FILE // "+f.name+" ("+formatBytes(f.size)+")";
  const link=document.createElement("a");
  link.href="/api/files/"+encodeURIComponent(f.id);
  link.textContent="DOWNLOAD FILE";
  link.setAttribute("download",f.name);
  item.append(meta,body,link);$("chatMessages").appendChild(item);
 }
 function loadHistory(){
  fetch("/api/history?limit=50").then(r=>r.json()).then(d=>{
   resetMessages();addMessages(d.messages||[]);hasMore=!!d.has_more;
   loadFiles();
  }).catch(()=>{});
 }
 function loadFiles(){
  fetch("/api/files?limit=100").then(r=>r.json()).then(d=>{
   (d.files||[]).forEach(addFile);
  }).catch(()=>{});
 }
 $("olderBtn").onclick=()=>{
  if(loadingOlder||!oldestId)return;
  loadingOlder=true;
  fetch("/api/history?limit=50&before="+oldestId)
   .then(r=>r.json()).then(d=>{
    const box=$("chatMessages"),oldHeight=box.scrollHeight;
    const fragment=document.createDocumentFragment();
    (d.messages||[]).forEach(m=>{
     if(seen["m"+m.id])return;
     seen["m"+m.id]=true;
     const item=document.createElement("div");item.className="message";
     const meta=document.createElement("div");meta.className="meta";
     meta.textContent=m.sender+" · "+time(m.ts);
     const body=document.createElement("div");body.className="body";body.textContent=m.text;
     item.append(meta,body);fragment.appendChild(item);
     oldestId=Math.min(oldestId,m.id);
    });
    box.insertBefore(fragment,box.firstChild);
    box.scrollTop+=box.scrollHeight-oldHeight;
    hasMore=!!d.has_more;
   }).catch(()=>{}).then(()=>{loadingOlder=false;});
 };
 $("sendBtn").onclick=sendMessage;
 $("messageInput").addEventListener("keydown",e=>{
  if(e.key==="Enter"){e.preventDefault();sendMessage();}
 });
 function sendMessage(){
  const input=$("messageInput"),text=input.value.trim();
  if(!text)return;
  if(send({type:"message",text}))input.value="";
 }
 $("attachBtn").onclick=()=>$("fileInput").click();
 $("fileInput").onchange=()=>{
  const file=$("fileInput").files[0];
  if(!file)return;
  const data=new FormData();data.append("file",file);data.append("sender",username);
  $("uploadStatus").textContent="Uploading "+file.name;
  $("attachBtn").disabled=true;
  fetch("/api/files",{method:"POST",body:data})
   .then(r=>r.json().then(d=>{if(!r.ok)throw Error(d.error||"Upload failed");return d;}))
   .then(d=>{addFile(d.file);$("uploadStatus").textContent="Upload complete";})
   .catch(e=>{$("uploadStatus").textContent=e.message;})
   .then(()=>{$("attachBtn").disabled=false;$("fileInput").value="";});
 };
 $("joinBtn").onclick=join;
 $("username").addEventListener("keydown",e=>{if(e.key==="Enter")join();});
 function join(){
  const name=$("username").value.trim().replace(/\s+/g," ");
  if(name.length<2||name.length>24){
   $("joinError").textContent="Username harus 2-24 karakter.";return;
  }
  $("joinError").textContent="";
  username=name;leaving=false;connect();
 }
 $("leaveBtn").onclick=()=>{
  leaving=true;joined=false;clearTimeout(retryTimer);
  if(ws){try{ws.close();}catch(e){}ws=null;}
  try{localStorage.removeItem("drezz_username");}catch(e){}
  $("joinPage").classList.remove("hidden");
  $("username").value="";
  $("joinError").textContent="";
 };
 try{
  const saved=localStorage.getItem("drezz_username");
  if(saved){username=saved;$("username").value=saved;connect();}
 }catch(e){}
 refreshDashboard();
 setInterval(refreshDashboard,5000);
 setInterval(()=>{if($("terminal").classList.contains("active"))loadTerminal();},8000);
})();
</script>
</body>
</html>
"""

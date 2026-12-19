
"""DREZZ LOCAL CHAT - Private browser interface."""

CHAT_HTML = r"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#101a22">
<title>Drezz Local Chat</title>
<style>
:root{
 --bg:#101a22;
 --panel:#17232d;
 --panel2:#202e38;
 --line:#293b46;
 --green:#00c987;
 --text:#e8f1f5;
 --muted:#91a4ae;
 --blue:#183d4b;
 --red:#ff6877;
}
*{box-sizing:border-box}
html,body{margin:0;width:100%;height:100%;overflow:hidden}
body{background:var(--bg);color:var(--text);font:14px Arial,sans-serif}
button,input{font:inherit}
button{cursor:pointer}
#app{
 height:var(--app-height,100vh);min-height:0;
 display:flex;flex-direction:column;
 max-width:1100px;margin:auto
}
header{
 height:58px;flex:none;
 display:flex;align-items:center;
 justify-content:space-between;
 padding:0 16px;background:var(--panel);
 border-bottom:1px solid var(--line)
}
.brand{font-size:19px;font-weight:bold;color:var(--green)}
.brand small{
 display:block;color:var(--muted);
 font-size:10px;font-weight:normal;margin-top:3px
}
.status{font-size:11px;color:var(--green)}
.layout{display:flex;flex:1;min-height:0}
.sidebar{
 width:320px;flex:none;
 border-right:1px solid var(--line);
 display:flex;flex-direction:column;min-height:0
}
.side-head{padding:16px;border-bottom:1px solid var(--line)}
.global-pin{margin:10px 12px 4px;padding:12px;border:1px solid #087a5b;border-radius:10px;background:#10382f;color:var(--text);display:flex;align-items:center;gap:10px;text-align:left;width:calc(100% - 24px)}
.global-pin.active{background:#075c48;border-color:var(--green)}
.global-pin .pin-icon{font-size:20px;color:var(--green)}
.global-pin small{display:block;color:#a6c9bf;font-size:11px;margin-top:3px}
.side-head h2{font-size:16px;margin:0 0 12px}
.search{
 width:100%;padding:11px;
 border:1px solid var(--line);border-radius:8px;
 background:var(--bg);color:var(--text)
}
.user-list{overflow-y:auto;flex:1}
.user{
 width:100%;display:flex;align-items:center;gap:11px;
 padding:13px 14px;border:0;
 border-bottom:1px solid #24343e;
 background:transparent;color:var(--text);text-align:left
}
.user.active{background:var(--blue)}
.avatar{
 width:42px;height:42px;border-radius:50%;
 background:#244b50;color:#7fffd0;
 display:flex;align-items:center;
 justify-content:center;font-weight:bold;flex:none
}
.user-info{min-width:0;flex:1}
.user-name{
 font-weight:bold;overflow:hidden;
 text-overflow:ellipsis;white-space:nowrap
}
.user-last{font-size:11px;color:var(--muted);margin-top:5px}
.online,.offline{
 width:8px;height:8px;border-radius:50%;
 background:var(--green);flex:none
}
.offline{background:#63737b}
.chat{flex:1;min-width:0;display:flex;flex-direction:column}
.chat-head{
 height:66px;flex:none;
 display:flex;align-items:center;gap:11px;
 padding:0 16px;border-bottom:1px solid var(--line);
 background:var(--panel)
}
.chat-title{font-weight:bold}
.chat-sub{font-size:11px;color:var(--muted);margin-top:4px}
#backBtn{
 display:none;border:0;background:transparent;
 color:var(--green);font-size:22px
}
.messages{
 flex:1;min-height:0;overflow-y:auto;
 padding:18px;background-color:var(--bg);
 background-image:radial-gradient(#253640 .6px,transparent .6px);
 background-size:18px 18px;overscroll-behavior:contain
}
.empty{
 height:100%;display:flex;align-items:center;
 justify-content:center;text-align:center;
 color:var(--muted);padding:25px;line-height:1.7
}
.bubble{
 width:fit-content;max-width:82%;
 padding:10px 12px;margin:7px 0;
 background:var(--panel2);
 border-radius:11px 11px 11px 3px;
 overflow-wrap:anywhere;white-space:pre-wrap;line-height:1.5
}
.bubble.mine{
 margin-left:auto;background:#075c48;
 border-radius:11px 11px 3px 11px
}
.meta{
 font-size:10px;color:#b1c5cc;
 margin-top:5px;text-align:right
}
.bubble a{display:block;color:#8fffd2;margin-top:8px}
.composer{
 flex:none;display:flex;gap:8px;padding:11px;
 background:var(--panel);border-top:1px solid var(--line);
 padding-bottom:max(11px,env(safe-area-inset-bottom))
}
.composer input{
 flex:1;min-width:0;padding:12px;
 border:1px solid var(--line);border-radius:22px;
 background:var(--bg);color:var(--text)
}
.btn{
 border:0;border-radius:22px;padding:0 17px;
 background:var(--green);color:#06251b;font-weight:bold
}
.attach{
 width:42px;height:42px;border-radius:50%;
 border:1px solid var(--line);
 background:var(--panel2);color:var(--text);font-size:20px
}
#login{
 position:fixed;inset:0;z-index:5;
 background:var(--bg);display:flex;
 align-items:center;justify-content:center;padding:20px
}
#login.hidden{display:none}
.login-box{
 width:100%;max-width:360px;padding:24px;
 background:var(--panel);border:1px solid var(--line);
 border-radius:12px
}
.login-box h1{color:var(--green);font-size:22px}
.login-box p{color:var(--muted);font-size:13px;line-height:1.6}
.login-box input{
 width:100%;padding:13px;background:var(--bg);
 border:1px solid var(--line);border-radius:8px;
 color:var(--text)
}
.login-box button{
 width:100%;padding:13px;margin-top:12px;
 border:0;border-radius:8px;background:var(--green);
 font-weight:bold
}
#error{font-size:12px;color:var(--red);margin-top:10px}
#uploadStatus{
 font-size:11px;color:var(--muted);
 padding:0 14px 7px;background:var(--panel)
}
#fileInput{display:none}
@media(max-width:650px){
 .sidebar{width:100%;border:0}
 .chat{display:none}
 #app.chat-open .sidebar{display:none}
 #app.chat-open .chat{display:flex}
 #backBtn{display:block}
 header{height:56px}
 .bubble{max-width:88%}
}
</style>
</head>
<body>

<div id="app">
<header>
 <div class="brand">DREZZ<small>LOCAL PRIVATE CHAT</small></div>
 <div class="status">● <span id="status">DISCONNECTED</span></div>
</header>

<div class="layout">
<aside class="sidebar">
 <div class="side-head">
  <h2>Chats</h2>
  <input id="search" class="search"
   placeholder="Cari pengguna..." autocomplete="off">
 </div>
 <button id="globalPin" class="global-pin" type="button"><span class="pin-icon">◎</span><span><b>CHATGLOBAL</b><small>Ruang publik · pinned</small></span></button>
 <div id="userList" class="user-list">
  <div class="empty">Masuk untuk melihat pengguna.</div>
 </div>
</aside>

<main class="chat">
 <div class="chat-head">
  <button id="backBtn">‹</button>
  <div class="avatar" id="chatAvatar">D</div>
  <div>
   <div class="chat-title" id="chatName">Pilih percakapan</div>
   <div class="chat-sub" id="chatStatus">Chat pribadi</div>
  </div>
 </div>

 <div id="messages" class="messages">
  <div class="empty">Pilih pengguna untuk memulai percakapan pribadi.</div>
 </div>

 <div id="uploadStatus"></div>

 <div class="composer">
  <button class="attach" id="attachBtn">＋</button>
  <input id="messageInput" maxlength="2000"
   placeholder="Ketik pesan..." autocomplete="off">
  <button class="btn" id="sendBtn">Kirim</button>
 </div>

 <input type="file" id="fileInput">
</main>
</div>
</div>

<div id="login">
 <div class="login-box">
  <h1>Drezz Local Chat</h1>
  <p>Masukkan nama pengguna untuk bergabung ke jaringan chat lokal.</p>
  <input id="username" maxlength="24"
   placeholder="Nama pengguna" autocomplete="off">
  <button id="joinBtn">MASUK</button>
  <div id="error"></div>
 </div>
</div>

<script>
(function(){
"use strict";

const $=id=>document.getElementById(id);

let socket=null;
let username="";
let myUserId="";
let sessionToken="";
let selectedUser=null;
let currentConversation="global";
let users=[];
let reconnectTimer=null;
let manuallyLeaving=false;
let messageIds=Object.create(null);
let fileIds=Object.create(null);

function setStatus(value){
 $("status").textContent=value;
}

function send(data){
 if(!socket||socket.readyState!==WebSocket.OPEN)return false;
 socket.send(JSON.stringify(data));
 return true;
}

function connect(){
 clearTimeout(reconnectTimer);

 const scheme=location.protocol==="https:"?"wss://":"ws://";
 socket=new WebSocket(scheme+location.host+"/ws");

 socket.onopen=()=>{
  setStatus("CONNECTED");
  send({type:"join",username:username});
 };

 socket.onmessage=event=>{
  try{
   handle(JSON.parse(event.data));
  }catch(error){}
 };

 socket.onclose=()=>{
  setStatus("DISCONNECTED");
  if(!manuallyLeaving){
   reconnectTimer=setTimeout(connect,3000);
  }
 };

 socket.onerror=()=>{
  setStatus("CONNECTION ERROR");
 };
}

function handle(data){
 if(data.type==="joined"){
  username=data.username||username;
  myUserId=data.user_id||"";
  sessionToken=data.session_token||"";

  window.drezzUserId=myUserId;

  $("login").classList.add("hidden");
  $("error").textContent="";

  try{
   localStorage.setItem("drezz_username",username);
  }catch(error){}

  send({type:"get_users"});
  send({type:"get_conversations"});
  openGlobalChat();
  return;
 }

 if(data.type==="users"){
  users=data.users||[];
  renderUsers();
  return;
 }

 if(data.type==="user_status"){
  send({type:"get_users"});
  return;
 }

 if(data.type==="history"){
  if(selectedUser&&data.conversation_id){
   selectedUser.conversation_id=data.conversation_id;
   currentConversation=data.conversation_id;
   renderHistory(data.messages||[]);
  }else if(data.conversation_id==="global"&&currentConversation==="global"){
   renderHistory(data.messages||[]);
  }
  return;
 }

 if(data.type==="message"){
  const message=data.message||data;
  if(message.conversation_id===currentConversation){
   addMessage(message);
  }
  send({type:"get_conversations"});
  return;
 }

 if(data.type==="download_progress"){
  const job=data.job||{};
  if(job.id){
   $("uploadStatus").textContent=
    "Downloader: "+(job.title||"Video")+" · "+(job.progress||0)+"%";
  }
  return;
 }

 if(data.type==="download_job"){
  const job=data.job||{};
  $("uploadStatus").textContent="Download antrean: "+(job.id||"").slice(0,8);
  return;
 }

 if(data.type==="file"){
  const file=data.file||{};
  if(file.conversation_id===currentConversation){
   addFile(file);
  }
  send({type:"get_conversations"});
  return;
 }

 if(data.type==="error"){
  $("error").textContent=data.message||"Terjadi kesalahan.";

  if([
   "username_taken",
   "banned",
   "ip_account_limit"
  ].includes(data.code)){
   manuallyLeaving=true;
   if(socket)socket.close();
  }
 }
}

function renderUsers(){
 const box=$("userList");
 const filter=$("search").value.toLowerCase();

 box.textContent="";

 const visible=users.filter(user=>
  user.username&&
  user.username.toLowerCase().includes(filter)&&
  user.user_id!==myUserId
 );

 if(!visible.length){
  const empty=document.createElement("div");
  empty.className="empty";
  empty.textContent="Belum ada pengguna lain.";
  box.appendChild(empty);
  return;
 }

 visible.forEach(user=>{
  const button=document.createElement("button");

  button.className="user"+
   (selectedUser&&selectedUser.user_id===user.user_id?" active":"");

  const avatar=document.createElement("div");
  avatar.className="avatar";
  avatar.textContent=user.username.charAt(0).toUpperCase();

  const info=document.createElement("div");
  info.className="user-info";

  const name=document.createElement("div");
  name.className="user-name";
  name.textContent=user.username;

  const last=document.createElement("div");
  last.className="user-last";
  last.textContent=user.online?"Online":"Offline";

  const dot=document.createElement("span");
  dot.className=user.online?"online":"offline";

  info.append(name,last);
  button.append(avatar,info,dot);

  button.onclick=()=>openConversation(user);
  box.appendChild(button);
 });
}

function openGlobalChat(){
 selectedUser=null;
 currentConversation="global";
 $("app").classList.add("chat-open");
 $("globalPin").classList.add("active");
 $("chatName").textContent="CHATGLOBAL";
 $("chatAvatar").textContent="◎";
 $("chatStatus").textContent="Ruang publik · semua pengguna";
 $("messages").textContent="";
 messageIds=Object.create(null);
 fileIds=Object.create(null);
 send({type:"open_global"});
 renderUsers();
}

function openConversation(user){
 selectedUser={
  ...user,
  conversation_id:null
 };
 currentConversation=null;
 $("globalPin").classList.remove("active");

 $("app").classList.add("chat-open");
 $("chatName").textContent=user.username;
 $("chatAvatar").textContent=user.username.charAt(0).toUpperCase();
 $("chatStatus").textContent=user.online?"Online":"Offline";

 $("messages").textContent="";
 messageIds=Object.create(null);
 fileIds=Object.create(null);

 const empty=document.createElement("div");
 empty.className="empty";
 empty.textContent="Memuat percakapan...";
 $("messages").appendChild(empty);

 renderUsers();

 send({
  type:"open_conversation",
  user_id:user.user_id
 });
}

function renderHistory(messages){
 $("messages").textContent="";
 messageIds=Object.create(null);
 fileIds=Object.create(null);

 if(!messages.length){
  const empty=document.createElement("div");
  empty.className="empty";
  empty.textContent="Belum ada pesan. Mulai percakapan!";
  $("messages").appendChild(empty);
  return;
 }

 messages.forEach(addMessage);
}

function addMessage(message){
 if(!message)return;

 const id=message.id;

 if(id&&messageIds[id])return;
 if(id)messageIds[id]=true;

 const box=$("messages");
 const empty=box.querySelector(".empty");
 if(empty)empty.remove();

 const mine=message.sender_id
  ?message.sender_id===myUserId
  :message.sender===username;

 const bubble=document.createElement("div");
 bubble.className="bubble"+(mine?" mine":"");

 const body=document.createElement("div");
 body.textContent=message.text||message.body||"";
 bubble.appendChild(body);

 const meta=document.createElement("div");
 meta.className="meta";

 const timestamp=Number(
  message.created_at||message.ts||Date.now()/1000
 );

 meta.textContent=
  (mine?"Anda":message.sender||"Pengguna")+
  " · "+new Date(timestamp*1000).toLocaleTimeString();

 bubble.appendChild(meta);
 box.appendChild(bubble);
 box.scrollTop=box.scrollHeight;
}

function addFile(file){
 if(!file||!file.id)return;

 if(fileIds[file.id])return;
 fileIds[file.id]=true;

 const box=$("messages");
 const empty=box.querySelector(".empty");
 if(empty)empty.remove();

 const bubble=document.createElement("div");
 bubble.className="bubble";

 const label=document.createElement("div");
 label.textContent="📎 "+(file.name||"File");

 const link=document.createElement("a");
 link.href="#";
 link.textContent="Download file";
 link.download=file.name||"file";
 link.dataset.fileId=file.id;
 link.dataset.fileName=file.name||"file";

 const meta=document.createElement("div");
 meta.className="meta";
 meta.textContent=formatSize(file.size||0);

 bubble.append(label,link,meta);
 box.appendChild(bubble);
 box.scrollTop=box.scrollHeight;
}

function formatSize(bytes){
 const size=Number(bytes)||0;

 if(size<1024)return size+" B";
 if(size<1048576)return (size/1024).toFixed(1)+" KB";
 if(size<1073741824)return (size/1048576).toFixed(1)+" MB";

 return (size/1073741824).toFixed(2)+" GB";
}

function sendMessage(){
 const input=$("messageInput");
 const value=input.value.trim();

 if(!value||!currentConversation)return;

 const payload=currentConversation==="global"
  ?{type:"global_message",text:value}
  :{type:"private_message",recipient_id:selectedUser.user_id,text:value};

 if(send(payload)){
  input.value="";
 }
}

$("sendBtn").onclick=sendMessage;
$("globalPin").onclick=openGlobalChat;

function updateKeyboardLayout(){
 const viewport=window.visualViewport;
 const height=viewport?viewport.height:window.innerHeight;
 document.documentElement.style.setProperty("--app-height",Math.max(240,height)+"px");
}
window.addEventListener("resize",updateKeyboardLayout);
if(window.visualViewport){
 window.visualViewport.addEventListener("resize",updateKeyboardLayout);
 window.visualViewport.addEventListener("scroll",updateKeyboardLayout);
}
updateKeyboardLayout();
$("messageInput").addEventListener("focus",()=>{
 updateKeyboardLayout();
 setTimeout(()=>{$("messages").scrollTop=$("messages").scrollHeight;},120);
});
$("messageInput").addEventListener("keydown",event=>{
 if(event.key==="Enter"){
  event.preventDefault();
  sendMessage();
 }
});

$("search").addEventListener("input",renderUsers);

$("backBtn").onclick=()=>{
 $("app").classList.remove("chat-open");
};

$("attachBtn").onclick=()=>{
 if(!currentConversation){
  $("uploadStatus").textContent="Pilih ruang chat dahulu.";
  return;
 }

 $("fileInput").click();
};

// FILE UPLOAD

$("fileInput").onchange=()=>{
 const file=$("fileInput").files[0];

 if(!file||!currentConversation)return;

 if(!sessionToken){
  $("uploadStatus").textContent=
   "Sesi tidak valid. Hubungkan ulang.";
  return;
 }

 const form=new FormData();
 form.append("file",file);
 form.append("recipient_id",currentConversation==="global"?"global":selectedUser.user_id);
 form.append("session_token",sessionToken);

 $("uploadStatus").textContent=
  "Mengunggah "+file.name+"...";

 fetch("/api/files",{
  method:"POST",
  body:form
 })
 .then(async response=>{
  const data=await response.json();

  if(!response.ok){
   throw new Error(data.error||"Upload gagal");
  }

  return data;
 })
 .then(()=>{
  $("uploadStatus").textContent="Upload selesai.";
  // File ditampilkan melalui event WebSocket server.
 })
 .catch(error=>{
  $("uploadStatus").textContent=error.message;
 })
 .finally(()=>{
  $("fileInput").value="";
 });
};

// AUTHENTICATED FILE DOWNLOAD

$("messages").addEventListener("click",async event=>{
 const link=event.target.closest("a[data-file-id]");

 if(!link)return;

 event.preventDefault();

 if(!sessionToken){
  $("uploadStatus").textContent=
   "Sesi tidak valid. Hubungkan ulang.";
  return;
 }

 const originalText=link.textContent;
 link.textContent="Mengunduh...";

 try{
  const response=await fetch(
   "/api/files/"+encodeURIComponent(link.dataset.fileId),
   {
    method:"GET",
    headers:{
     "X-Session-Token":sessionToken
    }
   }
  );

  if(!response.ok){
   throw new Error("Download gagal: HTTP "+response.status);
  }

  const blob=await response.blob();
  const objectUrl=URL.createObjectURL(blob);

  const download=document.createElement("a");
  download.href=objectUrl;
  download.download=link.dataset.fileName||"file";

  document.body.appendChild(download);
  download.click();
  download.remove();

  setTimeout(()=>{
   URL.revokeObjectURL(objectUrl);
  },30000);

  link.textContent="Download ulang";

 }catch(error){
  $("uploadStatus").textContent=error.message;
  link.textContent=originalText;
 }
});

// LOGIN

function join(){
 const name=$("username").value.trim().replace(/\s+/g," ");

 if(name.length<2||name.length>24){
  $("error").textContent="Nama harus 2-24 karakter.";
  return;
 }

 username=name;
 manuallyLeaving=false;
 connect();
}

$("joinBtn").onclick=join;

$("username").addEventListener("keydown",event=>{
 if(event.key==="Enter")join();
});

try{
 const saved=localStorage.getItem("drezz_username");
 if(saved){
  $("username").value=saved;
  username=saved;
  join();
 }
}catch(error){}

})();
</script>
</body>
</html>
"""

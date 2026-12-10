"""DREZZ LOCAL CHAT - Browser interface."""

CHAT_HTML = r"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#101a22">
<title>Drezz Local Chat</title>
<style>
:root {
 --bg:#101a22;--panel:#17232d;--panel2:#202e38;
 --line:#293b46;--green:#00c987;--text:#e8f1f5;
 --muted:#91a4ae;--blue:#183d4b;--red:#ff6877;
}
*{box-sizing:border-box}
html,body{margin:0;width:100%;height:100%;overflow:hidden}
body{background:var(--bg);color:var(--text);font:14px Arial,sans-serif}
button,input{font:inherit}
button{cursor:pointer}
#app{height:100dvh;height:100vh;display:flex;flex-direction:column;max-width:1100px;margin:auto;background:var(--bg)}
header{height:62px;flex:none;display:flex;align-items:center;justify-content:space-between;padding:0 16px;background:var(--panel);border-bottom:1px solid var(--line)}
.brand{font-size:19px;font-weight:bold;color:var(--green)}
.brand small{display:block;color:var(--muted);font-size:10px;font-weight:normal;margin-top:3px}
.status{font-size:11px;color:var(--green)}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--green);margin-right:6px}
.layout{display:flex;flex:1;min-height:0}
.sidebar{width:320px;flex:none;border-right:1px solid var(--line);display:flex;flex-direction:column;min-height:0}
.side-head{padding:16px;border-bottom:1px solid var(--line)}
.side-head h2{font-size:16px;margin:0 0 12px}
.search{width:100%;padding:11px;border:1px solid var(--line);border-radius:8px;background:#101a22;color:var(--text);outline:none}
.user-list{overflow-y:auto;flex:1}
.user{width:100%;display:flex;align-items:center;gap:11px;padding:13px 14px;border:0;border-bottom:1px solid #24343e;background:transparent;color:var(--text);text-align:left}
.user.active{background:var(--blue)}
.avatar{width:42px;height:42px;border-radius:50%;background:#244b50;color:#7fffd0;display:flex;align-items:center;justify-content:center;font-weight:bold;flex:none}
.user-info{min-width:0;flex:1}
.user-name{font-weight:bold;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.user-last{font-size:11px;color:var(--muted);margin-top:5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.online{width:8px;height:8px;border-radius:50%;background:var(--green);flex:none}
.offline{background:#63737b}
.chat{flex:1;min-width:0;display:flex;flex-direction:column}
.chat-head{height:66px;flex:none;display:flex;align-items:center;gap:11px;padding:0 16px;border-bottom:1px solid var(--line);background:var(--panel)}
.chat-title{font-weight:bold}
.chat-sub{font-size:11px;color:var(--muted);margin-top:4px}
#backBtn{display:none;border:0;background:transparent;color:var(--green);font-size:22px}
.messages{flex:1;min-height:0;overflow-y:auto;padding:18px;background-color:#101a22;background-image:radial-gradient(#253640 0.6px,transparent 0.6px);background-size:18px 18px;overscroll-behavior:contain}
.empty{height:100%;display:flex;align-items:center;justify-content:center;text-align:center;color:var(--muted);padding:25px;line-height:1.7}
.bubble{width:fit-content;max-width:82%;padding:10px 12px;margin:7px 0;background:var(--panel2);border-radius:11px 11px 11px 3px;overflow-wrap:anywhere;white-space:pre-wrap;line-height:1.5}
.bubble.mine{margin-left:auto;background:#075c48;border-radius:11px 11px 3px 11px}
.meta{font-size:10px;color:#b1c5cc;margin-top:5px;text-align:right}
.bubble a{display:block;color:#8fffd2;margin-top:8px}
.composer{flex:none;display:flex;gap:8px;padding:11px;background:var(--panel);border-top:1px solid var(--line);padding-bottom:max(11px,env(safe-area-inset-bottom))}
.composer input{flex:1;min-width:0;padding:12px;border:1px solid var(--line);border-radius:22px;background:#101a22;color:var(--text);outline:none}
.btn{border:0;border-radius:22px;padding:0 17px;background:var(--green);color:#06251b;font-weight:bold}
.attach{width:42px;height:42px;border-radius:50%;border:1px solid var(--line);background:var(--panel2);color:var(--text);font-size:20px}
#login{position:fixed;inset:0;z-index:5;background:var(--bg);display:flex;align-items:center;justify-content:center;padding:20px}
#login.hidden{display:none}
.login-box{width:100%;max-width:360px;padding:24px;background:var(--panel);border:1px solid var(--line);border-radius:12px}
.login-box h1{color:var(--green);font-size:22px}
.login-box p{color:var(--muted);font-size:13px;line-height:1.6}
.login-box input{width:100%;padding:13px;background:#101a22;border:1px solid var(--line);border-radius:8px;color:var(--text);outline:none}
.login-box button{width:100%;padding:13px;margin-top:12px;border:0;border-radius:8px;background:var(--green);font-weight:bold}
#error{font-size:12px;color:var(--red);margin-top:10px}
#uploadStatus{font-size:11px;color:var(--muted);padding:0 14px 7px;background:var(--panel)}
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
 <div class="brand">DREZZ <small>LOCAL PRIVATE CHAT</small></div>
 <div class="status"><span class="dot"></span><span id="status">CONNECTING</span></div>
</header>

<div class="layout">
<aside class="sidebar">
 <div class="side-head">
  <h2>Chats</h2>
  <input id="search" class="search" placeholder="Cari pengguna..." autocomplete="off">
 </div>
 <div id="userList" class="user-list">
  <div class="empty">Menghubungkan ke server...</div>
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
  <div class="empty">Pilih pengguna dari daftar untuk memulai percakapan pribadi.</div>
 </div>

 <div id="uploadStatus"></div>
 <div class="composer">
  <button class="attach" id="attachBtn" aria-label="Upload file">＋</button>
  <input id="messageInput" maxlength="2000" placeholder="Ketik pesan..." autocomplete="off">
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
  <input id="username" maxlength="24" placeholder="Nama pengguna" autocomplete="off">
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
let selectedUser=null;
let users=[];
let reconnectTimer=null;
let manuallyLeaving=false;
let messageIds=Object.create(null);
let lastMessageId=0;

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
 const protocol=location.protocol==="https:"?"wss://":"ws://";
 socket=new WebSocket(protocol+location.host+"/ws");

 socket.onopen=()=>{
  setStatus("CONNECTED");
  send({type:"join",username:username});
 };

 socket.onmessage=event=>{
  let data;
  try{data=JSON.parse(event.data);}catch(e){return;}
  handle(data);
 };

 socket.onclose=()=>{
  setStatus("DISCONNECTED");
  if(!manuallyLeaving){
   reconnectTimer=setTimeout(connect,3000);
  }
 };

 socket.onerror=()=>setStatus("CONNECTION ERROR");
}

function handle(data){
 if(data.type==="joined"){
  username=data.username||username;
  $("login").classList.add("hidden");
  $("error").textContent="";
  try{localStorage.setItem("drezz_username",username);}catch(e){}
  send({type:"get_users"});
  send({type:"get_conversations"});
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
  renderHistory(data.messages||[]);
  return;
 }

 if(data.type==="message"){
  const message=data.message||data;
  if(message.conversation_id===selectedUser?.conversation_id||
     message.sender_id===selectedUser?.user_id||
     message.recipient_id===selectedUser?.user_id){
   addMessage(message);
  }
  send({type:"get_conversations"});
  return;
 }

 if(data.type==="file"){
  const file=data.file||{};
  if(file.conversation_id===selectedUser?.conversation_id){
   addFile(file);
  }
  send({type:"get_conversations"});
  return;
 }

 if(data.type==="error"){
  $("error").textContent=data.message||"Terjadi kesalahan.";
  if(data.code==="username_taken"||data.code==="banned"){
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
  user.username&&user.username.toLowerCase().includes(filter)&&
  user.username.toLowerCase()!==username.toLowerCase()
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
  button.className="user"+(
   selectedUser&&selectedUser.user_id===user.user_id?" active":""
  );

  const avatar=document.createElement("div");
  avatar.className="avatar";
  avatar.textContent=(user.username||"?").charAt(0).toUpperCase();

  const info=document.createElement("div");
  info.className="user-info";

  const name=document.createElement("div");
  name.className="user-name";
  name.textContent=user.username;

  const last=document.createElement("div");
  last.className="user-last";
  last.textContent=user.online?"Online":"Offline";

  const dot=document.createElement("span");
  dot.className=user.online?"online":"online offline";

  info.append(name,last);
  button.append(avatar,info,dot);
  button.onclick=()=>openConversation(user);
  box.appendChild(button);
 });
}

function openConversation(user){
 selectedUser=user;
 $("app").classList.add("chat-open");
 $("chatName").textContent=user.username;
 $("chatAvatar").textContent=user.username.charAt(0).toUpperCase();
 $("chatStatus").textContent=user.online?"Online":"Offline";
 $("messages").textContent="";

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
 lastMessageId=0;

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
 if(id){messageIds[id]=true;lastMessageId=Math.max(lastMessageId,id);}

 const box=$("messages");
 const empty=box.querySelector(".empty");
 if(empty)empty.remove();

 const mine=message.sender_id
  ?message.sender_id===getMyUserId()
  :message.sender===username;

 const bubble=document.createElement("div");
 bubble.className="bubble"+(mine?" mine":"");

 const body=document.createElement("div");
 body.textContent=message.text||message.body||"";
 bubble.appendChild(body);

 const meta=document.createElement("div");
 meta.className="meta";
 meta.textContent=(mine?"Anda":message.sender||"Pengguna")+
  " · "+new Date((message.created_at||message.ts||Date.now()/1000)*1000).toLocaleTimeString();
 bubble.appendChild(meta);

 box.appendChild(bubble);
 box.scrollTop=box.scrollHeight;
}

function getMyUserId(){
 return window.drezzUserId||null;
}

function addFile(file){
 const box=$("messages");
 const bubble=document.createElement("div");
 bubble.className="bubble";

 const label=document.createElement("div");
 label.textContent="📎 "+(file.name||"File");

 const link=document.createElement("a");
 link.href="/api/files/"+encodeURIComponent(file.id);
 link.textContent="Download file";
 link.download=file.name||"file";

 bubble.append(label,link);
 box.appendChild(bubble);
 box.scrollTop=box.scrollHeight;
}

function sendMessage(){
 const input=$("messageInput");
 const value=input.value.trim();
 if(!value||!selectedUser)return;

 if(send({
  type:"private_message",
  recipient_id:selectedUser.user_id,
  text:value
 })){
  input.value="";
 }
}

$("sendBtn").onclick=sendMessage;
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
 if(!selectedUser){
  $("uploadStatus").textContent="Pilih percakapan terlebih dahulu.";
  return;
 }
 $("fileInput").click();
};

$("fileInput").onchange=()=>{
 const file=$("fileInput").files[0];
 if(!file||!selectedUser)return;

 const form=new FormData();
 form.append("file",file);
 form.append("recipient_id",selectedUser.user_id);

 $("uploadStatus").textContent="Mengunggah "+file.name+"...";

 fetch("/api/files",{method:"POST",body:form})
  .then(response=>response.json().then(data=>{
   if(!response.ok)throw Error(data.error||"Upload gagal");
   return data;
  }))
  .then(data=>{
   if(data.file)addFile(data.file);
   $("uploadStatus").textContent="Upload selesai.";
  })
  .catch(error=>{
   $("uploadStatus").textContent=error.message;
  })
  .finally(()=>{
   $("fileInput").value="";
  });
};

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
 if(saved)$("username").value=saved;
}catch(e){}

})();
</script>
</body>
</html>
"""

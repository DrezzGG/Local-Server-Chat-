
"""Halaman web chat Drezz Local Server-Chat."""

CHAT_HTML = r"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Drezz Local Server-Chat</title>
<style>
:root {
  color-scheme: light dark;
  --bg:#eef0f3; --panel:#fff; --text:#1b1f24;
  --muted:#6b7280; --accent:#2563eb; --accent-text:#fff;
  --me:#dbeafe; --other:#f1f3f5; --border:#e1e4e8;
  --bad:#dc2626; --ok:#16a34a; --warn:#d97706;
}
@media(prefers-color-scheme:dark) {
  :root {
    --bg:#0b0d11; --panel:#14171d; --text:#e6e8ec;
    --muted:#8b93a1; --accent:#3b82f6; --accent-text:#fff;
    --me:#1e3a5f; --other:#1e232c; --border:#272d38;
    --bad:#f87171; --ok:#4ade80; --warn:#fbbf24;
  }
}
* {box-sizing:border-box}
html,body {
  width:100%; height:100%; margin:0; overflow:hidden;
}
body {
  font-family:-apple-system,"Segoe UI",Roboto,Arial,sans-serif;
  background:var(--bg); color:var(--text); font-size:16px;
}
.view {
  display:none; flex-direction:column;
  height:var(--app-height,100vh); min-height:0;
  max-width:760px; margin:0 auto;
  background:var(--panel); overflow:hidden;
}
.view.on {display:flex}
#join {justify-content:center;padding:24px}
#join h1 {font-size:22px;margin:0 0 6px}
#join p {color:var(--muted);margin:0 0 18px}
.field {
  width:100%; min-width:0; padding:12px 14px;
  font-size:16px; border-radius:10px;
  border:1px solid var(--border);
  background:var(--bg); color:var(--text);
}
.btn {
  padding:12px 16px; font-size:15px; border:0;
  border-radius:10px; background:var(--accent);
  color:var(--accent-text); cursor:pointer;
}
.btn.ghost {
  background:transparent;color:var(--accent);
  padding:6px 10px;font-size:14px;
}
#joinBtn {width:100%;margin-top:12px}
#joinErr {color:var(--bad);min-height:20px;margin-top:10px;font-size:14px}
header {
  flex:0 0 auto;display:flex;align-items:center;
  justify-content:space-between;padding:10px 14px;
  border-bottom:1px solid var(--border);
}
header .title {font-weight:600}
header .sub {font-size:12px;color:var(--muted);margin-top:2px}
#status.ok {color:var(--ok)}
#status.warn {color:var(--warn)}
#status.bad {color:var(--bad)}
#list {
  flex:1 1 auto;min-height:0;overflow-y:auto;
  padding:10px 12px;-webkit-overflow-scrolling:touch;
  overscroll-behavior:contain;
}
#older {display:none;margin:0 auto 8px}
.row {display:flex;margin:6px 0}
.row.me {justify-content:flex-end}
.bubble {
  max-width:82%;min-width:0;padding:8px 11px;
  border-radius:14px;background:var(--other);
}
.row.me .bubble {background:var(--me)}
.meta {font-size:12px;color:var(--muted);margin-bottom:3px}
.meta b {color:var(--text)}
.text {
  white-space:pre-wrap;overflow-wrap:anywhere;
  word-break:break-word;
}
.file-link {
  display:inline-block;color:var(--accent);
  overflow-wrap:anywhere;margin-top:5px;
}
.file-size {font-size:12px;color:var(--muted);margin-top:4px}
form#form {
  flex:0 0 auto;display:flex;align-items:center;gap:7px;
  padding:10px 12px;
  padding-bottom:calc(10px + env(safe-area-inset-bottom,0px));
  border-top:1px solid var(--border);background:var(--panel);
}
form#form .field {flex:1}
#attachBtn {font-size:20px;padding:8px 11px}
#fileInput {display:none}
#uploadStatus {
  flex:0 0 auto;padding:3px 12px;
  font-size:12px;color:var(--muted);
}
@media(max-height:420px) {
  #join {padding:12px}
  #join h1 {font-size:18px}
  #join p {margin-bottom:8px}
  header {padding:6px 10px}
  form#form {padding:5px 8px}
}

/* DREZZ WHATSAPP-INSPIRED UI */
:root {
  --bg:#e9edef; --panel:#f0f2f5; --text:#111b21;
  --muted:#667781; --accent:#008069; --accent-text:#fff;
  --me:#d9fdd3; --other:#fff; --border:#d1d7db;
}
body {
  background:#d1d7db;
  font-family:"Segoe UI",Roboto,Arial,sans-serif;
}
.view {
  max-width:100%;
  width:100%;
  background:#efeae2;
}
header {
  min-height:60px;
  padding:9px 15px;
  background:#008069;
  color:#fff;
  border:0;
  box-shadow:0 1px 3px #0002;
}
header .title {font-size:17px;font-weight:600}
header .sub {color:#d5eee8}
#status.ok,#status.warn,#status.bad {color:#fff}
#leave {color:#fff}
#list {
  padding:14px 12px;
  background-color:#efeae2;
  background-image:radial-gradient(#d9d2c8 .6px,transparent .6px);
  background-size:18px 18px;
}
.row {margin:5px 0}
.bubble {
  max-width:85%;
  padding:7px 10px;
  border-radius:8px;
  box-shadow:0 1px 1px #0002;
  background:#fff;
}
.row.me .bubble {background:#d9fdd3}
.meta {font-size:11px;color:#667781}
.meta b {color:#008069}
.text {
  color:#111b21;
  font-size:15px;
  line-height:1.4;
}
.file-link {color:#008069;font-weight:600}
form#form {
  gap:8px;
  padding:8px 10px;
  background:#f0f2f5;
  border-top:0;
}
form#form .field {
  border:0;
  border-radius:24px;
  background:#fff;
  padding:12px 16px;
}
#attachBtn {color:#54656f;font-size:23px}
form#form .btn:not(.ghost) {
  border-radius:24px;
  background:#008069;
  padding:11px 15px;
}
#uploadStatus {background:#f0f2f5}
#join {background:#f0f2f5}
#join h1 {color:#008069}
#join .btn {background:#008069}
@media(min-width:761px) {
  .view {
    max-width:1100px;
    margin:0 auto;
    box-shadow:0 0 12px #0002;
  }
}
@media(max-width:420px) {
  .bubble {max-width:90%}
  header {padding:8px 12px}
  form#form {padding:7px}
  form#form .field {min-width:0;font-size:16px}
}
</style>
</head>
<body>

<section id="join" class="view">
  <h1>Drezz Local Server-Chat</h1>
  <p>Masukkan username untuk ikut chat.</p>
  <input id="name" class="field" type="text" maxlength="24"
    autocomplete="off" autocapitalize="off"
    placeholder="Username (2-24 karakter)">
  <button id="joinBtn" class="btn" type="button">Masuk</button>
  <div id="joinErr"></div>
</section>

<section id="chat" class="view">
  <header>
    <div>
      <div class="title">Chat Publik</div>
      <div class="sub">
        <span id="who"></span> &middot;
        <span id="status">...</span>
      </div>
    </div>
    <button id="leave" class="btn ghost" type="button">Ganti nama</button>
  </header>

  <div id="list">
    <button id="older" class="btn ghost" type="button">
      Muat pesan lebih lama
    </button>
  </div>

  <div id="uploadStatus"></div>

  <form id="form" autocomplete="off">
    <input id="fileInput" type="file">
    <button id="attachBtn" class="btn ghost" type="button"
      aria-label="Kirim file">＋</button>
    <input id="msg" class="field" type="text" maxlength="2000"
      enterkeyhint="send" placeholder="Tulis pesan...">
    <button class="btn" type="submit">Kirim</button>
  </form>
</section>

<script>
(function () {
  var $ = function(id) { return document.getElementById(id); };

  var joinView=$('join'), chatView=$('chat');
  var nameInput=$('name'), joinBtn=$('joinBtn');
  var joinErr=$('joinErr'), listEl=$('list');
  var olderBtn=$('older'), form=$('form');
  var msgInput=$('msg'), statusEl=$('status');
  var whoEl=$('who'), leaveBtn=$('leave');
  var attachBtn=$('attachBtn'), fileInput=$('fileInput');
  var uploadStatus=$('uploadStatus');

  var ws=null, username='', joined=false;
  var everJoined=false, leaving=false;
  var lastId=0, oldestId=0, hasMore=false;
  var seen={}, retries=0, retryTimer=null;
  var flashTimer=null, loadingOlder=false;

  function updateAppHeight() {
    var h=window.visualViewport
      ? window.visualViewport.height : window.innerHeight;
    if(h>0) {
      document.documentElement.style.setProperty('--app-height',h+'px');
    }
  }

  updateAppHeight();
  window.addEventListener('resize',updateAppHeight);

  if(window.visualViewport) {
    window.visualViewport.addEventListener('resize',updateAppHeight);
    window.visualViewport.addEventListener('scroll',updateAppHeight);
  }

  msgInput.addEventListener('focus',function() {
    setTimeout(function() {
      updateAppHeight();
      listEl.scrollTop=listEl.scrollHeight;
    },250);
  });

  function store(k,v) {
    try {
      if(v===null) localStorage.removeItem(k);
      else localStorage.setItem(k,v);
    } catch(e) {}
  }

  function load(k) {
    try { return localStorage.getItem(k); }
    catch(e) { return null; }
  }

  function setStatus(text,cls) {
    statusEl.textContent=text;
    statusEl.className=cls||'';
  }

  function flash(text) {
    setStatus(text,'bad');
    clearTimeout(flashTimer);
    flashTimer=setTimeout(function() {
      if(joined) setStatus('Terhubung','ok');
    },3000);
  }

  function show(view) {
    joinView.className='view'+(view==='join'?' on':'');
    chatView.className='view'+(view==='chat'?' on':'');
  }

  function showJoin(err) {
    show('join');
    joinErr.textContent=err||'';
  }

  function send(obj) {
    if(ws&&ws.readyState===1) {
      ws.send(JSON.stringify(obj));
      return true;
    }
    return false;
  }

  function connect() {
    clearTimeout(retryTimer);
    if(ws) {
      try { ws.onclose=null; ws.close(); } catch(e) {}
    }

    setStatus('Menyambung...','warn');
    var proto=location.protocol==='https:'?'wss://':'ws://';
    var sock=new WebSocket(proto+location.host+'/ws');
    ws=sock;

    sock.onopen=function() {
      retries=0;
      send({type:'join',username:username,last_id:lastId});
    };

    sock.onmessage=function(ev) {
      var d;
      try { d=JSON.parse(ev.data); } catch(e) { return; }
      handle(d);
    };

    sock.onclose=function() {
      if(ws!==sock) return;
      joined=false;
      if(leaving) return;
      setStatus('Terputus. Menyambung ulang...','bad');
      retries++;
      retryTimer=setTimeout(
        connect,Math.min(1000*Math.pow(1.6,retries),10000)
      );
    };
    sock.onerror=function() {};
  }

  function handle(d) {
    if(d.type==='joined') {
      joined=true;
      everJoined=true;
      username=d.username;
      store('lsc_name',username);
      whoEl.textContent=username;
      show('chat');
      setStatus('Terhubung','ok');
      loadFiles();

    } else if(d.type==='history') {
      if(d.mode==='latest') resetList();
      addMessages(d.messages||[]);
      if(d.mode==='latest') {
        hasMore=!!d.has_more;
        updateOlder();
      }

    } else if(d.type==='message') {
      addMessages([d.message]);

    } else if(d.type==='file') {
      addFile(d.file);

    } else if(d.type==='error') {
      if(!joined&&d.code==='username_taken'&&everJoined) {
        try { ws.close(); } catch(e) {}
      } else if(!joined) {
        showJoin(d.message||'Gagal masuk.');
      } else {
        flash(d.message||'Terjadi kesalahan.');
      }
    }
  }

  function nearBottom() {
    return listEl.scrollHeight-listEl.scrollTop-listEl.clientHeight<100;
  }

  function fmtTime(ts) {
    var d=new Date(ts*1000), now=new Date();
    var t=d.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'});
    return d.toDateString()===now.toDateString()
      ? t : d.toLocaleDateString()+' '+t;
  }

  function formatSize(bytes) {
    if(bytes<1024) return bytes+' B';
    if(bytes<1048576) return (bytes/1024).toFixed(1)+' KB';
    if(bytes<1073741824) return (bytes/1048576).toFixed(1)+' MB';
    return (bytes/1073741824).toFixed(2)+' GB';
  }

  function renderMessage(m) {
    var row=document.createElement('div');
    var mine=username&&m.sender.toLowerCase()===username.toLowerCase();
    row.className='row'+(mine?' me':'');

    var bubble=document.createElement('div');
    bubble.className='bubble';

    var meta=document.createElement('div');
    meta.className='meta';
    var b=document.createElement('b');
    b.textContent=m.sender;
    meta.appendChild(b);
    meta.appendChild(document.createTextNode(' · '+fmtTime(m.ts)));

    var text=document.createElement('div');
    text.className='text';
    text.textContent=m.text;

    bubble.appendChild(meta);
    bubble.appendChild(text);
    row.appendChild(bubble);
    return row;
  }

  function renderFile(f) {
    var row=document.createElement('div');
    var mine=username&&f.sender.toLowerCase()===username.toLowerCase();
    row.className='row'+(mine?' me':'');

    var bubble=document.createElement('div');
    bubble.className='bubble';

    var meta=document.createElement('div');
    meta.className='meta';
    var b=document.createElement('b');
    b.textContent=f.sender;
    meta.appendChild(b);
    meta.appendChild(document.createTextNode(' · '+fmtTime(f.uploaded_at)));

    var name=document.createElement('div');
    name.className='text';
    name.textContent='📎 '+f.name;

    var size=document.createElement('div');
    size.className='file-size';
    size.textContent=formatSize(Number(f.size)||0);

    var link=document.createElement('a');
    link.className='file-link';
    link.href='/api/files/'+encodeURIComponent(f.id);
    link.textContent='Unduh file';
    link.setAttribute('download',f.name);

    bubble.appendChild(meta);
    bubble.appendChild(name);
    bubble.appendChild(size);
    bubble.appendChild(link);
    row.appendChild(bubble);
    return row;
  }

  function addMessages(msgs) {
    var fresh=[];
    for(var i=0;i<msgs.length;i++) {
      var m=msgs[i];
      if(!seen['m'+m.id]) {
        seen['m'+m.id]=1;
        fresh.push(m);
      }
    }
    if(!fresh.length) return;

    fresh.sort(function(a,b){return a.id-b.id;});
    var stick=nearBottom();

    for(var j=0;j<fresh.length;j++) {
      listEl.appendChild(renderMessage(fresh[j]));
      if(fresh[j].id>lastId) lastId=fresh[j].id;
      if(!oldestId||fresh[j].id<oldestId) oldestId=fresh[j].id;
    }
    if(stick) listEl.scrollTop=listEl.scrollHeight;
  }

  function addFile(f) {
    if(!f||!f.id||seen['f'+f.id]) return;
    seen['f'+f.id]=1;
    var stick=nearBottom();
    listEl.appendChild(renderFile(f));
    if(stick) listEl.scrollTop=listEl.scrollHeight;
  }

  function loadFiles() {
    fetch('/api/files?limit=100')
      .then(function(r) {
        if(!r.ok) throw new Error('Gagal memuat file');
        return r.json();
      })
      .then(function(d) {
        var files=d.files||[];
        files.forEach(addFile);
      })
      .catch(function(){});
  }

  function resetList() {
    var items=listEl.querySelectorAll('.row');
    for(var i=0;i<items.length;i++) listEl.removeChild(items[i]);
    seen={};
    lastId=0;
    oldestId=0;
    hasMore=false;
    updateOlder();
  }

  function updateOlder() {
    olderBtn.style.display=hasMore?'block':'none';
  }

  function loadOlder() {
    if(loadingOlder||!oldestId) return;
    loadingOlder=true;

    fetch('/api/history?limit=50&before='+oldestId)
      .then(function(r){return r.json();})
      .then(function(d) {
        var msgs=d.messages||[];
        var frag=document.createDocumentFragment();

        for(var i=0;i<msgs.length;i++) {
          if(seen['m'+msgs[i].id]) continue;
          seen['m'+msgs[i].id]=1;
          frag.appendChild(renderMessage(msgs[i]));
          if(!oldestId||msgs[i].id<oldestId) oldestId=msgs[i].id;
        }

        var prev=listEl.scrollHeight;
        listEl.insertBefore(frag,olderBtn.nextSibling);
        listEl.scrollTop+=listEl.scrollHeight-prev;
        hasMore=!!d.has_more;
        updateOlder();
      })
      .catch(function(){flash('Gagal memuat riwayat.');})
      .then(function(){loadingOlder=false;});
  }

  function doJoin() {
    var name=nameInput.value.replace(/\s+/g,' ').trim();
    if(name.length<2||name.length>24) {
      joinErr.textContent='Username harus 2-24 karakter.';
      return;
    }
    joinErr.textContent='';
    username=name;
    leaving=false;

    if(ws&&ws.readyState===1) {
      send({type:'join',username:username,last_id:lastId});
    } else {
      connect();
    }
  }

  function uploadFile(file) {
    if(!file) return;
    if(!joined) {
      flash('Masuk ke chat terlebih dahulu.');
      return;
    }

    var data=new FormData();
    data.append('file',file);
    data.append('sender',username);

    uploadStatus.textContent='Mengunggah '+file.name+'...';
    attachBtn.disabled=true;

    fetch('/api/files',{
      method:'POST',
      body:data
    })
    .then(function(r) {
      return r.json().then(function(d) {
        if(!r.ok) throw new Error(d.error||'Upload gagal.');
        return d;
      });
    })
    .then(function(d) {
      addFile(d.file);
      uploadStatus.textContent='Upload selesai: '+file.name;
      setTimeout(function(){uploadStatus.textContent='';},4000);
    })
    .catch(function(e) {
      uploadStatus.textContent='Gagal: '+e.message;
      flash(e.message);
    })
    .then(function() {
      attachBtn.disabled=false;
      fileInput.value='';
    });
  }

  joinBtn.addEventListener('click',doJoin);
  nameInput.addEventListener('keydown',function(e) {
    if(e.key==='Enter') doJoin();
  });
  olderBtn.addEventListener('click',loadOlder);
  attachBtn.addEventListener('click',function() {
    fileInput.click();
  });
  fileInput.addEventListener('change',function() {
    if(fileInput.files&&fileInput.files.length) {
      uploadFile(fileInput.files[0]);
    }
  });

  form.addEventListener('submit',function(e) {
    e.preventDefault();
    var text=msgInput.value.trim();
    if(!text) return;

    if(send({type:'message',text:text})) {
      msgInput.value='';
      listEl.scrollTop=listEl.scrollHeight;
    } else {
      flash('Belum terhubung.');
    }
  });

  leaveBtn.addEventListener('click',function() {
    leaving=true;
    joined=false;
    everJoined=false;
    clearTimeout(retryTimer);

    if(ws) {
      try { ws.close(); } catch(e) {}
      ws=null;
    }

    store('lsc_name',null);
    resetList();
    nameInput.value='';
    uploadStatus.textContent='';
    showJoin('');
  });

  document.addEventListener('visibilitychange',function() {
    if(document.visibilityState==='visible'&&username&&!joined&&
      !leaving&&(!ws||ws.readyState>1)) {
      retries=0;
      connect();
    }
  });

  var saved=load('lsc_name');
  if(saved) {
    username=saved;
    nameInput.value=saved;
    whoEl.textContent=saved;
    show('chat');
    connect();
  } else {
    if(/[?&]as=host\b/.test(location.search)) {
      nameInput.value='Host';
    }
    showJoin('');
  }
})();
</script>
</body>
</html>
"""

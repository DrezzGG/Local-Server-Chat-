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
    --bg: #eef0f3; --panel: #ffffff; --text: #1b1f24;
    --muted: #6b7280; --accent: #2563eb; --accent-text: #ffffff;
    --me: #dbeafe; --other: #f1f3f5; --border: #e1e4e8;
    --bad: #dc2626; --ok: #16a34a; --warn: #d97706;
  }

  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #0b0d11; --panel: #14171d; --text: #e6e8ec;
      --muted: #8b93a1; --accent: #3b82f6;
      --accent-text: #ffffff; --me: #1e3a5f;
      --other: #1e232c; --border: #272d38;
      --bad: #f87171; --ok: #4ade80; --warn: #fbbf24;
    }
  }

  * { box-sizing: border-box; }

  html, body {
    width: 100%;
    height: 100%;
    margin: 0;
    overflow: hidden;
  }

  body {
    font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
    font-size: 16px;
  }

  .view {
    display: none;
    flex-direction: column;
    height: var(--app-height, 100vh);
    min-height: 0;
    max-width: 760px;
    margin: 0 auto;
    background: var(--panel);
    overflow: hidden;
  }

  .view.on { display: flex; }

  #join {
    justify-content: center;
    padding: 24px;
  }

  #join h1 {
    font-size: 22px;
    margin: 0 0 6px;
  }

  #join p {
    color: var(--muted);
    margin: 0 0 18px;
  }

  .field {
    width: 100%;
    min-width: 0;
    padding: 12px 14px;
    font-size: 16px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--text);
  }

  .btn {
    padding: 12px 18px;
    font-size: 16px;
    border: 0;
    border-radius: 10px;
    background: var(--accent);
    color: var(--accent-text);
    cursor: pointer;
  }

  .btn.ghost {
    background: transparent;
    color: var(--accent);
    padding: 6px 10px;
    font-size: 14px;
  }

  #joinBtn {
    width: 100%;
    margin-top: 12px;
  }

  #joinErr {
    color: var(--bad);
    min-height: 20px;
    margin-top: 10px;
    font-size: 14px;
  }

  header {
    flex: 0 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 14px;
    border-bottom: 1px solid var(--border);
  }

  header .title { font-weight: 600; }

  header .sub {
    font-size: 12px;
    color: var(--muted);
    margin-top: 2px;
  }

  #status.ok { color: var(--ok); }
  #status.warn { color: var(--warn); }
  #status.bad { color: var(--bad); }

  #list {
    flex: 1 1 auto;
    min-height: 0;
    overflow-y: auto;
    padding: 10px 12px;
    -webkit-overflow-scrolling: touch;
    overscroll-behavior: contain;
  }

  #older {
    display: none;
    margin: 0 auto 8px;
  }

  .row {
    display: flex;
    margin: 6px 0;
  }

  .row.me { justify-content: flex-end; }

  .bubble {
    max-width: 82%;
    padding: 8px 11px;
    border-radius: 14px;
    background: var(--other);
  }

  .row.me .bubble { background: var(--me); }

  .meta {
    font-size: 12px;
    color: var(--muted);
    margin-bottom: 2px;
  }

  .meta b { color: var(--text); }

  .text {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    word-break: break-word;
  }

  form#form {
    flex: 0 0 auto;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 12px;
    padding-bottom: calc(10px + env(safe-area-inset-bottom, 0px));
    border-top: 1px solid var(--border);
    background: var(--panel);
  }

  form#form .field { flex: 1; }

  @media (max-height: 420px) {
    #join { padding: 12px; }
    #join h1 { font-size: 18px; }
    #join p { margin-bottom: 8px; }
    header { padding: 6px 10px; }
    form#form { padding: 5px 8px; }
  }
</style>
</head>

<body>

<section id="join" class="view">
  <h1>Drezz Local Server-Chat</h1>
  <p>Masukkan username untuk ikut chat.</p>

  <input id="name" class="field"
         type="text" maxlength="24"
         autocomplete="off"
         autocapitalize="off"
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

    <button id="leave" class="btn ghost" type="button">
      Ganti nama
    </button>
  </header>

  <div id="list">
    <button id="older" class="btn ghost" type="button">
      Muat pesan lebih lama
    </button>
  </div>

  <form id="form" autocomplete="off">
    <input id="msg" class="field"
           type="text" maxlength="2000"
           enterkeyhint="send"
           placeholder="Tulis pesan...">

    <button class="btn" type="submit">Kirim</button>
  </form>
</section>

<script>
(function () {
  var $ = function (id) {
    return document.getElementById(id);
  };

  var joinView = $('join');
  var chatView = $('chat');
  var nameInput = $('name');
  var joinBtn = $('joinBtn');
  var joinErr = $('joinErr');
  var listEl = $('list');
  var olderBtn = $('older');
  var form = $('form');
  var msgInput = $('msg');
  var statusEl = $('status');
  var whoEl = $('who');
  var leaveBtn = $('leave');

  var ws = null;
  var username = '';
  var joined = false;
  var everJoined = false;
  var leaving = false;

  var lastId = 0;
  var oldestId = 0;
  var hasMore = false;
  var seen = {};

  var retries = 0;
  var retryTimer = null;
  var flashTimer = null;
  var loadingOlder = false;

  // Perbaikan keyboard Android WebView.
  // Tinggi aplikasi mengikuti viewport yang terlihat.
  function updateAppHeight() {
    var h = window.visualViewport
      ? window.visualViewport.height
      : window.innerHeight;

    if (h > 0) {
      document.documentElement.style.setProperty(
        '--app-height',
        h + 'px'
      );
    }
  }

  updateAppHeight();

  window.addEventListener('resize', updateAppHeight);

  if (window.visualViewport) {
    window.visualViewport.addEventListener(
      'resize',
      updateAppHeight
    );

    window.visualViewport.addEventListener(
      'scroll',
      updateAppHeight
    );
  }

  msgInput.addEventListener('focus', function () {
    setTimeout(function () {
      updateAppHeight();
      listEl.scrollTop = listEl.scrollHeight;
    }, 250);
  });

  function store(k, v) {
    try {
      if (v === null) {
        localStorage.removeItem(k);
      } else {
        localStorage.setItem(k, v);
      }
    } catch (e) {}
  }

  function load(k) {
    try {
      return localStorage.getItem(k);
    } catch (e) {
      return null;
    }
  }

  function setStatus(text, cls) {
    statusEl.textContent = text;
    statusEl.className = cls || '';
  }

  function flash(text) {
    setStatus(text, 'bad');
    clearTimeout(flashTimer);

    flashTimer = setTimeout(function () {
      if (joined) {
        setStatus('Terhubung', 'ok');
      }
    }, 3000);
  }

  function show(view) {
    joinView.className =
      'view' + (view === 'join' ? ' on' : '');

    chatView.className =
      'view' + (view === 'chat' ? ' on' : '');
  }

  function showJoin(err) {
    show('join');
    joinErr.textContent = err || '';
  }

  function send(obj) {
    if (ws && ws.readyState === 1) {
      ws.send(JSON.stringify(obj));
      return true;
    }
    return false;
  }

  function connect() {
    clearTimeout(retryTimer);

    if (ws) {
      try {
        ws.onclose = null;
        ws.close();
      } catch (e) {}
    }

    setStatus('Menyambung...', 'warn');

    var proto = location.protocol === 'https:'
      ? 'wss://'
      : 'ws://';

    var sock = new WebSocket(
      proto + location.host + '/ws'
    );

    ws = sock;

    sock.onopen = function () {
      retries = 0;

      send({
        type: 'join',
        username: username,
        last_id: lastId
      });
    };

    sock.onmessage = function (ev) {
      var d;

      try {
        d = JSON.parse(ev.data);
      } catch (e) {
        return;
      }

      handle(d);
    };

    sock.onclose = function () {
      if (ws !== sock) return;

      joined = false;

      if (leaving) return;

      setStatus(
        'Terputus. Menyambung ulang...',
        'bad'
      );

      retries++;

      retryTimer = setTimeout(
        connect,
        Math.min(1000 * Math.pow(1.6, retries), 10000)
      );
    };

    sock.onerror = function () {};
  }

  function handle(d) {
    if (d.type === 'joined') {
      joined = true;
      everJoined = true;
      username = d.username;

      store('lsc_name', username);

      whoEl.textContent = username;
      show('chat');
      setStatus('Terhubung', 'ok');

    } else if (d.type === 'history') {

      if (d.mode === 'latest') {
        resetList();
      }

      addMessages(d.messages || []);

      if (d.mode === 'latest') {
        hasMore = !!d.has_more;
        updateOlder();
      }

    } else if (d.type === 'message') {

      addMessages([d.message]);

    } else if (d.type === 'error') {

      if (
        !joined &&
        d.code === 'username_taken' &&
        everJoined
      ) {
        try {
          ws.close();
        } catch (e) {}

      } else if (!joined) {
        showJoin(d.message || 'Gagal masuk.');

      } else {
        flash(d.message || 'Terjadi kesalahan.');
      }
    }
  }

  function nearBottom() {
    return (
      listEl.scrollHeight -
      listEl.scrollTop -
      listEl.clientHeight
    ) < 80;
  }

  function fmtTime(ts) {
    var d = new Date(ts * 1000);
    var now = new Date();

    var t = d.toLocaleTimeString([], {
      hour: '2-digit',
      minute: '2-digit'
    });

    return d.toDateString() === now.toDateString()
      ? t
      : d.toLocaleDateString() + ' ' + t;
  }

  function renderMsg(m) {
    var row = document.createElement('div');

    var mine = username &&
      m.sender.toLowerCase() === username.toLowerCase();

    row.className = 'row' + (mine ? ' me' : '');

    var bubble = document.createElement('div');
    bubble.className = 'bubble';

    var meta = document.createElement('div');
    meta.className = 'meta';

    var b = document.createElement('b');
    b.textContent = m.sender;

    meta.appendChild(b);

    meta.appendChild(
      document.createTextNode(
        ' · ' + fmtTime(m.ts)
      )
    );

    var text = document.createElement('div');
    text.className = 'text';
    text.textContent = m.text;

    bubble.appendChild(meta);
    bubble.appendChild(text);
    row.appendChild(bubble);

    return row;
  }

  function addMessages(msgs) {
    var fresh = [];

    for (var i = 0; i < msgs.length; i++) {
      var m = msgs[i];

      if (!seen[m.id]) {
        seen[m.id] = 1;
        fresh.push(m);
      }
    }

    if (!fresh.length) return;

    fresh.sort(function (a, b) {
      return a.id - b.id;
    });

    var stick = nearBottom();

    for (var j = 0; j < fresh.length; j++) {
      listEl.appendChild(renderMsg(fresh[j]));

      if (fresh[j].id > lastId) {
        lastId = fresh[j].id;
      }

      if (!oldestId || fresh[j].id < oldestId) {
        oldestId = fresh[j].id;
      }
    }

    if (stick) {
      listEl.scrollTop = listEl.scrollHeight;
    }
  }

  function resetList() {
    var items = listEl.querySelectorAll('.row');

    for (var i = 0; i < items.length; i++) {
      listEl.removeChild(items[i]);
    }

    seen = {};
    lastId = 0;
    oldestId = 0;
    hasMore = false;

    updateOlder();
  }

  function updateOlder() {
    olderBtn.style.display = hasMore
      ? 'block'
      : 'none';
  }

  function loadOlder() {
    if (loadingOlder || !oldestId) return;

    loadingOlder = true;

    fetch('/api/history?limit=50&before=' + oldestId)
      .then(function (r) {
        return r.json();
      })
      .then(function (d) {
        var msgs = d.messages || [];
        var frag = document.createDocumentFragment();

        for (var i = 0; i < msgs.length; i++) {
          if (seen[msgs[i].id]) continue;

          seen[msgs[i].id] = 1;

          frag.appendChild(renderMsg(msgs[i]));

          if (!oldestId || msgs[i].id < oldestId) {
            oldestId = msgs[i].id;
          }
        }

        var prev = listEl.scrollHeight;

        listEl.insertBefore(
          frag,
          olderBtn.nextSibling
        );

        listEl.scrollTop +=
          listEl.scrollHeight - prev;

        hasMore = !!d.has_more;
        updateOlder();
      })
      .catch(function () {
        flash('Gagal memuat riwayat.');
      })
      .then(function () {
        loadingOlder = false;
      });
  }

  function doJoin() {
    var name = nameInput.value
      .replace(/\s+/g, ' ')
      .trim();

    if (name.length < 2 || name.length > 24) {
      joinErr.textContent =
        'Username harus 2-24 karakter.';
      return;
    }

    joinErr.textContent = '';
    username = name;
    leaving = false;

    if (ws && ws.readyState === 1) {
      send({
        type: 'join',
        username: username,
        last_id: lastId
      });
    } else {
      connect();
    }
  }

  joinBtn.addEventListener('click', doJoin);

  nameInput.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') {
      doJoin();
    }
  });

  olderBtn.addEventListener('click', loadOlder);

  form.addEventListener('submit', function (e) {
    e.preventDefault();

    var text = msgInput.value.trim();

    if (!text) return;

    if (send({
      type: 'message',
      text: text
    })) {
      msgInput.value = '';
      listEl.scrollTop = listEl.scrollHeight;
    } else {
      flash('Belum terhubung.');
    }
  });

  leaveBtn.addEventListener('click', function () {
    leaving = true;
    joined = false;
    everJoined = false;

    clearTimeout(retryTimer);

    if (ws) {
      try {
        ws.close();
      } catch (e) {}

      ws = null;
    }

    store('lsc_name', null);
    resetList();

    nameInput.value = '';
    showJoin('');
  });

  document.addEventListener(
    'visibilitychange',
    function () {
      if (
        document.visibilityState === 'visible' &&
        username &&
        !joined &&
        !leaving &&
        (!ws || ws.readyState > 1)
      ) {
        retries = 0;
        connect();
      }
    }
  );

  // Start
  var saved = load('lsc_name');

  if (saved) {
    username = saved;
    nameInput.value = saved;
    whoEl.textContent = saved;

    show('chat');
    connect();

  } else {
    if (/[?&]as=host\b/.test(location.search)) {
      nameInput.value = 'Host';
    }

    showJoin('');
  }
})();
</script>
</body>
</html>
"""

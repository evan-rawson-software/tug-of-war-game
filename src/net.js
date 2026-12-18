// Tug of War demo: co-op rooms over the internet (owner's decision: "Online with a code").
// The host's page keeps the game; the others join with a 4-letter room code and send their actions to it.
// It uses PeerJS (loaded from a CDN in index.html): a free public server only introduces the browsers to each other,
// then they talk directly (WebRTC). No DOM here; run-ui.js draws the room and ui.js the battle.
(function (root) {
  const PREFIX = 'tugofwar-coop-', LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ', MAX = 4;
  const PING = 2000, SILENT = 15000; // seconds of silence before a player counts as gone
  const newCode = () => Array.from({ length: 4 }, () => LETTERS[Math.floor(Math.random() * LETTERS.length)]).join('');
  const cleanCode = s => String(s || '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 4);
  const send = (conn, msg) => { try { if (conn && conn.open) conn.send(JSON.stringify(msg)); } catch (e) { /* a closed channel: the silence check notices */ } };
  const parse = d => { try { return typeof d === 'string' ? JSON.parse(d) : d; } catch (e) { return null; } };
  const errText = err => {
    const t = err && err.type;
    if (t === 'peer-unavailable') return 'No room with that code. Check the code with the host.';
    if (t === 'browser-incompatible') return 'This browser can\'t play co-op. Try Chrome or Safari.';
    if (t === 'network' || t === 'server-error' || t === 'socket-error' || t === 'socket-closed') return 'Couldn\'t reach the co-op server. Check the internet connection and try again.';
    return 'Co-op connection failed' + (t ? ' (' + t + ')' : '') + '. Try again.';
  };
  const peerReady = () => typeof root.Peer === 'function';

  // host: on = { lobby(players), message(p, msg), gone(p), error(text) }
  function host(name, on) {
    if (!peerReady()) { setTimeout(() => on.error('The co-op library didn\'t load. Check the internet connection and reload.'), 0); return null; }
    const s = { host: true, me: 0, code: null, players: [{ name, conn: null, seen: Date.now(), gone: false }], started: false, peer: null, closed: false };
    let tries = 0;
    function open() {
      s.code = newCode();
      const peer = new root.Peer(PREFIX + s.code); s.peer = peer;
      peer.on('open', () => on.lobby(s.players.map(x => x.name), s.code));
      peer.on('error', err => {
        if (err && err.type === 'unavailable-id' && tries++ < 5) { peer.destroy(); open(); return; } // that code is in use: pick another
        if (err && err.type === 'peer-unavailable') return;
        if (!s.started || s.players.length === 1) on.error(errText(err));
      });
      peer.on('connection', conn => {
        conn.on('open', () => {
          if (s.closed) return conn.close();
          if (s.started) { send(conn, { t: 'refused', why: 'started' }); setTimeout(() => conn.close(), 500); return; }
          if (s.players.length >= MAX) { send(conn, { t: 'refused', why: 'full' }); setTimeout(() => conn.close(), 500); return; }
          const pl = { name: 'Player ' + (s.players.length + 1), conn, seen: Date.now(), gone: false };
          s.players.push(pl);
          conn.on('data', d => {
            const m = parse(d); if (!m || pl.gone) return; pl.seen = Date.now();
            if (m.t === 'hello') { pl.name = String(m.name || '').trim().slice(0, 16) || pl.name; lobby(); return; }
            if (m.t === 'pong') return;
            if (m.t === 'bye') { drop(pl); return; }
            on.message(s.players.indexOf(pl), m);
          });
          conn.on('close', () => drop(pl));
          send(conn, { t: 'welcome', p: s.players.indexOf(pl) });
          lobby();
        });
      });
    }
    function lobby() {
      if (s.started) return;
      // a player who left the lobby gives up their seat
      s.players = s.players.filter((x, i) => i === 0 || !x.gone);
      s.players.forEach((x, i) => { if (i && x.conn) send(x.conn, { t: 'welcome', p: i }); });
      const names = s.players.map(x => x.name);
      s.players.forEach((x, i) => { if (i) send(x.conn, { t: 'lobby', names, code: s.code }); });
      on.lobby(names, s.code);
    }
    function drop(pl) {
      const p = s.players.indexOf(pl); if (p < 1 || pl.gone) return;
      pl.gone = true; try { pl.conn.close(); } catch (e) { /* already closed */ }
      if (!s.started) { lobby(); return; }
      on.gone(p);
    }
    const timer = setInterval(() => {
      if (s.closed) return clearInterval(timer);
      const now = Date.now();
      s.players.forEach((x, i) => { if (!i || x.gone) return; send(x.conn, { t: 'ping' }); if (now - x.seen > SILENT) drop(x); });
    }, PING);
    s.setName = n => { s.players[0].name = n; lobby(); };
    s.start = () => { s.started = true; s.players = s.players.filter((x, i) => i === 0 || !x.gone); s.players.forEach((x, i) => { if (i) send(x.conn, { t: 'welcome', p: i }); }); return s.players.map(x => x.name); };
    s.to = (p, msg) => { const x = s.players[p]; if (x && !x.gone && p) send(x.conn, msg); };
    s.all = msg => s.players.forEach((x, i) => { if (i && !x.gone) send(x.conn, msg); });
    s.isGone = p => !!(s.players[p] && s.players[p].gone);
    s.close = () => { if (s.closed) return; s.all({ t: 'closed' }); s.closed = true; clearInterval(timer); setTimeout(() => { try { s.peer.destroy(); } catch (e) { /* ignore */ } }, 300); };
    open();
    return s;
  }

  // a player joining: on = { lobby(names, code), me(p), message(msg), closed(text), error(text) }
  function join(code, name, on) {
    code = cleanCode(code);
    if (code.length !== 4) { setTimeout(() => on.error('Room codes have 4 letters.'), 0); return null; }
    if (!peerReady()) { setTimeout(() => on.error('The co-op library didn\'t load. Check the internet connection and reload.'), 0); return null; }
    const s = { host: false, me: null, code, conn: null, closed: false, seen: Date.now(), peer: null };
    const peer = new root.Peer(); s.peer = peer;
    let opened = false;
    peer.on('error', err => { if (!s.closed) { s.closed = true; on.error(errText(err)); } });
    peer.on('open', () => {
      const conn = peer.connect(PREFIX + code, { reliable: true }); s.conn = conn;
      conn.on('open', () => { opened = true; s.seen = Date.now(); send(conn, { t: 'hello', name }); });
      conn.on('data', d => {
        const m = parse(d); if (!m || s.closed) return; s.seen = Date.now();
        if (m.t === 'ping') { send(conn, { t: 'pong' }); return; }
        if (m.t === 'welcome') { s.me = m.p; on.me(m.p); return; }
        if (m.t === 'lobby') { on.lobby(m.names, m.code); return; }
        if (m.t === 'refused') { s.closed = true; on.error(m.why === 'full' ? 'That room is full (4 players).' : 'That room\'s run has already started.'); return; }
        if (m.t === 'closed') { end('The host closed the room.'); return; }
        on.message(m);
      });
      conn.on('close', () => end(opened ? 'Lost the connection to the host.' : 'Couldn\'t reach that room.'));
    });
    function end(text) { if (s.closed) return; s.closed = true; clearInterval(timer); on.closed(text); try { peer.destroy(); } catch (e) { /* ignore */ } }
    const timer = setInterval(() => {
      if (s.closed) return clearInterval(timer);
      if (Date.now() - s.seen > SILENT) end(opened ? 'Lost the connection to the host.' : 'Couldn\'t reach that room. Check the code.');
    }, PING);
    s.send = msg => send(s.conn, msg);
    s.close = () => { if (s.closed) return; send(s.conn, { t: 'bye' }); s.closed = true; clearInterval(timer); setTimeout(() => { try { peer.destroy(); } catch (e) { /* ignore */ } }, 300); };
    return s;
  }

  root.CoopNet = { host, join, cleanCode, MAX };
})(typeof window !== 'undefined' ? window : globalThis);

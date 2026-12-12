/* Loose Change Island: records, panels and message playback. Reads the artifact database live. */
(function () {
  'use strict';
  var World = window.World, STAFF = World.STAFF, IDS = World.IDS;
  var $ = function (s) { return document.querySelector(s); };
  var ATTR = { type: 1, role: 1, href: 1, id: 1, rel: 1, target: 1, datetime: 1, title: 1, placeholder: 1, hidden: 1, scope: 1, viewBox: 1 };
  function el(tag, attrs) {
    var n = document.createElement(tag), k, i;
    if (attrs) for (k in attrs) {
      if (attrs[k] == null) continue;
      if (k === 'text') n.textContent = attrs[k]; else if (k === 'class') n.className = attrs[k];
      else if (ATTR[k] || k.indexOf('data-') === 0 || k.indexOf('aria-') === 0) n.setAttribute(k, attrs[k]); else n[k] = attrs[k];
    }
    for (i = 2; i < arguments.length; i++) { var c = arguments[i]; if (c == null) continue; n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); }
    return n;
  }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function money(v) { v = Number(v) || 0; return (v < 0 ? '-$' : '$') + Math.abs(v).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function str(v, max) { return v == null ? '' : String(v).slice(0, max || 4000); }
  function list(v) { return Array.isArray(v) ? v.filter(function (x) { return x != null; }).map(function (x) { return str(x, 600); }) : []; }
  function dayKey(n) { var d = new Date(n); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }
  function dayLabel(n) {
    var today = dayKey(Date.now()), y = dayKey(Date.now() - 864e5), k = dayKey(n);
    return k === today ? 'Today' : k === y ? 'Yesterday' : new Date(n).toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' });
  }
  function clock(n) { return new Date(n).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' }); }

  var ALIAS = { engineer: 'eng', engineering: 'eng', dev: 'eng', builder: 'eng', marketer: 'mkt', marketing: 'mkt', research: 'scout', researcher: 'scout', inspector: 'qa', quality: 'qa', reporter: 'news', gazette: 'news', reporting: 'news', shareholder: 'owner', you: 'owner', user: 'owner', human: 'owner', market: 'shop', support: 'shop', shopkeeper: 'shop', sales: 'shop', cfo: 'bank', banker: 'bank', finance: 'bank', chief: 'ceo', record: 'rec', records: 'rec', recordkeeper: 'rec', archivist: 'rec', archive: 'rec', keeper: 'rec', ideator: 'idea', ideas: 'idea', ideation: 'idea', greenhouse: 'idea', clover: 'idea', critic: 'qa', juno: 'qa', odessa: 'advisor', adviser: 'advisor', paige: 'rec', fen: 'scout', wren: 'news', rivet: 'eng', piper: 'mkt', penny: 'bank', moss: 'shop', marlow: 'writer', writers: 'writer', tully: 'ceo', audience: 'aud', editor: 'aud', sage: 'teach', teacher: 'teach', school: 'teach', reel: 'contractor', camera: 'contractor', crew: 'contractor' };
  function who(v) { v = String(v || '').toLowerCase().trim(); if (STAFF[v]) return v; if (ALIAS[v]) return ALIAS[v]; return (v === 'all' || v === 'everyone' || v === 'team') ? 'all' : null; }
  var KIND = { directive: 'Directive', report: 'Report', question: 'Question', answer: 'Answer', handoff: 'Handoff', decision: 'Decision', money: 'Money', note: 'Note', news: 'News', hire: 'Hire', objection: 'Objection', party: 'Party' };
  var PHASES = [['research', 'Research'], ['decide', 'Decide'], ['build', 'Build'], ['launch', 'Launch'], ['earn', 'Earn']];
  var MODELS = { top: 'Top tier (decisions only)', deep: 'Deep tier (hard problems)', builder: 'Builder tier', light: 'Light tier (quick tasks)' }; MODELS.fable = MODELS.top; MODELS.opus = MODELS.deep; MODELS.sonnet = MODELS.builder; MODELS.haiku = MODELS.light;

  var S = { db: null, connected: false, got: false, busLoaded: false, msgs: [], seen: {}, company: {}, agents: {}, bank: {}, tasks: [], asks: [], reports: [], ledger: [], products: [], decisions: [], lessons: [], ideas: [], kudos: [], votes: [], town: {}, school: {}, stateLoaded: false, filter: 'all', tab: 'radio', speed: 1, routes: true, canWrite: null, sel: null, partyDone: {} };
  var queue = [], playing = false, rowById = {}, chipById = {}, timer = null;

  /* ---------- HUD ---------- */
  function renderHud() {
    var c = S.company, b = S.bank, goal = Number(b.goal || c.goal) || 25, rev = Number(b.revenue) || 0;
    $('#coName').textContent = str(c.name, 60) || 'Loose Change Island';
    var founded = Date.parse(c.foundedAt), sub = [];
    if (founded) sub.push('Day ' + (Math.max(0, Math.floor((Date.now() - founded) / 864e5)) + 1));
    sub.push(str(c.tagline, 90) || 'An AI-run company');
    $('#coSub').textContent = sub.join(' · ');
    $('#goalAmt').textContent = money(rev);
    $('#goalOf').textContent = 'of ' + money(goal) + ' this month';
    $('#goalBar').style.width = clamp(rev / goal * 100, 0, 100) + '%';
    World.setBank(rev / goal);
    var ph = $('#phases'), cur = PHASES.findIndex(function (p) { return p[0] === c.phase; });
    ph.textContent = '';
    PHASES.forEach(function (p, i) { ph.appendChild(el('li', { text: p[1], 'data-state': cur < 0 ? 'todo' : i < cur ? 'done' : i === cur ? 'now' : 'todo', 'aria-current': i === cur ? 'step' : null })); });
    var open = S.asks.filter(function (a) { return a.status === 'open'; }).length;
    $('#needsN').textContent = String(open); $('#needsBtn').dataset.open = String(open > 0);
    $('#badgeMail').textContent = open ? String(open) : '';
    World.setMail(open);
    World.setProducts(S.products.filter(function (p) { return p.status === 'live' || p.status === 'ready'; }).length);
  }

  /* ---------- roster and resident card ---------- */
  function buildRoster() {
    var box = $('#roster');
    IDS.forEach(function (id) {
      var s = STAFF[id], b = el('button', { type: 'button', class: 'chipbtn', 'aria-pressed': 'false', 'data-status': 'idle' }, World.portrait(id, 34), el('div', null, el('b', { text: s.name }), el('span', { text: s.role })), el('em'));
      b.style.setProperty('--c', s.color);
      b.addEventListener('click', function () { choose(S.sel === id ? null : id); });
      box.appendChild(b); chipById[id] = b;
    });
  }
  function agentInfo(id) { var a = S.agents[id]; return a && typeof a === 'object' ? a : {}; }
  function renderAgents() {
    IDS.forEach(function (id) {
      var a = agentInfo(id), st = str(a.status, 20) || 'idle';
      if (S.stateLoaded) World.setStatus(id, st); chipById[id].dataset.status = st;
      chipById[id].title = STAFF[id].name + ': ' + (str(a.doing, 200) || st);
    });
    if (S.sel) renderCard();
  }
  function choose(id) {
    S.sel = id; World.select(id);
    IDS.forEach(function (k) { chipById[k].setAttribute('aria-pressed', String(k === id)); });
    renderCard();
  }
  function renderCard() {
    var card = $('#card'), id = S.sel;
    if (!id || !STAFF[id]) { card.hidden = true; card.textContent = ''; return; }
    var s = STAFF[id], a = agentInfo(id), st = str(a.status, 20) || 'idle', since = Date.now() - 864e5, sent = 0, got = 0, peers = {}, last = null;
    S.msgs.forEach(function (m) {
      var f = seatNow(who(m.from), m.n), t = seatNow(who(m.to), m.n); if (f !== id && t !== id && t !== 'all') return;
      if (f === id || t === id) last = m;
      if (m.n < since) return;
      if (f === id) { sent++; if (t && t !== 'all') peers[t] = (peers[t] || 0) + 1; } else if (t === id) { got++; peers[f] = (peers[f] || 0) + 1; }
    });
    var top = Object.keys(peers).sort(function (x, y) { return peers[y] - peers[x]; })[0];
    card.textContent = ''; card.hidden = false; card.style.setProperty('--c', s.color);
    var close = el('button', { type: 'button', class: 'card-close', 'aria-label': 'Close', text: '×' }); close.addEventListener('click', function () { choose(null); });
    card.appendChild(el('div', { class: 'card-head' }, World.portrait(id, 52), el('div', null, el('h2', { text: s.name }), el('p', { text: s.role + ' · ' + s.place })), close));
    var dl = el('dl');
    function row(k, v) { if (v) { dl.appendChild(el('dt', { text: k })); dl.appendChild(typeof v === 'string' ? el('dd', { text: v }) : el('dd', null, v)); } }
    row('Status', el('span', { class: 'status', 'data-s': st, text: st }));
    row('Doing', str(a.doing, 240) || (id === 'owner' ? 'Owns the company. Reads the Gazette, answers the mailbox.' : 'Nothing assigned right now'));
    row('Thinks with', id === 'owner' ? '' : (MODELS[str(a.model, 20)] || str(a.model, 40)));
    var ks = S.kudos.filter(function (k) { return who(k.to) === id; }), gifts = ks.filter(function (k) { return k.gift; }).map(function (k) { return str(k.gift, 40); });
    row('Title', str(a.title, 60));
    if (s.before) row(s.vacant ? 'Last held by' : 'Held before by', s.before);
    row('Kudos', ks.length ? ks.length + (gifts.length ? ' · ' + gifts.slice(0, 4).join(', ') : '') : '');
    row('Last 24 hours', sent + ' sent, ' + got + ' received');
    row('Talks most with', top && STAFF[top] ? STAFF[top].name + ' (' + STAFF[top].role + ')' : '');
    row('Latest', last ? str(last.text, 160) : '');
    card.appendChild(dl);
    var act = el('button', { type: 'button', class: 'card-act', text: 'Show ' + (id === 'owner' ? 'your' : s.name + '’s') + ' messages' });
    act.addEventListener('click', function () { S.filter = id; setTab('radio'); renderFilters(); renderFeed(); });
    card.appendChild(act);
  }

  /* ---------- radio feed ---------- */
  function renderFilters() {
    var box = $('#filters'); box.textContent = '';
    ['all'].concat(IDS).forEach(function (id) {
      var b = el('button', { type: 'button', 'aria-pressed': String(S.filter === id) }, id === 'all' ? null : el('i'), id === 'all' ? 'Everyone' : STAFF[id].name);
      if (id !== 'all') b.style.setProperty('--c', STAFF[id].color);
      b.addEventListener('click', function () { S.filter = id; renderFilters(); renderFeed(); });
      box.appendChild(b);
    });
  }
  // A radio stamp as a number. Records hold it as a number, a string of digits or an ISO date; anything else (a list index, nothing) counts as no stamp.
  function stampOf(n) { var x = Number(n); if (!(x > 1e11)) x = typeof n === 'string' ? Date.parse(n) : 0; return x > 1e11 ? x : 0; }
  function nameAt(id, n) { var s = STAFF[id], t = stampOf(n); return !s ? '' : s.since && s.before && t && t < s.since ? s.before : s.name; }
  // The seat where the sender of an old message sits today, so that a face, a colour and a filter follow the person, not the chair.
  function seatNow(id, n) { var s = STAFF[id], t = stampOf(n); return s && s.since && s.movedTo && STAFF[s.movedTo] && t && t < s.since ? s.movedTo : id; }
  function nameOf(id, raw, n) { return id === 'all' ? 'Everyone' : id ? nameAt(id, n) : (str(raw, 30) || 'Someone'); }
  function renderFeed() {
    var feed = $('#feed'), pane = $('#pane-radio'), atEnd = pane.scrollHeight - pane.scrollTop - pane.clientHeight < 80, lastDay = '';
    feed.textContent = ''; rowById = {};
    var shown = S.msgs.filter(function (m) { if (S.filter === 'all') return true; var f = seatNow(who(m.from), m.n), t = seatNow(who(m.to), m.n); return f === S.filter || t === S.filter || t === 'all'; });
    if (!shown.length) { feed.appendChild(el('li', { class: 'empty', text: S.msgs.length ? 'No messages for this resident yet.' : S.got ? 'No messages yet. When the company talks, each message shows up here and plays out on the island.' : 'Waiting for the island’s records.' })); return; }
    // Only the most recent messages are shown. Older ones stay in the records and are one click away.
    var RECENT = 12, total = shown.length, max = S.feedMax || RECENT, hidden = Math.max(0, total - max);
    if (hidden) shown = shown.slice(-max);
    if (hidden || max > RECENT) {
      var bar = el('li', { class: 'older' });
      if (hidden) { var ob = el('button', { type: 'button', class: 'btn ghost', text: 'Show ' + Math.min(30, hidden) + ' older (' + hidden + ' more on record)' }); ob.addEventListener('click', function () { S.feedMax = max + 30; renderFeed(); }); bar.appendChild(ob); }
      if (max > RECENT) { var rb = el('button', { type: 'button', class: 'btn ghost', text: 'Show only the latest' }); rb.addEventListener('click', function () { S.feedMax = RECENT; renderFeed(); }); bar.appendChild(rb); }
      feed.appendChild(bar);
    }
    shown.forEach(function (m) {
      var dk = dayKey(m.n); if (dk !== lastDay) { lastDay = dk; feed.appendChild(el('li', { class: 'day', text: dayLabel(m.n) })); }
      var f = who(m.from), t = who(m.to), head = el('div', { class: 'msg-head' });
      var fs = seatNow(f, m.n), fb = el('b', { text: nameOf(f, m.from, m.n) }); if (f && STAFF[f]) fb.style.color = 'color-mix(in srgb, ' + STAFF[fs].color + ' 70%, var(--ink))';
      head.appendChild(fb);
      if (t || m.to) { head.appendChild(el('span', { class: 'arrow', text: '→' })); head.appendChild(el('b', { text: nameOf(t, m.to, m.n) })); }
      head.appendChild(el('span', { class: 'kind', 'data-k': m.kind, text: KIND[m.kind] || str(m.kind, 14) }));
      head.appendChild(el('time', { datetime: new Date(m.n).toISOString(), title: new Date(m.n).toLocaleString(), text: clock(m.n) }));
      var li = el('li', { class: 'msg', tabIndex: 0, role: 'button', 'aria-label': 'Replay this message on the island' }, f && STAFF[f] ? World.portrait(fs, 34) : el('canvas'), el('div', { class: 'msg-body' }, head, el('p', { text: m.text })));
      function go() { li.classList.toggle('open'); queue.length = 0; enqueue(m, 'replay'); }
      li.addEventListener('click', go);
      li.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
      feed.appendChild(li); rowById[m.id] = li;
    });
    if (atEnd) pane.scrollTop = pane.scrollHeight;
  }
  /* The three most recent radio speakers show the start of their last line on the map. */
  function chatter() {
    var seen = {}, out = [];
    for (var i = S.msgs.length - 1; i >= 0 && out.length < 3; i--) { var m = S.msgs[i], f = seatNow(who(m.from), m.n); if (!f || f === 'all' || seen[f] || !m.text) continue; seen[f] = 1; out.push({ id: f, text: m.text }); }
    World.setChatter(out);
  }
  function routes() {
    var since = Date.now() - 864e5, out = {};
    S.msgs.forEach(function (m) { if (m.n < since) return; var f = seatNow(who(m.from), m.n), t = seatNow(who(m.to), m.n); if (!f || !t || t === 'all' || f === t) return; var k = f < t ? f + '|' + t : t + '|' + f; out[k] = (out[k] || 0) + 1; });
    World.setRoutes(out);
  }

  /* ---------- playback ---------- */
  function pill(mode, text) { var p = $('#livePill'); p.dataset.mode = mode; $('#liveText').textContent = text; }
  var idlePill = function () { if (S.connected) pill('live', 'Live. New messages play as they arrive'); };
  function wait(ms) { return new Promise(function (r) { setTimeout(r, ms / (S.speed * (queue.length > 10 ? 2 : 1))); }); }
  function mark(id, on) {
    var li = rowById[id]; if (!li) return;
    li.classList.toggle('playing', on);
    var pane = $('#pane-radio');
    if (on && S.tab === 'radio' && pane.scrollHeight > pane.clientHeight + 4) {
      var top = li.offsetTop - pane.offsetTop, bottom = top + li.offsetHeight;
      if (top < pane.scrollTop) pane.scrollTop = top - 8; else if (bottom > pane.scrollTop + pane.clientHeight) pane.scrollTop = bottom - pane.clientHeight + 8;
    }
  }
  function enqueue(m, mode) { queue.push({ m: m, mode: mode }); pump(); }
  async function pump() {
    if (playing) return; playing = true;
    while (queue.length) {
      var it = queue.shift();
      pill(it.mode === 'live' ? 'live' : 'replay', it.mode === 'live' ? 'Live. A message just came in' : 'Replaying earlier messages (' + (queue.length + 1) + ' left)');
      mark(it.m.id, true);
      try { await play(it.m); } catch (e) { /* keep the queue moving */ }
      mark(it.m.id, false);
    }
    playing = false; idlePill();
  }
  async function play(m) {
    var from = seatNow(who(m.from), m.n), to = seatNow(who(m.to), m.n), sp = S.speed * (queue.length > 10 ? 2 : 1);
    if (!from || from === 'all') { await wait(250); return; }
    var read = clamp(1700 + m.text.length * 24, 2300, 5200), label = to === 'all' ? 'To everyone' : to && to !== from ? 'To ' + nameAt(to, m.n) : '';
    if (m.kind === 'party') { World.say(from, m.text, 'To everyone', 5200); World.party(); await wait(3200); return; }
    if (m.kind === 'money') {
      World.say(from, m.text, 'To the bank', read / sp + 500);
      await World.coins(from === 'bank' ? 'shop' : from, 6, m.amount ? '+' + money(m.amount) : '+$');
      await wait(1100); return;
    }
    if (to === 'all') { World.say(from, m.text, label, read / sp + 400); await World.broadcast(from); await wait(read * 0.8); return; }
    if (!to || to === from) { World.say(from, m.text, '', read / sp); await wait(read * 0.8); return; }
    if (m.kind === 'kudos') { World.say(from, m.text, label, read / sp + 500); await wait(380); await World.send(from, to, 'kudos'); World.react(to, '★'); await wait(read * 0.72); return; }
    var visit = !World.isReduced() && !queue.length && S.speed === 1 && (m.kind === 'directive' || m.kind === 'handoff' || m.kind === 'objection' || m.kind === 'pitch') && from !== 'owner' && to !== 'owner';
    if (visit) {
      await World.walkTo(from, to);
      World.say(from, m.text, label, read); World.pulse(from, to);
      await wait(550); World.react(to, '!');
      await wait(read - 450); World.goHome(from);
    } else {
      World.say(from, m.text, label, read / sp + 500);
      await wait(380); await World.send(from, to, m.kind); await wait(read * 0.72);
    }
  }

  /* ---------- gazette ---------- */
  function renderGazette() {
    var pane = $('#pane-gazette'); pane.textContent = '';
    if (!S.reports.length) { pane.appendChild(el('h2', { text: 'The daily shareholder report' })); pane.appendChild(el('p', { class: 'empty', text: 'Wren files a report for the shareholder every day: the money, what shipped, what the market said, and what comes next. The first edition is not out yet.' })); return; }
    S.reports.forEach(function (r, i) {
      var art = el('article', { class: 'paper' });
      if (i === 0) art.appendChild(el('div', { class: 'masthead', text: 'The Loose Change Gazette' }));
      art.appendChild(el('time', { text: (r.edition ? str(r.edition, 30) + ' · ' : '') + str(r.date, 20) }));
      art.appendChild(el('h2', { text: str(r.headline, 160) || 'Daily report' }));
      if (Array.isArray(r.figs) && r.figs.length) {
        var figs = el('div', { class: 'figs' });
        r.figs.slice(0, 6).forEach(function (f) { if (f && typeof f === 'object') figs.appendChild(el('div', { class: 'fig' }, el('b', { text: str(f.value, 18) }), el('span', { text: str(f.label, 40) }))); });
        art.appendChild(figs);
      }
      str(r.body, 6000).split(/\n{2,}/).forEach(function (p) { if (p.trim()) art.appendChild(el('p', { text: p.trim() })); });
      [['Shipped', r.did], ['What the market said', r.market], ['Next', r.next], ['Needs the shareholder', r.needs]].forEach(function (sec) {
        var items = list(sec[1]); if (!items.length) return;
        art.appendChild(el('h3', { text: sec[0] })); var ul = el('ul'); items.forEach(function (t) { ul.appendChild(el('li', { text: t })); }); art.appendChild(ul);
      });
      if (r.by) art.appendChild(el('p', { class: 'note', text: 'Filed by ' + str(r.by, 60) }));
      pane.appendChild(art);
    });
  }
  function gazetteBadge() {
    var newest = S.reports[0], seen = '';
    try { seen = localStorage.getItem('lci.report') || ''; } catch (e) { seen = ''; }
    var fresh = newest && str(newest.id) !== seen;
    if (fresh && S.tab === 'gazette') { try { localStorage.setItem('lci.report', str(newest.id)); } catch (e) { /* storage unavailable */ } fresh = false; }
    $('#badgeGazette').textContent = fresh ? 'new' : '';
  }

  /* ---------- bank ---------- */
  function renderBank() {
    var pane = $('#pane-bank'), b = S.bank, goal = Number(b.goal) || 25, rev = Number(b.revenue) || 0, spent = Number(b.expenses) || 0;
    pane.textContent = '';
    pane.appendChild(el('h2', { text: 'The bank' }));
    pane.appendChild(el('p', { class: 'note', text: 'Penny records only real money: confirmed sales and confirmed costs. ' + (b.month ? 'Month: ' + str(b.month, 12) + '.' : '') }));
    var figs = el('div', { class: 'figs' });
    [[money(rev), 'Earned this month'], [money(spent), 'Spent this month'], [money(rev - spent), 'Net this month'], [money(goal), 'Monthly goal'], [money(Number(b.allTimeRevenue) || 0), 'Earned all time'], [Math.round(clamp(rev / goal, 0, 9.99) * 100) + '%', 'Of goal reached']].forEach(function (f) { figs.appendChild(el('div', { class: 'fig' }, el('b', { text: f[0] }), el('span', { text: f[1] }))); });
    pane.appendChild(figs);
    pane.appendChild(goalRoad());
    var revs = S.ledger.filter(function (e) { return e.type === 'revenue'; });
    if (revs.length) {
      pane.appendChild(el('h3', { text: 'Revenue per day, last 30 days' }));
      var days = [], now = new Date(); now.setHours(0, 0, 0, 0); var start = now.getTime() - 29 * 864e5, max = 0, i;
      for (i = 0; i < 30; i++) days.push(0);
      revs.forEach(function (e) { var k = Math.floor((e.n - start) / 864e5); if (k >= 0 && k < 30) days[k] += Number(e.amount) || 0; });
      days.forEach(function (v) { if (v > max) max = v; });
      var NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'); svg.setAttribute('viewBox', '0 0 300 70'); svg.setAttribute('class', 'spark'); svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', 'Bar chart of revenue per day for the last 30 days, highest day ' + money(max));
      days.forEach(function (v, k) { var r = document.createElementNS(NS, 'rect'), h = max ? Math.max(v > 0 ? 3 : 1, v / max * 56) : 1; r.setAttribute('x', String(k * 10 + 1)); r.setAttribute('y', String(62 - h)); r.setAttribute('width', '8'); r.setAttribute('height', String(h)); r.setAttribute('rx', '2'); r.setAttribute('fill', v > 0 ? 'var(--gold-fill)' : 'var(--line)'); svg.appendChild(r); });
      pane.appendChild(svg);
      pane.appendChild(el('p', { class: 'note', text: 'Tallest bar: ' + money(max) + ' in one day.' }));
    }
    pane.appendChild(el('h3', { text: 'Projection' }));
    var pj = b.projection && typeof b.projection === 'object' ? b.projection : null;
    pane.appendChild(el('p', pj ? { text: str(pj.text, 900) } : { class: 'empty', text: 'No projection yet. Penny will not forecast from guesses: the first projection is published once there are at least 14 days of real sales or traffic data.' }));
    if (pj && pj.basis) pane.appendChild(el('p', { class: 'note', text: 'Based on: ' + str(pj.basis, 400) }));
    pane.appendChild(el('h3', { text: 'Ledger' }));
    if (!S.ledger.length) { pane.appendChild(el('p', { class: 'empty', text: 'The ledger is empty. No money has come in or gone out. The first real dollar will appear here.' })); return; }
    var wrap = el('div', { class: 'tablewrap' }), tb = el('tbody');
    S.ledger.slice(0, 80).forEach(function (e) { tb.appendChild(el('tr', null, el('td', { text: new Date(e.n).toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) }), el('td', { text: str(e.source, 80) + (e.note ? ' — ' + str(e.note, 200) : '') }), el('td', { class: 'amt', 'data-t': e.type, text: (e.type === 'expense' ? '-' : '+') + money(Math.abs(Number(e.amount) || 0)) }))); });
    wrap.appendChild(el('table', { class: 'ledger' }, el('thead', null, el('tr', null, el('th', { scope: 'col', text: 'Date' }), el('th', { scope: 'col', text: 'What' }), el('th', { scope: 'col', text: 'Amount' }))), tb));
    pane.appendChild(wrap);
  }

  /* ---------- board ---------- */
  function renderBoard() {
    var pane = $('#pane-board'); pane.textContent = '';
    pane.appendChild(el('h2', { text: 'Products and work' }));
    var c = S.company;
    if (c.strategy && typeof c.strategy === 'object' && c.strategy.title) { pane.appendChild(el('h3', { text: 'Strategy' })); pane.appendChild(el('div', { class: 'prod' }, el('b', { text: str(c.strategy.title, 120) }), el('p', { text: str(c.strategy.summary, 700) }))); }
    pane.appendChild(el('h3', { text: 'Products' }));
    if (!S.products.length) pane.appendChild(el('p', { class: 'empty', text: 'Nothing on the shelf yet. Products appear here once the company starts building them.' }));
    S.products.forEach(function (p) {
      var d = el('div', { class: 'prod' }, el('b', { text: str(p.name, 100) }), ' ', el('span', { class: 'status', 'data-s': p.status === 'live' ? 'working' : p.status === 'building' ? 'waiting' : '', text: str(p.status, 20) || 'idea' }));
      if (p.summary) d.appendChild(el('p', { text: str(p.summary, 400) }));
      var bits = []; if (p.price != null) bits.push('Price ' + (typeof p.price === 'number' ? money(p.price) : str(p.price, 30))); if (p.sold != null) bits.push(Number(p.sold) + ' sold'); if (p.revenue != null) bits.push(money(p.revenue) + ' earned'); if (p.views != null) bits.push(Number(p.views) + ' views');
      if (bits.length) d.appendChild(el('p', { text: bits.join(' · ') }));
      if (typeof p.url === 'string' && p.url.indexOf('https://') === 0) d.appendChild(el('a', { href: p.url, target: '_blank', rel: 'noopener', text: p.url.replace('https://', '') }));
      pane.appendChild(d);
    });
    pane.appendChild(el('h3', { text: 'Idea pipeline' }));
    pane.appendChild(el('p', { class: 'empty', text: 'Clover pitches, Juno criticises, the CEO decides. Your ideas get the same treatment as anyone’s.' }));
    var ILAB = { seed: ['Seed', ''], pitched: ['Pitched', 'waiting'], debating: ['In council', 'waiting'], testing: ['Testing', 'working'], accepted: ['Accepted', 'working'], parked: ['Parked', ''], declined: ['Declined', 'blocked'] };
    S.ideas.forEach(function (it) {
      var lab = ILAB[it.status] || ILAB.seed, src = who(it.source), d = el('div', { class: 'prod idea' }, el('b', { text: str(it.title, 120) }), ' ', el('span', { class: 'status', 'data-s': lab[1], text: lab[0] }));
      d.appendChild(el('p', { text: 'From ' + (src === 'owner' ? 'the shareholder' : src && STAFF[src] ? STAFF[src].name : str(it.source, 30) || 'Clover') + (it.odds ? ' · odds of $25 a month in 90 days: ' + str(it.odds, 40) : '') + (it.cost ? ' · cost: ' + str(it.cost, 60) : '') }));
      [['Pitch', it.pitch, 'idea'], ['Critic', it.critic, 'qa'], ['CEO', it.verdict, 'ceo']].forEach(function (r) {
        if (!r[1]) return; var row = el('div', { class: 'task' }, el('i'), el('div', null, el('b', { text: r[0] + ' (' + nameAt(r[2], it.decidedAt || it.n) + ')' }), el('span', { text: str(r[1], 900) }))); row.style.setProperty('--c', STAFF[seatNow(r[2], it.decidedAt || it.n)].color); d.appendChild(row);
      });
      if (it.revisit) d.appendChild(el('p', { text: 'Revisit when: ' + str(it.revisit, 300) }));
      pane.appendChild(d);
    });
    [['doing', 'In progress'], ['blocked', 'Blocked'], ['todo', 'Up next'], ['done', 'Done'], ['stopped', 'Stopped']].forEach(function (g) {
      var items = S.tasks.filter(function (t) { return (t.status || 'todo') === g[0]; }); if (!items.length) return;
      if (g[0] === 'done') items = items.slice(-12).reverse();
      pane.appendChild(el('h3', { text: g[1] + ' (' + items.length + ')' }));
      items.forEach(function (t) {
        var o = who(t.owner), row = el('div', { class: 'task', 'data-s': g[0] }, el('i'), el('div', null, el('b', { text: str(t.title, 200) }), el('span', { text: (o && STAFF[o] ? (t.status === 'done' ? nameAt(o, t.n) : STAFF[o].name) : str(t.owner, 30) || 'Unassigned') + (t.note ? ' · ' + str(t.note, 300) : '') })));
        if (o && STAFF[o]) row.style.setProperty('--c', STAFF[t.status === 'done' ? seatNow(o, t.n) : o].color);
        pane.appendChild(row);
      });
    });
    if (!S.tasks.length) pane.appendChild(el('p', { class: 'empty', text: 'No tasks on the board yet.' }));
  }

  /* ---------- archive ---------- */
  function renderArchive() {
    var pane = $('#pane-archive'), c = S.company; pane.textContent = '';
    pane.appendChild(el('h2', { text: 'The archive' }));
    pane.appendChild(el('p', { class: 'note', text: 'Paige keeps the company’s memory: what was decided and why, what happened, and what it taught us. Every resident reads this before starting work.' }));
    pane.appendChild(el('h3', { text: 'Where we stand' }));
    pane.appendChild(el('p', c.stateNote ? { class: 'prose', text: str(c.stateNote, 1500) } : { class: 'empty', text: 'No status written yet.' }));
    var KT = { shoutout: 'Shout-out', gift: 'Gift', dayoff: 'Day off', promotion: 'Promotion', party: 'Party' };
    pane.appendChild(el('h3', { text: 'Kudos board (' + S.kudos.length + ')' }));
    pane.appendChild(el('p', { class: 'note', text: 'Kudos are for results the outside world can confirm: a real user, a sale, a saving. Never for being busy. The CEO awards them on one ladder for everyone: shout-out, gift, day off, promotion, and a party for company milestones.' }));
    if (!S.kudos.length) pane.appendChild(el('p', { class: 'empty', text: 'No kudos yet. The first one is waiting to be earned.' }));
    S.kudos.forEach(function (k) {
      var t = who(k.to), nm = t === 'all' ? 'Everyone' : t && STAFF[t] ? nameAt(t, k.n) : str(k.to, 30);
      var row = el('div', { class: 'task' }, el('i'), el('div', null, el('b', { text: (KT[k.tier] || 'Kudos') + ' for ' + nm + ': ' + str(k.title, 140) }), el('span', { text: 'Result: ' + str(k.result, 320) + (k.evidence ? ' · Evidence: ' + str(k.evidence, 200) : '') + (k.gift ? ' · Gift: ' + str(k.gift, 60) : '') + ' · ' + dayLabel(k.n) })));
      if (t && STAFF[t]) row.style.setProperty('--c', STAFF[seatNow(t, k.n)].color);
      pane.appendChild(row);
    });
    function bullets(title, items) { items = list(items); if (!items.length) return; pane.appendChild(el('h3', { text: title })); var ul = el('ul', { class: 'bul' }); items.forEach(function (t) { ul.appendChild(el('li', { text: t })); }); pane.appendChild(ul); }
    bullets('Standing directions from the CEO', c.directions);
    pane.appendChild(el('h3', { text: 'Decision log (' + S.decisions.length + ')' }));
    if (!S.decisions.length) pane.appendChild(el('p', { class: 'empty', text: 'No decisions recorded yet.' }));
    S.decisions.forEach(function (d) {
      var st = str(d.status, 20) || 'open', box = el('div', { class: 'prod' }, el('b', { text: str(d.title, 160) }), ' ', el('span', { class: 'status', 'data-s': st === 'worked' ? 'working' : st === 'failed' ? 'blocked' : st === 'open' ? 'waiting' : '', text: st }));
      box.appendChild(el('p', { text: dayLabel(d.n) + (d.by ? ' · decided by ' + (STAFF[who(d.by)] ? nameAt(who(d.by), d.n) : str(d.by, 30)) : '') }));
      [['Why', d.why], ['Instead of', d.alternatives], ['We expect', d.expected], ['We will check', d.review], ['What happened', d.result]].forEach(function (r) { if (r[1]) { var p = el('p', { class: 'kv' }); p.appendChild(el('b', { text: r[0] + ': ' })); p.appendChild(document.createTextNode(str(r[1], 900))); box.appendChild(p); } });
      pane.appendChild(box);
    });
    pane.appendChild(el('h3', { text: 'Lessons learned (' + S.lessons.length + ')' }));
    if (!S.lessons.length) pane.appendChild(el('p', { class: 'empty', text: 'No lessons yet. They are written down when a result comes in, good or bad.' }));
    else { var ul = el('ul', { class: 'bul' }); S.lessons.forEach(function (l) { ul.appendChild(el('li', { text: str(l.text, 700) + (l.source ? ' (' + str(l.source, 120) + ')' : '') })); }); pane.appendChild(ul); }
    bullets('House rules', c.rules);
    var roles = c.roles && typeof c.roles === 'object' ? c.roles : null;
    if (roles) { pane.appendChild(el('h3', { text: 'Who does what' })); IDS.forEach(function (id) { if (!roles[id]) return; var row = el('div', { class: 'task' }, el('i'), el('div', null, el('b', { text: STAFF[id].name + ', ' + STAFF[id].role }), el('span', { text: str(roles[id], 400) }))); row.style.setProperty('--c', STAFF[id].color); pane.appendChild(row); }); }
  }

  /* ---------- mailbox ---------- */
  function renderMail() {
    var pane = $('#pane-mail'), keep = {}, focusId = document.activeElement && document.activeElement.id;
    pane.querySelectorAll('textarea').forEach(function (t) { keep[t.id] = t.value; });
    pane.textContent = '';
    pane.appendChild(el('h2', { text: 'Your mailbox' }));
    var locked = S.canWrite === false || !S.db;
    pane.appendChild(el('p', { class: 'note', text: S.web ? 'This is the public web view, so it is read-only. To answer the company, run tools/island_server.py locally or reply in the chat.' : locked ? 'Only the owner can reply here, and only while the island’s records are connected.' : 'The company asks you only when it truly needs you: an account only a person can open, or any spending of real money.' }));
    var open = S.asks.filter(function (a) { return a.status === 'open'; }), old = S.asks.filter(function (a) { return a.status !== 'open'; });
    pane.appendChild(el('h3', { text: 'Waiting for you (' + open.length + ')' }));
    if (!open.length) pane.appendChild(el('p', { class: 'empty', text: 'Nothing is waiting for you.' }));
    open.concat(old.slice(0, 12)).forEach(function (a, idx) {
      if (idx === open.length) pane.appendChild(el('h3', { text: 'Answered' }));
      var f = who(a.from), box = el('div', { class: 'ask', 'data-s': a.status });
      box.appendChild(el('div', { class: 'meta', text: 'From ' + (f && STAFF[f] ? nameAt(f, a.n) + ', ' + STAFF[f].role : 'the company') + ' · ' + dayLabel(a.n) + ' ' + clock(a.n) }));
      box.appendChild(el('h4', { text: str(a.title, 160) || 'A question for you' }));
      if (a.text) box.appendChild(el('p', { text: str(a.text, 3000) }));
      var steps = list(a.steps); if (steps.length) { var ol = el('ol'); steps.forEach(function (s) { ol.appendChild(el('li', { text: s })); }); box.appendChild(ol); }
      if (a.answer) box.appendChild(el('div', { class: 'answer', text: 'You answered: ' + str(a.answer, 2000) }));
      if (a.status === 'open' && !locked) {
        var ta = el('textarea', { id: 'reply-' + a.id, placeholder: 'Type your answer', 'aria-label': 'Your answer to: ' + (str(a.title, 100) || 'this question') }), msg = el('span', { class: 'formmsg', role: 'status' });
        if (keep[ta.id]) ta.value = keep[ta.id];
        var send = el('button', { type: 'button', class: 'btn', text: 'Send answer' }), done = el('button', { type: 'button', class: 'btn ghost', text: 'Mark as done' });
        function reply(text) {
          if (!text) { msg.dataset.t = 'bad'; msg.textContent = 'Write an answer first.'; return; }
          send.disabled = done.disabled = true; msg.dataset.t = ''; msg.textContent = 'Sending…';
          S.db.doc('asks/' + a.id).update({ answer: text, answeredAt: Date.now(), status: 'answered' }).then(function () { keep[ta.id] = ''; }, function () { send.disabled = done.disabled = false; msg.dataset.t = 'bad'; msg.textContent = 'That did not save. Check your connection and try again.'; });
        }
        send.addEventListener('click', function () { reply(ta.value.trim()); });
        done.addEventListener('click', function () { reply(ta.value.trim() || 'Done'); });
        box.appendChild(ta); box.appendChild(el('div', { class: 'row' }, send, done, msg));
      }
      pane.appendChild(box);
    });
    pane.appendChild(el('h3', { text: 'Leave a note for the CEO' }));
    if (locked) { pane.appendChild(el('p', { class: 'empty', text: 'Notes can be sent by the owner once the records are connected.' })); return; }
    var note = el('textarea', { id: 'ownerNote', placeholder: 'Ideas, feedback, a change of direction… The CEO reads this at the start of the next work cycle.', 'aria-label': 'Note for the CEO' }), nmsg = el('span', { class: 'formmsg', role: 'status' }), nbtn = el('button', { type: 'button', class: 'btn', text: 'Send to the lighthouse' });
    if (keep.ownerNote) note.value = keep.ownerNote;
    nbtn.addEventListener('click', function () {
      var text = note.value.trim(); if (!text) { nmsg.dataset.t = 'bad'; nmsg.textContent = 'Write a note first.'; return; }
      nbtn.disabled = true; nmsg.dataset.t = ''; nmsg.textContent = 'Sending…';
      var n = Date.now();
      S.db.collection('bus').doc('m' + n + '-owner').set({ n: n, ts: new Date(n).toISOString(), from: 'owner', to: 'ceo', kind: 'note', text: text.slice(0, 3000) }).then(function () { note.value = ''; nbtn.disabled = false; nmsg.dataset.t = 'good'; nmsg.textContent = 'Sent. It is on its way to the lighthouse.'; }, function () { nbtn.disabled = false; nmsg.dataset.t = 'bad'; nmsg.textContent = 'That did not send. Check your connection and try again.'; });
    });
    pane.appendChild(note); pane.appendChild(el('div', { class: 'row' }, nbtn, nmsg));
    pane.appendChild(el('h3', { text: 'Drop an idea in the greenhouse' }));
    pane.appendChild(el('p', { class: 'empty', text: 'Clover checks it, pitches it to the CEO, and Juno argues against it. The CEO decides on the merits, so it may be parked or declined.' }));
    var idea = el('textarea', { id: 'ownerIdea', placeholder: 'A way the company could earn money…', 'aria-label': 'Idea for the Ideator' }), imsg = el('span', { class: 'formmsg', role: 'status' }), ibtn = el('button', { type: 'button', class: 'btn', text: 'Send to Clover' });
    if (keep.ownerIdea) idea.value = keep.ownerIdea;
    ibtn.addEventListener('click', function () {
      var text = idea.value.trim(); if (!text) { imsg.dataset.t = 'bad'; imsg.textContent = 'Write the idea first.'; return; }
      ibtn.disabled = true; imsg.dataset.t = ''; imsg.textContent = 'Sending…';
      var n = Date.now();
      S.db.collection('bus').doc('m' + n + '-owner').set({ n: n, ts: new Date(n).toISOString(), from: 'owner', to: 'idea', kind: 'idea', text: text.slice(0, 3000) }).then(function () { idea.value = ''; ibtn.disabled = false; imsg.dataset.t = 'good'; imsg.textContent = 'Sent. Clover will bring it to the next idea council.'; }, function () { ibtn.disabled = false; imsg.dataset.t = 'bad'; imsg.textContent = 'That did not send. Check your connection and try again.'; });
    });
    pane.appendChild(idea); pane.appendChild(el('div', { class: 'row' }, ibtn, imsg));
    if (focusId) { var f2 = document.getElementById(focusId); if (f2) f2.focus(); }
  }

  /* ---------- shared helpers for the town panels ---------- */
  // Shells are play money. Every shell figure goes through this, so it always says so, and it never touches money().
  function shells(v) { v = Math.round(Number(v) || 0); return v + ' shell' + (Math.abs(v) === 1 ? '' : 's') + ' (play money)'; }
  function nameOnly(raw, n) { var id = who(raw); return id === 'owner' ? 'You' : id && STAFF[id] ? nameAt(id, n) : str(raw, 30) || 'Someone'; }
  function tint(node, id) { if (id && STAFF[id]) node.style.setProperty('--c', STAFF[id].color); return node; }
  function sortByName(ids) { return ids.slice().sort(function (a, b) { return nameOnly(a).localeCompare(nameOnly(b)); }); }
  function shortDate(s) { var t = Date.parse(String(s || '') + 'T12:00:00'); return t ? new Date(t).toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' }) : str(s, 20); }

  /* ---------- town hall: the daily vote on the CEO ---------- */
  function voteList() {
    return S.votes.filter(function (v) { return !v || v.kind !== 'succession'; }).map(function (v) {
      var bal = Array.isArray(v.ballots) ? v.ballots.filter(function (b) { return b && typeof b === 'object'; }) : [];
      var keep = Number(v.keep), rep = Number(v.replace);
      if (!isFinite(keep) || v.keep == null) keep = bal.filter(function (b) { return b.vote === 'keep'; }).length;
      if (!isFinite(rep) || v.replace == null) rep = bal.filter(function (b) { return b.vote === 'replace'; }).length;
      return { id: str(v.id, 40), date: str(v.date, 20) || str(v.id, 40).replace(/^v-/, ''), day: Number(v.day) || 0, n: Number(v.n) || 0, keep: keep, replace: rep, result: str(v.result, 20), by: v.counted_by, ballots: bal };
    }).sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : b.day - a.day; });
  }
  function resultText(r) { return r === 'kept' ? 'CEO kept' : r === 'replace' ? 'Vote to replace the CEO' : str(r, 20) || 'Not counted yet'; }
  // A ballot line as written. Only a line longer than 4000 characters is cut, and then it says so and keeps the whole line in the tooltip.
  function asWritten(label, text) {
    var t = String(text), p = el('p'); p.appendChild(el('b', { text: label }));
    if (t.length > 4000) { p.title = t.slice(0, 20000); p.appendChild(document.createTextNode(t.slice(0, 4000) + ' … (cut here; hover or long-press to read the rest)')); }
    else p.appendChild(document.createTextNode(t));
    return p;
  }
  function ballotsEl(bal, n) {
    var ul = el('ul', { class: 'ballots' });
    bal.forEach(function (b) {
      var id = who(b.who), li = tint(el('li', { class: 'ballot' }), seatNow(id, n)), head = el('div', { class: 'ballot-head' }, el('b', { text: nameOnly(b.who, n) + (id && STAFF[id] && id !== 'owner' ? ', ' + STAFF[id].role : '') }), el('span', { class: 'vote', 'data-v': b.vote === 'keep' ? 'keep' : b.vote === 'replace' ? 'replace' : '', text: b.vote === 'keep' ? 'Keep' : b.vote === 'replace' ? 'Replace' : str(b.vote, 20) || 'No vote' }));
      li.appendChild(head);
      if (b.reason) li.appendChild(asWritten('Why: ', b.reason));
      if (b.do_better) li.appendChild(asWritten('Do better: ', b.do_better));
      ul.appendChild(li);
    });
    return ul;
  }
  // A vote on who takes the CEO's seat after a replacement. Kept apart from the nightly keep-or-replace votes.
  function successionList() {
    return S.votes.filter(function (v) { return v && v.kind === 'succession'; }).map(function (v) {
      var bal = Array.isArray(v.ballots) ? v.ballots.filter(function (b) { return b && typeof b === 'object'; }) : [], noms = {};
      bal.forEach(function (b) { var id = who(b.nominee); if (id) noms[id] = (noms[id] || 0) + 1; });
      var top = Object.keys(noms).sort(function (x, y) { return noms[y] - noms[x] || nameOnly(x).localeCompare(nameOnly(y)); });
      return { date: str(v.date, 20), day: Number(v.day) || 0, n: Number(v.n) || 0, by: v.counted_by, outcome: str(v.outcome, 600), ballots: bal, noms: noms, top: top,
        inside: bal.filter(function (b) { return b.prefer === 'inside'; }).length, outside: bal.filter(function (b) { return b.prefer === 'outside'; }).length };
    }).sort(function (a, b) { return b.n - a.n; });
  }
  function successionEl(v) {
    var box = el('div', { class: 'succession' });
    box.appendChild(el('p', { class: 'meta-line', text: (v.day ? 'Day ' + v.day + ' · ' : '') + shortDate(v.date) + (v.by ? ' · counted by ' + nameOnly(v.by, v.n) : '') + ' · ' + v.ballots.length + ' ballots' }));
    var figs = el('div', { class: 'figs' }), lead = v.top[0];
    [[String(v.inside), 'One of our own'], [String(v.outside), 'Outside hire'], [lead ? nameOnly(lead, v.n) + ' (' + v.noms[lead] + ')' : '–', 'Named most']].forEach(function (f) { figs.appendChild(el('div', { class: 'fig' }, el('b', { text: f[0] }), el('span', { text: f[1] }))); });
    box.appendChild(figs);
    if (v.top.length) box.appendChild(el('p', { class: 'prose', text: 'Names put forward: ' + v.top.map(function (id) { return nameOnly(id, v.n) + ' ' + v.noms[id]; }).join(', ') + '.' }));
    if (v.outcome) box.appendChild(el('p', { class: 'prose', text: v.outcome }));
    var ul = el('ul', { class: 'ballots' });
    v.ballots.forEach(function (b) {
      var id = who(b.who), li = tint(el('li', { class: 'ballot' }), seatNow(id, v.n));
      li.appendChild(el('div', { class: 'ballot-head' }, el('b', { text: nameOnly(b.who, v.n) + (id && STAFF[id] && id !== 'owner' && id !== 'ceo' ? ', ' + STAFF[id].role : '') }), el('span', { class: 'vote', text: b.prefer === 'inside' ? 'One of our own' : b.prefer === 'outside' ? 'Outside hire' : 'No vote' })));
      if (b.nominee) li.appendChild(asWritten('Would seat: ', nameOnly(b.nominee, v.n)));
      if (b.reason) li.appendChild(asWritten('Why: ', b.reason));
      if (b.first_job) li.appendChild(asWritten('First job: ', b.first_job));
      ul.appendChild(li);
    });
    box.appendChild(ul);
    return box;
  }
  function renderHall() {
    var pane = $('#pane-hall'), ceo = STAFF.ceo.name; pane.textContent = '';
    pane.appendChild(el('h2', { text: 'Town hall' }));
    pane.appendChild(el('p', { class: 'note', text: 'Every night the residents vote on one question: keep the CEO, or replace the CEO. Paige counts the ballots. Each reason and each “do better” line is shown exactly as written. Nobody is ranked or rewarded for how they vote.' }));
    var ss = successionList();
    if (ss.length) {
      pane.appendChild(el('h3', { text: 'Who takes the seat' }));
      pane.appendChild(el('p', { class: 'note', text: 'When a CEO is replaced, the town is asked who should follow: one of its own, or an outside hire. Each voter also names the one resident they would seat. The shareholder has the last word.' }));
      pane.appendChild(successionEl(ss[0]));
      ss.slice(1).forEach(function (o) { var det = el('details', { class: 'prod day-vote' }, el('summary', null, el('b', { text: 'Earlier: ' + shortDate(o.date) }))); det.appendChild(successionEl(o)); pane.appendChild(det); });
    }
    var vs = voteList();
    if (!vs.length) { pane.appendChild(el('p', { class: 'empty', text: 'The first vote is tonight.' })); return; }
    var v = vs[0], streak = 0;
    // Days in a row: count back from the latest vote while each day was kept and is exactly one calendar day before the one after it.
    for (var i = 0; i < vs.length && vs[i].result === 'kept'; i++) {
      if (i > 0) { var d0 = Date.parse(vs[i - 1].date + 'T00:00:00Z'), d1 = Date.parse(vs[i].date + 'T00:00:00Z'); if (!(d0 - d1 === 864e5)) break; }
      streak++;
    }
    pane.appendChild(el('h3', { text: 'Latest vote' }));
    pane.appendChild(el('p', { class: 'meta-line', text: (v.day ? 'Day ' + v.day + ' · ' : '') + shortDate(v.date) + (v.by ? ' · counted by ' + nameOnly(v.by) : '') }));
    var figs = el('div', { class: 'figs' });
    [[String(v.keep), 'Keep'], [String(v.replace), 'Replace'], [v.result === 'kept' ? 'Kept' : v.result === 'replace' ? 'Replace' : '–', 'Result']].forEach(function (f) { figs.appendChild(el('div', { class: 'fig' }, el('b', { text: f[0] }), el('span', { text: f[1] }))); });
    pane.appendChild(figs);
    pane.appendChild(el('p', { class: 'prose', text: streak ? ceo + ' has been kept ' + streak + (streak === 1 ? ' day' : ' days') + ' in a row.' : 'The latest vote was to replace the CEO. The run of days kept is at zero.' }));
    pane.appendChild(el('h3', { text: 'Ballots (' + v.ballots.length + ')' }));
    if (v.ballots.length) pane.appendChild(ballotsEl(v.ballots, v.n)); else pane.appendChild(el('p', { class: 'empty', text: 'The ballots for this day are not in the record.' }));
    pane.appendChild(el('h3', { text: 'Earlier days (' + (vs.length - 1) + ')' }));
    if (vs.length < 2) { pane.appendChild(el('p', { class: 'empty', text: 'This was the first vote.' })); return; }
    vs.slice(1).forEach(function (o) {
      var det = el('details', { class: 'prod day-vote' }, el('summary', null, el('b', { text: (o.day ? 'Day ' + o.day + ' · ' : '') + shortDate(o.date) }), ' ', el('span', { class: 'status', 'data-s': o.result === 'kept' ? 'working' : o.result === 'replace' ? 'blocked' : '', text: resultText(o.result) }), el('span', { class: 'note', text: ' ' + o.keep + ' keep, ' + o.replace + ' replace' })));
      det.appendChild(ballotsEl(o.ballots, o.n)); pane.appendChild(det);
    });
  }

  /* ---------- town: the play-money economy and the schoolhouse ---------- */
  var CATS = [['food', 'Food and drink'], ['fun', 'Things to do'], ['clothes', 'Clothes'], ['decor', 'Decorations'], ['home', 'For the home']];
  function renderTown() {
    var pane = $('#pane-town'), t = S.town && typeof S.town === 'object' ? S.town : {}; pane.textContent = '';
    pane.appendChild(el('h2', { text: 'The town (play money)' }));
    var cur = t.currency && typeof t.currency === 'object' ? t.currency : {};
    pane.appendChild(el('p', { class: 'playnote', text: str(cur.note, 400) || 'Shells are play money for life in the town. They are not dollars and never count toward the goal.' }));
    if (!Object.keys(t).length) { pane.appendChild(el('p', { class: 'empty', text: S.got ? 'The town has not opened yet.' : 'Waiting for the island’s records.' })); renderSchool(pane); return; }
    var pd = t.payday && typeof t.payday === 'object' ? t.payday : null;
    if (pd) pane.appendChild(el('p', { class: 'note', text: [str(pd.label, 40), str(pd.every, 80) ? 'paid ' + str(pd.every, 80).replace(/^\w/, function (c) { return c.toLowerCase(); }) : '', pd.n ? 'last on ' + dayLabel(Number(pd.n)) : '', str(pd.upkeepNote, 160)].filter(Boolean).join(' · ') }));
    var wal = t.wallets && typeof t.wallets === 'object' ? t.wallets : {}, pay = t.pay && typeof t.pay === 'object' ? t.pay : {};
    var ids = Object.keys(wal).concat(Object.keys(pay).filter(function (k) { return !wal[k]; }));
    pane.appendChild(el('h3', { text: 'Wallets and pay (play money)' }));
    pane.appendChild(el('p', { class: 'note', text: 'In name order. Shells are not a score.' }));
    if (!ids.length) pane.appendChild(el('p', { class: 'empty', text: 'No wallets yet.' }));
    var ul = el('ul', { class: 'rows' });
    sortByName(ids).forEach(function (id) {
      var w = wal[id] || {}, p = pay[id] || {}, sid = who(id);
      var li = tint(el('li', { class: 'task' }, el('i'), el('div', null,
        el('b', { text: nameOnly(id) + (sid && STAFF[sid] && sid !== 'owner' ? ', ' + STAFF[sid].role : '') }),
        el('span', { text: 'Wallet: ' + shells(w.balance) + ' · Pay: ' + (p.rate != null ? shells(p.rate) + ' a cycle' : 'not set') + (p.note ? ' · ' + str(p.note, 200) : '') }))), sid);
      ul.appendChild(li);
    });
    pane.appendChild(ul);
    // the shop
    var owned = t.owned && typeof t.owned === 'object' ? t.owned : {}, owners = {};
    Object.keys(owned).forEach(function (id) { (Array.isArray(owned[id]) ? owned[id] : []).forEach(function (it) { it = str(it, 60); (owners[it] = owners[it] || []).push(nameOnly(id)); }); });
    var cat = Array.isArray(t.catalogue) ? t.catalogue.filter(function (x) { return x && typeof x === 'object'; }) : [];
    var shop = el('section', { id: 'town-shop' });
    shop.appendChild(el('h3', { text: 'The town shop (play money)' }));
    shop.appendChild(el('p', { class: 'note', text: (t.shopkeeper ? nameOnly(t.shopkeeper) + ' runs the shop. ' : '') + cat.length + ' things for sale, priced in shells. Food and outings are used up; the rest is kept.' }));
    var groups = CATS.slice(); cat.forEach(function (x) { if (!CATS.some(function (c) { return c[0] === x.cat; }) && !groups.some(function (c) { return c[0] === x.cat; })) groups.push([str(x.cat, 30), str(x.cat, 30) || 'Other']); });
    groups.forEach(function (g) {
      var items = cat.filter(function (x) { return (x.cat || '') === g[0]; }); if (!items.length) return;
      shop.appendChild(el('h4', { class: 'sub', text: g[1] }));
      var list2 = el('ul', { class: 'items' });
      items.forEach(function (x) {
        var o = owners[str(x.id, 60)] || [];
        list2.appendChild(el('li', null, el('div', { class: 'item-top' }, el('b', { text: str(x.name, 80) }), el('span', { class: 'price', text: shells(x.price) })),
          el('span', { class: 'item-sub', text: (x.blurb ? str(x.blurb, 160) + ' ' : '') + (x.keeps ? (o.length ? 'Owned by ' + o.join(', ') + '.' : 'Nobody owns one yet.') : 'Used up when bought.') })));
      });
      shop.appendChild(list2);
    });
    if (!cat.length) shop.appendChild(el('p', { class: 'empty', text: 'Nothing on the shelves yet.' }));
    pane.appendChild(shop);
    // the log
    var VERB = { buy: 'bought', pay: 'pay', gift: 'gift', bonus: 'bonus', fine: 'fine', raise: 'raise', upkeep: 'upkeep' };
    var names = {}; cat.forEach(function (x) { names[str(x.id, 60)] = str(x.name, 80); });
    var log = (Array.isArray(t.log) ? t.log.filter(function (x) { return x && typeof x === 'object'; }) : []).slice().sort(function (a, b) { return (Number(b.n) || 0) - (Number(a.n) || 0); });
    pane.appendChild(el('h3', { text: 'Latest in the town log (play money)' }));
    if (!log.length) pane.appendChild(el('p', { class: 'empty', text: 'No shells have moved yet.' }));
    var lg = el('ul', { class: 'rows' });
    log.slice(0, 12).forEach(function (x) {
      var id = seatNow(who(x.who), x.n), amt = Number(x.amount) || 0, head = x.kind === 'buy' ? nameOnly(x.who, x.n) + ' bought ' + (names[str(x.item, 60)] || str(x.item, 60) || 'something') : nameOnly(x.who, x.n) + ': ' + (VERB[x.kind] || str(x.kind, 20) || 'movement');
      lg.appendChild(tint(el('li', { class: 'task' }, el('i'), el('div', null, el('b', { text: head + ', ' + (amt > 0 ? '+' : '') + shells(amt) }), el('span', { text: (x.text ? '“' + str(x.text, 240) + '” · ' : '') + (x.n ? dayLabel(Number(x.n)) + ' ' + clock(Number(x.n)) : '') }))), id));
    });
    pane.appendChild(lg);
    var rules = list(t.rules);
    if (rules.length) { pane.appendChild(el('h3', { text: 'Town rules' })); var ru = el('ul', { class: 'bul' }); rules.forEach(function (r) { ru.appendChild(el('li', { text: r })); }); pane.appendChild(ru); }
    renderSchool(pane);
  }
  function renderSchool(pane) {
    var sc = S.school && typeof S.school === 'object' ? S.school : {}, sec = el('section', { id: 'town-school' });
    sec.appendChild(el('h3', { text: str(sc.name, 60) || 'The Schoolhouse' }));
    if (!Object.keys(sc).length) { sec.appendChild(el('p', { class: 'empty', text: 'The Schoolhouse has no courses on record yet.' })); pane.appendChild(sec); return; }
    var bits = []; if (sc.teacher) bits.push('Teacher: ' + nameOnly(sc.teacher)); if (sc.motto) bits.push('Motto: “' + str(sc.motto, 120) + '”');
    if (bits.length) sec.appendChild(el('p', { class: 'meta-line', text: bits.join(' · ') }));
    sec.appendChild(el('p', { class: 'note', text: 'Each course is a written playbook that residents read before a job and add to after it.' }));
    var cs = Array.isArray(sc.courses) ? sc.courses.filter(function (x) { return x && typeof x === 'object'; }) : [];
    sec.appendChild(el('h4', { class: 'sub', text: 'Course shelf (' + cs.length + ')' }));
    cs.forEach(function (x) {
      var st = str(x.status, 30) || 'open', d = el('div', { class: 'prod' }, el('b', { text: str(x.title, 140) }), ' ', el('span', { class: 'status', 'data-s': st === 'open' ? 'working' : st === 'being written' ? 'waiting' : '', text: st }));
      var forW = Array.isArray(x.for) ? x.for.map(function (r) { return nameOnly(r); }).join(', ') : '';
      d.appendChild(el('p', { text: [forW ? 'For ' + forW : '', (Number(x.lessons) || 0) + (Number(x.lessons) === 1 ? ' lesson' : ' lessons') + ' so far'].filter(Boolean).join(' · ') }));
      if (x.lastLesson) d.appendChild(el('p', { class: 'kv', text: 'Latest lesson: ' + str(x.lastLesson, 400) }));
      sec.appendChild(d);
    });
    var ss = (Array.isArray(sc.sessions) ? sc.sessions.filter(function (x) { return x && typeof x === 'object'; }) : []).slice().sort(function (a, b) { return (Number(b.n) || 0) - (Number(a.n) || 0); });
    sec.appendChild(el('h4', { class: 'sub', text: 'Who studied what (' + ss.length + ')' }));
    if (!ss.length) sec.appendChild(el('p', { class: 'empty', text: 'No one has studied here yet.' }));
    var ul = el('ul', { class: 'rows' });
    ss.forEach(function (x) {
      var id = seatNow(who(x.who), x.n);
      ul.appendChild(tint(el('li', { class: 'task' }, el('i'), el('div', null, el('b', { text: nameOnly(x.who, x.n) + ': ' + str(x.topic, 160) }), el('span', { text: str(x.learned, 600) + (x.source ? ' · From: ' + str(x.source, 200) : '') + (x.n ? ' · ' + dayLabel(Number(x.n)) : '') }))), id));
    });
    sec.appendChild(ul);
    pane.appendChild(sec);
  }

  /* ---------- honesty board: every finished task, and whether its note names a proof ---------- */
  var PUBLIC_DOCS = { 'CYCLE.md': 1, 'ENGINE-LONG-TEST.md': 1, 'ENGINE-TEST.md': 1, 'HANDBOOK.md': 1, 'HANDOVER.md': 1, 'README.md': 1, 'ROBLOX-BUILD.md': 1, 'council-001.json': 1, 'engine-evaluation-2026-12-10.md': 1, 'pitch-apify.md': 1, 'pitches-council-002.md': 1, 'pitches-council-003.md': 1, 'premises-002.md': 1, 'research-sweep-2026-12-10.md': 1, 'story-shorts-study-2026-12-10.md': 1 };
  function proofsIn(text) {
    var out = [], seen = {}, rest = String(text || '');
    function add(v) { v = v.replace(/[.,;:!?'"”’)\]]+$/, ''); if (v.length > 3 && !seen[v]) { seen[v] = 1; out.push(v); } }
    rest = rest.replace(/\bhttps?:\/\/[^\s<>"'()\[\]]+/gi, function (m) { add(m); return ' '; });
    rest = rest.replace(/\b(?:[a-z0-9-]+\.)+(?:com|io|org|net|dev|app|ai|co|tv|gg|me)\b(?:\/[^\s<>"'()\[\]]*)?/gi, function (m) { add(m); return ' '; });
    // a file or folder: at least one folder name followed by "/", then a file name with an extension, or nothing (a folder)
    var re = /(^|[\s(:'"“])((?:[A-Za-z0-9_][A-Za-z0-9_.-]*\/)+(?:[A-Za-z0-9_-][A-Za-z0-9_.-]*\.[A-Za-z0-9]{1,5})?)(?=$|[\s).,;:'"”!?])/g, m;
    while ((m = re.exec(rest))) add(m[2]);
    return out;
  }
  function isLink(p) { return /^https?:\/\//i.test(p) || /^(?:[a-z0-9-]+\.)+(?:com|io|org|net|dev|app|ai|co|tv|gg|me)\b/i.test(p); }
  function proofEl(p) {
    var mm = /^(?:island\/)?docs\/([A-Za-z0-9_.-]+)$/.exec(p);
    if (S.web && mm && PUBLIC_DOCS[mm[1]]) return el('a', { class: 'proof', href: 'docs/' + mm[1], target: '_blank', rel: 'noopener', text: p });
    return el('code', { class: 'proof', text: p });
  }
  function renderHonesty() {
    var pane = $('#pane-honesty'); pane.textContent = '';
    pane.appendChild(el('h2', { text: 'Honesty board' }));
    pane.appendChild(el('p', { class: 'note', text: 'Every task marked done, newest first. When the task’s note names a file or a link, it is shown here as written. The board cannot check that the file exists; only files in the company’s public notes become links. Otherwise the task gets a grey “no proof yet” tag. The tag is not a verdict: it only means the note names nothing that can be checked.' }));
    var done = S.tasks.filter(function (t) { return t.status === 'done'; }).sort(function (a, b) { return str(b.id) < str(a.id) ? -1 : str(b.id) > str(a.id) ? 1 : 0; });
    if (!done.length) { pane.appendChild(el('p', { class: 'empty', text: S.got ? 'No task is marked done yet.' : 'Waiting for the island’s records.' })); return; }
    var withP = 0, rows = done.map(function (t) { var ps = proofsIn(t.note); if (ps.length) withP++; return { t: t, ps: ps }; });
    pane.appendChild(el('p', { class: 'meta-line', text: done.length + ' tasks done · ' + withP + ' name a file or a link · ' + (done.length - withP) + ' have no proof yet' }));
    rows.forEach(function (r) {
      var t = r.t, o = who(t.owner), box = tint(el('div', { class: 'task honest' }, el('i')), seatNow(o, t.n)), body = el('div');
      body.appendChild(el('b', { text: str(t.title, 200) }));
      body.appendChild(el('span', { text: (o && STAFF[o] ? (t.status === 'done' ? nameAt(o, t.n) : STAFF[o].name) : str(t.owner, 30) || 'Unassigned') + (t.note ? ' · ' + str(t.note, 400) : '') }));
      var pr = el('div', { class: 'proofs' });
      if (r.ps.length) { var hasL = r.ps.some(isLink), hasF = r.ps.some(function (p) { return !isLink(p); }); pr.appendChild(el('span', { class: 'ptag', text: hasL && hasF ? 'Names a file and a link' : hasL ? 'Names a link' : 'Names a file' })); r.ps.forEach(function (p) { pr.appendChild(proofEl(p)); }); }
      else pr.appendChild(el('span', { class: 'ptag none', text: 'no proof yet' }));
      body.appendChild(pr); box.appendChild(body); pane.appendChild(box);
    });
  }

  /* ---------- ticker: the last five happenings, each one a way into its tab ---------- */
  function renderTicker() {
    var box = $('#ticker'); if (!box) return;
    var items = [], t = S.town && typeof S.town === 'object' ? S.town : {}, names = {};
    (Array.isArray(t.catalogue) ? t.catalogue : []).forEach(function (x) { if (x && x.id) names[str(x.id, 60)] = str(x.name, 80); });
    // At most two radio posts, so the other records get a line too.
    S.msgs.slice(-2).forEach(function (m) { items.push({ n: m.n, k: 'Radio', tab: 'radio', text: nameOf(who(m.from), m.from, m.n) + ': ' + m.text }); });
    S.tasks.forEach(function (x) { var n = Number(x.doneAt) || Date.parse(x.doneAt) || Number(x.n) || 0; if (x.status === 'done' && n > 1e12) items.push({ n: n, k: 'Done', tab: 'honesty', text: nameOnly(x.owner, n) + ' finished: ' + str(x.title, 160) }); });
    S.decisions.forEach(function (d) { if (d.n > 1e12) items.push({ n: d.n, k: 'Decision', tab: 'archive', text: str(d.title, 160) }); });
    (Array.isArray(t.log) ? t.log : []).forEach(function (x) { if (x && x.kind === 'buy' && Number(x.n) > 1e12) items.push({ n: Number(x.n), k: 'Shop, play money', tab: 'town', text: nameOnly(x.who, x.n) + ' bought ' + (names[str(x.item, 60)] || str(x.item, 60) || 'something') + ' for ' + shells(Math.abs(Number(x.amount) || 0)) }); });
    items.sort(function (a, b) { return b.n - a.n; });
    box.textContent = '';
    if (!items.length) { box.appendChild(el('li', { class: 'tick-empty', text: S.got ? 'Nothing has happened yet.' : 'Waiting for the island’s records.' })); return; }
    items.slice(0, 5).forEach(function (it) {
      var b = el('button', { type: 'button', class: 'tick', title: it.text.slice(0, 300), 'aria-label': it.k + ': ' + it.text.slice(0, 200) + '. Open the ' + (TABNAME[it.tab] || it.tab) + ' tab.' }, el('b', { 'data-k': it.tab, text: it.k }), el('span', { text: it.text.replace(/\s+/g, ' ') }));
      b.addEventListener('click', function () { setTab(it.tab); revealPanel(); });
      box.appendChild(el('li', null, b));
    });
  }
  var TABNAME = { radio: 'Radio', gazette: 'Gazette', bank: 'Bank', board: 'Board', archive: 'Archive', mail: 'Mail', hall: 'Town hall', town: 'Town (play money)', honesty: 'Honesty' };
  function revealPanel(id) {
    var target = id ? document.getElementById(id) : $('#tabs');
    if (target && window.matchMedia && window.matchMedia('(max-width: 940px)').matches) target.scrollIntoView({ block: 'start', behavior: World.isReduced() ? 'auto' : 'smooth' });
    else if (target && id) { var pane = target.closest('.pane'); if (pane) pane.scrollTop = target.offsetTop - pane.offsetTop - 6; }
  }

  /* ---------- goal road: real dollars only ---------- */
  function goalRoad() {
    var b = S.bank, c = S.company, goal = Number(b.goal || c.goal) || 25, rev = Number(b.revenue) || 0, now = Date.now(), week = now - 7 * 864e5;
    var cameIn = S.ledger.some(function (e) { return e.type === 'revenue' && (Number(e.amount) || 0) > 0 && e.n >= week && e.n <= now + 864e5; });
    var bal = typeof b.balance === 'number' ? b.balance : S.ledger.reduce(function (sum, e) { var a = Math.abs(Number(e.amount) || 0); return sum + (e.type === 'revenue' ? a : e.type === 'expense' ? -a : 0); }, 0);
    var founded = Date.parse(c.foundedAt), days = founded ? Math.max(0, Math.floor((now - founded) / 864e5)) : null;
    var NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg');
    function mk(tag, at) { var n = document.createElementNS(NS, tag); for (var k in at) n.setAttribute(k, at[k]); svg.appendChild(n); return n; }
    svg.setAttribute('viewBox', '0 0 320 120'); svg.setAttribute('class', 'road'); svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', 'The goal road: a cart at ' + money(rev) + ' of the ' + money(goal) + ' flag. The sky is ' + (cameIn ? 'clear, because real dollars came in during the last seven days.' : 'overcast, because the books show no real dollars in during the last seven days.'));
    mk('rect', { x: 0, y: 0, width: 320, height: 120, rx: 14, fill: cameIn ? 'var(--sky-clear)' : 'var(--sky-grey)' });
    if (cameIn) { mk('circle', { cx: 268, cy: 26, r: 13, fill: '#F3B92B' }); mk('circle', { cx: 268, cy: 26, r: 19, fill: '#F3B92B', opacity: '.25' }); }
    else [[70, 24, 1], [170, 18, 1.2], [262, 28, .9]].forEach(function (q) { var g2 = document.createElementNS(NS, 'g'); g2.setAttribute('fill', 'var(--cloud)'); g2.setAttribute('transform', 'translate(' + q[0] + ' ' + q[1] + ') scale(' + q[2] + ')'); [[0, 0, 12], [14, -5, 14], [29, 0, 11]].forEach(function (d) { var ci = document.createElementNS(NS, 'circle'); ci.setAttribute('cx', d[0]); ci.setAttribute('cy', d[1]); ci.setAttribute('r', d[2]); g2.appendChild(ci); }); svg.appendChild(g2); });
    mk('path', { d: 'M0 92 Q 80 70 160 84 T 320 76 L 320 120 L 0 120 Z', fill: 'var(--hill)' });
    var A = [22, 100], B1 = [110, 60], B2 = [210, 118], D = [292, 74];
    function at(t) { var u = 1 - t; return [u * u * u * A[0] + 3 * u * u * t * B1[0] + 3 * u * t * t * B2[0] + t * t * t * D[0], u * u * u * A[1] + 3 * u * u * t * B1[1] + 3 * u * t * t * B2[1] + t * t * t * D[1]]; }
    var dPath = 'M' + A + ' C' + B1 + ' ' + B2 + ' ' + D;
    mk('path', { d: dPath, fill: 'none', stroke: 'var(--road-edge)', 'stroke-width': 12, 'stroke-linecap': 'round' });
    mk('path', { d: dPath, fill: 'none', stroke: 'var(--road)', 'stroke-width': 8, 'stroke-linecap': 'round' });
    mk('path', { d: dPath, fill: 'none', stroke: 'var(--road-edge)', 'stroke-width': 1.2, 'stroke-dasharray': '4 6' });
    [0.2, 0.4, 0.6, 0.8].forEach(function (t) { var q = at(t); mk('circle', { cx: q[0].toFixed(1), cy: q[1].toFixed(1), r: 2.2, fill: 'var(--road-edge)' }); });
    var s0 = at(0); mk('text', { x: s0[0] - 6, y: s0[1] + 16, class: 'road-t' }).textContent = '$0';
    var f = at(1); mk('line', { x1: f[0], y1: f[1], x2: f[0], y2: f[1] - 40, stroke: '#3A4656', 'stroke-width': 2 });
    mk('path', { d: 'M' + f[0] + ' ' + (f[1] - 40) + ' l 20 6 l -20 7 z', fill: '#E2533A' });
    mk('text', { x: f[0] - 14, y: f[1] + 18, class: 'road-t' }).textContent = money(goal);
    var p = at(clamp(rev / goal, 0, 1)), cart = document.createElementNS(NS, 'g');
    cart.setAttribute('transform', 'translate(' + p[0].toFixed(1) + ' ' + (p[1] - 6).toFixed(1) + ')');
    [['rect', { x: -11, y: -12, width: 22, height: 11, rx: 2.5, fill: '#9C6B3F' }], ['rect', { x: -9, y: -16, width: 18, height: 5, rx: 2, fill: '#F3B92B' }], ['circle', { cx: -6, cy: 1, r: 4, fill: '#3A4656' }], ['circle', { cx: 6, cy: 1, r: 4, fill: '#3A4656' }]].forEach(function (q) { var n = document.createElementNS(NS, q[0]); for (var k in q[1]) n.setAttribute(k, q[1][k]); cart.appendChild(n); });
    svg.appendChild(cart);
    var wrap = el('div', { class: 'roadbox' });
    wrap.appendChild(el('h3', { text: 'The goal road' }));
    wrap.appendChild(svg);
    var facts = el('div', { class: 'figs' });
    [[money(rev), 'Real dollars earned this month'], [days == null ? '–' : 'Day ' + (days + 1), 'Since the company was founded'], [money(bal), 'Real balance (money in minus money out)']].forEach(function (q) { facts.appendChild(el('div', { class: 'fig' }, el('b', { text: q[0] }), el('span', { text: q[1] }))); });
    wrap.appendChild(facts);
    wrap.appendChild(el('p', { class: 'note', text: (cameIn ? 'Sky: clear. Real dollars came in during the last seven days.' : 'Sky: overcast. The books show no real dollars in during the last seven days.') + ' Only real dollars move the cart. Shells are play money and never count.' }));
    return wrap;
  }

  /* ---------- tabs and tools ---------- */
  function setTab(t) {
    S.tab = t;
    document.querySelectorAll('#tabs button').forEach(function (b) { b.setAttribute('aria-selected', String(b.dataset.tab === t)); });
    ['radio', 'gazette', 'bank', 'board', 'archive', 'mail', 'hall', 'town', 'honesty'].forEach(function (k) { $('#pane-' + k).dataset.on = String(k === t); });
    if (t === 'radio') { var p = $('#pane-radio'); p.scrollTop = p.scrollHeight; }
    gazetteBadge();
  }
  function wire() {
    document.querySelectorAll('#tabs button').forEach(function (b) { b.addEventListener('click', function () { setTab(b.dataset.tab); }); });
    $('#needsBtn').addEventListener('click', function () { setTab('mail'); $('#pane-mail').scrollIntoView({ block: 'nearest' }); });
    $('#replayBtn').addEventListener('click', function () {
      var shown = S.msgs.filter(function (m) { if (S.filter === 'all') return true; var f = seatNow(who(m.from), m.n), t = seatNow(who(m.to), m.n); return f === S.filter || t === S.filter || t === 'all'; }).slice(-12);
      queue.length = 0; shown.forEach(function (m) { enqueue(m, 'replay'); });
    });
    $('#speedBtn').addEventListener('click', function () { S.speed = S.speed === 1 ? 2 : S.speed === 2 ? 4 : 1; $('#speedBtn').textContent = S.speed + 'x speed'; });
    $('#routesBtn').addEventListener('click', function () { S.routes = !S.routes; $('#routesBtn').setAttribute('aria-pressed', String(S.routes)); World.showRoutes(S.routes); });
    $('#zoomIn').addEventListener('click', function () { World.zoomBy(1.35); });
    $('#zoomOut').addEventListener('click', function () { World.zoomBy(1 / 1.35); });
    $('#zoomFit').addEventListener('click', function () { World.zoomFit(); });
  }

  /* ---------- records ---------- */
  function docsOf(snap) { var out = []; (snap.docs || []).forEach(function (d) { var v = d.exists === false ? null : d.data(); if (v && typeof v === 'object') { var o = Object.assign({}, v); o.id = d.id; out.push(o); } }); return out; }
  function stamp(o) { o.n = Number(o.n) || Date.parse(o.ts) || 0; return o; }
  function onBus(snap) {
    var fresh = [], all = docsOf(snap).map(function (d) { return { id: d.id, n: Number(d.n) || Date.parse(d.ts) || 0, from: str(d.from, 30), to: str(d.to, 30), kind: str(d.kind, 20) || 'note', text: str(d.text, 4000), amount: Number(d.amount) || 0 }; });
    all.sort(function (a, b) { return a.n - b.n || (a.id < b.id ? -1 : 1); });
    all.forEach(function (m) { if (!S.seen[m.id]) { S.seen[m.id] = 1; fresh.push(m); } });
    S.msgs = all; renderFeed(); routes(); if (S.sel) renderCard(); chatter(); renderTicker();
    if (!S.busLoaded) { S.busLoaded = true; all.slice(-5).forEach(function (m) { enqueue(m, 'replay'); }); }
    else fresh.slice(-15).forEach(function (m) { enqueue(m, 'live'); });
  }
  function onState(snap) {
    docsOf(snap).forEach(function (d) { if (d.id === 'company') S.company = d; else if (d.id === 'agents') S.agents = d; else if (d.id === 'bank') S.bank = d; else if (d.id === 'town') S.town = d; else if (d.id === 'school') S.school = d; });
    S.stateLoaded = true;
    renderHud(); renderAgents(); renderBank(); renderBoard(); renderArchive(); renderTown(); renderTicker();
  }
  function connect() {
    var c = window.claude;
    if (!c || typeof c.use !== 'function') {
      fetch('/api/status', { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (st) {
        if (st && st.ok && st.local) localMode(); else webMode();
      }).catch(function () { webMode(); });
      return;
    }
    timer = setTimeout(function () { if (!S.got) pill('wait', 'The island’s records can’t be reached yet. Still trying'); }, 10000);
    // optional: a collection that may not exist yet (votes). If it fails, it shows as empty and the connection pill is left alone.
    function sub(q, fn, optional) {
      q.onSnapshot(function (snap) {
        S.got = true; clearTimeout(timer);
        if (!S.connected) { S.connected = true; if (!playing) idlePill(); }
        try { fn(snap); } catch (e) { if (window.console) console.error(e); }
      }, function () {
        if (optional) { try { optional(); } catch (e) { if (window.console) console.error(e); } return; }
        S.connected = false; pill('off', 'Lost the connection to the island’s records');
      });
    }
    c.use('db').then(function (db) {
      if (!db) { clearTimeout(timer); pill('off', 'Live records are not available in this view'); renderMail(); return; }
      S.db = db;
      subscribeAll(db, sub);
      renderMail();
    });
    c.use('user').then(function (u) { if (u && u.can) u.can('data.write').then(function (v) { S.canWrite = v; renderMail(); }); });
  }
  function subscribeAll(db, sub) {
      sub(db.collection('bus').orderBy('n', 'desc').limit(300), onBus);
      sub(db.collection('state'), onState);
      sub(db.collection('tasks'), function (s) { S.tasks = docsOf(s).map(stamp).sort(function (a, b) { return a.n - b.n; }); renderBoard(); renderHonesty(); renderTicker(); });
      sub(db.collection('votes'), function (s) { S.votes = docsOf(s); renderHall(); }, function () { S.votes = []; renderHall(); });
      sub(db.collection('asks'), function (s) { S.asks = docsOf(s).map(stamp).sort(function (a, b) { return b.n - a.n; }); renderHud(); renderMail(); });
      sub(db.collection('reports'), function (s) { S.reports = docsOf(s).sort(function (a, b) { return str(a.id) < str(b.id) ? 1 : -1; }); renderGazette(); gazetteBadge(); });
      sub(db.collection('ledger').orderBy('n', 'desc').limit(200), function (s) { S.ledger = docsOf(s).map(stamp).sort(function (a, b) { return b.n - a.n; }); renderBank(); });
      sub(db.collection('decisions'), function (s) { S.decisions = docsOf(s).map(stamp).sort(function (a, b) { return b.n - a.n; }); renderArchive(); renderTicker(); });
      sub(db.collection('lessons'), function (s) { S.lessons = docsOf(s).map(stamp).sort(function (a, b) { return b.n - a.n; }); renderArchive(); });
      sub(db.collection('kudos'), function (s) { S.kudos = docsOf(s).map(stamp).sort(function (a, b) { return b.n - a.n; }); renderArchive(); renderCard(); });
      sub(db.collection('ideas'), function (s) { S.ideas = docsOf(s).map(stamp).sort(function (a, b) { return b.n - a.n; }); renderBoard(); });
      sub(db.collection('products'), function (s) { S.products = docsOf(s).map(stamp).sort(function (a, b) { return a.n - b.n; }); renderHud(); renderBoard(); });
  }

  /* Local interactive mode (tools/island_server.py): live polling + Mailbox writes backed by records.json. */
  function localMode() {
    S.web = false; S.canWrite = true;
    var data = {}, subs = [], loaded = false, last = null;
    function snapOf(q) {
      var docs = (data[q.name] || []).slice();
      if (q.field) docs.sort(function (a, b) { var x = a.data[q.field], y = b.data[q.field]; return (x < y ? -1 : x > y ? 1 : 0) * q.dir; });
      if (q.lim) docs = docs.slice(0, q.lim);
      return { docs: docs.map(function (d) { return { id: d.id, exists: true, data: function () { return d.data; } }; }) };
    }
    function coll(name) {
      var q = { name: name, field: null, dir: 1, lim: 0 };
      q.orderBy = function (f, d) { q.field = f; q.dir = d === 'desc' ? -1 : 1; return q; };
      q.limit = function (n) { q.lim = n; return q; };
      q.onSnapshot = function (cb) { subs.push([q, cb]); if (loaded) cb(snapOf(q)); return function () {}; };
      q.doc = function () {
        return {
          set: function (payload) {
            return fetch('/api/bus', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) }).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); load(); return r.json(); });
          }
        };
      };
      return q;
    }
    S.db = {
      collection: coll,
      doc: function (path) {
        var askId = String(path || '').replace(/^asks\//, '');
        return {
          update: function (payload) {
            return fetch('/api/asks/' + encodeURIComponent(askId) + '/answer', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) }).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); load(); return r.json(); });
          }
        };
      }
    };
    function label() { if (loaded && !playing) pill('live', 'Local live mode. Interactive Mailbox enabled'); }
    function load() {
      fetch('/api/records?t=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
        if (!j || !j.collections) return;
        if (j.exportedAt === last) { label(); return; }
        last = j.exportedAt; data = j.collections; loaded = true; S.got = true; S.connected = true;
        subs.forEach(function (x) { try { x[1](snapOf(x[0])); } catch (e) { if (window.console) console.error(e); } });
        label();
      }).catch(function () { if (!loaded) pill('off', 'Could not reach local records API'); });
    }
    subscribeAll({ collection: coll }, function (q, fn) { q.onSnapshot(fn); });
    idlePill = label;
    load(); setInterval(load, 5000);
    renderMail();
  }

  /* Plain web (outside Claude): read-only, fed by data/snapshot.json, which the company refreshes every work cycle. */
  function webMode() {
    S.web = true; S.canWrite = false;
    var data = {}, subs = [], loaded = false, last = null;
    function snapOf(q) {
      var docs = (data[q.name] || []).slice();
      if (q.field) docs.sort(function (a, b) { var x = a.data[q.field], y = b.data[q.field]; return (x < y ? -1 : x > y ? 1 : 0) * q.dir; });
      if (q.lim) docs = docs.slice(0, q.lim);
      return { docs: docs.map(function (d) { return { id: d.id, exists: true, data: function () { return d.data; } }; }) };
    }
    function coll(name) {
      var q = { name: name, field: null, dir: 1, lim: 0 };
      q.orderBy = function (f, d) { q.field = f; q.dir = d === 'desc' ? -1 : 1; return q; };
      q.limit = function (n) { q.lim = n; return q; };
      q.onSnapshot = function (cb) { subs.push([q, cb]); if (loaded) cb(snapOf(q)); return function () {}; };
      return q;
    }
    function ago(t) { var m = Math.max(0, Math.round((Date.now() - t) / 60000)); return m < 2 ? 'just now' : m < 90 ? m + ' minutes ago' : m < 2880 ? Math.round(m / 60) + ' hours ago' : Math.round(m / 1440) + ' days ago'; }
    function label() { if (loaded && !playing) pill('replay', 'Web view. Records refreshed ' + ago(Date.parse(last) || Date.now())); }
    function load() {
      fetch('data/snapshot.json?t=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
        if (!j || !j.collections) { if (!loaded) pill('off', 'No records published yet'); return; }
        if (j.exportedAt === last) { label(); return; }
        last = j.exportedAt; data = j.collections; loaded = true; S.got = true; S.connected = true;
        subs.forEach(function (x) { try { x[1](snapOf(x[0])); } catch (e) { if (window.console) console.error(e); } });
        label();
      }).catch(function () { if (!loaded) pill('off', 'The island’s records could not be loaded'); });
    }
    subscribeAll({ collection: coll }, function (q, fn) { q.onSnapshot(fn); });
    idlePill = label;
    load(); setInterval(load, 60000);
    renderMail();
  }

  function start(saved) {
    saved = saved || {};
    if (saved.filter && (saved.filter === 'all' || STAFF[saved.filter])) S.filter = saved.filter;
    if (saved.speed) S.speed = saved.speed;
    World.init({ canvas: $('#scene'), overlay: $('#overlay'), map: $('#map'), onSelect: function (id) { choose(id); }, onPlace: function (id, place) { setTab(place.tab); revealPanel(place.part ? 'town-' + place.part : null); } });
    buildRoster(); renderFilters(); wire(); renderHud(); renderAgents(); renderFeed(); renderGazette(); renderBank(); renderBoard(); renderArchive(); renderMail(); renderHall(); renderTown(); renderHonesty(); renderTicker();
    if (saved.tab && TABNAME[saved.tab]) setTab(saved.tab);
    $('#speedBtn').textContent = S.speed + 'x speed';
    connect();
  }
  var hot = window.claude && window.claude.hot;
  if (hot && hot.snapshot) hot.snapshot(function () { return { tab: S.tab, filter: S.filter, speed: S.speed }; });
  if (hot && hot.ready) hot.ready(start); else start((hot && hot.data) || {});
})();

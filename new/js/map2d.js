/* Kutch map (2D) – new/map2d.html, made by build_new.py (map2d_body, M2D_CSS).
   The Trust's projects, events and centres as pins on a street map or a satellite photo, drawn with Leaflet 1.9.4 and
   Leaflet.markercluster 1.5.3 (vendored in vendor/leaflet). Street map: OpenStreetMap tiles (© OpenStreetMap contributors); satellite
   photo and its labels © Esri. Talukas: OpenStreetMap; village outlines: Census of India 2001 via DataMeet (data/boundaries.json).

   Links: map2d.html#<item id> opens a place, #<program id> shows one program, #events shows only events.
   Pin mode – map2d.html#pin, for the Trust's team: drag a pin to its exact spot (or type, paste or use the phone's GPS),
   or add a new place by clicking the map. Changes stay in this browser (localStorage "kfffdt-map-pins") until they are
   copied into the Google Sheet or downloaded as a CSV for data-src/apply_pin_changes.py. Nothing is sent anywhere. */
(() => {
  'use strict';
  const root = document.getElementById('m2d');
  if (!root || !window.L) return;
  const D = JSON.parse(document.getElementById('m2d-data').textContent);
  const $ = s => root.querySelector(s);
  const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const norm = s => String(s || '').toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const PROG = D.programs, PI = Object.fromEntries(PROG.map((d, i) => [d.id, i])), TYPES = D.types, ITEMS = D.items, G = D.geo, I = D.icons, COLS = D.cols;
  const IDX = Object.fromEntries(ITEMS.map((it, j) => [it.id, j]));
  const NOPROG = { color: '#1d2a1f', svg: I.pin, short: '' };
  const progOf = it => PROG[PI[it.program[0]]] || NOPROG;
  const progNames = ps => ps.map(p => PROG[PI[p]] && PROG[PI[p]].short).filter(Boolean).join(', ');
  const placeTxt = it => (it.place || '') + (it.taluka && !(it.place || '').includes(it.taluka) ? `${it.place ? ', ' : ''}${it.taluka} taluka` : '');
  const fx = x => (+x).toFixed(6);
  const REDUCE = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const COARSE = matchMedia('(pointer: coarse)').matches;
  const KUTCH = L.latLngBounds([22.62, 68.12], [24.72, 71.25]);
  const NEAR_KUTCH = KUTCH.pad(.25);
  const body = $('.m2-body'), qin = $('#m2-q'), bar = $('.m2-pinbar'), addBtn = bar.querySelector('.add');

  const setHH = () => root.style.setProperty('--hh', ((document.querySelector('header') || {}).offsetHeight || 67) + 'px');
  setHH(); addEventListener('resize', setHH);

  // ---------------- the map and its two backgrounds ----------------
  const map = L.map('m2-map', { zoomControl: false, minZoom: 7, maxZoom: 19, zoomSnap: 1,   // whole zoom levels only: in-between levels show hairline seams between tiles in Chrome
    maxBounds: [[21.2, 66.6], [26, 73.4]], maxBoundsViscosity: .85,
    fadeAnimation: !REDUCE, zoomAnimation: !REDUCE, markerZoomAnimation: !REDUCE });
  L.control.zoom({ position: 'bottomright' }).addTo(map);
  map.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
  map.attributionControl.getContainer().tabIndex = 0;   // on a phone the credits fit one line; a tap opens them in full
  const HOME = L.latLngBounds(ITEMS.map(it => [it.lat, it.lon])).pad(.06);   // all the pins: a closer first view than the whole district with the Rann
  map.fitBounds(HOME, { animate: false });
  const OSM = '© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors';
  const ESRI = 'https://server.arcgisonline.com/ArcGIS/rest/services/';
  const BASE = {
    map: { label: 'Map', thumb: 'https://tile.openstreetmap.org/11/1420/888.png',
      layer: L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: OSM }) },
    sat: { label: 'Satellite', thumb: ESRI + 'World_Imagery/MapServer/tile/10/444/710',
      layer: L.layerGroup([
        L.tileLayer(ESRI + 'World_Imagery/MapServer/tile/{z}/{y}/{x}', { maxZoom: 19, maxNativeZoom: 18, attribution: 'Satellite photo: Esri, Maxar, Earthstar Geographics, and the GIS User Community' }),
        L.tileLayer(ESRI + 'Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}', { maxZoom: 19, maxNativeZoom: 18 }),
      ]) },
  };
  let base = '', prevBase = 'sat';
  const baseBtn = $('.m2-base');
  function setBase(k) {
    if (k === base) return;
    if (base) map.removeLayer(BASE[base].layer);
    base = k; BASE[k].layer.addTo(map);
    root.classList.toggle('m2-sat', k === 'sat');
    const o = k === 'sat' ? 'map' : 'sat';
    baseBtn.style.backgroundImage = `url("${BASE[o].thumb}")`;
    baseBtn.querySelector('b').textContent = BASE[o].label;
    baseBtn.setAttribute('aria-label', o === 'sat' ? 'Show the satellite photo' : 'Show the street map');
    styleLines();
  }
  baseBtn.addEventListener('click', () => setBase(base === 'sat' ? 'map' : 'sat'));
  const zoomCls = () => { const z = map.getZoom(); root.classList.toggle('m2-lz', z >= 13); root.classList.toggle('m2-zlo', z < 10); vilShow(); };
  map.on('zoomend', zoomCls);
  if (window.ResizeObserver) new ResizeObserver(() => map.invalidateSize({ pan: false })).observe($('.m2-map'));

  // ---------------- district, taluka and village outlines (data/boundaries.json, scene units -> lat/lon) ----------------
  let BQ = 50, TAL = [], VIL = [];
  const itemVil = [];
  const toLL = (x, z) => [G.latc - z / BQ / G.kmy, G.lonc + x / BQ / G.kmx];
  const ringsOf = rs => rs.map(r => { const o = []; for (let i = 0; i < r.length; i += 2) o.push(toLL(r[i], r[i + 1])); return o; });
  const boxOf = rs => { let a = 90, b = -90, c = 180, d = -180; for (const r of rs) for (const [la, lo] of r) { if (la < a) a = la; if (la > b) b = la; if (lo < c) c = lo; if (lo > d) d = lo; } return [a, b, c, d]; };
  const inRing = (la, lo, r) => { let s = false; for (let i = 0, k = r.length - 1; i < r.length; k = i++) { const [ai, oi] = r[i], [ak, ok] = r[k]; if ((ai > la) !== (ak > la) && lo < (ok - oi) * (la - ai) / (ak - ai) + oi) s = !s; } return s; };
  const inShape = (la, lo, s) => la >= s.b[0] && la <= s.b[1] && lo >= s.b[2] && lo <= s.b[3] && s.ll.reduce((x, r) => x !== inRing(la, lo, r), false);
  const villageAt = (la, lo) => VIL.findIndex(v => inShape(la, lo, v));
  const talukaAt = (la, lo) => TAL.findIndex(t => inShape(la, lo, t));
  const centroid = r => { let a = 0, x = 0, y = 0; for (let i = 0, k = r.length - 1; i < r.length; k = i++) { const f = r[k][1] * r[i][0] - r[i][1] * r[k][0]; a += f; x += (r[k][1] + r[i][1]) * f; y += (r[k][0] + r[i][0]) * f; } return a ? [y / (3 * a), x / (3 * a)] : r[0]; };
  const cv = L.canvas({ padding: .4 });
  const lineG = L.layerGroup().addTo(map), vilG = L.layerGroup(), hiG = L.layerGroup().addTo(map), meG = L.layerGroup().addTo(map), ghostG = L.layerGroup();
  let distL = null, talL = [], vilL = [];
  function styleLines() {
    const sat = base === 'sat';
    if (distL) distL.setStyle({ color: sat ? '#fff' : '#2e5b3b', opacity: sat ? .9 : .75 });
    talL.forEach(l => l.setStyle({ color: sat ? '#fff' : '#2e5b3b', opacity: sat ? .75 : .55 }));
    vilL.forEach(l => l.setStyle({ color: sat ? '#f6e7b0' : '#8a6d3b', opacity: sat ? .6 : .5 }));
  }
  function vilShow() { const on = map.getZoom() >= 12; if (on !== map.hasLayer(vilG)) on ? vilG.addTo(map) : map.removeLayer(vilG); }
  fetch('data/boundaries.json').then(r => r.ok ? r.json() : Promise.reject(new Error('boundaries ' + r.status))).then(B => {
    BQ = B.q;
    distL = L.polygon(ringsOf(B.district), { renderer: cv, interactive: false, fill: false, weight: 2.4, attribution: 'Talukas © OpenStreetMap contributors · Villages: Census of India 2001 via DataMeet' }).addTo(lineG);
    TAL = B.talukas.map(t => { const ll = ringsOf(t.r); return { n: t.n, ll, b: boxOf(ll) }; });
    VIL = B.villages.map(v => { const ll = ringsOf(v.r); return { n: v.n, t: v.t, ll, b: boxOf(ll), k: norm(v.n) }; });
    talL = TAL.map(t => L.polygon(t.ll, { renderer: cv, interactive: false, fill: false, weight: 1.3, dashArray: '6 5' }).addTo(lineG));
    TAL.forEach(t => L.marker(centroid(t.ll.reduce((a, r) => r.length > a.length ? r : a, [])), { icon: L.divIcon({ className: 'm2-tal', html: `<span>${esc(t.n)}</span>`, iconSize: [0, 0] }), interactive: false, keyboard: false }).addTo(lineG));
    vilL = VIL.map(v => L.polygon(v.ll, { renderer: cv, interactive: false, fill: false, weight: .9 }).addTo(vilG));
    styleLines(); zoomCls();
    ITEMS.forEach((it, j) => { itemVil[j] = it.area && it.area.v != null ? it.area.v : villageAt(it.lat, it.lon); });
    const dl = (id, names) => { const e = document.createElement('datalist'); e.id = id; e.innerHTML = names.map(n => `<option value="${esc(n)}">`).join(''); root.appendChild(e); };
    dl('m2-vils', [...new Set(VIL.map(v => v.n))].sort()); dl('m2-tals', TAL.map(t => t.n).sort());
    if (view === 'item') { hiItem(sel); if (pinMode) renderCard(true); }
    else if (view === 'list' && F.q) renderList(visible());
  }).catch(e => console.warn(e));
  function hiShape(sh, color) { hiG.clearLayers(); if (sh) L.polygon(sh.ll, { interactive: false, color, weight: 2.5, opacity: .95, fillColor: color, fillOpacity: .1 }).addTo(hiG); }
  function hiItem(j) { const a = ITEMS[j].area; hiShape(a ? (a.v != null ? VIL[a.v] : TAL[a.t]) : null, progOf(ITEMS[j]).color); }

  // ---------------- pins ----------------
  const pinIcon = (it, cls) => { const d = progOf(it); return L.divIcon({ className: `m2-pin m2-t-${it.type}${cls || ''}`, iconSize: [30, 36], iconAnchor: [15, 35],
    html: `<span class="m2-pp" style="--c:${d.color}">${d.svg}</span><span class="m2-pl"><b>${esc(it.short || it.title || 'New place')}</b>${it.vil || it.place ? `<small>${esc(it.vil || it.place)}</small>` : ''}</span>` }); };
  const clusterIcon = c => {
    const ms = c.getAllChildMarkers(), n = ms.length, cnt = new Map();
    ms.forEach(m => cnt.set(m.options.c, (cnt.get(m.options.c) || 0) + 1));
    let a = 0;
    const st = [...cnt].sort((x, y) => y[1] - x[1]).map(([col, k]) => { const s = `${col} ${(a / n * 360).toFixed(1)}deg ${((a + k) / n * 360).toFixed(1)}deg`; a += k; return s; });
    const s = n < 10 ? 36 : n < 40 ? 42 : 50;
    return L.divIcon({ className: 'm2-cl', html: `<span style="background:conic-gradient(${st.join(',')})"><b>${n}</b></span>`, iconSize: [s, s] });
  };
  const cluster = L.markerClusterGroup({ showCoverageOnHover: false, spiderfyOnMaxZoom: true, animate: !REDUCE, iconCreateFunction: clusterIcon,
    maxClusterRadius: z => z < 10 ? 58 : z < 12 ? 46 : z < 14 ? 34 : z < 16 ? 22 : 12, spiderLegPolylineOptions: { weight: 1.5, color: '#1d2a1f', opacity: .55 } }).addTo(map);
  const marks = ITEMS.map((it, j) => L.marker([it.lat, it.lon], { icon: pinIcon(it), title: `${it.title} – ${placeTxt(it)}`, riseOnHover: true, c: progOf(it).color }).on('click', () => select(j)));
  const flat = L.layerGroup();          // pin mode: no clusters, every pin draggable
  const pm = {}, am = {};
  const isNew = r => typeof r === 'string';
  const newById = id => store.added.find(a => a.id === id);
  const curLL = j => { const m = pinMode && store.moved[ITEMS[j].id]; return m ? m : [ITEMS[j].lat, ITEMS[j].lon]; };
  const iconFor = j => pinIcon(ITEMS[j], (sel === j ? ' m2-on' : '') + (pinMode && store.moved[ITEMS[j].id] ? ' m2-mv' : ''));
  const newIcon = a => pinIcon(Object.assign({}, a, { vil: a.place }), ' m2-nw' + (sel === 'n:' + a.id ? ' m2-on' : ''));
  function refresh(r) {
    if (r == null) return;
    if (isNew(r)) { const a = newById(r.slice(2)); if (a && am[a.id]) am[a.id].setIcon(newIcon(a)); return; }
    marks[r].setIcon(pinIcon(ITEMS[r], sel === r ? ' m2-on' : '')); marks[r].setZIndexOffset(sel === r ? 1000 : 0);
    if (pm[r]) { pm[r].setIcon(iconFor(r)); pm[r].setZIndexOffset(sel === r ? 1000 : 0); }
  }
  function setSel(r) { const old = sel; sel = r; refresh(old); refresh(r); }
  const afterDrag = fn => e => { const p = e.target.getLatLng(); setTimeout(() => fn(p.lat, p.lng), 0); };
  function pmark(j) {
    return pm[j] || (pm[j] = L.marker(curLL(j), { icon: iconFor(j), draggable: true, autoPan: true, riseOnHover: true, title: ITEMS[j].title, c: progOf(ITEMS[j]).color })
      .on('click', () => select(j, { fly: false })).on('dragend', afterDrag((la, lo) => { setPos(j, la, lo); select(j, { fly: false }); })));
  }
  function amark(a) {
    return am[a.id] || (am[a.id] = L.marker([a.lat, a.lon], { icon: newIcon(a), draggable: true, autoPan: true, riseOnHover: true, title: a.title || 'New place' })
      .on('click', () => selectNew(a.id, false)).on('dragend', afterDrag((la, lo) => { setPos('n:' + a.id, la, lo); selectNew(a.id, false); })));
  }

  // ---------------- filters, search and the list ----------------
  const F = { p: new Set(), t: new Set(Object.keys(TYPES)), q: '' };
  let qRaw = '';
  const hay = ITEMS.map(it => norm([it.title, it.short, it.place, it.taluka, it.vil, it.when, progNames(it.program)].join(' ')));
  const shows = j => { const it = ITEMS[j]; return (!F.p.size || it.program.some(p => F.p.has(p))) && F.t.has(it.type) && (!F.q || F.q.split(' ').every(w => hay[j].includes(w))); };
  const ORDER = ITEMS.map((_, j) => j).sort((a, b) => PI[ITEMS[a].program[0]] - PI[ITEMS[b].program[0]] || ITEMS[a].place.localeCompare(ITEMS[b].place) || ITEMS[a].title.localeCompare(ITEMS[b].title));
  // pin mode lists the computer's guesses first: they are the pins most worth checking
  const HOW = { 'middle of the Census outline': [0, 'rough', 'a computer guess: the middle of the village on the Census map'],
    'village centre': [1, 'guess', 'a computer guess: the village centre on OpenStreetMap'],
    'pond nearest the village': [2, 'guess', 'a computer guess: the pond nearest the village, as seen from space'],
    "pond with the tank's name": [3, '', "a pond with the tank's name on OpenStreetMap"],
    'Latitude/Longitude in the sheet': [4, '', 'the Latitude and Longitude typed into the sheet'] };
  const howOf = it => HOW[it.how] || [it.approx ? 0 : 4, it.approx ? 'rough' : '', it.approx ? 'an approximate spot' : ''];
  const PORDER = ORDER.slice().sort((a, b) => howOf(ITEMS[a])[0] - howOf(ITEMS[b])[0]);
  const visible = () => (pinMode ? PORDER : ORDER).filter(shows);
  const hl = s => { const t = String(s || ''), k = qRaw.trim().toLowerCase(), i = k ? t.toLowerCase().indexOf(k) : -1; return i < 0 ? esc(t) : esc(t.slice(0, i)) + '<mark>' + esc(t.slice(i, i + k.length)) + '</mark>' + esc(t.slice(i + k.length)); };
  const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
  function tagFor(j) {
    if (!pinMode) return '';
    const it = ITEMS[j];
    if (store.moved[it.id]) return '<em class="m2-tag">moved</em>';
    const h = howOf(it)[1];
    return h ? `<em class="m2-tag${h === 'rough' ? ' bad' : ''}">${h}</em>` : '';
  }
  const rowHtml = j => { const it = ITEMS[j], d = progOf(it), T = TYPES[it.type];
    return `<li><button type="button" data-j="${j}" style="--c:${d.color}"${sel === j ? ' aria-current="true"' : ''}><i class="m2-ri m2-t-${it.type}">${d.svg}</i>`
      + `<span><b>${hl(it.title)}</b><small>${esc(T.label)} · ${hl(placeTxt(it))}${it.when ? ' · ' + esc(it.when) : ''}</small></span>${tagFor(j)}</button></li>`; };
  const newRow = a => `<li><button type="button" data-n="${esc(a.id)}"><i class="m2-ri" style="--c:#1d2a1f">${I.plus}</i><span><b>${esc(a.title || 'New place (no title yet)')}</b><small>${esc(placeTxt(a) || 'no village yet')}</small></span>${missing(a).length ? '<em class="m2-tag bad">incomplete</em>' : '<em class="m2-tag new">new</em>'}</button></li>`;
  const missing = a => [!a.title && 'Title', !a.program.length && 'Programs', !a.place && 'Village or place'].filter(Boolean);
  function renderList(vis) {
    const vq = F.q.length >= 2 && VIL.length ? VIL.map((v, i) => [v, i]).filter(([v]) => v.k.includes(F.q)).sort(([a], [b]) => b.k.startsWith(F.q) - a.k.startsWith(F.q) || a.n.localeCompare(b.n)).slice(0, 5) : [];
    const filtered = F.p.size || F.t.size < Object.keys(TYPES).length || F.q;
    let h = `<div class="m2-count"><span>${plural(vis.length, 'place')}${filtered ? ' shown' : ' on the map'}</span>${filtered ? '<button type="button" data-a="reset">Show all</button>' : ''}</div>`;
    if (pinMode) {
      const g = vis.filter(j => howOf(ITEMS[j])[1] && !store.moved[ITEMS[j].id]).length;
      h += `<div class="m2-help" style="margin-top:4px"><b>Pin mode.</b> Pick a place, then drag its pin to the exact spot on the satellite photo.${g ? ` ${plural(g, 'pin')} marked <b>rough</b> or <b>guess</b> were placed by the computer – check those first.` : ''}</div>`;
      if (store.added.length) h += `<div class="m2-list"><h3>Your new places</h3><ul>${store.added.map(newRow).join('')}</ul></div>`;
    }
    if (vq.length) h += `<div class="m2-list"><h3>Villages</h3><ul>${vq.map(([v, i]) => { const n = itemVil.filter(x => x === i).length;
      return `<li><button type="button" data-v="${i}"><i class="m2-ri vil">${I.village}</i><span><b>${hl(v.n)}</b><small>Village · ${esc(TAL[v.t] ? TAL[v.t].n : '')} taluka · ${n ? plural(n, 'place') + ' of the Trust' : 'no pins yet'}</small></span></button></li>`; }).join('')}</ul></div>`;
    h += vis.length ? `<div class="m2-list">${vq.length || (pinMode && store.added.length) ? '<h3>Projects, events and centres</h3>' : ''}<ul>${vis.map(rowHtml).join('')}</ul></div>`
      : vq.length ? '' : `<p class="m2-empty">Nothing matches${qRaw ? ` “${esc(qRaw)}”` : ''}. Try another spelling, or <button type="button" data-a="reset">show everything</button>.</p>`;
    body.innerHTML = h;
  }
  function apply(fit) {
    const vis = visible();
    if (pinMode) { flat.clearLayers(); vis.forEach(j => flat.addLayer(pmark(j))); store.added.forEach(a => flat.addLayer(amark(a))); }
    else { cluster.clearLayers(); cluster.addLayers(vis.map(j => marks[j])); }
    if (view === 'list') renderList(vis);
    if (fit) {
      const b = vis.length ? L.latLngBounds(vis.map(curLL)).pad(.04) : KUTCH;
      REDUCE ? map.fitBounds(b, { padding: [30, 30], maxZoom: 13 }) : map.flyToBounds(b, { padding: [30, 30], maxZoom: 13, duration: .8 });
    }
  }
  function syncChips() {
    root.querySelectorAll('.m2-head [data-p]').forEach(b => b.setAttribute('aria-pressed', F.p.has(b.dataset.p)));
    root.querySelectorAll('.m2-ty [data-t]').forEach(b => b.setAttribute('aria-pressed', F.t.has(b.dataset.t)));
    $('.m2-qx').hidden = !qin.value;
  }
  root.querySelectorAll('.m2-head [data-p]').forEach(b => b.addEventListener('click', () => { const p = b.dataset.p; F.p.has(p) ? F.p.delete(p) : F.p.add(p); syncChips(); toList(); apply(true); }));
  root.querySelectorAll('.m2-ty [data-t]').forEach(b => b.addEventListener('click', () => { const t = b.dataset.t; F.t.has(t) ? F.t.delete(t) : F.t.add(t); syncChips(); toList(); apply(false); }));
  qin.addEventListener('input', () => { qRaw = qin.value; F.q = norm(qRaw); syncChips(); toList(); apply(false); });
  qin.addEventListener('keydown', e => {
    if (e.key === 'Enter') { const b = body.querySelector('[data-j],[data-v],[data-n]'); if (b) { e.preventDefault(); b.click(); } }
    else if (e.key === 'Escape' && qin.value) { e.stopPropagation(); qin.value = ''; qin.dispatchEvent(new Event('input')); }
  });
  $('.m2-qx').addEventListener('click', () => { qin.value = ''; qin.dispatchEvent(new Event('input')); qin.focus(); });
  function resetFilters() { F.p.clear(); F.t = new Set(Object.keys(TYPES)); qin.value = qRaw = F.q = ''; syncChips(); toList(); apply(true); }

  // ---------------- the panel: list, one place, a village, a new place, your changes ----------------
  let view = 'list', sel = null, pinMode = false, adding = false;
  const top = () => `<div class="m2-ctop"><button type="button" data-a="back">${I.back}All places</button></div>`;
  function openCard(v) {
    view = v;
    if (!root.classList.contains('m2-open')) { root.classList.add('m2-open'); map.invalidateSize({ pan: false }); }
  }
  function toList() {
    if (view === 'list') return;
    view = 'list'; setSel(null); hiG.clearLayers();
    root.classList.remove('m2-open'); map.invalidateSize({ pan: false });
    setHash('');
  }
  function closeCard() { const was = sel; toList(); renderList(visible()); const b = typeof was === 'number' && body.querySelector(`[data-j="${was}"]`); if (b) { b.scrollIntoView({ block: 'center' }); b.focus({ preventScroll: true }); } }
  function goTo(ll, j) {
    const z = Math.max(map.getZoom(), pinMode ? 17 : 15);
    const done = () => { if (!pinMode && typeof j === 'number') cluster.zoomToShowLayer(marks[j], () => {}); };
    if (REDUCE) { map.setView(ll, z, { animate: false }); done(); }
    else { map.once('moveend', done); map.flyTo(ll, z, { duration: .9 }); }
  }
  function select(j, o = {}) {
    setSel(j); openCard('item'); renderCard();
    hiItem(j);
    if (o.fly !== false) goTo(curLL(j), j);
    setHash(ITEMS[j].id);
    const b = body.querySelector('.m2-ctop button'); if (b && o.focus !== false) b.focus({ preventScroll: true });
  }
  function selectNew(id, fly = true) {
    const a = newById(id); if (!a) return;
    setSel('n:' + id); openCard('new'); renderCard(); hiG.clearLayers();
    if (fly) goTo([a.lat, a.lon]);
    setHash('');
  }
  function openVillage(i) {
    const v = VIL[i], here = ORDER.filter(j => itemVil[j] === i);
    setSel(null); openCard('village');
    body.innerHTML = top() + `<div class="m2-c"><div class="m2-cin" style="--c:var(--green)"><div class="m2-ck"><i>${I.village}</i>Village</div><h2>${esc(v.n)}</h2><p class="m2-line">${I.taluka}<span>${esc(TAL[v.t] ? TAL[v.t].n : '')} taluka</span></p>`
      + (here.length ? `<p class="m2-ct">The Trust's work here:</p></div><div class="m2-list"><ul>${here.map(rowHtml).join('')}</ul></div></div>`
        : `<p class="m2-ct">No project of the Trust is pinned in ${esc(v.n)} yet. <a href="contact.html">Tell us about work here</a>.</p></div></div>`);
    body.scrollTop = 0;
    hiShape(v, '#2e5b3b');
    const b = L.latLngBounds(v.ll.flat());
    REDUCE ? map.fitBounds(b, { padding: [40, 40], maxZoom: 15 }) : map.flyToBounds(b, { padding: [40, 40], maxZoom: 15, duration: .9 });
    body.querySelector('.m2-ctop button').focus({ preventScroll: true });
  }
  function where(la, lo) {
    if (!VIL.length) return 'loading the village outlines…';
    const vi = villageAt(la, lo), ti = talukaAt(la, lo);
    return (vi >= 0 ? `inside <b>${esc(VIL[vi].n)}</b> village, ` : 'outside every village outline, ') + (ti >= 0 ? `${esc(TAL[ti].n)} taluka` : vi >= 0 && TAL[VIL[vi].t] ? `${esc(TAL[VIL[vi].t].n)} taluka` : 'outside the talukas');
  }
  const llTools = (la, lo, extra) => `<label for="m2-ll">Latitude, longitude</label><input id="m2-ll" value="${fx(la)}, ${fx(lo)}" inputmode="decimal" autocomplete="off" spellcheck="false" aria-describedby="m2-llh">`
    + `<div class="m2-btns">${extra}<button type="button" data-a="gps">${I.gps}I'm here</button><a href="https://www.google.com/maps/search/?api=1&query=${fx(la)}%2C${fx(lo)}" target="_blank" rel="noopener">Google Maps ↗</a></div>`
    + `<p id="m2-llh" style="margin:10px 0 0">Drag the pin on the map, or paste numbers from Google Maps (right-click the spot there, then click the numbers to copy them) and press Enter. Standing at the place? Press <b>I'm here</b>.</p>`;
  function cardItem(j) {
    const it = ITEMS[j], d = progOf(it), T = TYPES[it.type], [la, lo] = curLL(j), h = howOf(it), mv = store.moved[it.id];
    const in3d = 'explore.html#' + (it.type === 'event' ? 'events/' : it.program[0] + '/') + encodeURIComponent(it.id);
    const give = it.type === 'event' ? ['support.html?program=' + d.id, 'Support this work'] : ['support.html?project=' + encodeURIComponent(it.id), it.type === 'centre' ? 'Support this centre' : 'Support this project'];
    const tools = pinMode ? `<div class="m2-pt"><h3>Exact spot</h3>${h[2] ? `<p>${mv ? 'Before your change the pin was at' : 'The pin is at'} ${esc(h[2])}.</p>` : ''}<p>Census map: ${where(la, lo)}.</p>`
      + llTools(la, lo, `<button type="button" class="pri" data-a="copyll">${I.copy}Copy for the sheet</button>${mv ? `<button type="button" data-a="undo">${I.undo}Undo</button>` : ''}`)
      + `<p style="margin:8px 0 0">Then in the sheet, click this row's <b>Latitude</b> cell and paste – Longitude fills in too.${it.approx ? ' Empty its <b>Approximate location</b> cell.' : ''}</p></div>` : '';
    return top() + `<article class="m2-c" aria-labelledby="m2-ct">` + (it.img ? `<figure class="m2-cimg"><img src="${esc(it.img)}" alt="${esc(it.img_alt || it.title)}"></figure>` : '')
      + `<div class="m2-cin" style="--c:${d.color}"><div class="m2-ck"><i>${TYPES[it.type].svg}</i>${esc(progNames(it.program))} · ${esc(T.label)}</div>`
      + `<h2 id="m2-ct">${esc(it.title)}</h2><p class="m2-line">${I.pin}<span>${esc(placeTxt(it))}${it.approx ? '<em>approximate spot</em>' : ''}</span></p>`
      + (it.when ? `<p class="m2-line">${I.cal}<span>${esc(it.when)}</span></p>` : '') + tools
      + `<p class="m2-ct">${esc(it.text)}</p>`
      + (pinMode ? '' : `<div class="m2-acts"><a href="https://www.google.com/maps/dir/?api=1&destination=${fx(la)}%2C${fx(lo)}" target="_blank" rel="noopener">${I.dir}Directions</a><a href="${in3d}">${I.cube}See in 3D</a><button type="button" data-a="share">${I.share}Share</button></div>`)
      + (it.link ? `<a class="m2-more" href="${esc(it.link)}">${esc(it.link_label || 'Read more')} →</a>` : '')
      + (pinMode ? '' : `<a class="m2-give" href="${give[0]}">${I.heart}${give[1]}</a><p class="m2-ll"><span>${fx(la)}, ${fx(lo)}</span><button type="button" data-a="copyll">${I.copy}Copy</button></p>`)
      + `</div></article>`;
  }
  const field = (lab, f, v, req, hint, attr = '') => `<div><label for="m2-f-${f}"${req ? ' class="m2-req"' : ''}>${lab}</label><input id="m2-f-${f}" data-f="${f}" value="${esc(v)}" autocomplete="off" ${attr}>${hint ? `<small>${hint}</small>` : ''}</div>`;
  function cardNew(a) {
    const miss = missing(a);
    return top() + `<div class="m2-c"><div class="m2-cin" style="--c:#1d2a1f"><div class="m2-ck"><i>${I.plus}</i>New place</div><h2 id="m2-nt">${esc(a.title || 'New place')}</h2>`
      + `<p class="m2-line">${I.pin}<span>Census map: ${where(a.lat, a.lon)}.</span></p></div>`
      + `<div class="m2-f">` + field('Title', 'title', a.title, true, 'What it is or what happened, e.g. “Ram Sagar tank revived”')
      + `<div class="row">${field('Pin label', 'short', a.short, false, 'Short name on the pin')}<div><label for="m2-f-type">Type</label><select id="m2-f-type" data-f="type">${Object.entries(TYPES).map(([k, t]) => `<option value="${k}"${a.type === k ? ' selected' : ''}>${esc(t.label)}</option>`).join('')}</select></div></div>`
      + `<label class="m2-req" id="m2-f-pl">Programs</label><div class="m2-chips" role="group" aria-labelledby="m2-f-pl">${PROG.map(d => `<button class="m2-chip" type="button" style="--c:${d.color}" data-np="${d.id}" aria-pressed="${a.program.includes(d.id)}"><i>${d.svg}</i>${esc(d.short)}</button>`).join('')}</div>`
      + `<div class="row">${field('Village or place', 'place', a.place, true, 'As on the Census map', 'list="m2-vils"')}${field('Taluka', 'taluka', a.taluka, false, '', 'list="m2-tals"')}</div>`
      + field('Date', 'when', a.when, false, 'e.g. 14 March 2024, or 2019 – 2023')
      + `<label for="m2-f-text">Description</label><textarea id="m2-f-text" data-f="text">${esc(a.text)}</textarea>`
      + field('Link', 'link', a.link, false, 'Optional: a page of this site or a news story', 'inputmode="url"') + `</div>`
      + `<div class="m2-cin"><div class="m2-pt"><h3>Exact spot</h3>` + llTools(a.lat, a.lon, '') + `</div>`
      + `<p class="m2-ct m2-miss"${miss.length ? '' : ' hidden'}>Still needed for the sheet: <b>${miss.join(', ')}</b>.</p>`
      + `<div class="m2-btns"><button type="button" class="pri" data-a="copyrow">${I.copy}Copy row for the sheet</button><button type="button" class="del" data-a="del">Delete</button></div>`
      + `<p class="m2-ct" style="font-size:.8rem;color:var(--muted)">Saved in this browser as you type. In the sheet, click the first empty row's <b>Show on map</b> cell and paste.</p></div></div>`;
  }
  function cardChanges() {
    const mv = Object.entries(store.moved).filter(([id]) => IDX[id] != null), nw = store.added;
    if (!mv.length && !nw.length) return top() + '<div class="m2-c"><div class="m2-cin"><h2>Your changes</h2><p class="m2-ct">No changes yet. Pick a place and drag its pin to the exact spot, or press <b>Add a place</b> and click the map.</p></div></div>';
    return top() + `<div class="m2-c"><div class="m2-cin"><h2>Your changes</h2><p class="m2-ct">Kept in this browser only – nothing is sent anywhere. Put them in the Google Sheet, or download the file and send it to whoever updates the website.</p></div>`
      + '<div class="m2-list">' + (mv.length ? `<h3>Moved pins · ${mv.length}</h3><ul>${mv.map(([id]) => rowHtml(IDX[id])).join('')}</ul>` : '')
      + (nw.length ? `<h3>New places · ${nw.length}</h3><ul>${nw.map(newRow).join('')}</ul>` : '') + '</div>'
      + `<div class="m2-cin"><div class="m2-btns"><button type="button" class="pri" data-a="dl">${I.down}Download changes (CSV)</button><button type="button" class="del" data-a="clear">Clear all</button></div></div>`
      + '<div class="m2-help"><b>Putting them in the Google Sheet</b><ol><li>A moved pin: open it here, press <b>Copy for the sheet</b>, then click that row\'s <b>Latitude</b> cell and paste – Longitude fills in too. Empty its <b>Approximate location</b> cell.</li>'
      + '<li>A new place: open it, press <b>Copy row for the sheet</b>, then click the first empty row\'s <b>Show on map</b> cell and paste.</li></ol></div></div>';
  }
  function renderCard(keep) {
    const st = body.scrollTop;
    body.innerHTML = view === 'item' ? cardItem(sel) : view === 'new' ? cardNew(newById(sel.slice(2))) : view === 'changes' ? cardChanges() : '';
    body.scrollTop = keep ? st : 0;
  }
  function showChanges() { setSel(null); hiG.clearLayers(); openCard('changes'); renderCard(); setHash(''); body.querySelector('.m2-ctop button').focus({ preventScroll: true }); }

  body.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b || !body.contains(b)) return;
    if (b.dataset.j != null) return select(+b.dataset.j);
    if (b.dataset.v != null) return openVillage(+b.dataset.v);
    if (b.dataset.n != null) return selectNew(b.dataset.n);
    if (b.dataset.np != null) { const a = newById(sel.slice(2)), p = b.dataset.np; a.program = a.program.includes(p) ? a.program.filter(x => x !== p) : [...a.program, p]; b.setAttribute('aria-pressed', a.program.includes(p)); changedNew(a); return; }
    const act = b.dataset.a, it = typeof sel === 'number' ? ITEMS[sel] : null, a = isNew(sel) ? newById(sel.slice(2)) : null;
    if (act === 'back') closeCard();
    else if (act === 'reset') resetFilters();
    else if (act === 'share' && it) share(it);
    else if (act === 'copyll' && it) { const [la, lo] = curLL(sel); copy(pinMode ? `${fx(la)}\t${fx(lo)}` : `${fx(la)}, ${fx(lo)}`, pinMode ? '<b>Copied</b> – click the row\'s Latitude cell in the sheet and paste' : '<b>Copied</b> the latitude and longitude'); }
    else if (act === 'undo' && it) { delete store.moved[it.id]; pmark(sel).setLatLng([it.lat, it.lon]); save(); refresh(sel); drawGhosts(); renderCard(true); toast('Back where it was'); }
    else if (act === 'gps') locate((la, lo, acc) => {
      if (!NEAR_KUTCH.contains([la, lo])) return toast('You seem to be outside Kutch, so the pin stays where it is');
      setPos(sel, la, lo); map.setView([la, lo], 18);
      toast(acc > 30 ? `Pin moved to where you are, but the phone is only sure to within ${Math.round(acc)} m. Wait a minute in the open and press again.` : `Pin moved to where you are (to within ${Math.round(acc)} m)`, 6000);
    });
    else if (act === 'copyrow' && a) { const m = missing(a); copy(COLS.map(c => tsv(rowNew(a, newIds()[a.id])[c])).join('\t'), m.length ? `<b>Copied</b> – but the sheet will also need: ${m.join(', ')}` : '<b>Copied</b> – click the first empty row\'s “Show on map” cell in the sheet and paste'); }
    else if (act === 'del' && a) { if (!confirm(`Delete “${a.title || 'New place'}” from your changes?`)) return; store.added = store.added.filter(x => x !== a); if (am[a.id]) { flat.removeLayer(am[a.id]); delete am[a.id]; } save(); closeCard(); apply(); }
    else if (act === 'dl') download();
    else if (act === 'clear') {
      const n = Object.keys(store.moved).length + store.added.length;
      if (!confirm(`Remove all ${plural(n, 'change')} from this browser? Download them first if you still need them.`)) return;
      Object.keys(store.moved).forEach(id => { const j = IDX[id]; delete store.moved[id]; if (j != null && pm[j]) { pm[j].setLatLng([ITEMS[j].lat, ITEMS[j].lon]); refresh(j); } });
      store.added.forEach(x => { if (am[x.id]) { flat.removeLayer(am[x.id]); delete am[x.id]; } });
      store.added = []; save(); drawGhosts(); apply(); renderCard(); toast('All changes cleared');
    }
  });
  function changedNew(a) {
    save();
    if (am[a.id]) { am[a.id].setIcon(newIcon(a)); am[a.id].options.title = a.title; }
    const t = body.querySelector('#m2-nt'); if (t) t.textContent = a.title || 'New place';
    const m = body.querySelector('.m2-miss'), miss = missing(a);
    if (m) { m.hidden = !miss.length; m.querySelector('b').textContent = miss.join(', '); }
  }
  body.addEventListener('input', e => {
    const f = e.target.dataset.f; if (!f || !isNew(sel)) return;
    const a = newById(sel.slice(2)); a[f] = e.target.value; if (f === 'place' || f === 'taluka') a.auto = false;
    changedNew(a);
  });
  body.addEventListener('change', e => {
    if (e.target.id !== 'm2-ll') return;
    const p = parseLL(e.target.value);
    if (!p) { e.target.classList.add('bad'); return toast('Those numbers are not a spot in Kutch. Use “latitude, longitude”, e.g. 23.25153, 69.66932'); }
    e.target.classList.remove('bad'); setPos(sel, p[0], p[1]); map.setView(p, Math.max(map.getZoom(), 17));
    toast('Pin moved');
  });
  body.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.id === 'm2-ll') { e.preventDefault(); e.target.blur(); } });
  function parseLL(s) {
    s = String(s);
    let v;
    const dms = [...s.matchAll(/(\d+(?:\.\d+)?)\s*°\s*(?:(\d+(?:\.\d+)?)\s*['′]\s*)?(?:(\d+(?:\.\d+)?)\s*(?:["″]|'')\s*)?([NSEW])?/gi)];
    if (dms.length >= 2) { v = dms.slice(0, 2).map(x => +x[1] + (+x[2] || 0) / 60 + (+x[3] || 0) / 3600); if (/[EW]/i.test(dms[0][4] || '')) v.reverse(); }
    else { const m = s.match(/-?\d+(?:\.\d+)?/g); if (!m || m.length < 2) return null; v = [+m[0], +m[1]]; if (v[0] > 60 && v[1] < 40) v.reverse(); }
    return NEAR_KUTCH.contains(v) ? v : null;
  }

  // ---------------- pin mode ----------------
  const KEY = 'kfffdt-map-pins';
  let store = { moved: {}, added: [] };
  try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.moved && Array.isArray(s.added)) store = s; } catch (e) { /* no saved changes */ }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(store)); }
    catch (e) { toast('This browser could not keep the change – download your changes before you close the page', 6000); }
    bar.querySelector('.chg em').textContent = Object.keys(store.moved).length + store.added.length;
  }
  function setPos(r, la, lo) {
    la = Math.round(la * 1e6) / 1e6; lo = Math.round(lo * 1e6) / 1e6;
    if (isNew(r)) {
      const a = newById(r.slice(2)); a.lat = la; a.lon = lo;
      if (a.auto && VIL.length) { const vi = villageAt(la, lo), ti = talukaAt(la, lo); a.place = vi >= 0 ? VIL[vi].n : ''; a.taluka = ti >= 0 ? TAL[ti].n : vi >= 0 && TAL[VIL[vi].t] ? TAL[VIL[vi].t].n : ''; }
      amark(a).setLatLng([la, lo]); refresh(r);
    } else {
      const it = ITEMS[r];
      if (Math.abs(la - it.lat) < 2e-6 && Math.abs(lo - it.lon) < 2e-6) delete store.moved[it.id]; else store.moved[it.id] = [la, lo];
      pmark(r).setLatLng([la, lo]); refresh(r);
    }
    save(); drawGhosts();
    if (sel === r) renderCard(true);
    if (view === 'list') renderList(visible());
  }
  function drawGhosts() {   // where a moved pin was, and a dashed line to where it is now
    ghostG.clearLayers();
    if (!pinMode) return;
    for (const [id, ll] of Object.entries(store.moved)) {
      const it = ITEMS[IDX[id]]; if (!it) continue;
      L.polyline([[it.lat, it.lon], ll], { color: '#f0c46f', weight: 2, dashArray: '4 5', interactive: false }).addTo(ghostG);
      L.circleMarker([it.lat, it.lon], { radius: 5, color: '#f0c46f', weight: 2, fillColor: '#1d2a1f', fillOpacity: .85, interactive: false }).addTo(ghostG);
    }
  }
  function setPin(on) {
    if (on === pinMode) return;
    pinMode = on; root.classList.toggle('m2-pinmode', on); bar.hidden = !on; adding = false; syncAdd();
    $('.m2-pinon').hidden = on;
    if (on) { prevBase = base; setBase('sat'); map.removeLayer(cluster); flat.addTo(map); ghostG.addTo(map); }
    else { setBase(prevBase); flat.clearLayers(); map.removeLayer(flat); map.removeLayer(ghostG); cluster.addTo(map); }
    if (isNew(sel)) toList();
    apply(); drawGhosts(); save();
    if (view === 'changes' && !on) closeCard();
    else if (view === 'item' || view === 'changes') renderCard(true);
    if (typeof sel === 'number') refresh(sel);
    if (on) toast('<b>Pin mode</b> – drag a pin to its exact spot on the satellite photo. Your changes stay in this browser.', 5000);
  }
  function syncAdd() {
    root.classList.toggle('m2-adding', adding);
    addBtn.setAttribute('aria-pressed', adding);
    addBtn.lastChild.textContent = adding ? 'Click the map…' : 'Add a place';
  }
  addBtn.addEventListener('click', () => { adding = !adding; syncAdd(); if (adding) toast('Click the map where the new place is – zoom in on the satellite photo first for an exact spot', 5000); });
  bar.querySelector('.chg').addEventListener('click', showChanges);
  bar.querySelector('.done').addEventListener('click', () => { setPin(false); setHash(typeof sel === 'number' ? ITEMS[sel].id : ''); });
  map.on('click', e => {
    if (!pinMode || !adding) return;
    adding = false; syncAdd();
    const a = { id: 'n' + Date.now().toString(36), title: '', short: '', type: 'project', program: F.p.size === 1 ? [...F.p] : [], place: '', taluka: '', when: '', text: '', link: '', lat: 0, lon: 0, auto: true };
    store.added.push(a); setPos('n:' + a.id, e.latlng.lat, e.latlng.lng); apply(); selectNew(a.id, false);
    const t = body.querySelector('#m2-f-title'); if (t) t.focus();
  });

  // ---------------- copying, the CSV, sharing, where am I ----------------
  const slug = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 60).replace(/-+$/, '');
  function newIds() {
    const used = new Set([...ITEMS.map(i => i.id), ...PROG.map(p => p.id)]), out = {};
    for (const a of store.added) { const b = slug(a.title) || 'new-place'; let id = b, k = 2; while (used.has(id)) id = `${b}-${k++}`; used.add(id); out[a.id] = id; }
    return out;
  }
  const typeLabel = t => (TYPES[t] || {}).label || t;
  const rowNew = (a, id) => ({ 'Show on map': 'yes', Title: a.title, 'Pin label': a.short, Type: typeLabel(a.type), Programs: progNames(a.program), 'Village or place': a.place, Taluka: a.taluka,
    Description: a.text, Date: a.when, Link: a.link, 'Link text': a.link ? 'Read more' : '', Latitude: fx(a.lat), Longitude: fx(a.lon), ID: id });
  const rowMoved = (it, ll) => ({ 'Show on map': 'yes', Title: it.title, 'Pin label': it.short, Type: typeLabel(it.type), Programs: progNames(it.program), 'Village or place': it.place, Taluka: it.taluka,
    Latitude: fx(ll[0]), Longitude: fx(ll[1]), 'Approximate location': '', ID: it.id });
  const tsv = v => String(v ?? '').replace(/[\t\r\n]+/g, ' ');
  const csvCell = v => { v = String(v ?? ''); return /[",\r\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v; };
  function download() {
    const ids = newIds(), rows = [['Change', ...COLS]];
    for (const [id, ll] of Object.entries(store.moved)) { const j = IDX[id]; if (j == null) continue; const r = rowMoved(ITEMS[j], ll); rows.push(['Moved', ...COLS.map(c => r[c] ?? '')]); }
    for (const a of store.added) { const r = rowNew(a, ids[a.id]); rows.push(['New', ...COLS.map(c => r[c] ?? '')]); }
    const blob = new Blob([String.fromCharCode(0xFEFF) + rows.map(r => r.map(csvCell).join(',')).join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8' });
    const ln = document.createElement('a'); ln.href = URL.createObjectURL(blob); ln.download = `kfffdt-pin-changes-${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.appendChild(ln); ln.click(); setTimeout(() => { URL.revokeObjectURL(ln.href); ln.remove(); }, 1500);
    toast(`<b>Downloaded</b> ${plural(rows.length - 1, 'change')} – send the file to whoever updates the website`);
  }
  async function copy(text, msg) {
    try { await navigator.clipboard.writeText(text); }
    catch (e) { const t = document.createElement('textarea'); t.value = text; t.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(t); t.select(); try { document.execCommand('copy'); } catch (e2) { /* nothing more to try */ } t.remove(); }
    toast(msg);
  }
  async function share(it) {
    const url = location.origin + location.pathname + '#' + encodeURIComponent(it.id), text = `${it.title} – ${placeTxt(it)}`;
    if (navigator.share && COARSE) { try { await navigator.share({ title: it.title, text, url }); } catch (e) { /* closed the share sheet */ } return; }
    copy(url, '<b>Link copied</b> – paste it into WhatsApp, an email or a post');
  }
  let tt = 0;
  function toast(h, ms = 3400) { const t = $('.m2-toast'); t.innerHTML = h; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), ms); }
  function locate(cb) {
    if (!navigator.geolocation) return toast('This browser cannot tell where you are');
    toast('Finding where you are…', 20000);
    navigator.geolocation.getCurrentPosition(p => {
      const { latitude: la, longitude: lo, accuracy: acc } = p.coords;
      meG.clearLayers();
      L.circle([la, lo], { radius: acc, color: '#1a73e8', weight: 1, fillOpacity: .12, interactive: false }).addTo(meG);
      L.circleMarker([la, lo], { radius: 7, color: '#fff', weight: 3, fillColor: '#1a73e8', fillOpacity: 1, interactive: false }).addTo(meG);
      cb(la, lo, acc);
    }, e => toast('Could not find where you are' + (e.code === 1 ? ' – this browser was not allowed to' : '')), { enableHighAccuracy: true, timeout: 20000, maximumAge: 0 });
  }
  $('.m2-me').addEventListener('click', () => locate((la, lo, acc) => {
    if (!NEAR_KUTCH.contains([la, lo])) return toast('You seem to be outside Kutch – the blue dot shows where you are');
    REDUCE ? map.setView([la, lo], Math.max(map.getZoom(), 15)) : map.flyTo([la, lo], Math.max(map.getZoom(), 15));
    toast(`You are here (to within ${Math.round(acc)} m)`);
  }));
  $('.m2-home').addEventListener('click', () => REDUCE ? map.fitBounds(HOME) : map.flyToBounds(HOME, { duration: .8 }));

  // ---------------- links: #<item>, #<program>, #events, #pin ----------------
  function setHash(id) {
    const h = pinMode ? '#pin' + (id ? '/' + encodeURIComponent(id) : '') : id ? '#' + encodeURIComponent(id) : '';
    if (location.hash !== h) history.replaceState(null, '', h || location.pathname + location.search);
  }
  function readHash() {
    let ps = location.hash.slice(1).split('/').map(x => { try { return decodeURIComponent(x); } catch (e) { return x; } });
    const pin = ps[0] === 'pin'; if (pin) ps = ps.slice(1);
    setPin(pin);
    const k = ps[0] || '';
    if (IDX[k] != null) select(IDX[k], { focus: false });
    else if (PI[k] != null) { F.p = new Set([k]); syncChips(); toList(); apply(true); }
    else if (k === 'events') { F.t = new Set(['event']); syncChips(); toList(); apply(true); }
    else setHash(typeof sel === 'number' ? ITEMS[sel].id : '');
  }
  addEventListener('hashchange', readHash);
  addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    if (adding) { adding = false; syncAdd(); }
    else if (view !== 'list' && !e.target.closest('input,textarea,select')) closeCard();
  });

  setBase('sat'); zoomCls(); save();   // opens on the satellite photo; the button switches to the street map
  apply(); readHash();
  root.classList.add('m2-ready');
})();

{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
const am = (s, cls = '') => `<span lang="am"${cls && ` class="${cls}"`}>${esc(s)}</span>`;
const isEth = s => /[\u1200-\u137F]/.test(s);
const mixed = s => isEth(s) ? esc(s).replace(/[\u1200-\u137F]+(?:[ …]+[\u1200-\u137F]+)*[?!]?/g, m => `<span lang="am">${m}</span>`) : esc(s);
const view = $('#view'), landing = $('#landing');

/* ---------- saved progress (this browser only) ---------- */
const KEY = 'aia-progress-1';
let S = { units: {}, weeks: {}, cards: {}, can: {} };
try { S = { ...S, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch {} };
const today = () => { const d = new Date(); return Math.floor((d - d.getTimezoneOffset() * 6e4) / 864e5); };
const GAPS = [0, 1, 3, 7, 16, 35];
const cardData = id => { const [, k, n, w] = id.match(/^([uf])(\d+)-w(\d+)$/) || []; return k && (k === 'u' ? UNITS : FEEDEL)[n - 1]?.words[w]; };
const addCards = (prefix, words) => { words.forEach((_, i) => { const id = `${prefix}-w${i}`; S.cards[id] ||= { box: 0, due: today() }; }); save(); };
const due = () => Object.keys(S.cards).filter(id => cardData(id) && S.cards[id].due <= today());

/* ---------- audio: files listed in audio/index.json play; others show no button ---------- */
const SITE = window.AIA || {}, AUDIO_BASE = SITE.audioBase || 'audio/';
let AUDIO = SITE.audio || {}; const player = new Audio();
const say = id => AUDIO[id] ? `<button class="play" data-play="${id}" aria-label="Play"><svg width="16" height="18" viewBox="0 0 16 18" aria-hidden="true"><path d="M1 1l14 8-14 8z" fill="currentColor"/></svg></button>` : '';
document.addEventListener('click', e => { const b = e.target.closest('[data-play]'); if (b) { player.src = AUDIO_BASE + AUDIO[b.dataset.play]; player.play().catch(() => {}); } });
const soundNote = id => AUDIO[id] ? '' : '<p class="note">Voice recordings for this lesson are still to come. Until then, read the pronunciation line aloud. Hold every doubled consonant a little longer.</p>';

/* ---------- tilet: one woven motif per week ---------- */
const MOTIFS = [
  [8, (x, y) => { const d = Math.abs(x - 4) + Math.abs(y - 4); return d === 4 ? 1 : d === 2 ? 2 : d === 0 ? 3 : 0; }],
  [8, (x, y) => { const z = Math.abs(x - 4); return y === z + 1 ? 1 : y === z + 3 ? 2 : y === z + 4 ? 3 : 0; }],
  [10, (x, y) => { const a = Math.abs(x - 4), b = Math.abs(y - 4); return a > 4 ? 0 : (a === b && a) ? 1 : (!a || !b) && a + b < 4 ? 2 : 0; }],
  [6, (x, y) => y === 0 || y === 8 ? 2 : (x + y) % 6 === 0 || (x - y + 12) % 6 === 0 ? 1 : (x === 3 && y === 4) ? 3 : 0],
  [12, (x, y) => { const d = Math.abs(x - 5) + Math.abs(y - 4); return d === 5 ? 1 : d < 2 ? 2 : (x === 11 && y > 1 && y < 7) ? 3 : 0; }],
  [8, (x, y) => { const r = Math.max(Math.abs(x - 3), Math.abs(y - 4)); return x > 6 ? 0 : r === 3 ? 1 : r === 1 ? 2 : r === 0 ? 3 : 0; }],
  [8, (x, y) => (x + (y < 5 ? y : 8 - y)) % 8 < 2 ? 1 : (x + (y < 5 ? y : 8 - y)) % 8 === 4 ? 2 : 0],
  [14, (x, y) => { const d = Math.abs(x - 6) + Math.abs(y - 4), e = Math.min(Math.abs(x - 13), x + 1) + Math.abs(y - 4); return d === 4 || d === 6 && y > 0 && y < 8 ? 1 : d === 2 ? 3 : d === 0 || e === 0 ? 2 : 0; }]
];
const THREAD = [null, '#8f1d47', '#dba53a', '#156655'], PALE = [null, '#eadfe2', '#f1e8d6', '#dfeae6'];
const tileCache = {};
const tilet = (i, on = true) => tileCache[i + '' + on] ||= (() => {
  const [p, f] = MOTIFS[i % MOTIFS.length], c = document.createElement('canvas'); c.width = p; c.height = 9; const g = c.getContext('2d');
  for (let x = 0; x < p; x++) for (let y = 0; y < 9; y++) { const k = f(x, y); if (k) { g.fillStyle = (on ? THREAD : PALE)[k]; g.fillRect(x, y, 1, 1); } }
  return `background-image:url(${c.toDataURL()})`;
})();
const strip = (i, on) => `<div class="tilet" style="${tilet(i, on)}"></div>`;

/* ---------- hero loom ---------- */
const HERO = [['ሰላም', 'peace, hello'], ['ቡና', 'coffee'], ['ፍቅር', 'love'], ['እናት', 'mother']];
let heroWord = 0, weaving = 0;
const weave = async animate => {
  const cv = $('#loom'); if (!cv || landing.hidden) return;
  try { await document.fonts.load('700 60px "Ethiopic Serif"', HERO[heroWord][0]); } catch {}
  const W = cv.clientWidth, H = cv.clientHeight, dpr = Math.min(devicePixelRatio || 1, 2); if (!W || !H) return;
  cv.width = W * dpr; cv.height = H * dpr;
  const g = cv.getContext('2d'); g.scale(dpr, dpr);
  const s = Math.max(5, Math.round(W / 88)), cols = Math.ceil(W / s), rows = Math.ceil(H / s);
  const o = document.createElement('canvas'); o.width = cols; o.height = rows; const q = o.getContext('2d', { willReadFrequently: true });
  let fs = rows * .5; q.font = `700 ${fs}px "Ethiopic Serif",serif`; fs *= Math.min(1, cols * .8 / q.measureText(HERO[heroWord][0]).width);
  q.font = `700 ${fs}px "Ethiopic Serif",serif`; q.textAlign = 'center'; const m = q.measureText(HERO[heroWord][0]);
  q.fillText(HERO[heroWord][0], cols / 2, (rows * .87) / 2 + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2);
  const px = q.getImageData(0, 0, cols, rows).data;
  const cell = (x, y) => {
    const top = y - 1, bot = y - (rows - 10);
    for (const [t, i] of [[top, 7], [bot, 4]]) if (t >= 0 && t < 9) { const [p, f] = MOTIFS[i]; const k = f(((x - (cols >> 1)) % p + p) % p, t); return k ? THREAD[k] : null; }
    if (y === 11 || y === rows - 12) return x % 2 ? THREAD[2] : null;
    return px[(y * cols + x) * 4 + 3] > 120 ? ((x + y) % 7 === 0 ? '#b0355f' : THREAD[1]) : null;
  };
  const row = y => { for (let x = 0; x < cols; x++) { const c = cell(x, y); if (!c) continue; const X = x * s, Y = y * s, k = s * .14; g.strokeStyle = c; g.lineWidth = s * .36; g.lineCap = 'round'; g.beginPath(); g.moveTo(X + k, Y + k); g.lineTo(X + s - k, Y + s - k); g.moveTo(X + s - k, Y + k); g.lineTo(X + k, Y + s - k); g.stroke(); } };
  g.strokeStyle = '#5b12300f'; g.lineWidth = 1; g.beginPath(); for (let x = 0; x <= cols; x++) { g.moveTo(x * s + .5, 0); g.lineTo(x * s + .5, H); } for (let y = 0; y <= rows; y++) { g.moveTo(0, y * s + .5); g.lineTo(W, y * s + .5); } g.stroke();
  const run = ++weaving; let y = 0;
  const step = () => { if (run !== weaving) return; for (let n = 0; n < (animate ? 2 : rows) && y < rows; n++) row(y++); if (y < rows) requestAnimationFrame(step); };
  step();
};
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
$('#pick').innerHTML = HERO.map((h, i) => `<button data-hero="${i}" aria-pressed="${!i}">${h[1]}</button>`).join('');
$('#pick').onclick = e => { const b = e.target.closest('button'); if (!b) return; heroWord = +b.dataset.hero; $$('#pick button').forEach(x => x.setAttribute('aria-pressed', x === b)); weave(!calm); };
let lastW = 0; const loomRO = new ResizeObserver(() => { const w = $('#loom').clientWidth; if (w && w !== lastW) { const first = !lastW; lastW = w; weave(first && !calm); } }); loomRO.observe($('#loom'));

/* ---------- shared pieces ---------- */
const courseRows = () => UNITS.map((u, i) => `<a href="#unit-${i + 1}">${strip(i, !!S.units[i + 1])}<div class="r"><h3>Week ${i + 1}: ${u.title}</h3><span lang="am">${u.am}</span><p>${S.units[i + 1] ? 'Woven in. ' : ''}${u.goal}</p></div></a>`).join('');

/* Quiz runner. A question is {html, opts:[{t,am}], a, note} or {build:[tokens], en}. */
const quiz = (box, qs, done) => {
  let i = 0, right = 0;
  const next = () => {
    if (i >= qs.length) return done(right, qs.length);
    const q = qs[i++], head = `<p class="count">Question ${i} of ${qs.length}</p>`;
    if (q.build) {
      let picked = []; const tiles = shuffle(q.build.map((t, k) => [t, k]));
      box.innerHTML = `<div class="card"><p class="q">${esc(q.en)}</p><p class="tr">Put the words in order. The verb goes last.</p><div class="tiles slot" aria-label="Your sentence"></div><div class="tiles bank"></div><p class="fb" role="status"></p><div class="row" style="justify-content:center"><button class="main go">Check</button></div>${head}</div>`;
      const draw = () => { const b = ([t, k]) => `<button data-k="${k}">${esc(t)}</button>`; $('.slot', box).innerHTML = picked.map(b).join(''); $('.bank', box).innerHTML = tiles.filter(t => !picked.includes(t)).map(b).join(''); };
      draw(); let over = false;
      box.firstElementChild.onclick = e => {
        const t = e.target.closest('[data-k]');
        if (t && !over) { const x = tiles.find(y => y[1] == t.dataset.k); picked.includes(x) ? picked = picked.filter(y => y !== x) : picked.push(x); draw(); }
        if (e.target.closest('.go')) { if (over) return next(); if (picked.length < tiles.length) { $('.fb', box).textContent = 'Use every word.'; return; }
          over = true; const ok = picked.map(x => x[0]).join(' ') === q.build.join(' '); right += ok; const f = $('.fb', box); f.className = 'fb ' + (ok ? 'ok' : 'no'); f.innerHTML = ok ? 'Correct.' : `The usual order is ${am(q.build.join(' '))}`; $('.go', box).textContent = 'Continue'; }
      };
    } else {
      const opts = shuffle(q.opts);
      box.innerHTML = `<div class="card">${q.html}<div class="opts">${opts.map((o, k) => `<button data-o="${k}"${isEth(o) ? ' lang="am"' : ''}>${esc(o)}</button>`).join('')}</div><p class="fb" role="status"></p><div class="row" style="justify-content:center"><button class="main go" hidden>Continue</button></div>${head}</div>`;
      box.firstElementChild.onclick = e => {
        const b = e.target.closest('[data-o]');
        if (b && !b.disabled) { const ok = opts[b.dataset.o] === q.a; right += ok; $$('[data-o]', box).forEach(x => { x.disabled = true; if (opts[x.dataset.o] === q.a) x.classList.add('ok'); }); if (!ok) b.classList.add('no');
          const f = $('.fb', box); f.className = 'fb ' + (ok ? 'ok' : 'no'); f.innerHTML = (ok ? 'Correct. ' : `The answer is ${mixed(q.a)}. `) + (q.note ? mixed(q.note) : ''); const g = $('.go', box); g.hidden = false; g.focus({ preventScroll: true }); }
        if (e.target.closest('.go')) next();
      };
    }
  };
  next();
};
const wordQs = words => shuffle(words).slice(0, 6).map((w, k) => {
  const others = shuffle(words.filter(x => x[2] !== w[2])).slice(0, 3);
  return k % 2 ? { html: `<p class="q">Which one means “${esc(w[2])}”?</p>`, opts: [w[0], ...others.map(o => o[0])], a: w[0], note: w[1] }
    : { html: `<p class="big" lang="am">${w[0]}</p><p class="tr">${esc(w[1])}</p>`, opts: [w[2], ...others.map(o => o[2])], a: w[2] };
});

/* ---------- unit ---------- */
const TABS = ['Conversation', 'Words', 'Ear, hand, eye', 'Pattern', 'Practice', 'Use it'];
const unitView = n => {
  const u = UNITS[n - 1]; let tab = 0;
  view.innerHTML = `<a class="back" href="#course">All weeks</a><h1>${u.title} ${am(u.am)}</h1><p class="lead">${u.goal}</p><div class="tabs" role="tablist" aria-label="Lesson parts">${TABS.map((t, i) => `<button role="tab" id="tab${i}" data-tab="${i}" aria-controls="pane">${t}</button>`).join('')}</div><div id="pane" role="tabpanel" tabindex="-1" style="outline:0"></div>`;
  const pane = $('#pane');
  const nextBtn = () => tab < 5 ? `<div class="mt"><button class="main" data-tab="${tab + 1}">Next: ${TABS[tab + 1]}</button></div>` : '';
  const show = (t, move) => {
    if (tab === 1 && t > 1) addCards('u' + n, u.words);
    tab = t; $$('.tabs button').forEach((b, i) => { b.setAttribute('aria-selected', i === t); b.tabIndex = i === t ? 0 : -1; if (i === t) b.scrollIntoView({ block: 'nearest', inline: 'center' }); });
    pane.setAttribute('aria-labelledby', 'tab' + t);
    [conv, words, passes, pattern, practice, use][t]();
    if (move) { scrollTo({ top: $('.tabs').getBoundingClientRect().top + scrollY - 90 }); pane.focus({ preventScroll: true }); }
  };
  const conv = () => {
    pane.innerHTML = `<p>${esc(u.scene)}</p>${soundNote(`u${n}-d0`)}<div class="row"><button data-t="tr">Hide pronunciation</button><button data-t="en">Hide English</button></div><ol class="dlg">${u.dialogue.map((d, i) => `<li><span class="who">${d[0]}</span><div>${am(d[1])}<div class="tr">${esc(d[2])}</div><div class="en">${esc(d[3])}</div></div>${say(`u${n}-d${i}`)}</li>`).join('')}</ol><p class="note">Read it once with everything showing. Then hide the English and read it again, and last of all hide the pronunciation.</p>${nextBtn()}`;
    $$('[data-t]', pane).forEach(b => b.onclick = () => { const h = $('.dlg', pane).classList.toggle('hide-' + b.dataset.t); b.textContent = `${h ? 'Show' : 'Hide'} ${b.dataset.t === 'tr' ? 'pronunciation' : 'English'}`; });
  };
  const words = () => pane.innerHTML = `<p>Say each word aloud twice. They go into your review cards when you move on.</p><div class="words">${u.words.map((w, i) => `<div>${am(w[0])}<span class="tr">${esc(w[1])}</span><br>${esc(w[2])} ${say(`u${n}-w${i}`)}</div>`).join('')}</div>${nextBtn()}`;
  const passes = () => {
    const list = shuffle(u.words.filter(w => [...w[0]].length > 1 && [...w[0]].length < 6)).slice(0, 5); let i = 0, stage = 0, note = '';
    const draw = () => {
      if (i >= list.length) { pane.innerHTML = `<div class="card"><p class="q">You have taken ${list.length} words from ear to eye.</p><p class="tr mt">Say them once more without looking: ${list.map(w => esc(w[2])).join(' · ')}</p></div>${nextBtn()}`; return; }
      const w = list[i], id = `u${n}-w${u.words.indexOf(w)}`, count = `<p class="count">Word ${i + 1} of ${list.length}, pass ${stage + 1} of 3</p>`;
      if (stage === 0) pane.innerHTML = `<div class="card"><h3>Say it</h3><p class="q mt">${esc(w[2])}</p><p class="big" style="font-family:var(--serif)">${esc(w[1])}</p>${say(id)}<p class="tr">Say it three times, then cover it.</p><div class="mt"><button class="main go">I can say it</button></div>${count}</div>`;
      if (stage === 1) pane.innerHTML = `<div class="card"><h3>Write what you hear in your head</h3><p class="q mt">${esc(w[2])}</p>${say(id)}<p class="tr">Use your own letters. There is no wrong spelling here.</p><p class="mt"><label for="ear" class="tr">Your note</label><br><input id="ear" type="text" autocomplete="off" autocapitalize="off" spellcheck="false"></p><div class="mt"><button class="main go">Read it back aloud</button></div>${count}</div>`;
      if (stage === 2) {
        const want = [...w[0]], bank = shuffle([...want, ...shuffle(u.words.flatMap(x => [...x[0]]).filter(c => c.trim() && !want.includes(c))).slice(0, 2)].map((c, k) => [c, k])); let got = [];
        pane.innerHTML = `<div class="card"><h3>Now build it in Feedel</h3><p class="q mt">${esc(w[2])}</p><p class="tr">You wrote: ${esc(note || '(nothing)')} &nbsp; We write: ${esc(w[1])}</p><div class="tiles slot"></div><div class="tiles bank"></div><p class="fb" role="status"></p><div class="row" style="justify-content:center"><button class="hint">Show me</button><button class="main go" hidden>Next word</button></div>${count}</div>`;
        const paint = () => { $('.slot', pane).innerHTML = got.map(b => `<button data-k="${b[1]}">${b[0]}</button>`).join(''); $('.bank', pane).innerHTML = bank.filter(b => !got.includes(b)).map(b => `<button data-k="${b[1]}">${b[0]}</button>`).join('');
          const f = $('.fb', pane), s = got.map(b => b[0]).join(''); f.className = 'fb'; f.textContent = '';
          if (s === w[0]) { f.className = 'fb ok'; f.textContent = 'That is it. Now write it on paper, naming each character.'; $('.go', pane).hidden = false; $('.hint', pane).hidden = true; } else if (got.length >= want.length) { f.className = 'fb no'; f.textContent = 'Not yet. Tap a letter to take it back.'; } };
        paint(); pane.firstElementChild.onclick = e => { const k = e.target.closest('[data-k]'); if (k) { const b = bank.find(x => x[1] == k.dataset.k); got.includes(b) ? got = got.filter(x => x !== b) : got.push(b); paint(); } if (e.target.closest('.hint')) { got = want.reduce((a, c) => [...a, bank.find(b => b[0] === c && !a.includes(b))], []); paint(); } };
      }
      const go = () => { if (stage === 1) note = $('#ear').value.trim(); if (++stage > 2) { stage = 0; i++; note = ''; } draw(); };
      $('.go', pane).onclick = go; if (stage === 1) { $('#ear').focus({ preventScroll: true }); $('#ear').onkeydown = e => e.key === 'Enter' && go(); }
    };
    draw();
  };
  const clock = () => `<div class="card" style="text-align:left"><h3>The Ethiopian clock</h3><label for="hr" class="tr">Move the hour</label><input type="range" id="hr" min="0" max="23" value="9"><div class="clk"><div><span class="tr">Your watch</span><b id="c1"></b></div><div><span class="tr">In Ethiopia you say</span><b id="c2" lang="am"></b><span class="tr" id="c3"></span></div></div></div>`;
  const pattern = () => {
    const p = u.pattern, x = u.extra, table = q => `<div class="scroll"><table><thead><tr>${q.head.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${q.rows.map(r => `<tr>${r.map(c => `<td>${mixed(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
    pane.innerHTML = `${u.clock ? clock() : ''}<h2${u.clock ? ' class="mt"' : ''}>${p.title}</h2><p class="lead">${mixed(p.text)}</p>${table(p)}${x ? `<section class="b"><h2>${x.title}</h2><p>${mixed(x.text)}</p>${table(x)}</section>` : ''}${nextBtn()}`;
    if (u.clock) {
      const H = [['አስራ ሁለት', 'asra hulätt'], ['አንድ', 'and'], ['ሁለት', 'hulätt'], ['ሦስት', 'sost'], ['አራት', 'aratt'], ['አምስት', 'amməst'], ['ስድስት', 'səddəst'], ['ሰባት', 'säbatt'], ['ስምንት', 'səmmənt'], ['ዘጠኝ', 'zäṭäñ'], ['አስር', 'assər'], ['አስራ አንድ', 'asra and']];
      const set = () => { const h = +$('#hr').value, e = H[(h + 6) % 12]; $('#c1').textContent = `${h % 12 || 12}:00 ${h < 12 ? 'am' : 'pm'}`; $('#c2').textContent = e[0] + ' ሰዓት'; $('#c3').textContent = `${e[1]} sä’at, “${(h + 6) % 12 || 12} o’clock”`; };
      $('#hr').oninput = set; set();
    }
  };
  const practice = () => {
    const qs = [...wordQs(u.words), ...u.gaps.map(g => ({ html: `<p class="q" lang="am" style="font-family:'Ethiopic Serif',serif;font-size:30px">${g[0].replace('___', '<span aria-label="blank">______</span>')}</p><p class="tr">${esc(g[3])}</p>`, opts: [g[1], ...g[2]], a: g[1] })), ...u.build.map(b => ({ build: b[0].split(' '), en: b[1] }))];
    pane.innerHTML = '<div></div>'; quiz(pane.firstElementChild, qs, (r, t) => { pane.innerHTML = `<div class="card"><p class="big" style="font-family:var(--serif)">${r} of ${t}</p><p>${r / t >= .8 ? 'You are ready to use this with someone.' : 'Look at the pattern again, then have another go. The questions change each time.'}</p><div class="mt"><button data-again>Practise again</button></div></div>${nextBtn()}`; $('[data-again]', pane).onclick = practice; });
  };
  const use = () => {
    const prompt = `I am a beginner learning Amharic. Be my conversation partner for this topic: ${u.title}. Use only short sentences with these words: ${u.words.map(w => w[0]).join('፣ ')}. Write each line in Amharic script, then in Latin letters, then in English. Ask me one question at a time, wait for my answer, and correct one mistake at a time. If you are not sure something is natural Amharic, say so.`;
    pane.innerHTML = `<section class="b" style="margin-top:0"><h2>Take it outside</h2><p class="lead">${esc(u.task)}</p></section><section class="b"><h2>Know the custom</h2><p>${mixed(u.culture)}</p></section><section class="b"><h2>Practise with an AI partner</h2><p>Copy this into any AI assistant. It is useful for extra turns, but it makes mistakes with doubled consonants and polite forms, so trust your teacher over the machine.</p><div class="row mt"><button id="cp">Copy the practice prompt</button><span role="status" id="cps"></span></div></section><section class="b"><h2>Can you do it?</h2><ul class="can">${u.can.map((c, i) => `<li><label><input type="checkbox" id="can${i}" data-c="${n}-${i}"${S.can[n + '-' + i] ? ' checked' : ''}>${c}</label></li>`).join('')}</ul><div class="row"><button class="main" id="fin">${S.units[n] ? 'Week finished' : 'Finish week ' + n}</button><span class="tr">Finishing weaves this week’s border.</span></div><div id="wv" class="mt" aria-live="polite"></div></section>`;
    $('#cp').onclick = () => navigator.clipboard.writeText(prompt).then(() => $('#cps').textContent = 'Copied.', () => { $('#cps').innerHTML = `<textarea readonly rows="5" aria-label="Practice prompt" style="text-align:left;font-size:16px;width:100%"></textarea>`; $('#cps textarea').value = prompt; $('#cps textarea').select(); });
    $$('[data-c]').forEach(c => c.onchange = () => { S.can[c.dataset.c] = c.checked; save(); });
    const wv = () => $('#wv').innerHTML = `${strip(n - 1, true)}<div class="row mt">${n < 8 ? `<a class="btn main" href="#unit-${n + 1}">Go to week ${n + 1}</a>` : '<a class="btn main" href="#course">See your finished cloth</a>'}<a class="btn" href="#feedel-${Math.min(n, 7)}">Feedel week ${Math.min(n, 7)}</a></div>`;
    $('#fin').onclick = () => { S.units[n] = today(); addCards('u' + n, u.words); $('#fin').textContent = 'Week finished'; wv(); }; if (S.units[n]) wv();
  };
  view.onclick = e => { const b = e.target.closest('[data-tab]'); if (b) show(+b.dataset.tab, !b.closest('.tabs')); };
  $('.tabs').onkeydown = e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { show((tab + d + 6) % 6); $('#tab' + tab).focus(); } };
  show(0);
};

/* ---------- feedel ---------- */
const forms = l => { const [c, , v1] = FAMILIES[l], base = l.codePointAt(0); return VOWELS.map((v, i) => [String.fromCodePoint(base + i), c + (i === 0 && v1 ? v1 : v)]); };
const feedelHome = () => view.innerHTML = `<h1>Feedel in seven weeks</h1><p class="lead">There are 33 families, and each has seven forms, one for each vowel. Learn five families a week and read real words made only from letters you already know.</p><div class="weeks">${FEEDEL.map((w, i) => `<a href="#feedel-${i + 1}">${w.letters ? am(w.letters, [...w.letters].length > 5 ? 'long' : '') : am('አማርኛ')}<h3>Week ${i + 1}</h3><p class="tr">${w.title}</p>${S.weeks[i + 1] ? '<span class="d">Finished</span>' : ''}</a>`).join('')}</div>`;
const feedelView = n => {
  const w = FEEDEL[n - 1], L = [...w.letters], known = FEEDEL.slice(0, n).flatMap(x => [...x.letters]);
  const line = (l, i) => `<li><div style="grid-column:1/3">${am(l[0])}<div class="tr">${esc(l[1])}</div><div class="en">${esc(l[2])}</div></div>${say(`f${n}-l${i}`)}</li>`;
  view.innerHTML = `<a class="back" href="#feedel">All Feedel weeks</a><h1>Week ${n}: ${w.title}</h1><p class="lead">${mixed(w.tip)}</p>
  ${L.length ? `<section class="b"><h2>Meet the letters</h2><p>Tap a letter to trace it. Each row is one consonant with seven vowels.</p>${soundNote('f-' + L[0].codePointAt(0).toString(16))}${L.map(l => `<div class="fam"><span class="s">${FAMILIES[l][1]} ${say('f-' + l.codePointAt(0).toString(16))}</span>${forms(l).map(f => `<button data-g="${f[0]}" data-s="${esc(f[1])}" aria-label="${esc(f[1])}, ${f[0]}"><b>${f[0]}</b>${esc(f[1])}</button>`).join('')}</div>`).join('')}<div class="trace"><canvas id="tc" width="680" height="680" role="img" aria-label="Tracing pad"></canvas><div><p class="q" style="font:500 40px/1.2 var(--serif)" id="ts"></p><p class="tr" style="margin:8px 0 20px">Draw over the grey letter with a finger, pen or mouse. Say its sound as you write.</p><div class="row"><button id="tclr">Clear</button><button id="tnext">Next letter</button></div></div></div></section>
  <section class="b"><h2>Read real words</h2><p>Cover the pronunciation with your hand first.</p><div class="words">${w.words.map((x, i) => `<div>${am(x[0])}<span class="tr">${esc(x[1])}</span><br>${esc(x[2])} ${say(`f${n}-w${i}`)}</div>`).join('')}</div></section>` : ''}
  <section class="b"><h2>${w.passage ? 'Your first page' : 'Read a sentence'}</h2><ol class="dlg">${(w.passage || []).concat([w.line]).map(line).join('')}</ol></section>
  <section class="b"><h2>Check yourself</h2><div id="fq"><button class="main mt" id="fgo">Start eight quick questions</button></div></section>
  <section class="b"><h2>Play it as a family</h2><p>${mixed(w.family)}</p></section>`;
  view.onclick = null;
  if (L.length) {
    const c = $('#tc'), g = c.getContext('2d'), btns = $$('[data-g]'); let cur = 0, pen = null;
    const ghost = async () => { btns.forEach((b, i) => b.classList.toggle('sel', i === cur)); $('#ts').textContent = btns[cur].dataset.s; try { await document.fonts.load('600 460px "Ethiopic Serif"', btns[cur].dataset.g); } catch {} g.clearRect(0, 0, 680, 680); g.strokeStyle = '#eadfe2'; g.lineWidth = 2; g.beginPath(); g.moveTo(340, 0); g.lineTo(340, 680); g.moveTo(0, 340); g.lineTo(680, 340); g.stroke(); g.fillStyle = '#d9c3ca'; g.font = '600 430px "Ethiopic Serif",serif'; g.textAlign = 'center'; const m = g.measureText(btns[cur].dataset.g); g.fillText(btns[cur].dataset.g, 340, 340 + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2); };
    const at = e => { const r = c.getBoundingClientRect(); return [(e.clientX - r.left) * 680 / r.width, (e.clientY - r.top) * 680 / r.height]; };
    c.onpointerdown = e => { c.setPointerCapture(e.pointerId); pen = at(e); };
    c.onpointermove = e => { if (!pen) return; const p = at(e); g.strokeStyle = '#5b1230'; g.lineWidth = 26; g.lineCap = 'round'; g.beginPath(); g.moveTo(...pen); g.lineTo(...p); g.stroke(); pen = p; };
    c.onpointerup = c.onpointercancel = () => pen = null;
    btns.forEach((b, i) => b.onclick = () => { cur = i; ghost(); }); $('#tclr').onclick = ghost; $('#tnext').onclick = () => { cur = (cur + 1) % btns.length; ghost(); }; ghost();
  }
  const start = () => {
    const pool = (L.length ? L : known).flatMap(forms), all = known.flatMap(forms), qs = shuffle(pool).slice(0, 8).map((f, k) => {
      const seen = new Set([f[1]]), wrong = shuffle(all).filter(x => !seen.has(x[1]) && seen.add(x[1])).slice(0, 3);
      return k % 2 ? { html: `<p class="q">Which letter says “${esc(f[1])}”?</p>`, opts: [f[0], ...wrong.map(x => x[0])], a: f[0] } : { html: `<p class="big" lang="am">${f[0]}</p>`, opts: [f[1], ...wrong.map(x => x[1])], a: f[1] };
    });
    quiz($('#fq'), qs, (r, t) => { S.weeks[n] = today(); addCards('f' + n, w.words); $('#fq').innerHTML = `<div class="card"><p class="big" style="font-family:var(--serif)">${r} of ${t}</p><p>Week ${n} is marked finished${w.words.length ? ', and its words are in your review cards' : ''}.</p><div class="row mt" style="justify-content:center"><button id="fre">Try again</button>${n < 7 ? `<a class="btn main" href="#feedel-${n + 1}">Go to week ${n + 1}</a>` : '<a class="btn main" href="#course">Go to the course</a>'}</div></div>`; $('#fre').onclick = start; });
  };
  $('#fgo').onclick = start;
};

/* ---------- review cards ---------- */
const reviewView = () => {
  const total = Object.keys(S.cards).length; let q = shuffle(due()).slice(0, 20), seen = 0;
  const head = '<h1>Review</h1><p class="lead">A few cards a day keep words from slipping away. Cards you know come back after longer and longer gaps.</p>';
  const draw = () => {
    if (!q.length) { const next = Math.min(...Object.values(S.cards).map(c => c.due)) - today(); view.innerHTML = head + `<div class="card"><p class="q">${total ? (seen ? (next < 1 ? 'That is a good set.' : 'Done for today.') : 'Nothing is due today.') : 'You have no cards yet.'}</p><p class="tr mt">${total ? `You are keeping ${total} words. ${next < 1 ? 'More are waiting when you want them.' : `The next one comes back ${next === 1 ? 'tomorrow' : `in ${next} days`}.`}` : 'Words are added as you work through a week of the course or the Feedel.'}</p><div class="mt"><a class="btn main" href="#course">Go to the course</a></div></div>`; return; }
    const id = q[0], w = cardData(id), c = S.cards[id], flip = c.box > 2;
    view.innerHTML = head + `<div class="card">${flip ? `<p class="q">${esc(w[2])}</p><p class="tr">Say it in Amharic.</p>` : `<p class="big" lang="am">${w[0]}</p><p class="tr">Say it, and say what it means.</p>`}<div id="ans" hidden><p class="q mt">${flip ? am(w[0]) : esc(w[2])}</p><p class="tr">${esc(w[1])}</p>${say(id)}</div><div class="row mt" style="justify-content:center" id="act"><button class="main" id="rev">Show the answer</button></div><p class="count">${q.length} left in this set</p></div>`;
    $('#rev').onclick = () => { $('#ans').hidden = false; $('#act').innerHTML = '<button data-r="0">Forgot it</button><button data-r="1">Got it</button><button data-r="2">Easy</button>'; $('#act').firstChild.focus({ preventScroll: true });
      $$('[data-r]').forEach(b => b.onclick = () => { const r = +b.dataset.r; seen++; q.shift(); if (!r) { c.box = 0; c.due = today(); q.push(id); } else { c.box = Math.min(5, c.box + r); c.due = today() + GAPS[c.box]; } save(); draw(); }); };
  };
  view.onclick = null; draw();
};

/* ---------- level check ---------- */
const levelView = () => {
  view.onclick = null;
  view.innerHTML = `<h1>Find your level</h1><p class="lead">Ten short questions, about three minutes. Five test your ear, written in Latin letters so you can say them aloud. Five test your eye, in Feedel. If you don’t know, say so. Guessing puts you in the wrong place.</p><div id="lv"><button class="main mt" id="lgo">Start</button></div>`;
  $('#lgo').onclick = () => {
    const sc = { ear: 0, eye: 0 }; let i = 0; const box = $('#lv');
    const next = () => {
      if (i >= PLACEMENT.length) return result(); const q = PLACEMENT[i++], opts = [...shuffle([q[2], ...q[3]]), 'I don’t know'];
      box.innerHTML = `<div class="card"><p class="tr">${q[0] === 'ear' ? 'Say this aloud. What does it mean?' : 'Read this. Which answer fits?'}</p><p class="${isEth(q[1]) ? 'big' : 'q'}"${isEth(q[1]) ? ' lang="am"' : ''}>${esc(q[1])}</p><div class="opts">${opts.map((o, k) => `<button data-o="${k}">${esc(o)}</button>`).join('')}</div><p class="count">Question ${i} of ${PLACEMENT.length}</p></div>`;
      $$('[data-o]', box).forEach(b => b.onclick = () => { if (opts[b.dataset.o] === q[2]) sc[q[0]]++; next(); });
    };
    const result = () => {
      const { ear, eye } = sc, hiE = ear >= 4, hiY = eye >= 4;
      const [t, p, a, b] = hiE && hiY ? ['You have the basics', 'You understand and read simple Amharic. Use weeks 7 and 8 to test yourself, then talk to us about a higher level.', ['#unit-7', 'Go to week 7'], ['https://amharicintelligence.com/contact/', 'Ask about live lessons']]
        : hiE ? ['You know it by ear', 'This is common for people who grew up hearing Amharic. Put your time into the Feedel first. Use the course to check your endings, starting at week 3.', ['#feedel-1', 'Start the Feedel'], ['#unit-3', 'Go to week 3']]
        : hiY ? ['You can read more than you understand', 'The script is in place. Work through the course from the start and read each conversation in Feedel before you look at the pronunciation.', ['#unit-1', 'Start week 1'], ['#feedel-7', 'Read a whole page']]
        : ear + eye >= 4 ? ['You have a start', 'Some of this is familiar. Begin at week 2 and take the Feedel from the beginning alongside it.', ['#unit-2', 'Go to week 2'], ['#feedel-1', 'Start the Feedel']]
        : ['Begin at the beginning', 'Start week 1 of the course and week 1 of the Feedel together. Twenty minutes a day is plenty.', ['#unit-1', 'Start week 1'], ['#feedel-1', 'Start the Feedel']];
      box.innerHTML = `<div class="card"><h2>${t}</h2><p class="lead" style="margin-inline:auto">${p}</p><div class="clk mt"><div><b>${ear} of 5</b><span class="tr">by ear</span></div><div><b>${eye} of 5</b><span class="tr">by eye</span></div></div><div class="row" style="justify-content:center"><a class="btn main" href="${a[0]}">${a[1]}</a><a class="btn" href="${b[0]}">${b[1]}</a></div><p class="count">This is a quick guide to where to start, not a formal proficiency test.</p></div>`;
    };
    next();
  };
};

/* ---------- families, teachers ---------- */
const familiesView = () => view.innerHTML = `<h1>Amharic at home</h1><p class="lead">You don’t need to be a teacher, or fluent, to pass on a language. You need ten minutes, most days, and a reason to use it.</p>
<section class="b"><h2>Ten minutes, in this order</h2><div class="scroll"><table><tbody>${[['2 min', 'Sing or chant', 'Any Amharic song your family knows, or chant one letter family: ma, mu, mi, ma, me, mə, mo.'], ['3 min', 'Find the letters', 'Point to one of this week’s letters on a page, a label or a screen. Let the child find the next one.'], ['3 min', 'Write', 'Trace a letter on the pad, in flour, or with a wet finger on a window.'], ['2 min', 'Use one word', 'Pick a word of the day and use it for real: ውሃ at the table, ቀይ for a red car.']].map(r => `<tr><td style="white-space:nowrap">${r[0]}</td><td><b>${r[1]}</b><br>${mixed(r[2])}</td></tr>`).join('')}</tbody></table></div></section>
<section class="b"><h2>One game a week</h2><div class="scroll"><table><tbody>${FEEDEL.map((w, i) => `<tr><td style="white-space:nowrap"><a href="#feedel-${i + 1}">Week ${i + 1}</a></td><td>${w.letters ? am([...w.letters].join(' ')) + '<br>' : ''}${mixed(w.family)}</td></tr>`).join('')}</tbody></table></div></section>
<section class="b"><h2>Four habits that help</h2><ul><li>Answer in Amharic even when your child speaks English. Understanding comes long before speaking.</li><li>Repeat it correctly instead of correcting. If they say it wrong, say it right in your reply.</li><li>Give the language a job. Let Amharic be the language of a weekly call to a grandparent, or of making coffee.</li><li>Stop while it is still fun. Six good minutes beat twenty tired ones.</li></ul></section>`;
const teachersView = () => view.innerHTML = `<h1>For teachers</h1><p class="lead">Every lesson follows the same six stages, so students always know what comes next. Timings are for a 45-minute class.</p>
<section class="b"><div class="scroll"><table class="wide"><thead><tr><th>Stage</th><th>Time</th><th>What happens</th><th>In the course</th></tr></thead><tbody>${[['Learning objective', '3 min', 'Say in plain words what students will be able to do by the end.', 'The week’s goal'], ['Introduction', '8 min', 'Say each new word with its meaning. Students repeat. Nothing is written yet.', 'Conversation, Words'], ['Guided practice', '12 min', 'Students write the words by ear, read their notes back, then copy the Feedel beside them.', 'Ear, hand, eye'], ['Communication', '12 min', 'Pairs act out the conversation, then change the person: a friend, an elder, a group.', 'Pattern, Use it'], ['Assessment', '6 min', 'Each student does one task alone while you listen.', 'Practice'], ['Wrap-up', '4 min', 'Ask for the meanings once more, in a new order. Set the task for the week.', 'Can you do it?']].map(r => `<tr><td><b>${r[0]}</b></td><td style="white-space:nowrap">${r[1]}</td><td>${r[2]}</td><td>${r[3]}</td></tr>`).join('')}</tbody></table></div></section>
<section class="b"><h2>The term at a glance</h2><div class="scroll"><table class="wide"><thead><tr><th>Week</th><th>Situation</th><th>Pattern</th><th>Feedel</th></tr></thead><tbody>${UNITS.map((u, i) => `<tr><td>${i + 1}</td><td><a href="#unit-${i + 1}">${u.title}</a></td><td>${mixed(u.pattern.title)}</td><td>${FEEDEL[i]?.letters ? am([...FEEDEL[i].letters].join(' ')) : i === 6 ? 'Read a whole page' : 'Tell a story'}</td></tr>`).join('')}</tbody></table></div></section>
<section class="b"><h2>Three-pass drill, word by word</h2><ol><li><b>Hear and say.</b> You give the word and its meaning. The student repeats. Go round the chosen words until they are easy.</li><li><b>Hear, write, say.</b> Say the same words again. The student writes what they hear in their own alphabet, reads it back, and tells you the meaning.</li><li><b>Hear, read, write, say.</b> Write the words in Feedel. The student copies each one beside their own note and names every character.</li></ol></section>
<section class="b"><h2>Mixed classes</h2><p>Heritage speakers often finish the conversation in minutes and struggle to read it. Let them play the elder or the shopkeeper in role-plays while beginners ask. In the reading stage, swap the lead. Use the <a href="#level">level check</a> to see who is strong by ear and who by eye.</p></section>
<section class="b"><h2>Using AI in class</h2><ul><li>Good for extra conversation turns, sample sentences and quick quizzes, once you have checked them.</li><li>Weak on doubled consonants, polite forms, idioms and spelling variants. Never hand out AI-written Amharic unread.</li><li>Keep children’s names, voices and photos out of AI tools.</li></ul></section>`;

/* ---------- landing + router ---------- */
$('#levels').innerHTML = LEVELS.map(l => `<li><b>${l[0]}</b><h3>${l[1]}</h3><p>${mixed(l[2])}</p><span class="st${l[3] === 'Open now' ? ' on' : ''}">${l[3]}</span></li>`).join('');
$('#foot-tilet').style = tilet(7);
const PAGES = { course: ['Course', () => { const d = Object.keys(S.units).length, k = due().length; view.innerHTML = `<h1>Your course</h1><p class="lead">${d ? `${d} of 8 borders woven.` : 'Eight weeks, eight borders to weave.'} ${k ? `<a href="#review">${k} review ${k === 1 ? 'card is' : 'cards are'} waiting.</a>` : ''}</p><div class="cloth">${courseRows()}</div><p class="note">Your progress is saved in this browser only. It will not follow you to another phone or computer.</p>`; }], feedel: ['Feedel', feedelHome], review: ['Review', reviewView], level: ['Find your level', levelView], families: ['Families', familiesView], teachers: ['Teachers', teachersView] };
let first = true;
const route = () => {
  const h = location.hash.slice(1), m = h.match(/^(unit|feedel)-(\d)$/), n = m && +m[2];
  if (h === 'main') return $('#main').focus();
  const unit = m && m[1] === 'unit' && UNITS[n - 1], week = m && m[1] === 'feedel' && FEEDEL[n - 1], page = Object.hasOwn(PAGES, h) && PAGES[h], app = unit || week || page;
  landing.hidden = !!app; view.hidden = !app; view.onclick = null; player.pause();
  let title = 'Amharic Intelligence Academy';
  if (unit) { unitView(n); title = `Week ${n}: ${unit.title}`; } else if (week) { feedelView(n); title = `Feedel week ${n}`; } else if (page) { page[1](); title = page[0]; } else { view.innerHTML = ''; $('#landing-course').innerHTML = courseRows(); }
  document.title = app ? title + ' | Amharic Intelligence Academy' : title;
  $$('.top nav a').forEach(a => { const t = a.hash.slice(1); const on = t === h || (unit && t === 'course') || (week && t === 'feedel'); on ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'); });
  if (!first) { scrollTo({ top: 0, behavior: 'instant' }); $('#main').focus({ preventScroll: true }); } first = false;
};
addEventListener('hashchange', route); route();
if (!SITE.audio) fetch('audio/index.json').then(r => r.ok ? r.json() : {}).then(a => { AUDIO = a; if (Object.keys(a).length) route(); }).catch(() => {});
}

/* Exam Mode – a personal exam plan on each course dashboard.
   Reads only what the course already keeps: UNITS, MCQ (each question has .unit), S.mcq {id:{n,ok}}, S.lessons, S.exams, S.examDate.
   Writes only S.examDate (through the course's own save()). The mastery figure is a practice-based estimate, never a predicted grade. */
(function () {
  'use strict';
  var DAY = 864e5;
  function ready() { try { return typeof UNITS !== 'undefined' && typeof MCQ !== 'undefined' && typeof S !== 'undefined' && typeof go === 'function' && typeof save === 'function'; } catch (e) { return false; } }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  function unitOf(q) { return q.unit || String(q.id || '').split('-')[0]; }
  function today() { var d = new Date(); d.setHours(0, 0, 0, 0); return d; }
  function parseISO(s) { var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ''); return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null; }
  function fmt(d) { return d.getDate() + '.' + (d.getMonth() + 1); }
  function addDays(d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); }
  function iso(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function learner() { try { return !!ACC.user() && !!S.started; } catch (e) { return false; } }  // not for visitors, nor before the welcome form
  var DOW = ['א׳', 'ב׳', 'ג׳', 'ד׳', 'ה׳', 'ו׳', 'ש׳'];

  // per-unit stats: coverage (share of the unit's questions tried) and accuracy (Laplace-smoothed, so 1/1 is not "100%")
  function stats() {
    var by = {};
    UNITS.forEach(function (u) { by[u.id] = {u: u, total: 0, tried: 0, ok: 0}; });
    MCQ.forEach(function (q) {
      var s = by[unitOf(q)]; if (!s) return; s.total++;
      var r = S.mcq && S.mcq[q.id]; if (r && r.n) { s.tried++; if (r.ok) s.ok++; }
    });
    return UNITS.map(function (u) {
      var s = by[u.id], acc = (s.ok + 1) / (s.tried + 2), cov = s.total ? s.tried / s.total : 0;
      s.read = !!(S.lessons && S.lessons[u.id]);
      s.mastery = Math.round(100 * acc * Math.min(1, cov / 0.6 + 0.0001) * (s.tried ? 1 : 0));
      s.need = s.tried < 3 ? 2 - (s.read ? 0.5 : 0) : 1 - acc;   // higher = needs more work; untouched units first
      return s;
    });
  }

  // a day-by-day plan from today to the exam: weakest units first, a timed sample exam and a review at the end
  function plan(st, examDate) {
    var t0 = today(), days = Math.round((examDate - t0) / DAY);
    if (days < 1) return {days: days, rows: []};
    var order = st.slice().sort(function (a, b) { return b.need - a.need; });
    var rows = [], studyDays = Math.max(1, days - (days >= 4 ? 2 : days >= 2 ? 1 : 0));
    var perDay = Math.max(1, Math.ceil(order.length / studyDays));
    for (var i = 0; i < studyDays; i++) {
      var d = addDays(t0, i), units = order.slice(i * perDay, i * perDay + perDay);
      if (!units.length) { // all units covered: rotate back through the weakest for spaced practice
        var w = order[i % Math.min(order.length, 3)]; units = [w];
        rows.push({d: d, kind: 'review', units: units}); continue;
      }
      rows.push({d: d, kind: 'study', units: units});
    }
    if (days >= 2) rows.push({d: addDays(t0, days - (days >= 4 ? 2 : 1)), kind: 'exam', units: []});
    if (days >= 4) rows.push({d: addDays(t0, days - 1), kind: 'final', units: []});
    return {days: days, rows: rows};
  }

  function bar(p) { return '<span class="xm-bar"><i style="width:' + Math.max(2, p) + '%;background:' + (p >= 70 ? 'var(--good,#12805c)' : p >= 40 ? '#e0a800' : 'var(--bad,#c2372b)') + '"></i></span>'; }

  function draw(box) {
    var st = stats(), ex = parseISO(S.examDate), tried = st.reduce(function (a, s) { return a + s.tried; }, 0);
    var overall = Math.round(st.reduce(function (a, s) { return a + s.mastery; }, 0) / Math.max(1, st.length));
    var weak = st.slice().sort(function (a, b) { return b.need - a.need; }).slice(0, 3);
    var h = '<div class="xm-head"><div><span class="xm-kick">מצב מבחן</span><h2>התוכנית האישית שלך</h2></div>';
    if (ex) { var dl = Math.round((ex - today()) / DAY); h += '<div class="xm-count"><b>' + (dl > 0 ? dl : dl === 0 ? 'היום' : '—') + '</b><span>' + (dl > 0 ? 'ימים למבחן' : dl === 0 ? 'בהצלחה!' : 'המבחן עבר') + '</span><button type="button" class="xm-link" data-xm="date">שינוי תאריך</button></div>'; }
    h += '</div>';
    if (!ex || box.__edit) {
      h += '<form class="xm-date" data-xm="form"><label>מתי המבחן?<input type="date" required value="' + esc(S.examDate || '') + '" min="' + iso(addDays(today(), 1)) + '"></label><button class="btn primary">בניית תוכנית</button></form>';
    }
    h += '<div class="xm-grid"><div class="xm-card"><h3>רמת שליטה משוערת</h3><div class="xm-ring" style="--p:' + overall + '"><b>' + overall + '%</b></div>'
      + '<p class="xm-note">לפי ' + tried + ' שאלות שפתרת. זו הערכה לפי התרגול באתר, לא ציון צפוי במבחן.</p></div>';
    h += '<div class="xm-card"><h3>נושאים לחיזוק</h3><ul class="xm-weak">' + weak.map(function (s) {
      var label = s.tried < 3 ? (s.read ? 'עוד לא תרגלת' : 'עוד לא התחלת') : Math.round(100 * s.ok / s.tried) + '% נכונות ב־' + s.tried + ' שאלות';
      return '<li><div><b>' + esc(s.u.short || s.u.title) + '</b><small>' + label + '</small></div><button type="button" class="btn sm primary" data-xm="practice" data-u="' + esc(s.u.id) + '">תרגול ממוקד</button></li>';
    }).join('') + '</ul></div></div>';
    h += '<details class="xm-units"><summary>שליטה לפי יחידה</summary><ul>' + st.map(function (s) {
      return '<li><span>' + esc(s.u.short || s.u.title) + '</span>' + bar(s.mastery) + '<small>' + s.tried + '/' + s.total + '</small></li>';
    }).join('') + '</ul></details>';
    if (ex) {
      var p = plan(st, ex);
      if (p.rows.length) {
        h += '<div class="xm-plan"><h3>לוח הלימוד עד המבחן</h3><ol>' + p.rows.slice(0, 21).map(function (r, i) {
          var what = r.kind === 'exam' ? '<b>מבחן לדוגמה עם שעון</b>, ואחריו מעבר על הטעויות' : r.kind === 'final' ? '<b>חזרה אחרונה:</b> שליפים ושאלות שטעית בהן. בלי חומר חדש.' :
            (r.kind === 'review' ? 'חזרה: ' : '') + r.units.map(function (s) { return '<b>' + esc(s.u.short || s.u.title) + '</b>'; }).join(' + ') + (r.kind === 'study' ? ' – לימוד ותרגול' : ' – תרגול נוסף');
          var act = r.kind === 'exam' ? '<button type="button" class="btn sm" data-xm="exam">למבחן</button>' : r.kind === 'final' ? '<button type="button" class="btn sm" data-xm="cheat">לשליפים</button>' :
            '<button type="button" class="btn sm" data-xm="practice" data-u="' + esc(r.units[0].u.id) + '">' + (i === 0 ? 'להתחיל' : 'תרגול') + '</button>';
          return '<li class="' + (i === 0 ? 'xm-today' : '') + '"><span class="xm-day">' + (i === 0 ? 'היום' : DOW[r.d.getDay()] + ' ' + fmt(r.d)) + '</span><span class="xm-what">' + what + '</span>' + act + '</li>';
        }).join('') + '</ol>' + (p.rows.length > 21 ? '<p class="xm-note">מוצגים 21 הימים הקרובים. הלוח מתעדכן לפי התרגול שלך.</p>' : '<p class="xm-note">הלוח מתעדכן לבד: יחידות שתתרגל בהצלחה יורדות בעדיפות.</p>') + '</div>';
      }
    }
    box.innerHTML = h;
  }

  function onClick(e) {
    var b = e.target.closest('[data-xm]'); if (!b) return;
    var k = b.dataset.xm, box = document.getElementById('exmode');
    if (k === 'date') { box.__edit = true; draw(box); return; }
    if (k === 'practice') { e.preventDefault(); try { if (typeof P !== 'undefined') { P.filter = b.dataset.u; P.q = null; P.done = false; } } catch (x) {} go('practice'); return; }
    if (k === 'exam') { e.preventDefault(); go('exam'); return; }
    if (k === 'cheat') { e.preventDefault(); go(document.querySelector('#tabs [data-go="cheat"]') ? 'cheat' : 'learn'); }
  }
  function onSubmit(e) {
    var f = e.target.closest('[data-xm="form"]'); if (!f) return; e.preventDefault();
    var v = f.querySelector('input').value; if (!parseISO(v)) return;
    S.examDate = v; try { save(); } catch (x) {}
    var box = document.getElementById('exmode'); box.__edit = false; draw(box);
  }

  function mount() {
    if (!ready() || !learner()) return;
    var m = document.getElementById('main'); if (!m) return;
    if (typeof view === 'undefined' || view !== 'dash' || !UNITS.length || !MCQ.length) return;
    if (document.getElementById('exmode')) return;
    var box = document.createElement('section'); box.id = 'exmode'; box.className = 'panel xm';
    box.addEventListener('click', onClick); box.addEventListener('submit', onSubmit);
    var anchor = m.querySelector('.welcome, .stage, section');
    if (anchor && anchor.nextSibling) m.insertBefore(box, anchor.nextSibling); else m.appendChild(box);
    draw(box);
  }

  var css = '.xm{display:flex;flex-direction:column;gap:16px}'
    + '.xm-head{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap}.xm-head h2{margin:4px 0 0;font-size:1.45rem}'
    + '.xm-kick{display:inline-block;font-size:.8rem;font-weight:700;color:var(--accent);background:var(--accent-soft);border-radius:999px;padding:3px 12px}'
    + '.xm-count{display:flex;flex-direction:column;align-items:center;background:var(--accent);color:var(--accent-ink,#fff);border-radius:18px;padding:10px 18px;min-width:110px}.xm-count b{font-size:2rem;line-height:1}.xm-count span{font-size:.85rem}'
    + '.xm-link{border:0;background:none;color:inherit;opacity:.85;text-decoration:underline;font-size:.78rem;cursor:pointer;margin-top:4px}'
    + '.xm-date{display:flex;gap:10px;align-items:flex-end;flex-wrap:wrap;background:var(--sunk);border-radius:16px;padding:14px}.xm-date label{display:flex;flex-direction:column;gap:6px;font-weight:600;flex:1;min-width:180px}.xm-date input{font:inherit;padding:11px 12px;border-radius:12px;border:1.5px solid var(--line);background:var(--surface);color:var(--ink)}'
    + '.xm-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.6fr);gap:14px}@media (max-width:640px){.xm-grid{grid-template-columns:1fr}}'
    + '.xm-card{background:var(--sunk);border-radius:18px;padding:16px;display:flex;flex-direction:column;gap:10px}.xm-card h3,.xm-plan h3{margin:0;font-size:1.05rem}'
    + '.xm-ring{--p:0;width:120px;height:120px;border-radius:50%;align-self:center;display:grid;place-items:center;background:conic-gradient(var(--accent) calc(var(--p)*1%),var(--line) 0);position:relative}.xm-ring::before{content:"";position:absolute;inset:12px;border-radius:50%;background:var(--sunk)}.xm-ring b{position:relative;font-size:1.6rem}'
    + '.xm-note{margin:0;font-size:.82rem;color:var(--muted);line-height:1.55}'
    + '.xm-weak{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}.xm-weak li{display:flex;justify-content:space-between;align-items:center;gap:10px;background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:10px 12px}.xm-weak small{display:block;color:var(--muted);font-size:.8rem}'
    + '.xm-units summary{cursor:pointer;font-weight:600;padding:4px 0}.xm-units ul{list-style:none;margin:8px 0 0;padding:0;display:flex;flex-direction:column;gap:8px}.xm-units li{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr) auto;gap:10px;align-items:center;font-size:.9rem}.xm-units small{color:var(--muted);direction:ltr}'
    + '.xm-bar{height:8px;border-radius:99px;background:var(--line);overflow:hidden;display:block}.xm-bar i{display:block;height:100%;border-radius:inherit}'
    + '.xm-plan ol{list-style:none;margin:10px 0 6px;padding:0;display:flex;flex-direction:column;gap:6px}.xm-plan li{display:grid;grid-template-columns:72px minmax(0,1fr) auto;gap:10px;align-items:center;padding:9px 12px;border-radius:12px;background:var(--sunk);font-size:.92rem}'
    + '.xm-plan li.xm-today{background:var(--accent-soft);outline:2px solid var(--accent)}.xm-day{font-weight:700;font-size:.85rem;color:var(--muted)}.xm-today .xm-day{color:var(--accent)}'
    + 'body article.lesson{background:none;border:0}body .urow .ut .note{white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}';   // the lesson had a border with no padding, so its text touched the line
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var mo = new MutationObserver(function () { if (!document.getElementById('exmode')) mount(); });
  function start() { var m = document.getElementById('main'); if (m) mo.observe(m, {childList: true}); mount(); }
  // on a phone the tab row scrolls: keep the current tab in sight
  function showTab() {
    var n = document.getElementById('tabs'), b = n && n.querySelector('[aria-current="true"]'); if (!b) return;
    var r = b.getBoundingClientRect(), q = n.getBoundingClientRect(); n.scrollLeft += (r.left + r.right - q.left - q.right) / 2;
  }
  // the listening bar sticks under the header, so it needs the header's real height
  var top = document.querySelector('.top');
  if (top && window.ResizeObserver) new ResizeObserver(function () { document.documentElement.style.setProperty('--hdr', top.offsetHeight + 'px'); }).observe(top);
  var tabs = document.getElementById('tabs'); if (tabs) { new MutationObserver(showTab).observe(tabs, {childList: true}); showTab(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
  window.addEventListener('hashchange', function () { setTimeout(mount, 60); });
})();

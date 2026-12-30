/* Free interactive calculators for the guides. Each <section class="calc" data-calc="..."> gets a small form; everything runs in the browser. */
(function () {
  'use strict';
  var nf = function (x, d) { return isFinite(x) ? Number(x).toLocaleString('he-IL', {maximumFractionDigits: d == null ? 4 : d, minimumFractionDigits: 0}) : '—'; };
  var num = function (s) { var v = parseFloat(String(s).replace(/[−–]/g, '-').replace(/,/g, '').replace(/[^\d.\-eE]/g, '')); return isFinite(v) ? v : NaN; };
  var list = function (s) { return String(s).replace(/[−–]/g, '-').split(/[\s;,]+/).map(function (t) { return t.replace(/[^\d.\-eE]/g, ''); }).filter(Boolean).map(Number).filter(isFinite); };
  // standard normal CDF via erf (Abramowitz–Stegun 7.1.26, abs. error < 1.5e-7)
  function Phi(z) {
    var x = Math.abs(z) / Math.SQRT2, t = 1 / (1 + 0.3275911 * x);
    var e = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
    return z >= 0 ? 0.5 * (1 + e) : 0.5 * (1 - e);
  }
  function field(id, label, val, hint) { return '<label class="cl-f"><span>' + label + '</span><input id="' + id + '" inputmode="decimal" value="' + val + '" autocomplete="off">' + (hint ? '<small>' + hint + '</small>' : '') + '</label>'; }
  function row(k, v) { return '<div class="cl-r"><span>' + k + '</span><b dir="' + (/[א-ת]/.test(v) ? 'rtl' : 'ltr') + '">' + v + '</b></div>'; }

  var CALCS = {
    z: {
      form: field('cz-mu', 'ממוצע μ', '100') + field('cz-sd', 'סטיית תקן σ', '15') + field('cz-a', 'ערך x', '120') + field('cz-b', 'ערך שני (לא חובה)', '', 'להסתברות בין שני ערכים'),
      run: function (g) {
        var mu = num(g('cz-mu')), sd = num(g('cz-sd')), a = num(g('cz-a')), b = num(g('cz-b'));
        if (!(sd > 0) || !isFinite(mu) || !isFinite(a)) return 'צריך ממוצע, סטיית תקן חיובית וערך x.';
        var za = (a - mu) / sd, h = row('ציון תקן z = (x − μ) / σ', nf(za, 4)) + row('P(X < ' + nf(a) + ')', nf(Phi(za), 4)) + row('P(X > ' + nf(a) + ')', nf(1 - Phi(za), 4));
        if (isFinite(b)) { var zb = (b - mu) / sd, lo = Math.min(za, zb), hi = Math.max(za, zb); h += row('P(' + nf(Math.min(a, b)) + ' < X < ' + nf(Math.max(a, b)) + ')', nf(Phi(hi) - Phi(lo), 4)); }
        return h;
      }
    },
    npv: {
      form: field('cn-r', 'שיעור היוון (%)', '10') + field('cn-cf', 'תזרימים לפי שנים', '-1000, 300, 400, 500, 200', 'השנה 0 ראשונה (השקעה במינוס), מופרדים בפסיקים'),
      run: function (g) {
        var r = num(g('cn-r')) / 100, cf = list(g('cn-cf'));
        if (!isFinite(r) || r <= -1 || cf.length < 2) return 'צריך שיעור היוון ולפחות שני תזרימים.';
        var npv = function (k) { return cf.reduce(function (s, c, t) { return s + c / Math.pow(1 + k, t); }, 0); };
        var v = npv(r), h = row('NPV', nf(v, 2)) + row('החלטה לפי NPV', v > 0 ? 'כדאי (NPV חיובי)' : v < 0 ? 'לא כדאי (NPV שלילי)' : 'אדישות');
        var nz = cf.filter(function (c) { return c !== 0; }), signs = 0; for (var i = 1; i < nz.length; i++) if (nz[i] * nz[i - 1] < 0) signs++;
        var lo = -0.99, hi = 10, flo = npv(lo), fhi = npv(hi), irr = NaN;
        if (flo * fhi < 0) { for (var j = 0; j < 200; j++) { var m = (lo + hi) / 2, fm = npv(m); if (flo * fm <= 0) { hi = m; } else { lo = m; flo = fm; } } irr = (lo + hi) / 2; }
        h += row('IRR', isFinite(irr) ? nf(irr * 100, 2) + '%' : 'לא נמצא');
        if (signs > 1) h += '<p class="cl-n">יש יותר מהחלפת סימן אחת בתזרים, ולכן ייתכנו כמה IRR. במקרה כזה מחליטים לפי NPV.</p>';
        var cum = 0, pb = NaN; for (var t = 0; t < cf.length; t++) { var prev = cum; cum += cf[t]; if (t > 0 && prev < 0 && cum >= 0) { pb = t - 1 + (-prev / cf[t]); break; } }
        return h + row('תקופת החזר (לא מהוונת)', isFinite(pb) ? nf(pb, 2) + ' שנים' : 'לא מוחזר');
      }
    },
    tvm: {
      form: field('ct-pv', 'סכום היום (PV)', '10000') + field('ct-r', 'ריבית שנתית נקובה (%)', '6') + field('ct-n', 'מספר שנים', '5') + field('ct-m', 'צבירות בשנה', '12', '1 שנתי, 4 רבעוני, 12 חודשי'),
      run: function (g) {
        var pv = num(g('ct-pv')), r = num(g('ct-r')) / 100, n = num(g('ct-n')), m = Math.round(num(g('ct-m')));
        if (!isFinite(pv) || !isFinite(r) || !(n >= 0) || !(m >= 1)) return 'צריך סכום, ריבית, שנים ומספר צבירות (1 ומעלה).';
        var fv = pv * Math.pow(1 + r / m, m * n), ear = Math.pow(1 + r / m, m) - 1;
        return row('ערך עתידי בריבית דריבית', nf(fv, 2)) + row('ערך עתידי בריבית פשוטה', nf(pv * (1 + r * n), 2)) + row('ריבית אפקטיבית שנתית', nf(ear * 100, 3) + '%') +
          row('ערך נוכחי של ' + nf(pv) + ' בעוד ' + nf(n) + ' שנים', nf(pv / Math.pow(1 + r / m, m * n), 2)) + (r > 0 ? row('זמן הכפלה (כלל 72, הערכה)', nf(72 / (r * 100), 1) + ' שנים') : '');
      }
    },
    sd: {
      form: field('cs-x', 'נתונים', '4, 8, 6, 5, 7', 'מספרים מופרדים בפסיקים או ברווחים'),
      run: function (g) {
        var x = list(g('cs-x')), n = x.length; if (n < 2) return 'צריך לפחות שני מספרים.';
        var mean = x.reduce(function (a, b) { return a + b; }, 0) / n, ss = x.reduce(function (a, b) { return a + (b - mean) * (b - mean); }, 0);
        var s = x.slice().sort(function (a, b) { return a - b; }), med = n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2;
        var sdS = Math.sqrt(ss / (n - 1));
        return row('n', n) + row('ממוצע', nf(mean)) + row('חציון', nf(med)) + row('שונות אוכלוסייה σ² (חלוקה ב-n)', nf(ss / n)) + row('סטיית תקן אוכלוסייה σ', nf(Math.sqrt(ss / n))) +
          row('שונות מדגם s² (חלוקה ב-n−1)', nf(ss / (n - 1))) + row('סטיית תקן מדגם s', nf(sdS)) + (mean !== 0 ? row('מקדם השתנות CV = s / ממוצע', nf(100 * sdS / Math.abs(mean), 2) + '%') : '');
      }
    }
  };

  var css = '.calc{border:1.5px solid var(--accent);border-radius:var(--r,16px);padding:18px;margin:28px 0;background:var(--accent-soft)}.calc h2{margin-top:0;border-top:0;padding-top:0}'
    + '.cl-form{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}.cl-f{display:flex;flex-direction:column;gap:4px;font-weight:600;font-size:.92rem}'
    + '.cl-f input{font:inherit;font-size:16px;padding:10px 12px;border-radius:12px;border:1.5px solid var(--line);background:var(--surface);color:var(--ink);direction:ltr;text-align:left;min-width:0}.cl-f small{font-weight:400;color:var(--muted);font-size:.8rem}'
    + '.cl-out{margin-top:14px;background:var(--surface);border-radius:12px;padding:6px 14px}.cl-r{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid var(--line)}.cl-r:last-child{border:0}.cl-r b{white-space:nowrap}.cl-n{color:var(--warn);font-size:.88rem;margin:8px 0}'
    + '.cl-cta{margin:12px 0 0;font-size:.9rem;color:var(--muted)}';
  function init() {
    var boxes = document.querySelectorAll('section.calc[data-calc]'); if (!boxes.length) return;
    var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    boxes.forEach(function (box) {
      var c = CALCS[box.dataset.calc]; if (!c) return;
      var f = document.createElement('div'); f.className = 'cl-form'; f.innerHTML = c.form;
      var out = document.createElement('div'); out.className = 'cl-out'; out.setAttribute('aria-live', 'polite');
      var anchor = box.querySelector('.cl-cta'); box.insertBefore(f, anchor); box.insertBefore(out, anchor);
      var g = function (id) { return box.querySelector('#' + id).value; };
      var upd = function () { try { out.innerHTML = c.run(g); } catch (e) { out.textContent = 'בדקו את הערכים שהוזנו.'; } };
      f.addEventListener('input', upd); upd();
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

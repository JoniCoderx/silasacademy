# Runs inside build.page(): r(old, new) replaces exactly one match, cut(a, b, new) replaces from a up to b.
units = C['units']; nw = sum(not c.get('x') for c in C['open']); nwho = len(C['cmp']['who'])
LEAD = 'קורס מלא בתורת המשפט, מאפס: משפט הטבע, פוזיטיביזם, פורמליזם, ריאליזם, משפט וכלכלה, מרקסיזם, פמיניזם ורב־תרבותיות. שיעורים, האזנה, תרגול כתיבה ומבחנים לדוגמה.'
TITLE = 'תורת המשפט: קורס הכנה למבחן | Silas Academy'
OLD_T = 'התנהגות ארגונית: קורס הכנה למבחן | Silas Academy'
OLD_D = 'הכנה למבחן בהתנהגות ארגונית: אישיות ותפיסה, מאסלו, הרצברג, ורום, צוותים, מנהיגות, קונפליקט ותרבות ארגונית, עם שאלות ומבחני אימון.'
OLD_U = 'https://silasacademy.com/organizational-behavior/'
r(OLD_T, TITLE, 3); r(OLD_D, LEAD, 5); r(OLD_U, URL, 3)
r('"@type":"Course","name":"התנהגות ארגונית"', f'"@type":"Course","name":"{NAME}"')

# --- visitor page ---
CHK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
FACTS = [f'{len(units)} יחידות לימוד מאפס', f'{nw} שאלות פתוחות עם מונה מילים, תשובה לדוגמה ורשימת בדיקה', 'שלושה מבחנים לדוגמה: חמש שאלות פתוחות, שעתיים', f'השוואה בין {nwho} הוגים, זה מול זה', f'{nq} שאלות אמריקאיות ו־{ntf} היגדים להבנה', 'הסבר קולי ושליפים לכל יחידה']
FAQ = [('למי הקורס מתאים?', 'לסטודנטים וסטודנטיות למשפטים שלומדים תורת המשפט, ולמי שמתחיל מאפס. לא צריך ידע קודם בפילוסופיה.'),
       ('איך מתרגלים כתיבה?', 'כותבים תשובה עם מגבלת מילים, רואים כמה מילים נשארו, ואז משווים לתשובה לדוגמה ולרשימה של מה שצריך להופיע. את הציון נותנים לעצמכם לפי הרשימה.'),
       ('האם אלה שאלות ממבחנים אמיתיים?', 'לא. כל השאלות והתשובות נכתבו במיוחד לקורס, בסגנון של שאלות פתוחות קצרות. בכל מוסד יש דגשים אחרים, ולכן משווים לסילבוס ולחומר של המרצה שלכם.'),
       ('מי מקריא את ההסברים?', 'קול ממוחשב. ההסברים מוקראים מתוך הטקסט של הקורס, והטקסט מופיע במלואו לצד ההאזנה.')]
e = html.escape
cut('<h1>התנהגות ארגונית: הכנה למבחן</h1>', '<div class="row"><a class="btn primary" data-signup', f'<h1>{NAME}: הכנה למבחן</h1><p class="lead">{LEAD}</p>')
r('<div class="eyebrow">Silas Academy · ניהול ומשאבי אנוש</div>', '<div class="eyebrow">Silas Academy · משפטים</div>')
cut('<ul class="lx-facts">', '</section>', '<ul class="lx-facts">' + ''.join(f'<li>{CHK}<span>{e(f)}</span></li>' for f in FACTS) + '</ul>')
cut('<h2 class="lx-h">מה לומדים: 8 יחידות</h2>', '<section class="lx-sec" data-ssg><h2 class="lx-h">מדריכים חינם', f'<h2 class="lx-h">מה לומדים: {len(units)} יחידות</h2><ol class="lx-units">' + ''.join(f'<li><span class="lx-n">{i}</span><div><b>{e(u["title"])}</b><p>{e(u["blurb"])}</p></div></li>' for i, u in enumerate(units, 1)) + '</ol></section>')
cut('<section class="lx-sec" data-ssg><h2 class="lx-h">מדריכים חינם', '<section class="lx-sec" data-ssg><h2 class="lx-h">קורסים נוספים', '<section class="lx-sec" data-ssg><h2 class="lx-h">שאלות נפוצות</h2><ul class="lx-units">' + ''.join(f'<li><div><b>{e(q)}</b><p>{e(a)}</p></div></li>' for q, a in FAQ) + '</ul></section>')
import re
own = re.search(r'<a href="' + re.escape(URL) + r'"><span class="lx-ic.*?</a>', get())   # this course's own card, once the template lists it
if own: r(own.group(0), '')
OB = '<a href="https://silasacademy.com/organizational-behavior/"><span class="lx-ic h7"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/><circle cx="17" cy="9" r="2.6"/><path d="M16.2 14.2A5 5 0 0 1 21 20"/></svg></span><span><b>התנהגות ארגונית</b><small>ניהול ומשאבי אנוש</small></span></a>'
r('<b>מבוא לשיווק</b><small>שיווק</small></span></a>', '<b>מבוא לשיווק</b><small>שיווק</small></span></a>' + OB)
r('<span>הקורס הוא חומר עזר ללימוד, ואינו קשור למכללה.</span>', '<span>הקורס הוא חומר עזר ללימוד. הוא אינו קשור למכללה או למרצה, ואינו ייעוץ משפטי.</span>')

# the course list inside the shared account script: without an entry the sign-up buttons do nothing
CARD = '{id:"' + CID + '",open:!0,href:"/' + SLUG + '/",title:"' + NAME + '",tag:"משפטים",blurb:"' + LEAD + '",facts:' + json.dumps(FACTS[:4], ensure_ascii=False, separators=(',', ':')) + '},'
if f'id:"{CID}"' not in get(): r('{id:"next",open:!1,', CARD + '{id:"next",open:!1,')

# --- data and figures ---
data = json.dumps({k: C[k] for k in ('units', 'exams', 'open', 'talk', 'aud', 'cmp')}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
data = re.sub(r'(\d) ₪', '\\1\u00a0₪', data)   # keep the sign on the same line as the number
cut('const CAR={', ',FIG=(()=>{', 'const CAR=' + data)
cut('s.levels={', 'const iso=b=>b.toISOString()', open(os.path.join(HERE, 'figs.js'), encoding='utf8').read().strip().replace(',\ns.', ',s.') + ';return s})();')

# --- engine: ids, names, texts ---
r('CCOURSE="org-behavior"', f'CCOURSE="{CID}"'); r('silas_ob_voice', 'silas_jur_voice')
r('artist:"Silas Academy · התנהגות ארגונית"', f'artist:"Silas Academy · {NAME}"')
r('b.textContent="התנהגות ארגונית"', f'b.textContent="{NAME}"')
r('${BRAND.en} · התנהגות ארגונית', '${BRAND.en} · ' + NAME)
r('<h2>התנהגות ארגונית, <mark class="hl">מוכנים למבחן</mark>.</h2>', f'<h2>{NAME}, <mark class="hl">מאפס ועד המבחן</mark>.</h2>')
r('<p>כל נושאי הקורס בשפה פשוטה: אישיות ותפיסה, תיאוריות מוטיבציה, קבוצות וצוותים, מנהיגות, תקשורת וקונפליקט, תרבות ושינוי ארגוני. איך מזהים כל תיאוריה בסיפור קצר.</p>',
  '<p>כל הגישות וההוגים בשפה פשוטה, מאפלטון ועד הביקורת על המשפט. לכל גישה יש טענה, דוגמה, ביקורת והשוואות. ואז לומדים לכתוב על זה תשובה קצרה.</p>')
r('<span>מודל אחרי מודל: טבלה, דוגמה, ומלכודות של המבחן.</span>', '<span>גישה אחרי גישה: טענה, דוגמה, ביקורת והשוואה.</span>')
r('<li><b>שליפים</b><span>כל המודלים בעמוד אחד, במשפטים קצרים, עם מצב שינון.</span></li>', '<li><b>תרגול כתיבה</b><span>${WQ.length} שאלות פתוחות עם מונה מילים, תשובה לדוגמה ורשימת בדיקה.</span></li>')
r('<li><b>${ALL.length} שאלות</b><span>אמריקאיות ונכון/לא נכון בסגנון המבחן, עם הסבר ועם נימוק לדוגמה.</span></li>', '<li><b>השוואות</b><span>${CMP.who.length} הוגים, זה מול זה, בחמש שאלות קבועות.</span></li>')
r('<li><b>מבחני אימון</b><span>שאלות מכל היחידות, עם שעון, ציון והסבר לכל תשובה.</span></li>', '<li><b>מבחנים לדוגמה</b><span>חמש שאלות פתוחות, שעתיים, ובדיקה עצמית מול תשובות לדוגמה.</span></li>')
r('<span>אמריקאיות</span><span>נכון/לא נכון + נימוק</span><span>מבחני אימון עם שעון</span><span>שליפים</span></div>', '<span>${ALL.length} שאלות קצרות להבנה</span><span>הסבר קולי לכל יחידה</span><span>השאלות נכתבו לקורס ואינן ממבחן אמיתי</span></div>')
r('עוברים על כל המודלים במצב שינון.', 'עוברים על כל הגישות במצב שינון.'); r('<b>יחידות</b> במודלים שפחות זוכרים', '<b>יחידות</b> שפחות זוכרים')
r('<li><b>מבחן אימון</b> עם שעון, ואחר כך קוראים כל הסבר. <button class="btn sm ghost" data-go="exam">למבחנים</button></li>', '<li><b>שתי שאלות פתוחות</b> בכתב, מול רשימת הבדיקה. <button class="btn sm ghost" data-go="open">לכתיבה</button></li>\n      <li><b>שלוש השוואות</b> בין הוגים. <button class="btn sm ghost" data-go="compare">להשוואות</button></li>')
r('<li>מבחן אימון חדש לסיום, ושינה טובה 🙂</li>', '<li>ולסיום, שינה טובה 🙂</li>')
r('כל יחידה: מה המודל אומר, איך מזהים אותו בסיפור, ומלכודות של המבחן.', 'כל יחידה: מה הגישה אומרת, דוגמה, ביקורת, והשוואה להוגים אחרים. מתחילים מיחידה 1.')
r('היחידה בסילבוס הרשמי של המכללה, אבל לא ברשימה שהמרצה נתן. כדאי לעבור עליה אחרי יחידות 1–5. מבחני האימון לא כוללים אותה.', '')
r('כל הנושאים של הקורס לפי סיכום הקורס, יחידה אחרי יחידה. לוחצים על נושא ומגיעים ישר להסבר שלו. <b class="star">חשוב</b> = מודל מרכזי.', 'כל נושאי הקורס, יחידה אחרי יחידה. לוחצים על נושא ומגיעים ישר להסבר שלו. <b class="star">חשוב</b> = נושא מרכזי. בכל מוסד יש דגשים אחרים, ולכן משווים לסילבוס שלכם.')
r('כל המודלים בעמוד אחד, במשפטים קצרים. <b>מצב שינון</b>', 'כל הגישות בעמוד אחד, במשפטים קצרים. <b>מצב שינון</b>')
# the recording (one computer voice) is the default; the device voice stays available in the menu
r('if("rec"===T.pick&&hasRec(b))return null;', 'if(hasRec(b)&&(!T.pick||"rec"===T.pick))return null;')
r('כל יחידה מוקראת בקול העברי של המכשיר: מקשיבים בדרך, בהליכה או לפני השינה, והטקסט מסומן תוך כדי ההאזנה.', 'הסבר קצר לכל יחידה, ואחריו השליפים לשינון. הטקסט מסומן תוך כדי ההאזנה. הקול נוצר במחשב, ולכן ייתכנו בו טעויות הגייה, בעיקר בשמות.')
# practice: short questions check understanding only
r('נימוק שמקבל את מלוא הנקודות</h5>', 'ההסבר</h5>'); r('"נכון / לא נכון + נימוק"', '"נכון / לא נכון"')
r('הנימוק שלכם, כמו במבחן (עד שתי שורות, לא חובה)', 'למה? כתבו לעצמכם במשפט (לא חובה)')
r('והיגדי נכון/לא נכון עם הנימוק שמקבל את מלוא הנקודות.', 'והיגדי נכון/לא נכון עם הסבר. אלה שאלות להבנה. את הכתיבה מתרגלים בלשונית כתיבה.')
r('.concat(CAR.exams.length?[["exam","המבחנים לדוגמה"]]:[])', '')
# new tabs, and the link from a lesson to its writing questions
r('["practice","תרגול"],["exam","מבחנים"]]', '["compare","השוואות"],["practice","תרגול"],["open","כתיבה"],["exam","מבחנים"]]')
r('scope:"learn",open:"exam"}', 'scope:"learn"}'); r('open:vOpen,', 'open:vOpen,compare:vCompare,')
r('${UNITS[e+1]?`<button class="btn ghost" data-go="unit"', '${WQ.filter(b=>b.unit===t.id).slice(0,1).map(b=>`<button class="btn" data-go="open" data-arg="${b.id}">✎ לכתוב תשובה פתוחה</button>`).join("")}\n      ${UNITS[e+1]?`<button class="btn ghost" data-go="unit"')
r('e.talk?"שיחה":', 'e.talk?"הסבר":')
# writing, comparison and exams
cut('CASES=CAR.open||[]', 'async function resyncC', open(os.path.join(HERE, 'engine.js'), encoding='utf8').read())
r('</head>', '<style>.wc{margin:6px 0 0;font-size:.88rem;color:var(--muted)}.wc.over{color:var(--bad);font-weight:700}.mine s{color:var(--muted);text-decoration-color:var(--bad)}.oq{font-weight:600;line-height:1.5}.cmpsel{display:grid;grid-template-columns:1fr 1fr;gap:12px}.cmpt th[scope=row]{white-space:nowrap}.cmpt td{width:50%}.cmppairs{display:flex;flex-wrap:wrap;gap:8px}</style></head>')
left_over = [w for w in ('התנהגות ארגונית', 'org-behavior', 'הרצברג', 'מאסלו', 'חלק ג׳', 'הכתבה', 'הכתבות') if w in get()[get().index('id="course-src"'):]]
if left_over: raise SystemExit(f'texts of the template course remain: {left_over}')

# Runs inside build.page(): r(old, new) replaces exactly one match, cut(a, b, new) replaces from a up to b.
units = C['units']
LEAD = 'קורס מלא ליסודות הביטוח, מאפס: חוזה הביטוח, תביעות, עקרונות הביטוח, ענפים, רכב ונזיקין, פיקוח וסוכנים, פנסיה וביטוח לאומי. שיעורים, פודקאסט, שאלות ומבחנים לדוגמה.'
TITLE = 'יסודות הביטוח: קורס הכנה לבחינת סוכני ביטוח | Silas Academy'
OLD_T = 'התנהגות ארגונית: קורס הכנה למבחן | Silas Academy'
OLD_D = 'הכנה למבחן בהתנהגות ארגונית: אישיות ותפיסה, מאסלו, הרצברג, ורום, צוותים, מנהיגות, קונפליקט ותרבות ארגונית, עם שאלות ומבחני אימון.'
OLD_U = 'https://silasacademy.com/organizational-behavior/'
r(OLD_T, TITLE, 3); r(OLD_D, LEAD, 5); r(OLD_U, URL, 3)
r('"@type":"Course","name":"התנהגות ארגונית"', f'"@type":"Course","name":"{NAME}"')

# --- visitor page ---
CHK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
nmc = len(C['exams'][0]['mc'])
FACTS = ['12 יחידות לימוד מאפס', 'פודקאסט של שני קולות לכל יחידה', f'{nq} שאלות אמריקאיות, עם הסבר לכל תשובה', f'שני מבחנים לדוגמה ומבחן אימון שמתחלף', 'ארבעה מקרים מהחיים עם תשובת מופת', 'שליפים לשינון ותוכנית לימוד אישית']
FAQ = [('למי הקורס מתאים?', 'למי שמתכונן לבחינה ביסודות הביטוח בדרך לרישיון סוכן ביטוח, ולמי שמתחיל מאפס. לא צריך ידע קודם.'),
       ('מה ציון המעבר בבחינה?', 'ציון המעבר בבחינות של רשות שוק ההון, ביטוח וחיסכון הוא 60. מועדים, אגרות וכללי הרשמה משתנים, ולכן בודקים אותם באתר הרשות לפני ההרשמה.'),
       ('האם אלה שאלות מהבחינה הרשמית?', 'לא. כל השאלות והמבחנים נכתבו במיוחד לקורס, לפי נושאי הסילבוס ונוסח החוק. הם לא נלקחו מבחינות של הרשות, והציון באתר הוא תרגול ולא תחזית.'),
       ('לאיזו שנה החומר מעודכן?', 'הסכומים, הגילים והשיעורים בקורס נכונים לשנת 2026. חוקים וסכומים מתעדכנים, ולכן לפני הבחינה משווים לסילבוס ולנוסח העדכני.')]
e = html.escape
cut('<h1>התנהגות ארגונית: הכנה למבחן</h1>', '<div class="row"><a class="btn primary" data-signup', f'<h1>{NAME}: הכנה לבחינה</h1><p class="lead">{LEAD}</p>')
r('<div class="eyebrow">Silas Academy · ניהול ומשאבי אנוש</div>', '<div class="eyebrow">Silas Academy · ביטוח ופנסיה</div>')
cut('<ul class="lx-facts">', '</section>', '<ul class="lx-facts">' + ''.join(f'<li>{CHK}<span>{e(f)}</span></li>' for f in FACTS) + '</ul>')
cut('<h2 class="lx-h">מה לומדים: 8 יחידות</h2>', '<section class="lx-sec" data-ssg><h2 class="lx-h">מדריכים חינם', f'<h2 class="lx-h">מה לומדים: {len(units)} יחידות</h2><ol class="lx-units">' + ''.join(f'<li><span class="lx-n">{i}</span><div><b>{e(u["title"])}</b><p>{e(u["blurb"])}</p></div></li>' for i, u in enumerate(units, 1)) + '</ol></section>')
cut('<section class="lx-sec" data-ssg><h2 class="lx-h">מדריכים חינם', '<section class="lx-sec" data-ssg><h2 class="lx-h">קורסים נוספים', '<section class="lx-sec" data-ssg><h2 class="lx-h">שאלות נפוצות</h2><ul class="lx-units">' + ''.join(f'<li><div><b>{e(q)}</b><p>{e(a)}</p></div></li>' for q, a in FAQ) + '</ul></section>')
import re
own = re.search(r'<a href="' + re.escape(URL) + r'"><span class="lx-ic.*?</a>', get())   # this course's own card, once the template lists it
if own: r(own.group(0), '')
OB = '<a href="https://silasacademy.com/organizational-behavior/"><span class="lx-ic h7"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/><circle cx="17" cy="9" r="2.6"/><path d="M16.2 14.2A5 5 0 0 1 21 20"/></svg></span><span><b>התנהגות ארגונית</b><small>ניהול ומשאבי אנוש</small></span></a>'
r('<b>מבוא לשיווק</b><small>שיווק</small></span></a></div></section>', '<b>מבוא לשיווק</b><small>שיווק</small></span></a>' + OB + '</div></section>')
r('<span>הקורס הוא חומר עזר ללימוד, ואינו קשור למכללה.</span>', '<span>הקורס הוא חומר עזר ללימוד. הוא אינו קשור לרשות שוק ההון או למכללה, ואינו ייעוץ משפטי, ביטוחי או פנסיוני.</span>')

# the course list inside the shared account script: without an entry the sign-up buttons do nothing
CARD = '{id:"' + CID + '",open:!0,href:"/' + SLUG + '/",title:"' + NAME + '",tag:"ביטוח ופנסיה",blurb:"' + LEAD + '",facts:' + json.dumps(FACTS[:4], ensure_ascii=False, separators=(',', ':')) + '},'
if f'id:"{CID}"' not in get(): r('{id:"next",open:!1,', CARD + '{id:"next",open:!1,')

# --- data and figures ---
data = json.dumps({k: C[k] for k in ('units', 'exams', 'open', 'talk', 'aud')}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
data = re.sub(r'(\d) ₪', '\\1\u00a0₪', data)   # keep the sign on the same line as the number
cut('const CAR={', ',FIG=(()=>{', 'const CAR=' + data)
cut('s.levels={', 'const iso=b=>b.toISOString()', open(os.path.join(HERE, 'figs.js'), encoding='utf8').read().strip().replace(',\ns.', ',s.') + ';return s})();')

# --- engine: ids, names, texts ---
r('CCOURSE="org-behavior"', f'CCOURSE="{CID}"'); r('silas_ob_voice', 'silas_ins_voice')
r('artist:"Silas Academy · התנהגות ארגונית"', f'artist:"Silas Academy · {NAME}"')
r('b.textContent="התנהגות ארגונית"', f'b.textContent="{NAME}"')
r('${BRAND.en} · התנהגות ארגונית', '${BRAND.en} · ' + NAME)
r('<h2>התנהגות ארגונית, <mark class="hl">מוכנים למבחן</mark>.</h2>', f'<h2>{NAME}, <mark class="hl">מאפס ועד הבחינה</mark>.</h2>')
r('<p>כל נושאי הקורס בשפה פשוטה: אישיות ותפיסה, תיאוריות מוטיבציה, קבוצות וצוותים, מנהיגות, תקשורת וקונפליקט, תרבות ושינוי ארגוני. איך מזהים כל תיאוריה בסיפור קצר.</p>',
  '<p>כל נושאי הקורס בשפה פשוטה: חוזה הביטוח, תביעות, עקרונות הביטוח, רכב ונזיקין, פיקוח וסוכנים, פנסיה וביטוח לאומי. לכל כלל יש סעיף, דוגמה ומלכודת.</p>')
r('<span>מודל אחרי מודל: טבלה, דוגמה, ומלכודות של המבחן.</span>', '<span>מהמושג הראשון ועד סעיפי החוק, עם דוגמאות ומלכודות.</span>')
r('<li><b>שליפים</b><span>כל המודלים בעמוד אחד, במשפטים קצרים, עם מצב שינון.</span></li>', '<li><b>פודקאסט</b><span>שיחה קצרה לכל יחידה, והטקסט מסומן תוך כדי האזנה.</span></li>')
r('<span>אמריקאיות ונכון/לא נכון בסגנון המבחן, עם הסבר ועם נימוק לדוגמה.</span>', '<span>אמריקאיות ונכון/לא נכון, עם הסבר לכל תשובה.</span>')
r('<li><b>מבחני אימון</b><span>שאלות מכל היחידות, עם שעון, ציון והסבר לכל תשובה.</span></li>', '<li><b>מבחנים לדוגמה</b><span>שני מבחנים קבועים ומבחן אימון שמתחלף, עם שעון וציון.</span></li>')
r('<span>אמריקאיות</span><span>נכון/לא נכון + נימוק</span><span>מבחני אימון עם שעון</span><span>שליפים</span></div>', '<span>ציון מעבר בבחינה: 60</span><span>נתונים לשנת 2026</span><span>השאלות נכתבו לקורס ואינן שאלות רשמיות</span></div>')
r('עוברים על כל המודלים במצב שינון.', 'עוברים על כל הנושאים במצב שינון.'); r('<b>יחידות</b> במודלים שפחות זוכרים', '<b>יחידות</b> שפחות זוכרים')
r('כל יחידה: מה המודל אומר, איך מזהים אותו בסיפור, ומלכודות של המבחן.', 'כל יחידה: הכלל, הסעיף בחוק, דוגמה במספרים, ומלכודות של המבחן. מתחילים מיחידה 1.')
r('היחידה בסילבוס הרשמי של המכללה, אבל לא ברשימה שהמרצה נתן. כדאי לעבור עליה אחרי יחידות 1–5. מבחני האימון לא כוללים אותה.', '')
r('כל הנושאים של הקורס לפי סיכום הקורס, יחידה אחרי יחידה. לוחצים על נושא ומגיעים ישר להסבר שלו. <b class="star">חשוב</b> = מודל מרכזי.', 'כל נושאי הקורס לפי הסילבוס ונוסח החוק, יחידה אחרי יחידה. לוחצים על נושא ומגיעים ישר להסבר שלו. <b class="star">חשוב</b> = נושא מרכזי. הסכומים והשיעורים נכונים לשנת 2026.')
r('כל המודלים בעמוד אחד, במשפטים קצרים. <b>מצב שינון</b>', 'כל הנושאים בעמוד אחד, במשפטים קצרים. <b>מצב שינון</b>')
# the recording is the default voice; the device voice stays available in the menu
r('if("rec"===T.pick&&hasRec(b))return null;', 'if(hasRec(b)&&(!T.pick||"rec"===T.pick))return null;')
r('כל יחידה מוקראת בקול העברי של המכשיר: מקשיבים בדרך, בהליכה או לפני השינה, והטקסט מסומן תוך כדי ההאזנה.', 'כל יחידה היא שיחה קצרה בין מורה לתלמיד: מקשיבים בדרך, בהליכה או לפני השינה, והטקסט מסומן תוך כדי ההאזנה. הקולות נוצרו במחשב.')
# practice
r('נימוק שמקבל את מלוא הנקודות</h5>', 'ההסבר</h5>'); r('"נכון / לא נכון + נימוק"', '"נכון / לא נכון"')
r('הנימוק שלכם, כמו במבחן (עד שתי שורות, לא חובה)', 'למה? כתבו לעצמכם במשפט (לא חובה)')
r('והיגדי נכון/לא נכון עם הנימוק שמקבל את מלוא הנקודות.', 'והיגדי נכון/לא נכון עם הסבר.')

# --- exams: multiple choice only, a clock by the number of questions, pass mark 60 ---
r('מבחן אימון: 10 שאלות אמריקאיות ו־5 היגדים של נכון/לא נכון עם נימוק, עם שעון. השאלות מתחלפות בכל פעם, ועונים במונחים של הקורס.', 'שאלות אמריקאיות עם שעון: דקה וחצי לשאלה. ציון המעבר בבחינה של רשות שוק ההון הוא 60. השאלות נכתבו לקורס ואינן שאלות רשמיות, והשעון הוא לתרגול ואינו זמן הבחינה הרשמי.')
r('BANK.length>=10&&TFB.length>=10?', 'BANK.length>=50?'); r('10 אמריקאיות + 5 נכון/לא נכון, בכל פעם אחרות', '50 שאלות מכל היחידות, בכל פעם אחרות')
r('mc:spread(BANK.filter(b=>onList(b.unit)),10),tf:spread(TFB.filter(b=>onList(b.unit)),5),open:(a.length?a:CASES)[Math.floor(Math.random()*(a.length||CASES.length))]||null}', 'mc:spread(BANK,50),tf:[],open:null}')
r('e=new Set(S.exams.map(b=>b.open)),a=CASES.filter(b=>!e.has(b.id)),i=t?', 'i=t?')
r('Math.max(0,7200-Math.floor((Date.now()-X.start)/1e3))', 'Math.max(0,90*X.ex.mc.length-Math.floor((Date.now()-X.start)/1e3))')
r('חלק ג׳: תרגול שאלות על כתבה', 'מקרים לתרגול'); r('${CASES.length} כתבות. כותבים תשובה', '${CASES.length} מקרים מהחיים, ארבע שאלות בכל אחד. כותבים תשובה')
r('>לתרגול חלק ג׳</button>', '>למקרים</button>')
cut('<section class="panel"><h4>איך כותבים נימוק שמקבל 3 נקודות</h4>', '`,b.querySelectorAll("[data-start]")', '<section class="panel"><h4>איך ניגשים לשאלה</h4><ul class="ll"><li>קודם שואלים <b>איזה חוק זה</b>: חוזה הביטוח, פלת״ד, פיקוח, פנסיה או ביטוח לאומי.</li><li>מחפשים את <b>מילת המפתח</b>: מי ביטל, מתי נודע, האם הייתה כוונת מרמה.</li><li>נזהרים ממילים מוחלטות: תמיד, אף פעם, רק.</li></ul></section>')
r('<h3 class="lh">חלק א׳ · שאלות אמריקאיות (4 נק׳ לשאלה)</h3>', '<p class="note">תשובה אחת נכונה לכל שאלה. כל השאלות שוות. התשובות נשמרות, גם אם סוגרים את הדף, אבל השעון ממשיך.</p>')
r('<h3 class="lh">חלק ב׳ · נכון / לא נכון עם נימוק (6 נק׳ לשאלה)</h3>', '')
cut('<p class="lead">חלק א׳: ${e.a}/${t.mc.length} נכונות.', '${i.length?`<p class="note">כדאי לחזור על:', '<p class="lead">${e.a} מתוך ${t.mc.length} נכונות. ${e.score>=60?"עברתם את ציון המעבר, 60.":"ציון המעבר הוא 60. חוזרים על ההסברים ומנסים שוב."}</p>\\n    <p class="note">זה ציון של תרגול באתר, ולא תחזית לבחינה.</p>\\n    ')
r('<h3 class="lh">חלק א׳</h3>', '<h3 class="lh">התשובות וההסברים</h3>'); r('<h3 class="lh">חלק ב׳</h3>', '')
# cases
r('["חלק ג׳"])+`<header class="page"><h2>חלק ג׳: שאלות על כתבה</h2>', '["מקרים לתרגול"])+`<header class="page"><h2>מקרים לתרגול</h2>')
r('במבחן: כתבה מהעיתונות הכלכלית ושני סעיפים, 30 נקודות. בכל סעיף אומרים אם הטענה נכונה, מסבירים את המודל במונחי הקורס, ומחברים לעובדות מהכתבה.', 'סיפור קצר וארבע שאלות. בכל תשובה אומרים את המסקנה, את הכלל בחוק, ואיך הוא חל על הסיפור. זה תרגול להבנה: הסיפורים מומצאים.')
r('["חלק ג׳","open"]', '["מקרים לתרגול","open"]'); r('קראו את הכתבה, ענו על שני הסעיפים, ורק אז פתחו את תשובת המופת.', 'קראו את המקרה, ענו על השאלות, ורק אז פתחו את תשובת המופת.')
r('>לכל הכתבות</button>', '>לכל המקרים</button>')
left_over = [w for w in ('התנהגות ארגונית', 'org-behavior', 'הרצברג', 'מאסלו') if w in get()[get().index('id="course-src"'):]]
if left_over: raise SystemExit(f'texts of the template course remain: {left_over}')

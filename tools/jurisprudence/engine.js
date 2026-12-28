CASES=CAR.open||[],CASE=Object.fromEntries(CASES.map(c=>[c.id,c])),WQ=CASES.filter(c=>!c.x),EXMIN=120,CMP=CAR.cmp;
/* open questions: a word counter, a model answer and a checklist. A mock exam's id lists its questions: "m:n1-o1,n5-o2,…" */
const caseOf=id=>{if(CASE[id])return CASE[id];if(!/^m:/.test(id||""))return null;const q=id.slice(2).split(",").map(i=>CASE[i]);return q.length&&q.every(Boolean)?{id,x:1,title:"מבחן אימון",qs:q.map(c=>c.qs[0])}:null};
const wordsOf=t=>(String(t||"").match(/\S+/g)||[]).length;
const wcText=(t,m)=>{const n=wordsOf(t);return n>m?`${n} מתוך ${m} מילים. ${n-m} המילים האחרונות לא ייקראו`:`${n} מתוך ${m} מילים`};
const withinLimit=(t,m)=>{const p=String(t).split(/(\s+)/);let n=0,i=0;for(;i<p.length;i++)if(p[i].trim()&&++n>m)break;return[p.slice(0,i).join(""),p.slice(i).join("")]};
const writeBox=(q,n,val,attr)=>`<label class="field tfwhy">התשובה שלך<textarea ${attr}="${n}" data-max="${q.max}" rows="7" maxlength="6000" aria-describedby="wc${n}">${esc(val)}</textarea></label><p class="wc${wordsOf(val)>q.max?" over":""}" id="wc${n}">${wcText(val,q.max)}</p>`;
function wireBoxes(b,attr,set,store){b.querySelectorAll(`[${attr}]`).forEach(t=>t.oninput=()=>{const n=t.getAttribute(attr),m=+t.dataset.max,w=$("#wc"+n);set(n,t.value);w.textContent=wcText(t.value,m);w.classList.toggle("over",wordsOf(t.value)>m);clearTimeout(t.kt);t.kt=setTimeout(store,400)})}
function caseAnswer(q,n,val,ok,num){const[a,z]=withinLimit(val,q.max);return`<div class="qcard"><div class="qtext">${num?`<span class="qn num">${n+1}.</span> `:""}${rich(q.q)}</div>
    ${val.trim()?`<div class="mine"><b>התשובה שלך (${wordsOf(val)} מילים, המגבלה ${q.max})</b><p>${esc(a)}${z?`<s title="מעבר למגבלה, לא ייקרא">${esc(z)}</s>`:""}</p></div>`:'<p class="note">לא נכתבה תשובה.</p>'}
    <section class="sb s-right"><h5>תשובה לדוגמה (${wordsOf(plain(q.model))} מילים)</h5><p>${rich(q.model)}</p></section>
    <div class="keys"><b>מה צריך להופיע? סמנו מה באמת כתבתם${num?" (20 נק׳ לשאלה, לפי החלק שסימנתם)":""}</b>${q.keys.map((k,i)=>`<label class="selfchk"><input type="checkbox" data-ok="${n}:${i}" ${ok[n+":"+i]?"checked":""}> ${rich(k)}</label>`).join("")}</div></div>`}
function vOpen(b){const c=arg&&caseOf(arg);if(!c){const done=WQ.filter(q=>(S.open[q.id]||{}).done).length,ex=Object.keys(S.open).filter(id=>S.open[id].done).map(caseOf).filter(q=>q&&q.x).reverse();
  b.innerHTML=crumbs(["כתיבה","open"])+`<header class="page"><h2>תרגול כתיבה</h2><p class="note">במבחן כותבים תשובות קצרות עם מגבלת מילים. כאן כותבים, רואים כמה מילים נשארו, ואז משווים לתשובה לדוגמה ולרשימה של מה שצריך להופיע. נכתבו ${done} מתוך ${WQ.length}.</p></header>
    <section class="panel"><h4>שיטה של ארבעה משפטים</h4><ol class="ll"><li><b>מסקנה</b>: כן, לא או במידה חלקית.</li><li><b>שם הגישה או ההוגה</b>, והטענה שלו במשפט אחד.</li><li><b>החיבור לשאלה</b>: למה זה חל כאן.</li><li><b>הסתייגות או הבדל</b>, אם ביקשו.</li></ol></section>
    ${ex.length?`<section class="panel"><h4>מבחנים שכתבתם</h4><div class="ulist">${ex.map(q=>`<button class="urow" data-go="open" data-arg="${q.id}"><span class="un">★</span><span class="ut"><b>${esc(q.title)}</b><span class="note">${esc(q.qs[0].q.slice(0,70))}…</span></span></button>`).join("")}</div></section>`:""}
    ${UNITS.map((u,i)=>`<section class="panel"><h4>יחידה ${i+1}: ${esc(u.short||u.title)}</h4><div class="ulist">${WQ.filter(q=>q.unit===u.id).map(q=>`<button class="urow" data-go="open" data-arg="${q.id}"><span class="un">✎</span><span class="ut"><b class="oq">${rich(q.qs[0].q)}</b><span class="note">עד ${q.qs[0].max} מילים</span></span><span class="up">${(S.open[q.id]||{}).done?'<span class="done">✓ נכתב</span>':""}</span></button>`).join("")}</div></section>`).join("")}`;return}
  const e=S.open[c.id]||(S.open[c.id]={a:{},ok:{},done:!1}),u=U[c.unit],nx=c.x?null:WQ[WQ.indexOf(c)+1];
  b.innerHTML=crumbs(["כתיבה","open"],[u?esc(u.short||u.title):esc(c.title)])+`<header class="page"><h2>${u?"שאלה פתוחה: "+esc(u.short||u.title):esc(c.title)}</h2>${e.done?"":'<p class="note">כתבו קודם לבד, ורק אז פתחו את התשובה לדוגמה. היא דרך אחת לענות, ולא היחידה.</p>'}</header>
    ${c.qs.map((q,n)=>e.done?caseAnswer(q,n,e.a[n]||"",e.ok,!!c.x):`<div class="qcard"><div class="qtext">${rich(q.q)}</div>${writeBox(q,n,e.a[n]||"","data-oa")}</div>`).join("")}
    <div class="row">${c.x?"":e.done?'<button class="btn" id="o_again">לשפר את התשובה</button>':'<button class="btn primary" id="o_show">לתשובה לדוגמה</button>'}${nx?`<button class="btn ${e.done?"primary":"ghost"}" data-go="open" data-arg="${nx.id}">לשאלה הבאה</button>`:""}${u?`<button class="btn ghost" data-go="unit" data-arg="${u.id}">ליחידה</button>`:""}<button class="btn ghost" data-go="open">לכל השאלות</button></div>`;
  wireBoxes(b,"data-oa",(n,v)=>{e.a[n]=v},save);
  b.querySelectorAll("[data-ok]").forEach(k=>k.onchange=()=>{e.ok[k.dataset.ok]=k.checked;save()});
  const s=$("#o_show");s&&(s.onclick=()=>{e.done=!0;save();vOpen(b);window.scrollTo(0,0)});const g=$("#o_again");g&&(g.onclick=()=>{e.done=!1;e.ok={};save();vOpen(b);window.scrollTo(0,0)})}
/* compare two thinkers on five fixed questions */
const cmpSel={a:"תומס הובס",b:"ג׳ון לוק"};
function vCompare(b){if(arg){const[x,y]=arg.split("~");const has=n=>CMP.who.some(w=>w[0]===n);has(x)&&has(y)&&(cmpSel.a=x,cmpSel.b=y)}
  const A=CMP.who.find(w=>w[0]===cmpSel.a),B=CMP.who.find(w=>w[0]===cmpSel.b),p=CMP.pairs.find(q=>q.includes(A[0])&&q.includes(B[0])),opts=s=>CMP.who.map(w=>`<option ${w[0]===s?"selected":""}>${esc(w[0])}</option>`).join("");
  b.innerHTML=crumbs(["השוואות","compare"])+`<header class="page"><h2>השוואה בין הוגים</h2><p class="note">בוחרים שני הוגים ורואים אותם זה מול זה בחמש שאלות קבועות. זו השאלה הנפוצה במבחן: מה משותף, ומה שונה.</p></header>
    <section class="panel"><div class="cmpsel"><label class="field">הוגה ראשון<select id="c_a">${opts(A[0])}</select></label><label class="field">הוגה שני<select id="c_b">${opts(B[0])}</select></label></div>
    <div class="tbl-wrap" tabindex="0" role="region" aria-label="טבלת השוואה"><table class="ltable cmpt"><thead><tr><th></th><th>${esc(A[0])}</th><th>${esc(B[0])}</th></tr></thead><tbody>${CMP.ask.map((q,i)=>`<tr><th scope="row">${esc(q)}</th><td>${esc(A[i+2])}</td><td>${esc(B[i+2])}</td></tr>`).join("")}</tbody></table></div>
    ${A===B?'<p class="note">בחרו שני הוגים שונים.</p>':p?`<section class="sb s-right"><h5>מה משותף</h5><p>${esc(p[2])}</p></section><section class="sb s-tip"><h5>מה שונה</h5><p>${esc(p[3])}</p></section>`:'<p class="note">לזוג הזה אין תשובה מוכנה. נסו לבד: באיזו שורה בטבלה הם קרובים, ובאיזו הם רחוקים?</p>'}
    <div class="row"><button class="btn ghost sm" data-go="unit" data-arg="${A[1]}">ליחידה על ${esc(A[0])}</button>${A[1]===B[1]?"":`<button class="btn ghost sm" data-go="unit" data-arg="${B[1]}">ליחידה על ${esc(B[0])}</button>`}</div></section>
    <section class="panel"><h4>זוגות שכדאי לתרגל</h4><div class="cmppairs">${CMP.pairs.map(q=>`<button class="btn sm ghost" data-go="compare" data-arg="${esc(q[0])}~${esc(q[1])}">${esc(q[0])} – ${esc(q[1])}</button>`).join("")}</div></section>`;
  for(const k of["a","b"])$("#c_"+k).onchange=t=>{cmpSel[k]=t.target.value;const y=scrollY;arg=null;try{history.replaceState(null,"","#compare")}catch(e){}vCompare(b);$("#c_"+k).focus({preventScroll:!0});window.scrollTo(0,y)}}
/* exams: five open questions, 20 points each, two hours */
function vExam(b){if(X.id&&!X.done)return drawExam(b);if(X.id&&X.done)return drawResult(b);const best=id=>{const t=S.exams.filter(t=>t.id===id);return t.length?`<span class="done">הכי טוב: ${Math.max(...t.map(t=>t.score))}</span>`:""};
  b.innerHTML=crumbs(["מבחנים","exam"])+`<header class="page"><h2>מבחנים לדוגמה</h2><p class="note">חמש שאלות פתוחות, 20 נקודות לשאלה, שעתיים, ומגבלת מילים לכל שאלה. בסוף משווים לתשובות לדוגמה ומסמנים לבד מה כתבתם. השאלות נכתבו לקורס ואינן שאלות ממבחן אמיתי.</p></header>
    <section class="panel"><div class="ulist">${CAR.exams.map(x=>`<button class="urow" data-start="${x.id}"><span class="un">★</span><span class="ut"><b>${esc(x.title)}</b><span class="note">${esc(x.note)}</span></span><span class="up">${best(x.id)}</span></button>`).join("")}
    <button class="urow" data-start="mock"><span class="un">✦</span><span class="ut"><b>מבחן אימון חדש</b><span class="note">חמש שאלות פתוחות מחמש יחידות, בכל פעם אחרות</span></span><span class="up">${best("mock")}</span></button></div></section>
    <section class="panel"><h4>איך מנהלים שעתיים</h4><ul class="ll"><li>קוראים את <b>כל השאלות</b> לפני שכותבים: חמש דקות.</li><li>כ־<b>20 דקות לשאלה</b>, ומתחילים במה שיודעים.</li><li>אם ביקשו שלושה הסברים, <b>ממספרים</b>: (1), (2), (3).</li><li>שומרים רבע שעה לספירת מילים. <b>מה שמעבר למגבלה לא נקרא.</b></li></ul></section>`;
  b.querySelectorAll("[data-start]").forEach(s=>s.onclick=()=>startExam(s.dataset.start))}
function spread(list,n){const seen={},out=[];for(const q of list.slice().sort(()=>Math.random()-.5))out.length<n&&!seen[q.unit]&&(seen[q.unit]=1,out.push(q));return out}
function startExam(id){const e=CAR.exams.find(e=>e.id===id),o=e?CASE[e.open]:caseOf("m:"+spread(WQ,5).map(q=>q.id).join(","));Object.assign(X,{id:e?id:"mock",ex:{title:o.title,open:o},start:Date.now(),oa:{},ok:{},done:!1,shown:!1,rec:null});clearInterval(X.t);keepX();X.t=setInterval(tickX,1e3);render();window.scrollTo(0,0)}
const tickX=()=>{const b=$("#xclock");b&&(b.textContent=clock());left()<=0&&!X.done&&finish()},XK=()=>ACC.key(CCOURSE)+":exam";
function keepX(){try{X.id&&!X.done?localStorage.setItem(XK(),JSON.stringify({id:X.id,open:X.ex.open.id,start:X.start,oa:X.oa})):localStorage.removeItem(XK())}catch(e){}}
function restoreX(){let k=null;try{k=JSON.parse(localStorage.getItem(XK()))}catch(e){}const o=k&&caseOf(k.open);if(!o){if(k)try{localStorage.removeItem(XK())}catch(e){}return!1}Object.assign(X,{id:k.id,ex:{title:o.title,open:o},start:+k.start||Date.now(),oa:k.oa||{},ok:{},done:!1,shown:!1,rec:null});clearInterval(X.t);X.t=setInterval(tickX,1e3);left()<=0&&finish();return!0}
window.addEventListener("beforeunload",e=>{X.id&&!X.done&&(keepX(),e.preventDefault(),e.returnValue="")});
const left=()=>Math.max(0,60*EXMIN-Math.floor((Date.now()-X.start)/1e3));
function clock(){const s=left();return`${Math.floor(s/3600)}:${String(Math.floor(s%3600/60)).padStart(2,"0")}:${String(s%60).padStart(2,"0")}`}
const answered=()=>Object.values(X.oa).filter(t=>String(t).trim()).length;
function drawExam(b){const qs=X.ex.open.qs,cnt=()=>`${answered()}/${qs.length} נכתבו`;b.innerHTML=`<div class="exam-bar"><b>${esc(X.ex.title)}</b><span class="note" id="xcount">${cnt()}</span><span class="num" id="xclock">${clock()}</span><button class="btn sm" id="xend">הגשה</button></div>
    <p class="note">יש לענות על כל השאלות. התשובות נשמרות בדפדפן גם אם סוגרים את הדף, אבל השעון ממשיך.</p>
    ${qs.map((q,n)=>`<div class="qcard"><div class="qtext"><span class="qn num">${n+1}.</span> ${rich(q.q)} <span class="note">(20 נק׳, עד ${q.max} מילים)</span></div>${writeBox(q,n,X.oa[n]||"","data-xo")}</div>`).join("")}
    <div class="row"><button class="btn primary big" id="xend2">הגשת המבחן</button></div>`;
  wireBoxes(b,"data-xo",(n,v)=>{X.oa[n]=v;$("#xcount").textContent=cnt()},keepX);
  const end=()=>{const m=qs.length-answered();confirm(m?`נשארו ${m} שאלות בלי תשובה. להגיש בכל זאת?`:"להגיש את המבחן?")&&finish()};$("#xend").onclick=end;$("#xend2").onclick=end}
const points=()=>{const qs=X.ex.open.qs;return Math.round(qs.reduce((s,q,n)=>s+q.keys.filter((k,i)=>X.ok[n+":"+i]).length/q.keys.length,0)*100/qs.length)};
function doneMsg(){"exam"===view?(render(),window.scrollTo(0,0)):(nav(),toast("הזמן נגמר והמבחן הוגש. התשובות מחכות בלשונית מבחנים."))}
function finish(){X.done=!0;clearInterval(X.t);X.sec=Math.min(60*EXMIN,Math.round((Date.now()-X.start)/1e3));S.open[X.ex.open.id]={a:X.oa,ok:X.ok,done:!0};save();keepX();doneMsg()}
function drawResult(b){X.shown=!0;const o=X.ex.open,head=()=>null==X.rec?"המבחן הוגש. עכשיו בודקים.":`ציון עצמי: ${points()}`;
  b.innerHTML=crumbs(["מבחנים","exam"],["בדיקה"])+`<header class="page"><h2 id="xscore" aria-live="polite">${head()}</h2><p class="lead">עברו על כל תשובה, סמנו רק מה שבאמת כתבתם, והציון יתעדכן.</p><p class="note">זה ציון שאתם נותנים לעצמכם לפי רשימת בדיקה. הוא כלי לתרגול, ולא תחזית לציון במבחן.</p></header>
    ${o.qs.map((q,n)=>caseAnswer(q,n,X.oa[n]||"",X.ok,!0)).join("")}<div class="row"><button class="btn primary" id="xback">חזרה למבחנים</button></div>`;
  b.querySelectorAll("[data-ok]").forEach(k=>k.onchange=()=>{X.ok[k.dataset.ok]=k.checked;S.open[o.id]={a:X.oa,ok:X.ok,done:!0};const r={id:X.id,open:o.id,ts:Date.now(),score:points(),right:0,sec:X.sec};null==X.rec?(S.exams.push(r),X.rec=S.exams.length-1):S.exams[X.rec]&&(S.exams[X.rec].score=r.score);save();$("#xscore").textContent=head()});
  $("#xback").onclick=()=>{X.id=null;X.done=!1;go("exam")}}

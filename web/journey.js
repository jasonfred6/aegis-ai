/* AEGIS field guide. Course content is rendered as text. Grading stays in Python. */
const Journey = (() => {
  const read = () => state.journey, course = () => catalog.journey;
  const unit = i => course().modules[i], status = i => read().levels[i];
  const number = i => String(i+1).padStart(2,"0");
  const current = () => Math.min(read().passed, course().modules.length-1);
  const episode = i => course().episodes.indexOf(i);
  const subject = i => ["shield","chat","code","network","case","progress","refresh","lock","network","learn"][i];
  let selected = null, exercise = null, tutor = null, pending = false;
  const btn = (label,action,i,ic="arrow",cls="primary",attr="") =>
    b(label,"q-"+action,ic,cls,`data-index="${i}" ${attr}`);
  const cap = text => `<div class="q-cap">${esc(text)}</div>`;
  const strip = (...items) => `<div class="q-strip">${items.join("")}</div>`;
  const goLevel = i => btn("Open level","level",i);
  const profileBtn = () => btn(read().configured?"Edit learning plan":"Personalize my plan","plan",0,"note","secondary");
  const cardTitle = (title,sub) => `<div class="q-title"><h2>${esc(title)}</h2><p>${esc(sub)}</p></div>`;
  const close = () => b("Close","close-modal","close","ghost");

  function city(){
    const rand = n => Math.abs(Math.sin(32*n+34)*3427)%1;
    const stars = Array.from({length:62},(_,i)=>
      `<circle cx="${Math.floor(rand(i)*570)}" cy="${Math.floor(rand(i+83)*148)}" r="${i%4===0?1.2:.65}" fill="#f2e4ff" opacity="${.3+rand(i)*.7}"/>`).join("");
    const skyline = Array.from({length:22},(_,i)=>{
      const h = Math.round(45+rand(i)*90),x=i*28;
      return `<g transform="translate(${x} ${224-h})"><rect width="30" height="${h}" fill="${i%2?'#222a62':'#2c337c'}"/>
        <path d="M3 8h8m-8 8h12m-12 8h5m9 0h6M3 46h19" stroke="${i%3?'#9f85ea':'#fec98b'}" stroke-width="2" opacity=".65"/></g>`;
    }).join("");
    return `<svg class="q-illustration" aria-hidden="true" viewBox="0 0 600 340" preserveAspectRatio="xMaxYMid slice">
      <defs>
        <linearGradient id="dusk" x2="0" y2="1"><stop stop-color="#131835"/><stop offset=".32" stop-color="#45419b"/><stop offset=".67" stop-color="#fb9689"/><stop offset="1" stop-color="#201936"/></linearGradient>
        <linearGradient id="panes" x2="0" y2="1"><stop stop-color="#ff996c"/><stop offset="1" stop-color="#ffe895"/></linearGradient>
        <linearGradient id="wing" x2=".15" y2="1"><stop stop-color="#877fff"/><stop offset="1" stop-color="#363677"/></linearGradient>
        <radialGradient id="moon"><stop stop-color="#ff997a" stop-opacity=".9"/><stop offset="1" stop-color="#ff997a" stop-opacity="0"/></radialGradient>
        <pattern id="slats" width="14" height="150" patternUnits="userSpaceOnUse"><rect width="6" height="150" fill="#111632"/></pattern>
      </defs>
      <path fill="url(#dusk)" d="M0 0h600v340H0z"/>${stars}
      <circle cx="426" cy="106" r="129" fill="url(#moon)"/><circle class="q-moon" cx="426" cy="106" r="58" fill="#ffe5ae"/>
      <path fill="#bba2fd" opacity=".5" d="M310 107h116l-50-4h-43zm148-31h133l-21-5h-60zm-10 49h123l-48-7z"/>
      <path class="q-comet" stroke="#cfe8ff" stroke-width="1.6" d="M345 22l-41 21"/>
      ${skyline}<path fill="#101631" d="M0 216h600v124H0z"/>
      <path fill="#7663cc" d="M195 249l194-27 211 6v112H260z"/>
      <path fill="#161938" d="M268 249l184 3 148 31v57H302z"/>
      <path fill="#272a60" d="M104 203l190-47 88 35-5 57-273 4z"/>
      <path d="M215 176L426 121v116l-211 11Z" fill="#10172e"/>
      <path d="M246 182l164-39v88l-164 11Z" fill="url(#panes)"/>
      <path d="M246 182l164-39v88l-164 11Z" fill="url(#slats)"/>
      <path fill="url(#wing)" d="M426 121l148 55v67l-148-6z"/>
      <path fill="#141a37" d="M426 144l140 46v36l-140-14zM189 174l238-69 165 64-18 9-148-52-237 61z"/>
      <path fill="#c3c4ff" d="M189 174l238-69 165 64-165-54-238 63z"/>
      <path d="M461 196l14-27 15 30m-24-12 17 2" stroke="#b1c5ff" fill="none" stroke-width="4"/>
      <path fill="#ffcf8a" d="M347 233l33-2 124 109H336z" opacity=".7"/>
      <path stroke="#9290fb" d="M150 256l281-12 158 10m-411 19 249-16 170 19m-411 32 237-36 195 43" stroke-width="3" fill="none"/>
      <g fill="#0c1429">${[199,231,521,557,594].map((x,i)=>`<path transform="translate(${x} ${255+i*2}) scale(${.85+i*.12})" d="M-3 0v-33h-15L0-103l19 70H4V0z"/>`).join("")}
      <path d="M349 255l-4 18h4l5-11 3 11h4l-3-20-1-12-9 1z"/><circle cx="353" cy="237" r="4.6"/></g>
      <path d="M100 310l223-32-53 62H0zM600 287l-134-19 89 72h45z" fill="#111733"/>
    </svg>`;
  }

  function storyBanner(){
    const n=read().episodes, total=course().episodes.length, i=course().episodes[n%total];
    const tagline=n===0?"A strange email. A missing photograph. One night to find out what happened.":n===total?
      "Case closed. Revisit the gallery and follow a different lead.":unit(i).lab.title+" · "+status(i).lead;
    return `<section class="q-story">${city()}<div class="q-poster">
      ${cap(n===total?"Campaign complete":"Story mode   /   Chapter "+number(n)+" of 05")}
      <h2>Operation<br>Midnight</h2><p>${esc(tagline)}</p>
      ${strip(btn(n===0?"Start investigation":n===total?"Replay story":"Continue story","lab",i,"play"),pageButton("Chapters","midnight","","ghost"))}
      </div></section>`;
  }

  function daily(){
    const s=read(), n=Math.min(s.activities,s.target), i=s.daily;
    return `<section class="card q-daily">
      <div class="q-flex">${cap("Daily practice")}${badge(s.streak+"-day streak","green")}</div>
      <div class="q-flex"><div><h2>${n===s.target?"Goal reached":s.profile.minutes+"-minute plan"}</h2><p>${n} of ${s.target} ${s.target===1?"activity":"activities"}</p></div>
      <div class="q-gauge" style="--pct:${n*100/s.target}%"><span>${Math.round(n*100/s.target)}%</span></div></div>
      <div class="q-split"></div>
      <div>${cap(s.dailyDone?"Challenge complete":"Question of the day")}<h3>${esc(unit(i).skill)}</h3></div>
      ${btn(s.dailyDone?"Review question":"Try daily challenge","daily",i,s.dailyDone?"check":"arrow","secondary")}
    </section>`;
  }

  function title(key){
    if(key.startsWith("academy:"))return lessonBy(key.slice(8)).title;
    if(key.startsWith("studio:"))return studioBy(key.slice(7)).title;
    return key.startsWith("lab:")?"Follow a web request":key;
  }
  function type(key){
    return key.startsWith("academy:")?"Lesson":key.startsWith("studio:")?"Python":key.startsWith("lab:")?"Network":"Case";
  }
  function recommended(i){
    const v=status(i);
    if(v.exam)return "Checkpoint passed";
    if(v.next)return type(v.next)+" · "+title(v.next);
    if(!v.lab)return "Lab · "+unit(i).lab.title;
    return "Ready for your checkpoint";
  }
  function overview(){
    const s=read(),i=current(), m=unit(i), v=status(i);
    return pane(heading(s.configured?"Welcome back":"Your learning hub",
      m.rank+"  /  "+s.xp+" XP   ·   "+s.passed+" of 10 levels complete",profileBtn())+
      `<div class="q-grid">${storyBanner()}${daily()}</div>
      <div class="section-head"><h2>Up next</h2>${pageButton("Full skill map","pathway","arrow","ghost")}</div>
      <div class="q-grid"><section class="card q-resume">
        <div class="q-emblem">${icon(subject(i),"lg")}</div>
        <div>${cap("Level "+number(i)+"   /   "+m.rank)}<h2>${esc(m.skill)}</h2><p>${esc(recommended(i))}</p>
        ${bar(v.done,v.total,true)}</div>${s.finished?btn("Certificate","printview",0,"learn"):goLevel(i)}
      </section>
      <button class="card q-review" data-page="revision">${cap("Review queue")}<h2>${s.due.length?s.due.length+(s.due.length===1?" topic ready":" topics ready"):"All caught up"}</h2>
      <p>${s.due.length?"Practise what needs attention":"Explore quick recall questions"} ${icon("arrow","sm")}</p></button></div>
      <div class="section-head"><h2>Explore freely</h2></div>
      ${strip(pageButton("Course overview","explore","learn"),pageButton("Field labs","field","case"),pageButton("Python Studio","studio","code"),pageButton("Ask your mentor","mentor","mentor"))}`,"q-page");
  }

  function plan(){
    const p=read().profile, labels=["Security experience","Coding experience","What interests you most?","Minutes per day","How should we explain ideas?"];
    modal(`<div class="q-form"><div class="q-flex"><h2>Your learning plan</h2>${close()}</div>
      <p>Set a pace and choose how you learn. Each activity counts for roughly five minutes. Time is never tracked.</p>
      ${Object.entries(course().prefs).map(([k,opts],i)=>`<label>${labels[i]}<select id="qp-${k}">${opts.map(v=>`<option ${p[k]===v?"selected":""}>${esc(v)}</option>`).join("")}</select></label>`).join("")}
      <label class="q-check"><input type="checkbox" id="qp-share" ${p.share?"checked":""}> Include my plan, checkpoint and review focus when I ask my local Ollama model for help</label>
      <p>Saved on this device. No account needed. You can edit these choices anytime.</p>
      ${btn("Save my plan","save",0,"check")}</div>`);
  }

  function levelList(){
    return `<div class="q-stages">${course().modules.map((m,i)=>{
      const v=status(i);
      return `<button class="q-stage ${selected===i?"chosen":""}" data-action="q-level" data-index="${i}" aria-pressed="${selected===i}">
        <span class="q-dot ${v.exam?"won":""}">${v.exam?icon("check","sm"):number(i)}</span>
        <span><strong>${esc(m.rank)}</strong><small>${esc(m.skill)}</small></span>
        ${v.exam?icon("check","sm"):v.unlocked?icon("chevron","sm"):icon("lock","sm")}</button>`;
    }).join("")}</div>`;
  }
  function guide(i){
    const m=unit(i), keys=course().prefs.style, first=keys.indexOf(read().profile.style);
    return `<section class="q-guide">
      <div class="q-flow">${m.diagram.map((label,j)=>`${j?'<i aria-hidden="true"></i>':''}<span>${esc(label)}</span>`).join("")}</div>
      <div class="q-tabs">${keys.map((k,j)=>`<button data-action="q-style" data-index="${i}" data-which="${j}" aria-pressed="${first===j}">${esc(k)}</button>`).join("")}</div>
      <p class="q-explain">${esc(m.guide[first])}</p>
      ${strip(btn("Ask mentor","coach",i,"mentor","ghost"),btn("Quick quiz","review",i,"play","ghost"))}</section>`;
  }
  function row(label,subtitle,done,action,i,attr="",locked=false){
    return `<button class="q-task" data-action="q-${action}" data-index="${i}" ${attr} ${locked?"disabled":""}>
      <span class="q-dot ${done?"won":""}">${icon(done?"check":locked?"lock":"play","sm")}</span>
      <span><small>${esc(subtitle)}</small><strong>${esc(label)}</strong></span>${icon("chevron","sm")}</button>`;
  }
  function pathway(){
    if(selected===null)selected=current();
    const i=selected,m=unit(i),v=status(i);
    return pane(heading("Skill map","Explore any topic. Complete the activities in each level to unlock its checkpoint.",btn("My current level","level",current(),"learn","secondary"))+
      `<div class="q-layout">${levelList()}<section class="card q-unit">
        <div class="q-flex">${cap("Level "+number(i)+"  /  "+m.rank)}${badge(v.done+" / "+v.total+" complete","green")}</div>
        <h2>${esc(m.skill)}</h2>${bar(v.done,v.total,true)}
        ${guide(i)}${cap("Practice plan")}
        ${m.work.slice().sort((a,b)=>Number(b===v.next)-Number(a===v.next)).map(k=>
          row(title(k),type(k)+(k===v.next?" · Suggested next":""),completed(k),"work",i,`data-key="${esc(k)}"`)).join("")}
        ${row(m.lab.title,v.open?"Field lab · "+m.lab.area:"Complete the previous story chapter",v.lab,"lab",i,"",!v.open)}
        ${!v.open?pageButton("View story order","midnight","case","ghost"):""}
        ${row(m.rank+" checkpoint",v.exam?"Passed":v.ready?"Assessment · 40 XP":v.unlocked?"Finish this level’s activities":"Pass the earlier levels",v.exam,"exam",i,"",!v.exam&&!v.ready)}
        ${v.exam&&i<9?btn("Next level","level",i+1):read().finished?btn("View certificate","printview",0,"learn"):""}
      </section></div>`,"q-page");
  }

  function labs(story=false){
    const ids=story?course().episodes:course().modules.map((_,i)=>i);
    return pane((story?storyBanner():heading("Field labs","Practise with fictional evidence. Nothing here connects to real systems.",pageButton("Play story","midnight","play")))+
      `<div class="section-head"><h2>${story?"Chapters":"All simulations"}</h2>${badge(story?read().episodes+" / 5":read().labs+" / 10","green")}</div>
      <div class="q-labs">${ids.map(i=>{
        const m=unit(i),v=status(i),lab=m.lab,e=episode(i);
        return `<section class="q-lab card"><div class="q-flex"><div class="q-emblem">${icon(subject(i),"lg")}</div>
          ${badge(v.lab?"Completed":e<0?"Standalone":"Chapter "+number(e),v.lab?"green":"violet")}</div>
          ${cap(lab.area)}<h3>${esc(lab.title)}</h3><p>${esc(v.open?lab.task:"Finish the chapter before this one to continue.")}</p>
          ${v.open?btn(v.lab?"Replay lab":"Open lab","lab",i,"arrow","secondary"):pageButton("Story order","midnight","lock","ghost")}</section>`;
      }).join("")}</div>`,"q-page");
  }
  function revision(){
    const s=read(), due=s.due;
    const items=list=>list.map(i=>{
      const v=status(i),m=unit(i);
      if(!v.retry.length)return row(m.skill,v.due?"Review "+v.due:"Try a recall question",false,"review",i);
      return v.retry.map(key=>{
        if(key==="lab")return row(m.lab.title,"Try the evidence again",false,"lab",i);
        if(key==="exam")return row(m.rank+" checkpoint",m.skill,false,"exam",i);
        if(key==="review")return row(m.skill,"Revisit a missed question",false,"review",i);
        return row(title(key),"Retry · "+type(key),false,"work",i,'data-key="'+esc(key)+'"');
      }).join("");
    }).join("");
    return pane(heading("Review queue","Missed concepts come first. Successful recalls space out to 1, 3, 7, 14 and 30 days.")+
      `<section class="card q-unit">${cardTitle("Ready now",due.length?"Use the field guide if you need a hint.":"You’re up to date. Choose any skill below for extra practice.")}
      ${items(due)}</section><div class="section-head"><h2>More practice</h2></div>
      <section class="card q-unit">${items(s.levels.map((_,i)=>i).filter(i=>!due.includes(i)))}</section>`,"q-page narrow");
  }


  function stats(){
    const s=read();
    return `<section class="card q-unit q-stats"><div class="q-flex">
      ${cap(s.xp+" XP   /   "+s.passed+" checkpoints   /   "+s.labs+" labs")}${profileBtn()}</div>
      <h2>${s.streak} active day${s.streak===1?"":"s"} in this streak</h2>
      <p>One rest day can bridge a gap in each streak. ${s.rest?"Rest day used.":"Rest day available."} Earn 10 XP for a course activity, 25 for a field lab and 40 for a checkpoint, once each.</p>
      ${strip(...s.badges.map(x=>badge(x,"green")))}
      <div class="q-skills">${s.levels.map((v,i)=>`<button data-action="q-level" data-index="${i}"><span class="q-flex"><span>${esc(unit(i).skill)}</span><small>${v.done}/${v.total}</small></span>${bar(v.done,v.total,v.exam)}</button>`).join("")}</div>
      ${strip(pageButton("Review queue","revision","refresh"),s.finished?btn("View certificate","printview",0,"learn"):pageButton("Continue path","pathway","learn"))}
    </section>`;
  }
  function certificate(){
    if(!read().finished)return overview();
    return pane(`<section class="q-award"><img src="/favicon.svg" alt="">${cap("AEGIS AI  /  Learning Studio")}
      <h1>Certificate of completion</h1><p>Defensive cybersecurity &amp; Python foundations</p>
      <h2 id="q-recipient">Independent learner</h2>
      <p>Completed all ten learning levels, including the Operation Midnight investigation.</p>
      <strong>24 lessons &nbsp; · &nbsp; 14 cases &nbsp; · &nbsp; 7 code challenges &nbsp; · &nbsp; 11 labs &nbsp; · &nbsp; 10 checkpoints</strong>
      <p>${esc(read().finished)} &nbsp; / &nbsp; Self-paced learning record</p>
      <small>Based on local progress. No identity verification or professional accreditation.</small>
      </section><div class="q-print q-strip"><label>Display name (optional, never saved) <input id="q-name" maxlength="60"></label>
      ${btn("Print or save as PDF","print",0,"learn")}</div>`,"q-page narrow");
  }

  function start(kind,i){
    exercise={kind,i,picks:[],choice:null,lead:status(i).choice??null,step:0};
    go("exercise");
  }
  function question(){
    if(!exercise)return overview();
    const {i,kind,step}=exercise, m=unit(i),lab=m.lab, field=kind==="lab", ep=episode(i);
    const label=field?(ep<0?"Field lab   /   "+lab.area:"Operation Midnight   /   Chapter "+number(ep)):
      kind==="daily"?"Daily practice":kind==="exam"?m.rank+" checkpoint":"Quick recall";
    const [prompt,opts]=field?[lab.task,lab.cards]:m[kind==="exam"?"exam":"review"];
    const buttons=(items,what)=>items.map((text,k)=>`<button class="q-pick" data-action="q-pick" data-what="${what}" data-index="${k}" aria-pressed="false">
       <span>${String.fromCharCode(65+k)}</span>${esc(text)}</button>`).join("");
    const multi=field&&step===0;
    const body=multi?`${cap(lab.ordered?"Choose "+lab.count+" in sequence":"Select "+lab.count+" records")}
      <h2>${esc(prompt)}</h2>${buttons(opts,"picks")}<div class="q-flex"><span class="q-count" aria-live="polite"></span>
      ${btn("Make a decision","forward",i,"arrow","primary","disabled")}</div>`:
      `<h2>${esc(field?"What do you conclude?":prompt)}</h2>${buttons(field?lab.options:opts,"choice")}
      ${field&&lab.leads.length?`<h3>Which lead will you follow?</h3><p>Both are valid. Your choice changes the next chapter.</p>${buttons(lab.leads,"lead")}`:""}
      <div class="q-flex">${field?btn("Evidence","back",i,"back","ghost"):"<span></span>"}
      ${btn("Check answer","submit",i,"check","primary","disabled")}</div>`;
    return pane(heading(field?lab.title:m.skill,label,btn("Skill map","level",i,"learn","ghost"))+
       `<div class="q-challenge"><aside class="card q-unit">
       ${field?cap(lab.area+"   /   Fictional case")+`<div class="q-brief">${esc(lab.story)}</div>`+
         (status(i).lead?`<p class="q-lead">${esc(status(i).lead)}</p>`:"")+
         (step?`<h3>Your evidence</h3><ol>${exercise.picks.map(k=>`<li>${esc(lab.cards[k])}</li>`).join("")}</ol>`:"")+
         `<details><summary>Show a hint</summary><p>${esc(lab.hint)}</p></details>`:
         cap("Study support")+`<details ${kind==="exam"?"":"open"}><summary>Open field guide</summary>${guide(i)}</details>`}
       </aside><section class="card q-unit q-question">${body}<div id="q-result" role="status"></div></section></div>`,"q-page");
  }
  function sync(){
    if(page!=="exercise"||!exercise)return;
    const e=exercise, lab=unit(e.i).lab;
    for(const button of $$(".q-pick")){
      const k=Number(button.dataset.index),key=button.dataset.what,n=e.picks.indexOf(k);
      button.setAttribute("aria-pressed",String(key==="picks"?n>=0:e[key]===k));
      $("span",button).textContent=key==="picks"&&n>=0?(lab.ordered?n+1:"✓"):String.fromCharCode(65+k);
    }
    if($(".q-count")){
      $(".q-count").textContent=e.picks.length+" / "+lab.count+" selected";
      $('[data-action="q-forward"]').disabled=e.picks.length!==lab.count;
    }else $('[data-action="q-submit"]').disabled=e.choice===null||(e.kind==="lab"&&lab.leads.length>0&&e.lead===null);
  }

  async function grade(){
    const e=exercise, epoch=renderEpoch, {kind,i,choice,picks,lead}=e, old=read().xp;
    const controls=$$(".q-question button");
    controls.forEach(el=>el.disabled=true);
    let result;
    try{result=await api("journey",{op:kind,index:i,choice,picks,lead})}
    finally{if(epoch===renderEpoch){controls.forEach(el=>el.disabled=false);sync()}}
    state=result.state;
    if(epoch!==renderEpoch)return;
    const ok=result.correct, extra=read().xp-old, n=episode(i), next=course().episodes[n+1], s=read();
    let links=[];
    if(!ok){
      links.push(btn("Try again","retry",i,"refresh"),btn("Review concept","level",i,"learn","secondary"));
    }else{
      if(kind==="lab"&&n>=0)links.push(next!==undefined?btn("Next chapter","lab",next,"play"):pageButton("Case closed","midnight","check","primary"));
      if(kind==="review"&&s.due.length)links.push(pageButton("Next review","revision","refresh","primary"));
      if(kind==="exam"&&i===9)links.push(btn("View certificate","printview",i,"learn"));
      if(kind==="daily")links.push(pageButton("Overview","home","home","primary"));
      links.push(btn(kind==="exam"&&i<9?"Next level":"Skill map","level",kind==="exam"&&i<9?i+1:i,"learn",links.length?"secondary":"primary"));
    }
    $(".q-question").innerHTML=`<div role="status" class="q-finish ${ok&&extra?'q-earned':''}">${cap(ok?(extra?"+"+extra+" XP":"Practice complete"):"Added to review")}
      <h2>${ok?kind==="lab"?"Case notes":kind==="exam"?"Checkpoint passed":"You got it":"Take a second look"}</h2>
      <p>${esc(result.feedback)}</p>${strip(...links)}</div>`;
    $(".q-finish button")?.focus();
  }

  function backLink(key){
    const i=course().modules.findIndex(m=>m.work.includes(key));
    return i<0?"":btn("Back to "+unit(i).rank,"level",i,"learn","ghost");
  }
  async function act(el){
    const a=el.dataset.action.slice(2),i=Number(el.dataset.index),e=exercise;
    if(pending)return;
    switch(a){
      case "plan":plan();return;
      case "save":{
        const profile=Object.fromEntries(Object.keys(course().prefs).map(k=>[k,$("#qp-"+k).value]));
        profile.share=$("#qp-share").checked;
        pending=true;
        try{const r=await api("journey",{op:"profile",profile});state=r.state;go(page);toast(r.feedback)}
        finally{pending=false}return;
      }
      case "level":selected=i;go("pathway");return;
      case "style":{
        const root=el.closest(".q-guide");
        $$(".q-tabs button",root).forEach(x=>x.setAttribute("aria-pressed",String(x===el)));
        $(".q-explain",root).textContent=unit(i).guide[Number(el.dataset.which)];return;
      }
      case "lab":case "review":case "exam":case "daily":start(a,i);return;
      case "work":{
        const k=el.dataset.key;
        if(k.startsWith("academy:"))await openLesson(k.slice(8));
        else if(k.startsWith("studio:")){studioId=k.slice(7);go("studio")}
        else if(k.startsWith("lab:")){labStep=0;go("network")}
        else {caseId=k;go("case")}return;
      }
      case "coach":
        if(chatBusy){toast("Wait for the current reply to finish.");return}
        chatId=null;messages=[];contextLesson=null;lessonReturn=null;tutor=i;mode=i===2?"Python tutor":"Security coach";
        chatDraft="Coach me through "+unit(i).skill+".";go("mentor");$("#chat-input").focus();return;
      case "pick":{
        const key=el.dataset.what;
        if(key==="picks"){
          const ix=e.picks.indexOf(i);
          if(ix>=0)e.picks.splice(ix,1);
          else if(e.picks.length<unit(e.i).lab.count)e.picks.push(i);
          else toast("Deselect a record to change your answer.");
        }else e[key]=i;
        sync();return;
      }
      case "forward":case "back":e.step=a==="forward"?1:0;go("exercise");return;
      case "submit":pending=true;try{await grade()}finally{pending=false}return;
      case "retry":start(e.kind,i);return;
      case "printview":if(read().finished)go("certificate");return;
      case "print":if(read().finished)window.print();return;
    }
  }
  document.addEventListener("input",event=>{
    if(event.target.id==="q-name")$("#q-recipient").textContent=event.target.value.trim()||"Independent learner";
  });
  function after(next){
    if(next==="pathway"){
      const rail=$(".q-stages"),focused=$(".q-stage.chosen");
      if(rail&&focused&&rail.scrollWidth>rail.clientWidth)rail.scrollLeft=focused.offsetLeft-20;
    }
    if(next==="exercise")sync();
    if(next==="mentor"&&tutor!==null){
      $(".mentor-id p").textContent=unit(tutor).skill;
      $(".chat-messages").insertAdjacentHTML("beforebegin",'<div class="mentor-return">'+btn("Back to skill map","level",tutor,"back","secondary")+'</div>');
    }
  }
  return {overview,pathway,midnight:()=>labs(true),field:()=>labs(false),revision,exercise:question,
    certificate,stats,act,after,backLink,context:()=>tutor,reset:()=>{tutor=null}};
})();

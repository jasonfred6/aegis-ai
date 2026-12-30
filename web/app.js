"use strict";
const $=(s,r=document)=>r.querySelector(s);
const $$=(s,r=document)=>[...r.querySelectorAll(s)];
const main=$("#main");
let token="";
async function startSession(){
  const code=location.hash.slice(1);
  if(code){
    history.replaceState(null,"",location.pathname);
    const result=await api("session",{code});
    token=result.token;
    try{sessionStorage.setItem("aegis-session",token)}catch{}
  }else{
    token=sessionStorage.getItem("aegis-session")||"";
  }
  if(!token)throw Error("Private launch required.");
}
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const glyphs={
 home:'<rect x="3" y="3" width="7" height="7" rx="1.3"/><rect x="14" y="3" width="7" height="7" rx="1.3"/><rect x="3" y="14" width="7" height="7" rx="1.3"/><rect x="14" y="14" width="7" height="7" rx="1.3"/>',
 learn:'<path d="m2 10 10-5 10 5-10 5-10-5Z"/><path d="M6 12v5c2 2 10 2 12 0v-5M22 10v6"/>',
 mentor:'<path d="M12 3 14 9 20 12 14 14 12 21 10 14 4 12 10 9Z"/><path d="m4 3 .8 2.2L7 6l-2.2.8L4 9l-.8-2.2L1 6l2.2-.8ZM20 3v4m-2-2h4"/>',
 code:'<path d="m8 6-6 6 6 6m8-12 6 6-6 6m-2-15-4 18"/>',
 network:'<rect x="9" y="2" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="16" y="16" width="6" height="6" rx="1"/><path d="M12 8v4M5 16v-4h14v4"/>',
 case:'<rect x="3" y="6" width="18" height="15" rx="2"/><path d="M8 6V4h8v2M3 12h18m-12-2v4h6v-4"/>',
 book:'<path d="M12 6C9 3 5 3 2 4v15c4-1 7 0 10 2 3-2 6-3 10-2V4c-3-1-7-1-10 2v15"/>',
 note:'<rect x="5" y="3" width="15" height="18" rx="2"/><path d="M3 7h4M3 12h4M3 17h4m4-9h5m-5 4h5m-5 4h4"/>',
 progress:'<path d="M3 3v18h18M7 16l4-5 4 3 6-8"/>',
 search:'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
 arrow:'<path d="M4 12h15m-6-6 6 6-6 6"/>',
 back:'<path d="M20 12H5m6-6-6 6 6 6"/>',
 up:'<path d="M6 18 18 6H8m10 0v10"/>',
 check:'<path d="m5 12 4 4L19 6"/>',
 shield:'<path d="m12 2 8 4v6c0 5-4 8-8 10-4-2-8-5-8-10V6Z"/><path d="m8 12 3 3 5-6"/>',
 lock:'<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V6a4 4 0 0 1 8 0v4m-4 4v3"/>',
 play:'<path d="m8 4 12 8-12 8Z"/>',
 refresh:'<path d="M20 7v6h-6M4 17v-6h6M5 9a8 8 0 0 1 14-3l1 1M19 15a8 8 0 0 1-14 3l-1-1"/>',
 close:'<path d="m6 6 12 12M18 6 6 18"/>',
 menu:'<path d="M3 6h18M3 12h18M3 18h18"/>',
 quit:'<path d="M12 3v9M7 5a9 9 0 1 0 10 0"/>',
 plus:'<path d="M12 5v14M5 12h14"/>',
 chat:'<path d="M3 4h18v13H9l-6 4V4Z"/><path d="M7 9h10M7 13h6"/>',
 send:'<path d="m22 2-7 20-4-9-9-4 20-7Z"/><path d="m22 2-11 11"/>',
 terminal:'<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m6 8 4 4-4 4m7 0h5"/>',
 light:'<path d="M9 18h6m-5 3h4M8 15a6 6 0 1 1 8 0v1H8Z"/>',
 link:'<path d="M13 5h6v6m0-6-9 9M18 13v6H5V6h6"/>',
 chevron:'<path d="m9 6 6 6-6 6"/>',
 user:'<circle cx="12" cy="8" r="3.5"/><path d="M4 21v-2c0-4 16-4 16 0v2"/>',
 trash:'<path d="M3 6h18M8 6V3h8v3m-11 0 1 15h12l1-15M10 10v7M14 10v7"/>',
 globe:'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c5 5 5 13 0 18-5-5-5-13 0-18"/>'
};
const icon=(name,size="")=>'<svg class="icon '+size+'" viewBox="0 0 24 24" aria-hidden="true">'+(glyphs[name]||glyphs.book)+'</svg>';
const navGroups=[["Workspace",[["home","Overview","home"],["pathway","Skill map","network"],["academy","Academy","learn"],["mentor","AI Mentor","mentor"]]],["Practice",[["midnight","Operation Midnight","shield"],["field","Field labs","play"],["studio","Python Studio","code"],["network","Network Lab","network"],["cases","Investigations","case"]]],["Your learning",[["revision","Review queue","refresh"],["library","Reference Library","book"],["notebook","Notebook","note"],["progress","My Progress","progress"]]]];
const navNames=Object.fromEntries(navGroups.flatMap(x=>x[1].map(y=>[y[0],y[1]])));
Object.assign(navNames,{explore:"Courses",exercise:"Practice",certificate:"Certificate"});
let catalog,state,models=[],selectedModel="",modelOnline=false,mode="Security coach",modelService=false,modelMessage="",modelChecked=false;
let page="home",coursePath="Cybersecurity",lessonId=null,caseId=null,studioId="hello",noteId="personal",caseFilter="All",labStep=0;
let lessonReturn=null;
let chatId=null,messages=[],chatBusy=false,chatAbort=null,contextLesson=null,chatDraft="",draftTimer=null,toastTimer,renderEpoch=0,quizBusy=false;
const lessonBy=id=>catalog.lessons.find(l=>l.id===id);
const studioBy=id=>catalog.studio.find(l=>l.id===id);
const caseBy=id=>catalog.cases.find(l=>l.id===id);
const completed=key=>Boolean(state.progress[key]?.passed);
const lessonsOf=p=>catalog.lessons.filter(l=>l.path===p);
const lessonCount=p=>lessonsOf(p).filter(l=>completed("academy:"+l.id)).length;
const totalLessons=()=>catalog.lessons.filter(l=>completed("academy:"+l.id)).length;
const totalCases=()=>catalog.cases.filter(l=>completed(l.id)).length;
const totalStudio=()=>catalog.studio.filter(l=>completed("studio:"+l.id)).length;
const bar=(n,t,mint=false)=>'<div class="progress '+(mint?'mint':'')+'" role="progressbar" aria-valuenow="'+n+'" aria-valuemin="0" aria-valuemax="'+t+'"><div style="width:'+Math.min(100,Math.round(n*100/(t||1)))+'%"></div></div>';
const b=(text,action,ic="",cls="secondary",attrs="")=>'<button class="btn '+cls+'" data-action="'+action+'" '+attrs+'>'+ (ic?icon(ic,"sm"):"")+esc(text)+'</button>';
const pageButton=(text,p,ic="",cls="secondary")=>'<button class="btn '+cls+'" data-page="'+p+'">'+(ic?icon(ic,"sm"):"")+esc(text)+'</button>';
const badge=(text,cls="")=>'<span class="badge '+cls+'">'+esc(text)+'</span>';
const heading=(title,subtitle,extra="")=>'<div class="page-heading"><div><h1>'+esc(title)+'</h1><p>'+esc(subtitle)+'</p></div>'+extra+'</div>';
const pane=(body,cls="")=>'<div class="page '+cls+'">'+body+'</div>';
const btnPath=p=>b(p==="Python"?"Learn Python":"Learn cybersecurity","start-path","arrow","primary",'data-path="'+p+'"');
const sourceLinks=sources=>'<div class="source-links">'+sources.filter(s=>/^https:\/\/(?:docs\.python\.org|csrc\.nist\.gov|www\.nist\.gov|www\.cisa\.gov|owasp\.org|cheatsheetseries\.owasp\.org)\//.test(s)).map(s=>'<a href="'+esc(s)+'" target="_blank" rel="noopener noreferrer">'+icon("link","sm")+esc(s)+'</a>').join("")+'</div>';
async function api(path,data){
  const opts={headers:{"X-Aegis-Token":token}};
  if(data!==undefined){opts.method="POST";opts.headers["Content-Type"]="application/json";opts.body=JSON.stringify(data)}
  const r=await fetch("/api/"+path,opts);const j=await r.json();if(!r.ok)throw Error(j.error||"Local request failed");return j;
}
function toast(msg,error=false){const t=$("#toast");t.textContent=msg;t.className="toast show"+(error?" error":"");clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.className="toast",3200)}
function nav(){ $("#navigation").innerHTML=navGroups.map(([name,items])=>'<div class="nav-group">'+name+'</div>'+items.map(([p,label,i])=>'<button class="nav-item '+((page==="lesson"?"academy":page==="case"?"cases":page)===p?"active":"")+'" data-page="'+p+'" title="'+label+'"><span class="nav-icon">'+icon(i)+'</span><span>'+label+'</span></button>').join("")).join(""); $("#breadcrumb").innerHTML="Workspace <span>/</span> "+esc(page==="lesson"?"Academy":page==="case"?"Investigations":navNames[page]||"Overview")}
function modal(html){$("#modal-inner").innerHTML=html;if(!$("#modal").open)$("#modal").showModal()}
function closeModal(){if($("#modal").open)$("#modal").close()}
function ring(n,t){let p=Math.round(n*100/(t||1));return '<div class="ring"><svg viewBox="0 0 80 80"><circle cx="40" cy="40" r="33" fill="none" stroke="#324059" stroke-width="7"/><circle cx="40" cy="40" r="33" fill="none" stroke="#9ba7ff" stroke-width="7" stroke-linecap="round" stroke-dasharray="'+(p*2.073)+' 207.3" opacity="'+(p?1:0)+'"/></svg><strong>'+p+'%</strong></div>'}
function heroArt(){return '<svg class="hero-art" viewBox="0 0 310 280" aria-hidden="true"><defs><linearGradient id="shieldG" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#9096ff" stop-opacity=".8"/><stop offset="1" stop-color="#4a4caa" stop-opacity=".65"/></linearGradient></defs><circle cx="166" cy="140" r="104" fill="#7b83ec" opacity=".08"/><circle cx="166" cy="140" r="99" stroke="#929bff" stroke-opacity=".25" fill="none" stroke-dasharray="4 7"/><circle cx="166" cy="140" r="78" stroke="#a0a8ff" stroke-opacity=".22" fill="none"/><path d="M166 61 228 89v48c0 40-34 69-62 83-28-14-62-43-62-83V89Z" fill="url(#shieldG)" stroke="#b6c0ff" stroke-width="2.2"/><path d="M166 79 212 100v37c0 28-21 51-46 64-25-13-46-36-46-64v-37Z" fill="#3b4078" fill-opacity=".7" stroke="#c1c9ff" stroke-opacity=".25"/><path d="m141 140 18 19 34-37" fill="none" stroke="#e4ebff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/><g fill="#c4cdff"><circle cx="94" cy="72" r="3"/><circle cx="260" cy="148" r="3"/><circle cx="135" cy="244" r="3"/></g><g stroke="#8e9aff" stroke-opacity=".45" fill="none"><path d="M53 117h34m-17-17v34M249 87h18m-9-9v18M235 222h21m-10-10v20"/><path d="M52 193h33l16-16m132-108 13-17h25"/></g></svg>'}
function courseCard(path){let n=lessonCount(path),t=lessonsOf(path).length;return '<article class="card course-card"><div class="row spread"><div class="row"><span class="course-icon '+(path==="Python"?"python":"")+'">'+icon(path==="Python"?"code":"shield","lg")+'</span><div><h3>'+path+'</h3><span class="small">'+t+' guided lessons</span></div></div>'+badge(n===t?"Completed":"Beginner friendly",n===t?"green":"")+'</div><p>'+(path==="Python"?"Write your first program, build logic, and practise in the coding studio.":"Understand digital systems, safe accounts, networks, risks and defensive security.")+'</p><div><div class="progress-info"><span>'+n+' of '+t+' complete</span><span>'+Math.round(n/t*100)+'%</span></div>'+bar(n,t,path==="Python")+'</div><div class="row spread">'+b(n?"Continue course":"Start course","start-path","arrow","secondary",'data-path="'+path+'"')+b("Curriculum","course","chevron","text",'data-path="'+path+'"')+'</div></article>'}
const privacyCase="A public support ticket";
const noteDrafts=new Map();
const pythonTasks={"py-start":"hello","py-variables":"variables","py-conditions":"decisions",
 "py-lists":"lists","py-loops":"loops","py-dict":"dict","py-project":"count"};
const studioExamples=new Set(["py-start","py-variables","py-input","py-conditions","py-loops"]);
function openingCase(){
 return `<section class="hero case-intro">
 <svg aria-hidden="true" class="hero-art" viewBox="0 0 320 320" fill="none">
 <g transform="rotate(10 155 162)">
 <path d="M46 80h186v204H46z" fill="#2c6271" stroke="#369292" stroke-width="2"/>
 <rect x="64" y="48" width="184" height="216" rx="12" fill="#cff6de"/>
 <g stroke="#235163" stroke-width="9" stroke-linecap="round"><path d="M94 85h68M94 109h118M94 153h106M94 179h77M94 221h105"/></g>
 <path d="M83 140h137v25H83zM83 207h143v25H83z" fill="#ffb247" opacity=".84"/>
 </g><g class="loupe" stroke-linecap="round"><path d="M226 206l51 58" stroke="#ffb14c" stroke-width="22"/>
 <circle cx="191" cy="166" r="58" fill="#134759" fill-opacity=".82" stroke="#fff3c9" stroke-width="10"/>
 <text x="191" y="184" fill="#fff3c9" font-size="59" font-weight="bold" text-anchor="middle">?</text></g></svg>
 <div class="hero-content"><span class="badge">CASE 01 &nbsp; / &nbsp; PRIVACY</span>
 <h2>Would you post this?</h2><p>Jay’s calendar keeps freezing. Before he posts a bug report, can you spot what he should keep private?</p>
 <div class="hero-footer">${b("Review the ticket","open-case","case","primary",'data-id="'+privacyCase+'"')}${b("Start the course","start-path","learn","ghost",'data-path="Cybersecurity"')}</div>
 </div></section>`;
}
function home(){const path=state.path||"Cybersecurity",next=lessonBy(state.resume[path]),n=totalLessons(),cas=totalCases(),tasks=totalStudio();const featured=next||lessonBy(state.resume[path==="Python"?"Cybersecurity":"Python"]);const p=featured?.path||path;
  const intro=!state.onboarded&&!completed(privacyCase)&&!n;
  return pane(heading(intro?"Your first investigation":state.onboarded?"Welcome back to AEGIS":"Your journey starts here.","Build cybersecurity and Python skills at your own pace. No prior experience needed.",b("Choose learning path","choose-path","learn","ghost"))+
  '<div class="dashboard-grid">'+(intro?openingCase():'<section class="hero">'+heroArt()+'<div class="hero-content">'+badge(state.onboarded?"Your next lesson":"Recommended starting point","violet")+'<h2>'+esc(featured?featured.title:"Keep practising")+'</h2><p>'+esc(featured?(state.onboarded?"Continue your "+p+" journey with a guided explanation, example and knowledge check.":p==="Python"?"Take your first steps: learn to read and write simple programs.":"Explore how digital systems are protected and why security matters."):"Review the lessons you completed or explore a fictional investigation.")+'</p><div class="hero-footer">'+(featured?b(state.onboarded?"Continue learning":"Begin your journey","start-path","arrow","primary",'data-path="'+p+'"'):pageButton("Open investigations","cases","arrow","primary"))+'<small>Self-paced · offline lessons</small></div></div></section>')+
  '<section class="card journey"><div class="row spread"><h2>Your progress</h2>'+icon("progress","sm")+'</div><div class="ring-group">'+ring(n,catalog.lessons.length)+'<div><h3>'+n+' / '+catalog.lessons.length+' lessons</h3><p class="small">Across both learning paths</p></div></div><div class="stat-list"><div class="mini-stat"><strong>'+tasks+'</strong><small>Python challenges</small></div><div class="mini-stat"><strong>'+cas+'</strong><small>Practice cases</small></div></div>'+pageButton("View learning progress","progress","arrow","ghost")+'</section></div>'+
  '<div class="section-head"><div><h2>Learning paths</h2><p>Start with the basics. Explore the curriculum at any time.</p></div></div><div class="course-grid">'+courseCard("Cybersecurity")+courseCard("Python")+'</div>'+
  '<div class="section-head"><h2>Put knowledge into practice</h2></div><div class="tool-grid">'+[["studio","code","Python Studio","Write and check small programs."],["network","network","Network lab","Follow a simulated web request."],["cases","case","Investigations","Review fictional evidence."],["mentor","mentor","AI Mentor","Get help with a concept."]].map(([p,i,t,d])=>'<button class="card tool-card" data-page="'+p+'"><span class="tool-icon">'+icon(i)+'</span><span class="arrow-link">'+icon("up","sm")+'</span><h3>'+t+'</h3><p>'+d+'</p></button>').join("")+'</div>');
}
function choosePath(){modal('<div class="row spread"><h2>Choose your starting point</h2><button class="icon-button" data-action="close-modal" aria-label="Close">'+icon("close")+'</button></div><p>Both are designed for first-time learners. You can switch at any time.</p><div class="modal-options">'+["Cybersecurity","Python"].map(p=>'<button class="modal-option" data-action="start-path" data-path="'+p+'"><span class="course-icon '+(p==="Python"?"python":"")+'">'+icon(p==="Python"?"code":"shield")+'</span><div><strong>'+p+'</strong><small>'+(p==="Python"?"Start coding from zero":"Recommended: learn how digital protection works")+'</small></div>'+icon("chevron")+'</button>').join("")+'</div>')}
function academyPage(){const lessons=lessonsOf(coursePath),n=lessonCount(coursePath),next=state.resume[coursePath];let level="";const nodes=lessons.map((l,i)=>{let group=l.level!==level?'<div class="module-heading">'+esc(l.level)+'</div>':"";level=l.level;let done=completed("academy:"+l.id);return group+'<button class="lesson-node '+(done?"done":l.id===next?"next":"")+'" data-action="open-lesson" data-id="'+l.id+'"><span class="node-num">'+(done?icon("check","sm"):String(i+1).padStart(2,"0"))+'</span><div><div class="node-title">'+esc(l.title)+'</div><div class="node-meta">'+esc(l.guide.objective)+'</div></div><span class="node-action"><span class="action-label">'+(done?"Review":l.id===next?"Next lesson":"Open")+'</span>'+icon("chevron","sm")+'</span></button>'}).join("");
return pane(heading("Academy","A structured journey through the fundamentals, then applied learning.",'<div class="tabs">'+["Cybersecurity","Python"].map(p=>'<button class="'+(p===coursePath?"active":"")+'" data-action="course" data-path="'+p+'">'+p+'</button>').join("")+'</div>')+
'<section class="card course-banner"><span class="course-icon '+(coursePath==="Python"?"python":"")+'">'+icon(coursePath==="Python"?"code":"shield","lg")+'</span><div class="grow"><h2>'+coursePath+'</h2><p>'+n+' of '+lessons.length+' lessons completed</p>'+bar(n,lessons.length,coursePath==="Python")+'</div>'+b(n===lessons.length?"Review course":"Continue learning","start-path","arrow","primary",'data-path="'+coursePath+'"')+'</section><section class="roadmap">'+nodes+'</section>',"narrow")}
function lessonInteract(l){
 const g=l.guide; let title="Explore the concept",subtitle="Select an idea to see how it applies.",items=g.concepts.map(([a,b])=>[a,b]);
 if(l.id==="cy-start"){title="A day in the life of a defender";subtitle="Three things defenders do to keep systems safe.";items=[["Prevent","Restrict access and keep software supported so problems are less likely."],["Detect","Notice unusual events, such as a failed sign-in. Record the facts before assuming a cause."],["Recover","Use appropriate backups and restore service after an incident."]]}
 if(l.id==="cy-cia"){title="Protect the digital vault";subtitle="Choose one security principle to see what it protects.";items=[["Confidentiality","Only approved people can read the documents. Access controls and encryption help keep information private."],["Integrity","The documents must stay accurate. A trusted digest and controlled edits can help detect or prevent unexpected changes."],["Availability","Approved people can reach their documents when needed. Reliable systems and tested backups help."]]}
 if(l.id==="cy-identity"){title="Choose a role in the fictional school";subtitle="Authentication establishes identity; permissions determine the available actions.";items=[["Student","Can read personal assignments and grades. Cannot edit other students' grades."],["Teacher","Can update grades in their own class, consistent with their responsibilities."],["Librarian","Can manage library records but does not need grading permissions."]]}
 if(l.id==="cy-risk"){title="Understand a risk";subtitle="Use a fictional class project folder.";items=[["Asset","The presentation is valuable. Losing it may interrupt a class project."],["Threat","Accidental deletion could cause the presentation to be lost."],["Weakness","A lack of backups makes recovery harder. A tested, approved backup reduces the risk."]]}
 if(l.id==="cy-phish"){title="Read the fictional message carefully";subtitle="Check warning signs without interacting with suspicious content.";items=[["Sender","The sender name can look familiar while the address is unexpected. Verify independently."],["Request","A request for a private recovery code is a strong reason to pause."],["Urgency","Pressure to act immediately is another reason to check through a known official channel."]]}
 if(l.id==="cy-click"){title="Two different kinds of deception";subtitle="Compare defining features, not how the attacks are built.";items=[["Phishing","A deceptive communication or site impersonates a trusted party to lure an unsafe action."],["Clickjacking","A misleading interface results in an action different from the one intended."],["Defense","Verify incoming requests independently; application owners should review appropriate interface and frame protections."]]}
 if(l.id==="cy-network"){return '<section class="card interactive" id="explore"><div class="row spread"><div><h2>Follow a web request</h2><p>Explore the relationship between your device, DNS, a router and a server in a fictional simulation.</p></div>'+icon("network","lg")+'</div><div class="example-text">Your device  →  DNS lookup  →  protected connection  →  web server</div>'+pageButton("Open network simulator","network","network","primary")+'</section>'}
 if(l.path==="Python"){
   const task=pythonTasks[l.id], supported=studioExamples.has(l.id);
   const text=supported?"Predict the result of the worked example below. You can try it in the Studio console.":"Reading example · The worked example below uses features outside the beginner console. Predict its result, then check the walkthrough.";
   return '<section class="card interactive" id="explore"><h2>Practise the idea</h2><p>'+esc(text)+'</p>'+
     (task?b("Practise · "+studioBy(task).title,"studio-task","code","secondary",'data-id="'+task+'"'):b("See worked example","jump","arrow","secondary",'data-target="example"'))+'</section>';
 }
 const vault=l.id==="cy-cia"?'<svg class="diagram-vault" viewBox="0 0 360 180" aria-label="Three principles protect a digital vault"><path d="M180 24 62 150h236Z" fill="#727ce912" stroke="#94a8e2" stroke-opacity=".5" stroke-width="1.7"/><g><circle class="orb active" data-orb="0" cx="180" cy="29" r="22" fill="#6b72d6" stroke="#b3beff"/><text x="180" y="35" fill="#fff" text-anchor="middle" font-size="17" font-weight="bold">C</text><circle class="orb" data-orb="1" cx="62" cy="150" r="22" fill="#237d9f" stroke="#a5e7ff"/><text x="62" y="156" fill="#fff" text-anchor="middle" font-size="17" font-weight="bold">I</text><circle class="orb" data-orb="2" cx="298" cy="150" r="22" fill="#258f78" stroke="#b0f2d9"/><text x="298" y="156" fill="#fff" text-anchor="middle" font-size="17" font-weight="bold">A</text></g><rect x="147" y="80" width="66" height="54" rx="10" fill="#263b56" stroke="#b7c7f5"/><rect x="154" y="87" width="52" height="40" rx="6" fill="#172a42" stroke="#687ca5"/><circle cx="180" cy="107" r="12" fill="#344b6d" stroke="#c2d3f6"/><path d="M180 98v18m-9-9h18" stroke="#c2d3f6" stroke-width="2"/></svg>':'';
 return '<section class="card interactive" id="explore"><div class="row spread"><div><h2>'+esc(title)+'</h2><p>'+esc(subtitle)+'</p></div>'+icon("light","lg")+'</div>'+vault+'<div class="interactive-tabs" role="group" aria-label="Explore concepts">'+items.map(([t,d],i)=>'<button class="choice-chip '+(i===0?"active":"")+'" data-action="interactive" data-index="'+i+'" data-title="'+esc(t)+'" data-body="'+esc(d)+'" aria-pressed="'+(i===0)+'">'+esc(t)+'</button>').join("")+'</div><div class="interaction-body" id="interaction-body" aria-live="polite"><h3>'+esc(items[0][0])+'</h3><p>'+esc(items[0][1])+'</p></div></section>';
}
function quizBox(kind,id,question,options){
 return '<section class="card" id="knowledge"><div class="row spread"><h2>Knowledge check</h2>'+((kind==="lesson"?completed("academy:"+id):completed(id))?badge("Previously passed","green"):"")+'</div><p>'+esc(question)+'</p><div class="quiz-options">'+options.map((o,i)=>'<button class="option" data-action="answer" data-kind="'+kind+'" data-id="'+esc(id)+'" data-choice="'+i+'"><span class="letter">'+String.fromCharCode(65+i)+'</span><span>'+esc(o)+'</span></button>').join("")+'</div><div id="quiz-feedback" aria-live="polite"></div></section>';
}
function noteText(id){if(noteDrafts.has(id))return noteDrafts.get(id);return state.notes.find(n=>n.id===id)?.text||""}
function lessonPage(){let l=lessonBy(lessonId);if(!l)return academyPage();let g=l.guide,ls=lessonsOf(l.path),idx=ls.indexOf(l),next=ls[idx+1],done=completed("academy:"+l.id);
 return pane('<div class="row spread" style="margin-bottom:16px">'+b("Back to curriculum","course","back","ghost",'data-path="'+l.path+'"')+badge(l.level+" · "+(idx+1)+" of "+ls.length,"violet")+'</div>'+heading(l.title,g.objective,done?badge("Completed","green"):badge("In progress","sky"))+
 '<div class="lesson-layout"><article class="lesson-article"><section class="card" id="learn"><div class="row spread"><h2>Understand the concept</h2>'+icon("book")+'</div>'+g.concepts.map(([t,d])=>'<div class="concept"><h3>'+esc(t)+'</h3><p>'+esc(d)+'</p></div>').join("")+'</section>'+lessonInteract(l)+
 '<section class="card" id="example"><div class="row spread"><h2>Worked example</h2>'+icon("light")+'</div><p>Follow the example before testing your understanding.</p><div class="'+(l.path==="Python"?"example-code":"example-text")+'">'+esc(g.example)+'</div><p class="walkthrough">'+esc(g.walkthrough)+'</p><details class="disclosure"><summary>'+esc(g.reflection)+'</summary><p>'+esc(g.takeaway)+'</p></details></section>'+
 '<section class="card pad-sm"><h3>Apply what you learned</h3><div class="'+(l.path==="Python"?"example-code":"example-text")+'">'+esc(l.example)+'</div></section>'+quizBox("lesson",l.id,l.question,l.options)+
 '<div class="lesson-nav-bottom">'+b("Back to course","course","back","ghost",'data-path="'+l.path+'"')+'<button id="next-lesson" class="btn primary" data-action="'+(next?"open-lesson":"course")+'" '+(next?'data-id="'+next.id+'"':'data-path="'+l.path+'"')+(done?"":" disabled")+'> '+esc(next?"Continue to next lesson":"Back to curriculum")+' '+icon("arrow","sm")+'</button></div></article>'+
 '<aside class="lesson-aside"><section class="card"><h3>Lesson roadmap</h3>'+[["learn","book","Understand"],["explore","light","Explore"],["example","terminal","Worked example"],["knowledge","check","Knowledge check"]].map(([id,i,t])=>'<button class="outline-item" data-action="jump" data-target="'+id+'">'+icon(i,"sm")+t+'</button>').join("")+'<div style="margin-top:12px">'+bar(lessonCount(l.path),ls.length,l.path==="Python")+'<p class="small" style="margin-top:6px">'+lessonCount(l.path)+' of '+ls.length+' lessons passed</p></div></section>'+
 '<section class="card"><h3>Need a little help?</h3><p class="small">Ask the mentor about this lesson. The lesson context is included.</p><div style="margin-top:10px">'+b("Ask AI Mentor","ask-lesson","mentor","primary",'data-id="'+l.id+'"')+'</div></section>'+
 '<section class="card"><h3>Personal notes</h3><textarea id="lesson-note" aria-label="Lesson notes" maxlength="6000" placeholder="What did you learn?">'+esc(noteText("academy:"+l.id))+'</textarea><div class="note-actions">'+b("Save note","save-note","check","secondary",'data-id="academy:'+l.id+'" data-input="lesson-note"')+'</div></section>'+
 '<section class="card"><h3>Further reading</h3>'+sourceLinks([l.source])+'</section></aside></div>');
}
async function openLesson(id){const l=lessonBy(id);if(!l)throw Error("Lesson not found.");state=await api("resume",{id});coursePath=l.path;lessonId=id;go("lesson")}
async function startPath(path){closeModal();state=await api("preferences",{path});coursePath=path;const id=state.resume[path];if(id)await openLesson(id);else go("academy")}
async function answer(el){
 if(quizBusy||el.disabled)return;quizBusy=true;const group=el.closest(".quiz-options"),opts=$$(".option",group),quiz=el.closest("#knowledge"),epoch=renderEpoch;opts.forEach(x=>x.disabled=true);
 try{const r=await api("answer",{id:el.dataset.id,kind:el.dataset.kind,choice:Number(el.dataset.choice),marks:$$(".evidence-row").flatMap((row,i)=>row.classList.contains("marked")?[i]:[])});state=r.state;
 if(!quiz.isConnected||epoch!==renderEpoch)return;
 opts.forEach(x=>x.classList.remove("wrong","correct"));
 el.classList.add(r.correct?"correct":"wrong");const feedback=$("#quiz-feedback",quiz);feedback.innerHTML='<div class="feedback '+(r.correct?"success":"")+'"><strong>'+ (r.correct?"Correct — progress saved!":"Try again")+'</strong>'+esc(r.feedback)+'</div>';
 if(r.correct){
   feedback.insertAdjacentHTML("beforeend",Journey.backLink((el.dataset.kind==="lesson"?"academy:":"")+el.dataset.id));
   if(el.dataset.kind==="lesson"){
     const l=lessonBy(el.dataset.id), count=lessonCount(l.path), total=lessonsOf(l.path).length;
     $(".page-heading .badge").outerHTML=badge("Completed","green");
     $(".lesson-aside .progress + p").textContent=count+" of "+total+" lessons passed";
     $(".lesson-aside .progress").outerHTML=bar(count,total,l.path==="Python");
   }
   if(el.dataset.id===privacyCase)$$(".evidence-row").forEach(x=>x.disabled=true);
   if($("#next-lesson"))$("#next-lesson").disabled=false;if($("#case-return"))$("#case-return").hidden=false;}
 else opts.forEach(x=>x.disabled=false);
 }catch(e){opts.forEach(x=>x.disabled=false);toast(e.message,true)}finally{quizBusy=false}
}
function interact(el){const group=el.closest(".interactive");$$(".choice-chip",group).forEach(x=>{x.classList.toggle("active",x===el);x.setAttribute("aria-pressed",String(x===el))});$$(".orb",group).forEach(x=>x.classList.toggle("active",x.dataset.orb===el.dataset.index));$("#interaction-body",group).innerHTML='<h3>'+esc(el.dataset.title)+'</h3><p>'+esc(el.dataset.body)+'</p>'}
function casePage(){const categories=["All","Unfinished","Completed","Foundations","Investigations"];
 const filtered=catalog.cases.filter(c=>caseFilter==="All"||caseFilter==="Unfinished"&&!completed(c.id)||caseFilter==="Completed"&&completed(c.id)||caseFilter==="Foundations"&&!c.evidence||caseFilter==="Investigations"&&c.evidence);
 return pane(heading("Investigations","Apply defensive reasoning in fictional situations. Read evidence, separate facts from guesses, and choose the safest response.")+
 '<div class="card row spread wrap"><div><h3>'+totalCases()+' of '+catalog.cases.length+' activities passed</h3><p class="small">All evidence is synthetic; no live targets or tools.</p></div><div class="grow" style="min-width:130px;max-width:260px">'+bar(totalCases(),catalog.cases.length,true)+'</div></div><div class="section-head"><div class="tabs">'+categories.map(c=>'<button class="'+(caseFilter===c?"active":"")+'" data-action="case-filter" data-filter="'+c+'">'+c+'</button>').join("")+'</div></div>'+
 '<div class="case-grid">'+(filtered.length?filtered.map(c=>'<article class="card case-card"><div class="row spread">'+badge(c.area,"violet")+(completed(c.id)?badge("Passed","green"):badge("Ready"))+'</div><h3>'+esc(c.title)+'</h3><p>'+esc(c.body).slice(0,230)+'</p>'+b(completed(c.id)?"Review activity":"Start activity","open-case","arrow","secondary",'data-id="'+esc(c.id)+'"')+'</article>').join(""):'<div class="card empty">'+icon("case","lg")+'<h3>No activities in this filter</h3><p>Try All to view every case, or complete a new activity.</p>'+b("Show all","case-filter","","secondary",'data-filter="All"')+'</div>')+'</div>');
}
function investigation(){const c=caseBy(caseId);if(!c)return casePage();return pane('<div style="margin-bottom:15px">'+b("Back to investigations","open-cases","back","ghost")+'</div>'+heading(c.title,c.id===privacyCase?"Jay wants to post this fictional bug report. Help him protect his privacy.":c.body,badge(c.area,"violet"))+
 '<div class="case-body"><section class="card"><h2>'+(c.evidence?"Evidence board":"Review the concept")+'</h2><p class="small" style="margin-top:6px">'+(c.id===privacyCase?"1. Mark each line Jay should remove. Then choose what he can share.":c.evidence?"Select lines to highlight observations that matter. These are fictional records.":"Use the concept from the Academy to reason through the question.")+'</p>'+
 (c.evidence?'<div class="evidence">'+c.evidence.split("\n").map(line=>'<button class="evidence-row" data-action="mark" aria-pressed="false">'+esc(line)+'</button>').join("")+'</div>':'<div class="example-text">'+esc(c.body)+'</div>')+
 (c.hint?'<details class="disclosure"><summary>Need a hint?</summary><p>'+esc(c.hint)+'</p></details>':'')+'<h3 style="margin:18px 0 8px">Investigation notes</h3><textarea id="case-note" aria-label="Investigation notes" maxlength="6000" placeholder="Record facts and uncertainties…">'+esc(noteText(c.id))+'</textarea><div class="note-actions">'+b("Save note","save-note","check","secondary",'data-id="'+esc(c.id)+'" data-input="case-note"')+'</div></section><div>'+quizBox("case",c.id,c.id===privacyCase?"2. "+c.question:c.question,c.options)+'<div style="margin-top:13px" id="case-return" '+(completed(c.id)?"":"hidden")+'>'+(c.id===privacyCase?b("Next case · The shared folder","open-case","arrow","primary",'data-id="The shared folder"'):b("Explore another case","open-cases","arrow","primary"))+'</div></div></div>');
}
function studioPage(){const c=studioBy(studioId)||catalog.studio[0];return pane(heading("Python Studio","Write small programs, predict their behavior, and check the output in a bounded beginner console.",badge(totalStudio()+" / "+catalog.studio.length+" challenges","green"))+
 '<div class="studio-shell"><div class="card pad-sm studio-list"><h3 style="padding:4px 7px">Challenges</h3>'+catalog.studio.map((s,i)=>'<button class="'+(s.id===studioId?"active":"")+'" data-action="studio-task" data-id="'+s.id+'"><span class="node-num">'+(completed("studio:"+s.id)?icon("check","sm"):i+1)+'</span><span>'+esc(s.title)+'</span></button>').join("")+'</div><div class="studio-main">'+
 '<section class="card studio-task">'+badge(c.level,"violet")+'<h2>'+esc(c.title)+'</h2><p>'+esc(c.objective)+'</p><div class="example-text">'+esc(c.task)+'</div><details class="disclosure"><summary>Show a hint</summary><p>'+esc(c.hint)+'</p></details></section>'+
 '<section class="editor-panel"><div class="editor-bar"><span class="row">'+icon("code","sm")+' main.py</span><span class="small" id="draft-status">Loading saved draft…</span></div><div class="editor-wrap"><div class="line-numbers" id="line-numbers" aria-hidden="true">1</div><textarea id="editor" aria-label="Python exercise editor" class="editor" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off" maxlength="6000">'+esc(c.starter)+'</textarea></div>'+
 '<div class="editor-actions"><div class="row wrap">'+b("Reset example","reset-code","refresh","ghost")+b("Save draft","save-code","check","secondary")+'</div><div class="row wrap">'+b("Run","run-code","play","secondary")+b("Check answer","check-code","check","primary")+'</div></div></section>'+
 '<section class="card"><div class="console-label">'+icon("terminal","sm")+' Output</div><div class="output-pane" id="output" role="status">Run your code to see the result.</div><div id="studio-feedback" aria-live="polite"></div><p class="small" style="margin-top:9px">Learning subset only: small expressions, variables, lists, dictionaries, if, for and selected functions. No imports, OS commands, files or network access. Ctrl + Enter runs your code.</p></section></div></div>');
}
function lines(){let e=$("#editor"),l=$("#line-numbers");if(e&&l){l.textContent=Array.from({length:e.value.split("\n").length},(_,i)=>i+1).join("\n");l.scrollTop=e.scrollTop}}
function saveDraft(quiet=false){const e=$("#editor");if(!e||(!e.dataset.loaded&&!e.dataset.touched))return Promise.resolve();clearTimeout(draftTimer);draftTimer=null;let id=studioId,code=e.value;return api("draft/save",{id,code}).then(()=>{if($("#draft-status")&&id===studioId)$("#draft-status").textContent="Draft saved";if(!quiet)toast("Draft saved locally.")}).catch(e=>toast(e.message,true))}
function enterStudio(){const epoch=renderEpoch,id=studioId;api("draft?id="+encodeURIComponent(id)).then(r=>{if(page==="studio"&&id===studioId&&epoch===renderEpoch&&$("#editor")&&!$("#editor").dataset.touched){$("#editor").value=r.code;$("#editor").dataset.loaded="1";lines();$("#draft-status").textContent="Draft saved"}}).catch(e=>toast(e.message,true));lines()}
async function runStudio(check){const e=$("#editor");if(!e)return;let code=e.value,id=studioId;clearTimeout(draftTimer);draftTimer=null;
 const op=$("#output"),fb=$("#studio-feedback");op.className="output-pane";op.textContent="Evaluating…";fb.innerHTML="";
 const controls=$$('[data-action="run-code"],[data-action="check-code"]');controls.forEach(b=>b.disabled=true);
 try{const r=await api("studio",{id,code,check});if(r.state)state=r.state;if(page!=="studio"||studioId!==id)return;
 op.className="output-pane"+(r.ok?"":" error");op.textContent=(r.output||"")+(r.error?(r.output?"\n":"")+r.error:"")||"(No output)";
 if(check)fb.innerHTML='<div class="feedback '+(r.passed?"success":"")+'"><strong>'+ (r.passed?"Challenge passed!":"Not quite yet")+'</strong>'+esc(r.passed?"Your output matches the exercise. Progress saved.":"Review the task and hint, then edit and try again.")+'</div>';
 if(check&&r.passed)fb.insertAdjacentHTML("beforeend",Journey.backLink("studio:"+id));
 if(check&&r.state){
   $(".page-heading .badge").outerHTML=badge(totalStudio()+" / "+catalog.studio.length+" challenges","green");
   if(r.passed)$(".studio-list .active .node-num").innerHTML=icon("check","sm");
 }
 if($("#draft-status"))$("#draft-status").textContent="Draft saved";
 }catch(err){op.textContent=err.message;op.className="output-pane error"}finally{controls.forEach(b=>b.disabled=false)}
}
const lab=[
 ["Start at your device","You type a familiar school site name. The browser needs to find the appropriate server before asking for content."],
 ["Look up a name","DNS helps translate a human-readable name to an address. This lookup does not decide whether a website is trustworthy."],
 ["Send the request","Network devices forward data toward the destination. In this diagram, the router represents a simplified forwarding path."],
 ["Protected connection","For HTTPS, the browser and server establish an encrypted connection and authenticate the server's identity through certificates. This protects data in transit."],
 ["Receive the response","The server returns the requested content. Your browser displays it, and you still need to evaluate whether the content is trustworthy."]
];
function networkPage(){return pane(heading("Network Lab","A hands-on visual journey through a fictional web request. No network traffic is sent and no real devices are inspected.",badge("Simulation","sky"))+
 '<div class="network-grid"><section class="card network-board"><h2>How a website loads</h2><p class="small">Follow the highlighted packet through a simplified model.</p><svg viewBox="0 0 560 340" aria-label="Simulated device, DNS, router and server network layout"><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0 0 6 3 0 6" fill="none" stroke="#92b3e9" stroke-width="1.5"/></marker></defs>'+
 '<path class="link" id="link-dns" d="M105 171 250 65" fill="none" marker-end="url(#arrow)"/><path class="link" id="link-router" d="M105 171H281" marker-end="url(#arrow)"/><path class="link" id="link-server" d="M281 171H460" marker-end="url(#arrow)"/><path class="link" id="link-back" d="M460 204 Q295 295 105 204" fill="none" marker-end="url(#arrow)"/>'+
 '<g><rect class="node" id="node-device" x="40" y="126" width="130" height="90" rx="14"/><rect x="78" y="144" width="54" height="32" rx="4" fill="none" stroke="#b5cbf2" stroke-width="2"/><path d="M70 181h70" stroke="#b5cbf2" stroke-width="2"/><text x="105" y="200" text-anchor="middle">Your device</text></g>'+
 '<g><rect class="node" id="node-dns" x="218" y="18" width="130" height="83" rx="14"/><circle cx="283" cy="49" r="17" stroke="#b5cbf2" fill="none"/><path d="M266 49h34m-17-17q16 17 0 34-16-17 0-34" stroke="#b5cbf2" fill="none"/><text x="283" y="85" text-anchor="middle">DNS</text></g>'+
 '<g><rect class="node" id="node-router" x="217" y="126" width="132" height="90" rx="14"/><rect x="252" y="157" width="61" height="18" rx="4" fill="none" stroke="#b5cbf2" stroke-width="2"/><path d="M260 158v-12m44 12v-12" stroke="#b5cbf2" stroke-width="2"/><circle cx="263" cy="166" r="2" fill="#8ce8cb"/><text x="283" y="200" text-anchor="middle">Router</text></g>'+
 '<g><rect class="node" id="node-server" x="395" y="126" width="130" height="90" rx="14"/><rect x="435" y="142" width="50" height="15" rx="3" fill="none" stroke="#b5cbf2" stroke-width="2"/><rect x="435" y="162" width="50" height="15" rx="3" fill="none" stroke="#b5cbf2" stroke-width="2"/><circle cx="445" cy="149" r="2" fill="#8ce8cb"/><circle cx="445" cy="169" r="2" fill="#8ce8cb"/><text x="460" y="200" text-anchor="middle">Web server</text></g><circle class="packet" id="packet" cx="0" cy="0" r="7" style="transform:translate(105px,120px)"/><text x="280" y="320" text-anchor="middle" fill="#9fb2d1">Simplified illustration · not a network trace</text></svg><div class="row spread"><span class="small">Step <span id="lab-number">1</span> of 5</span>'+b("Reset journey","lab-reset","refresh","ghost")+'</div></section>'+
 '<section class="card"><h2>Request journey</h2><div class="lab-steps">'+lab.map(([t],i)=>'<div class="lab-step" data-lab-index="'+i+'"><i>'+(i+1)+'</i>'+t+'</div>').join("")+'</div><div class="interaction-body" id="lab-detail"></div><div style="margin-top:15px" class="row wrap">'+b("Next step","lab-next","arrow","primary",'id="lab-next"')+'</div><div id="lab-result" aria-live="polite"></div></section></div><section class="card" style="margin-top:18px"><div class="row"><span class="course-icon">'+icon("shield")+'</span><div><h3>Key idea: secure transport is not trust in content</h3><p>A protected HTTPS connection does not make every claim on a website true. Always evaluate requests and verify unfamiliar claims.</p></div></div></section>');
}
function updateLab(){if(!$("#lab-detail"))return;let [t,d]=lab[labStep];$("#lab-detail").innerHTML='<h3>'+esc(t)+'</h3><p>'+esc(d)+'</p>';$("#lab-number").textContent=labStep+1;$$(".lab-step").forEach((x,i)=>{x.classList.toggle("active",i===labStep);x.classList.toggle("complete",i<labStep)});$$(".network-board .node,.network-board .link").forEach(x=>x.classList.remove("active"));let nodes=["device","dns","router","server","device"],links=[null,"dns","router","server","back"],pos=[[105,120],[283,110],[283,120],[460,120],[105,226]];$("#node-"+nodes[labStep]).classList.add("active");if(links[labStep])$("#link-"+links[labStep]).classList.add("active");$("#packet").style.transform="translate("+pos[labStep][0]+"px,"+pos[labStep][1]+"px)";$("#lab-next").innerHTML=(labStep===lab.length-1?"Complete lab":"Next step")+icon("arrow","sm")}
async function nextLab(){if(labStep<lab.length-1){labStep++;updateLab()}else{state=await api("lab",{id:"network-journey",completed:true});$("#lab-result").innerHTML='<div class="feedback success"><strong>Lab complete!</strong>Your progress is saved. You can revisit the simulation anytime.</div>';$("#lab-result").insertAdjacentHTML("beforeend",Journey.backLink("lab:network-journey"));$("#lab-next").disabled=true}}
function libraryPage(){return pane(heading("Reference Library","Read curated explanations and follow original reference links. These are learning resources, not live search results.")+'<div class="row" style="margin-bottom:15px"><input class="input" id="library-search" aria-label="Search library" placeholder="Find a concept, e.g. phishing or Python…"></div><div class="reference-grid" id="reference-grid">'+refCards("")+'</div>')}
function refCards(q){let refs=catalog.references.filter(r=>(r.title+" "+r.body).toLowerCase().includes(q.toLowerCase()));let ls=catalog.lessons.filter(l=>(l.title+" "+l.body).toLowerCase().includes(q.toLowerCase()));return refs.map(r=>'<article class="card reference-card">'+badge("Curated reference","violet")+'<h3>'+esc(r.title)+'</h3><p>'+esc(r.body)+'</p>'+sourceLinks(r.sources)+'</article>').join("")+ls.map(l=>'<article class="card reference-card">'+badge(l.path,"sky")+'<h3>'+esc(l.title)+'</h3><p>'+esc(l.body)+'</p>'+sourceLinks([l.source])+b("Read full lesson","open-lesson","arrow","text",'data-id="'+l.id+'"')+'</article>').join("")+(refs.length+ls.length===0?'<div class="empty card">No matching concepts. Try a different term.</div>':"")}
function noteTitle(id){if(id==="personal")return "Personal notebook";if(id.startsWith("academy:"))return lessonBy(id.slice(8))?.title||id;return id}
function notebookPage(){const notes=[{id:"personal",text:noteText("personal")},...state.notes.filter(n=>n.id!=="personal")];if(!notes.some(n=>n.id===noteId))noteId="personal";return pane(heading("Notebook","Save reflections, important concepts and questions. Notes remain in your local workspace.")+
 '<div class="notebook-grid"><section class="card pad-sm"><h3>Saved notes</h3><p class="small" style="margin:6px 0 10px">Notes from lessons and activities appear here.</p><div class="note-list">'+notes.map(n=>'<button class="'+(n.id===noteId?"active":"")+'" data-action="choose-note" data-id="'+esc(n.id)+'">'+icon("note","sm")+' '+esc(noteTitle(n.id))+'</button>').join("")+'</div></section><section class="card notebook-content"><div class="row spread"><h2>'+esc(noteTitle(noteId))+'</h2>'+badge("Local only")+'</div><p class="small" style="margin:7px 0 12px">Write in your own words. Click Save when finished.</p><textarea id="notebook-text" maxlength="6000" aria-label="Personal notes" placeholder="What would you like to remember?">'+esc(noteText(noteId))+'</textarea><div class="note-actions">'+b("Save note","save-note","check","primary",'data-id="'+esc(noteId)+'" data-input="notebook-text"')+'</div></section></div>')}
function progressPage(){let n=totalLessons(),c=totalCases(),p=totalStudio();return pane(heading("My Progress","A clear record of what you have learned and practised. Progress is based on completed activities, not time spent in the app.")+
 Journey.stats()+'<div class="metric-grid">'+[["learn",n,catalog.lessons.length,"Lessons passed"],["code",p,catalog.studio.length,"Python challenges"],["case",c,catalog.cases.length,"Practice activities"]].map(([i,k,t,d])=>'<div class="card metric-card">'+icon(i,"lg")+'<strong>'+k+' <span style="font-size:1rem;color:var(--dim)">/ '+t+'</span></strong><p>'+d+'</p>'+bar(k,t)+'</div>').join("")+'</div><div class="section-head"><h2>Your courses</h2></div><div class="course-grid">'+courseCard("Cybersecurity")+courseCard("Python")+'</div><div class="section-head"><h2>Hands-on practice</h2></div><section class="card row spread wrap"><div><h3>Network request simulation</h3><p class="small">'+(completed("lab:network-journey")?"Completed":"Not yet completed")+'</p></div>'+pageButton("Open network lab","network","arrow","secondary")+'</section><div class="section-head"><h2>Next steps</h2></div><section class="card"><p>Revisit an unfinished topic or try a practical exercise. Take breaks when you need them; all learning progress remains saved locally.</p><div style="margin-top:12px">'+b("Continue recommended lesson","start-path","arrow","primary",'data-path="'+state.path+'"')+'</div></section>')}
function modelOptions(){return '<option value="">'+(models.length?"Choose a local model":"No local model selected")+'</option>'+models.map(m=>'<option value="'+esc(m)+'" '+(m===selectedModel?"selected":"")+'>'+esc(m)+'</option>').join("")}
function chatPage(){return pane(heading("AI Mentor","Ask a question, get a worked explanation, or review a concept. Local AI responses can be inaccurate.")+
 '<div class="chat-layout"><section class="card pad-sm chat-rail"><div class="row spread"><h3>Conversations</h3></div><button class="btn primary" style="margin-top:13px" data-action="new-chat" '+(chatBusy?"disabled":"")+'>'+icon("plus","sm")+' New chat</button><button class="btn secondary" style="margin-top:8px" data-action="setup">Local AI setup</button><div class="chat-list" id="chat-list">'+chatList()+'</div></section>'+
 '<section class="card chat-main"><header class="chat-head"><div class="mentor-id"><span class="mentor-avatar">'+icon("mentor","lg")+'</span><div><h3>AEGIS Mentor</h3><p class="small">'+(contextLesson?"Context: "+esc(lessonBy(contextLesson)?.title||"lesson"):"Local learning assistant")+'</p></div></div><div class="row wrap"><select id="mentor-mode" aria-label="Tutor mode" '+(chatBusy?"disabled":"")+'>'+["Security coach","Python tutor","Learning"].map(m=>'<option '+(m===mode?"selected":"")+'>'+m+'</option>').join("")+'</select><select id="model-select" aria-label="Local AI model" '+(chatBusy?"disabled":"")+'>'+modelOptions()+'</select><button class="icon-button" data-action="model-status" title="Local AI setup" aria-label="Local AI setup">'+icon("refresh","sm")+'</button>'+(chatId?'<button class="icon-button" title="Delete conversation" aria-label="Delete conversation" data-action="delete-chat" '+(chatBusy?"disabled":"")+'>'+icon("trash","sm")+'</button>':"")+'</div></header>'+
 (lessonReturn?'<div class="mentor-return">'+b("Return to lesson","return-lesson","back","secondary")+'</div>':'')+'<div class="chat-messages" id="chat-messages">'+renderMessages()+'</div><div class="chat-compose"><form id="chat-form" class="composer"><textarea id="chat-input" aria-label="Message to AI Mentor" placeholder="Ask a learning question…" maxlength="4000" rows="2">'+esc(chatDraft)+'</textarea><button id="chat-send" type="submit" class="btn primary">'+icon(chatBusy?"close":"send","sm")+' '+(chatBusy?"Stop":"Send")+'</button></form><p class="chat-note">Curated reference questions work offline. Other replies require a downloaded local Ollama model. Chats are saved on this device. Leave out passwords and private records.</p></div></section></div>');
}
function chatList(){return state.conversations.length?state.conversations.map(c=>'<button data-action="load-chat" data-id="'+c.id+'" class="'+(c.id===chatId?"active":"")+'" '+(chatBusy?"disabled":"")+'>'+icon("chat","sm")+'<span>'+esc(c.title)+'</span></button>').join(""):'<p class="small" style="padding:7px">Your saved conversations will appear here.</p>'}
function formatReply(text){
 const inline=t=>esc(t).replace(/\*\*([^*\n]+)\*\*/g,"<strong>$1</strong>").replace(/`([^`\n]+)`/g,"<code>$1</code>");
 return String(text).split("```").map((part,i)=>{
 if(i%2){let code=part.replace(/^[a-zA-Z0-9_+-]+\r?\n/,"");return '<div class="reply-code"><button class="btn ghost" data-action="copy-code">Copy code</button><pre>'+esc(code)+'</pre></div>'}
 return part.split(/\r?\n\s*\r?\n/).filter(x=>x.trim()).map(block=>'<div class="reply-paragraph">'+block.split(/\r?\n/).map(line=>{let h=line.match(/^#{1,6}\s+(.+)$/);return h?'<div class="reply-heading">'+inline(h[1])+'</div>':inline(line)}).join("\n")+'</div>').join("");
 }).join("");
}
function messageHTML(m,i){return '<div class="chat-message '+(m.role==="user"?"user":"assistant")+'" data-message-index="'+i+'"><span class="avatar">'+icon(m.role==="user"?"user":"mentor","sm")+'</span><div class="bubble">'+(m.role==="user"?'<div class="message-text">'+esc(m.content)+'</div>':formatReply(m.content||""))+(m.pending?'<div class="reply-wait" role="status"><span class="chat-spinner"></span> '+(m.content?'Writing response…':'Preparing local model or reference…')+'</div>':"")+(m.role==="assistant"&&!m.pending&&Number.isInteger(m.message_id)?'<div class="reply-actions">'+b((state.reports||[]).some(x=>x.message_id===m.message_id)?"Feedback saved":"Flag answer","report-answer","","text",'data-mid="'+m.message_id+'"')+'</div>':"")+'</div></div>'}
function renderMessages(){return messages.length?messages.map(messageHTML).join(""):'<div class="chat-welcome"><span class="mentor-avatar">'+icon("mentor","lg")+'</span><h2>What would you like to understand?</h2><p>Ask for a simpler explanation, a worked example, or an overview of a defensive security topic.</p><div class="suggestions">'+["Phishing vs clickjacking","The CIA triad","Your first Python program"].map(t=>'<button class="choice-chip" data-action="suggest" data-text="'+esc(t)+'">'+esc(t)+'</button>').join("")+'</div></div>'}
function refreshChatDOM(){const box=$("#chat-messages");if(box){box.innerHTML=renderMessages();box.scrollTop=box.scrollHeight}const list=$("#chat-list");if(list)list.innerHTML=chatList();let send=$("#chat-send");if(send)send.innerHTML=icon(chatBusy?"close":"send","sm")+" "+(chatBusy?"Stop":"Send");$$('#model-select,#mentor-mode,[data-action="new-chat"],[data-action="delete-chat"]').forEach(x=>x.disabled=chatBusy)}
function updateLast(){let box=$("#chat-messages"),idx=messages.length-1;if(!box||idx<0)return;let old=$('[data-message-index="'+idx+'"]',box),near=box.scrollHeight-box.clientHeight-box.scrollTop<100;if(old)old.outerHTML=messageHTML(messages[idx],idx);else box.innerHTML=renderMessages();if(near)box.scrollTop=box.scrollHeight}
async function refreshModels(showToast=false){
 try{const r=await api("models");models=r.models||[];modelService=!!r.online;modelOnline=modelService&&models.length>0;modelMessage=r.message||"";
 if(!models.includes(selectedModel))selectedModel=models.includes(state?.model)?state.model:models[0]||"";
 }catch(e){models=[];modelOnline=false;modelService=false;modelMessage=e.message}
 modelChecked=true;$("#model-light").classList.toggle("online",modelOnline);$("#model-status").textContent=modelOnline?"Local AI ready":"Offline learning";
 if($("#model-select"))$("#model-select").innerHTML=modelOptions();
 if(showToast)toast(modelOnline?"Local models refreshed.":modelService?"Ollama is running; no local model installed.":"Offline learning is available.");
}
function setupModal(){
 modal('<div class="row spread"><h2>Local AI setup</h2>'+b("Close","close-modal","close","ghost")+'</div><p>AEGIS lessons, practice and curated references work offline. The AI mentor needs a downloaded Ollama model.</p><div class="setup-status"><span class="status-light '+(modelOnline?"online":"")+'"></span><div><strong>'+(!modelChecked?"Checking connection":modelOnline?"Local AI ready":modelService?"Ollama connected; no local models":"Ollama not connected")+'</strong><p class="small">'+esc(modelOnline?"Choose a model below.":modelMessage||"You can continue learning offline.")+'</p></div></div><ol class="setup-steps"><li>Install Ollama from <a href="https://ollama.com/download/windows" target="_blank" rel="noopener noreferrer">its official Windows download page</a>, if needed.</li><li>Open Ollama and choose a downloadable local chat model suitable for your computer. No model is downloaded by AEGIS.</li><li>Refresh the connection and select an installed model.</li></ol><label for="setup-model">Preferred local model</label><select id="setup-model" class="input" '+(modelOnline?"":"disabled")+'>'+modelOptions()+'</select><div class="row wrap" style="margin-top:16px">'+b("Refresh connection","setup-refresh","refresh","secondary")+b("Preload model","warm-model","mentor","secondary",modelOnline&&selectedModel?"":"disabled")+b("Save model","setup-save","check","primary",modelOnline&&selectedModel?"":"disabled")+b("Not now","close-modal","","ghost")+'</div>');
}
function settingsModal(){
 modal('<div class="row spread"><h2>Workspace settings</h2>'+b("Close","close-modal","close","ghost")+'</div><p>AEGIS '+esc(catalog.version)+' · local-first learning</p><div class="settings-stack"><div class="settings-row"><div><h3>Local AI</h3><p>Set up a model or use offline learning.</p></div>'+b("Set up","setup","mentor","secondary")+'</div><div class="settings-row"><div><h3>Workspace backup</h3><p>Save a complete local copy of your chats, notes and progress. Backups are not encrypted.</p></div>'+b("Create backup","backup","check","secondary")+'</div><div class="settings-row"><div><h3>Answer feedback</h3><p>Review your flagged answers. Nothing is sent automatically.</p></div>'+b("View ("+(state.reports||[]).length+")","reports","book","secondary")+'</div></div><p class="small">Close AEGIS before restoring a backup. Use Restore preview backup.bat for the bundled preview. The regular restore-backup.bat targets the regular workspace. Press Ctrl+K to search or Ctrl+Enter to run Python. In the editor press Escape then Tab to leave.</p>');
}
function reportModal(mid){
 const previous=(state.reports||[]).find(x=>x.message_id===mid);
 const cats=["Inaccurate definition","Unclear explanation","Wrong example","Other"];
 modal('<div class="row spread"><h2>Flag this answer</h2>'+b("Close","close-modal","close","ghost")+'</div><p>Save a private note about what needs correction. This does not send the conversation to anyone.</p><label for="report-category">What went wrong?</label><select id="report-category" class="input">'+cats.map(c=>'<option '+(previous?.category===c?"selected":"")+'>'+esc(c)+'</option>').join("")+'</select><label for="report-comment">Your feedback (optional)</label><textarea id="report-comment" maxlength="1000" placeholder="Explain the concern without including private details.">'+esc(previous?.comment||"")+'</textarea><div class="row wrap" style="margin-top:15px">'+b("Cancel","close-modal","","ghost")+b("Save feedback","report-save","check","primary",'data-mid="'+mid+'"')+'</div>');
}
function reportsModal(){
 const list=state.reports||[];
 modal('<div class="row spread"><h2>Saved answer feedback</h2>'+b("Back","settings","back","ghost")+'</div><p>Only stored on this device. Open the original saved conversation to review the answer.</p><div class="settings-stack">'+(list.length?list.map(r=>'<div class="settings-row"><div><h3>'+esc(r.category)+'</h3><p>'+esc(r.comment||"No added comment")+'</p></div>'+b("Open chat","load-chat","chat","secondary",'data-id="'+r.conversation_id+'"')+'</div>').join(""):'<p>No feedback recorded yet.</p>')+'</div>');
}
async function loadChat(id){if(chatBusy){toast("Stop the current reply or wait for it to finish.");return}const r=await api("messages?id="+id);chatId=id;messages=r.messages;chatDraft="";contextLesson=null;Journey.reset();let c=state.conversations.find(x=>x.id===id);if(c&&["Security coach","Python tutor","Learning"].includes(c.mode))mode=c.mode;go("mentor")}
function newChat(){if(chatBusy)return;chatId=null;messages=[];contextLesson=null;Journey.reset();chatDraft="";go("mentor")}
async function sendChat(){if(chatBusy){chatAbort?.abort();return}let field=$("#chat-input"),prompt=(field?.value||chatDraft).trim();if(!prompt)return;
 chatDraft="";if(field)field.value="";chatBusy=true;chatAbort=new AbortController();let accepted=false,replyIndex=messages.length+1;
 messages.push({role:"user",content:prompt},{role:"assistant",content:"",pending:true});refreshChatDOM();
 try{
  const r=await fetch("/api/chat",{method:"POST",headers:{"X-Aegis-Token":token,"Content-Type":"application/json"},body:JSON.stringify({id:chatId,text:prompt,mode,model:selectedModel,lesson:contextLesson,stage:Journey.context()}),signal:chatAbort.signal});
  if(!r.ok){let j=await r.json();throw Error(j.error||"Local AI request failed.")}
  if(!r.body)throw Error("No streaming response.");
  const reader=r.body.getReader(),decoder=new TextDecoder();let buffer="",done=false;
  const processLine=(line)=>{if(!line.trim())return;const event=JSON.parse(line);
    if(event.type==="start"){accepted=true;chatId=event.id}
    if(event.type==="delta"){messages[replyIndex].content+=event.text;updateLast()}
    if(event.type==="error")throw Error(event.text);
    if(event.type==="done"){done=true;messages[replyIndex].message_id=event.message_id}
  };
  for(;;){let {value,done:ended}=await reader.read();if(ended)break;buffer+=decoder.decode(value,{stream:true});let lines=buffer.split("\n");buffer=lines.pop();for(const line of lines)processLine(line)}
  buffer+=decoder.decode();if(buffer.trim())processLine(buffer);
  if(!done)throw Error("The local reply did not finish. Try again.");
 }catch(err){
   if(!accepted){messages.splice(replyIndex-1,2);chatDraft=prompt;if($("#chat-input"))$("#chat-input").value=prompt}
   else messages[replyIndex].content+=(messages[replyIndex].content?"\n\n":"")+(err.name==="AbortError"?"Stopped. Partial response was not saved.":"Reply interrupted: "+err.message+" (partial response not saved).");
   if(err.name!=="AbortError")toast(err.message,true)
 }finally{if(messages[replyIndex])messages[replyIndex].pending=false;chatBusy=false;chatAbort=null;try{state=await api("state")}catch{};refreshChatDOM()}
}
function searchModal(){modal('<div class="row spread"><h2>Search AEGIS</h2><button class="icon-button" data-action="close-modal" aria-label="Close">'+icon("close")+'</button></div><input id="global-search" class="input" aria-label="Search workspace" placeholder="Search lessons, practice cases, or tools…" autocomplete="off"><div class="search-results" id="global-results"></div>');globalResults("");$("#global-search").focus()}
function globalResults(q){let query=q.trim().toLowerCase(),items=[...Object.entries(navNames).filter(([key])=>key!=="exercise"&&(key!=="certificate"||state.journey.finished)).map(([id,title])=>({title,kind:"Workspace",page:id})),...catalog.lessons.map(l=>({title:l.title,kind:l.path,id:l.id,action:"open-lesson"})),...catalog.cases.map(c=>({title:c.title,kind:c.area,id:c.id,action:"open-case"}))].filter(x=>(x.title+" "+x.kind+(x.id===privacyCase?" mirror setup jay photo house number reflection":"")).toLowerCase().includes(query)).slice(0,15);
 $("#global-results").innerHTML=items.length?items.map(x=>'<button class="search-result" '+(x.page?'data-page="'+x.page+'"':'data-action="'+x.action+'" data-id="'+esc(x.id)+'"')+'>'+icon("search","sm")+'<div><strong>'+esc(x.title)+'</strong><div class="small">'+esc(x.kind)+'</div></div></button>').join(""):'<p class="small">No results found.</p>'
}
const views={home:Journey.overview,explore:home,pathway:Journey.pathway,midnight:Journey.midnight,field:Journey.field,revision:Journey.revision,exercise:Journey.exercise,certificate:Journey.certificate,academy:academyPage,lesson:lessonPage,cases:casePage,case:investigation,studio:studioPage,network:networkPage,library:libraryPage,notebook:notebookPage,progress:progressPage,mentor:chatPage};
function go(next){if(!views[next]||!catalog)return;if(page==="studio"&&next!=="studio")saveDraft(true);closeModal();$("#sidebar").classList.remove("open");page=next;renderEpoch++;nav();main.innerHTML=views[next]();main.scrollTop=0;main.focus({preventScroll:true});if(next==="studio")enterStudio();if(next==="network")updateLab();if(next==="mentor")refreshChatDOM();Journey.after(next)}
async function onClick(e){
 const el=e.target.closest("button[data-action],button[data-page]");if(!el||el.disabled||!state)return;
 if(el.dataset.page){if(el.dataset.page==="academy")coursePath=state.path;go(el.dataset.page);return}
 const a=el.dataset.action,d=el.dataset;
 try{
 if(a.startsWith("q-")){await Journey.act(el);return}
 switch(a){
 case "choose-path":choosePath();break;
 case "close-modal":closeModal();break;
 case "start-path":await startPath(d.path);break;
 case "course":coursePath=d.path;go("academy");break;
 case "open-lesson":await openLesson(d.id);break;
 case "jump":document.getElementById(d.target)?.scrollIntoView({behavior:"smooth",block:"start"});break;
 case "interactive":interact(el);break;
 case "answer":await answer(el);break;
 case "save-note":{const input=document.getElementById(d.input);if(input){const text=input.value;state=await api("note",{id:d.id,text});if(noteDrafts.get(d.id)===text)noteDrafts.delete(d.id);toast("Note saved locally.")}break}
 case "return-lesson":{const r=lessonReturn;if(r){await openLesson(r.id);main.scrollTop=r.scroll;lessonReturn=null}break}
 case "copy-code":{const code=el.closest(".reply-code")?.querySelector("pre")?.textContent||"";await navigator.clipboard.writeText(code);toast("Code copied.");break}
 case "warm-model":{if(!selectedModel){toast("Select a local model first.");break}el.disabled=true;toast("Loading model into memory…");try{await api("warm",{model:selectedModel});toast("Local model warmed up.")}finally{el.disabled=false}break}
 case "ask-lesson":if(chatBusy){toast("The mentor is currently generating a reply.");go("mentor");break}lessonReturn={id:d.id,scroll:main.scrollTop,note:$("#lesson-note")?.value||""};chatId=null;messages=[];contextLesson=d.id;Journey.reset();mode=lessonBy(d.id)?.path==="Python"?"Python tutor":"Security coach";chatDraft="Help me understand "+lessonBy(d.id)?.title+" in simpler terms.";go("mentor");$("#chat-input")?.focus();break;
 case "case-filter":caseFilter=d.filter;go("cases");break;
 case "open-case":caseId=d.id;go("case");break;
 case "open-cases":go("cases");break;
 case "mark":el.classList.toggle("marked");el.setAttribute("aria-pressed",String(el.classList.contains("marked")));break;
 case "studio-task":await saveDraft(true);studioId=d.id;go("studio");break;
 case "run-code":await runStudio(false);break;
 case "check-code":await runStudio(true);break;
 case "save-code":await saveDraft();break;
 case "reset-code":$("#editor").dataset.touched="1";$("#editor").value=studioBy(studioId).starter;lines();await saveDraft(true);$("#output").textContent="Example reset.";$("#studio-feedback").innerHTML="";break;
 case "lab-next":await nextLab();break;
 case "lab-reset":labStep=0;$("#lab-result").innerHTML="";$("#lab-next").disabled=false;updateLab();break;
 case "choose-note":noteId=d.id;go("notebook");break;
 case "model-status":case "setup":await refreshModels(false);setupModal();break;
 case "setup-refresh":await refreshModels(true);setupModal();break;
 case "setup-save":{const model=$("#setup-model").value;await api("model",{model});selectedModel=model;state.model=model;closeModal();toast("Preferred local model saved.");if(page==="mentor")$("#model-select").innerHTML=modelOptions();break}
 case "settings":settingsModal();break;
 case "reports":reportsModal();break;
 case "report-answer":if(!chatBusy)reportModal(Number(d.mid));else toast("Wait for the current reply.");break;
 case "report-save":{let r=await api("feedback",{id:chatId,message_id:Number(d.mid),category:$("#report-category").value,comment:$("#report-comment").value});state.reports=r.reports;closeModal();refreshChatDOM();toast("Feedback saved locally.");break}
 case "backup":{el.disabled=true;try{if(page==="studio")await saveDraft(true);const r=await api("backup",{});modal('<h2>Backup created</h2><p>Your complete workspace snapshot is saved in:</p><div class="example-text">'+esc(r.path)+'</div><p class="small">Keep this unencrypted copy private. Deleting chats later does not update this backup.</p>'+b("Done","settings","check","primary"));}finally{el.disabled=false}break}
 case "new-chat":newChat();break;
 case "load-chat":await loadChat(Number(d.id));break;
 case "delete-chat":modal('<h2>Delete this conversation?</h2><p>This removes the saved chat from this device.</p><div class="row wrap" style="margin-top:15px">'+b("Cancel","close-modal","","ghost")+b("Delete chat","confirm-delete","trash","danger")+'</div>');break;
 case "confirm-delete":if(chatId&&!chatBusy){state=await api("chat/delete",{id:chatId});closeModal();newChat();toast("Conversation deleted.")}break;
 case "suggest":chatDraft=d.text;$("#chat-input").value=d.text;$("#chat-input").focus();break;
 case "menu":$("#sidebar").classList.toggle("open");break;
 case "search":searchModal();break;
 case "quit":modal('<h2>Quit AEGIS?</h2><p>Saved progress and notes remain on your device. Unsaved edits will be lost. The local service will stop.</p><div class="row wrap" style="margin-top:15px">'+b("Stay here","close-modal","","ghost")+b("Quit AEGIS","confirm-quit","quit","danger")+'</div>');break;
 case "confirm-quit":if(page==="studio")await saveDraft(true);chatAbort?.abort();await api("quit",{});token="";try{sessionStorage.removeItem("aegis-session")}catch{}closeModal();main.innerHTML=pane('<div class="card empty">'+icon("check","lg")+'<h2>AEGIS is closed</h2><p>You can close this window. Use the same AEGIS launcher to return.</p></div>');break;
 }
 }catch(err){toast(err.message,true)}
}
document.addEventListener("click",onClick);
document.addEventListener("input",e=>{
 if(["lesson-note","case-note","notebook-text"].includes(e.target.id)){
   const save=main.querySelector('[data-action="save-note"]');
   if(save)noteDrafts.set(save.dataset.id,e.target.value);
 }
 if(e.target.id==="editor"){e.target.dataset.touched="1";lines();$("#draft-status").textContent="Unsaved draft";clearTimeout(draftTimer);draftTimer=setTimeout(()=>saveDraft(true),750)}else if(e.target.id==="library-search")$("#reference-grid").innerHTML=refCards(e.target.value);else if(e.target.id==="global-search")globalResults(e.target.value);else if(e.target.id==="chat-input")chatDraft=e.target.value});
document.addEventListener("scroll",e=>{if(e.target.id==="editor")lines()},true);
document.addEventListener("change",e=>{if(e.target.id==="model-select"){selectedModel=e.target.value;api("model",{model:selectedModel}).then(()=>{state.model=selectedModel}).catch(err=>toast(err.message,true))}else if(e.target.id==="mentor-mode")mode=e.target.value});
document.addEventListener("submit",e=>{if(e.target.id==="chat-form"){e.preventDefault();sendChat()}});
document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){e.preventDefault();if(state)searchModal();return}if(e.target.id==="editor"&&e.key==="Escape"){e.target.dataset.leave="1";return}if(e.target.id==="editor"&&e.key==="Tab"&&e.target.dataset.leave==="1"){delete e.target.dataset.leave;return}if(e.target.id==="editor"&&e.key==="Tab"&&!e.shiftKey){e.preventDefault();let t=e.target;t.setRangeText("    ",t.selectionStart,t.selectionEnd,"end");t.dispatchEvent(new Event("input",{bubbles:true}))}else if(e.target.id==="editor"&&e.ctrlKey&&e.key==="Enter"){e.preventDefault();runStudio(false)}else if(e.target.id==="chat-input"&&e.key==="Enter"&&!e.shiftKey){e.preventDefault();sendChat()}});
async function init(){try{await startSession();$("#search-icon").innerHTML=icon("search","sm");$("#quit-icon").innerHTML=icon("quit");$("#settings-icon").innerHTML=icon("refresh");$("#menu-icon").innerHTML=icon("menu");[catalog,state]=await Promise.all([api("catalog"),api("state")]);coursePath=state.path;selectedModel=state.model||"";go("home");refreshModels()}catch(e){main.innerHTML='<div class="page"><div class="card empty"><h2>Could not open AEGIS</h2><p>'+esc(e.message)+'</p><p>Close the previous terminal and run AEGIS again to open a fresh private session.</p></div></div>'}}
init();

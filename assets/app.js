"use strict";

// Page configuration contains navigation only. All learning entries are in /data.
const sections = [
  { key: "topics", file: "topics.json", title: "Data Science & AI Learning Path", nav: "Learning path", icon: "→", subtitle: "Build a foundation in programming, mathematics, modelling and modern AI." },
  { key: "projects", file: "projects.json", title: "Project Library", nav: "Project library", icon: "▣", subtitle: "Study open repositories through guided, beginner-friendly walkthroughs." },
  { key: "project-ideas", file: "project_ideas.json", title: "Project Ideas", nav: "Project ideas", icon: "✦", subtitle: "Build original portfolio projects with clear deliverables and success criteria." },
  { key: "product-analyst", file: "product_analyst.json", title: "Product Analyst", nav: "Product analyst", icon: "▥", subtitle: "Practice game analytics, experimentation, SQL and business recommendations for your internship." },
  { key: "ai-tools", file: "ai_tools.json", title: "AI Tools Directory", nav: "AI tools", icon: "⌘", subtitle: "Find tools by purpose, best use and pricing model." },
  { key: "news", file: "news.json", title: "AI & Data News", nav: "AI & data news", icon: "▤", subtitle: "Read original sources, company announcements, newsletters and research preprints." }
];
const PROGRESS_KEY = "learning-desk-v1-progress";
const THEME_KEY = "learning-desk-v1-theme";
let storageAvailable = true;
function getStored(key, fallback) {
  try { const value = localStorage.getItem(key); return value === null ? fallback : JSON.parse(value); }
  catch { storageAvailable = false; return fallback; }
}
function setStored(key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); return true; }
  catch { storageAvailable = false; showStorageWarning(); return false; }
}
let rawProgress = getStored(PROGRESS_KEY, {});
let progress = rawProgress && typeof rawProgress === "object" && !Array.isArray(rawProgress) ? rawProgress : {};
let theme = getStored(THEME_KEY, null);
if (!["light","dark"].includes(theme)) theme = matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
document.documentElement.dataset.theme = theme;

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k,v] of Object.entries(attrs)) {
    if (v === null || v === undefined) continue;
    if (k === "class") node.className = v;
    else if (k === "text") node.textContent = v;
    else if (k === "checked") node.checked = Boolean(v);
    else node.setAttribute(k, String(v));
  }
  for (const child of children.flat(Infinity)) {
    if (child === null || child === undefined) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}
function safeUrl(value) {
  if (typeof value !== "string" || !value) return null;
  try {
    const url = new URL(value);
    return ["https:","http:"].includes(url.protocol) && !url.username && !url.password ? url.href : null;
  } catch { return null; }
}
function external(url, text, cls = "link") {
  const href = safeUrl(url);
  return href ? el("a", { href, target: "_blank", rel: "noopener noreferrer", class: cls }, text, " →") : null;
}
function showStorageWarning() {
  const main = document.querySelector("#main");
  if (main && !document.querySelector(".storage-warning")) {
    main.before(el("div",{ class:"storage-warning",role:"status" },"Browser storage is unavailable. Progress and theme may reset when you leave this page."));
  }
}
function renderChrome(page) {
  const nav = el("nav",{class:"nav","aria-label":"Learning sections"});
  for (const section of [{key:"index",nav:"Overview",icon:"⌂"},...sections]) {
    const a = el("a",{class:"nav-link",href:section.key+".html","aria-current":page===section.key?"page":null},
      el("span",{class:"nav-icon","aria-hidden":"true"},section.icon),section.nav);
    nav.append(a);
  }
  document.querySelector("#sidebar").replaceChildren(
    el("a",{class:"brand",href:"index.html"},el("span",{class:"brand-icon","aria-hidden":"true"},"L"),el("span",{},el("strong",{},"Learning Desk"),el("small",{},"Data · AI · Product"))),
    el("div",{class:"nav-label"},"Your workspace"),nav,
    el("div",{class:"side-note"},"Your learning data is local to this browser. Resource content comes from the repository.")
  );
  const current = sections.find(s=>s.key===page);
  const toggle = el("button",{class:"theme-toggle",type:"button","aria-label":"Switch color theme"});
  const label = () => { toggle.textContent=theme==="dark"?"☀  Light mode":"☾  Dark mode"; toggle.setAttribute("aria-label",theme==="dark"?"Switch to light mode":"Switch to dark mode"); };
  label();
  toggle.addEventListener("click",()=>{ theme = theme==="dark"?"light":"dark"; document.documentElement.dataset.theme=theme; setStored(THEME_KEY,theme); label(); });
  document.querySelector("#topbar").replaceChildren(
    el("div",{class:"breadcrumb"}, current ? [el("a",{href:"index.html"},"Overview")," / ",current.nav] : "Personal learning workspace"),toggle
  );
}
function isDone(section, id) { return progress[section+":"+id] === true; }
function doneCount(section, entries) { return entries.filter(item=>isDone(section,item.id)).length; }
function percent(done,total) { return total ? Math.round(done/total*100) : 0; }
function progressBlock(label,done,total,home=false) {
  return el("div",{class:"progress-panel"+(home?"":" section-progress")},
    el("div",{class:"progress-label"},el("h2",{},label),home?null:el("strong",{class:"progress-number"},percent(done,total)+"%")),
    home?el("div",{class:"progress-number"},percent(done,total)+"%"):null,
    el("progress",{max:Math.max(total,1),value:done,"aria-label":label}),
    el("div",{class:"progress-text"},done+" of "+total+" items completed"));
}
function updateBar(node,label,done,total,home=false) {
  node.replaceWith(progressBlock(label,done,total,home));
}
async function loadEntries(section) {
  const response = await fetch("data/"+section.file,{cache:"no-cache"});
  if (!response.ok) throw new Error("Unable to load "+section.file+" (HTTP "+response.status+").");
  const data = await response.json();
  if (!Array.isArray(data)) throw new Error(section.file+" must contain an array.");
  const ids = new Set();
  for (const item of data) {
    if (!item || typeof item.id !== "string" || !item.id || ids.has(item.id) || typeof item.title !== "string" || !Array.isArray(item.topic) ||
        typeof item.level !== "string" || typeof item.type !== "string") {
      throw new Error("Invalid entry or duplicate ID in "+section.file+". See README.md.");
    }
    ids.add(item.id);
  }
  return data;
}
function loadError(error) {
  return el("div",{class:"error",role:"alert"},el("h2",{},"Could not load content"),el("p",{},error.message),
    el("p",{},"Open the published GitHub Pages site or use a local HTTP server. Opening index.html directly may block JSON requests."));
}
async function renderHome(main) {
  const results = await Promise.allSettled(sections.map(loadEntries));
  const usable = results.filter(r=>r.status==="fulfilled");
  let done=0,total=0;
  results.forEach((result,i)=>{ if(result.status==="fulfilled"){ total+=result.value.length; done+=doneCount(sections[i].key,result.value); } });
  const start = el("section",{class:"home-intro"},
    el("div",{class:"hero-panel"},
      el("div",{class:"kicker"},"Your learning workspace"),
      el("h1",{},"Learn. Build. Analyze."),
      el("p",{},"A focused study library for data science, modern AI and game product analytics. Choose a section to learn, practice and track what you finish."),
      el("a",{class:"action",href:"topics.html"},"Start learning →")),
    progressBlock(usable.length===sections.length?"Overall progress":"Progress (loaded sections)",done,total,true));
  const grid = el("div",{class:"section-grid"});
  sections.forEach((s,i)=>{
    const result=results[i], items=result.status==="fulfilled"?result.value:null;
    const d=items?doneCount(s.key,items):0,t=items?items.length:0;
    grid.append(el("a",{class:"section-card",href:s.key+".html"},
      el("span",{class:"nav-icon","aria-hidden":"true"},s.icon),
      el("h2",{},s.title),el("p",{class:"section-detail"},s.subtitle),
      items ? [el("progress",{max:Math.max(t,1),value:d,"aria-label":s.title+" progress"}),el("div",{class:"progress-text"},d+" / "+t+" completed · "+percent(d,t)+"%")] :
      el("div",{class:"small-note unverified"},"Could not load this section"),
      el("div",{class:"go"},"Open section →")));
  });
  main.replaceChildren(start,el("div",{class:"section-head"},el("h2",{},"Explore your sections"),el("p",{},usable.length+" of "+sections.length+" sections loaded")),grid);
}
function details(label,children) {
  return el("details",{class:"details"},el("summary",{},label),children);
}
function list(items,ordered=false) {
  if (!Array.isArray(items) || !items.length) return null;
  return el(ordered?"ol":"ul",{},items.map(item=>el("li",{},String(item))));
}
function metadata(pairs) {
  const valid=pairs.filter(([,v])=>v!==undefined&&v!==null&&v!==""&&(!Array.isArray(v)||v.length));
  return valid.length?el("dl",{class:"meta-list"},valid.map(([label,value])=>
    el("div",{},el("dt",{},label),el("dd",{},Array.isArray(value)?value.join(" · "):value)))):null;
}
function resourceDetails(resources) {
  if (!Array.isArray(resources)||!resources.length) return null;
  return details("Additional resources",el("ul",{},resources.map(r=>el("li",{},external(r.url,r.title)||r.title,
    el("span",{class:"small-note"},r.verified===true?" — opened":" — not opened")))));
}
function createCard(section,item,onDone) {
  const chips=el("div",{class:"chips"},el("span",{class:"chip"},item.type),el("span",{class:"chip neutral"},item.level),
    item.topic.map(t=>el("span",{class:"chip neutral"},t)));
  const checkbox=el("input",{type:"checkbox",checked:isDone(section.key,item.id),"aria-label":"Mark "+item.title+" as done"});
  const label=el("label",{class:"done-label"},checkbox,el("span",{},checkbox.checked?"Done":"Mark as done"));
  const footer=el("div",{class:"entry-footer"},label,external(item.url,section.key==="projects"?"Open repository":section.key==="news"?"Read source":section.key==="ai-tools"?"Open tool":"Open resource"));
  let extra=[];
  switch(section.key) {
    case "topics":
      extra=[metadata([["Stage",item.stage],["Suggested practice",item.practice]]),item.learning_steps?.length?details("Learning checklist",list(item.learning_steps,true)):null,resourceDetails(item.resources)]; break;
    case "projects":
      extra=[metadata([["What it teaches",item.teaches],["Tech",item.tech],["Difficulty",item.level]]),item.walkthrough?.length?details("Beginner walkthrough",list(item.walkthrough,true)):null]; break;
    case "project-ideas":
      extra=[metadata([["Tech",item.tech],["Deliverable",item.deliverable],["Success criteria",item.success_criteria]]),item.steps?.length?details("Build plan",list(item.steps,true)):null]; break;
    case "product-analyst":
      extra=[metadata([["Context",item.context],["Business question",item.question]]),
        item.learning_steps?.length?details("Learning steps",list(item.learning_steps,true)):null,
        item.answer?details("Reveal worked answer",el("div",{class:"answer"},item.answer)):null,
        item.takeaway?el("div",{class:"why"},el("strong",{},"Product takeaway"),item.takeaway):null]; break;
    case "ai-tools":
      extra=[metadata([["Purpose",item.purpose],["Best use",item.best_use],["Pricing",item.pricing],["Caveat",item.caveat]])]; break;
    case "news":
      extra=[metadata([["Source",item.source],["Published",item.published_at?item.published_at.slice(0,10):"Date not supplied"]])]; break;
  }
  const note=item.url?item.verified===true?"Link opened"+(item.verified_on?" "+item.verified_on:""):"From feed/submitted; article not individually opened":"Original exercise or idea · no external link";
  const card=el("article",{class:"entry-card"+(checkbox.checked?" is-done":"")},
    chips,el("h3",{},item.title),el("p",{class:"description"},item.description||""),
    item.why_it_matters?el("div",{class:"why"},el("strong",{},"Why it matters"),item.why_it_matters):null,
    extra,el("p",{class:"small-note"+(item.url&&item.verified!==true?" unverified":"")},note),footer);
  checkbox.addEventListener("change",()=>{
    if(checkbox.checked) progress[section.key+":"+item.id]=true;
    else delete progress[section.key+":"+item.id];
    setStored(PROGRESS_KEY,progress);
    label.lastChild.textContent=checkbox.checked?"Done":"Mark as done";
    card.classList.toggle("is-done",checkbox.checked);
    onDone();
  });
  return card;
}
function filterField(id,label,values,placeholder) {
  const field=el("select",{id},el("option",{value:""},placeholder),values.map(v=>el("option",{value:v},v)));
  return [el("div",{class:"field"},el("label",{for:id},label),field),field];
}
function unique(values) { return [...new Set(values.filter(Boolean))].sort((a,b)=>a.localeCompare(b)); }
async function renderSection(main,section) {
  const entries = await loadEntries(section);
  const search=el("input",{id:"search",type:"search",placeholder:"Search titles, descriptions, skills…","aria-label":"Search this section"});
  const [topicField,topic]=filterField("topic","Topic",unique(entries.flatMap(e=>e.topic)),"All topics");
  const [levelField,level]=filterField("level","Level",unique(entries.map(e=>e.level)),"All levels");
  const [typeField,type]=filterField("type","Type",unique(entries.map(e=>e.type)),"All types");
  const hideDone=el("input",{type:"checkbox",id:"hide-done"});
  const clear=el("button",{type:"button",class:"secondary"},"Clear filters");
  const filters=el("div",{class:"filters",role:"search","aria-label":"Filter entries"},
    el("div",{class:"field"},el("label",{for:"search"},"Search"),search),topicField,levelField,typeField,
    el("div",{class:"filter-footer"},el("label",{for:"hide-done"},hideDone,"Hide completed"),clear));
  const count=el("p",{class:"results-count",role:"status","aria-live":"polite"});
  const result=el("div",{id:"results"});
  let bar=progressBlock("Section progress",doneCount(section.key,entries),entries.length);
  const refreshProgress=()=>{
    updateBar(bar,"Section progress",doneCount(section.key,entries),entries.length);
    bar=main.querySelector(".section-progress");
    if(hideDone.checked) draw();
  };
  function draw(){
    const q=search.value.trim().toLowerCase();
    let matches=entries.filter(item=>
      (!q||JSON.stringify(item).toLowerCase().includes(q))&&(!topic.value||item.topic.includes(topic.value))&&
      (!level.value||item.level===level.value)&&(!type.value||item.type===type.value)&&(!hideDone.checked||!isDone(section.key,item.id)));
    if(section.key==="topics") matches=[...matches].sort((a,b)=>(a.stage||999)-(b.stage||999));
    if(section.key==="news") matches=[...matches].sort((a,b)=>(b.published_at||"").localeCompare(a.published_at||""));
    count.textContent=matches.length+" of "+entries.length+" items";
    result.replaceChildren();
    if(!matches.length){result.append(el("div",{class:"empty"},"No matching entries. Try clearing filters."));return;}
    if(section.key==="ai-tools"){
      unique(matches.map(e=>e.purpose||"Other")).forEach(group=>{
        result.append(el("h2",{class:"group-heading"},group),el("div",{class:"cards"},matches.filter(e=>(e.purpose||"Other")===group).map(e=>createCard(section,e,refreshProgress))));
      });
    } else result.append(el("div",{class:"cards"},matches.map(e=>createCard(section,e,refreshProgress))));
  }
  search.addEventListener("input",draw);
  [topic,level,type,hideDone].forEach(field=>field.addEventListener("change",draw));
  clear.addEventListener("click",()=>{search.value="";topic.value="";level.value="";type.value="";hideDone.checked=false;draw();search.focus();});
  main.replaceChildren(el("section",{class:"hero"},el("h1",{},section.title),el("p",{},section.subtitle)),bar,filters,count,result);
  draw();
}
(async function init(){
  const page=document.body.dataset.page||"index";
  const main=document.querySelector("#main");
  renderChrome(page);
  if(!storageAvailable) showStorageWarning();
  try {
    const section=sections.find(s=>s.key===page);
    if(section) await renderSection(main,section); else await renderHome(main);
  } catch(error){ main.replaceChildren(loadError(error)); }
})();

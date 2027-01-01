"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const engine = EagerReview;
  let state, cursor, selected, editing, format=0, files;
  const graph = () => state.graph;
  const proc = () => graph().procedure;
  const tools = () => [proc().operation, proc().recovery];
  const esc = x => String(x).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
  const sample = r => r.value===null ? "symbolic" : r.value+" "+r.unit;
  const pretty = x => JSON.stringify(x,null,2);
  const compare = x => JSON.stringify(x, ["status","support","violate","candidate","permission","controller","steps","reasons"]);
  function guard(action) {
    $("error").hidden=true;
    try {action()} catch(e) {
      $("error").textContent=e.message;
      $("error").hidden=false;
      $("error").focus();
    }
  }
  function preset(index) {
    const examples = [
      ["run-7","pressure_ok","resume","inspect","gauge","pressure","kPa","<=",80,[87,87,91,74],
       "Two reports describe the same high reading. Advance twice to see why only the third report permits inspection. The fourth reading introduces disagreement."],
      ["lot-8","seal_intact","release","reinspect","camera","defect_score","ratio","<=",0.05,[0.03,0.03,0.02,0.12],
       "Advance to the third report. Reinspection is authorized only for a defective seal. Switch to release and check its permission."],
      ["bay-2","aisle_free","dispatch","reroute","east",null,null,null,null,["support","support","support","unknown"],
       "East and west share a frame. Only a new acquisition increases the count. Try editing a report to use an unapproved source."],
      ["box-9","temperature_ok","store","isolate","logger","temperature","C","<=",5,[3,3,7,2],
       "A contrary measurement blocks both operations. Adding another favorable reading cannot resolve this disagreement."],
      ["trial-1","condition_ok","continue","inspect","sensor","reading","units","<=",10,[],
       "Configure your procedure below. Then add a measured value or choose a symbolic verdict. All permissions start off."]
    ];
    const [attempt,assumption,operation,recovery,source,metric,unit,operator,limit,values,intro]=examples[index];
    const rule=metric ? {metric,unit,operator,limit} : null;
    const procedure={attempt,version:"v1",assumption,operation,recovery,model:metric ? metric+"-v1":"observer",rule};
    const sources=index===2 ? ["east","west"]:[source];
    const rows=values.map((v,i)=>({report:"r"+(i+1),acquisition:["A","A","B","C"][i],
      source:sources[i%sources.length],value:rule?v:null,unit,verdict:rule?engine.interpret(rule,v,unit):v}));
    const op=index<2 ? recovery : operation;
    start({format:"eager.local/1",graph:{format:"eager.graph/1",procedure,rows},sources,
      proposer:"supervisor",minimum:2,grants:index===4?[]:[op],request:{operation:op,current:true,controller:null}},
      Math.min(1,rows.length),intro);
    $("adapt").open=index===4;
    if(index===4) $("setup").elements.attempt.focus();
  }
  function start(s,n,intro) {
    engine.evaluate(s);
    state=s; cursor=n; selected=n-1;
    $("intro").textContent=intro;
    $("edit").hidden=true;
    const p=proc(), f=$("setup").elements;
    for (const key of ["attempt","version","assumption","model","operation","recovery"]) f[key].value=p[key];
    for (const key of ["metric","unit","limit","operator"]) f[key].value=p.rule?.[key]??(key==="operator"?"<=":"");
    f.sources.value=s.sources.join(", "); f.proposer.value=s.proposer; f.minimum.value=s.minimum;
    $("request").replaceChildren(...tools().map(op=>new Option(op,op)));
    $("request").value=s.request.operation;
    $("controller").value=String(s.request.controller);
    $("current").checked=s.request.current;
    $("grantTitle").textContent=s.proposer+" · local grants";
    tools().forEach((op,i)=>{
      $("grant"+i).checked=s.grants.includes(op);
      $("label"+i).textContent=op+" when "+(i?"violate":"support");
    });
    draw();
  }
  function jump(n) {
    cursor=n; selected=n-1; draw();
  }
  function focusRow(i) {
    if(i>=cursor) cursor=i+1;
    selected=i; draw();
    $("path"+i)?.focus();
  }
  function svg(local,trace,interactive) {
    const rows=local.graph.rows, p=local.graph.procedure;
    const h=Math.max(1,rows.length)*82+58, end=h+(interactive?0:155);
    const fit=(s,w=135)=>String(s).length>w/8.3?' textLength="'+w+'" lengthAdjust="spacingAndGlyphs"':"";
    function text(x,y,s,w,c="#152c40",size=15) {
      return `<text x="${x}" y="${y}" font-size="${size}" fill="${c}"${fit(s,w)}>${esc(s)}</text>`;
    }
    function box(x,y,a,b,color,chosen) {
      return `<rect x="${x}" y="${y}" rx="8" width="168" height="59" fill="${chosen?"#e5f5ee":"white"}" stroke="${color}"/>`+
        text(x+10,y+21,a,146,color,13)+text(x+10,y+44,b,146);
    }
    let html=`<svg xmlns="http://www.w3.org/2000/svg" width="778" height="${end}" viewBox="0 0 778 ${end}" style="max-width:100%;height:auto;font-family:system-ui,sans-serif" role="${interactive?"group":"img"}" aria-label="Evidence paths for ${p.assumption}"><title>${p.attempt} / ${p.version} / ${p.assumption}</title>`;
    ["Source · report","Acquisition · input","Model · verdict","Contribution"].forEach((s,i)=>html+=text(12+i*198,25,s,164,"#435a69",14));
    if(!rows.length) html+=text(20,78,"No evidence yet. Add or advance a delivery.",610);
    rows.forEach((r,i)=>{
      const y=42+i*82, picked=interactive && selected===i;
      html+=interactive?`<g role="button" tabindex="0" id="path${i}" aria-pressed="${picked}" aria-label="Inspect delivery ${i+1}, ${r.report}, ${trace.steps[i]}">`:"<g>";
      for(const x of [178,376,574]) html+=`<path d="M${x} ${y+30}h28l-6 -5m6 5l-6 5" fill="none" stroke="#506978" stroke-width="1.7"/>`;
      html+=box(10,y,r.source,r.report,"#315972",picked)+box(208,y,r.acquisition,sample(r),"#315972",picked)+
        box(406,y,p.model,r.verdict,r.verdict==="violate"?"#942044":"#076354",picked)+
        box(604,y,"Delivery "+(i+1),trace.steps[i],"#315972",picked)+"</g>";
    });
    if (!interactive) {
      html+=text(12,h,p.attempt+" / "+p.assumption+" / "+local.proposer+" requests "+local.request.operation,750);
      html+=text(12,h+28,"Support "+trace.support.join(", ")+" | Violate "+trace.violate.join(", ")+" | Minimum "+local.minimum,750);
      html+=text(12,h+56,"Candidate "+(trace.candidate??"none")+" / Permission "+trace.permission+" / Controller "+trace.controller,750);
      html+=text(12,h+88,trace.status.toUpperCase()+" · "+trace.reasons.join(" "),750,"#921c40");
      html+=text(12,h+119,"PRIVATE · Grants "+(local.grants.join(", ")||"none")+" / Current "+local.request.current,750);
    }
    return html+"</svg>";
  }
  function draw() {
    const p=proc(), rule=p.rule, rows=graph().rows;
    const visible={...state,graph:{...graph(),rows:rows.slice(0,cursor)}};
    const t=engine.evaluate(visible), snapshot={...visible,trace:t};
    $("time").max=rows.length; $("time").value=cursor;
    $("prev").disabled=cursor===0;
    $("next").disabled=$("all").disabled=cursor===rows.length;
    $("step").textContent=cursor+" of "+rows.length;
    $("scope").textContent=p.attempt+" / "+p.version;
    $("rule").textContent=p.assumption+" · "+(rule?rule.metric+" "+rule.operator+" "+rule.limit+" "+rule.unit:"symbolic input")+
      ". Support favors "+p.operation+". Violation favors "+p.recovery+".";
    $("status").textContent=t.status.toUpperCase()+" · "+state.request.operation;
    $("why").textContent=t.reasons.join(" ");
    $("checks").replaceChildren();
    for(const [label,value] of [["Support",t.support.length+" / "+state.minimum+" · "+(t.support.join(", ")||"none")],
      ["Violation",t.violate.length+" / "+state.minimum+" · "+(t.violate.join(", ")||"none")],
      ["Evidence favors",t.candidate??"undecided"],["Permission",t.permission],["Freshness",state.request.current?"current":"stale"],["Controller",t.controller]]) {
      const dt=document.createElement("dt"),dd=document.createElement("dd");
      dt.textContent=label;dd.textContent=value;$("checks").append(dt,dd);
    }
    $("diagram").innerHTML=svg(visible,t,true);
    const r=rows[selected];
    if(r && selected<cursor) {
      const without=engine.evaluate({...visible,graph:{...visible.graph,rows:visible.graph.rows.filter((_,i)=>i!==selected)}});
      $("insight").textContent="Report "+r.report+" · "+r.source+" cites "+r.acquisition+" ("+sample(r)+"). "+
        "Verdict "+r.verdict+" · "+t.steps[selected]+". Without this delivery the review would be "+
        without.status.toUpperCase()+" with "+without.support.length+" supporting and "+without.violate.length+" violating acquisitions.";
    } else $("insight").textContent="Add an observation or advance to the first report.";
    $("records").replaceChildren();
    rows.forEach((r,i)=>{
      if(i<cursor) {
        const node=$("path"+i);
        node.onclick=()=>focusRow(i);
        node.onkeydown=e=>{if(["Enter"," "].includes(e.key)){e.preventDefault();focusRow(i)}};
      }
      const tr=$("records").insertRow();
      if(i===selected) tr.className="chosen";
      for(const v of [r.report,r.source,r.acquisition,sample(r),r.verdict,t.steps[i]??"not delivered"]) tr.insertCell().textContent=v;
      const cell=tr.insertCell();
      for(const [name,action] of [["Trace",()=>focusRow(i)],["Edit",()=>edit(i)],["Copy",()=>edit(-1,r)],
        ["Remove",()=>{rows.splice(i,1);$("edit").hidden=true;jump(cursor-(i<cursor?1:0))}]]) {
        const b=document.createElement("button");b.textContent=name;b.setAttribute("aria-label",name+" delivery "+(i+1));
        b.onclick=action;cell.append(b);
      }
    });
    if(!rows.length) $("records").insertRow().insertCell().textContent="No reports yet";
    files=[
      ["Evidence","evidence.json",pretty(visible.graph),"Portable graph input with the procedure and raw reports. Local permissions and controller inputs are excluded."],
      ["Private review","private.json",pretty(snapshot),"Full replay snapshot with local inputs and computed trace. Never accept this as authority."],
      ["Python","replay.py",engine.python(snapshot),"Run python replay.py to verify this exact snapshot and generate evidence.json, review.svg and private.json."],
      ["Diagram","review.svg",svg(visible,t,false),"A private vector diagram of this review. Use the JSON file for replay."],
      ["Trace","trace.json",pretty(t),"Derived results only. The steps align with delivery order. This file alone cannot reproduce the review."]
    ];
    output();
  }
  function output() {
    $("formats").replaceChildren();
    files.forEach(([label],i)=>{
      const b=document.createElement("button");b.textContent=label;b.setAttribute("aria-pressed",String(i===format));
      b.onclick=()=>{format=i;output();$("formats").children[i].focus()};$("formats").append(b);
    });
    const [,name,data,help]=files[format];
    $("out").textContent=data; $("help").textContent=help;$("download").textContent="Download "+name;$("message").textContent="";
  }
  $("download").onclick=()=>{
    const [,name,data]=files[format],a=document.createElement("a");
    a.download=name;a.href=URL.createObjectURL(new Blob([data],{type:"application/octet-stream"}));a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),10000);
  };
  $("copy").onclick=async()=>{
    try {await navigator.clipboard.writeText(files[format][2]);$("message").textContent="Copied"}
    catch {$("message").textContent="Select the text below to copy manually."}
  };
  $("prev").onclick=()=>jump(cursor-1);$("next").onclick=()=>jump(cursor+1);
  $("time").oninput=()=>jump(+$("time").value);$("all").onclick=()=>jump(graph().rows.length);
  $("preset").onchange=$("reset").onclick=()=>guard(()=>preset($("preset").selectedIndex));
  for(const key of ["grant0","grant1","request","current","controller"]) $(key).onchange=()=>{
    state.grants=tools().filter((_,i)=>$("grant"+i).checked).sort();
    state.request={operation:$("request").value,current:$("current").checked,controller:JSON.parse($("controller").value)};
    draw();
  };
  $("setup").onsubmit=e=>{
    e.preventDefault();guard(()=>{
      const {metric,operator,limit,unit,sources,minimum,proposer,...p}=Object.fromEntries(new FormData(e.target));
      if(metric && !limit) throw new Error("Enter the numeric limit.");
      p.rule=metric?{metric,operator,limit:+limit,unit}:null;
      start({format:"eager.local/1",graph:{format:"eager.graph/1",procedure:p,rows:[]},minimum:+minimum,
        sources:sources.split(",").map(x=>x.trim()),proposer,grants:[],request:{operation:p.operation,current:false,controller:null}},
        0,"Custom procedure. Add observations, then set the simulated local review inputs.");
      $("adapt").open=false;$("add").focus();
    });
  };
  function edit(i,copy) {
    editing=i;
    const r=copy??graph().rows[i],f=$("edit").elements;
    $("edit").hidden=false;
    $("editing").textContent=i>=0?"Edit delivery "+(i+1):copy?"Report the same acquisition":"Add an observation";
    let n=graph().rows.length+1;
    while(graph().rows.some(x=>x.report==="r"+n || x.acquisition==="sample-"+n)) n++;
    f.report.value=i>=0?r.report:"r"+n;
    f.acquisition.value=r?.acquisition??"sample-"+n;f.source.value=r?.source??state.sources[0];
    f.value.value=r?.value??"";
    $("kind").options[0].disabled=!proc().rule;
    $("kind").value=r?.value===null?r.verdict:proc().rule?"number":"unknown";
    $("unit").textContent=proc().rule?.unit??"";
    $("kind").onchange();f.report.focus();
  }
  $("kind").onchange=()=>{$("measure").hidden=$("kind").value!=="number";$("edit").elements.value.required=!$("measure").hidden};
  $("add").onclick=()=>edit(-1);$("cancel").onclick=()=>{$("edit").hidden=true;$("add").focus()};
  $("edit").onsubmit=e=>{
    e.preventDefault();guard(()=>{
      const {report,acquisition,source,kind,value}=Object.fromEntries(new FormData(e.target));
      const measured=kind==="number",unit=measured?proc().rule.unit:null;
      const row={report,acquisition,source,value:measured?+value:null,unit,verdict:measured?engine.interpret(proc().rule,+value,unit):kind};
      const rows=graph().rows.slice(),i=editing<0?rows.length:editing;rows[i]=row;
      engine.graph({...graph(),rows});graph().rows=rows;$("edit").hidden=true;focusRow(i);
    });
  };
  $("open").onclick=()=>$("load").click();
  $("load").onchange=async e=>{
    const file=e.target.files[0];if(!file)return;e.target.value="";
    const data=await file.text();
    guard(()=>{
      const obj=JSON.parse(data);
      if((obj.graph??obj)?.rows?.length>250) throw new Error("Browser import supports 250 deliveries. Use Python for larger graphs.");
      if(obj.format==="eager.graph/1"){
        const g=engine.graph(obj);
        start({format:"eager.local/1",graph:g,minimum:state.minimum,sources:state.sources,proposer:state.proposer,grants:[],
          request:{operation:g.procedure.operation,current:false,controller:null}},g.rows.length,
          "Evidence imported. Existing local sources and minimum retained. All grants and current flags cleared. Check the procedure and source list.");
      }else{
        const {trace,...s}=obj;
        if(compare(engine.evaluate(s))!==compare(trace)) throw new Error("Saved trace differs from the recomputed review.");
        start(s,s.graph.rows.length,"Private simulation loaded. Recomputed trace matches. These simulated permissions convey no real authority.");
      }
    });
  };
  preset(0);
})();

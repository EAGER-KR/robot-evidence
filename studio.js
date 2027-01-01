"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const engine = EagerReview;
  let timer=null,example=false;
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
    example=index!==4;
    if(index===5) {
      const rule={metric:"star_width",unit:"px",operator:"<=",limit:2.5};
      const procedure={attempt:"night-9",version:"focus-v1",assumption:"sharp",operation:"expose",
        recovery:"refocus",model:"width-v1",rule};
      const rows=[2.5,2.5,2.4,2.1,2.6].map((value,i)=>({
        report:"q"+(i+1),acquisition:"img-"+Math.max(1,i),source:i===1?"archive":"guide",
        value,unit:"px",verdict:engine.interpret(rule,value,"px")
      }));
      start({format:"eager.local/1",graph:{format:"eager.graph/1",procedure,rows},
        sources:["guide","archive"],proposer:"astronomer",minimum:3,grants:["expose","refocus"],
        request:{operation:"expose",current:true,controller:null}},4,
        "Four reports refer to three exposures. Try requesting refocus, revoke the exposure grant or advance once to add a contrary observation. The values are synthetic.");
      $("adapt").open=false;
      return;
    }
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
    $("error").hidden=true;
    stop();
    state=s; cursor=n; selected=n-1;
    $("message").textContent="";
    $("intro").textContent=example?"":intro;
    $("edit").hidden=true;
    const p=proc(), f=$("setup").elements;
    for (const key of ["attempt","version","assumption","model","operation","recovery"]) f[key].value=p[key];
    for (const key of ["metric","unit","limit","operator"]) f[key].value=p.rule?.[key]??(key==="operator"?"<=":"");
    f.sources.value=s.sources.join(", "); f.proposer.value=s.proposer; f.minimum.value=s.minimum;
    $("request").replaceChildren(...tools().map(op=>new Option(op,op)));
    $("request").value=s.request.operation;
    $("controller").value=String(s.request.controller);
    $("current").checked=s.request.current;
    $("grantTitle").textContent="What may "+s.proposer+" request?";
    tools().forEach((op,i)=>{
      $("grant"+i).checked=s.grants.includes(op);
      $("label"+i).textContent="Allow “"+op+"” when the condition "+(i?"fails.":"holds.");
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
  function svg(local,t,interactive) {
    const rows=local.graph.rows, p=local.graph.procedure;
    const groups=new Map();
    rows.forEach((r,i)=>{
      if(!groups.has(r.acquisition)) groups.set(r.acquisition,[]);
      groups.get(r.acquisition).push(i);
    });
    const height=54+Math.max(rows.length,1)*90+(interactive?0:188);
    const v=Walkthrough.explain(local,t,example);
    let s=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 ${height}" style="font-family:system-ui,sans-serif;width:100%;height:auto" role="${interactive?"group":"img"}" aria-label="Which reports refer to the same observation?"><title>Sources send reports. Reports describe observations.</title>`;
    const text=(x,y,value,w,size=15,color="#19374a")=>{
      const fit=String(value).length*size*.58>w?' textLength="'+w+'" lengthAdjust="spacingAndGlyphs"':"";
      s+=`<text x="${x}" y="${y}" fill="${color}" font-size="${size}"${fit}>${esc(value)}</text>`;
    };
    const box=(x,y,w,a,b,highlight=false)=>{
      s+=`<rect x="${x}" y="${y-31}" width="${w}" height="62" rx="9" fill="${highlight?"#e0f4eb":"white"}" stroke="${highlight?"#096656":"#557385"}"/>`;
      text(x+10,y-7,a,w-20,14,"#096656");text(x+10,y+16,b,w-20,16);
    };
    function edge(x,y,to,Y,verb,w) {
      s+=`<path class="relation" d="M${x} ${y}h${w}L${to-13} ${Y}H${to-2}m-7 -5l7 5l-7 5" stroke="#315972" fill="none" stroke-width="1.7"/>`;
      text(x+9,y-9,verb,w-12,14);
    }
    ["Who sent it?","What did they send?","Which observation?"].forEach((a,i)=>text([10,255,568][i],25,a,202,16));
    let top=78;
    if(!rows.length) text(16,75,"The receiver is waiting for its first report.",620);
    for(const [id,indices] of groups) {
      const dest=top+(indices.length-1)*45;
      for(const i of indices){
        const r=rows[i],chosen=interactive&&i===selected;
        s+=interactive?`<g role="button" tabindex="0" id="path${i}" aria-pressed="${chosen}" aria-label="Read report ${r.report} from ${r.source} about observation ${r.acquisition}, arrival ${i+1}">`:"<g>";
        box(8,top,153,"Source",r.source,chosen);
        edge(161,top,255,top,"sent",70);
        const input=r.value===null?({support:"Condition holds",violate:"Condition fails",unknown:"Uncertain"})[r.verdict]:sample(r);
        box(255,top,166,"Report "+r.report,input,chosen);
        edge(421,top,568,dest,"describing",104);
        s+="</g>";
        top+=90;
      }
      box(568,dest,202,"Observation "+id,indices.length===1?"One report":indices.length+" reports about it",interactive&&rows[selected]?.acquisition===id);
    }
    if(!interactive) {
      const y=height-180;
      text(12,y,"Private review for "+local.proposer+" · "+p.attempt+" / "+p.assumption,750);
      text(12,y+26,v.request,750);
      text(12,y+52,"Observations that agree: "+(t.support.join(", ")||"none")+". Observations that disagree: "+(t.violate.join(", ")||"none")+".",750);
      text(12,y+78,v.label,750,18,"#921c40");
      text(12,y+104,v.why,750);
      text(12,y+130,v.control,750);
      text(12,y+156,"Local permissions: "+(local.grants.join(", ")||"none")+". Readings marked current: "+local.request.current+".",750);
    }
    return s+"</svg>";
  }

  function reasoning(local,t) {
    const v=Walkthrough.explain(local,t,example);
    const p=local.graph.procedure;
    let content="";
    function node(x,y,w,caption,label,fill="#fff") {
      const fit=(s)=>s.length*8>w-22?`textLength="${w-22}" lengthAdjust="spacingAndGlyphs"`:"";
      content+=`<rect x="${x}" y="${y}" width="${w}" height="62" rx="9" fill="${fill}" stroke="#557385"/>
        <text x="${x+12}" y="${y+23}" fill="#0a6254" font-size="14" ${fit(caption)}>${esc(caption)}</text>
        <text x="${x+12}" y="${y+46}" fill="#19374a" font-size="16" ${fit(label)}>${esc(label)}</text>`;
    }
    function arrow(x,y,verb) {
      content+=`<path class="relation" d="M${x} ${y}v53m-5 -7l5 7l5 -7" stroke="#315972" fill="none" stroke-width="1.8"/><text x="${x+10}" y="${y+31}" font-size="14" fill="#19374a">${esc(verb)}</text>`;
    }
    node(8,8,365,"Observations that confirm the condition",t.support.join(", ")||"None");
    node(398,8,365,"Observations that contradict it",t.violate.join(", ")||"None");
    arrow(80,70,"EAGER counts each ID once.");arrow(460,70,"EAGER checks for disagreement.");
    node(8,126,755,"The procedure requires "+local.minimum+" distinct observations that agree.",
      t.candidate?"The evidence favors the operation “"+t.candidate+"”.":t.support.length&&t.violate.length?"The reports disagree. Neither operation qualifies.":"EAGER needs more evidence before choosing an operation.","#eef8f5");
    arrow(200,188,"EAGER compares the evidence with the request.");
    node(8,245,365,"The requester is "+local.proposer,"Requested operation: "+local.request.operation);
    node(398,245,365,"The receiver has permission for",local.grants.join(", ")||"No operations");
    arrow(80,307,"EAGER checks the request.");arrow(460,307,"EAGER checks permission if relevant.");
    node(8,365,755,({unchecked:"EAGER has no matching candidate to check.",inapplicable:"The permission concerns a different condition.",missing:"The required permission is absent.",granted:"The local permission applies."})[t.permission],
      local.request.current?"The application says the observations are current.":"The application says the observations are stale.");
    arrow(200,427,t.status==="hold"?"EAGER stops before controller review.":"EAGER can now ask the controller.");
    node(8,485,755,"Outcome of the request to "+v.goal,v.label,"#f9edf1");
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 772 556" role="img" style="font-family:system-ui,sans-serif;width:100%;min-width:640px"><title>${esc(v.why+" "+v.control)}</title>${content}</svg>`;
  }
  function draw() {
    $("error").hidden=true;
    const p=proc(), rule=p.rule, rows=graph().rows;
    const visible={...state,graph:{...graph(),rows:rows.slice(0,cursor)}};
    const t=engine.evaluate(visible), snapshot={...visible,trace:t};
    $("time").max=rows.length; $("time").value=cursor;
    $("prev").disabled=cursor===0;
    $("next").disabled=$("all").disabled=cursor===rows.length;
    $("step").textContent="Report "+cursor+" of "+rows.length;
    $("play").disabled=!rows.length;
    if(cursor===rows.length) stop();
    $("scope").textContent="Attempt "+p.attempt+" · Procedure "+p.version;
    const words=Walkthrough.explain(visible,t,example);
    Walkthrough.show(visible,t,words);
    $("checks").replaceChildren();
    for(const [label,value] of [["Confirming observations",t.support.length+" / "+state.minimum+" · "+(t.support.join(", ")||"none")],
      ["Contrary observations",t.violate.length+" / "+state.minimum+" · "+(t.violate.join(", ")||"none")],
      ["Operation indicated by evidence",t.candidate??"undecided"],["Permission",t.permission],["Freshness",state.request.current?"current":"stale"],["Controller",t.controller]]) {
      const dt=document.createElement("dt"),dd=document.createElement("dd");
      dt.textContent=label;dd.textContent=value;$("checks").append(dt,dd);
    }
    $("diagram").innerHTML=svg(visible,t,true);
    $("reasoning").innerHTML=reasoning(visible,t);
    const r=rows[selected];
    if(r && selected<cursor) {
      const without=engine.evaluate({...visible,graph:{...visible.graph,rows:visible.graph.rows.filter((_,i)=>i!==selected)}});
      const counter=Walkthrough.explain(visible,without,example);
      $("insight").textContent=words.report(r,selected)+" "+
        (without.status===t.status?"Removing this copy would leave the decision unchanged.":
         "Without this report the decision would change. "+counter.why+" "+counter.control);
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
      for(const v of [r.report,r.source,r.acquisition,sample(r),r.verdict,({"counted":"Counts once","unresolved":"No conclusion","same acquisition":"Already counted","disputed report ID":"ID has conflicting reports","redelivery":"Same report again","unpermitted issuer or model":"Source excluded"})[t.steps[i]]??"Not yet received"]) tr.insertCell().textContent=v;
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
      ["Decision graph","decision.svg",reasoning(visible,t),"Private graph of report groups, distinct counts, local grants, controller and decision."],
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
  function stop(){
    clearInterval(timer);
    timer=null;
    $("play").textContent="Play from the beginning";
  }
  $("play").onclick=()=>{
    if(timer){stop();return}
    jump(1);
    if(cursor===graph().rows.length)return;
    $("play").textContent="Pause the reports";
    timer=setInterval(()=>jump(Math.min(cursor+1,graph().rows.length)),7000);
  };
  $("motion").checked=!matchMedia("(prefers-reduced-motion: reduce)").matches;
  const motion=()=>document.body.classList.toggle("still",!$("motion").checked);
  $("motion").onchange=motion; motion();
  document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
  document.addEventListener("pointerdown",e=>{if(e.target!==$("play")&&timer)stop()});
  document.addEventListener("keydown",e=>{if(e.target!==$("play")&&timer)stop()});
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
      example=false;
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
    $("error").hidden=true;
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
      const rows=graph().rows.slice(),i=editing<0?cursor:editing;
      if(editing<0) rows.splice(i,0,row);
      else rows[i]=row;
      engine.graph({...graph(),rows});graph().rows=rows;$("edit").hidden=true;focusRow(i);
    });
  };
  $("open").onclick=()=>$("load").click();
  $("load").onchange=async e=>{
    const file=e.target.files[0];if(!file)return;e.target.value="";
    const data=await file.text();
    guard(()=>{
      const obj=JSON.parse(data);
      example=false;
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
  $("focus").onclick=()=>{ $("preset").selectedIndex=5; preset(5) };
  preset(location.hash==="#telescope"?5:0);
  if(location.hash==="#telescope") $("preset").selectedIndex=5;
})();

/* The visible teaching layer derives every claim from the selected review. */
"use strict";
const Walkthrough = (() => {
  const $ = id => document.getElementById(id);
  const safe = s=>String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
  const name = id=>id.replaceAll("_"," ");
  const operators = {"<":"less than","<=":"at most",">":"greater than",">=":"at least"};
  const cases = {
    pressure_ok:["Can the supervisor request an inspection of the production line?",
      "A gauge measures pressure in a production line. The supervisor wants the controller to consider an inspection. The facility requires two different measurements above 80 kilopascals (kPa) before it will consider that request.",
      "the pressure is at most 80 kPa","resume production","inspect the line","The gauge","pressure"],
    seal_intact:["Should the package be released or inspected again?",
      "A camera estimates how much of a package seal is defective. The supervisor asks for another inspection. The receiver checks whether at least two images show a defect score above 0.05.",
      "the defect score is at most 0.05","release the package","inspect the seal again","The camera","camera"],
    aisle_free:["Can a warehouse vehicle enter the aisle?",
      "The east and west stations send reports about the aisle. The supervisor asks to dispatch a vehicle. Two stations may have seen the same image, so the receiving computer checks which images they used.",
      "the aisle is clear","dispatch the vehicle","reroute the vehicle","The station","warehouse"],
    temperature_ok:["Should the team store the shipment?",
      "A temperature logger travels with a shipment. The supervisor asks to put the shipment into storage. The receiving station checks whether two different readings are at or below five degrees Celsius.",
      "the temperature is at most 5 °C","store the shipment","isolate the shipment","The logger","cold"],
    sharp:["Should the astronomer start the next exposure?",
      "A guide camera estimates the width of a star in each test image. The archive can send a second report about the same image. The astronomer wants three different images with a width of at most 2.5 pixels before requesting another exposure.",
      "the star is at most 2.5 pixels wide","start the exposure","refocus the telescope","The guide camera","telescope"]
  };
  function explain(local,t,example) {
    const p=local.graph.procedure,r=p.rule, rows=local.graph.rows, latest=rows.at(-1);
    const opt=example ? cases[p.assumption] : null;
    const actor=opt ? "The "+name(local.proposer) : "The requester “"+local.proposer+"”";
    const condition=opt?.[2]??(r?"the measured value of "+name(r.metric)+" is "+operators[r.operator]+" "+r.limit+" "+r.unit:"the condition “"+name(p.assumption)+"” holds");
    const act=op=>opt ? opt[op===p.operation?3:4] : "perform the operation “"+name(op)+"”";
    const source=row=>!opt?"The source “"+row.source+"”":row.source==="archive"?"The image archive":
      [ "east","west" ].includes(row.source)?"The "+row.source+" station":
      (["camera","guide","gauge","logger"].includes(row.source)?opt[5]:"The source “"+row.source+"”");
    const goal=act(local.request.operation);
    const side=local.request.operation===p.operation?"support":"violate";
    const k=local.minimum,n=t[side].length;
    const requirement=side==="support"?"confirm":"contradict";
    const count=(n,word)=>(["zero","one","two","three","four","five"][n]??n)+" "+word+(n===1?"":"s");
    const isHigh=opt && p.assumption==="pressure_ok";
    const conflicts=t.support.length&&t.violate.length;
    const actual=rows.length;
    function report(row,i) {
      const same=rows.slice(0,i).find((x,j)=>x.acquisition===row.acquisition && x.verdict===row.verdict && t.steps[j]==="counted");
      const value=row.value===null ? "an assessment" : "a reading of "+row.value+" "+row.unit;
      const first=source(row)+" sent report "+row.report+" about observation "+row.acquisition+". ";
      let fact=row.value===null ? (row.verdict==="unknown"?"The sender could not assess the condition. ":
        "The sender says the condition "+(row.verdict==="support"?"holds. ":"does not hold. ")):
        "The report gives "+value+". ";
      if(row.value!==null && r) {
        fact="The "+name(r.metric)+" reading of "+row.value+" "+row.unit+" "+
          (row.verdict==="support"?"meets":"does not meet")+" the requirement that "+condition+". ";
      }
      const reason={
        "counted":"EAGER counts observation "+row.acquisition+" toward the decision.",
        "redelivery":"EAGER has already received this exact report. The second copy adds no observation.",
        "same acquisition":"Report "+same?.report+" already described "+row.acquisition+". EAGER counts the observation only once.",
        "unresolved":"EAGER leaves this report out of both counts.",
        "disputed report ID":"The sender reused a report identifier for different information. EAGER excludes every report with that identifier.",
        "unpermitted issuer or model":"The receiver does not accept observations from this source under its current policy."
      };
      return first+fact+reason[t.steps[i]];
    }
    let why;
    function group(ids) {
      return ids.length===1 ? "Observation "+ids[0] :
        "Observations "+ids.slice(0,-1).join(", ")+" and "+ids.at(-1);
    }
    if(conflicts) {
      const subject=opt||r ? "the claim that "+condition : "the condition “"+name(p.assumption)+"”";
      why=group(t.support)+(t.support.length===1?" supports ":" support ")+subject+". "+
        group(t.violate)+(t.violate.length===1?" contradicts":" contradict")+" it. "+
        "EAGER withholds the request until the receiver resolves the disagreement.";
    }
    else if(!t.candidate) {
      const opposite=t[side==="support"?"violate":"support"].length;
      if (opposite) why="The available evidence points toward a different operation. EAGER still needs "+count(k-opposite,"additional observation")+" consistent with that evidence before it can identify a candidate.";
      else if(isHigh&&side==="violate") why=n===0?"EAGER has yet to receive an above-limit reading. The supervisor needs "+k+" distinct readings above 80 kPa.":"EAGER has received "+count(n,"distinct reading")+" above 80 kPa. It needs "+count(k-n,"more reading")+" from a separate measurement before it can refer the inspection request.";
      else why="EAGER needs "+count(k,"different observation")+" to "+requirement+" the condition. So far, "+count(n,"observation")+(n===1?" qualifies.":" qualify.");
    } else if(t.candidate!==local.request.operation) {
      why="The observations give the receiver a reason to "+act(t.candidate)+". "+actor+" has asked to "+goal+" instead. "+
          (t.permission==="inapplicable"?"The existing permission applies only under the opposite condition.":"The receiver must resolve this mismatch before it checks permission.");
    } else if(t.permission==="missing") why="The evidence justifies the request to "+goal+". The receiver has no record that the requester has permission.";
    else why=group(t[side])+(n===1?" justifies":" justify")+" the request to "+goal+". The receiver has checked that the requester has permission.";
    if(!local.request.current) why+=" The application has marked the observations as out of date, so EAGER must hold the request.";
    const control={
      hold:"EAGER keeps the request at the receiving station. The controller has no request to consider.",
      review:"EAGER can now pass the request to the controller. The controller has yet to respond.",
      clear:"The simulated controller approves the request. This demonstration sends no command to equipment.",
      veto:"The simulated controller refuses the request, even though the evidence and permission checks passed."
    }[t.status];
    const label={hold:"EAGER holds the request",review:"The request qualifies for review",clear:"The controller approves",veto:"The controller refuses"}[t.status];
    const input=latest ? report(latest,actual-1) : "The receiver has not received any reports. Add an observation below or advance to the first report.";
    function vStory(){
      const original=({pressure_ok:"inspect",seal_intact:"reinspect",aisle_free:"dispatch",temperature_ok:"store",sharp:"expose"})[p.assumption];
      return original===local.request.operation?opt[1]:
        actor+" now asks to "+goal+". The receiver needs "+count(k,"different observation")+" that "+
        requirement+" the condition that "+condition+".";
    }
    return {actor,goal,why,control,label,input,condition,source,act,report,
      request:actor+" asks the receiving computer to consider whether to "+goal+".",
      headline:opt ? (local.request.operation===({pressure_ok:"inspect",seal_intact:"reinspect",aisle_free:"dispatch",temperature_ok:"store",sharp:"expose"})[p.assumption]?opt[0]:"Can the receiver refer the request to "+goal+"?") : "How does EAGER review this request?",
      story:opt ? vStory() : actor+" wants to "+goal+". The receiving computer runs EAGER. It checks whether "+condition+" using the reports it has received.",
      kind:opt?.[6]??"custom",
      policy:"The receiver checks whether "+condition+". If "+count(k,"distinct observation")+
        (k===1?" confirms":" confirm")+" this condition, the procedure calls for the operator to "+act(p.operation)+
        ". If the same number of observations contradict the condition, the alternative is to "+act(p.recovery)+". Any disagreement blocks both options.",
      stage:latest && ["same acquisition","redelivery"].includes(t.steps.at(-1)) ?
        source(latest)+" sent another report about observation "+latest.acquisition+". EAGER has already counted that observation.":
        latest ? source(latest)+(latest.value===null?
          " sent report "+latest.report+" about observation "+latest.acquisition+". "+
          ({support:"The source says the condition holds.",violate:"The source says the condition fails.",unknown:"The source cannot tell whether the condition holds."})[latest.verdict]:
          " reports "+latest.value+" "+latest.unit+" for observation "+latest.acquisition+"."):
        "The receiver is waiting for the first report."
    };
  }
  function icon(kind,row,local,t) {
    const gauge=kind==="pressure"&&row?.value!=null;
    const angle=gauge?Math.max(-115,Math.min(115,(row.value-60)*1.9)):0;
    const a=angle*Math.PI/180;
    const lens=kind==="telescope"?"<path d='M55 47L40 78M55 47L70 78M55 47V77'/><g transform='rotate(-28 56 37)'><rect x='20' y='23' width='62' height='26' rx='5' fill='#a9e5d3'/><path d='M82 19V53M20 36H9'/></g><path d='M102 9V31M91 20H113M96 14L108 26M108 14L96 26'/>":
      kind==="warehouse"?"<path d='M14 12H40V75H14ZM80 12H106V75H80ZM14 32H40M80 32H106M14 53H40M80 53H106'/><path d='M60 72V24L52 33M60 24L68 33' stroke='#096656'/>":
      kind==="cold"?"<path d='M27 50V19a8 8 0 1 1 16 0V50a15 15 0 1 1-16 0' fill='white'/><path d='M35 30V62' stroke='#921c40' stroke-width='6'/><path d='M81 18V68M58 30L104 56M58 56L104 30M74 25L81 32L88 25M74 61L81 54L88 61'/>":
      kind==="camera"?"<rect x='20' y='25' width='78' height='49' rx='9' fill='#d5ece6'/><path d='M38 25L44 13H70L78 25'/><circle cx='59' cy='49' r='17' fill='white'/><circle class='pulse' cx='59' cy='49' r='8' fill='#096656'/>":
      kind==="pressure"?`<circle cx="58" cy="40" r="33" fill="white"/><path d="M34 49A26 26 0 0 1 74 20" stroke="#0e7965" stroke-width="5"/><path d="M77 23A26 26 0 0 1 82 50" stroke="#992646" stroke-width="5"/><path d="M58 73V82M42 82H74"/><g class="needle"><path d="M58 40L${58+25*Math.sin(a)} ${40-25*Math.cos(a)}" stroke="#922445" stroke-width="4"/></g><circle cx="58" cy="40" r="4" fill="#17384c"/>`:
      "<rect x='19' y='15' width='78' height='58' rx='8' fill='white'/><path d='M28 50H39L50 28L61 63L72 42H88'/>";
    const n=new Set([...t.support,...t.violate]).size;
    const art={
      requester:"<circle cx='43' cy='27' r='15' fill='#ffe1bc'/><path d='M16 75V66Q16 45 43 45Q70 45 70 66V75Z' fill='#a9e5d3'/><g class='paper'><rect x='64' y='22' width='38' height='50' rx='4' fill='white'/><path d='M72 34H94M72 44H94M72 54H85'/></g>",
      receiver:`<rect x="19" y="9" width="82" height="60" rx="8" fill="#f8fffe"/><path d="M60 69V79M39 79H81"/><g class="pulse"><circle cx="40" cy="26" r="6" fill="#98d7c5"/><circle cx="40" cy="52" r="6" fill="#98d7c5"/><path d="M46 26L65 40L46 52"/><rect x="65" y="28" width="26" height="24" rx="4" fill="#17384c"/><text x="78" y="45" text-anchor="middle" font-size="15" stroke="none" fill="white">${n}</text></g>`,
      controller:`<rect x="27" y="12" width="66" height="63" rx="10" fill="white"/><path d="M38 60H82"/><circle cx="60" cy="36" r="15" fill="${({hold:"#dfe6eb",review:"#ffd99c",veto:"#ffb4bd",clear:"#a9e5d3"})[t.status]}"/>${t.status==="clear"?"<path d='M53 36L58 41L68 30'/>":t.status==="veto"?"<path d='M54 30L66 42M66 30L54 42'/>":t.status==="review"?"<path d='M60 26V36L66 39'/>":"<path d='M53 36H67'/>"}`
    };
    return `<svg viewBox="0 0 120 88" aria-hidden="true" fill="none" stroke="#19374a" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.7">${art[kind]??lens}</svg>`;
  }
  function show(local,t,v) {
    const rows=local.graph.rows,latest=rows.at(-1);
    $("question").textContent=v.headline;
    $("story").textContent=v.story;
    $("rule").textContent=v.policy;
    $("status").textContent=v.label;
    $("why").textContent=v.why+" "+v.control;
    $("roles").replaceChildren();
    const people=[
      ["requester",v.actor,v.request,"The requester names the operation to consider. A request alone gives the controller no permission to perform it."],
      [v.kind,latest?v.source(latest):"The source",v.stage,v.input],
      ["receiver","EAGER at the receiver",v.why,"The receiver sees the reports delivered so far, its own procedure, the requester’s local permissions and the freshness flag. It cannot see an observation that has never been reported."],
      ["controller","The controller",v.control,"In an application, the controller has its own checks. You can simulate its response in the review panel below. EAGER ignores that response whenever an earlier check fails."]
    ];
    people.forEach(([k,title,body,detail],i)=>{
      const a=document.createElement("article");
      a.className="participant";
      a.innerHTML=icon(k,latest,local,t)+"<h3>"+safe(title)+"</h3><p>"+safe(body)+"</p><details><summary>"+["What does the requester supply?","How did EAGER read this report?","What can EAGER see?","Who makes the final choice?"][i]+"</summary><p>"+safe(detail)+"</p></details>";
      $("roles").append(a);
    });
    $("handoff").innerHTML='<span>Reports received</span><b>'+rows.length+'</b><span class="rail"><i></i></span><span>EAGER</span><span class="rail '+(t.status==="hold"?"blocked":"")+'"><i></i></span><span>'+(t.status==="hold"?"Request withheld":"Controller review")+'</span>';
    $("deliveryText").textContent=v.input;
    $("live").textContent=v.stage+" "+v.label+". "+v.why;
  }
  return {show,explain};
})();

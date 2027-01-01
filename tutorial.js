"use strict";
(() => {
  if(location.hash==="#telescope"){location.replace("playground.html#telescope");return}
  const el=id=>document.getElementById(id);
  const frames=JSON.parse(el("recording").textContent);
  const steps=[...document.querySelectorAll(".progress button")];
  const titles=["Define the pressure limit","Record who may request an inspection",
    "Submit a reading of 87 kPa","Send a second report about the same reading","Submit a new reading of 91 kPa"];
  const notes=[
    "You tell EAGER how to interpret a reading. Pressure at or below 80 kPa satisfies the rule. A higher reading counts against it. The script has supplied no measurements yet.",
    "Your program records the supervisor’s permission to request an inspection. EAGER still requires two distinct readings above the limit. Permission alone is insufficient.",
    "The gauge measured 87 kPa. Your script calls this measurement A and sends it in report r1. EAGER returns hold because only one measurement exceeds the limit.",
    "Report r2 refers to A again. EAGER recognizes the same acquisition, meaning the gauge took no new measurement. The program must still wait.",
    "Report r3 describes measurement B. EAGER now has two high readings and the required permission. It returns review. Your script can ask the controller for approval. No controller has been called."
  ];
  const ns="http://www.w3.org/2000/svg";
  const ink="#17334b",teal="#076954",wine="#952144";
  let index=0, timer=null;
  function diagram(frame) {
    const drawing=document.createElementNS(ns,"svg");
    drawing.setAttribute("viewBox","0 0 710 183");
    drawing.setAttribute("role","img");
    drawing.setAttribute("aria-label",notes[index]);
    function shape(tag,attrs,value,parent=drawing){
      const node=document.createElementNS(ns,tag);
      for(const [a,b] of Object.entries(attrs))node.setAttribute(a,b);
      if(value!==null)node.textContent=value;
      parent.appendChild(node);return node;
    }
    const text=(x,y,value,size=15,color=ink,weight=550,parent=drawing)=>
      shape("text",{x,y,fill:color,"font-size":size,"text-anchor":"middle","font-weight":weight},value,parent);
    const box=(x,y,w,h,fill,stroke,parent=drawing)=>
      shape("rect",{x,y,width:w,height:h,rx:8,fill,stroke,"stroke-width":1.4},null,parent);
    function arrow(x,y,X,Y,label,fresh=false){
      const d="M"+x+" "+y+" C"+((x+X)/2)+" "+y+" "+((x+X)/2)+" "+Y+" "+(X-6)+" "+Y;
      shape("path",{d,fill:"none",stroke:teal,"stroke-width":1.7},null);
      shape("path",{d:"M"+(X-9)+" "+(Y-4)+"l8 4-8 4Z",fill:teal},null);
      if(label)text((x+X)/2,(y+Y)/2-9,label,13,teal);
      if(fresh && el("motion").checked){
        const dot=shape("circle",{r:5,fill:wine,cx:0,cy:0},null);
        shape("animateMotion",{path:d,dur:"1.1s",repeatCount:"1",fill:"freeze"},null,dot);
        shape("animate",{attributeName:"opacity",values:"0;1;1;0",dur:"1.1s",fill:"freeze"},null,dot);
      }
    }
    if(el("scene").clientWidth<555){
      drawing.setAttribute("viewBox","0 0 330 190");
      if(index<2) {
        const pair=index===0?[["Pressure ≤ 80 kPa","The reading meets the requirement."],
          ["Pressure > 80 kPa","The reading exceeds the limit."]]:
          [["The supervisor may request inspection.","The script records this permission."],
           ["Two high readings are required.","EAGER checks the reports you supply."]];
        pair.forEach(([title,note],i)=>{
          box(6,8+91*i,318,79,i?"#fff":"#e1f3eb",i?"#94aab7":teal);
          text(165,39+91*i,title,14,ink,650);
          text(165,63+91*i,note,13);
        });
      }else{
        text(77,17,"Reports",14);
        text(257,17,"Measurements",14);
        const ys=frame.rows.length===1?[81]:frame.rows.length===2?[52,106]:[42,82,122];
        const target=frame.ids.length===1?[81]:[60,116];
        frame.rows.forEach((r,i)=>{
          const y=ys[i];
          box(7,y-16,124,32,"#fff",i===frame.rows.length-1?wine:"#95a8b7");
          text(69,y+5,r.report+" · "+r.value+" kPa",14);
          arrow(131,y,201,target[frame.ids.indexOf(r.acquisition)],"",i===ys.length-1);
        });
        frame.ids.forEach((id,i)=>{
          box(201,target[i]-17,122,34,"#e1f3eb",teal);
          text(262,target[i]+5,id+" · "+frame.rows.find(r=>r.acquisition===id).value+" kPa",14,teal,650);
        });
        box(7,148,316,36,ink,ink);
        text(165,171,"EAGER counts "+frame.ids.length+" of 2 and returns "+frame.status+".",14,"white");
      }
      if(index===0 && el("motion").checked) drawing.classList.add("intro");
    el("scene").replaceChildren(drawing);
      return;
    }
    if(index===0){
      text(355,32,"The script defines a rule for the gauge readings.",18);
      shape("rect",{x:60,y:73,width:470,height:18,fill:"#8ad4bd",rx:5},null);
      shape("rect",{x:530,y:73,width:120,height:18,fill:"#e7a4ae",rx:5},null);
      shape("path",{d:"M530 55V106",stroke:ink,"stroke-width":2},null);
      text(530,51,"80 kPa",15);text(272,122,"At or below the limit",16,teal);
      text(599,122,"Above the limit",15,wine);
      text(272,147,"The reading supports the condition.",14);
      text(599,147,"It violates the condition.",14);
    }else if(index===1){
      box(15,44,163,91,"#fff","#9db1be");
      shape("circle",{cx:96,cy:71,r:12,fill:"#d9ebe9",stroke:ink,"stroke-width":2},null);
      shape("path",{d:"M73 100Q74 85 96 85Q118 85 119 100",fill:"#b5ded3",stroke:ink,"stroke-width":2},null);
      text(96,121,frame.proposer,16);
      arrow(178,89,284,89,"may request",true);
      box(284,44,151,91,"#fff","#9db1be");
      text(360,80,"Operation",14);text(360,107,frame.grant,20,wine);
      arrow(435,89,535,89,"requires");
      box(535,44,159,91,"#e1f3eb",teal);
      text(614,80,frame.minimum+" readings",17,teal);text(614,105,"above 80 kPa",16);
    }else{
      text(90,21,"Reports received",15);text(350,21,"Distinct measurements",15);text(618,21,"EAGER returns",15);
      const ys=frame.rows.length===1?[94]:frame.rows.length===2?[62,128]:[48,99,150];
      const coords=frame.ids.length===1?[94]:[71,145];
      frame.rows.forEach((row,i)=>{
        const y=ys[i],last=i===frame.rows.length-1;
        const group=shape("g",{class:last?"newdata":""},null);
        box(19,y-19,142,38,last?"#fff0ef":"#fff",last?wine:"#90a8b5",group);
        text(90,y+5,row.report+"  ·  "+row.value+" "+row.unit,15,ink,600,group);
        const dest=coords[frame.ids.indexOf(row.acquisition)];
        arrow(161,y,277,dest,"",last);
        text(209,y+(dest<y?17:-12),"describes",12,teal);
      });
      frame.ids.forEach((id,i)=>{
        const row=frame.rows.find(r=>r.acquisition===id),y=coords[i];
        box(277,y-24,148,48,"#e1f3eb",teal);
        text(351,y+5,id+"  ·  "+row.value+" "+row.unit,16,teal,650);
        arrow(425,y,542,96,"");
      });
      text(481,49,"EAGER counts",13,teal);text(481,66,frame.ids.length+" of "+frame.minimum,14,teal);
      const group=shape("g",{class:"outcome"},null);
      box(542,51,151,90,ink,ink,group);
      text(617,92,frame.status,23,"white",650,group);
      text(617,118,frame.status==="review"?"Ask the controller":"Wait for evidence",14,"#c5ede0",550,group);
    }
    if(index===0 && el("motion").checked) drawing.classList.add("intro");
    el("scene").replaceChildren(drawing);
  }
  function pause(){
    clearTimeout(timer);timer=null;
    el("play").textContent=index===4?"↻ Replay":index?"▶ Resume":"▶ Play example";
  }
  function show(i){
    index=i;const frame=frames[i];
    el("heading").textContent=titles[i];
    el("explanation").textContent=notes[i];
    el("call").textContent=frame.code;
    el("output").textContent=frame.output;
    el("output").scrollTop=el("call").scrollTop=el("call").scrollLeft=0;
    el("position").textContent=(i+1)+" of 5";
    el("back").disabled=i===0;el("next").disabled=i===4;
    steps.forEach((b,j)=>b.setAttribute("aria-pressed",String(i===j)));
    diagram(frame);
    if(i===4)pause();
  }
  function reveal(){
    const movie=el("frame").closest(".movie");
    const rect=movie.getBoundingClientRect();
    if(rect.top<0 || rect.bottom>innerHeight)movie.scrollIntoView({block:"start",behavior:"instant"});
  }
  function step(i){show(i);pause();reveal()}
  function run(){
    el("play").textContent="Ⅱ Pause";
    timer=setTimeout(()=>{show(index+1);if(index<4)run()},9000);
  }
  steps.forEach((b,i)=>b.onclick=()=>step(i));
  el("play").onclick=()=>{if(timer){pause();return}if(index===4)show(0);else diagram(frames[index]);reveal();run()};
  el("back").onclick=()=>step(Math.max(0,index-1));
  el("next").onclick=()=>step(Math.min(4,index+1));
  el("motion").checked=!matchMedia("(prefers-reduced-motion: reduce)").matches;
  el("motion").onchange=()=>{el("frame").classList.toggle("still",!el("motion").checked);diagram(frames[index])};
  document.addEventListener("visibilitychange",()=>{if(document.hidden)pause()});
  el("frame").classList.toggle("still",!el("motion").checked);
  window.addEventListener("resize",()=>diagram(frames[index]));
  show(0);
})();

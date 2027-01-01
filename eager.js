// Interactive companion to EAGER, combined state counts and Study 4. All examples use stable validation.
(() => {
  const el = id => document.getElementById('eg'+id);
  const fmt = x => x.toLocaleString('en-US');
  function bars(id, rows, max) {
    const panel = el(id);
    if (!panel.childElementCount) {
      for (const [label] of rows) {
        const line = document.createElement('div');
        line.innerHTML = '<div><span></span><strong></strong></div><div class="egRail"><i></i></div>';
        line.querySelector('span').textContent = label;
        panel.append(line);
      }
    }
    rows.forEach(([, value], i) => {
      const line = panel.children[i];
      line.querySelector('strong').textContent = fmt(value);
      line.querySelector('i').style.width = 100 * value / max + '%';
    });
  }
  function count() {
    const n = +el('N').value;
    const k = Math.min(n, +el('K').value);
    for (const option of el('K').options) option.disabled = +option.value > n;
    el('K').value = k;
    let term = 1, s = 1;
    for (let i=1; i<k; ++i) { term *= (n-i+1)/i; s += term; }
    bars('Counts',[['Alignment alone',2+2*s],['Joint selection',2+4*s],['Both answers',2+6*s]],44);
    el('Delta').textContent = 'The extra ' + 2*s + ' states preserve alignment when the bracing recommendations disagree.';
  }
  el('N').onchange = el('K').onchange = count;
  count();
  function review(b) {
    el('Records').replaceChildren();
    for (const full of [true,false]) {
      const record = document.createElement('div');
      const reports = full ? [['A','00'],['A','11']] : [['A','11']];
      if (b) reports.push(['B', b]);
      const answer = width => {
        const votes = new Set(reports.map(([,v])=>v.slice(0,width)));
        return votes.size===1 && new Set(reports.map(([id])=>id)).size>=2 ? [...votes][0] : null;
      };
      const align = answer(1), joint = answer(2);
      record.innerHTML = '<h3>'+(full?'EAGER':'Last report only')+'</h3><div class="egStream">'+
        reports.map(([id,v])=>'<span>'+id+' · '+v+'</span>').join('')+'</div><div>Alignment <strong>'+(align?'Realign':'Hold')+
        '</strong></div><div>Joint choice <strong>'+(joint?'Realign + brace':'Hold')+'</strong></div>';
      el('Records').append(record);
    }
    el('Why').textContent = !b ? 'Both hold. EAGER detects a conflict. The shortened record lacks a second acquisition.' :
      b==='11' ? 'The shortened record now admits both interventions. The original conflict still blocks both answers in EAGER.' :
      'The shortened record now supports alignment alone. Its two reports disagree on bracing. EAGER still holds on both queries.';
    for (const button of el('Steps').children) button.setAttribute('aria-pressed',String(button.dataset.add===b));
  }
  for (const button of el('Steps').children) button.onclick=()=>review(button.dataset.add);
  review('');
  // Counts are per direction against the same delivered-evidence reference (submission Table 1, reader Table 2).
  const rules = [
    ['Complete exchange',0,0,'The receiver validates report IDs across both records before checking scope and counting distinct acquisitions.'],
    ['Rename sender identifiers',564,492,'A new sender namespace can hide duplicate observations and disputed report identifiers.'],
    ['Collapse acquisition IDs',4148,2444,'One shared sender ID merges distinct observations and can obscure overlap with the receiver.'],
    ['Assume current attempt',660,7960,'Overwriting the attempt can make stale evidence appear current or introduce a conflicting report.'],
    ['Keep last report only',24924,0,'For each acquisition, retaining only the last eligible report can erase a disagreement.'],
    ['Sum local counts',540,0,'An acquisition shared by two agents can count twice.'],
    ['Take the maximum',0,900,'Distinct acquisitions split between agents can meet the threshold only after union.'],
    ['Validate IDs locally',168,492,'Checking each record in isolation can conceal incompatible uses of the same report ID.']
  ];
  rules.forEach(([name],i)=>el('Rule').add(new Option(name,i)));
  const keys=['exact','rename','collapse','default_attempt','last_wins','sum','max','local_only'];
  const timings=[3.69,3.83,2.55,2.58,3.70,3.61];
  function compare() {
    const index=+el('Rule').value;
    const filters=['Overlap','Delivery','Query'].map(k=>el(k).value);
    const totals=keys.map(()=>[0,0,0,0]);
    for(const [o,c,m,q,n,a,p,f] of EAGER_STUDY4) {
      if (filters.some((v,i)=>v && v!==[o,c,q][i])) continue;
      const t=totals[keys.indexOf(m)];
      t[0]+=n; t[1]+=a; t[2]+=p; t[3]+=f;
    }
    const [n,admitted,fp,fn]=totals[index];
    const route=el('Route');
    el('Desc').textContent=rules[index][3];
    el('Population').textContent=route.value+' · '+fmt(n)+' decisions';
    bars('Errors',[['False admissions',fp],['Missed admissions',fn]],Math.max(1,...totals.flatMap(t=>t.slice(2))));
    el('Total').textContent=fmt(n-fp-fn)+' decisions agree with centralized review. The reference admitted '+fmt(admitted)+' and withheld '+fmt(n-admitted)+'.';
    el('Time').textContent='Original median elapsed time for the entire route under complete exchange · '+timings[route.selectedIndex].toFixed(2)+' ms (288 transfers).';
  }
  for (const id of ['Rule','Delivery','Overlap','Query','Route']) el(id).onchange=compare;
  compare();
  el('Copy').onclick=async()=>{
    try { await navigator.clipboard.writeText(el('Cmd').textContent); el('Copy').textContent='Copied'; }
    catch { const range=document.createRange(); range.selectNodeContents(el('Cmd')); const sel=window.getSelection(); sel.removeAllRanges(); sel.addRange(range); el('Copy').textContent='Selected'; }
    setTimeout(()=>el('Copy').textContent='Copy',2400);
  };
})();

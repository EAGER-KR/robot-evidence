// Interactive companion to EAGER, Theorem 1 and Study 4. All examples use stable validation.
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
  // Counts are per direction against the same delivered-evidence reference (Table 2).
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
  function compare() {
    const [,fp,fn,detail] = rules[+el('Rule').value];
    el('Desc').textContent=detail;
    bars('Errors',[['False admissions',fp],['Missed admissions',fn]],24924);
    el('Total').textContent = fmt(369024-fp-fn)+' decisions agree with centralized review. The reference admitted 24,860 and withheld 344,164.';
  }
  el('Rule').onchange=compare;
  compare();
  el('Copy').onclick=async()=>{
    try { await navigator.clipboard.writeText(el('Cmd').textContent); el('Copy').textContent='Copied'; }
    catch { const range=document.createRange(); range.selectNodeContents(el('Cmd')); const sel=window.getSelection(); sel.removeAllRanges(); sel.addRange(range); el('Copy').textContent='Selected'; }
    setTimeout(()=>el('Copy').textContent='Copy',2400);
  };
})();

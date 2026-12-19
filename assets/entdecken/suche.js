(() => {
  const form=document.querySelector('#search-form'), input=document.querySelector('#search-input');
  const results=document.querySelector('#search-results'), status=document.querySelector('#search-status');
  const topics=document.querySelector('#search-topics');
  const normalize=s=>s.toLowerCase().replace(/ß/g,'ss').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  let data=null, failed=false;
  const initial=new URLSearchParams(location.search).get('q')||'';
  input.value=initial;
  function render(){
    const q=input.value.trim(), words=normalize(q).split(/\s+/).filter(Boolean);
    results.replaceChildren(); topics.hidden=!!q;
    if(!q){status.textContent='Wähle ein Thema oder gib einen Suchbegriff ein.';return;}
    if(failed){status.textContent='Die Suche konnte gerade nicht geladen werden. Die Themenübersicht ist über Kategorien erreichbar.';return;}
    if(!data){status.textContent='Suche wird geladen …';return;}
    const ranked=data.map(item=>{
      const name=normalize(item.name), hay=name+' '+normalize(item.topic);
      if(!words.every(w=>hay.includes(w)))return null;
      return {item,score:(name===normalize(q)?10:0)+(item.kind==='Thema'?3:0)+(words.every(w=>name.includes(w))?2:0)};
    }).filter(Boolean).sort((a,b)=>b.score-a.score);
    status.textContent=ranked.length ? ranked.length+' Treffer'+(ranked.length>60?' · Die ersten 60 werden angezeigt.':'') : 'Keine Treffer. Versuche einen anderen Suchbegriff.';
    for(const {item} of ranked.slice(0,60)){
      const li=document.createElement('li'), a=document.createElement('a'), meta=document.createElement('small');
      a.href=item.url;meta.textContent=item.kind+(item.kind==='Produkt'?' · '+item.topic:'');
      a.append(meta,document.createTextNode(item.name));li.append(a);results.append(li);
    }
  }
  input.addEventListener('input',render);
  form.addEventListener('submit',e=>{
    e.preventDefault();const url=new URL(location.href);
    if(input.value.trim())url.searchParams.set('q',input.value.trim());else url.searchParams.delete('q');
    history.replaceState(null,'',url);render();
  });
  window.addEventListener('popstate',()=>{input.value=new URLSearchParams(location.search).get('q')||'';render();});
  render();
  fetch('/andreasstehmann-links/assets/entdecken/index.json').then(r=>{if(!r.ok)throw Error();return r.json();}).then(d=>{data=d;render();}).catch(()=>{failed=true;render();});
})();

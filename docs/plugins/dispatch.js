(()=>{
 const id=document.body.dataset.plugin;
 if(!/^[a-z0-9]+mos$/.test(id))return;
 const origin='https://github.com/Mortenskj/epismos-releases';
 const endpoint='https://raw.githubusercontent.com/Mortenskj/epismos-releases/main/docs/catalog.json';
 const status=document.getElementById('package-state');
 const buttons=document.querySelectorAll('[data-get]');
 const notice=text=>{if(status)status.textContent=text};
 let seq=0;
 async function check(download=false){
  const turn=++seq;
  buttons.forEach(el=>el.disabled=true);
  buttons.forEach(el=>el.hidden=true);
  notice('Checking the release record…');
  try{
   const r=await fetch(endpoint,{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(7000)});
   if(!r.ok)throw Error();
   const doc=await r.json(),entry=doc.plugins[id];
   if(turn!==seq)return;
   if(doc.schema!==1||!entry)throw Error();
   if(entry.status!=='stable')buttons.forEach(el=>el.hidden=true);
   if(entry.status==='candidate')return notice('A preview has been offered separately. No stable edition is listed here.');
   if(entry.status==='none')return notice('Not out for download yet.');
   const v=entry.version;
   if(entry.status!=='stable'||!/^\d+\.\d+\.\d+$/.test(v)||!/^[a-f0-9]{64}$/.test(entry.sha256)||entry.file!==id+'-'+v+'.zip')throw Error();
   const tag=id+'-v'+v;
   const zip=origin+'/releases/download/'+tag+'/'+entry.file;
   notice('Version '+v+' · '+entry.clients);
   const hash=document.getElementById('package-hash');
   if(hash)hash.textContent='SHA-256 of the ZIP: '+entry.sha256;
   buttons.forEach(el=>{el.hidden=false;el.disabled=false});
   if(download)location.assign(zip)
  }catch{if(turn===seq)notice('Availability could not be checked. See GitHub for release information.')}
 }
 for(const el of buttons)el.addEventListener('click',()=>check(true));
 // Reached from the field guide: go back to the page the reader came from, not to the guide's front page.
 document.querySelector('a[data-back]')?.addEventListener('click',e=>{
  if(document.referrer.startsWith('https://fieldguide.epismos.com/')&&history.length>1){e.preventDefault();history.back()}
 });
 window.addEventListener('pageshow',()=>check());
})();

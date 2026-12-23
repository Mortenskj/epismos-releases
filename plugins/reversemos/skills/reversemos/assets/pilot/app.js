/* reverseMOS component pilot — Copyright 2026 Morten Oxholm Skjærbæk. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const announce = text => { $('status').textContent = text; };
  if (!window.SVG) {
    announce('The SVG library could not load. Keep the vendor folder beside this page.');
    document.querySelectorAll('button,input').forEach(el => { el.disabled = true; });
    return;
  }
  const defaults = {version:1,title:'A useful next step',accent:'#c86b45',radius:20,x:160};
  let state = {...defaults};
  const drawing = SVG().addTo('#canvas').size(640,360).viewbox(0,0,640,360);
  drawing.attr({role:'img','aria-label':'Editable component card'});
  drawing.rect(640,360).fill('#e8e6dd');
  const card = drawing.group().id('component');
  const surface = card.rect(320,180).fill('#152125').id('surface');
  const accent = card.rect(40,4).move(24,24).id('card-accent');
  card.plain('A MOS WORKFLOW').font({family:'Arial, sans-serif',size:11,weight:500}).fill('#b8c3bf').move(24,46);
  const title = card.plain(state.title).font({family:'Arial, sans-serif',size:28,weight:500}).fill('#ffffff').move(24,76).id('card-title');
  card.plain('Keep what works. Make it useful.').font({family:'Arial, sans-serif',size:13}).fill('#c1c8c5').move(24,137);

  function render(syncInputs=false) {
    card.attr('transform',`translate(${state.x} 90)`);
    surface.radius(state.radius);
    accent.fill(state.accent);
    title.text(state.title).font('size',28);
    const width = title.bbox().width;
    if (width > 272) title.font('size',28*272/width);
    title.move(24,76);
    $('radius-value').value=state.radius;
    $('x-value').value=state.x;
    if (syncInputs) for (const key of ['title','accent','radius','x']) $(key).value=state[key];
  }
  function validate(value) {
    if (!value || typeof value!=='object' || Array.isArray(value) ||
        Object.keys(value).sort().join(',')!=='accent,radius,title,version,x' ||
        value.version!==1 || typeof value.title!=='string' || value.title.length>32 ||
        typeof value.accent!=='string' || !/^#[0-9a-fA-F]{6}$/.test(value.accent) ||
        !Number.isFinite(value.radius) || value.radius<0 || value.radius>40 ||
        !Number.isFinite(value.x) || value.x<40 || value.x>280) {
      throw new Error('This is not a valid reverseMOS card project.');
    }
    return {version:1,title:value.title,accent:value.accent,radius:value.radius,x:value.x};
  }
  for (const key of ['title','accent','radius','x']) $(key).addEventListener('input',event => {
    state[key]=['radius','x'].includes(key)?Number(event.target.value):event.target.value;
    render(); announce('Updated. Export the SVG or save the project to keep your changes.');
  });
  function download(text,type,name) {
    const url=URL.createObjectURL(new Blob([text],{type}));
    const link=document.createElement('a'); link.href=url;link.download=name;
    document.body.appendChild(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
    announce('Download requested. Check your browser downloads.');
  }
  $('export').addEventListener('click',()=>download(drawing.svg(),'image/svg+xml','reverseMOS-card.svg'));
  $('save').addEventListener('click',()=>download(JSON.stringify(state,null,2),'application/json','reverseMOS-card.json'));
  $('open').addEventListener('click',()=>$('file').click());
  $('file').addEventListener('change',async event=>{
    const file=event.target.files[0]; if(!file)return;
    try {
      if(file.size>16384)throw new Error('Project file is too large (maximum 16 KB).');
      const candidate=validate(JSON.parse(await file.text()));
      state=candidate;render(true);announce('Project opened. You can keep editing.');
    } catch(error) {announce(`Could not open project. Current card kept. ${error.message}`);}
    finally {event.target.value='';}
  });
  $('reset').addEventListener('click',()=>{state={...defaults};render(true);announce('Component reset.');});
  render(true);
})();

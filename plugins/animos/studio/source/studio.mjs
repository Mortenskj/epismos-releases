// aniMOS Studio v0.1. A local, model-free scene editor built around one immutable MOS SVG path.
// Three.js r187 is vendored from the published aniMOS plugin; do not mix core/addon revisions.
const $ = id => document.getElementById(id);
const BOUNCE = "M 62,368 C 91,368 97,361 108,330 C 124,283 139,106 177,106 C 221,106 223,330 249,357 C 279,392 281,228 313,228 C 340,228 340,344 359,345 C 380,343 342,195 356,153 C 361,138 367,122 373.06,116.06 C 391.80,97.31 422.20,97.31 440.94,116.06 C 459.69,134.80 459.69,165.20 440.94,183.94 C 422.20,202.69 391.80,202.69 373.06,183.94 C 354.31,165.20 354.31,134.80 373.06,116.06";
const DEFAULT = Object.freeze({speed:1, height:1, weight:1, depth:.35, light:1, camera:'front', grid:false});
const PRESETS = {
  original:{...DEFAULT},
  cinematic:{speed:.80,height:1.15,weight:1.06,depth:.80,light:.84,camera:'hero',grid:false},
  sculptural:{speed:.68,height:1.03,weight:1.48,depth:.60,light:1.28,camera:'hero',grid:false}
};
const LIMITS = {speed:[.35,2.2],height:[.55,1.5],weight:[.55,1.65],depth:[0,1],light:[.35,1.75]};
const DURATION=3.4;
const motionPreference=window.matchMedia('(prefers-reduced-motion: reduce)');
let state={...DEFAULT};let progress=1, playing=false, hasWebGL=false, reducedMotion=motionPreference.matches;
let T=null,renderer=null,scene=null,camera=null,line=null,glow=null,ball=null,curve=null,grid=null,world=null,hemi=null,keyLight=null,rimLight=null;
let raf=0,lastTick=null,lastFpsTick=null,frameCounter=0,angleX=0,angleY=0,desiredX=0,desiredY=0,pointerDown=false,lastPointerX=0,lastPointerY=0;
let dirtyGeometry=false,dirtyFrame=true,activePreset='original',fps=0;
let pendingStatusId=0;
const viewTargets={front:[.02,.02],hero:[.50,.13],side:[1.13,.15]};
function clamp(val,min,max){return Math.max(min,Math.min(max,val));}
function num(v){return Number(v);}
function status(msg,kind='normal'){$('sceneMessage').textContent=msg;const box=$('parserMessage');if(kind==='error'){box.textContent=msg;box.classList.add('error');}else if(kind==='parsed'){box.textContent=msg;box.classList.remove('error');}}
function showDuration(){
  const input=$('durationSeconds');
  const duration=DURATION/state.speed;
  // Keep boundary speeds valid even when their reciprocals repeat.
  const rounded=Number(duration.toFixed(4));
  input.value=String(rounded < Number(input.min) || rounded > Number(input.max) ? duration : rounded);
}
function updateControls(){
  const attrs={speed:['speedRange','speedOutput',v=>v.toFixed(2)+'×'],height:['heightRange','heightOutput',v=>Math.round(v*100)+'%'],weight:['weightRange','weightOutput',v=>v.toFixed(2)+'×'],depth:['depthRange','depthOutput',v=>Math.round(v*100)+'%'],light:['lightRange','lightOutput',v=>Math.round(v*100)+'%']};
  for(const [k,[control,output,format]] of Object.entries(attrs)){$(control).value=state[k];$(output).textContent=format(state[k]);}
  $('gridToggle').checked=state.grid;
  document.querySelectorAll('[data-camera]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.camera===state.camera)));
  for(const btn of document.querySelectorAll('[data-preset]'))btn.classList.toggle('active',btn.dataset.preset===activePreset);
  $('timelineSlider').value=Math.round(progress*1000);
  const duration=DURATION/state.speed;
  if(document.activeElement!==$('durationSeconds'))showDuration();
  $('timeLabel').textContent=`${(progress*duration).toFixed(2)} / ${duration.toFixed(2)} s`;
  $('playBtn').innerHTML=playing?'Ⅱ <span>Pause</span>':'▶ <span>Afspil</span>';
  $('playBtn').setAttribute('aria-label',playing?'Sæt animationen på pause':'Afspil animationen');
}
function setState(next,caption){
  if(Object.hasOwn(next,'speed') && playing)advancePlayback(performance.now());
  const original={...state};
  for(const [k,range] of Object.entries(LIMITS))if(Object.hasOwn(next,k))state[k]=clamp(Number(next[k]),range[0],range[1]);
  if(['front','hero','side'].includes(next.camera))state.camera=next.camera;
  if(typeof next.grid==='boolean')state.grid=next.grid;
  const geometryChanged=['height','weight','depth'].some(k=>state[k]!==original[k]);
  if(geometryChanged)dirtyGeometry=true;
  if(state.camera!==original.camera&&viewTargets[state.camera]){[desiredX,desiredY]=viewTargets[state.camera]}
  if(grid)grid.visible=state.grid;
  if(hemi)hemi.intensity=state.light*.9;
  if(keyLight)keyLight.intensity=state.light*38;
  if(rimLight)rimLight.intensity=state.light*19;
  if(renderer)renderer.toneMappingExposure=1.14+state.light*.19;
  if(caption)status(caption);
  const samePreset=Object.entries(PRESETS).find(([key,s])=>Object.keys(DEFAULT).every(k=>s[k]===state[k]));
  activePreset=samePreset?.[0]||'';
  updateControls();schedule();return {...state};
}
function setProgress(value,doPause=true){progress=clamp(Number(value)||0,0,1);if(doPause)playing=false;updateControls();schedule();}
function setPlaying(play){if(reducedMotion&&play){status('Reduceret bevægelse er slået til i dit system. Du kan stadig skrubbe manuelt.');return;}
  if(play&&progress>=.999)progress=0;
  if(playing && !play)advancePlayback(performance.now());
  playing=play;lastTick=play && !document.hidden ? performance.now() : null;updateControls();schedule();}
function download(name,blob){const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),8000)}
function exportPreset(){return {schema:'animos.studio.v1',product:'aniMOS',revision:1,scene:'bounce-one-line',parameters:{...state},timeline:{progress},note:'One approved SVG path; transforms affect this study, not the approved plugin icon.'};}
function saveJSON(){download('animos-studio-scene.json',new Blob([JSON.stringify(exportPreset(),null,2)+'\n'],{type:'application/json'}));status('Projektfil gemt (JSON).');}
function applyImported(data){if(!data||data.schema!=='animos.studio.v1'||data.scene!=='bounce-one-line'||typeof data.parameters!=='object')throw Error('Ukendt preset-format eller scene.');
  const incoming=data.parameters;
  for(const k of Object.keys(LIMITS))if(!Number.isFinite(incoming[k])||incoming[k]<LIMITS[k][0]||incoming[k]>LIMITS[k][1])throw Error('Ugyldig parameter: '+k);
  if(!['front','hero','side'].includes(incoming.camera)||typeof incoming.grid!=='boolean')throw Error('Ugyldig kameraposition eller grid.');
  setState(incoming,'Projekt indlæst.');if(typeof data.timeline?.progress==='number')setProgress(data.timeline.progress);}
function buildPrompt(){const json=JSON.stringify(exportPreset(),null,2);return `Brug aniMOS på denne scene. Bevar det godkendte SVG-ikon som kilde (én sammenhængende kobberstreg). Lav den beskrevne ændring i Three.js-scenen uden at opfinde ny geometri, og dokumentér samme kameravisning før/efter. Her er min aktuelle scene-konfiguration:\n\n${json}\n\nÆndring jeg ønsker: [beskriv her]`}
async function copyText(str){try{await navigator.clipboard.writeText(str);return true}catch{const ta=document.createElement('textarea');ta.value=str;document.body.appendChild(ta);ta.select();const ok=document.execCommand('copy');ta.remove();return ok;}}
async function saveShot(){if(!renderer){status('PNG kræver, at WebGL er tilgængelig.','error');return;}render();$('sceneCanvas').toBlob(blob=>{if(blob){download('animos-studio-snapshot.png',blob);status('Skærmbillede gemt som PNG.')}else status('Browseren kunne ikke eksportere skærmbilledet.','error')},'image/png');}
function parseDirection(raw){const q=(raw||'').trim().toLocaleLowerCase('da-DK');if(!q)return {message:'Skriv en instruktion først.',type:'error'};const updates={};let phrases=[];
  const has=rx=>rx.test(q);
  if(has(/langsom|slow|slower|sænk tempo|slow down/)){updates.speed=clamp(state.speed*.75,...LIMITS.speed);phrases.push('langsommere');}
  if(has(/hurtig|fast|faster|øge tempo|speed up/)){updates.speed=clamp(state.speed*1.25,...LIMITS.speed);phrases.push('hurtigere');}
  if(has(/tynd|thin|slim|finere streg/)){updates.weight=clamp(state.weight*.77,...LIMITS.weight);phrases.push('tyndere streg');}
  if(has(/tykk|thick|bold line/)){updates.weight=clamp(state.weight*1.30,...LIMITS.weight);phrases.push('tykkere streg');}
  if(has(/højere hop|mere højde|higher bounce|taller bounce|højt hop/)){updates.height=clamp(state.height*1.16,...LIMITS.height);phrases.push('højere hop');}
  if(has(/lavere hop|mindre højde|lower bounce|shorter bounce/)){updates.height=clamp(state.height*.84,...LIMITS.height);phrases.push('lavere hop');}
  if(has(/mere dybde|mere 3d|more depth|deeper|more 3d/)){updates.depth=clamp(state.depth+.25,...LIMITS.depth);phrases.push('mere 3D-dybde');}
  if(has(/fladere|flat|less depth|mindre dybde/)){updates.depth=clamp(state.depth-.25,...LIMITS.depth);phrases.push('mindre dybde');}
  if(has(/lysere|brighter|more light|mere lys/)){updates.light=clamp(state.light*1.20,...LIMITS.light);phrases.push('lysere lys');}
  if(has(/mørkere|darker|less light|mindre lys/)){updates.light=clamp(state.light*.80,...LIMITS.light);phrases.push('dæmpet lys');}
  if(has(/fra siden|side view|sidevisning/)){updates.camera='side';phrases.push('sidekamera');}
  else if(has(/skrå|3\/4|three.quarter|isometric/)){updates.camera='hero';phrases.push('3/4-kamera');}
  else if(has(/forfra|front view|frontalt/)){updates.camera='front';phrases.push('frontkamera');}
  if(!phrases.length)return {message:'Ingen understøttede kommandoer genkendt. Prøv fx “langsommere”, “tyndere streg”, “mere dybde” eller “fra siden”.',type:'error'};
  setState(updates);return {message:'Ændret lokalt: '+phrases.join(', ')+'.',type:'parsed'};
}
function bindUI(){
  const duration=$('durationSeconds');
  duration.min=String(DURATION/LIMITS.speed[1]);
  duration.max=String(DURATION/LIMITS.speed[0]);
  duration.addEventListener('change',()=>{
    const seconds=duration.valueAsNumber;
    if(!duration.validity.valid || !Number.isFinite(seconds) || seconds<=0){
      status('Ugyldig varighed. Vælg mellem '+Number(duration.min).toFixed(3)+' og '+Number(duration.max).toFixed(3)+' sekunder.','error');
    }else{
      setState({speed:DURATION/seconds},'Varighed opdateret.');
    }
    showDuration();
  });
  duration.addEventListener('blur',showDuration);
  motionPreference.addEventListener('change',event=>{
    reducedMotion=event.matches;
    if(reducedMotion && playing)setPlaying(false);
  });
  const bindRange={speedRange:'speed',heightRange:'height',weightRange:'weight',depthRange:'depth',lightRange:'light'};
  for(const [id,key] of Object.entries(bindRange))$(id).addEventListener('input',e=>setState({[key]:num(e.target.value)},'Opdateret: '+key));
  $('gridToggle').addEventListener('change',e=>setState({grid:e.target.checked}));
  document.querySelectorAll('[data-camera]').forEach(b=>b.addEventListener('click',()=>setState({camera:b.dataset.camera},'Kamera: '+b.textContent)));
  document.querySelectorAll('[data-preset]').forEach(b=>b.addEventListener('click',()=>{setState(PRESETS[b.dataset.preset],'Preset: '+b.dataset.preset);activePreset=b.dataset.preset;updateControls();}));
  $('timelineSlider').addEventListener('input',e=>setProgress(num(e.target.value)/1000,true));
  $('playBtn').addEventListener('click',()=>setPlaying(!playing));
  $('restartBtn').addEventListener('click',()=>{setProgress(0,false);setPlaying(true);});
  $('resetBtn').addEventListener('click',()=>{setState(DEFAULT,'Original scene gendannet.');setProgress(1);});
  $('downloadPresetTop').addEventListener('click',saveJSON);$('savePresetBtn').addEventListener('click',saveJSON);
  $('copyPromptBtn').addEventListener('click',async()=>{const ok=await copyText(buildPrompt());status(ok?'Scene-brief kopieret. Indsæt det i denne chat med din næste ændring.':'Kopiering blev blokeret. Brug Gem JSON i stedet.');});
  $('savePngBtn').addEventListener('click',saveShot);
  $('loadPresetBtn').addEventListener('click',()=>$('importFile').click());
  $('importFile').addEventListener('change',async e=>{const f=e.target.files?.[0];if(!f)return;try{if(f.size>100000)throw Error('Preset-filen er for stor.');applyImported(JSON.parse(await f.text()))}catch(err){status('Import afvist: '+err.message,'error')}e.target.value='';});
  $('applyTextBtn').addEventListener('click',()=>{const result=parseDirection($('directionInput').value);status(result.message,result.type)});
  $('directionInput').addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key==='Enter')$('applyTextBtn').click()});
  updateControls();
}
function pathCommands(){const tokens=BOUNCE.match(/[MC]|-?\d+(?:\.\d+)?/g),result=[];let i=0,at=null;while(i<tokens.length){const cmd=tokens[i++];if(cmd==='M')at=[+tokens[i++],+tokens[i++]];else if(cmd==='C'){const a=[+tokens[i++],+tokens[i++]],b=[+tokens[i++],+tokens[i++]],c=[+tokens[i++],+tokens[i++]];result.push([at,a,b,c]);at=c;}else throw Error('Unsupported path command '+cmd);}return result;}
const SEGMENTS=pathCommands();
async function loadThree(){
 const inlineCore=$('inline-three-core'), inlineModule=$('inline-three-module');
 if(inlineCore&&inlineModule){const mk=s=>URL.createObjectURL(new Blob([s],{type:'text/javascript'}));const coreUrl=mk(inlineCore.textContent);const moduleSrc=inlineModule.textContent.replace(/from ['"]\.\/three\.core\.js['"]/g,`from '${coreUrl}'`);const moduleUrl=mk(moduleSrc);try{return await import(moduleUrl)}finally{setTimeout(()=>{URL.revokeObjectURL(moduleUrl);URL.revokeObjectURL(coreUrl)},10000)}}
 return import('./vendor/three.module.js');
}
function buildCurve(){const origin=-1.904;function v2(x,y){const x0=(x-256)*.017;const y0=(256-y)*.017;const adjustedY=origin+(y0-origin)*state.height-(state.height-1)*.50;const z=state.depth*(.73*Math.sin((x-62)*.014)+.23*Math.sin((y-140)*.028));return new T.Vector3(x0,adjustedY,z)}
 const cp=new T.CurvePath();for(const seg of SEGMENTS){cp.add(new T.CubicBezierCurve3(v2(...seg[0]),v2(...seg[1]),v2(...seg[2]),v2(...seg[3])));}return cp;
}
function rebuildGeometry(){if(!T||!scene)return;
 curve=buildCurve();const geometry=new T.TubeGeometry(curve,480,.07*state.weight,9,false);
 if(line){const old=line.geometry;line.geometry=geometry;old.dispose();}
 else{const mat=new T.MeshStandardMaterial({color:'#E87543',roughness:.31,metalness:.54,emissive:'#4b1d0e',emissiveIntensity:.32});line=new T.Mesh(geometry,mat);scene.add(line);}
 if(glow){const old=glow.geometry;glow.geometry=new T.TubeGeometry(curve,480,.125*state.weight,7,false);old.dispose();}
 else{glow=new T.Mesh(new T.TubeGeometry(curve,480,.125*state.weight,7,false),new T.MeshBasicMaterial({color:'#a25730',transparent:true,opacity:.08,depthWrite:false}));scene.add(glow)}
 dirtyGeometry=false;
}
function syncDrawRange(){if(!line)return;line.geometry.setDrawRange(0,Math.floor(progress*480)*9*6);glow.geometry.setDrawRange(0,Math.floor(progress*480)*7*6);if(ball&&curve){ball.visible=progress>0.0001&&progress<.999;ball.position.copy(curve.getPointAt(clamp(progress,.001,.999)))} }
function fitCamera(){if(!camera||!renderer)return;const rect=$('stage').getBoundingClientRect(), w=Math.max(rect.width,50),h=Math.max(rect.height,50);
 renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.8));renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();camera.userData.distance=Math.max(11.7,8.0/(2*Math.tan(T.MathUtils.degToRad(camera.fov)/2)*camera.aspect)*1.10,6.9/(2*Math.tan(T.MathUtils.degToRad(camera.fov)/2))*1.03);schedule()}
function render(){if(!renderer)return;renderer.render(scene,camera);$('trisLabel').textContent=(renderer.info.render.triangles||0).toLocaleString('da-DK')+' tri';}
function advancePlayback(now){
  if(!playing || lastTick===null)return;
  const elapsed=Math.max(0,now-lastTick);
  lastTick=Math.max(lastTick,now);
  progress+=elapsed*state.speed/(1000*DURATION);
  if(progress>=1-1e-12){
    progress=1;playing=false;lastTick=null;
    status('Animation afsluttet. Stregen forbliver synlig.');
  }
}
function animate(t){raf=0;if(!renderer)return;
 if(playing&&!reducedMotion){advancePlayback(t);updateControls();}
 if(dirtyGeometry)rebuildGeometry();syncDrawRange();
 angleX+=(desiredX-angleX)*.12;angleY+=(desiredY-angleY)*.12;
 const d=camera.userData.distance||12;camera.position.set(Math.sin(angleX)*d*.87,Math.sin(angleY)*d*.8,d*Math.cos(angleX));camera.lookAt(0,.17,0);
 render();frameCounter++;if(lastFpsTick===null)lastFpsTick=t;
 if(t-lastFpsTick>=1250){fps=Math.round(1000*frameCounter/(t-lastFpsTick));frameCounter=0;lastFpsTick=t;$('fpsLabel').textContent=playing?fps+' fps':'IDLE';}
 const movingCamera=Math.abs(desiredX-angleX)>.002||Math.abs(desiredY-angleY)>.002;
 if(playing||movingCamera)schedule();else{lastTick=null;lastFpsTick=null;frameCounter=0;$('fpsLabel').textContent='IDLE';}
 window.__aniMOS_STUDIO_EVIDENCE={webgl:hasWebGL,three:T.REVISION,progress,playing,triangles:renderer.info.render.triangles,drawCalls:renderer.info.render.calls,frames:(window.__aniMOS_STUDIO_EVIDENCE?.frames||0)+1};
}
function schedule(){if(!raf&&renderer&&!document.hidden)raf=requestAnimationFrame(animate)}
function fallback(err){console.error(err);$('fallback').hidden=false;$('sceneCanvas').style.display='none';$('renderLed').parentElement.classList.add('error');$('renderLabel').textContent='WebGL ikke tilgængelig';$('backendLabel').textContent='2D FALLBACK';status('WebGL kunne ikke startes: '+(err?.message||'Ukendt fejl'),'error');$('playBtn').disabled=true;$('restartBtn').disabled=true;$('savePngBtn').disabled=true;}
// The CPU preview still uses real Three.js Curves, Vector3 and camera projection.
// It is a clearly labelled Canvas2D renderer, NOT a WebGL or physically-based render.
class CPUPreviewRenderer {
 constructor(canvas){this.canvas=canvas;this.ctx=canvas.getContext('2d');if(!this.ctx)throw Error('Canvas 2D unavailable');this.dpr=1;this.w=800;this.h=600;this.info={render:{triangles:0,calls:0}};}
 setPixelRatio(v){this.dpr=v;}
 setSize(w,h){this.w=Math.round(w);this.h=Math.round(h);this.canvas.width=Math.round(w*this.dpr);this.canvas.height=Math.round(h*this.dpr);}
 render(scene,camera){
   const ctx=this.ctx,w=this.w,h=this.h;ctx.setTransform(this.dpr,0,0,this.dpr,0,0);ctx.clearRect(0,0,w,h);
   if(!curve)return;
   const projected=v=>{const p=v.clone().project(camera);return [(.5+.5*p.x)*w,(.5-.5*p.y)*h]};
   if(state.grid){ctx.save();ctx.strokeStyle='rgba(202,137,95,.12)';ctx.lineWidth=1;for(let i=-5;i<=5;i++){
     const [a,b]=projected(new T.Vector3(i,-4,-1.3)),[c,d]=projected(new T.Vector3(i,4,-1.3));ctx.beginPath();ctx.moveTo(a,b);ctx.lineTo(c,d);ctx.stroke();
     const [e,f]=projected(new T.Vector3(-5,i,-1.3)),[g,j]=projected(new T.Vector3(5,i,-1.3));ctx.beginPath();ctx.moveTo(e,f);ctx.lineTo(g,j);ctx.stroke();}
     ctx.restore();}
   const total=Math.max(2,Math.round(365*progress));
   const path=new Path2D();let first=null,last=null;
   for(let i=0;i<=total;i++){const point=curve.getPointAt(Math.min(.999999,(i/total)*progress));const [x,y]=projected(point);if(i===0){path.moveTo(x,y);first=[x,y]}else path.lineTo(x,y);last=[x,y]}
   const p0=first||[w*.2,h*.5],p1=last||[w*.8,h*.5];
   const grad=ctx.createLinearGradient(w*.20,0,w*.79,0);grad.addColorStop(0,'#9c492d');grad.addColorStop(.46,'#e87543');grad.addColorStop(1,'#ffd0a8');
   const thickness=clamp(h*.017*state.weight,3,18);
   ctx.save();ctx.strokeStyle='rgba(111,55,32,.26)';ctx.lineWidth=thickness*2.1;ctx.lineCap='round';ctx.lineJoin='round';ctx.shadowColor='rgba(178,79,43,.29)';ctx.shadowBlur=25;ctx.stroke(path);ctx.restore();
   ctx.save();ctx.strokeStyle=grad;ctx.lineWidth=thickness;ctx.lineCap='round';ctx.lineJoin='round';ctx.shadowColor='rgba(226,125,70,.21)';ctx.shadowBlur=8+state.light*7;ctx.globalAlpha=clamp(.58+.32*state.light,.28,1);ctx.stroke(path);ctx.restore();
   if(progress>.002&&progress<.999){const p=curve.getPointAt(progress);const [x,y]=projected(p);const r=clamp(h*.026*state.weight,7,21);const ballLight=ctx.createRadialGradient(x-r*.3,y-r*.35,0,x,y,r);ballLight.addColorStop(0,'#ffe2bd');ballLight.addColorStop(.34,'#f49b63');ballLight.addColorStop(1,'#8c3820');ctx.fillStyle=ballLight;ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fill();}
   this.info.render.triangles=Math.floor(480*progress)*9*2;this.info.render.calls=2;
 }
}
function initThree(){
 let rendererBackend='WebGL';
 try{renderer=new T.WebGLRenderer({canvas:$('sceneCanvas'),alpha:true,antialias:true,powerPreference:'high-performance'});hasWebGL=true;}
 catch(err){console.warn('WebGL unavailable; using Canvas2D projection on Three.js geometry.',err?.message||err);renderer=new CPUPreviewRenderer($('sceneCanvas'));hasWebGL=false;rendererBackend='Canvas2D';}
 renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.34;
 scene=new T.Scene();camera=new T.PerspectiveCamera(38,1,.1,150);
 hemi=new T.HemisphereLight('#fff0de','#402316',.9);scene.add(hemi);
 keyLight=new T.PointLight('#ffc79e',38,25,2);keyLight.position.set(-3,3.8,6);scene.add(keyLight);
 rimLight=new T.PointLight('#8b9fc1',19,28,2);rimLight.position.set(4,-1,4);scene.add(rimLight);
 const back=new T.Mesh(new T.CircleGeometry(4.2,64),new T.MeshBasicMaterial({color:'#3d281c',transparent:true,opacity:.095,depthWrite:false}));back.position.z=-1.3;scene.add(back);
 grid=new T.GridHelper(9,18,'#715442','#45362c');grid.rotation.x=Math.PI/2;grid.position.z=-1.09;grid.material.transparent=true;grid.material.opacity=.18;grid.visible=false;scene.add(grid);
 const ballMat=new T.MeshPhysicalMaterial({color:'#ffa772',roughness:.26,metalness:.52,clearcoat:.8,clearcoatRoughness:.22});ball=new T.Mesh(new T.SphereGeometry(.18,28,20),ballMat);scene.add(ball);
 dirtyGeometry=true;rebuildGeometry();[desiredX,desiredY]=viewTargets.front;angleX=desiredX;angleY=desiredY;
 const resizeObserver=new ResizeObserver(fitCamera);resizeObserver.observe($('stage'));fitCamera();
 const canvas=$('sceneCanvas');canvas.addEventListener('pointerdown',e=>{pointerDown=true;lastPointerX=e.clientX;lastPointerY=e.clientY;canvas.setPointerCapture(e.pointerId)});
 canvas.addEventListener('pointermove',e=>{if(!pointerDown)return;desiredX=clamp(desiredX+(e.clientX-lastPointerX)*.006,-1.5,1.5);desiredY=clamp(desiredY+(e.clientY-lastPointerY)*.004,-.65,.65);lastPointerX=e.clientX;lastPointerY=e.clientY;schedule();});
 canvas.addEventListener('pointerup',()=>{pointerDown=false});canvas.addEventListener('pointercancel',()=>{pointerDown=false});
 canvas.addEventListener('dblclick',()=>setState({camera:'front'},'Kamera sat til front.'));
 canvas.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();desiredX+=e.key==='ArrowRight'?.16:-.16;schedule()}else if(e.key==='ArrowUp'||e.key==='ArrowDown'){e.preventDefault();desiredY+=e.key==='ArrowDown'?.10:-.10;schedule()}});
 document.addEventListener('visibilitychange',()=>{
   if(document.hidden){
     advancePlayback(performance.now());
     if(raf)cancelAnimationFrame(raf);
     raf=0;lastTick=null;
   }else{
     if(playing)lastTick=performance.now();
     schedule();
   }
 });
 $('renderLed').parentElement.classList.add('ready');$('renderLabel').textContent='Three.js · '+rendererBackend;$('backendLabel').textContent='THREE.JS r'+T.REVISION+' · '+rendererBackend;window.__aniMOS_STUDIO_READY=true;
 schedule();
}
async function boot(){bindUI();try{T=await loadThree();initThree();if(reducedMotion)status('Klar. Reduceret bevægelse er aktiv; brug tidslinjen manuelt.');else status(hasWebGL?'3D-scenen er klar. Træk, ændr parametre eller tryk Afspil.':'Three.js-geometrien vises via Canvas2D-projektion. WebGL er utilgængelig i denne browser.');}catch(e){fallback(e)}}
window.__aniMOS_STUDIO={getState:()=>exportPreset(),setState:(v)=>setState(v),setProgress:(v)=>setProgress(v),play:()=>setPlaying(true),stop:()=>setPlaying(false),parse:parseDirection,hasWebGL:()=>hasWebGL};
boot();

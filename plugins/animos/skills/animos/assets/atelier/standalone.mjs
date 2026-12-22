// Export an offline HTML file using the release modules already present in vendor/.
// Blob module URLs avoid adding package installation, bundlers, or network requests.
import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const files = ['index.html','style.css','scene.js','vendor/three.core.js','vendor/three.module.js','vendor/LICENSE-three.txt'];
const [html, css, scene, core, renderer, license] = await Promise.all(
  files.map(file => readFile(new URL(file,import.meta.url),'utf8'))
);
const poster = await readFile(new URL('poster.webp',import.meta.url));
function jsString(source) {
  return JSON.stringify(source).replace(/</g,'\\u003c');
}
const boot = `
const moduleUrls = [];
function moduleUrl(source) {
  const url = URL.createObjectURL(new Blob([source], {type:'text/javascript'}));
  moduleUrls.push(url);
  return url;
}
const coreUrl = moduleUrl(${jsString(core)});
const rendererUrl = moduleUrl(${jsString(renderer)}.replaceAll("'./three.core.js'",JSON.stringify(coreUrl)));
const sceneUrl = moduleUrl(${jsString(scene)}.replace("'./vendor/three.module.js'",JSON.stringify(rendererUrl)));
import(sceneUrl).then(module => module.mount()).catch(error => {
  console.warn('The interactive view is unavailable.', error);
  document.querySelector('#scene').hidden = true;
  document.querySelector('#poster').hidden = false;
  document.querySelectorAll('.toolbar, .finishes').forEach(el => { el.hidden = true; });
  document.querySelector('#fallback').hidden = false;
}).finally(() => moduleUrls.forEach(url => URL.revokeObjectURL(url)));
`;
const standalone = html.replace('<link rel="stylesheet" href="./style.css">',() => '<style>' + css + '</style>')
  .replace('src="./poster.webp"',() => 'src="data:image/webp;base64,' + poster.toString('base64') + '"')
  .replace(/<script type="module">[\s\S]*?<\/script>/, () => '<!--\n' + license + '\n-->\n<script type="module">' + boot + '</script>');
const output = resolve(process.argv[2] || 'kyst-standalone.html');
await writeFile(output,standalone);
console.log(output);

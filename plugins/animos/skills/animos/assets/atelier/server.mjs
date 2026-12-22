// Local preview for the allowlisted exhibit files only.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';

const paths = new Map(Object.entries({
  '/': ['index.html','text/html'], '/index.html': ['index.html','text/html'],
  '/style.css': ['style.css','text/css'], '/scene.js': ['scene.js','text/javascript'],
  '/vendor/three.module.js': ['vendor/three.module.js','text/javascript'],
  '/vendor/three.core.js': ['vendor/three.core.js','text/javascript'],
  '/poster.webp': ['poster.webp','image/webp']
}));
const port = Number(process.env.PORT || 4173);
const server = createServer(async (req,res) => {
  const file = paths.get((req.url || '').split('?')[0]);
  if (!file || !['GET','HEAD'].includes(req.method)) { res.writeHead(404).end(); return; }
  try {
    const body = await readFile(new URL(file[0],import.meta.url));
    res.writeHead(200, {'Content-Type':file[1], 'Cache-Control':'no-cache'});
    res.end(req.method === 'HEAD' ? undefined : body);
  } catch {
    res.writeHead(500).end('Preview file is unavailable.');
  }
});
server.listen(port, '127.0.0.1', () => console.log('Open http://127.0.0.1:' + server.address().port));

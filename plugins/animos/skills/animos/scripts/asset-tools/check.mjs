import { readFile } from 'node:fs/promises';
import { parseArgs } from 'node:util';
import { Box3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import validator from 'gltf-validator';

function glbHeader(bytes) {
  if (bytes.length < 20 || bytes.toString('ascii', 0, 4) !== 'glTF' ||
      bytes.readUInt32LE(4) !== 2 || bytes.readUInt32LE(8) !== bytes.length ||
      bytes.toString('ascii', 16, 20) !== 'JSON') {
    throw new Error('Expected an embedded glTF 2.0 binary (.glb).');
  }
  const end = 20 + bytes.readUInt32LE(12);
  if (end > bytes.length) throw new Error('Truncated JSON chunk.');
  return JSON.parse(bytes.toString('utf8', 20, end));
}

// Triangles drawn by the default scene, from the JSON alone: a mesh placed by two nodes counts twice.
function countScene(doc) {
  let meshes = 0, triangles = 0;
  const visit = index => {
    const node = doc.nodes[index];
    if (node.extensions?.EXT_mesh_gpu_instancing) throw new Error('Instance counts require a scene-specific probe.');
    for (const primitive of doc.meshes?.[node.mesh]?.primitives ?? []) {
      const mode = primitive.mode ?? 4;
      if (mode < 4) continue;
      const count = doc.accessors[primitive.indices ?? primitive.attributes.POSITION].count;
      meshes++;
      triangles += mode === 4 ? count / 3 : Math.max(0, count - 2);
    }
    node.children?.forEach(visit);
  };
  doc.scenes?.[doc.scene ?? 0]?.nodes?.forEach(visit);
  if (!meshes) throw new Error('No triangle meshes in the default scene.');
  return { meshes, triangles };
}

// Longest edge over every embedded image, or null when one of them cannot be measured. The validator reads
// PNG, JPEG and WebP; it does not read KTX2, whose size sits at a fixed place in the header.
function textureEdge(bytes, doc, info) {
  const binary = 28 + bytes.readUInt32LE(12);
  const edges = (doc.images ?? []).map((image, index) => {
    const known = info.resources?.find(resource => resource.pointer === '/images/' + index)?.image;
    if (known) return Math.max(known.width, known.height);
    const view = doc.bufferViews?.[image.bufferView];
    if (!view || view.byteLength < 28) return 0;
    const start = binary + (view.byteOffset ?? 0);
    if (bytes.toString('hex', start, start + 12) !== 'ab4b5458203230bb0d0a1a0a') return 0;
    return Math.max(bytes.readUInt32LE(start + 20), bytes.readUInt32LE(start + 24));
  });
  return edges.includes(0) ? null : Math.max(0, ...edges);
}

// `weigh` is set when a budget applies. Then a textured or Draco file is measured from its JSON and headers
// instead of being refused. It is not loaded, and the report says so.
async function checkFile(path, weigh) {
  const bytes = await readFile(path);
  const doc = glbHeader(bytes);
  const external = doc.buffers?.some(buffer => buffer.uri) || doc.images?.some(image => image.uri);
  const unloadable = doc.images?.length || doc.extensionsUsed?.includes('KHR_draco_mesh_compression');
  if (weigh && external) throw new Error(path + ': external files are not in the GLB, so its weight cannot be checked. Pack them into the GLB first.');
  if (external || (unloadable && !weigh)) {
    throw new Error(path + ': this probe covers embedded, untextured GLBs, optionally with Meshopt. Use the browser asset workflow for this file.');
  }
  const report = await validator.validateBytes(new Uint8Array(bytes), { uri: path, maxIssues: 0 });
  const issues = report.issues;
  // The validator stops at its issue limit, so an error after 20 warnings would pass and image sizes would be
  // missing. Read all, print 20.
  if (issues.messages.length > 20) Object.assign(issues, { messages: issues.messages.slice(0, 20), truncated: true });
  const validation = {
    errors: issues.numErrors, warnings: issues.numWarnings, infos: issues.numInfos,
    hints: issues.numHints, messages: issues.messages, truncated: issues.truncated
  };
  if (issues.numErrors) throw new Error(path + ': validator errors: ' + JSON.stringify(validation));
  const edge = weigh ? { textureEdge: textureEdge(bytes, doc, report.info) } : {};
  if (unloadable) return { path, bytes: bytes.length, ...countScene(doc), ...edge, loaded: false, validation };
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const model = await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '');
  const root = model.scene;
  root.updateMatrixWorld(true);
  let meshes = 0, triangles = 0;
  root.traverse(object => {
    if (!object.isMesh) return;
    if (object.isInstancedMesh || object.isBatchedMesh) throw new Error('Instance counts require a scene-specific probe.');
    meshes++;
    const geometry = object.geometry;
    triangles += (geometry.index?.count ?? geometry.attributes.position.count) / 3;
  });
  if (!meshes) throw new Error(path + ': no triangle meshes in the default scene.');
  const box = new Box3().setFromObject(root, true);
  const bounds = [...box.min.toArray(), ...box.max.toArray()];
  if (!bounds.every(Number.isFinite)) throw new Error(path + ': invalid bounds.');
  return { path, bytes: bytes.length, meshes, triangles, bounds, clips: model.animations.map(a => a.name), ...edge, validation };
}

const LIMITS = { 'max-triangles': 'triangles', 'max-texture-edge': 'textureEdge', 'max-bytes': 'bytes' };
let paths, limits;
try {
  const options = Object.fromEntries(Object.keys(LIMITS).map(name => [name, { type: 'string' }]));
  const { values, positionals } = parseArgs({ allowPositionals: true, options });
  paths = positionals;
  limits = Object.entries(LIMITS).filter(([name]) => values[name] !== undefined)
    .map(([name, metric]) => ({ metric, limit: Number(values[name]) }));
  if (paths.length < 1 || paths.length > 2) throw new Error('Expected one or two files.');
  if (!limits.every(({ limit }) => Number.isSafeInteger(limit) && limit > 0)) throw new Error('A limit is a positive whole number.');
} catch (error) {
  console.error(error.message + '\nUsage: npm run check -- original.glb [candidate.glb] [--max-triangles N] [--max-texture-edge PX] [--max-bytes N]');
  process.exit(2);
}
try {
  const files = [];
  // The budget is for the file you intend to ship: the candidate when there are two. Comparing still loads both.
  for (const path of paths) files.push(await checkFile(path, limits.length > 0 && paths.length === 1));
  let comparison;
  if (files.length === 2) {
    const [a, b] = files;
    const extent = Math.max(...a.bounds.slice(3).map((v, i) => v - a.bounds[i]));
    // Scale-relative allowance for compressor quantization plus a small absolute floor.
    const tolerance = Math.max(1e-6, extent * 0.0005);
    const maxBoundDelta = Math.max(...a.bounds.map((value, index) => Math.abs(value - b.bounds[index])));
    const matches = a.meshes === b.meshes && a.triangles === b.triangles &&
      JSON.stringify(a.clips) === JSON.stringify(b.clips) && maxBoundDelta <= tolerance;
    comparison = { matches, maxBoundDelta, tolerance, candidateBytesMinusOriginal: b.bytes - a.bytes };
    if (!matches) process.exitCode = 1;
  }
  let budget;
  if (limits.length) {
    const shipped = files.at(-1);
    const checks = limits.map(({ metric, limit }) => {
      const value = metric in shipped ? shipped[metric] : 0; // only a file without images reaches a comparison
      return { metric, value, limit, status: value !== null && value <= limit ? 'PASS' : 'HOLD' };
    });
    budget = { path: shipped.path, status: checks.every(check => check.status === 'PASS') ? 'PASS' : 'HOLD', checks };
    if (budget.status === 'HOLD') process.exitCode = 1;
  }
  console.log(JSON.stringify({ files, comparison, budget }, null, 2));
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}

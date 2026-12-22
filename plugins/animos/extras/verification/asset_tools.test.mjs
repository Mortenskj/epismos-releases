// Tests for the glTF asset check, on small GLBs built here.
// Run: node --test plugins/animos/extras/verification/asset_tools.test.mjs
// Needs the toolkit's packages: npm ci in skills/animos/scripts/asset-tools, or ASSET_TOOLS_MODULES pointing at a
// node_modules folder installed from the same lockfile. Without them every test is skipped as NOT_RUN; not a pass.
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync, existsSync, mkdtempSync, rmSync, statSync, symlinkSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { crc32, deflateSync } from 'node:zlib';

const tools = join(import.meta.dirname, '..', '..', 'skills', 'animos', 'scripts', 'asset-tools');
const modules = process.env.ASSET_TOOLS_MODULES ?? join(tools, 'node_modules');
const skip = existsSync(join(modules, 'gltf-validator')) ? false : 'NOT_RUN: run npm ci in skills/animos/scripts/asset-tools first';
let dir;

const pad = (b, fill = 0) => Buffer.concat([b, Buffer.alloc((4 - b.length % 4) % 4, fill)]);
function png(width, height) {
  const chunk = (type, data) => {
    const body = Buffer.concat([Buffer.from(type), data]), out = Buffer.alloc(body.length + 8);
    out.writeUInt32BE(data.length, 0); body.copy(out, 4); out.writeUInt32BE(crc32(body), body.length + 4);
    return out;
  };
  const head = Buffer.alloc(13); head.writeUInt32BE(width, 0); head.writeUInt32BE(height, 4); head[8] = 8;
  return Buffer.concat([Buffer.from('89504e470d0a1a0a', 'hex'), chunk('IHDR', head),
    chunk('IDAT', deflateSync(Buffer.alloc((width + 1) * height))), chunk('IEND', Buffer.alloc(0))]);
}
function ktx2(width, height) {
  const b = Buffer.alloc(104); Buffer.from('ab4b5458203230bb0d0a1a0a', 'hex').copy(b);
  b.writeUInt32LE(1, 16); b.writeUInt32LE(width, 20); b.writeUInt32LE(height, 24); b.writeUInt32LE(1, 36); b.writeUInt32LE(1, 40);
  return b;
}
// One mesh of `triangles` triangles, placed by `nodes`, with an optional embedded image as its base color.
function glb({ triangles = 10, image, mime = 'image/png', nodes = [{ mesh: 0 }], json = {} } = {}) {
  const positions = Buffer.from(new Float32Array([0, 0, 0, 1, 0, 0, 0, 1, 0]).buffer);
  const uvs = Buffer.from(new Float32Array([0, 0, 1, 0, 0, 1]).buffer);
  const indices = Buffer.from(new Uint16Array(triangles * 3).map((_, i) => i % 3).buffer);
  const parts = [positions, uvs, indices, ...(image ? [image] : [])], bufferViews = []; let at = 0;
  parts.forEach((part, i) => { bufferViews.push({ buffer: 0, byteOffset: at, byteLength: part.length, ...(i < 3 && { target: i < 2 ? 34962 : 34963 }) }); at += pad(part).length; });
  const bin = Buffer.concat(parts.map(part => pad(part)));
  const basis = mime === 'image/ktx2';
  const doc = {
    asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: nodes.map((_, i) => i) }], nodes,
    meshes: [{ primitives: [{ attributes: { POSITION: 0, TEXCOORD_0: 1 }, indices: 2, material: 0 }] }],
    materials: [image ? { pbrMetallicRoughness: { baseColorTexture: { index: 0 } } } : {}],
    accessors: [{ bufferView: 0, componentType: 5126, count: 3, type: 'VEC3', min: [0, 0, 0], max: [1, 1, 0] },
      { bufferView: 1, componentType: 5126, count: 3, type: 'VEC2' },
      { bufferView: 2, componentType: 5123, count: triangles * 3, type: 'SCALAR' }],
    bufferViews, buffers: [{ byteLength: bin.length }],
    ...(image && { images: [{ bufferView: 3, mimeType: mime }], textures: [basis ? { extensions: { KHR_texture_basisu: { source: 0 } } } : { source: 0 }] }),
    ...(basis && { extensionsUsed: ['KHR_texture_basisu'], extensionsRequired: ['KHR_texture_basisu'] }), ...json
  };
  const text = pad(Buffer.from(JSON.stringify(doc)), 32), head = Buffer.alloc(20), mid = Buffer.alloc(8);
  head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + bin.length, 8); head.writeUInt32LE(text.length, 12); head.write('JSON', 16);
  mid.writeUInt32LE(bin.length, 0); mid.write('BIN\0', 4);
  return Buffer.concat([head, text, mid, bin]);
}
const save = (name, options) => { writeFileSync(join(dir, name), glb(options)); return name; };
function check(...args) {
  const run = spawnSync(process.execPath, ['check.mjs', ...args], { cwd: dir, encoding: 'utf8' });
  return { code: run.status, out: run.stdout ? JSON.parse(run.stdout) : null, err: run.stderr };
}

before(() => {
  if (skip) return;
  dir = mkdtempSync(join(tmpdir(), 'asset-check-'));
  copyFileSync(join(tools, 'check.mjs'), join(dir, 'check.mjs'));
  writeFileSync(join(dir, 'package.json'), '{"type":"module"}');
  symlinkSync(modules, join(dir, 'node_modules'), 'junction');
  save('light.glb'); save('heavy.glb', { triangles: 5000 });
  save('textured.glb', { image: png(2048, 512) });
});
after(() => { if (dir) rmSync(dir, { recursive: true, force: true }); });

test('without a budget a heavy file passes and the report has no budget field', { skip }, () => {
  const { code, out } = check('heavy.glb');
  assert.equal(code, 0);
  assert.deepEqual(Object.keys(out), ['files']);
  assert.deepEqual(Object.keys(out.files[0]), ['path', 'bytes', 'meshes', 'triangles', 'bounds', 'clips', 'validation']);
});
test('without a budget a textured file and a missing argument are still refused', { skip }, () => {
  const textured = check('textured.glb');
  assert.equal(textured.code, 1);
  assert.match(textured.err, /untextured GLBs/);
  assert.equal(check().code, 2);
});
test('inside every limit passes, and a limit equal to the value is inside', { skip }, () => {
  const bytes = statSync(join(dir, 'light.glb')).size;
  const { code, out } = check('light.glb', '--max-triangles', '10', '--max-bytes', String(bytes), '--max-texture-edge', '1');
  assert.equal(code, 0);
  assert.equal(out.budget.status, 'PASS');
  assert.deepEqual(out.budget.checks.map(c => c.value), [10, 0, bytes]);
});
test('over the triangle limit is HOLD with a failing exit', { skip }, () => {
  const { code, out } = check('--max-triangles', '4999', 'heavy.glb');
  assert.equal(code, 1);
  assert.equal(out.budget.status, 'HOLD');
  assert.deepEqual(out.budget.checks, [{ metric: 'triangles', value: 5000, limit: 4999, status: 'HOLD' }]);
});
test('over the byte limit is HOLD while the other limit still reports PASS', { skip }, () => {
  const { code, out } = check('heavy.glb', '--max-triangles', '5000', '--max-bytes', '1000');
  assert.equal(code, 1);
  assert.deepEqual(out.budget.checks.map(c => c.status), ['PASS', 'HOLD']);
});
test('a mesh placed twice counts twice, with and without a texture', { skip }, () => {
  const nodes = [{ mesh: 0 }, { mesh: 0, translation: [2, 0, 0] }];
  for (const name of [save('twice.glb', { nodes }), save('twice-textured.glb', { nodes, image: png(4, 4) })]) {
    const { code, out } = check(name, '--max-triangles', '19');
    assert.equal(code, 1, name);
    assert.equal(out.budget.checks[0].value, 20, name);
  }
});
test('the longest texture edge is measured in PNG and KTX2, and the report says the file was not loaded', { skip }, () => {
  for (const name of ['textured.glb', save('basis.glb', { image: ktx2(512, 2048), mime: 'image/ktx2' })]) {
    const over = check(name, '--max-texture-edge', '1024');
    assert.equal(over.code, 1, name);
    assert.deepEqual(over.out.budget.checks[0], { metric: 'textureEdge', value: 2048, limit: 1024, status: 'HOLD' }, name);
    assert.equal(over.out.files[0].loaded, false);
    assert.equal(check(name, '--max-texture-edge', '2048').code, 0, name);
  }
});
test('an image whose size cannot be read is HOLD, not a pass', { skip }, () => {
  const { code, out } = check(save('odd.glb', { image: Buffer.alloc(104), mime: 'image/ktx2' }), '--max-texture-edge', '4096');
  assert.equal(code, 1);
  assert.deepEqual(out.budget.checks[0], { metric: 'textureEdge', value: null, limit: 4096, status: 'HOLD' });
});
test('a file with many validator notes is still measured, and its report stays short', { skip }, () => {
  const materials = [{ pbrMetallicRoughness: { baseColorTexture: { index: 0 } } }, ...Array(40).fill({})]; // 40 unused materials
  const { code, out } = check(save('chatty.glb', { image: png(300, 170), json: { materials } }), '--max-texture-edge', '300');
  assert.equal(code, 0);
  assert.equal(out.budget.checks[0].value, 300);
  assert.equal(out.files[0].validation.messages.length, 20);
  assert.equal(out.files[0].validation.truncated, true);
});
test('with two files the budget applies to the candidate only', { skip }, () => {
  assert.equal(check('light.glb', 'light.glb', '--max-triangles', '10').out.budget.path, 'light.glb');
  const swapped = check('heavy.glb', 'light.glb', '--max-triangles', '10');
  assert.equal(swapped.out.budget.status, 'PASS');
  assert.equal(swapped.code, 1, 'the structural difference must still fail');
});
test('external files stay refused, because their weight is not in the GLB', { skip }, () => {
  const name = save('external.glb', { json: { images: [{ uri: 'wood.png' }] } });
  assert.match(check(name, '--max-bytes', '999999').err, /external/i);
});
test('a textured file that shows no mesh is an error, not zero triangles inside the budget', { skip }, () => {
  const run = check(save('empty.glb', { image: png(4, 4), nodes: [{ name: 'nothing' }] }), '--max-triangles', '10');
  assert.equal(run.code, 1);
  assert.match(run.err, /No triangle meshes/);
});
test('a limit that is not a positive whole number is a usage error', { skip }, () => {
  for (const value of ['0', '-5', 'many', '1.5', '']) assert.equal(check('light.glb', '--max-triangles=' + value).code, 2, value);
  assert.equal(check('light.glb', '--max-polys', '5').code, 2);
});
test('an error that comes after many notes still fails, with and without a budget', { skip }, () => {
  const bytes = glb({ json: { materials: Array(41).fill({}) } }); // 40 unused materials, noted before the bad index
  bytes.writeUInt16LE(99, 28 + bytes.readUInt32LE(12) + 60); // first index; the mesh has 3 vertices
  writeFileSync(join(dir, 'late.glb'), bytes);
  for (const args of [[], ['--max-triangles', '10']]) assert.match(check('late.glb', ...args).err, /validator errors/, args.join(' '));
});

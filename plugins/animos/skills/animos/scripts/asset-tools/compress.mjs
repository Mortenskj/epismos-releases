import { copyFile, mkdtemp, rm } from 'node:fs/promises';
import { constants } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { extname, join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { readFileSync } from 'node:fs';

const [source, destination, ...extra] = process.argv.slice(2);
if (!source || !destination || extra.length || extname(destination).toLowerCase() !== '.glb') {
  console.error('Usage: npm run meshopt -- input.glb new-output.glb');
  process.exit(2);
}
const metadataPath = fileURLToPath(new URL('./node_modules/@gltf-transform/cli/package.json', import.meta.url));
const metadata = JSON.parse(readFileSync(metadataPath, 'utf8'));
const cli = resolve(metadataPath, '..', metadata.bin['gltf-transform']);
const work = await mkdtemp(join(tmpdir(), 'threejs-studio-'));
try {
  const candidate = join(work, 'candidate.glb');
  const result = spawnSync(process.execPath, [cli, 'meshopt', resolve(source), candidate], { stdio: 'inherit' });
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error('Meshopt conversion did not finish.');
  await copyFile(candidate, resolve(destination), constants.COPYFILE_EXCL);
  console.log('Saved ' + resolve(destination));
} catch (error) {
  console.error(error.code === 'EEXIST' ? 'Output already exists. Choose a fresh filename.' : error.message);
  process.exitCode = 1;
} finally {
  await rm(work, { recursive: true, force: true });
}

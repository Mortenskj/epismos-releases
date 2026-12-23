// Shared by the guide's scripts and by the router hook. It lives in the skill's own folder so the
// skill still runs where the plugin is shipped without its Claude-only hook folder.
import os from 'node:os';
import path from 'node:path';

// A keyword matches as a whole word, in any letter case.
export function wordIn(text, word) {
  const escaped = String(word).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  return new RegExp(`(^|[^a-zA-ZæøåÆØÅ])${escaped}($|[^a-zA-ZæøåÆØÅ])`, 'i').test(text);
}

// Which question this answers: "where may sibling plugins of this plugin live". It does NOT
// answer "which plugins are loaded in this session": nothing here is told that. A plugin loaded
// from a folder that is not beside this one is therefore not found.
export function routeRoots(env = process.env) {
  if (env.MOS_ROUTE_CACHE) return [env.MOS_ROUTE_CACHE];
  const roots = [];
  if (env.CLAUDE_PLUGIN_ROOT) {
    const own = path.resolve(env.CLAUDE_PLUGIN_ROOT);
    roots.push(path.dirname(own), path.dirname(path.dirname(own))); // source layout, cache layout
  }
  roots.push(path.join(os.homedir(), '.claude', 'plugins', 'cache', 'mos-local'));
  return roots;
}

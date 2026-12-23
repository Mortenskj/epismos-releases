#!/usr/bin/env node
// MOS usage. Which question it answers: "which of this skill's own files did the session open or
// run, according to the session log". It does NOT answer "did an unread file matter for this
// task", "what was in an agent's context from a preloaded skill", or "was the work good". It
// calls no model.
// Usage: node mos_usage.mjs <plugin:skill> [--transcript <session.jsonl>] [--all] [--json]
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { routeRoots } from './mos_roots.mjs';
import { catalog, pickRoots } from './mos_catalog.mjs';

const READ_CAP = 2000; // lines one Read returns when no range is given
const HERE = path.dirname(fileURLToPath(import.meta.url));
const norm = (value) => String(value).replace(/\\/g, '/').toLowerCase();

function walk(dir, base = dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) return entry.name === '__pycache__' ? [] : walk(full, base);
    return [path.relative(base, full).replace(/\\/g, '/')];
  });
}

// The skill's instructions: SKILL.md, its code, what lies in references/ and scripts/, and any
// other file SKILL.md names. Icons and other assets are left out. "named" is "SKILL.md mentions
// this path". A script is a code file wherever it lies (skills keep helpers in runtime/ and
// tools/ too); a data file is a reference even inside scripts/, because it is read, never run.
const CODE = /\.(py|mjs|cjs|js|sh|bash|ps1)$/;
export function skillFiles(skillDir) {
  const text = fs.readFileSync(path.join(skillDir, 'SKILL.md'), 'utf8');
  const kind = (rel) => (rel === 'SKILL.md' ? 'skill' : CODE.test(rel) ? 'script' : /^(references|scripts)\//.test(rel) ? 'reference' : 'other');
  return walk(skillDir)
    .map((rel) => ({ rel, kind: kind(rel), named: rel === 'SKILL.md' || text.includes(rel) }))
    .filter((file) => file.kind !== 'other' || file.named)
    .sort((a, b) => (a.rel === 'SKILL.md' ? -1 : b.rel === 'SKILL.md' ? 1 : a.rel.localeCompare(b.rel)));
}

// One session log plus the subagent logs Claude Code keeps beside it. A line that is not JSON is
// counted, so a damaged log does not read as "nothing happened".
export function readLogs(logFile) {
  const events = { logs: [], unparsed: 0, reads: [], commands: [], skills: [] };
  const side = path.join(logFile.replace(/\.jsonl$/, ''), 'subagents');
  const subagents = fs.existsSync(side) ? fs.readdirSync(side).filter((f) => f.endsWith('.jsonl')).map((f) => path.join(side, f)) : [];
  for (const [file, by] of [[logFile, 'main'], ...subagents.map((f) => [f, 'subagent'])]) {
    const raw = fs.readFileSync(file, 'utf8'); // the main log must be readable: let that fail loudly
    events.logs.push(file);
    // A request is not its outcome: a denied or failed call asked for a file and got nothing.
    // Each call is matched with its result, and only a result without an error counts as done.
    const calls = [];
    const failed = new Map();
    for (const row of raw.split('\n')) {
      if (!row.trim()) continue;
      let entry;
      try { entry = JSON.parse(row); } catch { events.unparsed += 1; continue; }
      // Only the conversation itself. The log repeats messages in other record types (request
      // records and the like); counting those doubles invocations and can hide a bounded read.
      if (!entry || (entry.type !== 'user' && entry.type !== 'assistant')) continue;
      const content = entry.message && entry.message.content;
      const blocks = Array.isArray(content) ? content : [{ type: 'text', text: typeof content === 'string' ? content : '' }];
      for (const block of blocks) {
        if (block.type === 'text') {
          // A slash command is the user's own act and has no result record.
          for (const hit of String(block.text || '').matchAll(/<command-name>\/([^<\s]+)<\/command-name>/g)) events.skills.push({ skill: hit[1], by, ok: true });
        } else if (block.type === 'tool_result') {
          failed.set(block.tool_use_id, block.is_error === true);
        } else if (block.type === 'tool_use' && block.input) {
          const input = block.input;
          if (block.name === 'Read' && input.file_path) calls.push([events.reads, block.id, { path: input.file_path, bounded: input.offset != null || input.limit != null || input.pages != null, by }]);
          if (block.name === 'Bash' && input.command) calls.push([events.commands, block.id, { command: input.command, by }]);
          if (block.name === 'Skill' && input.skill) calls.push([events.skills, block.id, { skill: input.skill, by }]);
        }
      }
    }
    for (const [list, id, event] of calls) list.push({ ...event, ok: failed.get(id) === false });
  }
  return events;
}

const escape = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// A shell command split the way a shell reads it: into simple commands, each a list of words.
// Quotes group words; ; & | ( ) ` and a line break end a command only outside quotes, and "$("
// starts one even inside double quotes. Patterns over the raw text kept crediting words that only
// stood near a script's path (inside an echo, after inline code), so the text is parsed instead.
// shortcut: backslash escapes are not read (paths are normalised to / first) and a here-document's
// body is read as commands; upgrade if a log ever shows either one deciding a result.
function simpleCommands(text) {
  const commands = [[]];
  const outer = [];
  let word = null;
  let quote = null;
  const endWord = () => { if (word !== null) { commands[commands.length - 1].push(word); word = null; } };
  const endCommand = () => { endWord(); commands.push([]); };
  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    if (quote) {
      if (ch === quote) quote = null;
      else if (quote === '"' && ch === '$' && text[i + 1] === '(') { outer.push(quote); quote = null; endCommand(); i += 1; } else word += ch;
    } else if (ch === '"' || ch === "'") { quote = ch; word ??= ''; } else if (ch === ')' && outer.length) { endCommand(); quote = outer.pop(); word = ''; } else if (';&|()`\n'.includes(ch)) endCommand();
    else if (/\s/.test(ch)) endWord();
    else word = (word ?? '') + ch;
  }
  endWord();
  return commands.filter((words) => words.length);
}

const INTERPRETER = /^(python3?|py|node|bash|sh|pwsh|powershell)(\.exe)?$/;
const WRAPPERS = new Set(['env', 'time', 'nohup', 'sudo', 'exec', 'command']); // and timeout <duration>
// Options that read the program without running it.
const CHECK_ONLY = new Set(['--check', '--syntax-check', '-n']);
// The programs a command really starts, as paths: in each simple command, the first word after
// the interpreter and its own dash options. Variable assignments and wrappers may come before the
// interpreter, but only at the start of the command. What follows the program is its data, and
// after -c, -e or -m the "program" is the code or the module, never a path given later.
function programs(command) {
  const found = [];
  for (const words of simpleCommands(norm(command))) {
    let i = 0;
    const assignments = () => { while (i < words.length && /^\w+=/.test(words[i])) i += 1; };
    assignments();
    while (i < words.length && (WRAPPERS.has(words[i]) || words[i] === 'timeout')) { i += words[i] === 'timeout' ? 2 : 1; assignments(); }
    if (!INTERPRETER.test((words[i] || '').split('/').pop())) continue;
    i += 1;
    const options = [];
    while (i < words.length && /^-./.test(words[i])) { options.push(words[i]); i += 1; }
    if (!options.some((option) => CHECK_ONLY.has(option)) && i < words.length) found.push(words[i]);
  }
  return found;
}

export function usage(skill, events) {
  const folder = path.basename(skill.dir);
  const asked = events.skills.filter((s) => s.skill === `${skill.plugin}:${skill.name}` || s.skill === skill.name);
  const invocations = asked.filter((s) => s.ok);
  const files = skillFiles(skill.dir).map((file) => {
    // The file as this plugin holds it, in this copy or another: <plugin>/skills/<skill>/<file>,
    // with one version folder allowed after the plugin's name. The plugin's name is part of the
    // match because two plugins can ship a skill folder of the same name with different content.
    const owned = `(^|/)${escape(norm(skill.plugin))}(/[^/]+)?/skills/${escape(norm(`${folder}/${file.rel}`))}`;
    const reads = events.reads.filter((r) => new RegExp(`${owned}$`).test(norm(r.path)));
    // A shell command that names the file (cat, sed, grep, python ...) shows it was touched, not
    // how much of it was read. A bare file name can belong to any skill, so this is the weakest
    // status and never counts as used.
    const needle = file.kind === 'script' ? norm(path.basename(file.rel)) : norm(file.rel === 'SKILL.md' ? `${folder}/SKILL.md` : file.rel);
    const mentions = events.commands.filter((c) => norm(c.command).includes(needle));
    // "Run" needs this plugin's own copy of the script to be the program an interpreter was
    // given, and not in a mode that only checks syntax. A relative path after a cd, or a script
    // passed to something else as data, is reported as "in a shell command", not as run:
    // unproven is not credited.
    const runs = file.kind === 'script' ? mentions.filter((c) => programs(c.command).some((program) => new RegExp(`${owned}$`).test(program))) : [];
    const done = (list) => list.filter((event) => event.ok);
    let status;
    let sources = done([...runs, ...reads, ...mentions]);
    if (done(runs).length) status = 'run';
    else if (file.rel === 'SKILL.md' && invocations.length) { status = 'loaded'; sources = invocations; }
    else if (done(reads).length && file.kind === 'script') status = 'read, not run';
    else if (done(reads).length) {
      // A read with a range, or of a file longer than one Read returns, is not a complete read.
      const lines = fs.readFileSync(path.join(skill.dir, file.rel), 'utf8').split('\n').length;
      status = done(reads).some((r) => !r.bounded) && lines <= READ_CAP ? 'read' : 'partly';
    } else if (done(mentions).length) status = 'in a shell command';
    // Asked for, but the call was denied, failed, or has no result in the log.
    else if (reads.length || mentions.length || (file.rel === 'SKILL.md' && asked.length)) status = 'attempted, not completed';
    else status = file.kind === 'script' ? 'not run' : 'not read';
    return { ...file, status, by: [...new Set(sources.map((s) => s.by))] };
  });
  return { skill: `${skill.plugin}:${skill.name}`, dir: skill.dir, invoked: invocations.length, failedInvocations: asked.length - invocations.length, files, logs: events.logs, unparsed: events.unparsed };
}

export function renderUsage(result, { all = false } = {}) {
  const named = result.files.filter((f) => f.named);
  const used = named.filter((f) => ['read', 'run', 'loaded'].includes(f.status));
  const partly = named.filter((f) => ['partly', 'in a shell command', 'read, not run', 'attempted, not completed'].includes(f.status));
  const unused = (f) => f.status === 'not read' || f.status === 'not run';
  // A skill folder can hold dozens of files SKILL.md never names (sources, tests). Unused ones
  // are counted, not listed, so the files the skill does ask for stay visible.
  const hidden = all ? [] : result.files.filter((f) => !f.named && unused(f));
  const lines = [
    `MOS usage: ${result.skill} — measured from the session log; no model call.`,
    `Skill folder: ${result.dir}`,
    `Log: ${result.logs[0] || 'none'}${result.logs.length > 1 ? ` (+${result.logs.length - 1} subagent log${result.logs.length > 2 ? 's' : ''})` : ''}`,
  ];
  if (result.unparsed) lines.push(`${result.unparsed} line${result.unparsed === 1 ? '' : 's'} in the log could not be parsed, so the count below may miss something.`);
  lines.push(
    `Skill invoked: ${result.invoked} time${result.invoked === 1 ? '' : 's'} (Skill tool or slash command)${result.failedInvocations ? `; ${result.failedInvocations} attempt${result.failedInvocations === 1 ? '' : 's'} did not complete` : ''}.`,
    `Named by the skill and used: ${used.length} of ${named.length}${partly.length ? `; ${partly.length} more only partly read or only touched` : ''}.`,
  );
  for (const file of result.files) {
    if (hidden.includes(file)) continue;
    const who = file.by.length === 1 && file.by[0] === 'subagent' ? ' (by a subagent)' : '';
    lines.push(`- ${file.rel} [${file.named ? 'named' : 'not named in SKILL.md'}] — ${file.status}${who}`);
  }
  if (hidden.length) lines.push(`${hidden.length} file${hidden.length === 1 ? '' : 's'} that SKILL.md does not name ${hidden.length === 1 ? 'was' : 'were'} not used (--all lists them).`);
  lines.push(
    'What this does not show: whether an unused file mattered for this task (a skill often says to read',
    'only what the task needs), what an agent had in context from a preloaded skill, or how good the work was.',
  );
  return lines.join('\n');
}

// shortcut: the newest log in this folder's project stands in for "this session"; pass
// --transcript when another session is meant or several are running in the same folder.
function newestLog(cwd) {
  const dir = path.join(os.homedir(), '.claude', 'projects', cwd.replace(/[^a-zA-Z0-9]/g, '-'));
  let logs = [];
  try { logs = fs.readdirSync(dir).filter((f) => f.endsWith('.jsonl')).map((f) => path.join(dir, f)); } catch { /* reported below */ }
  return { dir, file: logs.sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs)[0] };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  const fail = (message) => { process.stderr.write(`${message}\n`); process.exit(1); };
  const at = args.indexOf('--transcript');
  const transcript = at >= 0 ? args[at + 1] : null;
  const wanted = args.find((arg, i) => !arg.startsWith('--') && (at < 0 || i !== at + 1));
  if (!wanted || !wanted.includes(':')) fail('usage: node mos_usage.mjs <plugin:skill> [--transcript <session.jsonl>] [--json]');
  const [pluginName, skillName] = wanted.split(':');
  const roots = pickRoots(routeRoots({ CLAUDE_PLUGIN_ROOT: path.resolve(HERE, '..', '..', '..'), MOS_ROUTE_CACHE: process.env.MOS_ROUTE_CACHE }));
  const plugin = catalog(roots).find((p) => p.name === pluginName);
  const skill = plugin && plugin.skills.find((s) => s.name === skillName || s.folder === skillName);
  if (!skill) fail(`skill ${wanted} was not found beside the episMOS plugin; run mos_catalog.mjs to see the names`);
  const newest = transcript ? null : newestLog(process.cwd());
  const logFile = transcript || newest.file;
  if (!logFile) fail(`no session log found in ${newest.dir}; pass --transcript <session.jsonl>`);
  let events;
  try { events = readLogs(logFile); } catch (error) { fail(`session log ${logFile} could not be read: ${error.code || error.message}`); }
  const result = usage({ plugin: plugin.name, name: skill.name, dir: path.join(plugin.dir, 'skills', skill.folder) }, events);
  process.stdout.write(args.includes('--json') ? JSON.stringify(result, null, 2) : `${renderUsage(result, { all: args.includes('--all') })}\n`);
}

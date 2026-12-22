'use strict';
(() => {
const editor = window.conductMOSLiveEditor;
if (!editor) return;

const panel = document.createElement('details');
panel.className = 'slide-notes';
panel.style.margin = '8px 22px';
panel.innerHTML = '<summary>Live Studio</summary><p class="help" id="live-session"></p>'
  + '<div class="buttons" id="live-reconnect"><label>Private Studio launch link<input type="password" autocomplete="off"></label><button>Connect</button></div>'
  + '<div class="buttons" id="live-pairing" hidden><button id="live-pair">Pair MCP client</button><button id="live-revoke">Revoke pairing</button>'
  + '<label id="live-secret" hidden>Temporary MCP token<input readonly type="password" autocomplete="off"></label><button id="live-copy" hidden>Copy token</button></div>'
  + '<section id="live-review" hidden><h2>Review AI proposal</h2><ul id="live-changes"></ul>'
  + '<div class="buttons"><button id="live-preview">Preview proposal</button><button id="live-approve" class="primary">Apply proposal</button>'
  + '<button id="live-reject">Reject proposal</button></div><iframe title="Proposed presentation" sandbox="allow-scripts" hidden></iframe></section>'
  + '<div class="buttons" id="live-conflict" hidden><button id="live-download">Download local draft</button><button id="live-reload">Use server version</button></div>'
  + '<details id="live-history" hidden><summary>Revision history</summary><ol reversed></ol></details>';
const status = document.getElementById('save-status');
status.after(panel);
const item = id => panel.querySelector('#live-' + id);
const reconnect = item('reconnect');
const preview = panel.querySelector('iframe');
Object.assign(preview.style, {width:'100%', height:'min(65vh, 480px)', border:'1px solid var(--line)', marginTop:'12px'});
let token = new URLSearchParams(location.hash.slice(1)).get('live');
if (token) history.replaceState(null, '', '#canvas');
let session, proposal, previewURL, queued, editRequest, actionRequest;
let attached = false, online = false, conflict = false, running = false, editAt = 0;
let warning = '';

function report() {
  const pending = Boolean(queued || editRequest || actionRequest);
  const revision = session ? 'Revision ' + session.revision : 'Live Studio';
  const latest = session?.history.at(-1);
  const saved = latest ? ' · last edit by ' + latest.author : ' · saved to this computer';
  const message = warning || (online ? revision + (pending ? ' · saving…' : saved) : 'Enter the private launch link to connect.');
  if (status.textContent !== message) status.textContent = message;
  status.classList.toggle('bad', Boolean(warning));
  const pairing = session ? 'Project ' + session.projectId + ' · ' + (session.paired ? 'MCP paired' : 'MCP unpaired') : 'Live Studio runs on this computer.';
  if (item('session').textContent !== pairing) item('session').textContent = pairing;
  reconnect.hidden = online;
  item('pairing').hidden = !session;
  item('pair').disabled = !online || pending || conflict || session?.paired;
  item('revoke').disabled = !online || Boolean(actionRequest) || !session?.paired;
  if (!online || !session?.paired) item('secret').querySelector('input').value = '';
  const showSecret = online && Boolean(item('secret').querySelector('input').value);
  item('secret').hidden = item('copy').hidden = !showSecret;
  item('review').hidden = !proposal;
  item('approve').disabled = !online || pending || conflict || editor.busy();
  item('reject').disabled = !online || Boolean(actionRequest);
  item('conflict').hidden = !conflict;
  item('reload').disabled = !online || Boolean(actionRequest);
  item('history').hidden = !session?.history.length;
  editor.refresh();
}

function closePreview() {
  if (previewURL) URL.revokeObjectURL(previewURL);
  previewURL = null;
  preview.removeAttribute('src');
  preview.hidden = true;
  item('preview').textContent = 'Preview proposal';
}

function receive(data) {
  const {project, proposal: nextProposal, ...nextSession} = data;
  session = nextSession;
  if (project) editor.show(project);
  if (!nextSession.pending || nextSession.pending !== proposal?.id) {
    closePreview();
    proposal = nextProposal;
    if (proposal) {
      panel.open = true;
      item('changes').replaceChildren(...proposal.changes.map(change => {
        const li = document.createElement('li');
        li.textContent = JSON.stringify(change);
        li.style.overflowWrap = 'anywhere';
        return li;
      }));
    }
  }
  const history = item('history').querySelector('ol');
  if (history.dataset.revision === String(session.revision)) return;
  history.dataset.revision = session.revision;
  history.replaceChildren(...session.history.slice().reverse().map(entry => {
    const li = document.createElement('li');
    li.textContent = 'Revision ' + entry.revision + ' · ' + entry.author + ' · ' + entry.summary;
    return li;
  }));
}

async function api(route, body) {
  const response = await fetch('/api/' + route, {
    method: 'POST',
    headers: {'Content-Type':'application/json', Authorization:'Bearer ' + token},
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(5000),
  });
  const data = await response.json();
  if (!response.ok) throw Object.assign(new Error(data.error), {status:response.status});
  return data;
}

function operation(extra = {}) {
  return {projectId:session.projectId, expectedRevision:session.revision, operationId:crypto.randomUUID(), ...extra};
}

function save(project) {
  queued = project;
  editAt = Date.now() + 280;
  report();
}

const adapter = {
  save,
  can: key => online && !queued && !editRequest && !actionRequest && !conflict && session?.[key],
  history(key) {
    if (adapter.can(key)) action(key, operation());
  },
};

function connectionError(error) {
  if (error.status === 403) token = null;
  if (!error.status || error.status === 403 || error.status >= 500) {
    online = false;
    warning = 'Live Studio disconnected. Local edits stay in this tab. Reconnect or download your project.';
  } else {
    warning = error.message;
  }
  panel.open = true;
}

async function tick() {
  if (!token || running) return;
  running = true;
  try {
    if (actionRequest) {
      const {route, body, onSuccess} = actionRequest;
      const data = await api(route, body);
      actionRequest = null;
      if (onSuccess) onSuccess(data);
      if (data.project && route !== 'state' && (queued || editor.busy())) {
        conflict = true;
        queued ??= editor.project();
        warning = 'The server changed while you were editing. Download your local draft or use the server version.';
      }
      receive(conflict ? {...data, project:undefined} : data);
    }
    if (!conflict && !editor.dragging() && (editRequest || (queued && Date.now() >= editAt))) {
      if (!editRequest) {
        editRequest = operation({project:queued});
        queued = null;
      }
      const data = await api('edit', editRequest);
      const committed = editRequest.project;
      editRequest = null;
      if (data.revision !== data.committedRevision && (queued || editor.busy())) {
        conflict = true;
        queued ??= editor.project();
        warning = 'Another Studio changed this project. Download your local draft or use the server version.';
      }
      if (data.revision === data.committedRevision || conflict) receive({...data, project:undefined});
      if (data.project && !queued && !editor.busy() && JSON.stringify(data.project) !== JSON.stringify(committed)) editor.show(data.project);
    }
    if ((!queued && !editRequest && !editor.busy()) || conflict || !session) {
      const data = await api('state', {
        ...(conflict ? {knownRevision:session.revision} : {knownRevision:session?.revision}),
        knownProposal:proposal?.id, selectedSlide:editor.selection(),
      });
      if (!attached) {
        editor.attach(adapter);
        attached = true;
      }
      if (data.project && !conflict && (queued || editor.busy())) {
        // The user began editing while a newer revision was in flight.
        if (queued) {
          conflict = true;
          warning = 'Another Studio changed this project. Download your local draft or use the server version.';
        }
        if (!queued) return;
      }
      receive(conflict ? {...data, project:undefined} : data);
    }
    online = true;
    if (!conflict) warning = '';
  } catch (error) {
    if (editRequest && error.status && error.status < 500 && error.status !== 403) {
      queued ??= editRequest.project;
      editRequest = null;
      conflict = true;
    }
    if (actionRequest && error.status && error.status < 500 && error.status !== 403) actionRequest = null;
    connectionError(error);
    if (conflict && online) warning = error.message + ' Download your local draft or use the server version.';
  } finally {
    running = false;
    report();
  }
}

function action(route, body, onSuccess) {
  if (actionRequest) return;
  actionRequest = {route, body, onSuccess};
  report();
  void tick();
}

function control(route, body, onSuccess) {
  if (online) action(route, {projectId:session.projectId, ...body}, onSuccess);
}

reconnect.querySelector('button').onclick = () => {
  const input = reconnect.querySelector('input');
  try {
    const url = new URL(input.value.trim());
    const value = new URLSearchParams(url.hash.slice(1)).get('live');
    if (url.origin !== location.origin || url.pathname !== '/' || !/^[\w-]{43}$/.test(value || '')) throw Error();
    token = value;
    input.value = '';
    void tick();
  } catch {
    warning = 'Use the launch link for this Studio address.';
    report();
  }
};
item('pair').onclick = () => control('pair', {}, data => {item('secret').querySelector('input').value = data.token;});
item('copy').onclick = async () => {
  try { await navigator.clipboard.writeText(item('secret').querySelector('input').value); }
  catch { warning = 'Clipboard unavailable. Select the temporary token field to copy it.'; report(); }
};
item('secret').querySelector('input').onfocus = event => {event.target.type = 'text'; event.target.select();};
item('secret').querySelector('input').onblur = event => {event.target.type = 'password';};
item('revoke').onclick = () => control('revoke', {});
item('approve').onclick = () => {
  if (proposal && !queued && !editRequest && !conflict && !editor.busy()) action('approve', operation({proposalId:proposal.id}));
};
item('reject').onclick = () => {
  if (proposal) control('reject', {proposalId:proposal.id});
};
item('preview').onclick = () => {
  if (!proposal) return;
  if (previewURL) { closePreview(); return; }
  const index = proposal.project.slides.findIndex(slide => slide.id === editor.selection());
  previewURL = URL.createObjectURL(new Blob([editor.presentation(proposal.project)], {type:'text/html'}));
  preview.src = previewURL + '#s' + (Math.max(0, index) + 1);
  preview.hidden = false;
  item('preview').textContent = 'Close preview';
};
item('download').onclick = editor.download;
item('reload').onclick = () => action('state', {}, () => {queued = null; editRequest = null; conflict = false;});
window.addEventListener('beforeunload', event => {
  if (queued || editRequest || actionRequest) event.preventDefault();
});
report();
void tick();
setInterval(tick, 350);
})();

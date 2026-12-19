// Offline adapter for the pinned coq-lsp worker, restricted to this skill's Joint.v example.
const fs = require('node:fs');
const path = require('node:path');
const base = path.resolve(process.argv[2]);
const text = fs.readFileSync(process.argv[3], 'utf8');
const origin = 'https://localhost';
const prefix = '/extension/wasm-bin/';
const uri = 'file:///workspace/Joint.v';
const events = new EventTarget();
const errors = new Set(), warnings = new Set(), definitions = new Set();
let version, assumptions;
function fail(message) {
  process.stderr.write(message+'\n', () => process.exit(1));
}
function deliver(data) {
  events.dispatchEvent(new MessageEvent('message', {data}));
}
function send(method, params, id) {
  deliver({jsonrpc:'2.0', id, method, params});
}
function finish(result) {
  if (errors.size) return fail([...errors].join('\n'));
  const done = result?.completed;
  if (done?.status?.[0] !== 'Yes' || done.range.end.line < text.trimEnd().split('\n').length-1)
    return fail('Incomplete document');
  const names = ['joint_floor', 'ten_units', 'sharp_case', 'missing_b', 'audited_proofs'];
  if (!version || !assumptions || names.some(n => !definitions.has(n)))
    return fail('Missing version, definitions or assumption report');
  const output = {version, assumptions, names, warnings: [...warnings]};
  process.stdout.write(JSON.stringify(output)+'\n', () => process.exit(0));
}
Object.assign(globalThis, {
  self: globalThis, WorkerGlobalScope: Object, window: {document:{}},
  location: {href: origin+prefix+'wacoq_worker.js'},
  addEventListener: events.addEventListener.bind(events),
  removeEventListener: events.removeEventListener.bind(events),
  importScripts: () => {},
  fetch: async input => {
    const url = new URL(input);
    const f = path.join(base, url.pathname.slice(prefix.length));
    if (url.origin !== origin || !url.pathname.startsWith(prefix) || !f.startsWith(base+path.sep))
      throw new Error('Unexpected worker URL');
    const raw = fs.readFileSync(f);
    return new Response(raw,{headers:{'Content-Length':String(raw.length),
      'Content-Type':f.endsWith('.wasm')?'application/wasm':'application/octet-stream'}});
  },
  postMessage: msg => {
    if (msg.error) return fail(JSON.stringify(msg.error));
    if (msg.method==='$/coq/serverVersion') version = msg.params;
    if (msg.method==='textDocument/publishDiagnostics' && msg.params.uri===uri) {
      for (const d of msg.params.diagnostics) {
        if (d.severity===1) errors.add(d.message);
        if (d.severity===2) warnings.add(d.message);
        if (d.message.endsWith(' is defined')) definitions.add(d.message.split(' ')[0]);
        if (/^(Axioms:|Closed under)/.test(d.message)) assumptions=d.message;
      }
    }
    if (msg.id===1) setImmediate(() => {
      send('initialized',{});
      send('textDocument/didOpen',{textDocument:{uri,version:1,languageId:'coq',text}});
      send('coq/getDocument',{textDocument:{uri,version:1}},2);
    });
    if (msg.id===2) setImmediate(() => finish(msg.result));
  }
});
globalThis.constructor = class DedicatedWorkerGlobalScope {};
console.log = console.error;
require(path.join(base,'wacoq_worker.js'));
deliver(origin+'/extension');
send('initialize',{processId:null,rootUri:'file:///workspace',capabilities:{},
  initializationOptions:{eager_diagnostics:true,show_coq_info_messages:true,show_notices_as_diagnostics:true}},1);
setTimeout(()=>fail('Worker did not finish'),180000);

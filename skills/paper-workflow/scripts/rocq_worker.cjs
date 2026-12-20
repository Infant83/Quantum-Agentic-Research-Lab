// Offline coq-lsp bridge. The caller verifies the VSIX before extracting it.
// Exit 0 means a complete diagnostic report, even when the proof failed.
const fs = require('node:fs');
const path = require('node:path');

if (process.argv.length !== 4) {
  console.error('Usage: node rocq_worker.cjs WASM_BIN SOURCE.v');
  process.exit(2);
}
const base = fs.realpathSync(process.argv[2]);
const text = new TextDecoder('utf-8', {fatal: true}).decode(fs.readFileSync(process.argv[3]));
const origin = 'https://localhost';
const prefix = '/extension/wasm-bin/';
const uri = 'file:///workspace/Proof.v';
const events = new EventTarget();
const seen = new Map();
let version;

function fail(message) {
  process.stderr.write(message + '\n', () => process.exit(1));
}

function deliver(data) {
  events.dispatchEvent(new MessageEvent('message', {data}));
}

function send(method, params, id) {
  deliver({jsonrpc: '2.0', id, method, params});
}

function collect(diagnostic) {
  const {line, character} = diagnostic.range.start;
  const {severity, message} = diagnostic;
  if (!Number.isInteger(line) || line < 0 || !Number.isInteger(character) || character < 0 ||
      ![1, 2, 3, 4].includes(severity) || typeof message !== 'string') {
    throw new Error('Invalid Rocq diagnostic');
  }
  // Eager notifications repeat earlier messages. Preserve all distinct errors
  // and keep identical assumption reports at different source locations.
  const entry = {line: line + 1, character, severity, message};
  seen.set(JSON.stringify(entry), entry);
}

function finish(result) {
  const done = result?.completed;
  const end = done?.range?.end;
  const lines = text.trimEnd().split('\n');
  const last = lines.length - 1;
  if (!version?.coq || done?.status?.[0] !== 'Yes' ||
      !Number.isInteger(end?.line) || !Number.isInteger(end?.character) ||
      end.line < last || (end.line === last && end.character < lines[last].length)) {
    return fail('Incomplete Rocq response: ' + JSON.stringify(done));
  }
  const diagnostics = [...seen.values()].sort((a, b) =>
    a.line - b.line || a.character - b.character || a.severity - b.severity);
  const report = {version, completed: true, diagnostics};
  process.stdout.write(JSON.stringify(report) + '\n', () => process.exit(0));
}

// The worker expects a browser. Serve its files from the local bundle only.
Object.assign(globalThis, {
  self: globalThis, WorkerGlobalScope: Object, window: {document: {}},
  location: {href: origin + prefix + 'wacoq_worker.js'},
  addEventListener: events.addEventListener.bind(events),
  removeEventListener: events.removeEventListener.bind(events),
  importScripts: () => {},
  fetch: async input => {
    const url = new URL(input);
    if (url.origin !== origin || !url.pathname.startsWith(prefix)) {
      throw new Error('Unexpected Rocq worker URL');
    }
    const file = fs.realpathSync(path.join(base, url.pathname.slice(prefix.length)));
    if (!file.startsWith(base + path.sep)) throw new Error('File outside worker bundle');
    const raw = fs.readFileSync(file);
    return new Response(raw, {headers: {
      'Content-Length': String(raw.length),
      'Content-Type': file.endsWith('.wasm') ? 'application/wasm' : 'application/octet-stream'
    }});
  },
  postMessage: msg => {
    if (msg.error) return fail(JSON.stringify(msg.error));
    if (msg.method === '$/coq/serverVersion') version = msg.params;
    if (msg.method === 'textDocument/publishDiagnostics' && msg.params.uri === uri) {
      for (const diagnostic of msg.params.diagnostics) collect(diagnostic);
    }
    if (!msg.method && msg.id === 1) setImmediate(() => {
      send('initialized', {});
      send('textDocument/didOpen', {textDocument: {uri, version: 1, languageId: 'coq', text}});
      send('coq/getDocument', {textDocument: {uri, version: 1}}, 2);
    });
    if (!msg.method && msg.id === 2) setImmediate(() => finish(msg.result));
  }
});
globalThis.constructor = class DedicatedWorkerGlobalScope {};
console.log = console.error;
require(path.join(base, 'wacoq_worker.js'));
deliver(origin + '/extension');
send('initialize', {
  processId: null, rootUri: 'file:///workspace', capabilities: {},
  initializationOptions: {
    eager_diagnostics: true, show_coq_info_messages: true, show_notices_as_diagnostics: true
  }
}, 1);
setTimeout(() => fail('Rocq worker did not finish'), 180000);

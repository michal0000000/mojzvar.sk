#!/usr/bin/env node
/**
 * Dev runner: Tailwind in watch mode + uvicorn with reload, one process tree.
 *
 *   npm run dev -- --host 0.0.0.0 --port 5555
 *
 * Any flag you pass after `--` is forwarded to the HTTP server. Ctrl+C stops both.
 */
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';

const { values } = parseArgs({
  options: {
    host: { type: 'string', default: process.env.HOST ?? '0.0.0.0' },
    port: { type: 'string', short: 'p', default: process.env.PORT ?? '8090' },
    'no-css': { type: 'boolean', default: false },
  },
  strict: true,
  allowPositionals: false,
});

const root = path.resolve(import.meta.dirname, '..');
const uvicorn = path.join(root, '.venv', 'bin', 'uvicorn');
const tailwind = path.join(root, 'node_modules', '.bin', 'tailwindcss');

if (!existsSync(uvicorn)) {
  console.error(`\n  chýba ${path.relative(root, uvicorn)} — spusti najprv: make install\n`);
  process.exit(1);
}

const jobs = [];

if (!values['no-css']) {
  jobs.push({ name: 'css', color: '\x1b[35m', cmd: tailwind, args: [
    '-i', './src/input.css',
    '-o', './assets/css/tailwind.css',
    '--minify', '--watch',
  ] });
}

jobs.push({ name: 'web', color: '\x1b[36m', cmd: uvicorn, args: [
  'app.main:app', '--reload', '--reload-dir', 'app',
  '--host', values.host, '--port', values.port,
] });

const RESET = '\x1b[0m';
let shuttingDown = false;

function pipeLines(stream, prefix, out) {
  let buffer = '';
  stream.setEncoding('utf8');
  stream.on('data', (chunk) => {
    buffer += chunk;
    const lines = buffer.split('\n');
    buffer = lines.pop() ?? '';
    for (const line of lines) out.write(`${prefix}${line}${RESET}\n`);
  });
  stream.on('end', () => {
    if (buffer) out.write(`${prefix}${buffer}${RESET}\n`);
  });
}

function shutdown(code = 0) {
  if (shuttingDown) return;
  shuttingDown = true;
  for (const job of jobs) {
    if (!job.child.killed) job.child.kill('SIGTERM');
  }
  setTimeout(() => process.exit(code), 300).unref();
}

for (const job of jobs) {
  const prefix = `${job.color}[${job.name}]${RESET} `;
  // stdin must stay open: Tailwind's watcher exits as soon as stdin hits EOF
  const child = spawn(job.cmd, job.args, { cwd: root, stdio: ['pipe', 'pipe', 'pipe'] });
  job.child = child;

  pipeLines(child.stdout, prefix, process.stdout);
  pipeLines(child.stderr, prefix, process.stderr);

  child.on('error', (err) => {
    console.error(`${prefix}${err.message}`);
    shutdown(1);
  });
  child.on('exit', (code, signal) => {
    if (shuttingDown) return;
    console.log(`${prefix}skončil (${signal ?? code}) — zastavujem ostatné procesy`);
    shutdown(code ?? 1);
  });
}

const url = `http://${values.host === '0.0.0.0' ? 'localhost' : values.host}:${values.port}`;
console.log(`\n  OPENWELD dev → ${url}\n  (Ctrl+C zastaví server aj Tailwind watch)\n`);

process.on('SIGINT', () => shutdown(0));
process.on('SIGTERM', () => shutdown(0));

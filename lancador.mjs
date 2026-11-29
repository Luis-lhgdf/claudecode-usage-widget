#!/usr/bin/env node
// Lançador do CC Widget pelo npm: `npx @luis-lhgdf/claudecode-usage-widget` ou, instalado, `ccwidget`.
//
// O widget é Python (só biblioteca padrão). O pacote do npm apenas distribui os arquivos;
// este lançador acha um Python 3.10+ na máquina e:
//   - sem argumentos: abre o widget com pythonw (sem janela de console) e devolve o terminal;
//   - com argumentos (report, usage, atalho, --help): roda no terminal e mostra a saída.

import { spawn, spawnSync } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const pasta = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);

/** Primeiro Python 3.10+ encontrado: o lançador `py` do Windows, depois python3 e python. */
function acharPython() {
  const candidatos = process.platform === 'win32' ? [['py', ['-3']], ['python', []], ['python3', []]] : [['python3', []], ['python', []]];
  for (const [cmd, pre] of candidatos) {
    const r = spawnSync(cmd, [...pre, '-c', 'import sys; print(sys.executable); print(sys.version_info >= (3, 10))'], { encoding: 'utf8', windowsHide: true });
    if (r.status !== 0 || !r.stdout) continue;
    const [exe, ok] = r.stdout.trim().split(/\r?\n/);
    if (ok === 'True' && exe && fs.existsSync(exe)) return exe;
  }
  return null;
}

const python = acharPython();
if (!python) {
  console.error('O CC Widget precisa do Python 3.10 ou mais novo, e não encontrei nenhum.');
  console.error('Instale em https://www.python.org/downloads/ (marque "Add python.exe to PATH") e rode de novo.');
  process.exit(1);
}

const env = { ...process.env, PYTHONPATH: [pasta, process.env.PYTHONPATH].filter(Boolean).join(path.delimiter) };

if (args.length === 0) {
  // pythonw não abre console; o widget continua rodando depois que o terminal fecha
  const pythonw = path.join(path.dirname(python), process.platform === 'win32' ? 'pythonw.exe' : path.basename(python));
  const exe = fs.existsSync(pythonw) ? pythonw : python;
  spawn(exe, [path.join(pasta, 'run_widget.pyw')], { cwd: pasta, env, detached: true, stdio: 'ignore', windowsHide: true }).unref();
  console.log('CC Widget aberto. Para criar o atalho na área de trabalho: ccwidget atalho');
} else {
  const r = spawnSync(python, ['-m', 'ccwidget', ...args], { cwd: pasta, env, stdio: 'inherit' });
  process.exit(r.status ?? 1);
}

import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { fileURLToPath } from 'node:url';
import { watch } from 'chokidar';
import { docs, prepare, updateBody } from './prepare.mjs';

const cli = fileURLToPath(new URL('./bin/astro.mjs', import.meta.resolve('astro/package.json')));
let child, pages;
async function restart() {
  if (child && child.exitCode === null && child.signalCode === null) {
    const stopped = once(child, 'exit');
    child.kill();
    await stopped;
  }
  pages = prepare(true);
  child = spawn(process.execPath, [cli, 'dev', '--ignore-lock', ...process.argv.slice(2)], { stdio: 'inherit' });
  child.once('exit', code => {
    if (!child.killed) process.exit(code ?? 1);
  });
}

await restart();
const watcher = watch(docs, { ignoreInitial: true, awaitWriteFinish: { stabilityThreshold: 150 } });
let timer;
let pending = Promise.resolve();
const changes = new Map();
watcher.on('all', (event, file) => {
  if (!/(\.md|_category_\.json|\.(avif|gif|jpe?g|png|svg|webp))$/i.test(file)) return;
  changes.set(file, event);
  clearTimeout(timer);
  timer = setTimeout(() => {
    const batch = [...changes];
    changes.clear();
    pending = pending.then(async () => {
      for (const [filename, action] of batch) {
        if (child.exitCode !== null || child.signalCode !== null || action !== 'change' || !updateBody(filename, pages)) {
          return restart();
        }
      }
    }).catch(error => console.error(error.message));
  }, 150);
});
for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => {
  clearTimeout(timer);
  watcher.close();
  child.kill(signal);
});

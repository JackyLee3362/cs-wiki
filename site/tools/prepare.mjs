import fs from 'node:fs';
import path from 'node:path';
import { createManifest, parsePage, renderSource } from './content.mjs';
import { buildNavigation } from './topics.mjs';
import { auditLinks, localImages } from './markdown.mjs';

const site = path.resolve(import.meta.dirname, '..');
export const docs = path.resolve(site, '../docs');
const output = path.join(site, 'src/content/docs');
const cache = path.join(site, '.wiki');
const marker = path.join(output, '.generated');

function write(file, data) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, data);
}

function clean() {
  if (fs.existsSync(output)) {
    if (fs.lstatSync(output).isSymbolicLink() || (!fs.existsSync(marker) && fs.readdirSync(output).length)) {
      throw new Error('无法确认生成目录的归属，保留 ' + output);
    }
    fs.rmSync(output, { recursive: true });
  }
  write(marker, 'Generated from docs/\n');
}

export function readSources() {
  const pages = [];
  const categories = new Map();
  const files = fs.readdirSync(docs, { recursive: true }).sort();
  for (const name of files) {
    const file = path.join(docs, name);
    const key = name.split(path.sep).join('/');
    if (path.basename(file) === '_category_.json') {
      categories.set(path.posix.dirname(key), JSON.parse(fs.readFileSync(file, 'utf8')));
    } else if (key.endsWith('.md')) {
      if (fs.lstatSync(file).isSymbolicLink()) throw new Error('不支持软链接正文 ' + key);
      pages.push(parsePage('docs/' + key, fs.readFileSync(file, 'utf8')));
    }
  }
  return { pages, categories };
}

function copyImages(page) {
  if (!page.body.includes('![')) return;
  for (const ref of localImages(page.body)) {
    const file = path.resolve(docs, path.dirname(page.source.slice(5)), decodeURIComponent(ref));
    if (!file.startsWith(docs + path.sep) || !/\.(avif|gif|jpe?g|png|svg|webp)$/i.test(file) ||
        !fs.realpathSync(file).startsWith(docs + path.sep)) {
      throw new Error(page.source + ' 无效图片 ' + ref);
    }
    write(path.join(output, path.relative(docs, file)), fs.readFileSync(file));
  }
}

function writePage(page) {
  copyImages(page);
  write(path.join(output, page.source.slice(5)), renderSource(page));
}

// Keep source-only metadata, drafts and diagnostics out of the public build directory.
export function prepare(development = false) {
  const { pages, categories } = readSources();
  const manifest = createManifest(pages, development);
  const visible = pages.filter(page => development || !page.draft);
  const { sidebar, topics } = buildNavigation(manifest.pages, categories);
  clean();
  for (const page of visible) writePage(page);
  const mermaid = development || visible.some(page => /(?:`{3,}|~{3,})\s*mermaid\b/.test(page.body));
  write(path.join(cache, 'manifest.json'), JSON.stringify({ ...manifest, sidebar, topics, mermaid }));
  // Include unpublished targets only in the server-side resolver to detect ambiguous links.
  const lookup = pages.map(({ source, id, title, draft }) => ({ source, id, title, draft }));
  write(path.join(cache, 'resolver.json'), JSON.stringify({ pages: lookup, production: !development }));
  if (!development) {
    const links = visible.flatMap(page => auditLinks(page.source, page.body, pages)
      .map(link => ({ source: page.source, ...link })));
    write(path.join(cache, 'links.json'), JSON.stringify(links, null, 2));
  }
  console.log('已生成 ' + visible.length + ' 篇文档和 ' + manifest.tags.length + ' 个标签');
  return pages;
}

// A body edit is picked up by Astro. Structural changes require a fresh route and link map.
export function updateBody(file, pages) {
  const source = 'docs/' + path.relative(docs, file).split(path.sep).join('/');
  const previous = pages.find(page => page.source === source);
  if (!previous) return false;
  const next = parsePage(source, fs.readFileSync(file, 'utf8'));
  const { body, ...metadata } = previous;
  if (Object.keys(metadata).some(key => String(previous[key]) !== String(next[key]))) return false;
  writePage(next);
  return true;
}

if (import.meta.main) prepare();

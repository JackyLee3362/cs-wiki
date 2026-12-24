import assert from 'node:assert/strict';
import fs from 'node:fs';
import { parse } from 'parse5';
import { readSources } from './prepare.mjs';
import { createManifest } from './content.mjs';

const json = file => JSON.parse(fs.readFileSync(file, 'utf8'));
const { pages: sources } = readSources();
const { pages, tags } = createManifest(sources, false);
const links = json('.wiki/links.json');
const known = json('tests/known-missing.json');
const reports = new Set();
const origin = 'https://wiki.jackylee.top';
const bySource = new Map(pages.map(page => [page.source, '/' + page.id + '/']));
const expected = new Set(['/', '/404.html', '/search/', '/tags/', ...bySource.values(), ...tags.map(t => '/' + t.id + '/')]);
const output = new Set(fs.readdirSync('dist', { recursive: true }).map(file => '/' + file.replaceAll('\\', '/')));
const html = [...output].filter(file => file.endsWith('.html')).map(file => file.replace(/index\.html$/, ''));
assert.deepEqual(new Set(html), expected, 'HTML 路由必须与公开清单一致');
assert.deepEqual(json('.wiki/manifest.json').pages, JSON.parse(JSON.stringify(pages)), '构建后的源文件或可见性已改变');
assert(![...output].some(file => /\.(mdx?|map)$|\/(?:\.wiki|\.astro|manifest\.json|links\.json)(?:\/|$)/.test(file)));

function collect(route) {
  const filename = 'dist' + route + (route.endsWith('/') ? 'index.html' : '');
  const dom = parse(fs.readFileSync(filename, 'utf8'));
  const ids = new Set();
  const refs = new Set();
  let headings = 0;
  function walk(node) {
    if (node.tagName === 'h1') headings++;
    for (const { name, value } of node.attrs ?? []) {
      if (name === 'id') ids.add(value);
      if (name === 'href' || name === 'src') {
        if (/^(?:local|file):/i.test(value)) reports.add(route + ' 本地资源 ' + value);
        const url = new URL(value, origin + route);
        if (url.origin === origin) refs.add(decodeURI(url.pathname + url.hash));
      }
    }
    node.childNodes?.forEach(walk);
  }
  walk(dom);
  if (headings !== 1) reports.add(route + ' H1 数量 ' + headings);
  return { ids, refs };
}

const routes = new Map(html.map(route => [route, collect(route)]));
for (const [route, { refs }] of routes) {
  for (const ref of refs) {
    const [dest, hash] = ref.split('#');
    if (output.has(dest) && !dest.endsWith('/')) continue;
    if (!routes.has(dest) || (hash && !routes.get(dest).ids.has(hash))) reports.add(route + ' → ' + ref);
  }
}
const reached = new Set(['/']);
for (const route of reached) {
  for (const link of routes.get(route).refs) {
    const dest = link.split('#')[0];
    if (routes.has(dest)) reached.add(dest);
  }
}
for (const route of expected) {
  if (route !== '/404.html' && route !== '/search/' && !reached.has(route)) reports.add('不可达 ' + route);
}

// Compare individual occurrences. Removing a stale link cannot mask a newly broken one.
for (const { source, line, url, href, kind } of links) {
  if (kind === 'draft') continue;
  if (kind === 'missing') {
    const allowed = known[source] ?? [];
    const index = allowed.indexOf(url);
    if (index < 0) reports.add(source + ':' + line + ' 新增缺失目标 ' + url);
    else allowed.splice(index, 1);
  } else {
    const target = new URL(href, origin);
    if (!routes.get(bySource.get(source))?.refs.has(decodeURI(target.pathname + target.hash))) {
      reports.add(source + ':' + line + ' 未输出 ' + href);
    }
  }
}

const sitemap = fs.readFileSync('dist/sitemap-0.xml', 'utf8');
const indexed = new Set([...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(([, href]) => {
  const url = new URL(href);
  assert.equal(url.origin, origin);
  return decodeURI(url.pathname);
}));
for (const route of indexed) if (!expected.has(route)) reports.add('站点地图包含未知页面 ' + route);
for (const route of bySource.values()) if (!indexed.has(route)) reports.add('站点地图缺少 ' + route);
const search = json('dist/pagefind/pagefind-entry.json');
assert.equal(search.languages['zh-cn']?.page_count, pages.length, '搜索索引数量不匹配');

if (reports.size) throw new Error([...reports].slice(0, 20).join('\n') + '\n共 ' + reports.size + ' 个错误');
const count = kind => links.filter(link => link.kind === kind).length;
console.log('验证通过：%d 个 HTML，%d 篇公开文档，%d 个标签，%d 个正文链接。', html.length, pages.length, tags.length, count('public'));
console.log('保留文字：%d 处指向草稿，%d 处历史缺失。详见 site/.wiki/links.json。', count('draft'), count('missing'));

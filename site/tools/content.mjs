import { posix as path } from 'node:path';
import { dump, load } from 'js-yaml';

// These routes preserve published content even when the filename alone suggests a different URL.
const legacyIds = new Map([
  ['docs/index.md', 'overview'],
  ['docs/theory/computer-network/index.md', 'theory/computer-network/chapters'],
  ['docs/theory/computer-organization/index.md', 'theory/computer-organization/chapters'],
  ...['app/git', 'app/container/docker', 'theory/artificial-intelligence', 'theory/information-theory',
      'theory/computer-network', 'theory/computer-organization']
    .map(dir => ['docs/' + dir + '/' + path.basename(dir) + '.md', dir]),
]);

export function routeId(source, slug) {
  const derived = source.slice('docs/'.length, -3).replace(/\/index$/, '');
  const id = String(slug ?? legacyIds.get(source) ?? derived).replace(/^\/|\/$/g, '').normalize('NFC');
  if (!source.startsWith('docs/') || !source.endsWith('.md') || id.endsWith('/index') ||
      source.split('/').at(-1).startsWith('_') ||
      id.split('/').some(s => !/^[\p{L}\p{N}_-][\p{L}\p{N}._-]*$/u.test(s)) ||
      /^(?:404(?:\.html)?|index|search|tags|pagefind|_astro)(?:\/|$)/.test(id)) {
    throw new Error(source + ' 无效或保留的路径 ' + id);
  }
  return id;
}

export function parsePage(source, raw) {
  const text = raw.replace(/^\uFEFF/, '');
  const match = text.match(/^---[ \t]*\r?\n([\s\S]*?)^---[ \t]*\r?$(?:\n|$)/m);
  const front = match?.index === 0 ? match : null;
  if (!front && /^---[ \t]*\r?\n/.test(text)) throw new Error(source + ' 缺少 YAML 结束标记');
  const data = front ? load(front[1], { filename: source }) ?? {} : {};
  if (Object.hasOwn(data, 'draft') && typeof data.draft !== 'boolean') throw new Error(source + ' draft 必须为布尔值');
  const body = text.slice(front?.[0].length ?? 0);
  const title = data.title?.trim() || body.match(/^#\s+(.+)$/m)?.[1].trim();
  if (!title) throw new Error(source + ' 缺少标题');
  const dates = [data.update_date].flat().filter(Boolean).map(value => new Date(value)).filter(date => {
    if (Number.isFinite(date.getTime())) return true;
    console.warn(source + ' 忽略无效 update_date');
    return false;
  });
  const tags = [data.tags].flat().filter(Boolean).map(tag => tag.trim()).filter(Boolean);
  const page = {
    source, id: routeId(source, data.slug), title, draft: data.draft ?? false,
    tags: [...new Set(tags)], position: data.sidebar_position, body,
    description: data.description?.trim() || undefined,
    lastUpdated: dates.length ? new Date(Math.max(...dates)) : undefined,
  };
  return page;
}

export function renderSource(page) {
  const { source, title, id, draft, description, lastUpdated } = page;
  const editUrl = 'https://github.com/jackylee3362/cs-wiki/edit/main/' + source.split('/').map(encodeURIComponent).join('/');
  const fields = { title, slug: id, draft, description, editUrl, lastUpdated };
  return '---\n' + dump(fields, { lineWidth: -1 }) + '---\n' + page.body;
}

function tagId(label) {
  const slug = label.replace(/([A-Z]+)([A-Z][a-z])/g, '$1-$2').replace(/([a-z\d])([A-Z])/g, '$1-$2')
    .replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '').toLowerCase();
  if (!slug) throw new Error('无法生成标签网址 ' + label);
  return 'tags/' + slug;
}

export function createManifest(documents, development) {
  const paths = new Map();
  const tags = new Map();
  const pages = [];
  for (const doc of documents) {
    const { id, source, title, draft, position } = doc;
    const key = id.toLowerCase();
    if (paths.has(key)) throw new Error('重复的路径 /' + id + '/ ' + paths.get(key) + ' 和 ' + source);
    paths.set(key, source);
    if (draft && !development) continue;
    pages.push({ id, source, title, draft, position, tags: doc.tags });
    for (const label of doc.tags) {
      const tag = tagId(label);
      if (!tags.has(tag)) tags.set(tag, { label, id: tag, pages: [] });
      const entries = tags.get(tag).pages;
      if (entries.at(-1) !== id) entries.push(id);
    }
  }
  return { pages, tags: [...tags.values()].sort((a, b) => a.label.localeCompare(b.label, 'zh-CN')) };
}

const names = {
  theory: '基础原理', lang: '编程语言', app: '应用与工具', framework: '开发框架与库',
  solution: '解决方案', skill: '技能', work: '工作', software: '软件资料', system: '系统',
  'theory/design-pattern': '设计模式', 'theory/protocol': '通信协议', 'theory/data-engineering': '数据工程',
  'theory/reading': '阅读材料', 'theory/distributed-systems': '分布式系统', 'theory/security': '安全',
  'theory/software-engineering': '软件工程', 'theory/product': '产品', 'lang/sql': 'SQL',
};

export function buildSidebar(pages, categories) {
  const tree = { children: new Map(), files: [] };
  for (const page of pages) {
    let parent = tree;
    const parts = page.source.split('/').slice(1, -1);
    for (const segment of parts) {
      if (!parent.children.has(segment)) parent.children.set(segment, { children: new Map(), files: [] });
      parent = parent.children.get(segment);
    }
    parent.files.push(page);
  }
  function items(node, dir = '') {
    const category = categories.get(dir);
    const index = category?.link?.id ?? (dir ? dir + '/index' : 'index');
    const landing = node.files.find(p => p.source === 'docs/' + index + '.md') ?? node.files.find(p => p.id === dir);
    const entries = node.files.map(page => {
      const first = page === landing;
      const name = first && dir ? '总览' : page.title;
      const label = page.draft ? '草稿 · ' + name : name;
      const item = { slug: page.id, label };
      if (first && dir) item.attrs = { 'data-section': dir };
      return { key: page.source, rank: first ? -1 : page.position, item };
    });
    for (const [name, child] of node.children) {
      const key = path.join(dir, name);
      const meta = categories.get(key);
      const group = items(child, key);
      const home = child.files.find(p => p.id === key);
      const label = meta?.label ?? names[key] ?? home?.title ?? name;
      const rank = dir ? meta?.position : Object.keys(names).indexOf(key) + 1 || undefined;
      entries.push({ key: 'docs/' + key, rank, item: { label, items: group, collapsed: meta?.collapsed ?? true } });
    }
    return entries.sort((a, b) => (a.rank ?? Infinity) - (b.rank ?? Infinity) ||
      a.key.localeCompare(b.key, 'en', { numeric: true })).map(entry => entry.item);
  }
  return items(tree);
}

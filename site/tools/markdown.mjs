import { posix as path } from 'node:path';
import { toString } from 'mdast-util-to-string';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import remarkParse from 'remark-parse';
import { unified } from 'unified';
import { visit } from 'unist-util-visit';

const parser = unified().use(remarkParse).use(remarkGfm).use(remarkMath);
const indexes = new WeakMap();
const absolute = /^(?:[a-z][\w+.-]*:|[/?#])/i;
const placeholder = url => !url || /^(?:local:|file:|[?#])/i.test(url);

export function localImages(body) {
  if (!body.includes('![')) return [];
  const tree = parser.parse(body);
  const definitions = new Map();
  visit(tree, 'definition', node => {
    if (!definitions.has(node.identifier)) definitions.set(node.identifier, node.url);
  });
  const files = new Set();
  visit(tree, ['image', 'imageReference'], node => {
    const url = node.url ?? definitions.get(node.identifier);
    if (url && !absolute.test(url)) files.add(url.split(/[?#]/, 1)[0]);
  });
  return [...files];
}

function indexPages(pages) {
  if (!indexes.has(pages)) indexes.set(pages, new Map(pages.map(page => [page.source, page])));
  return indexes.get(pages);
}

function lookup(source, name, pages) {
  if (name.includes('\\') || name.includes('\0')) return;
  const fromRoot = name.startsWith('docs/');
  const relative = fromRoot ? name.slice(5) : path.join(path.dirname(source.slice(5)), name);
  const normalized = path.normalize(relative);
  if (normalized.startsWith('../') || normalized === '..' || path.isAbsolute(normalized)) return;
  const files = indexPages(pages);
  const find = file => file.endsWith('.md')
    ? files.get(file)
    : files.get(file + '.md') ?? files.get(path.join(file, 'index.md'));

  // An explicit project path must never silently link to a different same-named page.
  if (fromRoot || name.startsWith('.')) return find('docs/' + normalized);
  const direct = find('docs/' + normalized) ?? find(path.join('docs', name));
  if (direct) return direct;
  const suffix = '/' + (name.endsWith('.md') ? name : name + '.md');
  const candidates = pages.filter(page => page.source.endsWith(suffix));
  if (candidates.length === 1) return candidates[0];
}

function resolveLink(source, url, pages) {
  if (/^(?:local|file):/i.test(url)) return { kind: 'missing' };
  if (!url || absolute.test(url)) return;
  const [, pathname, tail] = /^([^?#]+)(.*)$/.exec(url);
  let decoded;
  try {
    decoded = decodeURIComponent(pathname);
  } catch {
    return { kind: 'missing' };
  }
  if (decoded.startsWith('/')) return { kind: 'missing' };
  if (/\.(?!md$)[a-z][a-z0-9]*$/i.test(decoded)) return;
  const page = lookup(source, decoded, pages);
  if (!page) return { kind: 'missing' };
  const route = page.id.split('/').map(encodeURIComponent).join('/');
  return { target: page.source, kind: page.draft ? 'draft' : 'public', href: '/' + route + '/' + tail };
}

function inspect(tree, source, pages) {
  const links = new Map();
  visit(tree, ['link', 'definition'], node => {
    const resolved = resolveLink(source, node.url, pages);
    if (resolved) links.set(node, { url: node.url, line: node.position?.start.line, ...resolved });
  });
  return links;
}

export function auditLinks(source, body, pages) {
  return [...inspect(parser.parse(body), source, pages).values()];
}

function headings(tree, title) {
  const first = tree.children[0];
  if (first?.type === 'heading' && first.depth === 1 && toString(first).trim() === title) {
    tree.children.shift();
  }
  // Starlight supplies the page H1. Only shift sections under a retained source H1.
  let demote = false;
  visit(tree, 'heading', node => {
    if (node.depth === 1) demote = true;
    if (demote) node.depth = Math.min(node.depth + 1, 6);
  });
}

function diagram(value) {
  // Leave escaping to the HTML serializer. A failed or disabled renderer shows the source.
  return {
    type: 'wikiDiagram',
    data: {
      hName: 'pre',
      hProperties: { className: ['wiki-mermaid'] },
      hChildren: [{ type: 'text', value }],
    },
  };
}

function transform(tree, links, production) {
  const hidden = link => link?.kind === 'missing' || (production && link?.kind === 'draft');
  const unavailable = new Set();
  visit(tree, 'definition', node => {
    if (hidden(links.get(node))) unavailable.add(node.identifier);
  });

  function rewrite(node) {
    if (node.type === 'inlineMath' && node.value.includes('\u200b')) {
      node.value = node.value.replaceAll('\u200b', '');
      node.data.hChildren[0].value = node.value;
    }
    if (node.type === 'html' && node.value.startsWith('<!--')) {
      node.value = node.value.replace(/<!--[\s\S]*?-->/g, '');
      if (!node.value) return [];
    }
    if ((node.type === 'image' && placeholder(node.url)) ||
        (node.type === 'imageReference' && unavailable.has(node.identifier))) {
      return { type: 'text', value: node.alt || '' };
    }
    if (node.type === 'code' && node.lang === 'mermaid') return diagram(node.value);
    // The Spring XML examples are source literals, not HTML or a context: URI.
    if (node.type === 'html' && node.value === '<bean>') return { type: 'inlineCode', value: node.value };
    if (node.type === 'link' && node.url === 'context:component-scan' && toString(node) === node.url) {
      return { type: 'inlineCode', value: '<context:component-scan>' };
    }

    if (node.children) node.children = node.children.flatMap(rewrite);
    const link = links.get(node);
    if (hidden(link) || (node.type === 'linkReference' && unavailable.has(node.identifier))) {
      return node.children ?? [];
    }
    if (link) node.url = link.href;
    return node;
  }
  rewrite(tree);
}

export function wikiMarkdown({ pages, production = process.env.NODE_ENV === 'production' }) {
  return (tree, file) => {
    const list = typeof pages === 'function' ? pages() : pages;
    const source = file.path?.replaceAll('\\', '/').split('src/content/').at(-1);
    const page = indexPages(list).get(source);
    if (!page) return;
    const links = inspect(tree, source, list);
    headings(tree, page.title);
    transform(tree, links, production);
    // The topic directory replaces the old list visually. Keep its links and introduction accessible.
    if (source === 'docs/index.md') {
      const end = tree.children.findIndex(node => node.type === 'heading');
      const intro = tree.children.slice(0, end);
      if (end > 0 && intro.some(node => node.type === 'list')) {
        tree.children.splice(0, end, {
          type: 'overviewIndex', data: { hName: 'details' },
          children: [
            { type: 'paragraph', data: { hName: 'summary' }, children: [{ type: 'text', value: '原目录与说明' }] },
            ...intro,
          ],
        });
      }
    }
  };
}

import assert from 'node:assert/strict';
import test from 'node:test';
import { createMarkdownProcessor } from '@astrojs/markdown-remark';
import { unified } from 'unified';
import remarkParse from 'remark-parse';
import { toString } from 'mdast-util-to-string';
import { visit } from 'unist-util-visit';
import { auditLinks, localImages, wikiMarkdown } from '../tools/markdown.mjs';

const source = 'docs/topics/index.md';
const pages = [
  { source, id: 'topics', title: '主题' },
  { source: 'docs/index.md', id: 'overview' },
  { source: 'docs/lang/index.md', id: 'lang' },
  { source: 'docs/app/git/git.md', id: 'app/git' },
  { source: 'docs/work/例 1.md', id: 'work/例 1' },
  { source: 'docs/topics/notes.md', id: 'topics/notes', draft: true },
];

function transform(text, options = {}) {
  const processor = unified().use(remarkParse).use(wikiMarkdown, { pages, production: true, ...options });
  return processor.runSync(processor.parse(text), { path: '/repo/site/src/content/' + source });
}

function collect(tree, type) {
  const nodes = [];
  visit(tree, type, (node) => { nodes.push(node); });
  return nodes;
}

test('resolve project links, index shorthand, dotted paths and UTF-8 exactly once', () => {
  const tree = transform([
    '[git](docs/app/git/git.md?ref=1#特点)',
    '[总览](../index.md)',
    '[语言](lang/index)',
    '[中文](../work/%E4%BE%8B%201.md#%E7%AB%A0)',
    '[外部](https://example.org/docs/a.md)',
    '[锚点](#特点)',
    '[页面](/search/?q=git)',
  ].join(' '));
  assert.deepEqual(collect(tree, 'link').map((node) => node.url), [
    '/app/git/?ref=1#特点', '/overview/', '/lang/', '/work/%E4%BE%8B%201/#%E7%AB%A0',
    'https://example.org/docs/a.md', '#特点', '/search/?q=git',
  ]);
});

test('strip unresolved and production-only draft links, including reference definitions', () => {
  const input = '[**草稿**][note] [待补充](docs/missing.md) [总览][home]\n\n[note]: notes.md\n[home]: docs/index.md';
  const prod = transform(input);
  assert.equal(toString(prod.children[0]), '草稿 待补充 总览');
  assert.equal(collect(prod, 'strong').length, 1);
  assert.equal(collect(prod, 'link').length, 0);
  assert.equal(collect(prod, 'linkReference').length, 1);
  assert.deepEqual(collect(prod, 'definition').map((node) => node.url), ['/overview/']);
  const dev = transform(input, { production: false });
  assert.deepEqual(collect(dev, 'definition').map((node) => node.url), ['/topics/notes/', '/overview/']);
  assert.equal(collect(transform('[草稿](notes.md)'), 'link').length, 0);
  assert.equal(collect(transform('[草稿](notes.md)', { production: false }), 'link')[0].url, '/topics/notes/');
});

test('audit uses the same resolution rules and ignores code, comments and external URLs', () => {
  const input = [
    '[总览](docs/index.md#站点) [草稿](notes.md)',
    '[错误](docs/%ZZ.md) [越界](%2e%2e/%2e%2e/docs/index.md)',
    '[外部](//example.com/a.md) `[示例](docs/missing.md)`',
    '<!-- [注释](docs/missing.md) -->',
    '```md', '[内容](docs/lang/index.md)', '```',
  ].join('\n');
  const audit = auditLinks(source, input, pages);
  assert.deepEqual(audit.map(({ kind }) => kind), ['public', 'draft', 'missing', 'missing']);
  assert.equal(audit[0].href, '/overview/#站点');
  assert.equal(audit[1].target, 'docs/topics/notes.md');
  assert.equal(audit[2].line, 2);
  assert.doesNotMatch(JSON.stringify(transform(input)), /<!--/);
  assert.equal(collect(transform(input), 'code')[0].value, '[内容](docs/lang/index.md)');
});

test('remove a repeated title, demote distinct headings and keep H6 within bounds', () => {
  const tree = transform('# 主题\n\n## 介绍\n\n# 正文\n\n## 二级\n\n###### 六级');
  assert.deepEqual(collect(tree, 'heading').map((node) => [node.depth, toString(node)]),
    [[2, '介绍'], [2, '正文'], [3, '二级'], [6, '六级']]);
});

test('handle legacy XML examples, private image URLs and Mermaid as text', () => {
  const tree = transform([
    '<context:component-scan> 与 <bean> 示例',
    '![不可用](local://private/photo.png) ![空]() ![保留](./public.png)',
    '```mermaid', 'graph LR; A-->B</pre>', '```',
  ].join('\n'));
  assert.deepEqual(collect(tree, 'inlineCode').map(node => node.value), ['<context:component-scan>', '<bean>']);
  assert.deepEqual(collect(tree, 'image').map((node) => node.url), ['./public.png']);
  assert.doesNotMatch(JSON.stringify(tree), /private/);
  assert.match(toString(tree), /不可用 空/);
  const diagram = tree.children.at(-1);
  assert.equal(diagram.data.hName, 'pre');
  assert.deepEqual(diagram.data.hChildren, [{ type: 'text', value: 'graph LR; A-->B</pre>' }]);
});

test('only collect referenced local images, without query, fragment or private file locations', () => {
  const input = [
    '![本地](./图%201.png#detail) ![图片][name] ![重复][name]',
    '![外部](https://example.com/1.jpg) ![CDN](//cdn.example.org/logo.png) ![绝对](/logo.svg)',
    '![锚点](#图片) ![不可用][local] ![空]()',
    '`![示例](docs/x.png)`',
    '',
    '[name]: ../img/photo.jpg?v=2',
    '[unused]: ./unused.png',
    '[local]: local://private/path',
  ].join('\n');
  assert.deepEqual(localImages(input), ['./图%201.png', '../img/photo.jpg']);
  assert.doesNotMatch(JSON.stringify(transform(input)), /private/);
});

test('a relative suffix must match exactly one source and explicit project paths never fall back', () => {
  const input = '[简写](git.md) [指定](docs/git.md) [附件](./asset.pdf)';
  const matches = auditLinks(source, input, pages);
  assert.deepEqual(matches.map(entry => entry.kind), ['public', 'missing']);
  const extra = [...pages, { source: 'docs/other/git.md', id: 'other/git' }];
  assert.equal(auditLinks(source, input, extra)[0].kind, 'missing');
  assert.deepEqual(collect(transform(input, { pages: () => extra }), 'link').map(node => node.url), ['./asset.pdf']);
});

test('the original overview index remains available without duplicating the main navigation', async () => {
  const renderer = await createMarkdownProcessor({
    syntaxHighlight: false,
    remarkPlugins: [[wikiMarkdown, { pages, production: true }]],
  });
  const input = '导言\n\n- [语言](docs/lang/index.md)\n\n## 入门\n\n步骤';
  const { code } = await renderer.render(input, { fileURL: new URL('file:///repo/site/src/content/docs/index.md') });
  assert.match(code, /<details>.*导言.*href="\/lang\/".*<\/details>.*<h2.*入门/s);
});

test('Astro renderer escapes diagram content and keeps the reference target and fragment', async () => {
  const renderer = await createMarkdownProcessor({
    syntaxHighlight: false,
    remarkPlugins: [[wikiMarkdown, { pages, production: true }]],
  });
  const input = '[总览][overview]\n\n[overview]: docs/index.md#内容\n\n```mermaid\nA</pre><b>example</b>\n```';
  const { code } = await renderer.render(input, { fileURL: new URL('file:///repo/site/src/content/' + source) });
  assert.match(decodeURI(code), /href="\/overview\/#内容"/);
  assert.match(code, /<pre class="wiki-mermaid">/);
  assert.doesNotMatch(code, /<b>example/);
});

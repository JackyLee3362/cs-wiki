import test from 'node:test';
import assert from 'node:assert/strict';
import { parsePage, routeId, createManifest, renderSource, buildSidebar } from '../tools/content.mjs';

const page = (name, fields = '', body = '正文') =>
  parsePage('docs/' + name + '.md', '---\ntitle: 示例\n' + fields + '\n---\n' + body);

test('old directory URLs, numbered chapters and same-name articles stay distinct', () => {
  assert.equal(routeId('docs/index.md'), 'overview');
  assert.equal(routeId('docs/app/git/git.md'), 'app/git');
  assert.equal(routeId('docs/theory/computer-network/index.md'), 'theory/computer-network/chapters');
  assert.equal(routeId('docs/theory/computer-network/computer-network.md'), 'theory/computer-network');
  assert.equal(routeId('docs/theory/computer-organization/index.md'), 'theory/computer-organization/chapters');
  assert.equal(routeId('docs/theory/computer-organization/computer-organization.md'), 'theory/computer-organization');
  assert.equal(routeId('docs/theory/operating-system/index.md'), 'theory/operating-system');
  assert.equal(routeId('docs/theory/1-c/1.2-章节.md'), 'theory/1-c/1.2-章节');
  assert.equal(routeId('docs/custom.md', '/some/page/'), 'some/page');
  for (const bad of ['/', '../outside', 'tags/x', 'search', '404', 'a//b', 'a%2fb', '/.hidden']) {
    assert.throws(() => routeId('docs/test.md', bad));
  }
  assert.throws(() => createManifest([page('x'), page('x/index')], false));
});

test('draft is boolean only and empty placeholders do not change the body', () => {
  const p = page('a', 'description:\ntags: [安全, null]\ndraft: false\nupdate_date: [2020-01-03, 2026-01-01]');
  assert.equal(p.draft, false);
  assert.deepEqual(p.tags, ['安全']);
  assert.equal(p.lastUpdated.toISOString().slice(0, 10), '2026-01-01');
  assert.ok(!renderSource(p).includes('description:'));
  assert.ok(renderSource(p).endsWith('正文'));
  assert.throws(() => page('a', 'draft: "false"'));
  assert.throws(() => page('a', 'draft:'));
  assert.equal(parsePage('docs/a.md', '# GitBook\n').title, 'GitBook');
  assert.throws(() => parsePage('docs/a.md', '文章没有标题'));
  assert.throws(() => parsePage('docs/a.md', '---\ndraft: true\n# 没有结束标记'));
});

test('production visibility controls pages, labels, categories and display order', () => {
  const docs = [page('app/a', 'tags: [macOS, AI]\nsidebar_position: 7'), page('app/b', 'tags: [ai]'),
    page('lang/hidden', 'draft: true\ntags: [未发布]'), page('app/index'), page('app/c', 'sidebar_position: 1')];
  const prod = createManifest(docs, false);
  assert.equal(prod.pages.length, 4);
  assert.ok(!JSON.stringify(prod).includes('未发布'));
  assert.deepEqual(prod.tags.find(t => t.id === 'tags/ai').pages, ['app/a', 'app/b']);
  assert.ok(prod.tags.some(t => t.id === 'tags/mac-os'));
  const side = buildSidebar(prod.pages, new Map([['app', {label: '软件'}]]));
  assert.equal(side.length, 1);
  assert.equal(side[0].label, '软件');
  assert.deepEqual(side[0].items.map(i => i.slug), ['app', 'app/c', 'app/a', 'app/b']);
  assert.equal(createManifest(docs, true).pages.length, 5);
});

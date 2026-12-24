import test from 'node:test';
import assert from 'node:assert/strict';
import { buildSidebar, createManifest, parsePage } from '../tools/content.mjs';
import { readSources } from '../tools/prepare.mjs';
import { buildNavigation } from '../tools/topics.mjs';

test('the same navigation covers every visible article once and preserves the foundation tree', () => {
  const { pages: sources, categories } = readSources();
  for (const development of [false, true]) {
    const { pages } = createManifest(sources, development);
    const { sidebar, topics } = buildNavigation(pages, categories);
    const original = pages.filter(p => p.source === 'docs/index.md' || p.source.startsWith('docs/theory/'));
    assert.deepEqual(sidebar.slice(0, 2), buildSidebar(original, categories));
    assert.deepEqual(topics.map(topic => topic.label), ['开发', '数据', '运维', 'AI', '应用']);
    const anchors = topics.flatMap(t => [t.id, ...t.groups.map(g => g.id)]);
    assert.equal(anchors.length, new Set(anchors).size);
    const articles = topics.flatMap(t => t.groups.flatMap(g => g.items.map(item => item.id)));
    const expected = pages.filter(p => !original.includes(p)).map(p => p.id);
    assert.deepEqual(articles.sort(), expected.sort());
    const slugs = items => items.flatMap(i => i.items ? slugs(i.items) : i.slug ? [i.slug] : []);
    assert.deepEqual(slugs(sidebar).sort(), pages.map(p => p.id).sort());
  }
});

test('source paths classify articles regardless of custom URLs and omit draft-only groups', () => {
  const sources = [
    parsePage('docs/lang/sql/select.md', '---\ntitle: SELECT\nslug: /query\n---\n'),
    parsePage('docs/lang/java/index.md', '# Java'),
    parsePage('docs/app/ai/editor.md', '---\ntitle: Editor\ndraft: true\n---\n'),
    parsePage('docs/solution/harbor-image-publish.md', '# Harbor'),
    parsePage('docs/app/note/test.md', '# Notes'),
  ];
  const { topics } = buildNavigation(createManifest(sources, false).pages, new Map());
  assert.deepEqual(topics.map(t => [t.label, ...t.groups.flatMap(g => g.items.map(p => p.id))]), [
    ['开发', 'lang/java'], ['数据', 'query'], ['运维', 'solution/harbor-image-publish'], ['应用', 'app/note/test'],
  ]);
});

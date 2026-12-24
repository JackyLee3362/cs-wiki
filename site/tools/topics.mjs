import { buildSidebar } from './content.mjs';

// Match the most specific file or directory under docs/, independently of published URLs.
const sections = [
  ['development', '开发', [
    ['languages', '编程语言', ['lang']],
    ['frameworks', '框架与后端', ['framework', 'app/server', 'work/microservices']],
    ['git', 'Git 与代码托管', ['app/git']],
    ['editors', '编辑器与 IDE', ['app/editor', 'app/vscode', 'app/devtools/idea', 'app/devtools/compare-code-editor']],
    ['devtools', '开发工具与构建', ['app/devtools', 'app/android', 'solution/java-process-debug-sop', 'software/moc-api-收集']],
    ['websites', '博客与建站', ['app/blog']],
    ['projects', '项目与源码', ['skill', 'solution/open-project-structure-best-practice']],
    ['career', '开发经验与阅读', ['work']],
  ]],
  ['data', '数据', [
    ['sql', 'SQL', ['lang/sql']],
    ['databases', '数据库', ['app/database', 'work/redis']],
    ['clients', '数据库客户端与管理', ['app/database-cli']],
    ['analysis', '分析与可视化', ['app/science', 'software/moc-data-analystic-数据分析']],
  ]],
  ['operations', '运维', [
    ['linux', 'Linux', ['system/linux', 'app/linux', 'solution/linux-scheduled-task-operations']],
    ['systems', '桌面系统与虚拟机', ['system', 'app/macos', 'app/windows']],
    ['terminal', '终端与命令行', ['app/terminal', 'software/moc-tool-cmd']],
    ['network', '网络与代理', ['app/network', 'solution/squid-restricted-proxy']],
    ['containers', '容器与镜像', ['app/container', 'solution/harbor-image-publish']],
    ['hosting', '部署与监控', ['app/ops', 'solution']],
    ['backup', '备份与同步', ['app/backup', 'app/cloud-storage', 'solution/cryptomator-encrypted-sync']],
    ['security', '安全与加密', ['app/security']],
  ]],
  ['ai', 'AI', [
    ['ai-tools', 'AI 工具', ['app/ai']],
    ['ai-workflows', 'AI 工作流', ['solution/tool-research-pipeline']],
    ['ai-reading', '模型与资料', ['model', 'software/moc-ai']],
  ]],
  ['apps', '应用', [
    ['notes', '笔记与知识管理', ['app/note']],
    ['browsers', '浏览器与书签', ['app/browser']],
    ['files', '文件与文档', ['app/files']],
    ['media', '影音与图像', ['app/media']],
    ['communication', '通信与资讯', ['app/communication', 'app/information']],
    ['productivity', '办公与效率', ['app/productivity', 'app/finance', 'app/input', 'software/moc-erp']],
    ['software', '软件与工具合集', ['app', 'software']],
  ]],
];

function rank(page) {
  const dir = page.source.slice('docs/'.length, page.source.lastIndexOf('/'));
  return page.source.endsWith('/index.md') || page.id === dir ? -1 : page.position ?? Infinity;
}

export function buildNavigation(pages, categories) {
  const groups = new Map();
  const topics = sections.map(([id, label, entries]) => ({
    id, label,
    groups: entries.map(([key, name, paths]) => {
      const group = { id: key, label: name, items: [] };
      for (const path of paths) groups.set(path, group);
      return group;
    }),
  }));

  const original = [];
  for (const page of pages) {
    const parts = page.source.slice('docs/'.length, -3).split('/');
    while (parts.length && !groups.has(parts.join('/'))) parts.pop();
    const group = groups.get(parts.join('/'));
    if (group) group.items.push(page);
    else original.push(page);
  }

  const sidebar = buildSidebar(original, categories);
  for (const topic of topics) {
    topic.groups = topic.groups.filter(group => group.items.length);
    if (!topic.groups.length) continue;
    for (const group of topic.groups) {
      group.items.sort((a, b) => rank(a) - rank(b) || a.title.localeCompare(b.title, 'zh-CN', { numeric: true }));
      group.items = group.items.map(({ id, title, draft }) => ({
        id, label: draft ? '草稿 · ' + title : title,
      }));
      group.href = group.items.length === 1 ? '/' + group.items[0].id + '/' : '/overview/#' + group.id;
    }
    sidebar.push({
      label: topic.label, collapsed: true,
      items: [
        { label: '总览', link: '/overview/#' + topic.id, attrs: { 'data-section': topic.id } },
        ...topic.groups.map(group => ({
          label: group.label, collapsed: true,
          items: group.items.map(({ id, label }) => ({ slug: id, label })),
        })),
      ],
    });
  }
  return { sidebar, topics: topics.filter(topic => topic.groups.length) };
}

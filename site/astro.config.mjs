import fs from 'node:fs';
import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import starlight from '@astrojs/starlight';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import { wikiMarkdown } from './tools/markdown.mjs';

const resolver = JSON.parse(fs.readFileSync(new URL('./.wiki/resolver.json', import.meta.url)));
const { sidebar, mermaid } = JSON.parse(fs.readFileSync(new URL('./.wiki/manifest.json', import.meta.url)));

export default defineConfig({
  site: 'https://wiki.jackylee.top',
  output: 'static',
  trailingSlash: 'always',
  markdown: {
    processor: unified({
      smartypants: false,
      remarkPlugins: [[wikiMarkdown, resolver], remarkMath],
      rehypePlugins: [[rehypeKatex, { strict: code => code === 'unicodeTextInMathMode' ? 'ignore' : 'warn' }]],
    }),
  },
  integrations: [
    starlight({
      title: '计算机知识库',
      description: '计算机基础、工具与实践笔记',
      locales: { root: { lang: 'zh-CN', label: '简体中文' } },
      favicon: '/favicon.svg',
      social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/jackylee3362/cs-wiki' }],
      sidebar: [...sidebar, { label: '全部标签', link: '/tags/' }],
      routeMiddleware: './src/navigation.ts',
      customCss: ['katex/dist/katex.min.css', './src/styles/wiki.css'],
      expressiveCode: {
        shiki: {
          langAlias: {
            conf: 'ini', config: 'ini', sshconfig: 'ini', Makefile: 'makefile',
            'explore.exe': 'bat', jinja2: 'jinja', ejs: 'html', everything: 'txt', thrift: 'txt',
          },
        },
      },
      components: {
        Header: './src/components/Header.astro',
        ...(mermaid ? { MarkdownContent: './src/components/Mermaid.astro' } : {}),
        PageTitle: './src/components/PageTitle.astro',
      },
    }),
  ],
});

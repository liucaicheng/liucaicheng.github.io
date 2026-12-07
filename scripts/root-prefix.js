/* global hexo */
'use strict';
// 网站部署在子路径（root: /caicheng/）时，文章正文里手写的 HTML（如 <img src="/img/...">）
// 不会被 Hexo 自动加前缀。这里在渲染后补上 root；已经带前缀的（Markdown 图片）跳过。
hexo.extend.filter.register('after_post_render', function (data) {
  const root = hexo.config.root || '/';
  if (root === '/') return data;
  data.content = data.content.replace(/(\s(?:src|href)=")(\/[^"]*)"/g, (m, attr, path) => {
    if (path.startsWith('//') || path.startsWith(root)) return m;
    return `${attr}${root}${path.slice(1)}"`;
  });
  return data;
});

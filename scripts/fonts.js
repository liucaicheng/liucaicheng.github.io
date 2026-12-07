/* global hexo */
'use strict';
// 把 @fontsource/noto-sans-sc 的字体文件发布到 /fonts/noto-sans-sc/，并生成一份合并的 CSS。
// 字体按 unicode-range 切片，浏览器只下载页面实际用到的那部分。
const fs = require('fs');
const path = require('path');

const PKG = path.join(hexo.base_dir, 'node_modules', '@fontsource', 'noto-sans-sc');
const WEIGHTS = [400, 500, 700];
const URL_BASE = '/fonts/noto-sans-sc/';
const PUBLIC_BASE = (hexo.config.root || '/') + 'fonts/noto-sans-sc/';

hexo.extend.generator.register('noto-sans-sc', function () {
  if (!fs.existsSync(PKG)) return [];
  const routes = [];
  let css = '';
  for (const w of WEIGHTS) {
    let src = fs.readFileSync(path.join(PKG, `${w}.css`), 'utf8');
    // 只保留 woff2（所有现代浏览器都支持），并改成站内绝对路径
    src = src.replace(/src: url\(\.\/files\/([^)]+\.woff2)\) format\('woff2'\), url\([^)]+\) format\('woff'\);/g,
      (_, f) => `src: url(${PUBLIC_BASE}${f}) format('woff2');`);
    css += src + '\n';
    for (const m of src.matchAll(/noto-sans-sc-[\w-]+\.woff2/g)) {
      const f = m[0];
      routes.push({ path: URL_BASE.slice(1) + f, data: () => fs.createReadStream(path.join(PKG, 'files', f)) });
    }
  }
  routes.push({ path: URL_BASE.slice(1) + 'fonts.css', data: css });
  return routes;
});

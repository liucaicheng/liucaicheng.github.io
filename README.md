# Caicheng 的小站

基于 Hexo 7，推送到 `main` 分支后由 GitHub Actions 自动部署到 GitHub Pages。

## 写新文章

```powershell
npx hexo new "文章标题"
```

会在 `source/_posts/` 生成文件，开头这样写：

```markdown
---
title: 文章标题
date: 2026-12-06 20:00:00
categories: ["Cooker"]   # Programmer / Cooker / Fitnesser / Baller / Driver / Learner / Blogger
tags: ["湘菜"]
index_img: /img/covers/cooker.svg   # 首页封面，可换成自己的照片
excerpt: "一句话摘要，显示在首页"
---

正文……
```

图片放在 `source/img/` 下，文中用 `![说明](/img/xxx.jpg)` 引用。

## 本地预览

```powershell
npx hexo server     # http://localhost:4000
```

## 主题

使用 Fluid，配色等配置在 `_config.fluid.yml`。

## 发布

```powershell
git add -A
git commit -m "新文章"
git push
```

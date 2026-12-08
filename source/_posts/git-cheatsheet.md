---
published: false
title: "Git 常用命令速查"
date: 2026-12-06 09:00:00
categories: ["Renderer"]
tags: ["Git", "工具"]
index_img: /img/covers/renderer.svg
excerpt: "日常开发里最常用的一组 Git 命令，按场景整理。"
---

## 日常提交

```bash
git status
git add -A
git commit -m "描述这次改动"
git push
```

## 分支

```bash
git switch -c feature/xxx   # 新建并切换分支
git rebase main             # 基于最新 main 整理提交
```

## 撤销

```bash
git restore <file>          # 丢弃工作区改动
git reset --soft HEAD~1     # 撤销上一次提交，保留改动
```

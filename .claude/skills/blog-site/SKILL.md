---
name: blog-site
description: Maintain and publish the user's personal blog (Hexo 7 + Fluid theme) in D:\github_setting, live at https://liucaicheng.github.io. Use this whenever the user wants to write or edit a post (生活/篮球/健身/下厨/车/学习/工作), change the homepage slogan, banner, colors, fonts, about page or categories, add photos to a post, preview the site, or publish/push/update the website (更新网站、推送上线、发布文章) — even if they just say "改一下首页" or "写篇博客". For drawing anime covers or banners, use the blog-cover skill together with this one.
---

# 个人博客：维护与发布

- 源码：`D:\github_setting`（git 仓库，分支 `main`，远程 `liucaicheng/liucaicheng.github.io`）
- 线上：https://liucaicheng.github.io/ （根路径，`_config.yml` 里 `root: /`）
- 技术栈：Hexo **7.3**（本机 Node 21.6，装不了 Hexo 8，它要 Node ≥ 20.19 的 require(esm)）+ Fluid 1.9.9（npm 包，在 `node_modules/hexo-theme-fluid`）
- 部署：推送到 `main` → GitHub Actions（`.github/workflows/pages.yml`）构建并发布，Pages 的 Source 已设为 GitHub Actions
- 配图：动漫封面/首页大图由 **blog-cover** skill 负责（本地 ComfyUI）

## 文件地图

| 想改什么 | 改哪里 |
| --- | --- |
| 站点标题、副标题、网址 | `_config.yml` |
| 首页标语、配色、导航、头图、头像、页脚 | `_config.fluid.yml`（只写覆盖项，完整选项见 `node_modules/hexo-theme-fluid/_config.yml`） |
| 自定义样式（字体排版、卡片、头图文字阴影、关于页卡片） | `source/css/custom.css` |
| 文章 | `source/_posts/<slug>.md` |
| 关于页 | `source/about/index.md`（HTML 卡片，`.er-card`） |
| 图片 | 文章配图 `source/img/posts/<slug>/`，封面 `source/img/covers/`，头图 `source/img/banner.jpg` |
| 自托管字体（思源黑体切片） | `scripts/fonts.js`（来自 `@fontsource/noto-sans-sc`） |
| 子路径部署时给正文 HTML 补前缀 | `scripts/root-prefix.js`（root 为 `/` 时不生效） |

## 用户的风格（别改回去）

- 界面安静：中性灰白底、柔和深灰蓝文字（`#3c4858`/`#2c3e50`），只用一种天空蓝点缀。用户嫌过“花里胡哨”“颜色乱”、嫌绿色字不舒服；动漫感交给插画，不靠界面颜色。
- 首页标语：洛奇的台词 `It's about how hard you can get hit and keep moving forward.  - Rocky Balboa`
- 身份标签（-er 风格）：**Renderer. Cooker. Lifter. Baller. Racer.**，外加 Learner、Blogger。这些同时是文章分类名。用户要求过的风格：简洁、带 er 的英文词，不要土味文案、不要 emoji 堆砌。
- 文章正文用中文，克制、口语但不油腻。

## 写一篇新文章

1. 文件名用英文 slug：`source/_posts/<slug>.md`（URL 为 `/年/月/<slug>/`）。
2. Front matter：

```markdown
---
title: "标题"
date: 2026-12-08 20:00:00
categories: ["Cooker"]      # Renderer / Cooker / Lifter / Baller / Racer / Learner / Blogger 选一个
tags: ["湘菜"]
index_img: /img/covers/cooker.svg   # 首页封面；有插画或照片就换成对应 jpg
excerpt: "一句话摘要，显示在首页列表"
# banner_img: /img/posts/<slug>/banner.jpg   # 可选：这篇文章顶部用自己的大图
# banner_img_height: 75
# banner_mask_alpha: 0.25
---
```

3. 新分类名会自动生成分类页；改分类名会让旧的 `/categories/旧名/` 变 404，改之前告诉用户。

## 用户给的照片：先处理再放进网站

这是公开网站，照片里常有不该公开的东西。每次都：

- 用 Pillow 重新保存（去掉 EXIF/GPS），长边缩到 1200–1600，JPEG 质量 85 左右，放到 `source/img/posts/<slug>/`。
- 先看一眼照片内容：**他人的脸**（如车里的家人）默认打码并告诉用户，用户明确同意才不打；**证件号、车架号 VIN、铭牌、二维码**不发布，只抄录需要的非敏感参数；车牌、住址等个人信息，用户明确要求才写，并提醒一句它会公开。
- 正文里用 `<img src="/img/..." width="420">` 控制竖图大小；Markdown 图片 `![说明](/img/...)` 也可以。

## 本地预览

用 Claude_Browser 的 `preview_start`，名字 `hexo`（`.claude/launch.json`，端口 4000）。

- **改了 `_config.yml` / `_config.fluid.yml` 必须重启服务器**（stop 再 start）；改文章、CSS、图片会自动生效，但浏览器可能缓存 CSS/图片，验证时加 `?v=时间戳` 或强制刷新。
- 标语的打字动画在后台标签页里会被浏览器节流，看起来很慢，不是 bug；用 `#subtitle` 的 `data-typed-text` 判断内容。

## 发布上线

推送是公开操作：**用户说要更新/推送/上线时才做**。然后运行：

```powershell
python .claude/skills/blog-site/scripts/publish.py -m "提交说明" --check about/ --check 2026/12/<slug>/
```

脚本会：本地完整构建（有 ERROR/FATAL 就停）→ `git add -A` 并提交 → 推送（网络常断，`SSL_ERROR_SYSCALL` 会自动重试）→ 等这次提交的 Actions 部署跑完 → 检查首页和 `--check` 列出的线上路径返回 200。`--compare source/img/banner.jpg` 会额外比对线上文件和本地是否一致（换图时用）。任一检查失败会以退出码 1 结束并说明原因。

- `--check` 的路径**不写前导 `/`**（写 `about/`）：在 Git Bash 里以 `/` 开头的参数会被改写成 `D:/Git/...`，脚本能还原，但不写更省事。
- 只想重新验证线上、不提交：`--no-commit`。
- 提交说明末尾按当前会话的署名要求加 `Co-Authored-By` 行（`-m` 里写多行即可）。

提交前看一眼 `git status`：`node_modules/`、`public/`、`db.json`、`covers/raw/`（ComfyUI 原图）、`.claude/settings.local.json` 已被忽略，不要强行加进去。

## 踩过的坑

- **别用跨行的正则改 YAML**：曾经一个 `re.S` 正则把 `_config.fluid.yml` 后半截全吃掉了。改配置用精确的整行替换（`sed 's|^    text: ...|...|'`）或直接重写整个文件，改完 `grep` 确认。
- **英文里的弯引号/长破折号**（’ — “ ”）会被中文字体画成全角，出现大空格；英文标语里用 ASCII 的 `'` 和 `-`。
- **白字压在亮色头图上**看不清：`custom.css` 里 `#banner .banner-text` 已有加重的多层阴影，换更亮的头图时检查可读性。
- 卸载/安装主题包后如果报 `Cannot find module 'hexo-util'`，它是 Fluid 需要但没声明的依赖，已在 `package.json` 里单独装了 `hexo-util@^3`，别删。
- Windows 下 Python 打印中文要 `sys.stdout.reconfigure(encoding="utf-8")`，否则 cp1252 报错。

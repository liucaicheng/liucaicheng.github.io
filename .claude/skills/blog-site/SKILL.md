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
4. `date` 用事情发生的那天（照片 EXIF 的拍摄时间最准），这样首页按时间排得对；文中的“上周六”之类相对时间换成具体日期，免得和发文日期对不上。
5. 分类怎么选：车、卡丁车 → Racer；做饭 → Cooker；训练 → Lifter；篮球 → Baller；图形/工作 → Renderer；读书学习 → Learner；出游、骑行、日常 → Blogger。

## 正文要有标题、有条理（用户明确要求过）

用户嫌过“上下文没有标题，看起来逻辑性差”。写任何文章，尤其讲道理、讲方法的（训练、学习、技术、知识整理），都按下面来：

- **开头一段先交代全文分几部分**，读者一眼知道往下读会看到什么。
- **分层标题**：`##` 用中文序号分大块（`## 一、…`、`## 二、…`），`###` 用阿拉伯序号或“第一步”分小节，必要时 `####` 放具体条目（如每个动作）。不要连着几段正文没有标题。
- **大块按逻辑顺序排**：是什么 → 为什么 → 怎么做 → 怎么检验。叙事类（出游、比赛）按时间顺序，小标题照样要有。
- **分析类小节固定三段**：**现象**（看到/感到什么）→ **原因** → **结论**（所以该怎么办），用加粗标签开头。
- **方法类条目固定格式**：**做法 / 要点 / 组数（或用量）**，用列表写。
- **有对应关系就用表**：步骤 ↔ 目的 ↔ 动作、位置 ↔ 状态 ↔ 感觉。表里引用的编号（①②…）要和正文、配图标题里的编号一致，调整顺序时三处一起改。
- 每节末尾一句话收束，承上启下；句子之间要有因果（“所以”“因此”），不要平铺罗列。
- 写完通读一遍目录（Fluid 右侧 TOC）：只看标题就能看懂全文脉络才算合格。

## 封面和顶部大图：有照片用照片，没照片自己画

每篇文章有两张图：**首页封面**（`index_img`，2:1）和**文章顶部大图**（`banner_img`，16:9）。没设 `banner_img` 的文章会显示全站默认的油菜花大图，用户不喜欢这样，所以两张都要设。

- **用户给了照片 → 用照片。** 用户点名用哪张就用哪张（例：卡丁车那篇用老婆捧杯的照片做封面和大图）；没点名就挑最能代表这次经历、构图干净的一张：风景/现场感强的（柳叶湖那篇用红了的杉树），而不是证件照式的人像。封面和大图可以用同一张不同裁法，也可以各用一张。
- **用户没给照片 → 自己画。** 用 **blog-cover** skill 在本地 ComfyUI 画日系动漫插画，风格参考 https://smallsmartao.github.io/（每篇文章一张根据内容画的插画）。画好的图用 `apply_cover.py` 接到 `index_img`，需要的话再裁一张做 `banner_img`。
- 照片裁剪用下面的 `photos.py cover/banner`，裁完用 Read 看一眼：主体（人、奖杯、树）要在画面里，不要裁成一大片天空；人很小、看不清脸的背景路人不用打码，打了反而像贴了补丁。

## 写带照片的文章（流程）

用户常给一个文件夹（如 `C:\Users\94830\Pictures\261207-欧速赛车`）加一段口述，让写一篇并发布。

1. **看全部材料**：`photos.py preview <文件夹>`，然后用 Read 逐张看预览图。记下拍摄时间（定日期）、谁是谁、哪些是截图（成绩单、地图、App 数据）。
2. **截图转文字**：成绩单、统计数据整理成 Markdown 表格，不直接贴截图（数字可搜、排版统一）。核对对应关系（例：用户说他 7 圈、她 6 圈，就按计时圈数认车号）。表格里的序号和截图不一致时，在文中说明数法。
3. **地图要“圈一下”**：用 Pillow 在用户的地图截图上画半透明粗线（白色描边 + 橙色线）标出大致路线，加一个小标签（如“骑行路线 约 20 km”），裁掉状态栏、天气卡片、底部搜索栏。用户没说起点就不画起点。
4. **处理照片**：`photos.py export` 逐张导出（去 GPS、缩尺寸），需要时 `--blur`；再做 `cover` 和 `banner`。
5. **写正文**：按时间顺序讲故事，小标题口语化（“出发：说好的 7 点”），少用列表，费用/成绩用小表格。**只写用户说过的和照片里看得到的**——不要替用户编感受或细节（“手臂酸了”“总是打多了方向”这类都被纠正过）；用户的原话（“三车道”“还好些”）照用，别擅自改写成别的意思。写完对照用户的口述逐条核对一遍。
6. **预览 → 发布**：本地看一遍图片都加载、表格正常，再用 `publish.py` 发布，`--compare` 带上封面或大图。

## 照片里的隐私

这是公开网站。照片和文字里常有不该公开的东西：

- **一律去掉 EXIF/GPS**（`photos.py` 已自动处理）。
- **证件号、车架号 VIN、铭牌、二维码**不发布，只抄录需要的非敏感参数。
- **用户自己和老婆的脸**：用户已同意公开。
- **朋友、路人等他人的脸和全名**：默认打码、只写名不写姓，并告诉用户；**用户明确说不打码、写全名时照做**（柳叶湖那篇用户就要求了：不要 P 掉别人的头、写全名“祝志太、熊已宁”），可以顺带提醒一句这些会公开。
- 车牌、住址等个人信息：用户明确要求才写（S60 那篇按要求写了车牌）。
- 正文里用 `<img src="/img/..." width="420">` 控制竖图大小；横图（风景、合照、地图以外的宽图）可以不设宽度铺满。

### photos.py 用法

```powershell
python .claude/skills/blog-site/scripts/photos.py preview "C:\Users\94830\Pictures\<文件夹>"
python .claude/skills/blog-site/scripts/photos.py export <照片> <slug> <输出名> [--long 1400] [--blur 0.52,0.39,0.60,0.48]
python .claude/skills/blog-site/scripts/photos.py cover  <照片> <slug> [--top 0.3]
python .claude/skills/blog-site/scripts/photos.py banner <照片> <slug> [--top 0.3]
```

`--blur` 和 `--top` 都用相对坐标（0~1），在 1000px 预览图上量出来再除以宽高即可。

## 本地预览

用 Claude_Browser 的 `preview_start`，名字 `hexo`（`.claude/launch.json`，端口 4000）。

- **改了 `_config.yml` / `_config.fluid.yml` 必须重启服务器**（stop 再 start）；改文章、CSS、图片会自动生效，但浏览器可能缓存 CSS/图片，验证时加 `?v=时间戳` 或强制刷新。
- 标语的打字动画在后台标签页里会被浏览器节流，看起来很慢，不是 bug；用 `#subtitle` 的 `data-typed-text` 判断内容。

## 发布上线

推送是公开操作：**用户说要更新/推送/上线时才做**。然后运行：

```powershell
python .claude/skills/blog-site/scripts/publish.py -m "提交说明" --check about/ --check 2026/12/<slug>/
```

脚本会：本地完整构建（有 ERROR/FATAL 就停）→ `git add -A` 并提交 → 推送（网络常断，`SSL_ERROR_SYSCALL` 会自动重试）→ 等线上 `/deploy.txt`（`scripts/deploy-stamp.js` 在 Actions 构建时写入提交号）变成这次的提交，最多 7 分钟；GitHub API 匿名每小时只有 60 次，只用来提早发现部署失败，限流时自动跳过 → 检查首页和 `--check` 列出的线上路径返回 200。`--compare source/img/banner.jpg` 会额外比对线上文件和本地是否一致（换图时用）。任一检查失败会以退出码 1 结束并说明原因。

- `--check` 的路径**不写前导 `/`**（写 `about/`）：在 Git Bash 里以 `/` 开头的参数会被改写成 `D:/Git/...`，脚本能还原，但不写更省事。
- 只想重新验证线上、不提交：`--no-commit`。
- 提交说明末尾按当前会话的署名要求加 `Co-Authored-By` 行（`-m` 里写多行即可）。

提交前看一眼 `git status`：`node_modules/`、`public/`、`db.json`、`covers/raw/`（ComfyUI 原图）、`.claude/settings.local.json` 已被忽略，不要强行加进去。

## 踩过的坑

- **别用跨行的正则改 YAML**：曾经一个 `re.S` 正则把 `_config.fluid.yml` 后半截全吃掉了。改配置用精确的整行替换（`sed 's|^    text: ...|...|'`）或直接重写整个文件，改完 `grep` 确认。
- **英文里的弯引号/长破折号**（’ — “ ”）会被中文字体画成全角，出现大空格；英文标语里用 ASCII 的 `'` 和 `-`。
- **白字压在亮色头图上**看不清：`custom.css` 里 `#banner .banner-text` 已有加重的多层阴影，换更亮的头图时检查可读性。
- 卸载/安装主题包后如果报 `Cannot find module 'hexo-util'`，它是 Fluid 需要但没声明的依赖，已在 `package.json` 里单独装了 `hexo-util@^3`，别删。
- Windows 下 Python 打印中文要 `sys.stdout.reconfigure(encoding="utf-8")`，否则 cp1252 报错（写文件不受影响，报错前的写入已经生效）。
- **在生成的 HTML 里搜文字**：Hexo 会把表格等处的 `/` 转义成 `&#x2F;`，按原文 grep 会找不到（如 `9.9 元 / 圈`），别误以为没发布上去；搜关键数字或去掉斜杠再搜。
- 本地预览改了文章后偶尔还是旧内容：URL 加 `?v=数字` 重新打开即可。

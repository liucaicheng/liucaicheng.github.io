---
name: blog-cover
description: Draw Japanese-anime (日系漫画风) illustrations for the user's Hexo blog with local ComfyUI + WAI-Illustrious — post covers, post top banners, the homepage banner, the about-page avatar. Use whenever a blog post needs a cover or banner and the user has NOT supplied their own photos, or when the user asks to draw/redraw/重画/画一张 any blog image; also when the user hands over a generated image to crop and put on the site. If the user gave photos for the post, use those instead (see the blog-site skill).
---

# 博客插画：日系漫画风（本地 ComfyUI + WAI-Illustrious）

**什么时候画**：文章没有用户自己的照片时。有照片就用照片（见 blog-site skill 的“封面和顶部大图”）。

**风格参考**：https://smallsmartao.github.io/ ——用户就是看了这个站想要同样的东西：每篇文章一张**根据文章内容画的**日系动画电影感插画，画面完整、有场景和光影，像一帧动画截图；站点首页大图也是一张大场景插画。那个站是用 Midjourney（Niji）画的，我们用本地模型做同类效果：

- 一张图只讲文章里的**一个**画面（做饭 → 厨房和锅气；开车 → 夜里路边的车；骑行 → 湖边林荫道），1–3 个点题的物件。
- 大场景、天空和光线占比大，柔和、低饱和、配色干净；用户嫌过“花里胡哨”“颜色乱”。
- 不写画师名、作品名、品牌名；画面里不要文字和商标。

## 环境

- ComfyUI 免安装版：`D:\ComfyUI\ComfyUI_windows_portable\`
- 模型（`models\checkpoints\`）：
  - `waiIllustriousSDXL_v170.safetensors`：WAI-Illustrious v17，**默认**（SHA256 `f116b0c7…0bd04`，与 Civitai 官方一致）。在 Civitai 上被标为可生成成人内容，提示词里已有 `general` 和负面 `nsfw`，每张图放上网站前都要先看一眼。
  - `Illustrious-XL-v2.0.safetensors`：原版底模，备用；审美明显不如 WAI。
- 放大模型（`models\upscale_models\`）：`RealESRGAN_x4plus_anime_6B.pth`，用于第二遍。
- 第二遍（`prompts.json` 的 `hires`）：动漫放大 4x → 缩到 1.5 倍 → 重绘强度 0.35 再采样 15 步补细节。约 3 分钟一张；`--no-hires` 约 1 分钟一张。
- 启动（4GB 显存必须低显存模式，后台运行；先 `curl http://127.0.0.1:8188/system_stats` 看是否已在运行）：
  ```powershell
  D:\ComfyUI\ComfyUI_windows_portable\python_embeded\python.exe -s D:\ComfyUI\ComfyUI_windows_portable\ComfyUI\main.py --windows-standalone-build --lowvram --port 8188 --disable-auto-launch
  ```
  看到 `To see the GUI go to: http://127.0.0.1:8188` 即就绪。一次只画一张（`--batch 1`）。

## 流程：先草稿、再精绘

用户喜欢先看几张挑一张，这比一次精绘猜中更省时间：

1. **写提示词**（见下节），存进 `covers/prompts.json` 的 `items.<slug>`。
2. **出 4 张草稿**：4 个不同 seed，`--no-hires --no-apply`，约 4 分钟。
3. **拼成一张对比图**（2×2，左上角写 seed 编号），用 `SendUserFile` 发给用户，并说出你推荐哪张、为什么。
4. **用户选定后精绘**：同一个 seed 去掉 `--no-hires`。原图会覆盖同名草稿，精绘前先把草稿改名（`banner-3404.png` → `banner-3404-draft.png`）。
5. 用 Read 看精绘结果，没问题再 `apply_cover.py` 接到网站（首页封面），**同时**用 `python .claude/skills/blog-site/scripts/photos.py banner covers/raw/<slug>-<seed>.png <slug>` 做文章顶部大图并写上 `banner_img` 等三行 front matter，否则点进文章顶部还是全站的油菜花图。把 seed 写回 prompts.json。
6. 网站上的效果在本地预览确认（白字压在亮图上是否可读），再交给 blog-site 的 `publish.py` 发布。

```powershell
python .claude/skills/blog-cover/comfy_generate.py <slug> --seed 2101 --no-apply --no-hires   # 草稿
python .claude/skills/blog-cover/comfy_generate.py <slug> --seed 2101 --no-apply              # 精绘
python .claude/skills/blog-cover/apply_cover.py covers/raw/<slug>-2101.png <slug|banner|avatar>
```

原图在 `covers/raw/`（不进 git）。

## 写提示词：`covers/prompts.json`

全局字段（`quality`、`style`、`negative`、`character`）是统一的画风和主角，**不要改**，否则全站风格会变。每张图在 `items` 里一项：

```json
"<slug>": {
  "scene": "Danbooru 风格英文标签，逗号分隔",
  "outfit": "default | sports | home | winter",
  "subject": "可选：替换主角，如 no humans, solo, animal focus, single dog",
  "show_character": false,
  "negative": "可选：额外负面标签",
  "seed": 3404
}
```

- **主角**：17 岁左右的日本高中男生（黑色短发、白衬衫、藏青领带），代表用户本人，用在文章封面里。
- **首页大图不要人物**：用户要求过；现在的首页大图是油菜花田里一只柴犬追蝴蝶（`items.banner`，seed 3404）。
- 标签写法：地点、时间与光线（`dusk`、`morning`、`blue hour`、`sunlight`）、动作（`reading`、`typing`、`dribbling`）、点题物件；用 Illustrious 认识的 Danbooru 词，不写整句。
- 只要**一个**主体时，`subject` 里写 `solo` 加 `single dog, one dog` 这类，负面里写 `multiple dogs, two dogs, multiple animals` —— 不写的话常常一画就是两三只。
- 想要某个具体东西当主角（车、建筑）时，用 `show_character: false` + `subject: no humans, scenery`，否则固定的男生标签会把车挤掉。
- 模型画不出特定车型、特定地点的真实样子；需要“就是我那台车/那个地方”时，用用户的照片，不要硬画。

## 用户自己拿来的图

```powershell
python .claude/skills/blog-cover/apply_cover.py <图片路径> <slug|banner|avatar> [--focus top]
```

文章封面裁成 2:1（1200×600）并改 `index_img`；`banner` 裁成 16:9 并更新 `_config.fluid.yml` 里**全站**的 `banner_img`；`avatar` 裁成 1:1 并更新头像。单篇文章的顶部大图用 blog-site 的 `photos.py banner`，不要用这里的 `banner`（那会改全站）。

改了 `_config.fluid.yml` 要重启本地预览服务器才生效。

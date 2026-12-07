---
name: blog-cover
description: Use when the user wants a cover image (封面/配图/插画) for a blog post in this Hexo site, wants the homepage banner or about-page avatar redrawn, or hands over a generated image to put on the site. Draws Japanese-anime (日系漫画风) covers locally with ComfyUI + Illustrious XL from the post's content around one fixed high-school-boy character, then crops and applies them.
---

# 博客封面：日系漫画风（本地 ComfyUI + Illustrious XL）

每篇文章的封面 = 把文章内容浓缩成一个画面，主角始终是同一个 17 岁高中男生。
Claude 写标签式提示词 → 调本地 ComfyUI 出图 → 裁剪并接到网站上。

## 环境

- ComfyUI 免安装版：`D:\ComfyUI\ComfyUI_windows_portable\`
- 模型（`models\checkpoints\`）：
  - `waiIllustriousSDXL_v170.safetensors`：WAI-Illustrious v17，审美调教过的动漫模型，**默认用它**（SHA256 `f116b0c7…0bd04`，与 Civitai 官方一致）
  - `Illustrious-XL-v2.0.safetensors`：原版底模，备用
  - 用哪个由 `covers/prompts.json` 的 `checkpoint` 决定
- 放大模型（`models\upscale_models\`）：`RealESRGAN_x4plus_anime_6B.pth`，用于第二遍
- 第二遍（`prompts.json` 的 `hires`）：动漫放大模型 4x → 缩到 1.5 倍 → 重绘强度 0.35 再采样 15 步补细节。
  每张约 3 分钟；只想快速试构图时加 `--no-hires`（约 1 分钟），定稿再去掉。
- 启动（显卡只有 4GB，必须低显存模式，后台运行）：
  ```powershell
  D:\ComfyUI\ComfyUI_windows_portable\python_embeded\python.exe -s D:\ComfyUI\ComfyUI_windows_portable\ComfyUI\main.py --windows-standalone-build --lowvram --port 8188 --disable-auto-launch
  ```
  看到 `To see the GUI go to: http://127.0.0.1:8188` 即就绪。先用 `curl http://127.0.0.1:8188/system_stats` 判断是否已在运行，别重复启动。
- 4GB 显存：一次只画一张（`--batch 1`），多张时后台运行。

## 1. 写提示词：`covers/prompts.json`

全局字段（`quality`、`style`、`negative`、`character.base`、`character.outfits`）是固定的主角和画风，**不要改**，否则人物和画风会变。每张图只在 `items` 里加/改一项：

```json
"<slug>": {
  "scene": "Danbooru 风格英文标签，逗号分隔",
  "outfit": "default | sports | home | winter",
  "negative": "可选，额外的负面标签",
  "focus": "可选，裁剪重心 center/top/bottom/left/right",
  "seed": 可选，满意后固定下来
}
```

写 `scene` 的规则：
1. 读 `source/_posts/<slug>.md` 的标题、分类、正文，想**一个**画面，换成高中生的日常：技术 → 电脑室 / 深夜书桌；健身 → 学校器械室；篮球 → 球场；下厨 → 家里厨房；开车 → 江边公路、靠在车旁；学习 → 图书馆。
2. 用 Illustrious 认识的 Danbooru 标签，不写整句：地点、时间光线（`dusk`、`morning`、`night`、`sunlight`）、动作（`reading`、`typing`、`dribbling`）、1–3 个点题物件（`wok, sliced beef, red chili pepper`）。
3. 篮球元素只出现在篮球文章里。不写品牌名、画师名、作品名。
4. 场景里有其他人时，在该项 `negative` 里不要再排除他们；主角始终是 `1boy, solo` 时不加别人。

## 2. 出图

```powershell
python .claude/skills/blog-cover/comfy_generate.py <slug>            # 生成并直接替换网站封面
python .claude/skills/blog-cover/comfy_generate.py <slug> --no-apply # 只生成，先给用户看
python .claude/skills/blog-cover/comfy_generate.py --all             # 全部
```

- 原图存在 `covers/raw/<slug>-<seed>.png`（不进 git）；用 Read 打开给用户看效果。
- 不满意：换 seed 重画，或调整 `scene` 标签。满意后把 seed 写回 prompts.json，以后重画保持一致。
- 建议先画 `avatar`，确定人物长相后把它的 seed 记下。

## 3. 用户自己拿来的图

```powershell
python .claude/skills/blog-cover/apply_cover.py <图片路径> <slug|banner|avatar> [--focus top]
```

文章封面裁成 2:1（1200×600）并改 `index_img`；`banner` 裁成 16:9 并更新 `_config.fluid.yml` 的所有 `banner_img`；`avatar` 裁成 1:1 并更新头像。

完成后重启 `npx hexo server` 预览（改了 `_config.fluid.yml` 必须重启）。

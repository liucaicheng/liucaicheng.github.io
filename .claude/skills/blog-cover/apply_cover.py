"""把生成好的插画裁剪成网站需要的尺寸，并接到文章 / 首页 / 头像上。

用法（在项目根目录）：
    python .claude/skills/blog-cover/apply_cover.py <图片> <slug|banner|avatar> [--focus center|top|bottom|left|right]
"""
import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[3]
POSTS = ROOT / "source" / "_posts"
IMG = ROOT / "source" / "img"
FLUID_CFG = ROOT / "_config.fluid.yml"

TARGETS = {
    "banner": ((1920, 1080), IMG / "banner.jpg", "/img/banner.jpg"),
    "avatar": ((400, 400), IMG / "avatar.jpg", "/img/avatar.jpg"),
}
POST_SIZE = (1200, 600)


def crop_to(img, size, focus):
    tw, th = size
    w, h = img.size
    target = tw / th
    if w / h > target:  # 太宽，裁左右
        nw = round(h * target)
        x = {"left": 0, "right": w - nw}.get(focus, (w - nw) // 2)
        box = (x, 0, x + nw, h)
    else:  # 太高，裁上下
        nh = round(w / target)
        y = {"top": 0, "bottom": h - nh}.get(focus, (h - nh) // 2)
        box = (0, y, w, y + nh)
    return img.crop(box).resize(size, Image.Resampling.LANCZOS)


def set_front_matter(post, key, value):
    text = post.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        sys.exit(f"{post.name} 没有 front matter")
    fm = m.group(1)
    if re.search(rf"^{key}:", fm, re.M):
        fm = re.sub(rf"^{key}:.*$", f"{key}: {value}", fm, flags=re.M)
    else:
        fm += f"\n{key}: {value}"
    post.write_text(f"---\n{fm}\n---\n" + text[m.end():], encoding="utf-8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("target", help="文章 slug（source/_posts 下的文件名，不含 .md），或 banner / avatar")
    ap.add_argument("--focus", default="center", choices=["center", "top", "bottom", "left", "right"])
    a = ap.parse_args()

    src = Path(a.image)
    if not src.is_file():
        sys.exit(f"找不到图片：{src}")
    img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")

    if a.target in TARGETS:
        size, out, url = TARGETS[a.target]
        crop_to(img, size, a.focus).save(out, quality=90, optimize=True)
        cfg = FLUID_CFG.read_text(encoding="utf-8")
        if a.target == "banner":
            cfg = re.sub(r"(banner_img: ).*", rf"\g<1>{url}", cfg)
        else:
            cfg = re.sub(r"(avatar: ).*", rf"\g<1>{url}", cfg)
            cfg = re.sub(r"(apple_touch_icon: ).*", rf"\g<1>{url}", cfg)
        FLUID_CFG.write_text(cfg, encoding="utf-8")
        print(f"已保存 {out.relative_to(ROOT)}，并更新 _config.fluid.yml（重启 hexo server 生效）")
        return

    post = POSTS / f"{a.target}.md"
    if not post.is_file():
        names = ", ".join(p.stem for p in sorted(POSTS.glob("*.md")))
        sys.exit(f"没有文章 {a.target}。现有：{names}")
    out = IMG / "covers" / f"{a.target}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    crop_to(img, POST_SIZE, a.focus).save(out, quality=90, optimize=True)
    set_front_matter(post, "index_img", f"/img/covers/{a.target}.jpg")
    print(f"已保存 {out.relative_to(ROOT)}，并更新 {post.name} 的 index_img")


if __name__ == "__main__":
    main()

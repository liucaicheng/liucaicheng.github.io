"""用户照片 → 博客图片。所有输出都重新编码，不带 EXIF（去掉 GPS 定位）。

在博客根目录运行：
    python .claude/skills/blog-site/scripts/photos.py preview <照片文件夹>
        列出每个文件的尺寸、拍摄时间、是否含 GPS，并生成 ≤1000px 的预览图（用 Read 逐张看）。
    python .claude/skills/blog-site/scripts/photos.py export <照片> <slug> <输出名> [--long 1400] [--blur x0,y0,x1,y1 ...]
        缩到长边 --long，存为 source/img/posts/<slug>/<输出名>.jpg。--blur 用相对坐标(0~1)打码，可多个。
    python .claude/skills/blog-site/scripts/photos.py cover  <照片> <slug> [--top 0.3] [--left 0.5]
        裁 2:1 存为 source/img/covers/<slug>.jpg（首页封面，front matter 写 index_img）。
    python .claude/skills/blog-site/scripts/photos.py banner <照片> <slug> [--top 0.3] [--left 0.5]
        裁 16:9 存为 source/img/posts/<slug>/banner.jpg（文章顶部大图，front matter 写 banner_img）。

--top：竖图时裁剪框顶边在原图高度的位置（0=最上，越大越往下）；--left：横图时裁剪框中心的水平位置。
"""
import argparse
import os
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[4]
POSTS_IMG = ROOT / "source" / "img" / "posts"
COVERS = ROOT / "source" / "img" / "covers"
EXTS = {".jpg", ".jpeg", ".png", ".heic", ".webp"}


def load(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")   # iPhone 的 MPO/旋转都在这里处理


def save(im, out, quality=86):
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=quality, optimize=True, progressive=True)    # 不传 exif=，输出就不含 EXIF
    assert len(Image.open(out).getexif()) == 0, f"{out} 仍带 EXIF"
    print(f"✓ {out.relative_to(ROOT)}  {im.size[0]}x{im.size[1]}")


def crop_ratio(im, ratio, top, left):
    W, H = im.size
    if W / H < ratio:                     # 竖图或偏窄：保留全宽，上下裁
        h = round(W / ratio)
        y = min(max(0, round(H * top)), H - h)
        return im.crop((0, y, W, y + h))
    w = round(H * ratio)                  # 横图偏宽：保留全高，左右裁
    x = min(max(0, round(W * left - w / 2)), W - w)
    return im.crop((x, 0, x + w, H))


def blur(im, boxes):
    W, H = im.size
    for box in boxes:
        x0, y0, x1, y1 = (float(v) for v in box.split(","))
        b = (round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H))
        im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(max(W, H) // 70)), b)
    return im


def cmd_preview(a):
    src = Path(a.folder)
    out = Path(a.out or Path(tempfile.gettempdir()) / "blog-photo-preview" / src.name)
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.iterdir()):
        if f.suffix.lower() not in EXTS:
            print(f"- {f.name}（跳过）")
            continue
        raw = Image.open(f)
        ex = raw.getexif()
        gps = bool(ex.get_ifd(0x8825)) if ex else False
        taken = (ex.get_ifd(0x8769).get(36867) or ex.get(306)) if ex else None
        im = load(f)
        size = im.size
        im.thumbnail((1000, 1000))
        p = out / (f.stem + ".jpg")
        im.save(p, quality=80)
        print(f"- {f.name}  {size[0]}x{size[1]}  拍摄 {taken or '?'}  {'含GPS' if gps else '无GPS'}  预览 {p}")


def cmd_export(a):
    im = blur(load(a.photo), a.blur)
    im.thumbnail((a.long, a.long), Image.Resampling.LANCZOS)
    save(im, POSTS_IMG / a.slug / f"{a.name}.jpg", quality=85)


def cmd_cover(a):
    im = crop_ratio(blur(load(a.photo), a.blur), 2, a.top, a.left).resize((1200, 600), Image.Resampling.LANCZOS)
    save(im, COVERS / f"{a.slug}.jpg")
    print(f"  front matter: index_img: /img/covers/{a.slug}.jpg")


def cmd_banner(a):
    im = crop_ratio(blur(load(a.photo), a.blur), 16 / 9, a.top, a.left).resize((1920, 1080), Image.Resampling.LANCZOS)
    save(im, POSTS_IMG / a.slug / "banner.jpg")
    print(f"  front matter: banner_img: /img/posts/{a.slug}/banner.jpg  (banner_img_height: 75, banner_mask_alpha: 0.2~0.25)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    os.chdir(ROOT)
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("preview"); p.add_argument("folder"); p.add_argument("--out"); p.set_defaults(fn=cmd_preview)
    for name, fn in [("export", cmd_export), ("cover", cmd_cover), ("banner", cmd_banner)]:
        p = sub.add_parser(name)
        p.add_argument("photo"); p.add_argument("slug")
        if name == "export":
            p.add_argument("name"); p.add_argument("--long", type=int, default=1400)
        else:
            p.add_argument("--top", type=float, default=0.3); p.add_argument("--left", type=float, default=0.5)
        p.add_argument("--blur", action="append", default=[], help="x0,y0,x1,y1（0~1 相对坐标）")
        p.set_defaults(fn=fn)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()

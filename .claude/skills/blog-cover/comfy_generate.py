"""用本地 ComfyUI + Illustrious XL 生成封面，并直接接到网站上。

前提：ComfyUI 已启动（默认 http://127.0.0.1:8188），模型文件放在 ComfyUI/models/checkpoints/ 下。

用法（项目根目录）：
    python .claude/skills/blog-cover/comfy_generate.py <slug|banner|avatar> [...更多] [--seed N] [--batch K] [--no-apply]
    python .claude/skills/blog-cover/comfy_generate.py --all           # covers/prompts.json 里的全部

提示词来自 covers/prompts.json（见 SKILL.md），图片先存到 covers/raw/<slug>-<seed>.png，
然后（除非 --no-apply）调用 apply_cover.py 裁剪并放进网站。
"""
import argparse
import json
import random
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROMPTS = ROOT / "covers" / "prompts.json"
RAW = ROOT / "covers" / "raw"

# Illustrious XL 推荐尺寸（约 100 万像素，宽高为 64 的倍数），之后再裁成目标比例
SIZES = {
    "post": (1536, 768),     # 2:1 文章封面
    "banner": (1664, 960),   # 接近 16:9 的首页大图
    "avatar": (1024, 1024),  # 1:1 头像
}


def load_prompts():
    data = json.loads(PROMPTS.read_text(encoding="utf-8"))
    return data


def build(data, key):
    item = data["items"][key]
    c = data["character"]
    outfit = c["outfits"][item.get("outfit", "default")]
    positive = ", ".join(x for x in [
        data["quality"],
        item.get("subject", c["base"]),
        outfit if item.get("show_character", True) else "",
        item["scene"],
        data["style"],
    ] if x)
    negative = ", ".join(x for x in [data["negative"], item.get("negative", "")] if x)
    kind = key if key in ("banner", "avatar") else "post"
    return positive, negative, SIZES[kind]


def workflow(ckpt, positive, negative, size, seed, batch, s, hires=None):
    """第一遍正常出图；hires 打开时再做第二遍：
    动漫放大模型 4x → 缩到 scale 倍 → 低重绘强度再采样一次补细节（VAE 用分块，省显存）。"""
    w, h = size
    tiled = {"tile_size": 512, "overlap": 64, "temporal_size": 64, "temporal_overlap": 8}
    wf = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": positive, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": batch}},
        "5": {"class_type": "KSampler", "inputs": {
            "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0],
            "seed": seed, "steps": s["steps"], "cfg": s["cfg"],
            "sampler_name": s["sampler"], "scheduler": s["scheduler"], "denoise": 1.0}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": "blog-cover"}},
    }
    if hires and hires.get("enable"):
        hw, hh = (round(w * hires["scale"] / 64) * 64, round(h * hires["scale"] / 64) * 64)
        wf.update({
            "10": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": hires["upscaler"]}},
            "11": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["10", 0], "image": ["6", 0]}},
            "12": {"class_type": "ImageScale", "inputs": {"image": ["11", 0], "upscale_method": "area",
                                                          "width": hw, "height": hh, "crop": "disabled"}},
            "13": {"class_type": "VAEEncodeTiled", "inputs": {"pixels": ["12", 0], "vae": ["1", 2], **tiled}},
            "14": {"class_type": "KSampler", "inputs": {
                "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["13", 0],
                "seed": seed, "steps": hires["steps"], "cfg": s["cfg"],
                "sampler_name": s["sampler"], "scheduler": s["scheduler"], "denoise": hires["denoise"]}},
            "15": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["14", 0], "vae": ["1", 2], **tiled}},
        })
        wf["7"]["inputs"]["images"] = ["15", 0]
    return wf


def call(server, path, payload=None):
    url = f"{server}{path}"
    if payload is None:
        with urllib.request.urlopen(url, timeout=30) as r:
            return r.read()
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def generate(server, wf):
    pid = call(server, "/prompt", {"prompt": wf})["prompt_id"]
    start = time.time()
    while True:
        hist = json.loads(call(server, f"/history/{pid}"))
        if pid in hist:
            entry = hist[pid]
            if entry.get("status", {}).get("status_str") == "error":
                sys.exit(f"ComfyUI 报错：{json.dumps(entry['status'], ensure_ascii=False)[:800]}")
            imgs = [i for out in entry["outputs"].values() for i in out.get("images", [])]
            if imgs:
                return imgs, time.time() - start
        time.sleep(3)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("targets", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--batch", type=int, default=1, help="一次出几张候选（4GB 显存建议 1）")
    ap.add_argument("--no-apply", action="store_true", help="只生成，不放进网站")
    ap.add_argument("--no-hires", action="store_true", help="跳过第二遍放大补细节（更快，用来试构图）")
    ap.add_argument("--server", default="http://127.0.0.1:8188")
    a = ap.parse_args()

    data = load_prompts()
    targets = list(data["items"]) if a.all else a.targets
    if not targets:
        sys.exit("指定 slug / banner / avatar，或用 --all")
    s = data["sampler"]
    RAW.mkdir(parents=True, exist_ok=True)

    for key in targets:
        if key not in data["items"]:
            sys.exit(f"covers/prompts.json 里没有 {key}")
        positive, negative, size = build(data, key)
        seed = a.seed if a.seed is not None else data["items"][key].get("seed", random.randint(1, 2**31))
        hires = None if a.no_hires else data.get("hires")
        tag = f"，二遍 x{hires['scale']}" if hires and hires.get("enable") else ""
        print(f"[{key}] 生成中（{size[0]}x{size[1]}{tag}，seed {seed}）…", flush=True)
        imgs, secs = generate(a.server, workflow(data["checkpoint"], positive, negative, size, seed, a.batch, s, hires))
        saved = []
        for n, img in enumerate(imgs):
            q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img["subfolder"], "type": img["type"]})
            out = RAW / f"{key}-{seed}{'' if len(imgs) == 1 else f'-{n + 1}'}.png"
            out.write_bytes(call(a.server, f"/view?{q}"))
            saved.append(out)
        print(f"[{key}] 完成，用时 {secs:.0f} 秒：" + ", ".join(str(p.relative_to(ROOT)) for p in saved), flush=True)
        if not a.no_apply:
            subprocess.run([sys.executable, str(HERE / "apply_cover.py"), str(saved[0]), key,
                            "--focus", data["items"][key].get("focus", "center")], check=True)


if __name__ == "__main__":
    main()

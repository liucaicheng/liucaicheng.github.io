"""构建 → 提交 → 推送（自动重试）→ 等 GitHub Actions 部署完 → 检查线上页面。

用法（在博客根目录 D:\\github_setting 运行）：
    python .claude/skills/blog-site/scripts/publish.py -m "提交说明" [--check /about/ ...] [--compare source/img/banner.jpg ...]
    python .claude/skills/blog-site/scripts/publish.py --no-commit      # 只推送已有提交并验证

只用标准库。是否部署完以线上 /deploy.txt（scripts/deploy-stamp.js 生成）为准；
GitHub API 不带令牌（每小时 60 次），只用来提早发现部署失败，限流时跳过。
"""
import argparse
import hashlib
import json
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
REPO = "liucaicheng/liucaicheng.github.io"
SITE = "https://liucaicheng.github.io"
HEXO = ["node", "node_modules/hexo/bin/hexo"]


def run(cmd, check=True, capture=True):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=capture, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        sys.exit(f"命令失败：{' '.join(cmd)}\n{(r.stdout or '')[-1500:]}{(r.stderr or '')[-1500:]}")
    return r


def get(url, raw=False, tries=4):
    """带重试的 GET：这台机器连 GitHub 时常出现 SSL EOF 之类的偶发断连。"""
    req = urllib.request.Request(url, headers={"User-Agent": "blog-publish-script", "Cache-Control": "no-cache"})
    for i in range(1, tries + 1):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
                return (r.status, body) if raw else json.loads(body)
        except urllib.error.HTTPError:
            raise                      # 404 等是真实结果，不重试
        except Exception:
            if i == tries:
                raise
            time.sleep(3 * i)


def site_path(p):
    """把参数规范成以 / 开头的站内路径。
    Git Bash 会把以 / 开头的参数改写成 Windows 路径（如 / -> D:/Git/），这里还原回来。"""
    p = p.replace("\\", "/")
    m = re.match(r"^[A-Za-z]:/(?:.*/)?Git/?(.*)$", p)
    if m:
        p = m.group(1)
    return "/" + p.lstrip("/")


def build():
    print("① 本地构建检查…", flush=True)
    run(HEXO + ["clean"])
    r = run(HEXO + ["generate"], check=False)
    out = (r.stdout or "") + (r.stderr or "")
    run(HEXO + ["clean"])
    if r.returncode != 0 or "ERROR" in out or "FATAL" in out:
        sys.exit("构建出错，未发布：\n" + out[-2500:])
    line = next((l for l in out.splitlines() if "generated" in l), "")
    print("   ✓", line.strip(), flush=True)


def commit(message):
    print("② 提交…", flush=True)
    run(["git", "add", "-A"])
    if not run(["git", "status", "--porcelain"]).stdout.strip():
        print("   没有改动，跳过提交", flush=True)
        return
    r = subprocess.run(["git", "commit", "-q", "-F", "-"], cwd=ROOT, input=message, text=True,
                       encoding="utf-8", capture_output=True)
    if r.returncode != 0:
        sys.exit("提交失败：" + r.stderr[-1500:])
    print("   ✓", run(["git", "log", "--oneline", "-1"]).stdout.strip(), flush=True)


def push(tries=6):
    print("③ 推送…", flush=True)
    for i in range(1, tries + 1):
        try:   # 断网时 git push 可能一直挂着，限时 2 分钟
            r = subprocess.run(["git", "push", "origin", "main"], cwd=ROOT, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=120)
        except subprocess.TimeoutExpired:
            r = subprocess.CompletedProcess([], 1, "", "推送超时（2 分钟）")
        head = run(["git", "rev-parse", "HEAD"]).stdout.strip()
        remote = run(["git", "rev-parse", "origin/main"], check=False).stdout.strip()
        if r.returncode == 0 and head == remote:
            print(f"   ✓ 已推送 {head[:7]}（第 {i} 次）", flush=True)
            return head
        err = (r.stderr or "").strip().splitlines()[-1:] or ["?"]
        print(f"   第 {i} 次失败：{err[0]}，{8 * i} 秒后重试", flush=True)
        time.sleep(8 * i)
    sys.exit("多次推送失败，请检查网络或 GitHub 登录状态。")


def live_stamp():
    """线上 /deploy.txt 里的提交号（scripts/deploy-stamp.js 生成）；读不到返回 None。"""
    try:
        _, body = get(f"{SITE}/deploy.txt?nocache={random.randint(1, 10**9)}", raw=True, tries=2)
        return body.decode().strip()
    except Exception:
        return None


def api_runs(sha):
    """这次提交的 Actions 运行；API 限流（匿名每小时 60 次）或断网时返回 None。"""
    try:
        data = get(f"https://api.github.com/repos/{REPO}/actions/runs?per_page=10", tries=2)
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            return None
        raise
    except Exception:
        return None
    return [r for r in data["workflow_runs"] if r["head_sha"] == sha]


def wait_deploy(sha, timeout=420):
    """主要看线上 /deploy.txt 是否变成这次的提交号（无限额）；
    GitHub API 只用来尽早发现部署失败，每分钟最多查一次，限流时自动跳过。
    超时设为 7 分钟，整个脚本能在 10 分钟的命令时限内结束。"""
    print("④ 等待 GitHub Actions 部署…", flush=True)
    start, last_api, api_off = time.time(), 0.0, False
    while time.time() - start < timeout:
        if live_stamp() == sha:
            print(f"   ✓ 线上已是 {sha[:7]}（{time.time() - start:.0f} 秒）", flush=True)
            return
        if not api_off and time.time() - last_api >= 60:
            last_api = time.time()
            runs = api_runs(sha)
            if runs is None:
                api_off = True
                print("   GitHub API 暂不可用（多半是限流），只看线上版本号", flush=True)
            elif runs and all(r["status"] == "completed" for r in runs):
                bad = [r for r in runs if r["conclusion"] != "success"]
                if bad:
                    for r in bad:
                        print(f"   {r['name']}: {r['conclusion']}  {r['html_url']}", flush=True)
                    sys.exit("部署有失败的任务，看上面的链接。")
        time.sleep(15)
    sys.exit(f"等了 {timeout // 60} 分钟线上还不是 {sha[:7]}：去 https://github.com/{REPO}/actions 看看，"
             "部署好后用 --no-commit 重新检查。")


def verify(paths, compare):
    print("⑤ 检查线上…", flush=True)
    time.sleep(20)  # Pages CDN 刷新需要一点时间
    ok = True
    for p in map(site_path, paths):
        url = f"{SITE}{p}{'&' if '?' in p else '?'}nocache={random.randint(1, 10**9)}"
        try:
            status, _ = get(url, raw=True)
        except Exception as e:
            status = getattr(e, "code", str(e))
        print(f"   {p} -> {status}", flush=True)
        ok &= status == 200
    for local in compare:
        lp = ROOT / local
        rel = "/" + Path(local).relative_to("source").as_posix() if local.startswith("source/") else "/" + local
        try:
            _, body = get(f"{SITE}{rel}?nocache={random.randint(1, 10**9)}", raw=True)
            same = hashlib.sha256(body).hexdigest() == hashlib.sha256(lp.read_bytes()).hexdigest()
        except Exception as e:
            same = False
            print("   读取失败：", e, flush=True)
        print(f"   {rel} 与本地{'一致' if same else '不一致（可能还在刷新缓存，稍后再查）'}", flush=True)
        ok &= same
    if not ok:
        sys.exit("⚠ 有检查没通过，看上面。")
    print("✓ 网站已更新：" + SITE + "/", flush=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("-m", "--message", help="提交说明（可多行）；不给则不提交")
    ap.add_argument("--no-commit", action="store_true", help="跳过构建和提交，只推送已有提交")
    ap.add_argument("--no-build", action="store_true", help="跳过本地构建检查")
    ap.add_argument("--check", action="append", default=[], help="发布后要检查的线上路径，如 about/（不写前导 / 也行），可多次；默认检查首页")
    ap.add_argument("--compare", action="append", default=[], help="与线上比对内容的本地文件，如 source/img/banner.jpg")
    a = ap.parse_args()

    if not a.no_commit and not a.message:
        sys.exit("给出 -m 提交说明，或用 --no-commit 只推送已有提交。")
    if not a.no_build and not a.no_commit:
        build()
    if not a.no_commit:
        commit(a.message)
    sha = push()
    wait_deploy(sha)
    verify([""] + [c for c in a.check if site_path(c) != "/"], a.compare)   # 首页总是检查


if __name__ == "__main__":
    main()

"""Generate the SVG diagrams for the posture-rehab post.

python covers/posture_figs.py  ->  source/img/posts/posture-rehab/*.svg
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "source" / "img" / "posts" / "posture-rehab"
OUT.mkdir(parents=True, exist_ok=True)

DARK = "#3c4858"
BACK = "#a9b3c1"
MUTED = "#6b7785"
TITLE = "#2c3e50"
BLUE = "#4a90d9"
BLUE_SOFT = "#dbe9f7"
WARM = "#d9825b"
WARM_SOFT = "#f6e1d6"
BG = "#f7f9fb"
FONT = "'Noto Sans SC','PingFang SC','Microsoft YaHei','Hiragino Sans GB',sans-serif"


class Svg:
    def __init__(self, w, h, title=None, sub=None):
        self.w, self.h = w, h
        self.parts = [
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{BG}" stroke="#e6e9ee"/>'
        ]
        if title:
            self.text(22, 34, title, 17, TITLE, weight="bold")
        if sub:
            self.text(22, 56, sub, 12.5, MUTED)

    # primitives
    def line(self, x1, y1, x2, y2, c=DARK, w=9, dash=None, op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" '
            f'stroke-linecap="round" opacity="{op}"{d}/>'
        )

    def poly(self, pts, c=DARK, w=9, fill="none", dash=None, op=1, close=False):
        p = " ".join(f"{x},{y}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<{tag} points="{p}" fill="{fill}" stroke="{c}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{op}"{d}/>'
        )

    def path(self, d, c=DARK, w=9, fill="none", dash=None, op=1, marker=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#ah-{marker})"' if marker else ""
        self.parts.append(
            f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{op}"{ds}{m}/>'
        )

    def circle(self, x, y, r, c=DARK, fill=None, w=0, op=1):
        fill = fill or c
        s = f' stroke="{c}" stroke-width="{w}"' if w else ""
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{s} opacity="{op}"/>')

    def ellipse(self, x, y, rx, ry, c=DARK, fill="none", w=2, dash=None, rot=0, op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{c}" '
            f'stroke-width="{w}" transform="rotate({rot} {x} {y})" opacity="{op}"{d}/>'
        )

    def rect(self, x, y, w, h, c=DARK, fill="none", sw=2, rx=8, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
            f'stroke="{c}" stroke-width="{sw}"{d}/>'
        )

    def text(self, x, y, s, size=13, c=MUTED, anchor="start", weight="normal"):
        for i, line in enumerate(s.split("\n")):
            self.parts.append(
                f'<text x="{x}" y="{y + i * size * 1.45}" font-size="{size}" fill="{c}" '
                f'text-anchor="{anchor}" font-weight="{weight}" font-family="{FONT}">{line}</text>'
            )

    def arrow(self, x1, y1, x2, y2, c=BLUE, w=3, dash=None):
        name = {BLUE: "blue", WARM: "warm", DARK: "dark", MUTED: "muted"}[c]
        self.path(f"M{x1},{y1} L{x2},{y2}", c, w, dash=dash, marker=name)

    def curve(self, d, c=BLUE, w=3, dash=None):
        name = {BLUE: "blue", WARM: "warm", DARK: "dark", MUTED: "muted"}[c]
        self.path(d, c, w, dash=dash, marker=name)

    def floor(self, y, x1=30, x2=None):
        x2 = x2 or self.w - 30
        self.line(x1, y, x2, y, "#cfd6df", 3)

    def head(self, x, y, r=16, c=DARK):
        self.circle(x, y, r, c)

    def shift(self, dy):
        self.h += dy
        self.parts[0] = self.parts[0].replace(f'height="{self.h-dy-2}"', f'height="{self.h-2}"')
        self.parts.append(f'<g transform="translate(0,{dy})">')
        self._open = True

    def save(self, name):
        if getattr(self, "_open", False):
            self.parts.append("</g>")
        defs = "".join(
            f'<marker id="ah-{n}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" '
            f'markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for n, c in (("blue", BLUE), ("warm", WARM), ("dark", DARK), ("muted", MUTED))
        )
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}"><defs>{defs}</defs>' + "".join(self.parts) + "</svg>\n"
        )
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")


def legend(s, x, y):
    s.line(x, y, x + 22, y, WARM, 6)
    s.text(x + 30, y + 4, "偏紧 / 受压", 12)
    s.line(x + 120, y, x + 142, y, BLUE, 6)
    s.text(x + 150, y + 4, "要拉长 / 要练", 12)


# ---------------------------------------------------------------- 1. back view
def back_figure(s, cx, sh_l, sh_r, pv_l, pv_r, spine, shift=0, head_dx=0):
    """Back view. Viewer's left == the person's left."""
    neck = (cx + head_dx * 0.4, 122)
    s.head(cx + head_dx, 92, 24)
    # torso outline
    s.poly([(cx - 55, sh_l), (cx + 55, sh_r), (cx + 40 + shift, pv_r), (cx - 40 + shift, pv_l)],
           c="#cfd6df", w=2, fill="#e9edf2", close=True)
    s.path(spine, DARK, 4, dash="2 7")
    # arms
    s.poly([(cx - 55, sh_l), (cx - 66, sh_l + 70), (cx - 70, sh_l + 135)])
    s.poly([(cx + 55, sh_r), (cx + 66, sh_r + 70), (cx + 70, sh_r + 135)])
    # legs
    s.poly([(cx - 34 + shift, pv_l + 4), (cx - 34, 335), (cx - 32, 412)])
    s.poly([(cx + 34 + shift, pv_r + 4), (cx + 34, 335), (cx + 32, 412)])
    s.line(cx - 46, 418, cx - 22, 418, DARK, 9)
    s.line(cx + 22, 418, cx + 46, 418, DARK, 9)
    s.line(neck[0], neck[1], neck[0], 108, DARK, 10)


def fig_posture():
    s = Svg(800, 500, "背面视角：画面左边就是你的左边",
            "示意图，角度做了夸张；左侧为理想对称，右侧为你现在的样子")
    # ideal
    cx = 200
    back_figure(s, cx, 136, 136, 252, 252, f"M{cx},122 L{cx},252")
    s.line(cx - 90, 136, cx + 90, 136, BLUE, 1.5, dash="5 5")
    s.line(cx - 90, 252, cx + 90, 252, BLUE, 1.5, dash="5 5")
    s.text(cx, 468, "理想：两条线都水平", 14, TITLE, "middle")

    # current
    cx = 530
    back_figure(s, cx, 124, 146, 262, 242, f"M{cx},122 Q{cx-16},190 {cx+8},252", shift=8, head_dx=-4)
    s.line(cx - 110, 124, cx + 110, 124, "#cfd6df", 1.5, dash="5 5")
    s.line(cx - 110, 262, cx + 110, 262, "#cfd6df", 1.5, dash="5 5")
    s.line(cx - 75, 121, cx + 75, 149, WARM, 3)   # shoulder line
    s.line(cx - 60, 264, cx + 66, 240, WARM, 3)   # pelvis line
    # left upper trap
    s.path(f"M{cx-6},116 Q{cx-30},112 {cx-52},122", WARM, 7, op=.9)
    s.text(cx - 72, 74, "左肩高\n左上斜方 / 肩胛提肌\n在帮忙“提着”", 12, WARM, "end")
    # right side short / left side long brackets
    s.path(f"M{cx+92},150 L{cx+100},150 L{cx+100},240 L{cx+92},240", WARM, 2.5)
    s.text(cx + 108, 190, "右侧躯干\n被“压短”", 13, WARM, weight="bold")
    s.path(f"M{cx-92},126 L{cx-100},126 L{cx-100},262 L{cx-92},262", BLUE, 2.5)
    s.text(cx - 108, 196, "左侧\n被拉长", 13, BLUE, "end", weight="bold")
    # right QL
    s.path(f"M{cx+30},205 L{cx+44},242", WARM, 7, op=.9)
    s.text(cx + 108, 262, "右骨盆高\n右腰方肌、髂腰肌偏紧", 12, WARM)
    # weight
    s.circle(cx - 34, 440, 9, BLUE, op=.35)
    s.circle(cx + 34, 440, 17, WARM, op=.35)
    s.text(cx + 60, 446, "右脚承重多", 12, WARM)
    s.text(cx, 482, "现在：肩线和骨盆线反向倾斜", 14, TITLE, "middle")
    s.save("posture-back")


# ---------------------------------------------------------------- 2. rib cage from above
def fig_ribs():
    s = Svg(680, 420, "俯视胸廓：从头顶往下看，上方是身体前面",
            "画面左边仍是你的左边；虚线是骨盆，实线是胸廓，示意扭转关系")
    cx, cy = 340, 238
    s.ellipse(cx, cy + 6, 175, 92, "#b9c2cd", "none", 2, dash="6 6", rot=6)
    s.text(cx + 178, cy + 92, "骨盆", 12, MUTED)
    s.ellipse(cx, cy, 150, 104, DARK, "#eef1f5", 3, rot=-9)
    s.circle(cx + 8, cy + 92, 9, DARK)  # spine
    s.text(cx + 24, cy + 124, "脊柱（后方）", 12, MUTED)
    s.text(cx, cy - 116, "前", 13, TITLE, "middle", "bold")
    # left front flare
    s.path(f"M{cx-150},{cy-30} Q{cx-150},{cy-110} {cx-60},{cy-108}", BLUE, 7, op=.85)
    s.arrow(cx - 120, cy - 92, cx - 150, cy - 122, BLUE, 3)
    s.text(40, 92, "左前下肋“翻出来”\n（外翻、往前顶）", 13, BLUE, weight="bold")
    # right side closed
    s.path(f"M{cx+70},{cy-96} Q{cx+150},{cy-70} {cx+150},{cy+10}", WARM, 7, op=.85)
    s.arrow(cx + 190, cy - 70, cx + 156, cy - 52, WARM, 3)
    s.arrow(cx + 196, cy - 10, cx + 160, cy - 10, WARM, 3)
    s.text(cx + 200, cy - 40, "右侧肋骨\n内收、收紧\n吸气撑不开", 13, WARM, weight="bold")
    # left back compressed
    s.path(f"M{cx-140},{cy+44} Q{cx-110},{cy+96} {cx-30},{cy+104}", WARM, 7, op=.85)
    s.text(40, cy + 130, "左后下肋受压\n→ 左下背“紧、卡”", 13, WARM, weight="bold")
    # breath flow
    s.curve(f"M{cx+10},{cy-4} Q{cx-50},{cy-20} {cx-108},{cy-70}", BLUE, 2.5, dash="4 5")
    s.curve(f"M{cx+10},{cy+6} Q{cx-50},{cy-6} {cx-122},{cy-40}", BLUE, 2.5, dash="4 5")
    s.text(cx - 14, cy + 34, "吸气走“阻力小”的地方", 12, BLUE, "middle")
    s.save("ribcage-top")


# ---------------------------------------------------------------- 3. compensation chain
def fig_chain():
    steps = [
        ("右侧腰方肌、髂腰肌偏紧", "起点之一：右侧腰和髋前面短"),
        ("右骨盆被拉高，右侧躯干变短", "冠状面：骨盆一侧高一侧低"),
        ("胸廓跟着扭：右肋收、左前肋翻", "左后下肋被挤 → 左下背紧"),
        ("左上斜方把左肩提起来", "为了让眼睛水平，上面“反着歪”回来"),
        ("左髋前面没空间，屈不下、转不进", "深蹲左边“卡”，只好往右躲"),
        ("重心越来越偏右", "深蹲右脚发力多，引体右侧更紧"),
    ]
    w, bh, gap, top = 700, 56, 22, 78
    h = top + len(steps) * (bh + gap) + 10
    s = Svg(w, h, "这些现象是一条链", "一处偏紧 → 另一处代偿 → 越用越偏")
    x = 70
    for i, (a, b) in enumerate(steps):
        y = top + i * (bh + gap)
        warm = i in (0, 5)
        s.rect(x, y, 440, bh, WARM if warm else "#c6ced8", WARM_SOFT if warm else "#ffffff", 2, 10)
        s.circle(x + 28, y + bh / 2, 13, WARM if warm else DARK)
        s.text(x + 28, y + bh / 2 + 5, str(i + 1), 13, "#ffffff", "middle", "bold")
        s.text(x + 54, y + 24, a, 15, TITLE, weight="bold")
        s.text(x + 54, y + 44, b, 12.5, MUTED)
        if i < len(steps) - 1:
            s.arrow(x + 220, y + bh + 3, x + 220, y + bh + gap - 4, DARK, 2.5)
    # loop arrow
    yb = top + 5 * (bh + gap) + bh / 2
    yt = top + bh / 2
    s.curve(f"M{x+446},{yb} C{x+540},{yb} {x+540},{yt} {x+450},{yt}", WARM, 3, dash="6 5")
    s.text(x + 528, (yb + yt) / 2 - 8, "越用右腿\n右侧越紧", 13, WARM, weight="bold")
    s.save("chain")


# ---------------------------------------------------------------- 4. squat shift
def fig_squat():
    s = Svg(680, 430, "深蹲：骨盆往右“躲”", "背面视角。左髋折叠空间不够，骨盆就向右平移、旋转，右脚多扛")
    cx = 300
    s.line(cx, 80, cx, 400, BLUE, 1.5, dash="5 5")
    s.text(cx - 6, 96, "两脚中线", 12, BLUE, "end")
    s.floor(392, 120, 480)
    px = cx + 22  # pelvis shifted right
    s.head(cx + 8, 118, 22)
    s.poly([(cx - 52, 156), (cx + 60, 164), (px + 40, 248), (px - 40, 258)], "#cfd6df", 2, "#e9edf2", close=True)
    s.line(cx - 52, 156, cx - 70, 200)  # upper arms going forward
    s.line(cx + 60, 164, cx + 74, 206)
    s.poly([(px - 36, 258), (cx - 88, 300), (cx - 66, 384)])
    s.poly([(px + 36, 250), (cx + 96, 294), (cx + 70, 384)])
    s.line(cx - 80, 390, cx - 52, 390, DARK, 9)
    s.line(cx + 56, 390, cx + 84, 390, DARK, 9)
    s.arrow(cx + 4, 230, cx + 46, 230, WARM, 3)
    s.text(cx + 52, 226, "骨盆右移", 12, WARM)
    s.line(px - 58, 262, px + 58, 244, WARM, 3)
    s.circle(cx - 66, 410, 8, BLUE, op=.35)
    s.circle(cx + 70, 410, 16, WARM, op=.4)
    s.text(cx - 84, 414, "左脚轻", 12, BLUE, "end")
    s.text(cx + 94, 414, "右脚重", 12, WARM)
    s.text(500, 160, "为什么会这样", 14, TITLE, weight="bold")
    s.text(500, 186, "左髋屈 + 内旋\n不够用", 13, MUTED)
    s.text(500, 236, "→ 蹲到底时左边\n先“顶住”", 13, MUTED)
    s.text(500, 286, "→ 骨盆往右挪\n给左髋让路", 13, MUTED)
    s.text(500, 336, "→ 右腿、右臀\n多出力", 13, WARM)
    s.save("squat-shift")


# ---------------------------------------------------------------- 5. pull-up
def fig_pullup():
    s = Svg(680, 440, "引体向上：两边肩胛不同步", "背面视角。左肩本来就高，右侧躯干又紧，拉的时候身体被带歪")
    s.line(150, 92, 470, 92, DARK, 8)
    cx = 310
    # arms
    s.poly([(250, 96), (232, 150), (262, 186)])
    s.poly([(370, 96), (392, 160), (360, 200)])
    s.head(cx - 2, 150, 22)
    s.poly([(262, 186), (360, 200), (cx + 32, 320), (cx - 34, 328)], "#cfd6df", 2, "#e9edf2", close=True)
    # scapulae
    s.poly([(272, 196), (296, 200), (282, 246)], WARM, 3, WARM_SOFT, close=True)
    s.poly([(326, 214), (350, 210), (338, 262)], DARK, 3, "#ffffff", close=True)
    s.path(f"M{cx},176 Q{cx+12},250 {cx-2},324", DARK, 4, dash="2 7")
    s.poly([(cx - 26, 330), (cx - 30, 400)])
    s.poly([(cx + 24, 322), (cx + 34, 396)])
    s.text(212, 226, "左肩胛偏高\n（耸着拉）", 13, WARM, "end", "bold")
    s.text(370, 260, "右侧躯干紧\n身体被带向右歪", 13, WARM, weight="bold")
    s.text(500, 150, "目标", 14, TITLE, weight="bold")
    s.text(500, 176, "起拉前先让两侧\n肩胛一起下沉", 13, MUTED)
    s.text(500, 226, "左边多想一点：\n左肩远离耳朵", 13, BLUE)
    s.text(500, 276, "肋骨收住\n不要挺胸找力", 13, MUTED)
    s.arrow(284, 262, 284, 290, BLUE, 3)
    s.save("pullup")


# ================================================================= exercises
def ex_9090():
    s = Svg(560, 320, "① 90/90 靠墙呼吸", "把左前肋“收回去”，让右侧肋骨重新学会张开")
    s.floor(262)
    s.line(370, 110, 370, 262, "#cfd6df", 4)
    s.text(378, 126, "墙", 12, MUTED)
    s.head(96, 238, 17)
    s.line(118, 246, 250, 246, DARK, 12)       # trunk
    s.poly([(250, 246), (256, 160), (352, 160)])  # thigh up, shin to wall
    s.line(360, 174, 360, 140, DARK, 9)         # foot on wall
    s.poly([(140, 246), (186, 250), (226, 250)], BACK, 8)   # far arm
    s.poly([(140, 246), (140, 200), (110, 192)])            # near arm holding balloon
    s.ellipse(92, 186, 14, 11, BLUE, BLUE_SOFT, 2)
    s.ellipse(196, 236, 30, 12, BLUE, "none", 2.5, dash="4 4")
    s.arrow(258, 240, 258, 222, BLUE, 3)
    s.text(270, 232, "尾骨微微离地", 12, BLUE)
    s.text(60, 96, "鼻吸 4 秒 → 嘴吹气球 6–8 秒，把气吐干净\n吐完停 2–3 秒再吸，舌头抵上颚", 13, DARK)
    s.text(160, 290, "胸口这一圈：呼气时感觉肋骨往下、往里收", 12, BLUE)
    s.text(60, 308, "脚跟轻踩墙，感觉大腿后侧和腹部在用力；5 个呼吸 × 3–4 组", 12, MUTED)
    s.save("ex1-9090")


def ex_allfours():
    s = Svg(560, 320, "② 四点跪拱背呼吸", "把被挤住的左后下肋撑开，左下背的“卡”会松下来")
    s.floor(262)
    s.head(118, 182, 16)
    s.line(150, 160, 128, 174, DARK, 9)
    s.line(160, 162, 160, 258)                   # arm
    s.line(160, 258, 182, 258, DARK, 8)
    s.path("M150,160 Q250,96 340,150", DARK, 12)  # rounded back
    s.line(340, 150, 340, 258)                   # thigh
    s.line(340, 258, 440, 258)                   # shin on floor
    s.path("M240,112 Q270,104 300,118", BLUE, 7, op=.85)
    s.arrow(255, 100, 248, 78, BLUE, 3)
    s.arrow(292, 104, 302, 82, BLUE, 3)
    s.text(318, 86, "吸气想着这里鼓起来\n（左后下肋）", 13, BLUE, weight="bold")
    s.arrow(176, 236, 176, 262, MUTED, 2)
    s.text(196, 232, "手推地\n肩胛张开", 12, MUTED)
    s.text(40, 300, "低头、含胸、背拱起；鼻吸 4 秒，嘴呼 6 秒；5 个呼吸 × 3 组", 12, MUTED)
    s.save("ex2-allfours")


def ex_kneel():
    s = Svg(560, 340, "③ 右膝跪地：髋屈肌 + 右侧腰拉伸", "拉开右侧髂腰肌和右腰方肌，把右骨盆“放下来”")
    s.shift(46)
    s.floor(290)
    # left (far) leg forward
    s.poly([(290, 196), (206, 202), (200, 286)], BACK, 9)
    s.line(186, 288, 214, 288, BACK, 8)
    # right (near) knee down
    s.poly([(290, 196), (306, 286), (400, 286)])
    # trunk + head
    s.line(290, 196, 288, 108, DARK, 12)
    s.head(288, 84, 17)
    # right arm overhead
    s.poly([(288, 116), (272, 64), (250, 30)])
    s.path("M298,200 L306,280", BLUE, 7, op=.85)
    s.path("M294,180 Q300,150 296,124", BLUE, 7, op=.6)
    s.curve("M232,40 Q200,58 196,96", BLUE, 3)
    s.text(150, 112, "再向左侧弯", 13, BLUE, "end", "bold")
    s.arrow(320, 214, 330, 234, BLUE, 3)
    s.text(336, 226, "收紧右臀\n骨盆微后倾", 12, BLUE)
    s.text(316, 150, "感觉从右大腿前侧\n一路拉到右腰", 13, DARK)
    s.text(40, 320, "别塌腰、别把肚子往前顶；30 秒 × 3 组，左侧做 1 组对照", 12, MUTED)
    s.save("ex3-kneel")


def ex_9090sit():
    s = Svg(560, 340, "④ 90/90 坐姿：左腿在后", "俯视图，上方是身体前面。练左髋内旋 + 屈曲")
    s.shift(56)
    cx, cy = 280, 200
    # right leg in front
    s.poly([(cx + 22, cy), (cx + 92, cy - 70), (cx + 22, cy - 140)])
    s.text(cx + 104, cy - 72, "右腿在前\n（外旋）", 12, MUTED)
    # left leg behind
    s.poly([(cx - 22, cy), (cx - 112, cy - 40), (cx - 162, cy + 50)], DARK, 9)
    s.path(f"M{cx-24},{cy-4} L{cx-104},{cy-38}", BLUE, 7, op=.85)
    s.text(cx - 210, cy + 84, "左腿在后 = 左髋内旋", 13, BLUE, weight="bold")
    # torso from above
    s.line(cx - 50, cy + 6, cx + 50, cy + 6, DARK, 12)
    s.head(cx, cy, 20)
    s.arrow(cx + 6, cy - 26, cx + 40, cy - 66, BLUE, 3)
    s.text(cx + 40, cy + 46, "胸口对着右膝，挺直往前倾\n= 左髋屈曲", 12, BLUE)
    s.text(40, 300, "坐直后慢慢前倾，停在左臀后侧有拉伸感的位置；", 12, MUTED)
    s.text(40, 320, "呼吸 5 次再换边，左侧做 3 轮、右侧 1–2 轮", 12, MUTED)
    s.save("ex4-9090sit")


def ex_sideplank():
    s = Svg(560, 300, "⑤ 左侧侧平板", "左边贴地：让左侧腰和左臀中肌把左骨盆“托上来”")
    s.floor(250)
    s.head(118, 152, 16)
    s.line(150, 172, 150, 246)                   # upper arm
    s.line(150, 246, 206, 246, DARK, 8)          # forearm
    s.line(144, 170, 330, 204, DARK, 12)         # trunk
    s.line(330, 204, 470, 242)                   # legs
    s.line(156, 166, 184, 92, BACK, 8)           # top arm up
    s.path("M220,206 Q280,226 340,218", BLUE, 7, op=.85)
    s.arrow(318, 236, 318, 212, BLUE, 3)
    s.text(276, 268, "髋往上顶，身体一条直线", 12, BLUE)
    s.text(320, 110, "左侧做 3 组\n右侧做 1 组", 14, TITLE, weight="bold")
    s.text(40, 288, "20–30 秒 × 3 组；吸气时左侧腰也要能张开，憋气就降低难度（膝盖着地）", 12, MUTED)
    s.save("ex5-sideplank")


def ex_split():
    s = Svg(560, 340, "⑥ 左腿在前的后脚抬高分腿蹲", "专门给左腿“补课”，学会把重心放到左边")
    s.shift(30)
    s.floor(290)
    s.rect(390, 214, 110, 26, "#c6ced8", "#e9edf2", 2, 6)
    s.line(404, 240, 404, 290, "#c6ced8", 4)
    s.line(486, 240, 486, 290, "#c6ced8", 4)
    # back (right) leg on bench
    s.poly([(300, 180), (330, 270), (410, 212)], BACK, 9)
    # front (left) leg
    s.poly([(300, 180), (214, 188), (206, 284)])
    s.line(192, 288, 226, 288, DARK, 8)
    # trunk
    s.line(300, 180, 280, 92, DARK, 12)
    s.head(276, 68, 17)
    s.poly([(282, 104), (282, 150), (280, 192)])
    s.rect(270, 186, 22, 12, DARK, DARK, 1, 3)
    s.path("M298,186 Q262,198 222,192", BLUE, 7, op=.85)
    s.circle(208, 292, 12, BLUE, op=.35)
    s.text(70, 160, "左膝对准\n第二、三脚趾", 12, BLUE)
    s.text(118, 316, "脚掌三点踩稳", 12, BLUE)
    s.text(340, 120, "躯干微微前倾\n感觉左臀发力", 13, DARK)
    s.text(40, 334, "8–10 次 × 3 组；左腿多做一组，右腿保持原量", 12, MUTED)
    s.save("ex6-split")


def ex_trap():
    s = Svg(560, 340, "⑦ 左上斜方 / 肩胛提肌拉伸", "背面视角。把一直“提着”的左肩放下来")
    s.shift(30)
    cx = 270
    s.poly([(cx - 56, 140), (cx + 56, 140), (cx + 40, 270), (cx - 40, 270)], "#cfd6df", 2, "#e9edf2", close=True)
    s.line(cx, 136, cx + 10, 116, DARK, 10)
    s.head(cx + 28, 92, 24)
    s.poly([(cx - 56, 140), (cx - 66, 210), (cx - 70, 284)])  # left arm down
    s.arrow(cx - 70, 290, cx - 70, 316, BLUE, 3)
    s.text(cx - 84, 310, "左手往下沉", 12, BLUE, "end")
    s.poly([(cx + 56, 140), (cx + 86, 92), (cx + 44, 70)])   # right hand on head
    s.path(f"M{cx-4},128 Q{cx-30},126 {cx-52},138", BLUE, 7, op=.85)
    s.text(cx - 150, 110, "这一段被拉长", 13, BLUE, weight="bold")
    s.curve(f"M{cx+60},44 Q{cx+92},56 {cx+100},88", BLUE, 3)
    s.text(cx + 108, 70, "头向右歪\n再微微低头", 12, BLUE)
    s.text(40, 334, "右手只轻轻搭着，不硬拉；30 秒 × 3 组，左侧做", 12, MUTED)
    s.save("ex7-trap")


def ex_scap():
    s = Svg(560, 400, "⑧ 肩胛引体（引体向上前的热身）", "背面视角。手臂伸直，只让肩胛上下动")
    s.line(150, 70, 410, 70, DARK, 8)
    cx = 280
    s.line(232, 74, 244, 178)
    s.line(328, 74, 316, 178)
    s.head(cx, 160, 22)
    s.poly([(244, 178), (316, 178), (cx + 32, 300), (cx - 32, 300)], "#cfd6df", 2, "#e9edf2", close=True)
    s.poly([(252, 190), (274, 194), (262, 238)], BLUE, 3, BLUE_SOFT, close=True)
    s.poly([(286, 194), (308, 190), (298, 238)], DARK, 3, "#ffffff", close=True)
    s.arrow(254, 244, 254, 278, BLUE, 4)
    s.arrow(306, 244, 306, 268, DARK, 2.5)
    s.poly([(cx - 22, 300), (cx - 26, 372)])
    s.poly([(cx + 22, 300), (cx + 26, 372)])
    s.text(196, 230, "左边多沉一点\n肩膀远离耳朵", 13, BLUE, "end", "bold")
    s.text(370, 200, "肘不弯\n身体不晃\n肋骨收住", 13, MUTED)
    s.text(40, 392, "沉下去停 2 秒再放；8–10 次 × 3 组。拉不住就踩箱子或挂弹力带", 12, MUTED)
    s.save("ex8-scap")


if __name__ == "__main__":
    fig_posture()
    fig_ribs()
    fig_chain()
    fig_squat()
    fig_pullup()
    ex_9090()
    ex_allfours()
    ex_kneel()
    ex_9090sit()
    ex_sideplank()
    ex_split()
    ex_trap()
    ex_scap()
    print("ok", sorted(p.name for p in OUT.glob("*.svg")))

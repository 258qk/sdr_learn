# -*- coding: utf-8 -*-
"""
信号混叠可视化动画生成器（Pillow 逐帧渲染，无 matplotlib / ffmpeg 依赖）

主题：f = 5 Hz 的正弦波，采样率 fs 从 20 Hz 一路降到 6 Hz。
当 fs/2（奈奎斯特频率）低于 5 Hz 时，采样后"看起来的频率"会折叠成 |f - k*fs|。

输出：
  assets/figures/W01-aliasing-demo.gif   动画
  assets/figures/W01-aliasing-demo.png   海报帧（fs = 8 Hz 混叠瞬间）

用法：python aliasing_demo.py
"""

import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- 基础配置
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # sdr_receiver/（本文件在 python/tools/ 下）
OUT_DIR = os.path.join(ROOT, "assets", "figures")
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 880, 680          # 输出尺寸
SS = 2                   # 超采样倍数（先画 2 倍再缩小，得到抗锯齿）
CW, CH = W * SS, H * SS

FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD_PATH = r"C:\Windows\Fonts\msyhbd.ttc"

F = 5.0                  # 原信号频率 Hz
T_MAX = 1.2              # 时域窗口长度 s
F_MAX_AXIS = 22.0        # 频率轴上限 Hz

# 颜色
BG = (250, 250, 252)
INK = (28, 32, 40)
MUTED = (105, 113, 128)
BLUE = (28, 92, 200)
RED = (203, 42, 42)
ORANGE = (229, 126, 18)
GREEN = (18, 140, 78)
GRID = (228, 232, 240)
SHADE = (255, 226, 226)
BORDER = (200, 208, 220)
STEM = (238, 170, 170)

# 时域绘图区 / 频率轴 / 信息面板（单位：输出像素）
PLOT = (64, 128, 816, 372)
FX0, FX1, FY = 64.0, 560.0, 530.0
INFO = (596, 400, 842, 640)


def sc(v):
    return int(round(v * SS))


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD_PATH if bold else FONT_PATH, int(size * SS))


# ---------------------------------------------------------------- 绘图封装
class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (CW, CH), BG)
        self.d = ImageDraw.Draw(self.img)

    # 坐标转换
    def line(self, pts, fill, width=2):
        self.d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
                    width=max(1, sc(width)), joint="curve")

    def dashed(self, pts, fill, width=2, chunk=7):
        """沿折线画虚线（chunk 个点画一次）"""
        n = len(pts)
        step = chunk * 2
        for i in range(0, n - 1, step):
            seg = pts[i:i + chunk + 1]
            if len(seg) >= 2:
                self.line(seg, fill, width)

    def vdash(self, x, y0, y1, fill, width=2, dash=7, gap=6):
        y = y0
        while y < y1:
            self.line([(x, y), (x, min(y + dash, y1))], fill, width)
            y += dash + gap

    def dot(self, x, y, r, fill):
        self.d.ellipse([sc(x - r), sc(y - r), sc(x + r), sc(y + r)], fill=fill)

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1):
        self.d.rectangle([sc(x0), sc(y0), sc(x1), sc(y1)], fill=fill,
                         outline=outline, width=max(1, sc(width)))

    def text(self, x, y, s, size, fill=INK, bold=False, anchor="la"):
        self.d.text((sc(x), sc(y)), s, font=font(size, bold), fill=fill, anchor=anchor)

    def arrow(self, p0, p1, fill, width=1.6):
        self.line([p0, p1], fill, width)
        for p, q in ((p0, p1), (p1, p0)):
            ang = math.atan2(q[1] - p[1], q[0] - p[0])
            a = 7.0
            self.line([p, (p[0] + a * math.cos(ang - 0.45), p[1] + a * math.sin(ang - 0.45))], fill, width)
            self.line([p, (p[0] + a * math.cos(ang + 0.45), p[1] + a * math.sin(ang + 0.45))], fill, width)

    def down(self):
        return self.img.resize((W, H), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------- 坐标映射
def tx(t):
    return PLOT[0] + (t / T_MAX) * (PLOT[2] - PLOT[0])


def vy(v):
    y0, y1 = PLOT[1], PLOT[3]
    mid, half = (y0 + y1) / 2.0, (y1 - y0) / 2.0
    return mid - (v / 1.25) * half


def fx(f):
    return FX0 + (f / F_MAX_AXIS) * (FX1 - FX0)


def alias_info(f, fs):
    """返回 (k, 带符号的混叠频率, 绝对值)；采样后观测到的频率"""
    k = int(round(f / fs))
    fa = f - k * fs
    return k, fa, abs(fa)


# ---------------------------------------------------------------- 场景绘制
def draw_header(c, subtitle="原信号 5 Hz；采样率越低，你看到的频率越离谱。"):
    c.text(64, 30, "信号混叠演示 · Aliasing Demo", 24, INK, bold=True)
    c.text(64, 74, subtitle, 15, MUTED)


def draw_time_plot(c, fs):
    x0, y0, x1, y1 = PLOT
    c.rect(x0, y0, x1, y1, fill=(255, 255, 255), outline=BORDER, width=1)

    # 网格
    for t in np.arange(0, T_MAX + 1e-9, 0.2):
        c.line([(tx(t), y0), (tx(t), y1)], GRID, 1)
    for v in (-1.0, -0.5, 0.0, 0.5, 1.0):
        c.line([(x0, vy(v)), (x1, vy(v))], GRID, 1)
    # 零线 / 坐标轴
    c.line([(x0, vy(0)), (x1, vy(0))], (150, 158, 172), 1.4)
    c.line([(x0, y0), (x0, y1)], (150, 158, 172), 1.4)

    # 刻度
    for t in np.arange(0, T_MAX + 1e-9, 0.4):
        c.text(tx(t), y1 + 15, f"{t:.1f}", 11, MUTED, anchor="mm")
    c.text((x0 + x1) / 2.0, y1 + 40, "时间 t (s)", 12, MUTED, anchor="mm")
    for v, lab in ((-1.0, "-1"), (0.0, "0"), (1.0, "+1")):
        c.text(x0 - 10, vy(v), lab, 11, MUTED, anchor="rm")
    c.text(x0 + 6, y0 + 8, "幅度", 11, MUTED, anchor="la")

    # 连续信号
    t = np.linspace(0, T_MAX, 1600)
    c.line([(tx(tt), vy(math.sin(2 * math.pi * F * tt))) for tt in t], BLUE, 2.4)

    # 采样点 + 竖线
    n = np.arange(0, int(math.floor(fs * T_MAX - 1e-9)) + 1)
    ts = n / fs
    xs = np.sin(2 * math.pi * F * ts)
    for tt, vv in zip(ts, xs):
        c.line([(tx(tt), vy(0)), (tx(tt), vy(vv))], STEM, 1.2)
    for tt, vv in zip(ts, xs):
        c.dot(tx(tt), vy(vv), 4.0, RED)

    # 重建波形（混叠时才有意义）
    k, fa_signed, fa = alias_info(F, fs)
    aliasing = abs(fa - F) > 1e-6
    if aliasing:
        ta = np.linspace(0, T_MAX, 1600)
        pts = [(tx(tt), vy(math.sin(2 * math.pi * fa_signed * tt))) for tt in ta]
        c.dashed(pts, ORANGE, 2.2, chunk=6)
        c.text(x1 - 10, y0 + 10, f"橙色虚线 = 你看到的重建波形（{fa:.1f} Hz 假频率）",
               12, ORANGE, anchor="ra")
    else:
        c.text(x1 - 10, y0 + 10, "采样点忠实跟随原信号 √", 12, GREEN, anchor="ra")


def draw_freq_panel(c, fs):
    k, fa_signed, fa = alias_info(F, fs)
    aliasing = abs(fa - F) > 1e-6
    nyq = fs / 2.0

    c.text(FX0, FY - 96, "频率轴（Hz）——高于 fs/2 的频率会被折叠回来", 12, MUTED)

    # 混叠区阴影
    if nyq < F_MAX_AXIS:
        c.rect(fx(nyq), FY - 30, FX1, FY, fill=SHADE)
        c.text(FX1 - 6, FY - 26, "混叠区", 11, (190, 120, 120), anchor="ra")

    # 轴
    c.line([(FX0, FY), (FX1 + 6, FY)], INK, 1.4)
    for f in np.arange(0, F_MAX_AXIS + 1e-9, 2):
        c.line([(fx(f), FY), (fx(f), FY + 6)], INK, 1)
        c.text(fx(f), FY + 18, f"{f:.0f}", 10, MUTED, anchor="mm")

    # 奈奎斯特线
    c.vdash(fx(nyq), FY - 32, FY + 6, GREEN, 1.8)
    c.text(fx(nyq), FY - 38, f"fs/2={nyq:.1f}", 11, GREEN, anchor="mm")

    # 原信号线
    c.line([(fx(F), FY - 32), (fx(F), FY + 6)], BLUE, 2.2)
    c.text(fx(F), FY - 60, "f=5", 12, BLUE, anchor="mm", bold=True)

    # 折叠箭头 + 观测频率
    if aliasing:
        c.arrow((fx(F) - 3, FY - 22), (fx(fa) + 3, FY - 22), ORANGE, 1.4)
        c.line([(fx(fa), FY - 26), (fx(fa), FY + 6)], ORANGE, 2.2)

    # 状态
    if aliasing:
        c.text(FX1, FY + 40, "fs/2 < f  →  发生混叠", 14, RED, anchor="ra", bold=True)
    else:
        c.text(FX1, FY + 40, "fs/2 ≥ f  →  无混叠", 14, GREEN, anchor="ra", bold=True)


def draw_info_panel(c, fs):
    x0, y0, x1, y1 = INFO
    c.rect(x0, y0, x1, y1, fill=(255, 255, 255), outline=BORDER, width=1)

    k, fa_signed, fa = alias_info(F, fs)
    aliasing = abs(fa - F) > 1e-6
    nyq = fs / 2.0

    xx, yy = x0 + 14, y0 + 14
    c.text(xx, yy, "实时读数", 12, MUTED, bold=True)
    yy += 26
    c.text(xx, yy, f"原信号 f = {F:.1f} Hz", 14, INK)
    yy += 24
    c.text(xx, yy, f"采样率 fs = {fs:.1f} Hz", 16, INK, bold=True)
    yy += 24
    c.text(xx, yy, f"奈奎斯特 fs/2 = {nyq:.1f} Hz", 13, MUTED)
    yy += 26
    c.line([(xx, yy), (x1 - 14, yy)], BORDER, 1)
    yy += 12
    if aliasing:
        c.text(xx, yy, f"观测频率 = {fa:.1f} Hz", 16, ORANGE, bold=True)
        yy += 24
        c.text(xx, yy, f"≠ {F:.1f} Hz  →  混叠了！", 12, RED)
    else:
        c.text(xx, yy, f"观测频率 = {F:.1f} Hz √", 15, GREEN, bold=True)
        yy += 24
        c.text(xx, yy, "与真实频率一致", 12, MUTED)
    yy += 28
    c.line([(xx, yy), (x1 - 14, yy)], BORDER, 1)
    yy += 10
    c.text(xx, yy, "alias = |f − k·fs|", 11, MUTED)
    yy += 16
    c.text(xx, yy, f"k = round(f/fs) = {k}", 11, MUTED)


def draw_note(c, fs):
    """在教学时刻给出提示（放在副标题下方，不遮挡波形）"""
    k, fa_signed, fa = alias_info(F, fs)
    aliasing = abs(fa - F) > 1e-6
    if not aliasing:
        return
    if abs(fs - 8.0) < 0.35:
        msg = f"· 看：fs={fs:.1f} Hz 时，采样点全都落在这条 {fa:.1f} Hz 的“假正弦”上"
    elif abs(fs - 6.0) < 0.35:
        msg = f"· 采样率再低：fs={fs:.1f} Hz，5 Hz 被折叠成 {fa:.1f} Hz"
    else:
        msg = f"· 注意：fs/2={fs / 2.0:.1f} Hz < 5 Hz，观测到 {fa:.1f} Hz"
    c.text(64, 100, msg, 12, (176, 92, 16), bold=True)


def draw_scene(fs):
    c = Canvas()
    draw_header(c)
    draw_time_plot(c, fs)
    draw_freq_panel(c, fs)
    draw_info_panel(c, fs)
    draw_note(c, fs)

    # 底部公式提示
    c.text(64, H - 22, "奈奎斯特采样定理：fs/2 ≥ f_max 时才能无失真还原；fs/2 < f_max 时高频成分折叠（混叠）。",
           11, MUTED)
    return c.down()


# ---------------------------------------------------------------- 片头 / 片尾
def draw_title():
    c = Canvas()
    for i, col in enumerate([(210, 224, 250), (235, 226, 250)]):
        t = np.linspace(0, T_MAX * 1.4, 1200)
        pts = [(tx(tt / 1.4 * T_MAX), 520 + 40 * math.sin(2 * math.pi * (F + i) * tt + i))
               for tt in t]
        c.dashed(pts, col, 2.0, chunk=8)

    c.text(W / 2, 190, "信号混叠演示", 42, INK, bold=True, anchor="mm")
    c.text(W / 2, 240, "Aliasing Demo", 18, MUTED, anchor="mm")
    c.text(W / 2, 320, "一个 5 Hz 的正弦波，采样率从 20 Hz 一路降到 6 Hz", 17, INK, anchor="mm")
    c.text(W / 2, 352, "你会亲眼看到：采样后“看起来的频率”如何被折叠成别的数", 14, MUTED, anchor="mm")
    c.text(W / 2, 636, "学习动画 · N0.1 采样定理 · SDR 数字接收机计划", 12, MUTED, anchor="mm")
    return c.down()


def draw_outro():
    c = Canvas()
    c.text(W / 2, 130, "结论", 32, INK, bold=True, anchor="mm")

    yy = 215
    c.text(120, yy, "①  fs/2 ≥ f_max", 20, GREEN, bold=True)
    c.text(120, yy + 30, "采样没有混叠，原始信号可以完全还原。", 14, INK)
    yy += 90
    c.text(120, yy, "②  fs/2 < f_max", 20, RED, bold=True)
    c.text(120, yy + 30, "高于 fs/2 的频率会被折叠成 |f − k·fs|，这就是混叠。", 14, INK)
    yy += 90
    c.text(120, yy, "③  工程对策", 20, INK, bold=True)
    c.text(120, yy + 30, "采样前加抗混叠低通滤波，或者提高采样率 fs。", 14, INK)

    c.rect(120, yy + 80, W - 120, yy + 140, fill=(240, 246, 255), outline=BORDER, width=1)
    c.text(140, yy + 92, "对应动手实验：aliasing.py（阶段 0 · N0.1）", 13, BLUE)
    c.text(140, yy + 112, "自己用 numpy 复现一遍，比看 10 遍视频都管用。", 13, MUTED)
    return c.down()


# ---------------------------------------------------------------- 时间线
FPS = 12


def smooth(u):
    return u * u * (3 - 2 * u)


def build_timeline():
    """返回 [(mode, fs, 时长s)]；mode ∈ title / scene / outro"""
    seg = [("title", None, 1.8),
           ("scene", 20.0, 1.0),
           ("sweep", (20.0, 12.0), 1.4),
           ("scene", 12.0, 0.8),
           ("sweep", (12.0, 10.5), 0.8),
           ("scene", 10.5, 1.0),
           ("sweep", (10.5, 8.0), 1.2),
           ("scene", 8.0, 2.0),
           ("sweep", (8.0, 6.0), 1.2),
           ("scene", 6.0, 1.4),
           ("outro", None, 2.4)]
    return seg


def main():
    frames = []
    for mode, fs, dur in build_timeline():
        n = max(1, int(round(dur * FPS)))
        for i in range(n):
            if mode == "title":
                frames.append(draw_title())
            elif mode == "outro":
                frames.append(draw_outro())
            elif mode == "scene":
                frames.append(draw_scene(fs))
            else:  # sweep
                u = smooth(i / max(1, n - 1))
                f = fs[0] + (fs[1] - fs[0]) * u
                frames.append(draw_scene(f))

    gif_path = os.path.join(OUT_DIR, "W01-aliasing-demo.gif")
    png_path = os.path.join(OUT_DIR, "W01-aliasing-demo.png")

    print(f"frames = {len(frames)}")
    # 海报帧：fs = 8 Hz 的混叠瞬间
    frames[0] if False else None
    draw_scene(8.0).save(png_path)
    print("saved", png_path)

    frames[0].save(gif_path,
                   save_all=True,
                   append_images=frames[1:],
                   duration=int(round(1000.0 / FPS)),
                   loop=0,
                   optimize=True,
                   disposal=2)
    size_mb = os.path.getsize(gif_path) / 1024 / 1024
    print(f"saved {gif_path}  ({size_mb:.2f} MB, {W}x{H}, {FPS} fps, {len(frames)} frames)")


if __name__ == "__main__":
    main()

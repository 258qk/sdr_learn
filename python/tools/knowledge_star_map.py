# -*- coding: utf-8 -*-
"""
知识星空生成器：把 docs/知识网.md 变成一张可交互的星空知识图。

- 数据源：sdr_receiver/docs/知识网.md（唯一真相）
- 输出：sdr_receiver/assets/knowledge-star-map.html（单文件、无外部依赖、双击即看）
- 关联强度：下方 EDGES 列表手动维护（线越亮越粗 = 关联越强）
- 用法：python knowledge_star_map.py
"""

import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # sdr_receiver/（本文件在 python/tools/ 下）
MD_PATH = os.path.join(BASE, "docs", "知识网.md")
OUT_PATH = os.path.join(BASE, "assets", "knowledge-star-map.html")
GENERATED = "2026-11-21"

STATUS = {"🟢": "mastered", "🟡": "learning", "⬜": "unknown", "🔁": "review"}
STATUS_LABEL = {"mastered": "掌握", "learning": "在学", "unknown": "未学", "review": "复习"}

# 术语之间的人工关联强度（0~1）。越亮越粗 = 越强；想改就改这里，重新生成即可。
EDGES = [
    ("采样率 fs / 采样间隔 Ts", "采样定理 / 奈奎斯特频率 fs/2", 0.95),
    ("采样定理 / 奈奎斯特频率 fs/2", "混叠", 0.95),
    ("混叠", "抗混叠滤波器", 0.85),
    ("混叠", "时域 / 频域", 0.70),
    ("卷积", "LTI / 冲激响应", 0.90),
    ("卷积", "频率响应 / FIR / IIR", 0.70),
    ("傅里叶级数 / DTFT / DFT", "时域 / 频域", 0.90),
    ("傅里叶级数 / DTFT / DFT", "频谱分辨率 Δf = fs/N", 0.85),
    ("频谱分辨率 Δf = fs/N", "频谱泄漏 / 窗函数", 0.90),
    ("傅里叶级数 / DTFT / DFT", "np.fft / 加窗", 0.80),
    ("采样定理 / 奈奎斯特频率 fs/2", "ADC / DAC / MSPS", 0.70),
    ("调制 / 解调", "复基带 / I-Q", 0.90),
    ("复基带 / I-Q", "FSK / GFSK / GMSK / CPM", 0.90),
    ("复基带 / I-Q", "鉴频器（相位差分）", 0.85),
    ("FSK / GFSK / GMSK / CPM", "调制指数 h / BT 乘积", 0.85),
    ("鉴频器（相位差分）", "符号定时恢复 / 位同步", 0.80),
    ("符号定时恢复 / 位同步", "帧同步 / 前导码 / 相关器", 0.80),
    ("帧同步 / 前导码 / 相关器", "CRC / 白化 LFSR", 0.75),
    ("匹配滤波 / 最佳接收", "误码率 BER / 眼图", 0.80),
    ("鉴频器（相位差分）", "匹配滤波 / 最佳接收", 0.70),
    ("载波频偏 / 相位噪声", "符号定时恢复 / 位同步", 0.70),
    ("AGC / I-Q 失衡", "复基带 / I-Q", 0.70),
    ("DDC 数字下变频 / CIC / 抽取", "下变频 / 中频 / 本振 / 混频 / LNA", 0.85),
    ("DDC 数字下变频 / CIC / 抽取", "复基带 / I-Q", 0.80),
    ("SDR 软件无线电", "PlutoSDR / HackRF", 0.90),
    ("PlutoSDR / HackRF", "ADC / DAC / MSPS", 0.80),
    ("ADC / DAC / MSPS", "下变频 / 中频 / 本振 / 混频 / LNA", 0.70),
    ("2.4GHz ISM / nRF24L01+", "FSK / GFSK / GMSK / CPM", 0.85),
    ("2.4GHz ISM / nRF24L01+", "帧同步 / 前导码 / 相关器", 0.70),
    ("BLE 广播 / 跳频 / AES-CCM", "2.4GHz ISM / nRF24L01+", 0.75),
    ("计数器 / 分频器", "位宽 / 截断", 0.80),
    ("模块 / 端口 / 实例化 / 层次化引用", "testbench / DUT / 自动检查 / 故障注入", 0.85),
    ("阻塞 = / 非阻塞 <=", "组合逻辑 / 时序逻辑", 0.85),
    ("阻塞 = / 非阻塞 <=", "计数器 / 分频器", 0.80),
    ("状态机（三段式）", "组合逻辑 / 时序逻辑", 0.80),
    ("状态机（三段式）", "帧同步 / 前导码 / 相关器", 0.70),
    ("仿真 / 综合 / 实现 / 上板", "xvlog / xelab / xsim 命令行", 0.85),
    ("时序约束 / Fmax / 建立保持时间", "CDC 跨时钟域 / 异步 FIFO", 0.80),
    ("CDC 跨时钟域 / 异步 FIFO", "FIFO / 双缓冲", 0.80),
    ("FIFO / 双缓冲", "DDC 数字下变频 / CIC / 抽取", 0.70),
    ("FPGA / 逻辑单元 / DSP48 / BRAM", "仿真 / 综合 / 实现 / 上板", 0.70),
    ("numpy / matplotlib", "np.fft / 加窗", 0.85),
    ("定点建模 / 位宽预算", "量化误差 / 定点 Q 格式", 0.90),
    ("定点建模 / 位宽预算", "golden model（金标准模型）", 0.80),
    ("golden model（金标准模型）", "误码率 BER / 眼图", 0.65),
    ("ACX720 开发板", "板载 LED / 按键 / 数码管", 0.90),
    ("ACX720 开发板", "下载器 / 串口 / 杜邦线", 0.85),
    ("ACM2108 模块", "ADC / DAC / MSPS", 0.80),
    ("ACM2108 模块", "板载 LED / 按键 / 数码管", 0.60),
    ("节点 / 验收 / 检查点", "问题库 / 知识库 / 里程碑", 0.70),
    ("问题库 / 知识库 / 里程碑", "竞赛 / 考研 / 项目的取舍", 0.50),
    ("Vivado 工程 / xdc 约束", "仿真 / 综合 / 实现 / 上板", 0.80),
    ("Vivado 工程 / xdc 约束", "xvlog / xelab / xsim 命令行", 0.75),
    ("Zynq / MicroBlaze / AD9361", "SDR 软件无线电", 0.70),
    ("Zynq / MicroBlaze / AD9361", "PlutoSDR / HackRF", 0.75),
    ("DDR3 / HDMI / 以太网", "ACX720 开发板", 0.70),
    ("UART / SPI / I2C", "板载 LED / 按键 / 数码管", 0.50),
    ("UART / SPI / I2C", "帧同步 / 前导码 / 相关器", 0.55),
    ("dBm / SNR", "误码率 BER / 眼图", 0.70),
    ("随机噪声 / 功率谱密度", "匹配滤波 / 最佳接收", 0.70),
    ("随机噪声 / 功率谱密度", "频谱泄漏 / 窗函数", 0.60),
]

# 当前学习的重点（会显示脉冲光环）。改这里即可。
FOCUS_NAMES = [
    "卷积",
    "LTI / 冲激响应",
    "傅里叶级数 / DTFT / DFT",
    "频谱分辨率 Δf = fs/N",
    "频谱泄漏 / 窗函数",
    "状态机（三段式）",
    "复基带 / I-Q",
    "FSK / GFSK / GMSK / CPM",
    "ADC / DAC / MSPS",
]


def parse_knowledge_map():
    """解析知识网.md，返回节点列表（只取分类表，跳过本周新词/图例/Top5/快照）。"""
    with open(MD_PATH, encoding="utf-8") as f:
        text = f.read()

    nodes, seen = [], set()
    cat = None
    skip_words = ("本周新遇到", "状态图例", "Top", "知识水平")

    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith("## "):
            title = s[3:].strip()
            m = re.match(r"^[一二三四五六七八九十]+、\s*(.*)$", title)
            cat = m.group(1).strip() if m else None
            continue
        if cat is None or any(w in cat for w in skip_words):
            continue
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 4:
            continue
        term, status = cells[0], cells[1]
        term = term.replace("`", "")  # 去掉 markdown 反引号，避免名字匹配不上
        if status not in STATUS:
            continue
        if term in ("术语", "日期") or not term or term in seen:
            continue
        if set(term) <= set("-: "):
            continue
        seen.add(term)
        nodes.append({
            "name": term,
            "cat": cat,
            "status": STATUS[status],
            "oneliner": cells[2],
            "source": cells[3],
            "card": cells[4] if len(cells) > 4 else "",
        })
    return nodes


def build_data(nodes):
    names = {n["name"] for n in nodes}
    edges, missing = [], []
    for a, b, w in EDGES:
        a, b = a.replace("`", ""), b.replace("`", "")
        if a in names and b in names:
            edges.append({"a": a, "b": b, "w": w})
        else:
            missing.append((a, b))
    focus = [n for n in FOCUS_NAMES if n in names]
    counts = {"mastered": 0, "learning": 0, "unknown": 0, "review": 0}
    for n in nodes:
        counts[n["status"]] += 1
    return {
        "nodes": nodes,
        "edges": edges,
        "focus": focus,
        "counts": counts,
        "generated": GENERATED,
    }, missing


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>知识星空 · Knowledge Constellation</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: #04050c; }
  body { font-family: "Microsoft YaHei", "PingFang SC", system-ui, sans-serif; color: #dfe7f5; }
  #sky { position: fixed; inset: 0; width: 100%; height: 100%; display: block; }

  #title { position: fixed; left: 28px; top: 22px; pointer-events: none; }
  #title h1 { font-size: 20px; font-weight: 600; letter-spacing: 2px;
              color: #eaf3ff; text-shadow: 0 0 18px rgba(120,180,255,.55); }
  #title .sub { margin-top: 6px; font-size: 12px; color: #8fa3c8; letter-spacing: 1px; }

  #controls { position: fixed; left: 28px; top: 92px; display: flex; gap: 8px; flex-wrap: wrap; }
  #controls button { font-family: inherit; font-size: 12px; color: #c9d6ee; cursor: pointer;
    background: rgba(20, 30, 55, .55); border: 1px solid rgba(110, 150, 220, .35);
    padding: 6px 12px; border-radius: 999px; backdrop-filter: blur(6px); transition: all .18s; }
  #controls button:hover { border-color: rgba(150, 200, 255, .8); color: #fff; }
  #controls button.active { background: rgba(90, 140, 230, .38); border-color: rgba(160, 210, 255, .95);
    color: #fff; box-shadow: 0 0 14px rgba(90, 150, 255, .45); }

  #card { position: fixed; left: 28px; bottom: 28px; width: 320px; min-height: 96px;
    background: rgba(10, 16, 32, .72); border: 1px solid rgba(110, 150, 220, .28);
    border-radius: 14px; padding: 16px 18px; backdrop-filter: blur(10px);
    box-shadow: 0 8px 40px rgba(0, 0, 0, .55); }
  #card .name { font-size: 16px; font-weight: 600; color: #f2f8ff; margin-bottom: 6px; }
  #card .chip { display: inline-block; font-size: 11px; padding: 2px 9px; border-radius: 999px;
    margin-left: 8px; vertical-align: 2px; }
  #card .row { font-size: 12px; color: #a9b8d6; margin-top: 7px; line-height: 1.6; }
  #card .row b { color: #cfe1ff; font-weight: 500; }
  #card .empty { font-size: 12px; color: #7d8cab; line-height: 1.7; }

  #legend { position: fixed; right: 28px; bottom: 28px; text-align: right; pointer-events: none; }
  #legend .line { font-size: 12px; color: #9fb0cf; margin-top: 6px; letter-spacing: .4px; }
  #legend .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%;
    margin: 0 6px 0 10px; vertical-align: 1px; }
  #legend .strong { color: #cfe0ff; }

  #hint { position: fixed; left: 50%; bottom: 14px; transform: translateX(-50%);
    font-size: 11px; color: #61708f; letter-spacing: 1px; pointer-events: none; }
</style>
</head>
<body>
<canvas id="sky"></canvas>

<div id="title">
  <h1>知识星空 · KNOWLEDGE CONSTELLATION</h1>
  <div class="sub">SDR GFSK 接收机学习计划 · 节点 1/29 · 生成于 __GENERATED__</div>
</div>

<div id="controls">
  <button data-f="all" class="active">全部</button>
  <button data-f="mastered">🟢 掌握</button>
  <button data-f="learning">🟡 在学</button>
  <button data-f="unknown">⬜ 未学</button>
  <button id="btn-labels">显示标签</button>
</div>

<div id="card"><div class="empty">把鼠标移到光点上查看术语。<br>点击光点：高亮它的关联连线。</div></div>

<div id="legend">
  <div class="line strong">知识 = 光点 · 关联 = 星线</div>
  <div class="line"><span class="dot" style="background:#8ff5ff;box-shadow:0 0 8px #8ff5ff"></span>掌握
    <span class="dot" style="background:#ffd27d;box-shadow:0 0 8px #ffd27d"></span>在学
    <span class="dot" style="background:#7f8fb3"></span>未学
    <span class="dot" style="background:#ff8a8a"></span>复习</div>
  <div class="line">线越亮越粗 = 关联越强</div>
</div>

<div id="hint">移动查看 · 点击高亮关联 · 按钮筛选状态</div>

<script>
const DATA = __DATA__;

const canvas = document.getElementById('sky');
const ctx = canvas.getContext('2d');
const cardEl = document.getElementById('card');
let W = 0, H = 0, DPR = 1;

const STATUS_COLOR = {
  mastered: [143, 245, 255],
  learning: [255, 210, 125],
  unknown:  [127, 143, 179],
  review:   [255, 138, 138],
};
const STATUS_LABEL = { mastered: '掌握', learning: '在学', unknown: '未学', review: '复习' };
const STATUS_BG = {
  mastered: 'rgba(60,190,220,.22)',
  learning: 'rgba(220,160,60,.22)',
  unknown:  'rgba(110,125,160,.18)',
  review:   'rgba(220,90,90,.22)',
};

const nodes = DATA.nodes.map(n => ({ ...n, x: 0, y: 0, ph: Math.random() * 6.283, r: 0 }));
const byName = {};
nodes.forEach(n => byName[n.name] = n);
const edges = DATA.edges.map(e => ({ ...e, A: byName[e.a], B: byName[e.b] })).filter(e => e.A && e.B);
const focusSet = new Set(DATA.focus);

let stars = [];
let nebulas = [];
let catLabels = {};
let t = 0;
let hover = null, selected = null, filter = 'all', showLabels = false;

function radiusOf(n) { return n.status === 'mastered' ? 4.6 : n.status === 'learning' ? 3.6 : 2.6; }

function resize() {
  DPR = Math.min(2, window.devicePixelRatio || 1);
  W = window.innerWidth; H = window.innerHeight;
  canvas.width = W * DPR; canvas.height = H * DPR;
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  layout();
  initSky();
}

function initSky() {
  stars = [];
  const n = Math.round((W * H) / 2800);
  for (let i = 0; i < n; i++) {
    stars.push({
      x: Math.random() * W, y: Math.random() * H,
      r: Math.random() * 1.25 + 0.25,
      ph: Math.random() * 6.283, sp: 0.25 + Math.random() * 1.1,
    });
  }
  nebulas = [
    { x: W * 0.22, y: H * 0.18, r: Math.max(W, H) * 0.42, c: [50, 80, 180, 0.10] },
    { x: W * 0.82, y: H * 0.24, r: Math.max(W, H) * 0.38, c: [120, 60, 170, 0.085] },
    { x: W * 0.55, y: H * 0.92, r: Math.max(W, H) * 0.45, c: [20, 110, 130, 0.07] },
  ];
}

function layout() {
  const cats = [...new Set(nodes.map(n => n.cat))];
  const cx = W * 0.5, cy = H * 0.5, R = Math.min(W, H) * 0.34;
  catLabels = {};
  cats.forEach((c, i) => {
    const ang = -Math.PI / 2 + i * 2 * Math.PI / cats.length;
    const gx = cx + Math.cos(ang) * R, gy = cy + Math.sin(ang) * R;
    const group = nodes.filter(n => n.cat === c);
    const gr = 30 + Math.sqrt(group.length) * 14;
    group.forEach((n, j) => {
      const k = j + 0.6;
      const r = gr * Math.sqrt(k / group.length);
      const a = k * 2.399963;   // 黄金角螺旋
      n.x = gx + Math.cos(a) * r;
      n.y = gy + Math.sin(a) * r;
    });
    catLabels[c] = { x: gx + Math.cos(ang) * (gr + 30), y: gy + Math.sin(ang) * (gr + 30), text: c };
  });

  // 简单排斥，避免光点重叠
  for (let it = 0; it < 50; it++) {
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const A = nodes[i], B = nodes[j];
        let dx = B.x - A.x, dy = B.y - A.y;
        const d2 = dx * dx + dy * dy, min = 44;
        if (d2 > 0.01 && d2 < min * min) {
          const d = Math.sqrt(d2), push = (min - d) / d * 0.5;
          A.x -= dx * push; A.y -= dy * push;
          B.x += dx * push; B.y += dy * push;
        }
      }
    }
  }
  nodes.forEach(n => {
    n.r = radiusOf(n);
    n.x = Math.max(60, Math.min(W - 60, n.x));
    n.y = Math.max(96, Math.min(H - 64, n.y));
  });
}

function visible(n) {
  if (filter !== 'all' && n.status !== filter) return false;
  if (selected) return n === selected || isNeighbor(n);
  return true;
}
function isNeighbor(n) {
  return edges.some(e => (e.A === selected && e.B === n) || (e.B === selected && e.A === n));
}

function draw() {
  t += 0.016;

  // 深空背景
  const g = ctx.createRadialGradient(W * 0.5, H * 0.46, 0, W * 0.5, H * 0.46, Math.max(W, H) * 0.78);
  g.addColorStop(0, '#0b1226');
  g.addColorStop(0.55, '#070a17');
  g.addColorStop(1, '#04050c');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);

  // 星云
  nebulas.forEach(nb => {
    const ng = ctx.createRadialGradient(nb.x, nb.y, 0, nb.x, nb.y, nb.r);
    ng.addColorStop(0, `rgba(${nb.c[0]},${nb.c[1]},${nb.c[2]},${nb.c[3]})`);
    ng.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = ng;
    ctx.fillRect(0, 0, W, H);
  });

  // 星星闪烁
  for (const s of stars) {
    const a = 0.25 + 0.55 * Math.abs(Math.sin(t * s.sp + s.ph));
    ctx.fillStyle = `rgba(200,220,255,${a})`;
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.r, 0, 6.283);
    ctx.fill();
  }

  // 关联星线
  for (const e of edges) {
    const nA = e.A, nB = e.B;
    let alpha = 0.10 + 0.80 * e.w;
    let width = 0.5 + 2.1 * e.w;
    const visA = visible(nA), visB = visible(nB);
    if (!visA || !visB) alpha *= 0.10;
    if (selected && !((nA === selected || nB === selected))) alpha *= 0.10;
    const bothKnown = nA.status !== 'unknown' && nB.status !== 'unknown';
    const col = bothKnown ? '150,225,255' : '120,160,230';
    if (e.w > 0.8 && visA && visB && (!selected || nA === selected || nB === selected)) {
      ctx.strokeStyle = `rgba(${col},${alpha * 0.25})`;
      ctx.lineWidth = width * 3.2;
      ctx.beginPath(); ctx.moveTo(nA.x, nA.y); ctx.lineTo(nB.x, nB.y); ctx.stroke();
    }
    ctx.strokeStyle = `rgba(${col},${alpha})`;
    ctx.lineWidth = width;
    ctx.beginPath(); ctx.moveTo(nA.x, nA.y); ctx.lineTo(nB.x, nB.y); ctx.stroke();
  }

  // 分类标签
  ctx.font = '11px "Microsoft YaHei", sans-serif';
  ctx.textAlign = 'center';
  for (const k in catLabels) {
    const L = catLabels[k];
    ctx.fillStyle = 'rgba(130,155,205,.45)';
    ctx.fillText(L.text, L.x, L.y);
  }

  // 光点
  for (const n of nodes) {
    const vis = visible(n);
    const baseA = vis ? 1 : 0.14;
    const col = STATUS_COLOR[n.status];
    const isFocus = focusSet.has(n.name);
    const isHover = hover === n;

    // 光晕
    const glowR = n.r * (n.status === 'mastered' ? 7 : n.status === 'learning' ? 5 : 3.4);
    const gg = ctx.createRadialGradient(n.x, n.y, 0, n.x, n.y, glowR);
    gg.addColorStop(0, `rgba(${col[0]},${col[1]},${col[2]},${0.55 * baseA})`);
    gg.addColorStop(0.45, `rgba(${col[0]},${col[1]},${col[2]},${0.16 * baseA})`);
    gg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = gg;
    ctx.beginPath(); ctx.arc(n.x, n.y, glowR, 0, 6.283); ctx.fill();

    // 脉冲重点环
    if (isFocus && vis) {
      const pr = n.r + 8 + 3.5 * (0.5 + 0.5 * Math.sin(t * 2.2 + n.ph));
      ctx.strokeStyle = `rgba(255,196,110,${0.30 + 0.30 * (0.5 + 0.5 * Math.sin(t * 2.2 + n.ph))})`;
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.arc(n.x, n.y, pr, 0, 6.283); ctx.stroke();
    }

    // 核心
    const rr = n.r * (isHover ? 1.55 : 1);
    ctx.fillStyle = `rgba(${Math.min(255, col[0] + 60)},${Math.min(255, col[1] + 60)},${Math.min(255, col[2] + 60)},${baseA})`;
    ctx.beginPath(); ctx.arc(n.x, n.y, rr, 0, 6.283); ctx.fill();
    if (isHover || selected === n) {
      ctx.strokeStyle = `rgba(230,245,255,${0.9 * baseA})`;
      ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.arc(n.x, n.y, rr + 3, 0, 6.283); ctx.stroke();
    }

    // 标签
    if ((showLabels || isHover || selected === n) && vis) {
      ctx.textAlign = 'left';
      ctx.font = (isHover ? '12px' : '11px') + ' "Microsoft YaHei", sans-serif';
      ctx.fillStyle = `rgba(${col[0]},${col[1]},${col[2]},${isHover ? 0.95 : 0.7})`;
      ctx.fillText(n.name, n.x + rr + 7, n.y + 4);
    }
  }

  requestAnimationFrame(draw);
}

function findNode(mx, my) {
  let best = null, bestD = 22;
  for (const n of nodes) {
    if (!visible(n)) continue;
    const d = Math.hypot(n.x - mx, n.y - my);
    if (d < bestD) { bestD = d; best = n; }
  }
  return best;
}

function showCard(n) {
  if (!n) {
    cardEl.innerHTML = '<div class="empty">把鼠标移到光点上查看术语。<br>点击光点：高亮它的关联连线。</div>';
    return;
  }
  const col = STATUS_COLOR[n.status];
  cardEl.innerHTML = `
    <div class="name">${n.name}
      <span class="chip" style="color:rgb(${col});background:${STATUS_BG[n.status]}">${STATUS_LABEL[n.status]}</span>
    </div>
    <div class="row">${n.oneliner ? '<b>一句话：</b>' + n.oneliner : '<b>一句话：</b>（等你来补）'}</div>
    <div class="row"><b>出现于：</b>${n.source || '—'}</div>
    <div class="row"><b>知识卡：</b>${n.card ? 'docs/kb/' + n.card : '—'}</div>
  `;
}

canvas.addEventListener('mousemove', ev => {
  const n = findNode(ev.clientX, ev.clientY);
  if (n !== hover) {
    hover = n;
    canvas.style.cursor = n ? 'pointer' : 'default';
    if (!selected) showCard(n);
  }
});
canvas.addEventListener('click', ev => {
  const n = findNode(ev.clientX, ev.clientY);
  selected = (n && n !== selected) ? n : null;
  showCard(selected || hover);
});

document.querySelectorAll('#controls button[data-f]').forEach(b => {
  b.addEventListener('click', () => {
    filter = b.dataset.f;
    document.querySelectorAll('#controls button[data-f]').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    selected = null;
    showCard(null);
  });
});
document.getElementById('btn-labels').addEventListener('click', ev => {
  showLabels = !showLabels;
  ev.target.classList.toggle('active', showLabels);
});

window.addEventListener('resize', resize);
resize();
requestAnimationFrame(draw);
</script>
</body>
</html>
"""


def main():
    nodes = parse_knowledge_map()
    if not nodes:
        raise SystemExit("没有解析到任何术语，请检查知识网.md 的表格格式")
    data, missing = build_data(nodes)
    html = HTML_TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False, indent=1))
    html = html.replace("__GENERATED__", GENERATED)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    print("节点:", len(nodes))
    print("连线:", len(data["edges"]))
    print("重点:", len(data["focus"]))
    print("状态分布:", data["counts"])
    if missing:
        print("[WARN] 未匹配到的连线端点（请修正 EDGES 里的名字）:")
        for a, b in missing:
            print("   -", a, "||", b)
    print("已生成:", OUT_PATH)


if __name__ == "__main__":
    main()

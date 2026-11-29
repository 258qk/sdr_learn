# SDR GFSK 接收机 · 学习记录

> 长期学习档案。**计划**在 [SDR-GFSK接收机学习计划.md](../SDR-GFSK接收机学习计划.md)，这里记录**过程**。
>
> 记录三原则：**低摩擦（每天 ≤10 分钟）、分三层（流水 → 提炼 → 资产）、可检索（编号 + 关键词）**。

---

## 目录结构

```
sdr_receiver/
├── README.md            # 本文件：入口 + 进度看板 + 记录规则
├── docs/
│   ├── log/             # 月度日志（每天一节，流水）
│   ├── weekly.md        # 周复盘（累积，每周一节）
│   ├── nodes/           # 节点笔记（每个节点一篇，提炼）
│   ├── kb/              # 知识库（按主题，用自己的话）
│   ├── 知识网.md        # 知识水平与术语地图（状态：未学/在学/掌握）
│   ├── problems.md      # 问题库（P001 起，现象→原因→解决→预防）
│   ├── milestones.md    # 里程碑墙（证据：截图/数据/代码路径）
│   └── templates/       # 四种模板
├── python/
│   ├── Nx.y/            # 每个节点自己的脚本（N0.1 = aliasing.py）
│   └── tools/           # 跨节点工具（星图 / 动画生成器）
├── verilog/
│   ├── Nx.y/            # 每个节点的 RTL + TB（N0.1 = divider）
│   │   └── sim/         # 仿真产物（已 gitignore）
│   └── tools/           # run_xsim.ps1 一键仿真
└── assets/
    ├── figures/         # 截图、波形、频谱图
    └── knowledge-star-map.html   # 知识星空（由知识网.md 生成）
```

## 记录节奏

| 频率 | 写什么 | 写在哪 | 耗时 |
|---|---|---|---|
| 每天 | 目标 / 完成 / 卡点 / 下一步 | `docs/log/当月.md` 追加一节 | 5–10 min |
| 每周日 | 可演示物 / 3 个概念 / 问题 / 调整，并更新 `知识网.md` 状态 | `docs/weekly.md` 追加一节 | 10–15 min |
| 每节点结束 | 理解 / 公式 / 数据 / 难点 / 验收 | `docs/nodes/Nx.y.md` | 30 min |
| 随时 | 卡住超过 15 分钟的问题 | `docs/problems.md` 编号 | 2 min |
| 随时 | 遇到不懂的术语（30 秒记一行） | `docs/知识网.md` | 0.5 min |
| 里程碑达成 | 一句话 + 证据链接 | `docs/milestones.md` | 5 min |

**三条铁律**

1. **不抄书**：知识库只写"用自己的话 + 为什么 + 怎么用"。
2. **现象即证据**：卡点必须写可复现的现象，能贴报错/图片路径就贴。
3. **先完成再完美**：坏周也写"完成 20%"，**不断更**比写得好重要得多。

---

## 进度看板（共 29 个节点）

### 阶段 0 · 并轨打底（W1–W6）

- [x] N0.1（W1）卷积/LTI/冲激响应 · numpy 基础 · Verilog 计数器分频 —— 2026-11-21 完成（上板等板、fs=20 对照延期）
- [ ] N0.2（W2）傅里叶/DFT/窗函数 · Verilog 状态机 —— Python ✅（2 图存档）、消抖 ✅（仿真 PASS）、序列检测器 ⬜
- [ ] N0.3（W3）FIR/频率响应 · UART 发送
- [ ] N0.4（W4）采样/量化 · UART 接收
- [ ] N0.5（W5）nRF24 帧格式 · FIFO/显示
- [ ] N0.6（W6）整合 + 阶段 0 验收（C0）

### 阶段 1 · 数字通信与 PC 原型（W7–W15）

- [ ] N1.1（W7）GFSK 调制器
- [ ] N1.2（W8）信道仿真 + 最简鉴频解调（C1）
- [ ] N1.3（W9–W10）符号定时恢复
- [ ] N1.4（W11–W12）帧同步 + CRC + 白化
- [ ] N1.5（W13–W14）频偏补偿 + 鲁棒性 + BER
- [ ] N1.6（W15）收尾 + SDR 选型（C2）

### 阶段 2 · SDR 实测（W16–W22）

- [ ] N2.1（W16）SDR 参数 · IQ 文件
- [ ] N2.2（W17）发端程序 + 信号捕获
- [ ] N2.3（W18–W19）真实信号解包（C3）
- [ ] N2.4（W20–W21）鲁棒性实验
- [ ] N2.5（W22）实时化架构设计（C4）

### 阶段 3 · FPGA 定点化与实现（W23–W35）

- [ ] N3.1（W23–W24）定点建模 + 位宽/增益预算
- [ ] N3.2（W25–W26）定点验证 + golden model
- [ ] N3.3（W27–W28）NCO/混频/CIC/FIR
- [ ] N3.4（W29–W30）鉴频器 + 匹配滤波
- [ ] N3.5（W31–W32）位同步/相关/CRC 硬件化
- [ ] N3.6（W33–W34）全链路集成 + 时序收敛
- [ ] N3.7（W35）阶段 3 验收（C5）

### 阶段 4 · 实时集成（W36–W45）

- [ ] N4.1（W36–W37）数据通路与硬件方案
- [ ] N4.2（W38–W39）实时数据流接入
- [ ] N4.3（W40–W41）实时解包 + ILA 调试
- [ ] N4.4（W42–W43）稳定性与丢包率
- [ ] N4.5（W44–W45）显示/演示/报告（C6）

> 每完成一个节点：在计划文件 §14 的检查点表里填日期，并把该节点从看板勾掉。

---

## 命名规范

| 内容 | 规范 | 例 |
|---|---|---|
| 日志 | `docs/log/YYYY-MM.md` | `docs/log/2026-11.md` |
| 周复盘 | `docs/weekly.md` 内 `## W1（11-17～11-23）` | — |
| 节点笔记 | `docs/nodes/Nx.y.md` | `docs/nodes/N0.1.md` |
| 知识库 | `docs/kb/主题.md`（小写英文、连字符） | `kb/aliasing.md` |
| 图片 | `assets/figures/Wxx-说明.png` | `W01-aliasing-fs8.png` |
| 问题编号 | P001 起连续编号 | `P001` |
| Git 提交 | `Nx.y: 一句话` | `N0.1: 混叠实验 + 分频器仿真` |

## 工具建议

- **主力**：VS Code（打开 `sdr_receiver/`）+ Git（每天一次 commit，`git log` 就是你的坚持记录）。
- **可选**：Obsidian 把 `docs/` 当 vault，可以做双链和知识图谱；文件仍是 Markdown，随时可退出。
- **不推荐**：一上来用 Notion/OneNote——和代码分离、迁移成本高、编辑摩擦大。
- 截图用 `Win + Shift + S`，图统一放 `assets/figures/`。
- **知识星空**：每次更新 `docs/知识网.md` 后，运行 `python python/tools/knowledge_star_map.py`，再用浏览器打开 `assets/knowledge-star-map.html`（关联强度在脚本 `EDGES` 里调）。
- **一键仿真**：`powershell -ExecutionPolicy Bypass -File verilog\tools\run_xsim.ps1 -Node N0.1 -Top divider_tb`（加 `-Gui` 看波形；产物进 `verilog\Nx.y\sim\`）。
- **一键建/开 Vivado 工程**：`powershell -ExecutionPolicy Bypass -File verilog\tools\new_vivado_project.ps1 -Node N0.1 -Open`（自动收集该节点 .v：RTL 进设计源、`*_tb.v` 进仿真源；`-Force` 重建）。
- **VS Code 任务（最省事）**：打开节点里的任意 `.v`（如 `verilog\N0.1\divider.v`）后，`Ctrl+Shift+B` 直接"建/开当前节点 Vivado 工程"；`Ctrl+Shift+P → 任务: 运行任务` 里还有"重建工程 / 快速仿真 / 看波形仿真 / 重生成知识星空"。装 `spmeesseman.vscode-taskexplorer` 插件后，任务会出现在资源管理器侧边栏，点 ▶ 就能跑（类似 STM32 的烧录按钮）。
  - ⚠️ 任务配置在**打开的文件夹**里才生效：根目录 `Fpga_learn\.vscode\tasks.json` 和 `sdr_receiver\.vscode\tasks.json` 各有一份，用哪个窗口打开都有。

## 检索技巧

- VS Code：`Ctrl + Shift + F` 全局搜关键词（先搜 `problems.md` 和 `kb/`）。
- 命令行：`grep -r "关键词" docs/`
- 问题先按编号翻，再看标签（`#python` `#verilog` `#vivado` `#dsp` `#sdr`）。

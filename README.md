# ChatGPT 技术讨论归档

这个文件夹用于存放与光学衍射、Alignment/OVL Mark、RCWA、FDTD、SMASH 等课题有关的讨论记录。每轮讨论独立保存为 Markdown 文件。

## 当前文件

- [2026-10-23_AH53_RCWA与FDTD仿真流程比较.md](AH53/2026-10-23_AH53_RCWA与FDTD仿真流程比较.md)
- [2026-10-23_RCWA是否能作为FDTD正确性基准.md](AH53/2026-10-23_RCWA是否能作为FDTD正确性基准.md)

> 讨论正文保持原文措辞；交互式展示元素（例如卡片、流程图）转写为 GitHub Markdown 表格、文本或列表。原对话中的引用标签保持原样记录，但 `Cite` 引用标记不属于 GitHub 的原生 Markdown 链接。

## 三维 Mark 几何表示

- [2026-12-12 · BF Mark 的 TEM 截面、粗细沟深度与槽底凸起](3D-Geometry/2026-12-12_BF-Mark_TEM刻蚀深度与槽底凸起/README.md) · [完整问答](3D-Geometry/2026-12-12_BF-Mark_TEM刻蚀深度与槽底凸起/discussion_完整对话.md)

- [真实不规则 Mark 三维几何表示调研报告](3D-Geometry/2026-10-24_真实不规则Mark三维几何表示调研报告.md)
- [非对称侧壁三种表示的工程验证：报告、代码与实际结果](3D-Geometry/mark-geometry-validation/README.md)
- [非周期复杂三维有限 Mark 的开源 FDTD 与 Lumerical 对比调研](3D-Geometry/2026-10-26_非周期复杂三维Mark开源FDTD与Lumerical对比调研.md)：9 款软件、40 项统一功能对照，含勾叉、条件限制、D0–D4 开发难度与 Mark 验证路线。

## CB mark 与 D4C 扫描尖峰

- [2026-11-10：RCWA 后处理、半周期尖峰与反射矩阵诊断](AH53/2026-11-10_CBmark_D4C尖峰诊断/README.md)：包含完整问答、最新结论、逐阶受控验证路线，以及已运行的示意 Python 程序、曲线和图。实际公司 D4C 数据未提供，机制归因仍待受控验证。

- [2026-11-11 续更：完整对话、中心峰归因更正与 D4C 参数对照](AH53/2026-11-11_CBmark_D4C中心峰讨论/README.md)：保留全部后续问答和配套示意计算，明确此前中央排除带假设不构成实际原因的证据。

## 矩形 Mark 的 RCWA 截断与边界采样

- [2026-11-20 · 50% 占空比矩形 Mark 的完整讨论和图表](AH53/2026-11-20_50percent矩形Mark_RCWA截断与边界采样/README.md)

## CMP 与 Kodiak 界面起伏

- [CMP 非理想形貌和 Kodiak 5 nm 起伏如何影响四色 WQ](Mark-WQ-Kodiak-5nm-CMP/README.md) · [完整对话](Mark-WQ-Kodiak-5nm-CMP/阅读版.md) · [45 个工程与 316 条 WQ 数据](Mark-WQ-Kodiak-5nm-CMP/Kodiak-height-5nm/README.md) · [原始计算包](https://github.com/ychen1213/ChatGPT-Discussions/releases/download/cmp-kodiak-5nm-20261231/Kodiak-5nm-full.zip)

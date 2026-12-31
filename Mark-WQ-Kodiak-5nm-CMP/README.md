# CMP 非理想形貌与 Kodiak 的 5 nm 起伏

[**在线阅读完整对话**](阅读版.md) · [保留原始路径的原文](原文.md) · [下载对话、图表与工程](https://github.com/ychen1213/ChatGPT-Discussions/releases/download/cmp-kodiak-5nm-20261231/Mark-WQ-Kodiak-5nm-CMP.zip) · [下载完整 RCWA 数据](https://github.com/ychen1213/ChatGPT-Discussions/releases/download/cmp-kodiak-5nm-20261231/Kodiak-5nm-full.zip)

**按软件版本选工程**　Meridian 0.3.3 可直接打开[原始工程包](Kodiak-height-5nm/Kodiak-5nm-jobs.zip)。MPS 0.26.3 请使用[兼容工程包](MPS-0.26.3/Kodiak-5nm-MPS-0.26.3.zip)。已逐个复算 45 个工程，详见[跨版本检查](MPS-0.26.3/README.md)和[180 个 WQ 对照](MPS-0.26.3/cross-rcwa.csv)。

这次讨论从一个工艺问题开始。填充层抛光后，长沟与细沟的凹陷、密集区侵蚀和台面磨损如何一起建模？随后用三个 Mark 比较了同样的 5 nm 高差出现在不同界面时，四色 WQ 各会怎样变化。

## 先看哪两张图

![四种界面传递方式](Kodiak-height-5nm/interfaces.png)

上图区分了只改变吸收层顶面、上下界面共同起伏、PR 外表面也随动，以及用 CMP 生成缓变轮廓四种情形。5 nm 指台面与填充区之间的峰谷差。先确定哪一层继承了起伏，再对照下图和[截面高度](Kodiak-height-5nm/S_sections.csv)。

![四波长对界面起伏的响应](Kodiak-height-5nm/WQ_height.png)

以 BF Segment 的 532 nm 为例，在 M = 32、N = 7、快速 Z 分层的条件下，平面基准的 WQ 为 **0.002065%**。SiO₂ 和吸收层顶面共同起伏 5 nm、PR 顶面平坦时为 **0.324682%**。若 PR 顶面也传递全部起伏，WQ 为 **0.060842%**。这组对照说明，仅知道凸起的幅度还不足以估计 WQ 变化。各模板的几何和材料条件见[计算说明](Kodiak-height-5nm/README.md)。

## 资料与复算

| 内容 | 文件和用法 |
|---|---|
| 对话 | [原文](原文.md)保留两轮完整问答、CMP 选项、原始链接与答复当时的发布状态。[阅读版](阅读版.md)改用仓库图片、数据和发布页链接。 |
| CMP | [参数说明和操作图](CMP/CMP.md) · [三种 Mark 截面](CMP/cmp/sections.png) · [Polar 细沟验证](CMP/cmp/Polar-fine.csv) · [可编辑工程](CMP/cmp/Polar.json) |
| 两版 CMP 示例 | [Mark Process Studio 0.26.3](CMP/Mark-Process-Studio-CMP-examples.zip) · [Meridian 0.3.3](CMP/Meridian-CMP-examples.zip)。含 BF、Segment、Polar 工程、参数化结构、截面、WQ、各阶复振幅及验证记录。 |
| 交互对照 | [下载 45 个工程和交互表](Kodiak-height-5nm/Kodiak-5nm-jobs.zip)。完整解压后在浏览器打开 index.html。可按 Mark、形貌和谐波阶数比较。 |
| 四波长结果 | [316 行工艺结果](Kodiak-height-5nm/WQ_comparison.csv) · [单界面对照](Kodiak-height-5nm/inputs/interface.csv) · [材料参数](Kodiak-height-5nm/inputs) · [运行脚本和教程](Kodiak-height-5nm/README.md) |
| 原始数据 | [完整计算包](https://github.com/ychen1213/ChatGPT-Discussions/releases/download/cmp-kodiak-5nm-20261231/Kodiak-5nm-full.zip)含 79 组工艺条件及 2 组单界面复核。共 81 份 diffraction-orders.csv。解压后，从 WQ_comparison.csv 中的 orders 列可定位对应的逐阶复振幅。 |
| 校验 | [仓库文件校验](SHA256SUMS.txt) · [发布附件校验](https://github.com/ychen1213/ChatGPT-Discussions/releases/download/cmp-kodiak-5nm-20261231/SHA256SUMS.txt) · [数据发布页](https://github.com/ychen1213/ChatGPT-Discussions/releases/tag/cmp-kodiak-5nm-20261231) |

## 使用边界

- 模型沿用早期教学结构。吸收层 Trial100 的色散为试算假设，缺少实际 Kodiak 光学常数、完整膜堆及 TEM 界面形貌，不能据此确定晶圆上的凸起或归因。
- 四通道按 532 Y、635 X、780 Y、850 X。WQ 按两侧对称条件下的 2 × R(+1) / 0.29 计算。原表的 WQ 为小数，WQ_pct 为百分数。比较量级时应同时检查绝对增量和倍率。
- CMP 示例中的低阶光学计算用于检查流程。Kodiak 实验按多个截断阶数单独计算，使用前请核对 M、N 和 Z 分层。
- 公开材料包含对话、示例工程、计算与绘图脚本及其输出。查看现有结果无需安装桌面软件。运行求解脚本需另行安装对应的私有 Python 包。软件源代码、可执行文件及 wheel 只在各自的私有仓库发布。

[前一篇 Kodiak 膜堆研究](https://github.com/ychen1213/ChatGPT-Discussions/tree/main/Mark-WQ-Kodiak-Research) · [返回技术讨论目录](https://github.com/ychen1213/ChatGPT-Discussions)
